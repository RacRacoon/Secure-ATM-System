import torch
from transformers import OwlViTProcessor, OwlViTForObjectDetection
from PIL import Image
import os

def check_raw_scores():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = OwlViTProcessor.from_pretrained("google/owlvit-base-patch32")
    model = OwlViTForObjectDetection.from_pretrained("google/owlvit-base-patch32").to(device)
    model.eval()
    
    simple_dir = "/home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/datasets/simple"
    img_path = os.path.join(simple_dir, "simple1.jpg")
    
    image = Image.open(img_path).convert("RGB")
    width, height = image.size
    
    queries = ["a face", "a face mask", "a medical mask", "a surgical mask", "a mask"]
    
    inputs = processor(text=[queries], images=image, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    with torch.no_grad():
        outputs = model(**inputs)
        
    # Let's post process with threshold = 0.0 (get everything)
    target_sizes = torch.tensor([[height, width]]).to(device)
    results = processor.post_process_grounded_object_detection(outputs=outputs, target_sizes=target_sizes, threshold=0.0)
    
    boxes = results[0]["boxes"]
    scores = results[0]["scores"]
    labels = results[0]["labels"]
    
    # Let's print the top 5 detections for each query
    for q_idx, query in enumerate(queries):
        print(f"\nTop detections for query: '{query}'")
        # Filter detections for this query
        q_mask = (labels == q_idx)
        q_boxes = boxes[q_mask]
        q_scores = scores[q_mask]
        
        # Sort by score desc
        if len(q_scores) > 0:
            sorted_indices = torch.argsort(q_scores, descending=True)
            for i in sorted_indices[:5]:
                box = [round(b, 2) for b in q_boxes[i].tolist()]
                print(f"  Score: {q_scores[i].item():.4f} at {box}")
        else:
            print("  No detections")

if __name__ == "__main__":
    check_raw_scores()
