import os
import random
import torch
from transformers import OwlViTProcessor, OwlViTForObjectDetection
from PIL import Image
import numpy as np

def run_evaluation():
    random.seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading model on {device}...")
    processor = OwlViTProcessor.from_pretrained("google/owlvit-base-patch32")
    model = OwlViTForObjectDetection.from_pretrained("google/owlvit-base-patch32").to(device)
    model.eval()
    
    simple_dir = "/home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/datasets/simple"
    
    # 1. Define groups
    # Masked: 1 to 1805, 3902 to 4000
    # Unmasked: 1806 to 3901
    masked_indices = list(range(1, 1806)) + list(range(3902, 4001))
    unmasked_indices = list(range(1806, 3902))
    
    # Pick 50 random from each to make a quick 100-image validation set
    sampled_masked = random.sample(masked_indices, 50)
    sampled_unmasked = random.sample(unmasked_indices, 50)
    
    val_set = []
    for idx in sampled_masked:
        val_set.append((os.path.join(simple_dir, f"simple{idx}.jpg"), 1)) # 1 = Masked
    for idx in sampled_unmasked:
        val_set.append((os.path.join(simple_dir, f"simple{idx}.jpg"), 0)) # 0 = Unmasked
        
    # Shuffle validation set
    random.shuffle(val_set)
    
    # We will test multiple prompt sets and decision logics
    # Strategy A: Multi-prompt detection. Masked if max(mask_scores) > threshold
    queries = [
        "a face",
        "a face mask",
        "a medical mask",
        "a surgical mask",
        "a person wearing a mask",
        "mask",
        "nose",
        "mouth"
    ]
    
    print(f"Evaluating {len(val_set)} images...")
    
    results = []
    
    for i, (img_path, label) in enumerate(val_set):
        if not os.path.exists(img_path):
            continue
            
        try:
            image = Image.open(img_path).convert("RGB")
            width, height = image.size
            
            inputs = processor(text=[queries], images=image, return_tensors="pt")
            inputs = {k: v.to(device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = model(**inputs)
                
            target_sizes = torch.tensor([[height, width]]).to(device)
            res = processor.post_process_grounded_object_detection(outputs=outputs, target_sizes=target_sizes, threshold=0.0)
            
            scores = res[0]["scores"].cpu().numpy()
            labels_pred = res[0]["labels"].cpu().numpy()
            
            # Store max scores for each query class
            max_scores = {q: 0.0 for q in queries}
            for score, label_id in zip(scores, labels_pred):
                q = queries[label_id]
                if score > max_scores[q]:
                    max_scores[q] = float(score)
            
            results.append({
                "path": img_path,
                "label": label,
                "max_scores": max_scores
            })
            
            if (i+1) % 10 == 0:
                print(f"Processed {i+1}/{len(val_set)}")
        except Exception as e:
            print(f"Error processing {img_path}: {e}")
            
    # Now let's tune the thresholds to see which rule gives the highest classification accuracy
    print("\n--- Tuning Results ---")
    best_acc = 0.0
    best_rule = None
    
    # Try different combinations of mask query subsets and thresholds
    thresholds = [0.05, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.25, 0.30]
    mask_combinations = [
        ["a face mask", "a medical mask", "a surgical mask", "a person wearing a mask", "mask"],
        ["a face mask", "a medical mask", "a surgical mask"],
        ["a person wearing a mask", "a face mask"],
        ["mask"]
    ]
    
    for mask_queries in mask_combinations:
        for t in thresholds:
            correct = 0
            total = 0
            for r in results:
                # Rule: if any of the mask_queries has score > t, classify as Masked (1), else Unmasked (0)
                pred = 0
                for mq in mask_queries:
                    if r["max_scores"][mq] > t:
                        pred = 1
                        break
                if pred == r["label"]:
                    correct += 1
                total += 1
            acc = correct / total if total > 0 else 0
            print(f"Mask Queries: {mask_queries[:3]}... | Threshold: {t:.2f} | Accuracy: {acc:.4f} ({correct}/{total})")
            if acc > best_acc:
                best_acc = acc
                best_rule = (mask_queries, t)
                
    print(f"\nBest Rule: {best_rule[0]} with threshold {best_rule[1]:.2f} (Accuracy: {best_acc:.4f})")

if __name__ == "__main__":
    run_evaluation()
