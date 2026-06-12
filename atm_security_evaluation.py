#!/usr/bin/env python
"""
Comprehensive Evaluation Script
Evaluasi lengkap sistem keamanan ATM pada dataset simple/ dengan metrik dan visualisasi.
"""

import os
import random
from typing import List, Tuple
import numpy as np
from collections import defaultdict

from atm_security_owlvit import ATMSecuritySystem


class ATMSecurityEvaluator:
    """Evaluator untuk sistem keamanan ATM."""

    def __init__(self, system: ATMSecuritySystem):
        self.system = system

    def evaluate_dataset(
        self,
        masked_sample_size: int = 100,
        unmasked_sample_size: int = 100,
        seed: int = 42,
    ) -> dict:
        """
        Evaluasi sistem pada dataset simple/.

        Args:
            masked_sample_size: Jumlah sampel gambar bermasker
            unmasked_sample_size: Jumlah sampel gambar tidak bermasker
            seed: Random seed untuk reproducibility

        Returns:
            dict: Comprehensive evaluation metrics
        """
        random.seed(seed)
        np.random.seed(seed)

        simple_dir = os.path.join(
            os.path.dirname(__file__), "datasets", "simple"
        )

        if not os.path.isdir(simple_dir):
            raise FileNotFoundError(f"Dataset directory not found: {simple_dir}")

        masked_indices = list(range(1, 1806)) + list(range(3902, 4001))
        unmasked_indices = list(range(1806, 3902))

        sampled_masked = random.sample(
            masked_indices,
            min(masked_sample_size, len(masked_indices))
        )
        sampled_unmasked = random.sample(
            unmasked_indices,
            min(unmasked_sample_size, len(unmasked_indices))
        )

        eval_set = []
        for idx in sampled_masked:
            eval_set.append((os.path.join(simple_dir, f"simple{idx}.jpg"), 1))
        for idx in sampled_unmasked:
            eval_set.append((os.path.join(simple_dir, f"simple{idx}.jpg"), 0))

        random.shuffle(eval_set)

        confusion = defaultdict(int)
        predictions = []
        ground_truths = []
        scores_per_class = {"masked": [], "unmasked": []}

        print(f"Evaluating {len(eval_set)} images...")

        for idx, (img_path, label) in enumerate(eval_set):
            if not os.path.exists(img_path):
                continue

            try:
                from PIL import Image
                image = Image.open(img_path).convert("RGB")
                decision, _, result = self.system.check_atm_access(image)

                predicted = 0 if decision else 1

                max_confidence = max(
                    result["mask_confidence"],
                    result["sunglasses_confidence"],
                )

                if label == 1:
                    scores_per_class["masked"].append(max_confidence)
                else:
                    scores_per_class["unmasked"].append(max_confidence)

                predictions.append(predicted)
                ground_truths.append(label)

                if label == 1 and predicted == 1:
                    confusion["tp"] += 1
                elif label == 0 and predicted == 0:
                    confusion["tn"] += 1
                elif label == 0 and predicted == 1:
                    confusion["fp"] += 1
                elif label == 1 and predicted == 0:
                    confusion["fn"] += 1

                if (idx + 1) % 10 == 0:
                    print(f"  Processed {idx + 1}/{len(eval_set)}")

            except Exception as e:
                print(f"Error processing {img_path}: {e}")
                continue

        predictions = np.array(predictions)
        ground_truths = np.array(ground_truths)

        tp = confusion["tp"]
        tn = confusion["tn"]
        fp = confusion["fp"]
        fn = confusion["fn"]

        total = tp + tn + fp + fn

        accuracy = (tp + tn) / total if total > 0 else 0.0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0

        masked_scores = np.array(scores_per_class["masked"])
        unmasked_scores = np.array(scores_per_class["unmasked"])

        results = {
            "total_samples": total,
            "masked_samples": len(sampled_masked),
            "unmasked_samples": len(sampled_unmasked),
            "confusion_matrix": {
                "tp": tp,
                "tn": tn,
                "fp": fp,
                "fn": fn,
            },
            "metrics": {
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1_score": f1,
                "specificity": specificity,
                "fpr": fp / (fp + tn) if (fp + tn) > 0 else 0.0,
                "fnr": fn / (fn + tp) if (fn + tp) > 0 else 0.0,
            },
            "score_statistics": {
                "masked": {
                    "mean": float(np.mean(masked_scores)) if len(masked_scores) > 0 else 0.0,
                    "std": float(np.std(masked_scores)) if len(masked_scores) > 0 else 0.0,
                    "min": float(np.min(masked_scores)) if len(masked_scores) > 0 else 0.0,
                    "max": float(np.max(masked_scores)) if len(masked_scores) > 0 else 0.0,
                },
                "unmasked": {
                    "mean": float(np.mean(unmasked_scores)) if len(unmasked_scores) > 0 else 0.0,
                    "std": float(np.std(unmasked_scores)) if len(unmasked_scores) > 0 else 0.0,
                    "min": float(np.min(unmasked_scores)) if len(unmasked_scores) > 0 else 0.0,
                    "max": float(np.max(unmasked_scores)) if len(unmasked_scores) > 0 else 0.0,
                },
            },
            "threshold_analysis": self._analyze_thresholds(
                masked_scores, unmasked_scores
            ),
        }

        return results

    def _analyze_thresholds(
        self, masked_scores: np.ndarray, unmasked_scores: np.ndarray
    ) -> dict:
        """Analyze different threshold values."""
        thresholds = [0.05, 0.07, 0.10, 0.12, 0.15, 0.18, 0.20]
        threshold_analysis = {}

        for t in thresholds:
            tp = np.sum(masked_scores > t)
            tn = np.sum(unmasked_scores <= t)
            fp = np.sum(unmasked_scores > t)
            fn = np.sum(masked_scores <= t)
            total = tp + tn + fp + fn

            accuracy = (tp + tn) / total if total > 0 else 0.0
            threshold_analysis[t] = {
                "accuracy": accuracy,
                "tp": int(tp),
                "tn": int(tn),
                "fp": int(fp),
                "fn": int(fn),
            }

        return threshold_analysis

    def print_report(self, results: dict) -> None:
        """Print comprehensive evaluation report."""
        print("\n" + "=" * 70)
        print("ATM SECURITY SYSTEM EVALUATION REPORT")
        print("=" * 70)

        print(f"\nDataset Summary:")
        print(f"  Total samples evaluated: {results['total_samples']}")
        print(f"  Masked samples: {results['masked_samples']}")
        print(f"  Unmasked samples: {results['unmasked_samples']}")

        print(f"\nConfusion Matrix:")
        cm = results["confusion_matrix"]
        print(f"  TP (correctly denied masked): {cm['tp']}")
        print(f"  TN (correctly allowed unmasked): {cm['tn']}")
        print(f"  FP (incorrectly denied unmasked): {cm['fp']}")
        print(f"  FN (incorrectly allowed masked): {cm['fn']}")

        print(f"\nPerformance Metrics:")
        metrics = results["metrics"]
        print(f"  Accuracy:     {metrics['accuracy']:.4f}")
        print(f"  Precision:    {metrics['precision']:.4f}")
        print(f"  Recall:       {metrics['recall']:.4f}")
        print(f"  F1-Score:     {metrics['f1_score']:.4f}")
        print(f"  Specificity:  {metrics['specificity']:.4f}")
        print(f"  FPR:          {metrics['fpr']:.4f}")
        print(f"  FNR:          {metrics['fnr']:.4f}")

        print(f"\nConfidence Scores Statistics:")
        masked_stats = results["score_statistics"]["masked"]
        unmasked_stats = results["score_statistics"]["unmasked"]

        print(f"  Masked Images:")
        print(f"    Mean: {masked_stats['mean']:.4f} (±{masked_stats['std']:.4f})")
        print(f"    Range: [{masked_stats['min']:.4f}, {masked_stats['max']:.4f}]")

        print(f"  Unmasked Images:")
        print(f"    Mean: {unmasked_stats['mean']:.4f} (±{unmasked_stats['std']:.4f})")
        print(f"    Range: [{unmasked_stats['min']:.4f}, {unmasked_stats['max']:.4f}]")

        print(f"\nThreshold Analysis (Occlusion Detection):")
        print(f"  {'Threshold':<12} {'Accuracy':<12} {'TP':<6} {'TN':<6} {'FP':<6} {'FN':<6}")
        print(f"  {'-' * 60}")

        for threshold, analysis in sorted(results["threshold_analysis"].items()):
            print(
                f"  {threshold:<12.2f} {analysis['accuracy']:<12.4f} "
                f"{analysis['tp']:<6} {analysis['tn']:<6} "
                f"{analysis['fp']:<6} {analysis['fn']:<6}"
            )

        print("\n" + "=" * 70)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Comprehensive ATM Security System Evaluation"
    )
    parser.add_argument(
        "--masked-samples",
        type=int,
        default=100,
        help="Number of masked image samples to evaluate"
    )
    parser.add_argument(
        "--unmasked-samples",
        type=int,
        default=100,
        help="Number of unmasked image samples to evaluate"
    )
    parser.add_argument(
        "--face-threshold",
        type=float,
        default=0.10,
        help="Face detection threshold"
    )
    parser.add_argument(
        "--occlusion-threshold",
        type=float,
        default=0.12,
        help="Occlusion detection threshold"
    )
    parser.add_argument(
        "--feature-threshold",
        type=float,
        default=0.08,
        help="Facial features detection threshold"
    )

    args = parser.parse_args()

    print("Initializing ATM Security System...")
    system = ATMSecuritySystem(
        face_threshold=args.face_threshold,
        occlusion_threshold=args.occlusion_threshold,
        visible_feature_threshold=args.feature_threshold,
    )

    evaluator = ATMSecurityEvaluator(system)

    print("\nRunning comprehensive evaluation...")
    results = evaluator.evaluate_dataset(
        masked_sample_size=args.masked_samples,
        unmasked_sample_size=args.unmasked_samples,
    )

    evaluator.print_report(results)


if __name__ == "__main__":
    main()
