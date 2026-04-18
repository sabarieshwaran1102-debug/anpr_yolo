import os, base64, logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output_steps"
MODELS_DIR = BASE_DIR.parent / "models"
DEFAULT_MODEL_PATH = os.environ.get("YOLO_MODEL_PATH", str(MODELS_DIR / "best.pt"))

def get_model_path():
    path = os.environ.get("YOLO_MODEL_PATH", DEFAULT_MODEL_PATH)
    if not os.path.exists(path):
        raise RuntimeError(f"YOLOv8 model not found: {path}\nSet YOLO_MODEL_PATH in backend/.env")
    return path

def get_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return str(OUTPUT_DIR)

def image_to_base64(image_path):
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except:
        return ""

def ensure_dirs():
    for d in [OUTPUT_DIR, MODELS_DIR, BASE_DIR / "database"]:
        d.mkdir(parents=True, exist_ok=True)
