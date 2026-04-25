# =============================================================================
# config.py  —  Project settings for Aluminum Defect Detection System
# Team A: Camera + AI + Python
# =============================================================================

# --- PLC Network Settings ---
PLC_IP_ADDRESS   = "192.168.0.10"   # Change to your Siemens PLC IP address
PLC_RACK         = 0
PLC_SLOT         = 1

# --- PLC Memory Bits ---
# M0.0 = crack detected  (Team A writes TRUE, Team B reads)
# M0.1 = operator reset  (Team B writes TRUE, Team A reads to restart)
PLC_CRACK_BIT_DB     = 0     # Merker byte number
PLC_CRACK_BIT_OFFSET = 0     # Bit position in the byte (bit 0 of MB0 = M0.0)
PLC_RESET_BIT_DB     = 0
PLC_RESET_BIT_OFFSET = 1     # bit 1 of MB0 = M0.1

# --- Camera Settings ---
CAMERA_TOP_INDEX  = 0         # USB index for top camera (surface defects)
CAMERA_SIDE_INDEX = 1         # USB index for side camera (edge cracks)
CAMERA_WIDTH      = 1280
CAMERA_HEIGHT     = 720
CAMERA_FPS        = 30

# --- AI Model Settings ---
MODEL_PATH        = "models/trained/best.pt"
CONFIDENCE_THRESHOLD = 0.85   # 85% — increase to 0.90 if false positives occur
DEFECT_CLASSES    = ["crack", "pit", "scratch"]  # must match dataset.yaml names

# --- Logging ---
LOG_FOLDER        = "defect_logs"
SAVE_DEFECT_IMAGE = True      # saves a screenshot every time defect is found
