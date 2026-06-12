import os
import random
import torch
from transformers import OwlViTProcessor, OwlViTForObjectDetection
from PIL import Image

def test_contrastive_queries():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = OwlViTProcessor.from_pretrained("google/owlvit-base-patch32")
    model = OwlViTForObjectDetection.from_pretrained("google/owlvit-base-patch32").to(device)
    model.eval()
    
    simple_dir = "/home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/datasets/simple"
    test_files = [
        ("simple1.jpg", "Masked Baby"),
        ("simple1000.jpg", "Masked Adult"),
        ("simple1806.jpg", "Unmasked Woman"),
        ("simple3925.jpg", "Masked Woman")
    ]
    
    # We use contrastive queries
    queries = ["a face with a mask", "a face without a mask"]
    
    for filename, desc in test_files:
        f = os.path.join(simple_dir, filename)
        if not os.path.exists(f):
            continue
        print(f"\n--- {filename} ({desc}) ---")
        image = Image.open(f).convert("RGB")
        width, height = image.size
        
        inputs = processor(text=[queries], images=image, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model(**inputs)
            
        target_sizes = torch.tensor([[height, width]]).to(device)
        results = processor.post_process_grounded_object_detection(outputs=outputs, target_sizes=target_sizes, threshold=0.0)
        
        boxes = results[0]["boxes"]
        scores = results[0]["scores"]
        labels = results[0]["labels"]
        
        # We find the max score detection
        if len(scores) > 0:
            # Sort by score desc
            sorted_idx = torch.argsort(scores, descending=True)
            for idx in sorted_idx[:3]:
                box = [round(b, 2) for b in boxes[idx].tolist()]
                print(f"  Query: '{queries[labels[idx].item()]}' | Score: {scores[idx].item():.4f} | Box: {box}")
        else:
            print("  No detections")

if __name__ == "__main__":
    test_contrastive_queries()
