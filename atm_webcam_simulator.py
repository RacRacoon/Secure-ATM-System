#!/usr/bin/env python
"""
Webcam-based ATM Security Simulator

Usage:
  - Single capture: capture one frame, run detection, show annotated result
  - Continuous mode: process camera stream in real-time and display status

Controls (when running continuous):
  - q: quit
  - s: save current annotated frame to disk

Dependencies:
  pip install opencv-python

"""

import os
import argparse
import time
from datetime import datetime

import cv2
from PIL import Image
import numpy as np

from atm_security_owlvit import ATMSecuritySystem


def pil_from_cv2(frame: np.ndarray) -> Image.Image:
    # Convert BGR (cv2) to RGB (PIL)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


def cv2_from_pil(img: Image.Image) -> np.ndarray:
    arr = np.array(img)
    # PIL uses RGB, convert to BGR for OpenCV display
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def run_webcam(
    camera_index: int = 0,
    continuous: bool = True,
    save_dir: str = None,
    face_threshold: float = 0.10,
    occlusion_threshold: float = 0.12,
    feature_threshold: float = 0.08,
):
    system = ATMSecuritySystem(
        face_threshold=face_threshold,
        occlusion_threshold=occlusion_threshold,
        visible_feature_threshold=feature_threshold,
    )

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"Gagal membuka kamera index {camera_index}")
        return

    os.makedirs(save_dir, exist_ok=True) if save_dir else None

    print("Tekan 'q' untuk keluar, 's' untuk menyimpan frame saat ini.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Gagal membaca frame dari kamera. Mengakhiri.")
            break

        pil_img = pil_from_cv2(frame)
        allowed, reason, result = system.check_atm_access(pil_img)
        annotated = system.annotate_image(pil_img, result["detections"]) if result.get("detections") else pil_img

        # Convert back to cv2 image for display
        disp = cv2_from_pil(annotated)

        # Put status text
        status_text = "ALLOWED" if allowed else "DENIED"
        color = (0, 255, 0) if allowed else (0, 0, 255)
        cv2.putText(disp, f"{status_text}: {reason}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        cv2.imshow("ATM Webcam Security", disp)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("s"):
            if save_dir:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                out_path = os.path.join(save_dir, f"webcam_{timestamp}.jpg")
                cv2.imwrite(out_path, disp)
                print(f"Saved annotated frame to: {out_path}")
            else:
                print("No save_dir provided; use --save-dir to enable saving frames.")

        if not continuous:
            # If single capture mode, break after first frame
            time.sleep(0.1)
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Webcam ATM Security Simulator")
    parser.add_argument("--camera-index", type=int, default=0, help="Camera index (default 0)")
    parser.add_argument("--single", action="store_true", help="Capture single frame and exit")
    parser.add_argument("--save-dir", type=str, default=None, help="Directory to save annotated frames")
    parser.add_argument("--face-threshold", type=float, default=0.10)
    parser.add_argument("--occlusion-threshold", type=float, default=0.12)
    parser.add_argument("--feature-threshold", type=float, default=0.08)

    args = parser.parse_args()

    run_webcam(
        camera_index=args.camera_index,
        continuous=not args.single,
        save_dir=args.save_dir,
        face_threshold=args.face_threshold,
        occlusion_threshold=args.occlusion_threshold,
        feature_threshold=args.feature_threshold,
    )


if __name__ == "__main__":
    main()
