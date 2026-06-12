import os
import random
import torch
from transformers import OwlViTProcessor, OwlViTForObjectDetection
from PIL import Image
import numpy as np

def analyze_scores():
    random.seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = OwlViTProcessor.from_pretrained("google/owlvit-base-patch32")
    model = OwlViTForObjectDetection.from_pretrained("google/owlvit-base-patch32").to(device)
    model.eval()
    
    simple_dir = "/home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/datasets/simple"
    
    masked_indices = list(range(1, 1806)) + list(range(3902, 4001))
    unmasked_indices = list(range(1806, 3902))
    
    # Pick 20 of each
    sampled_masked = random.sample(masked_indices, 20)
    sampled_unmasked = random.sample(unmasked_indices, 20)
    
    queries = [
        "a face",
        "a face mask",
        "a medical mask",
        "a surgical mask",
        "a person wearing a mask",
        "mask",
        "a nose",
        "a mouth",
        "eyes"
    ]
    
    masked_scores = {q: [] for q in queries}
    unmasked_scores = {q: [] for q in queries}
    
    def process_group(indices, score_dict):
        for idx in indices:
            img_path = os.path.join(simple_dir, f"simple{idx}.jpg")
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
                labels = res[0]["labels"].cpu().numpy()
                
                img_max = {q: 0.0 for q in queries}
                for score, label_id in zip(scores, labels):
                    q = queries[label_id]
                    if score > img_max[q]:
                        img_max[q] = float(score)
                        
                for q in queries:
                    score_dict[q].append(img_max[q])
            except Exception as e:
                pass

    print("Processing masked...")
    process_group(sampled_masked, masked_scores)
    print("Processing unmasked...")
    process_group(sampled_unmasked, unmasked_scores)
    
    print("\n=== AVERAGE SCORES COMPARISON ===")
    print(f"{'Query':<25} | {'Masked Avg':<12} | {'Unmasked Avg':<12}")
    print("-" * 57)
    for q in queries:
        m_avg = np.mean(masked_scores[q]) if masked_scores[q] else 0.0
        u_avg = np.mean(unmasked_scores[q]) if unmasked_scores[q] else 0.0
        print(f"{q:<25} | {m_avg:<12.4f} | {u_avg:<12.4f}")

if __name__ == "__main__":
    analyze_scores()
