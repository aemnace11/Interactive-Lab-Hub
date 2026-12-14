from pathlib import Path

# folders
HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
RAW_DIR = DATA_DIR / "raw"        # capture.py saves here, one folder per class
SPLIT_DIR = DATA_DIR / "split"    # split.py builds train/ and val/ here
SCANS_DIR = DATA_DIR / "scans"    # whichbin.py saves every scan here
MODELS_DIR = HERE / "models"
RUNS_DIR = HERE / "runs"
CAMERA_FILE = HERE / "camera.json"

# class -> bin (None = nothing on the plate)
CLASS_BIN = {
    "food": "compost",
    "napkin": "compost",
    "paper": "paper",
    "cardboard": "paper",
    "paper_cup": "paper",
    "carton": "bottles",
    "metal": "bottles",
    "glass": "bottles",
    "plastic_rigid": "bottles",
    "plastic_soft": "trash",
    "foam": "trash",
    "empty": None,
}
EMPTY = "empty"

# bin -> (name on screen, color)
BINS = {
    "compost": ("Compost", (123, 74, 42)),
    "paper": ("Paper", (46, 125, 50)),
    "bottles": ("Bottles & cans", (21, 101, 192)),
    "trash": ("Trash", (70, 70, 70)),
}
FALLBACK_BIN = "trash"

# camera
CAMERA_DEVICE = None              # e.g. "/dev/video0"; None = find the webcam
CAMERA_NAMES = ("c270", "webcam", "uvc")
FRAME_SIZE = (1280, 720)
CROP_CENTER = (0.5, 0.5)          # middle of the square, as a fraction of the frame
CROP_SCALE = 1.0                  # 1.0 = a square as tall as the frame
PHOTO_SIZE = 384                  # saved photo side, pixels
TARGET_GRAY = 100                 # plate brightness the lock aims for (0-255)
POWER_LINE = 2                    # 1 = 50 Hz, 2 = 60 Hz (US)

# model
BASE_MODEL = "yolo26n-cls.pt"
IMGSZ = 224
MODEL_PATH = MODELS_DIR / "whichbin_ncnn_model"
MODEL_PT = MODELS_DIR / "whichbin.pt"      # used when there is no NCNN export

# training
EPOCHS = 25
BATCH = 16
PATIENCE = 8
WORKERS = 2
VAL_SHARE = 0.2                   # share of objects per class held out for val
MIN_OBJECTS = 2                   # classes with fewer objects are skipped

# live scanning
VOTE_FRAMES = 5                   # frames averaged per scan
SURE = 0.80                       # bin confidence needed to answer without asking
EMPTY_SURE = 0.60                 # empty confidence that means nothing is there
PIXEL_DIFF = 20                   # a 64x64 cell changed if any color moved this much
MOVING_CELLS = 8                  # cells changed between frames that mean something is moving
STILL_FRAMES = 12                 # still frames in a row before scanning (about 0.4 s)
CHANGE_CELLS = 25                 # cells changed since the last scan that mean a new item
QUESTION_TIMEOUT = 30             # seconds to wait for a yes/no
SCREEN_ROTATION = 270              # 270 if the PiTFT text is upside down
SWAP_BUTTONS = False              # True if Yes and No land on the wrong buttons

# questions when two classes compete: (yes class, no class) -> question
CLASS_QUESTIONS = {
    ("carton", "cardboard"): "Did it hold a drink or soup?",
    ("napkin", "paper"): "Is it a napkin or paper towel?",
    ("plastic_rigid", "plastic_soft"): "Does it keep its shape when squeezed?",
    ("plastic_rigid", "paper_cup"): "Is the cup plastic?",
    ("foam", "paper_cup"): "Is it made of foam?",
    ("foam", "plastic_rigid"): "Is it made of foam?",
}

# questions when two bins compete: (yes bin, no bin) -> question
BIN_QUESTIONS = {
    ("compost", "paper"): "Any food or grease on it?",
    ("bottles", "paper"): "Is it a can, bottle, jar or carton?",
    ("bottles", "trash"): "Is it hard plastic, metal or glass?",
    ("paper", "trash"): "Is it paper or cardboard?",
    ("compost", "trash"): "Is it food, a napkin or a paper towel?",
    ("compost", "bottles"): "Is it food, a napkin or a paper towel?",
}

# always ask for these classes, even when sure: class -> (question, bin if yes)
ALWAYS_ASK = {
    "cardboard": ("Any food or grease on it?", "compost"),
}
