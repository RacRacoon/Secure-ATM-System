#!/usr/bin/env python
"""
ATM Transaction Simulator
Simulasi transaksi ATM dengan verifikasi keamanan wajah menggunakan OWL-ViT.
"""

import os
import sys
from pathlib import Path
from typing import Optional
from PIL import Image, ImageDraw, ImageFont

from atm_security_owlvit import ATMSecuritySystem


class ATMTransactionSimulator:
    """Simulasi transaksi ATM dengan verifikasi keamanan."""

    def __init__(self, system: ATMSecuritySystem):
        self.system = system
        self.transaction_log = []

    def process_transaction(
        self,
        image_path: str,
        amount: float = 100000.0,
        verbose: bool = True,
    ) -> dict:
        """
        Proses transaksi ATM dengan verifikasi wajah.

        Args:
            image_path: Path ke gambar user
            amount: Jumlah transaksi (default: Rp 100.000)
            verbose: Print detail ke console

        Returns:
            dict: Transaction result dengan status, reason, amount disetujui
        """
        if not os.path.exists(image_path):
            return {"status": "FAILED", "reason": "Gambar tidak ditemukan", "amount_approved": 0.0}

        image = Image.open(image_path).convert("RGB")
        allowed, reason, details = self.system.check_atm_access(image)

        transaction = {
            "image": image_path,
            "status": "APPROVED" if allowed else "DENIED",
            "reason": reason,
            "amount_requested": amount,
            "amount_approved": amount if allowed else 0.0,
            "face_confidence": details["face_confidence"],
            "mask_confidence": details["mask_confidence"],
            "sunglasses_confidence": details["sunglasses_confidence"],
            "facial_features_confidence": details["visible_features_confidence"],
        }

        self.transaction_log.append(transaction)

        if verbose:
            self._print_transaction(transaction)

        return transaction

    def _print_transaction(self, transaction: dict) -> None:
        """Print formatted transaction result."""
        print("\n" + "=" * 60)
        print("ATM TRANSACTION RESULT")
        print("=" * 60)
        print(f"Status           : {transaction['status']}")
        print(f"Reason           : {transaction['reason']}")
        print(f"Image            : {os.path.basename(transaction['image'])}")
        print(f"Amount Requested : Rp {transaction['amount_requested']:,.0f}")
        print(f"Amount Approved  : Rp {transaction['amount_approved']:,.0f}")
        print()
        print(f"Face Confidence              : {transaction['face_confidence']:.4f}")
        print(f"Mask Confidence             : {transaction['mask_confidence']:.4f}")
        print(f"Sunglasses Confidence       : {transaction['sunglasses_confidence']:.4f}")
        print(f"Facial Features Confidence  : {transaction['facial_features_confidence']:.4f}")
        print("=" * 60)

    def create_receipt(self, transaction: dict, output_path: str) -> None:
        """
        Buat receipt gambar dengan hasil transaksi.

        Args:
            transaction: Transaction dict
            output_path: Path file output receipt
        """
        image = Image.open(transaction["image"]).convert("RGB")
        width, height = image.size

        receipt_height = height + 300
        receipt = Image.new("RGB", (width, receipt_height), color="white")
        receipt.paste(image, (0, 0))

        draw = ImageDraw.Draw(receipt)
        try:
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
            font_normal = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        except Exception:
            font_large = font_normal = ImageFont.load_default()

        y_offset = height + 20
        text_color = (0, 128, 0) if transaction["status"] == "APPROVED" else (255, 0, 0)

        draw.text((20, y_offset), f"Status: {transaction['status']}", fill=text_color, font=font_large)
        y_offset += 35

        draw.text((20, y_offset), f"Alasan: {transaction['reason']}", fill=(0, 0, 0), font=font_normal)
        y_offset += 35

        draw.text((20, y_offset), f"Jumlah: Rp {transaction['amount_approved']:,.0f}", fill=(0, 0, 0), font=font_normal)
        y_offset += 25

        draw.text((20, y_offset), f"Face Conf: {transaction['face_confidence']:.2f}", fill=(0, 0, 0), font=font_normal)
        y_offset += 20

        draw.text((20, y_offset), f"Mask Conf: {transaction['mask_confidence']:.2f}", fill=(0, 0, 0), font=font_normal)
        y_offset += 20

        draw.text((20, y_offset), f"Sunglasses Conf: {transaction['sunglasses_confidence']:.2f}", fill=(0, 0, 0), font=font_normal)

        receipt.save(output_path)
        print(f"Receipt saved: {output_path}")

    def batch_process(self, image_dir: str, output_dir: Optional[str] = None, amount: float = 100000.0) -> None:
        """
        Batch process gambar di folder.

        Args:
            image_dir: Folder berisi gambar
            output_dir: Folder output receipt (optional)
            amount: Jumlah transaksi per gambar
        """
        if not os.path.isdir(image_dir):
            print(f"Error: Direktori tidak ditemukan: {image_dir}")
            return

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}
        image_files = [
            f for f in os.listdir(image_dir) if Path(f).suffix.lower() in image_extensions
        ]

        if not image_files:
            print(f"Tidak ada gambar ditemukan di {image_dir}")
            return

        print(f"Processing {len(image_files)} gambar...")

        approved_count = 0
        denied_count = 0

        for idx, filename in enumerate(image_files, 1):
            img_path = os.path.join(image_dir, filename)
            print(f"\n[{idx}/{len(image_files)}] Processing {filename}...")

            result = self.process_transaction(img_path, amount=amount, verbose=False)

            if result["status"] == "APPROVED":
                approved_count += 1
            else:
                denied_count += 1

            if output_dir:
                receipt_path = os.path.join(output_dir, f"receipt_{filename}")
                self.create_receipt(result, receipt_path)

        print("\n" + "=" * 60)
        print("BATCH PROCESSING SUMMARY")
        print("=" * 60)
        print(f"Total transactions: {approved_count + denied_count}")
        print(f"Approved: {approved_count} ({100*approved_count/(approved_count+denied_count):.1f}%)")
        print(f"Denied: {denied_count} ({100*denied_count/(approved_count+denied_count):.1f}%)")
        print("=" * 60)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="ATM Transaction Simulator")
    parser.add_argument("--image", help="Path to single image to process")
    parser.add_argument("--amount", type=float, default=100000, help="Transaction amount (default: Rp 100.000)")
    parser.add_argument("--batch", help="Directory containing multiple images")
    parser.add_argument("--output", help="Output directory for receipts")
    parser.add_argument("--receipt", help="Save receipt for single transaction")

    args = parser.parse_args()

    print("Initializing ATM Security System...")
    system = ATMSecuritySystem()

    simulator = ATMTransactionSimulator(system)

    if args.image:
        result = simulator.process_transaction(args.image, amount=args.amount)
        if args.receipt:
            simulator.create_receipt(result, args.receipt)
        return

    if args.batch:
        output_dir = args.output or os.path.join(args.batch, "receipts")
        simulator.batch_process(args.batch, output_dir=output_dir, amount=args.amount)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
