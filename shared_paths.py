from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

DB_DIR = PROJECT_ROOT / "db"
DB_PATH = DB_DIR / "gemini_explainer.db"
DB_URL = f"sqlite:///{DB_PATH.as_posix()}"

STORAGE_DIR = PROJECT_ROOT / "storage"
UPLOADS_DIR = STORAGE_DIR / "uploads"
OUTPUTS_DIR = STORAGE_DIR / "outputs"


def ensure_directories():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)