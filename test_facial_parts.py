import torch
from transformers import OwlViTProcessor, OwlViTForObjectDetection
from PIL import Image
import os

def test_facial_parts():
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
    
    queries = ["a face", "a nose", "a mouth", "eyes", "a mask"]
    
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
        results = processor.post_process_grounded_object_detection(outputs=outputs, target_sizes=target_sizes, threshold=0.05)
        
        boxes = results[0]["boxes"]
        scores = results[0]["scores"]
        labels = results[0]["labels"]
        
        for q_idx, query in enumerate(queries):
            q_mask = (labels == q_idx)
            q_scores = scores[q_mask]
            q_boxes = boxes[q_mask]
            if len(q_scores) > 0:
                max_idx = torch.argmax(q_scores)
                print(f"  {query}: Max Score = {q_scores[max_idx].item():.4f}")
            else:
                print(f"  {query}: Not detected (score < 0.05)")

if __name__ == "__main__":
    test_facial_parts()
