from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / ".analysis_data"
REPORTS_DIR = DATA_DIR / "reports"
HISTORY_FILE = DATA_DIR / "history.jsonl"

SUPPORTED_VIDEO_FORMATS = (".mp4", ".avi", ".mov", ".mkv", ".mts", ".webm")
MAX_UPLOAD_SIZE_MB = 200

MODEL_OPTIONS = {
    "EFFICIENTB0": "Frame-wise EfficientNet-B0 classifier using a compatible checkpoint.",
}
