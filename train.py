# =============================================================================
# train.py  —  Train the YOLOv8 model on aluminum defect images
#
# Run:   python train.py
# Time:  1-3 hours on CPU laptop (no GPU)
# Goal:  mAP above 85% — if not, collect more images and run again
# =============================================================================

from ultralytics import YOLO
import os

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
BASE_MODEL   = "yolov8s.pt"    # download automatically on first run
DATA_CONFIG  = "dataset.yaml"
EPOCHS       = 100
IMAGE_SIZE   = 640
BATCH_SIZE   = 8               # reduce to 4 if laptop RAM is low
OUTPUT_DIR   = "models/trained"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def train():
    print("=" * 60)
    print("Starting YOLOv8 training for aluminum defect detection")
    print(f"  Base model : {BASE_MODEL}")
    print(f"  Dataset    : {DATA_CONFIG}")
    print(f"  Epochs     : {EPOCHS}")
    print(f"  Image size : {IMAGE_SIZE}")
    print("=" * 60)

    model = YOLO(BASE_MODEL)

    results = model.train(
        data      = DATA_CONFIG,
        epochs    = EPOCHS,
        imgsz     = IMAGE_SIZE,
        batch     = BATCH_SIZE,
        name      = "defect_detector",
        project   = OUTPUT_DIR,
        patience  = 20,         # stop early if no improvement for 20 epochs
        save      = True,
        plots     = True,
    )

    # ---------------------------------------------------------------------------
    # Print final accuracy
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Training complete.")
    print(f"Results saved to: {OUTPUT_DIR}/defect_detector/")
    print(f"Best model:       {OUTPUT_DIR}/defect_detector/weights/best.pt")

    metrics = results.results_dict
    map50 = metrics.get("metrics/mAP50(B)", 0)
    print(f"\nmAP@50 = {map50:.2%}")

    if map50 >= 0.85:
        print("SUCCESS — accuracy target met (>= 85%)")
        print("Next step: copy best.pt to models/trained/best.pt")
    else:
        print("WARNING — accuracy below 85%")
        print("Action required: collect more labeled images and retrain")
        print("  - Add more 'crack' photos (most important defect)")
        print("  - Vary lighting angles in photos")
        print("  - Switch to yolov8m.pt for better accuracy")

    print("=" * 60)


if __name__ == "__main__":
    train()
