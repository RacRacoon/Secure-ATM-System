#!/usr/bin/env python
"""
Example Usage Scenarios for ATM Security System
Contoh penggunaan sistem keamanan ATM dalam berbagai skenario.
"""

from pathlib import Path
from PIL import Image
from atm_security_owlvit import ATMSecuritySystem
from atm_transaction_simulator import ATMTransactionSimulator
from atm_security_evaluation import ATMSecurityEvaluator


def example_1_basic_check():
    """Contoh 1: Periksa satu gambar"""
    print("=" * 60)
    print("EXAMPLE 1: Basic Image Check")
    print("=" * 60)

    system = ATMSecuritySystem()

    test_image_path = "./datasets/simple/simple1806.jpg"
    if Path(test_image_path).exists():
        image = Image.open(test_image_path)
        allowed, reason, details = system.check_atm_access(image)

        print(f"\nImage: {test_image_path}")
        print(f"Status: {'✅ APPROVED' if allowed else '❌ DENIED'}")
        print(f"Reason: {reason}")
        print(f"Face Confidence: {details['face_confidence']:.4f}")
        print(f"Mask Confidence: {details['mask_confidence']:.4f}")
        print(f"Sunglasses Confidence: {details['sunglasses_confidence']:.4f}")
    else:
        print(f"Test image not found: {test_image_path}")


def example_2_with_annotation():
    """Contoh 2: Periksa dengan visualisasi bounding box"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Image Check with Annotation")
    print("=" * 60)

    system = ATMSecuritySystem()

    test_image_path = "./datasets/simple/simple1806.jpg"
    output_path = "./example_annotated.jpg"

    if Path(test_image_path).exists():
        image = Image.open(test_image_path)
        allowed, reason, details = system.check_atm_access(image)

        system.annotate_image(image, details["detections"], save_path=output_path)
        print(f"\nAnnotated image saved: {output_path}")
        print(f"Detection Count: {len(details['detections'])}")
        for i, det in enumerate(details["detections"], 1):
            print(f"  [{i}] {det['query']}: {det['score']:.4f}")


def example_3_custom_threshold():
    """Contoh 3: Gunakan custom threshold untuk high security"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Custom Threshold (High Security Mode)")
    print("=" * 60)

    system = ATMSecuritySystem(
        face_threshold=0.08,
        occlusion_threshold=0.10,
        visible_feature_threshold=0.06,
    )
    print("Using HIGH SECURITY thresholds:")
    print(f"  Face threshold: 0.08")
    print(f"  Occlusion threshold: 0.10")
    print(f"  Feature threshold: 0.06")

    test_image_path = "./datasets/simple/simple1.jpg"
    if Path(test_image_path).exists():
        image = Image.open(test_image_path)
        allowed, reason, details = system.check_atm_access(image)

        print(f"\nImage: {test_image_path}")
        print(f"Status: {'✅ APPROVED' if allowed else '❌ DENIED'}")
        print(f"Reason: {reason}")


def example_4_transaction_simulation():
    """Contoh 4: Simulasi transaksi ATM"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: ATM Transaction Simulation")
    print("=" * 60)

    system = ATMSecuritySystem()
    simulator = ATMTransactionSimulator(system)

    test_image_path = "./datasets/simple/simple1806.jpg"
    if Path(test_image_path).exists():
        transaction = simulator.process_transaction(
            image_path=test_image_path,
            amount=500000.0,
            verbose=True,
        )


def example_5_quick_evaluation():
    """Contoh 5: Quick evaluation pada dataset"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Quick Evaluation on Dataset")
    print("=" * 60)

    system = ATMSecuritySystem()
    evaluator = ATMSecurityEvaluator(system)

    print("Running evaluation on 20 masked + 20 unmasked samples...")
    results = evaluator.evaluate_dataset(
        masked_sample_size=20,
        unmasked_sample_size=20,
    )

    print(f"\n✅ Evaluation completed!")
    print(f"   Accuracy: {results['metrics']['accuracy']:.4f}")
    print(f"   F1-Score: {results['metrics']['f1_score']:.4f}")
    print(f"   TP: {results['confusion_matrix']['tp']}")
    print(f"   TN: {results['confusion_matrix']['tn']}")
    print(f"   FP: {results['confusion_matrix']['fp']}")
    print(f"   FN: {results['confusion_matrix']['fn']}")


def example_6_detailed_evaluation():
    """Contoh 6: Detailed evaluation dengan full report"""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Detailed Evaluation Report")
    print("=" * 60)

    system = ATMSecuritySystem()
    evaluator = ATMSecurityEvaluator(system)

    results = evaluator.evaluate_dataset(
        masked_sample_size=50,
        unmasked_sample_size=50,
    )

    evaluator.print_report(results)


def example_7_batch_processing():
    """Contoh 7: Batch processing multiple images"""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Batch Processing")
    print("=" * 60)

    system = ATMSecuritySystem()
    simulator = ATMTransactionSimulator(system)

    dataset_dir = "./datasets/simple"
    output_dir = "./batch_receipts"

    if Path(dataset_dir).exists():
        print(f"Processing images from: {dataset_dir}")
        print(f"Saving receipts to: {output_dir}")

        simulator.batch_process(
            image_dir=dataset_dir,
            output_dir=output_dir,
            amount=100000.0,
        )
    else:
        print(f"Dataset directory not found: {dataset_dir}")


