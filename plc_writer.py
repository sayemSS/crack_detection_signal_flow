# =============================================================================
# plc_writer.py  —  Siemens PLC communication using python-snap7
# Writes M0.0 = TRUE when defect detected
# Reads  M0.1 to check if operator has reset the line
# =============================================================================

import snap7
from snap7.util import set_bool, get_bool
import logging
from src.config import (
    PLC_IP_ADDRESS, PLC_RACK, PLC_SLOT,
    PLC_CRACK_BIT_DB, PLC_CRACK_BIT_OFFSET,
    PLC_RESET_BIT_DB, PLC_RESET_BIT_OFFSET,
)

logger = logging.getLogger(__name__)


class PLCWriter:
    """
    Handles read/write communication with the Siemens S7 PLC.
    Uses Merker (M) bits — no DB needed.
    M0.0 = crack signal sent by Team A (this class)
    M0.1 = reset signal sent by Team B (read by this class)
    """

    def __init__(self):
        self.client = snap7.client.Client()
        self.connected = False

    def connect(self):
        try:
            self.client.connect(PLC_IP_ADDRESS, PLC_RACK, PLC_SLOT)
            self.connected = True
            logger.info(f"PLC connected at {PLC_IP_ADDRESS}")
        except Exception as e:
            self.connected = False
            logger.error(f"PLC connection failed: {e}")

    def disconnect(self):
        if self.connected:
            self.client.disconnect()
            self.connected = False
            logger.info("PLC disconnected")

    def write_crack_detected(self, value: bool):
        """
        Write M0.0 = True (defect found) or False (line clear).
        Team B (C# S7.Net) reads this bit to trigger alarm.
        """
        if not self.connected:
            logger.warning("PLC not connected — cannot write M0.0")
            return
        try:
            data = self.client.mb_read(PLC_CRACK_BIT_DB, 1)  # read 1 byte from MB0
            set_bool(data, 0, PLC_CRACK_BIT_OFFSET, value)
            self.client.mb_write(PLC_CRACK_BIT_DB, data)
            logger.info(f"M0.{PLC_CRACK_BIT_OFFSET} = {value}")
        except Exception as e:
            logger.error(f"Failed to write M0.0: {e}")

    def read_reset_signal(self) -> bool:
        """
        Read M0.1 — returns True if operator has pressed reset button.
        Team B (C#) writes M0.1 = True after operator acknowledges alarm.
        """
        if not self.connected:
            return False
        try:
            data = self.client.mb_read(PLC_RESET_BIT_DB, 1)
            return get_bool(data, 0, PLC_RESET_BIT_OFFSET)
        except Exception as e:
            logger.error(f"Failed to read M0.1: {e}")
            return False

    def clear_crack_and_reset(self):
        """
        After operator resets: clear M0.0 so Team B stops alarm.
        """
        self.write_crack_detected(False)
        logger.info("Crack signal cleared — line ready to restart")
