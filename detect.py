# =============================================================================
# detect.py  —  Main detection program for Aluminum Defect Detection System
# Team A — Camera + AI + Python → writes M0.0 to PLC
#
# Run:  python detect.py
# Keys: Q = quit   (manual stop)
# =============================================================================

import cv2
import logging
import os
import time
from datetime import datetime
from ultralytics import YOLO

from src.config import (
    MODEL_PATH, CONFIDENCE_THRESHOLD,
    DEFECT_CLASSES, LOG_FOLDER, SAVE_DEFECT_IMAGE,
)
from src.camera_stream import open_both_cameras
from src.plc_writer import PLCWriter

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

os.makedirs(LOG_FOLDER, exist_ok=True)


# ---------------------------------------------------------------------------
# Draw detections on a frame
# ---------------------------------------------------------------------------
def annotate_frame(frame, results, camera_label: str):
    """Draw bounding boxes and labels on the frame."""
    defects_found = []
    for box in results[0].boxes:
        confidence = float(box.conf[0])
        class_id   = int(box.cls[0])
        class_name = results[0].names[class_id]

        if confidence < CONFIDENCE_THRESHOLD:
            continue
        if class_name not in DEFECT_CLASSES:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        label = f"{class_name} {confidence:.0%}"
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
        cv2.putText(frame, label, (x1, y1 - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        defects_found.append((class_name, confidence))

    cv2.putText(frame, camera_label, (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    return frame, defects_found


# ---------------------------------------------------------------------------
# Save defect image to log folder
# ---------------------------------------------------------------------------
def save_defect_log(frame_top, frame_side, defect_info: list):
    if not SAVE_DEFECT_IMAGE:
        return
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    top_path  = os.path.join(LOG_FOLDER, f"{timestamp}_top.jpg")
    side_path = os.path.join(LOG_FOLDER, f"{timestamp}_side.jpg")
    cv2.imwrite(top_path,  frame_top)
    cv2.imwrite(side_path, frame_side)
    logger.info(f"Defect saved: {top_path}  |  defects={defect_info}")


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def main():
    logger.info("Loading AI model...")
    model = YOLO(MODEL_PATH)
    logger.info(f"Model loaded: {MODEL_PATH}")

    logger.info("Opening cameras...")
    top_cam, side_cam = open_both_cameras()

    logger.info("Connecting to PLC...")
    plc = PLCWriter()
    plc.connect()

    line_stopped = False
    logger.info("Detection started. Press Q to quit.")

    try:
        while True:
            ret_top,  frame_top  = top_cam.read_frame()
            ret_side, frame_side = side_cam.read_frame()

            if not ret_top or not ret_side:
                logger.warning("Camera frame dropped — retrying...")
                time.sleep(0.05)
                continue

            # -------------------------------------------------------------------
            # Run AI on both frames
            # -------------------------------------------------------------------
            results_top  = model(frame_top,  verbose=False)
            results_side = model(frame_side, verbose=False)

            frame_top,  defects_top  = annotate_frame(frame_top,  results_top,  "CAM-TOP")
            frame_side, defects_side = annotate_frame(frame_side, results_side, "CAM-SIDE")

            all_defects = defects_top + defects_side

            # -------------------------------------------------------------------
            # Defect detected → stop line
            # -------------------------------------------------------------------
            if all_defects and not line_stopped:
                line_stopped = True
                logger.warning(f"DEFECT DETECTED: {all_defects}")
                plc.write_crack_detected(True)   # M0.0 = TRUE — Team B reads this
                save_defect_log(frame_top, frame_side, all_defects)

                # Add warning overlay on display frames
                for f in [frame_top, frame_side]:
                    cv2.putText(f, "DEFECT — LINE STOPPED", (10, 65),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 0, 255), 3)

            # -------------------------------------------------------------------
            # Wait for operator reset — reads M0.1 written by Team B (C#)
            # -------------------------------------------------------------------
            if line_stopped:
                reset = plc.read_reset_signal()
                if reset:
                    line_stopped = False
                    plc.clear_crack_and_reset()
                    logger.info("Operator reset received — line restarting")

            # -------------------------------------------------------------------
            # Show live video windows
            # -------------------------------------------------------------------
            combined = cv2.hconcat([frame_top, frame_side])
            cv2.imshow("Aluminum Defect Detection — Team A", combined)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                logger.info("Q pressed — shutting down")
                break

    finally:
        top_cam.release()
        side_cam.release()
        plc.write_crack_detected(False)
        plc.disconnect()
        cv2.destroyAllWindows()
        logger.info("System stopped cleanly")


if __name__ == "__main__":
    main()