def example_8_python_integration():
    """Contoh 8: Integration dalam kode Python"""
    print("\n" + "=" * 60)
    print("EXAMPLE 8: Python Integration Example")
    print("=" * 60)

    print("""
from atm_security_owlvit import ATMSecuritySystem
from PIL import Image

# Inisialisasi sistem
system = ATMSecuritySystem()

# Buka gambar
image = Image.open("customer_photo.jpg")

# Periksa akses
allowed, reason, details = system.check_atm_access(image)

# Proses berdasarkan hasil
if allowed:
    print("Processing transaction...")
    # Process payment
    # Update ledger
else:
    print(f"Access denied: {reason}")
    # Log rejected attempt
    # Alert security
    
# Akses detail confidence scores
print(f"Face: {details['face_confidence']:.4f}")
print(f"Mask: {details['mask_confidence']:.4f}")
print(f"Sunglasses: {details['sunglasses_confidence']:.4f}")
    """)


def example_9_threshold_comparison():
    """Contoh 9: Bandingkan berbagai threshold"""
    print("\n" + "=" * 60)
    print("EXAMPLE 9: Threshold Comparison")
    print("=" * 60)

    thresholds = [
        ("Strict", 0.08, 0.10, 0.06),
        ("Balanced", 0.10, 0.12, 0.08),
        ("Permissive", 0.12, 0.15, 0.10),
    ]

    test_image_path = "./datasets/simple/simple1806.jpg"

    if Path(test_image_path).exists():
        image = Image.open(test_image_path)

        print(f"Comparing thresholds for: {test_image_path}\n")
        print(f"{'Mode':<12} {'Face':<8} {'Occlusion':<10} {'Features':<10} {'Result':<12}")
        print("-" * 60)

        for name, face_t, occl_t, feat_t in thresholds:
            system = ATMSecuritySystem(
                face_threshold=face_t,
                occlusion_threshold=occl_t,
                visible_feature_threshold=feat_t,
            )
            allowed, _, _ = system.check_atm_access(image)
            result = "✅ APPROVED" if allowed else "❌ DENIED"
            print(f"{name:<12} {face_t:<8.2f} {occl_t:<10.2f} {feat_t:<10.2f} {result:<12}")
    else:
        print(f"Test image not found: {test_image_path}")


def example_10_error_handling():
    """Contoh 10: Error handling dan edge cases"""
    print("\n" + "=" * 60)
    print("EXAMPLE 10: Error Handling")
    print("=" * 60)

    system = ATMSecuritySystem()

    # Test case 1: File not found
    print("\nTest 1: Non-existent file")
    try:
        image = Image.open("nonexistent.jpg")
    except FileNotFoundError:
        print("✓ Handled: FileNotFoundError caught")

    # Test case 2: Invalid image format
    print("\nTest 2: Invalid image file")
    try:
        with open("invalid.txt", "w") as f:
            f.write("This is not an image")
        image = Image.open("invalid.txt")
    except Exception as e:
        print(f"✓ Handled: {type(e).__name__}")

    # Test case 3: Valid image with edge case
    print("\nTest 3: Processing with edge cases")
    test_image_path = "./datasets/simple/simple1.jpg"
    if Path(test_image_path).exists():
        try:
            image = Image.open(test_image_path)
            allowed, reason, details = system.check_atm_access(image)
            print(f"✓ Successfully processed: {reason}")
        except Exception as e:
            print(f"✗ Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="ATM Security System Examples")
    parser.add_argument(
        "--example",
        type=int,
        choices=range(1, 11),
        help="Run specific example (1-10)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all examples",
    )

    args = parser.parse_args()

    examples = {
        1: example_1_basic_check,
        2: example_2_with_annotation,
        3: example_3_custom_threshold,
        4: example_4_transaction_simulation,
        5: example_5_quick_evaluation,
        6: example_6_detailed_evaluation,
        7: example_7_batch_processing,
        8: example_8_python_integration,
        9: example_9_threshold_comparison,
        10: example_10_error_handling,
    }

    if args.all:
        for example_func in examples.values():
            try:
                example_func()
            except Exception as e:
                print(f"Error in example: {e}")
    elif args.example:
        try:
            examples[args.example]()
        except Exception as e:
            print(f"Error running example: {e}")
    else:
        print("ATM Security System - Example Usage Guide")
        print("\nAvailable examples:")
        print("  1. Basic image check")
        print("  2. Image check with annotation")
        print("  3. Custom threshold (high security)")
        print("  4. ATM transaction simulation")
        print("  5. Quick evaluation")
        print("  6. Detailed evaluation report")
        print("  7. Batch processing")
        print("  8. Python integration")
        print("  9. Threshold comparison")
        print("  10. Error handling")
        print("\nRun specific example:")
        print("  python examples.py --example 1")
        print("\nRun all examples:")
        print("  python examples.py --all")
