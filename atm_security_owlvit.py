import os
import argparse
from collections import defaultdict
from typing import List, Dict, Optional, Tuple

import torch
from PIL import Image, ImageDraw, ImageFont
from transformers import OwlViTProcessor, OwlViTForObjectDetection


class ATMSecuritySystem:
    def __init__(
        self,
        model_name: str = "google/owlvit-base-patch32",
        device: Optional[str] = None,
        face_threshold: float = 0.10,
        occlusion_threshold: float = 0.12,
        visible_feature_threshold: float = 0.08,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.face_threshold = face_threshold
        self.occlusion_threshold = occlusion_threshold
        self.visible_feature_threshold = visible_feature_threshold

        self.query_groups = {
            "face": ["a human face", "a person's face", "a face"],
            "mask": [
                "a face mask",
                "a medical mask",
                "a surgical mask",
                "a person wearing a mask",
                "mask",
                "a cloth mask",
                "a protective mask",
            ],
            "sunglasses": [
                "sunglasses",
                "a pair of sunglasses",
                "dark glasses",
                "a person wearing sunglasses",
            ],
            "facial_features": ["eyes", "nose", "mouth"],
        }

        print(f"Loading OWL-ViT model '{model_name}' on {self.device}...")
        self.processor = OwlViTProcessor.from_pretrained(model_name)
        self.model = OwlViTForObjectDetection.from_pretrained(model_name).to(self.device)
        self.model.eval()

        self.all_queries = [q for queries in self.query_groups.values() for q in queries]
        self.query_index = {idx: query for idx, query in enumerate(self.all_queries)}

    def _run_detection(self, image: Image.Image, threshold: float = 0.0) -> List[Dict]:
        inputs = self.processor(text=[self.all_queries], images=image, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)
        width, height = image.size
        target_sizes = torch.tensor([[height, width]]).to(self.device)
        results = self.processor.post_process_grounded_object_detection(
            outputs=outputs, target_sizes=target_sizes, threshold=threshold
        )

        detections = []
        if len(results) == 0:
            return detections

        boxes = results[0]["boxes"].cpu().numpy()
        scores = results[0]["scores"].cpu().numpy()
        labels = results[0]["labels"].cpu().numpy()

        for box, score, label in zip(boxes, scores, labels):
            detections.append(
                {
                    "query": self.query_index[int(label)],
                    "score": float(score),
                    "box": [float(x) for x in box.tolist()],
                }
            )

        return detections

    def detect_face_visibility(self, image: Image.Image) -> Dict[str, object]:
        # Use a higher detection threshold by default to avoid low-confidence clutter
        detections = self._run_detection(image, threshold=0.15)

        max_scores = defaultdict(float)
        for det in detections:
            max_scores[det["query"]] = max(max_scores[det["query"]], det["score"])

        group_scores = {
            group: max(max_scores[q] for q in queries) if queries else 0.0
            for group, queries in self.query_groups.items()
        }

        face_detected = group_scores["face"] >= self.face_threshold
        occlusion_level = max(group_scores["mask"], group_scores["sunglasses"])
        occlusion_detected = occlusion_level >= self.occlusion_threshold
        visible_features = group_scores["facial_features"]
        visible_enough = visible_features >= self.visible_feature_threshold

        # Decision logic improvements to reduce false positives:
        # - If face confidence is noticeably higher than occlusion confidence, allow.
        # - If occlusion is high and greater than face confidence, deny.
        # - Otherwise fall back to visible feature check.
        face_conf = group_scores["face"]
        occl = occlusion_level
        margin = 0.05

        if not face_detected:
            decision = False
            reason = "Wajah tidak terdeteksi."
        elif face_conf >= max(self.face_threshold, occl + margin):
            decision = True
            reason = "Wajah terlihat dengan jelas, transaksi dapat dilanjutkan."
        elif occl >= self.occlusion_threshold and occl > face_conf:
            decision = False
            reason = "Wajah tertutup masker atau kacamata hitam."
        elif visible_enough:
            decision = True
            reason = "Wajah terlihat dengan jelas, transaksi dapat dilanjutkan."
        else:
            decision = False
            reason = "Fitur wajah tidak cukup terlihat (mata/hidung/mulut tidak jelas)."

        return {
            "face_detected": face_detected,
            "face_confidence": round(group_scores["face"], 4),
            "mask_confidence": round(group_scores["mask"], 4),
            "sunglasses_confidence": round(group_scores["sunglasses"], 4),
            "visible_features_confidence": round(group_scores["facial_features"], 4),
            "occlusion_detected": occlusion_detected,
            "visible_enough": visible_enough,
            "decision": decision,
            "reason": reason,
            "detections": detections,
        }

    def check_atm_access(self, image: Image.Image) -> Tuple[bool, str, Dict[str, object]]:
        result = self.detect_face_visibility(image)
        return result["decision"], result["reason"], result

    def annotate_image(
        self,
        image: Image.Image,
        detections: List[Dict],
        save_path: Optional[str] = None,
    ) -> Image.Image:
        annotated = image.convert("RGB")
        draw = ImageDraw.Draw(annotated)

        try:
            font = ImageFont.load_default()
        except Exception:
            font = None

        # Filter detections: keep top-1 per query, then apply simple NMS to remove overlapping boxes
        def iou(boxA, boxB):
            xA = max(boxA[0], boxB[0])
            yA = max(boxA[1], boxB[1])
            xB = min(boxA[2], boxB[2])
            yB = min(boxA[3], boxB[3])
            interW = max(0.0, xB - xA)
            interH = max(0.0, yB - yA)
            interArea = interW * interH
            boxAArea = max(0.0, boxA[2] - boxA[0]) * max(0.0, boxA[3] - boxA[1])
            boxBArea = max(0.0, boxB[2] - boxB[0]) * max(0.0, boxB[3] - boxB[1])
            union = boxAArea + boxBArea - interArea
            return interArea / union if union > 0 else 0.0

        # Top-1 per query
        top_per_query = {}
        for det in detections:
            q = det["query"]
            if q not in top_per_query or det["score"] > top_per_query[q]["score"]:
                top_per_query[q] = det

        filtered = list(top_per_query.values())

        # Apply simple NMS across filtered boxes
        filtered_sorted = sorted(filtered, key=lambda d: d["score"], reverse=True)
        keep = []
        iou_threshold = 0.4
        for det in filtered_sorted:
            box = det["box"]
            keep_flag = True
            for kept in keep:
                if iou(box, kept["box"]) > iou_threshold:
                    keep_flag = False
                    break
            if keep_flag:
                keep.append(det)

        # Draw kept boxes with compact labels to avoid clutter
        for det in keep:
            box = det["box"]
            query = det["query"]
            score = det["score"]
            color = (255, 0, 0) if any(keyword in query for keyword in ["mask", "sunglasses"]) else (0, 200, 0)
            
            # Ensure box coordinates are valid and non-negative
            box_x0 = max(0.0, box[0])
            box_y0 = max(0.0, box[1])
            box_x1 = max(box_x0, box[2])
            box_y1 = max(box_y0, box[3])
            
            # draw rectangle
            draw.rectangle([box_x0, box_y0, box_x1, box_y1], outline=color, width=3)
            label = f"{query} {score:.2f}"
            # Compute text size in a robust way across Pillow versions
            try:
                if font and hasattr(font, "getsize"):
                    text_w, text_h = font.getsize(label)
                elif hasattr(draw, "textbbox"):
                    bbox = draw.textbbox((0, 0), label, font=font)
                    text_w = bbox[2] - bbox[0]
                    text_h = bbox[3] - bbox[1]
                else:
                    raise AttributeError
            except Exception:
                # Fallback estimate
                text_w = int(len(label) * 7)
                text_h = 12

            text_y0 = max(box_y0 - text_h - 4, 0.0)
            text_y1 = max(box_y0, text_y0)
            text_bg = [box_x0, text_y0, box_x0 + text_w + 6, text_y1]
            draw.rectangle(text_bg, fill=(0, 0, 0))
            draw.text((text_bg[0] + 3, text_bg[1] + 1), label, fill=color, font=font)

        if save_path:
            annotated.save(save_path)

        return annotated

    def evaluate_simple_dataset(
        self,
        sample_masked: int = 50,
        sample_unmasked: int = 50,
        masked_threshold: float = None,
        include_masked: bool = True,
    ) -> Dict[str, object]:
        simple_dir = os.path.join(os.path.dirname(__file__), "datasets", "simple")
        masked_indices = list(range(1, 1806)) + list(range(3902, 4001))
        unmasked_indices = list(range(1806, 3902))

        if sample_masked > len(masked_indices):
            sample_masked = len(masked_indices)
        if sample_unmasked > len(unmasked_indices):
            sample_unmasked = len(unmasked_indices)

        masked_files = [os.path.join(simple_dir, f"simple{idx}.jpg") for idx in masked_indices[:sample_masked]]
        unmasked_files = [os.path.join(simple_dir, f"simple{idx}.jpg") for idx in unmasked_indices[:sample_unmasked]]

        results = []
        for img_path in masked_files:
            if os.path.exists(img_path):
                results.append((img_path, 1))
        for img_path in unmasked_files:
            if os.path.exists(img_path):
                results.append((img_path, 0))

        summary = {
            "total": 0,
            "correct": 0,
            "confusion": {"tp": 0, "tn": 0, "fp": 0, "fn": 0},
            "cases": [],
        }

        for img_path, label in results:
            image = Image.open(img_path).convert("RGB")
            decision, _, result = self.check_atm_access(image)
            predicted = 1 if not decision else 0

            if predicted == label:
                summary["correct"] += 1
            if label == 1 and predicted == 1:
                summary["confusion"]["tp"] += 1
            elif label == 0 and predicted == 0:
                summary["confusion"]["tn"] += 1
            elif label == 0 and predicted == 1:
                summary["confusion"]["fp"] += 1
            elif label == 1 and predicted == 0:
                summary["confusion"]["fn"] += 1

            summary["total"] += 1
            summary["cases"].append(
                {
                    "path": img_path,
                    "label": label,
                    "predicted": predicted,
                    "reason": result["reason"],
                    "face_confidence": result["face_confidence"],
                    "occlusion_confidence": max(result["mask_confidence"], result["sunglasses_confidence"]),
                }
            )

        summary["accuracy"] = summary["correct"] / summary["total"] if summary["total"] > 0 else 0.0
        return summary


def load_image(image_path: str) -> Image.Image:
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Gambar tidak ditemukan: {image_path}")
    return Image.open(image_path).convert("RGB")


def main():
    parser = argparse.ArgumentParser(description="ATM Security System menggunakan OWL-ViT")
    parser.add_argument("--image", help="Path ke gambar yang ingin diperiksa")
    parser.add_argument("--annotated", help="Path file keluaran untuk menyimpan gambar beranotasi")
    parser.add_argument("--evaluate", action="store_true", help="Evaluasi cepat menggunakan dataset simple")
    parser.add_argument("--masked-sample", type=int, default=25, help="Jumlah sampel gambar bermasker untuk evaluasi")
    parser.add_argument("--unmasked-sample", type=int, default=25, help="Jumlah sampel gambar tidak bermasker untuk evaluasi")
    parser.add_argument("--face-threshold", type=float, default=0.10, help="Ambang deteksi wajah")
    parser.add_argument("--occlusion-threshold", type=float, default=0.12, help="Ambang deteksi masker/kacamata")
    parser.add_argument("--feature-threshold", type=float, default=0.08, help="Ambang deteksi fitur wajah terlihat")

    args = parser.parse_args()
    system = ATMSecuritySystem(
        face_threshold=args.face_threshold,
        occlusion_threshold=args.occlusion_threshold,
        visible_feature_threshold=args.feature_threshold,
    )

    if args.evaluate:
        print("Menjalankan evaluasi dataset simple...")
        summary = system.evaluate_simple_dataset(
            sample_masked=args.masked_sample,
            sample_unmasked=args.unmasked_sample,
        )

        print(f"Total gambar: {summary['total']}")
        print(f"Akurasi: {summary['accuracy']:.4f}")
        print("Confusion matrix:")
        print(f"  TP (masked denied): {summary['confusion']['tp']}")
        print(f"  TN (unmasked allowed): {summary['confusion']['tn']}")
        print(f"  FP (unmasked denied): {summary['confusion']['fp']}")
        print(f"  FN (masked allowed): {summary['confusion']['fn']}")
        return

    if args.image:
        image = load_image(args.image)
        allowed, reason, result = system.check_atm_access(image)
        print("--- ATM ACCESS RESULT ---")
        print(f"Akses: {'DIBERIKAN' if allowed else 'DITOLAK'}")
        print(f"Alasan: {reason}")
        print(f"Face confidence: {result['face_confidence']:.4f}")
        print(f"Mask confidence: {result['mask_confidence']:.4f}")
        print(f"Sunglasses confidence: {result['sunglasses_confidence']:.4f}")
        print(f"Visible facial features confidence: {result['visible_features_confidence']:.4f}")

        if args.annotated:
            system.annotate_image(image, result["detections"], save_path=args.annotated)
            print(f"Gambar beranotasi disimpan di: {args.annotated}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
