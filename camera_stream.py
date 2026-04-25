# =============================================================================
# camera_stream.py  —  Camera handler for both top and side cameras
# =============================================================================

import cv2
import logging
from src.config import (
    CAMERA_TOP_INDEX, CAMERA_SIDE_INDEX,
    CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS,
)

logger = logging.getLogger(__name__)


class CameraStream:
    """
    Opens and manages a single USB camera.
    Use one instance for top camera, one for side camera.
    """

    def __init__(self, camera_index: int, name: str):
        self.index = camera_index
        self.name = name
        self.cap = None

    def open(self) -> bool:
        self.cap = cv2.VideoCapture(self.index)
        if not self.cap.isOpened():
            logger.error(f"Camera '{self.name}' (index {self.index}) could not open")
            return False
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS,          CAMERA_FPS)
        logger.info(f"Camera '{self.name}' opened at {CAMERA_WIDTH}x{CAMERA_HEIGHT}")
        return True

    def read_frame(self):
        """Returns (success, frame). Frame is BGR numpy array."""
        if self.cap is None or not self.cap.isOpened():
            return False, None
        return self.cap.read()

    def release(self):
        if self.cap is not None:
            self.cap.release()
            logger.info(f"Camera '{self.name}' released")


def open_both_cameras():
    """
    Opens top and side cameras.
    Returns (top_cam, side_cam) — both are CameraStream instances.
    Exits if either camera fails to open.
    """
    top  = CameraStream(CAMERA_TOP_INDEX,  name="top")
    side = CameraStream(CAMERA_SIDE_INDEX, name="side")

    if not top.open():
        raise RuntimeError("Top camera failed to open. Check USB connection.")
    if not side.open():
        top.release()
        raise RuntimeError("Side camera failed to open. Check USB connection.")

    return top, side
