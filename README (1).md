# Aluminum Defect Detection System — Team A

**Camera + AI + Python → Siemens PLC (M0.0)**

Real-time detection of cracks, pits, and scratches on aluminum C-channel profiles
using two USB cameras and a YOLOv8 AI model. When a defect is found, the system
writes `M0.0 = TRUE` to the PLC. Team B (C# + S7.Net) reads that bit and triggers
the alarm and line stop.

---

## Project Structure

```
aluminum_defect_detection/
│
├── detect.py              ← MAIN PROGRAM — run this to start detection
├── train.py               ← Run this once to train the AI model
├── dataset.yaml           ← Tells YOLO where training images are and class names
├── requirements.txt       ← Python packages to install
│
├── src/
│   ├── config.py          ← All settings: PLC IP, camera index, confidence level
│   ├── plc_writer.py      ← Writes M0.0 to PLC / reads M0.1 reset signal
│   ├── camera_stream.py   ← Opens and reads frames from both USB cameras
│   └── __init__.py        ← Makes src/ a Python package (do not delete)
│
├── data/
│   ├── images/
│   │   ├── train/         ← Put training photos here (300–500 defect + 200 good)
│   │   ├── val/           ← Validation photos (20% of total, Roboflow auto-splits)
│   │   └── test/          ← Final test photos (held-out, never used in training)
│   └── labels/
│       ├── train/         ← YOLO .txt label files (exported from Roboflow)
│       ├── val/
│       └── test/
│
├── models/
│   ├── yolov8s.pt         ← Base model (auto-downloaded on first train run)
│   └── trained/           ← best.pt is saved here after training completes
│
└── defect_logs/           ← JPG screenshots auto-saved every time a defect is found
```

---

## What Each File Does

| File | Purpose |
|---|---|
| `detect.py` | Main loop — reads both cameras, runs AI every frame, writes M0.0 to PLC on defect |
| `train.py` | One-time training script — loads photos from `data/`, trains YOLOv8, saves `best.pt` |
| `dataset.yaml` | YOLO config — points to image folders and defines 3 class names: crack, pit, scratch |
| `requirements.txt` | All pip packages needed to run the project |
| `src/config.py` | Single file for all settings — change PLC IP, camera index, confidence threshold here |
| `src/plc_writer.py` | Connects to Siemens S7 PLC via python-snap7 — writes M0.0, reads M0.1 |
| `src/camera_stream.py` | Opens top camera (index 0) and side camera (index 1), returns frames |

---

## Signal Flow — Team A Side

```
Camera (top + side)
       ↓  frame
   YOLOv8 model (detect.py)
       ↓  defect found, confidence > 85%
   plc_writer.py
       ↓  python-snap7
   PLC  M0.0 = TRUE          ← Team B (C# S7.Net) reads this
       ↓  operator presses reset
   PLC  M0.1 = TRUE          ← Team B writes this
       ↓  detect.py reads M0.1
   M0.0 cleared → line restarts
```

---

## Run Procedure

### Step 1 — Install packages (run once)

```bash
pip install -r requirements.txt
```

### Step 2 — Edit settings in `src/config.py`

Open `src/config.py` and set:

```python
PLC_IP_ADDRESS   = "192.168.0.10"   # your PLC IP address
CAMERA_TOP_INDEX  = 0               # USB index of top camera
CAMERA_SIDE_INDEX = 1               # USB index of side camera
CONFIDENCE_THRESHOLD = 0.85         # raise to 0.90 if too many false alarms
```

### Step 3 — Collect and label training photos

1. Take **300–500 photos** of defective aluminum pieces (cracks, pits, scratches)
2. Take **200 photos** of good pieces with no defects
3. Upload all photos to [roboflow.com](https://roboflow.com) (free account)
4. Draw bounding boxes around each defect, label as: `crack` / `pit` / `scratch`
5. Good photos need **no labels** — leave the label file blank
6. Export dataset → **YOLOv8 format** → download ZIP
7. Extract the ZIP so images land in `data/images/` and labels in `data/labels/`

### Step 4 — Train the AI model

```bash
python train.py
```

- Training takes **1–3 hours** on a laptop CPU
- When complete, check the printed `mAP@50` value
- **Target: mAP ≥ 85%**
- If below 85% → collect more labeled crack photos and run `train.py` again
- Copy the output `best.pt` to `models/trained/best.pt`

> To improve accuracy: switch `BASE_MODEL = "yolov8m.pt"` in `train.py` (slower but more accurate, requires more RAM)

### Step 5 — Run live detection

```bash
python detect.py
```

- Two camera windows open side by side
- Red bounding box appears when a defect is detected
- `M0.0 = TRUE` is written to the PLC automatically
- Team B alarm triggers within 2 seconds
- After operator presses physical reset → Team B writes `M0.1 = TRUE` → line restarts
- Press `Q` to quit cleanly

---

## Defect Classes

| Class | Where it appears | Which camera |
|---|---|---|
| `crack` | Surface and edges | Top + Side |
| `pit` | Small holes on surface | Top |
| `scratch` | Along extrusion direction | Top |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Camera not opening | Check USB cable, try swapping `CAMERA_TOP_INDEX` / `CAMERA_SIDE_INDEX` in config.py |
| PLC connection failed | Confirm PLC IP, check network cable, make sure PC and PLC are on same subnet |
| Too many false alarms | Raise `CONFIDENCE_THRESHOLD` from `0.85` to `0.90` in config.py |
| Real cracks not detected | Lower threshold to `0.80`, or collect more crack photos and retrain |
| `best.pt` not found | Run `train.py` first, then copy output weights to `models/trained/best.pt` |
| Low mAP after training | Switch to `yolov8m.pt` in train.py and retrain with more labeled images |

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| ultralytics | ≥ 8.0 | YOLOv8 model — detection and training |
| opencv-python | ≥ 4.8 | Camera capture and image display |
| python-snap7 | ≥ 1.3 | Siemens S7 PLC communication (M0.0 / M0.1) |
| Pillow | ≥ 10.0 | Image saving for defect logs |

---

## Team Boundary

| What | Team A (this repo) | Team B (C# repo) |
|---|---|---|
| Language | Python | C# |
| PLC library | python-snap7 | S7.Net |
| Writes to PLC | `M0.0 = TRUE` on defect | `M0.1 = TRUE` on reset |
| Reads from PLC | `M0.1` (reset signal) | `M0.0` (crack signal) |
| Hardware | 2× USB cameras, LED lights | Buzzer, reset button, HMI |
