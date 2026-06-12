import torch
from transformers import OwlViTProcessor, OwlViTForObjectDetection
from PIL import Image
import os
import glob

def test_owl_vit():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    
    processor = OwlViTProcessor.from_pretrained("google/owlvit-base-patch32")
    model = OwlViTForObjectDetection.from_pretrained("google/owlvit-base-patch32").to(device)
    model.eval()
    
    # Let's find some files from simple/
    simple_dir = "/home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/datasets/simple"
    # Let's pick a few:
    # simple1.jpg (masked baby)
    # simple1000.jpg (masked adult)
    # simple1806.jpg (unmasked woman)
    # simple3925.jpg (masked woman)
    test_files = [
        os.path.join(simple_dir, "simple1.jpg"),
        os.path.join(simple_dir, "simple1000.jpg"),
        os.path.join(simple_dir, "simple1806.jpg"),
        os.path.join(simple_dir, "simple3925.jpg")
    ]
    
    queries = [
        "a face", 
        "a face mask", 
        "a medical mask", 
        "a person wearing a mask",
        "a surgical mask",
        "eyes"
    ]
    
    for f in test_files:
        if not os.path.exists(f):
            print(f"File {f} not found!")
            continue
        print(f"\nProcessing {os.path.basename(f)}:")
        image = Image.open(f).convert("RGB")
        width, height = image.size
        
        inputs = processor(text=[queries], images=image, return_tensors="pt")
        # Move inputs to device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model(**inputs)
            
        # Target sizes are (height, width)
        target_sizes = torch.tensor([[height, width]]).to(device)
        results = processor.post_process_grounded_object_detection(outputs=outputs, target_sizes=target_sizes, threshold=0.1)
        
        boxes = results[0]["boxes"]
        scores = results[0]["scores"]
        labels = results[0]["labels"]
        
        for box, score, label in zip(boxes, scores, labels):
            box = [round(i, 2) for i in box.tolist()]
            query_text = queries[label.item()]
            print(f"Detected {query_text} with confidence {score.item():.4f} at {box}")

if __name__ == "__main__":
    test_owl_vit()
