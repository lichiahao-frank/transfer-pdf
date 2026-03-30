import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TEMP_DIR = Path(tempfile.gettempdir()) / "pdf-converter"
FONTS_DIR = BASE_DIR / "fonts"
STATIC_DIR = BASE_DIR / "static"

MAX_UPLOAD_SIZE_MB = 50
MAX_FILES_PER_BATCH = 30
CLEANUP_INTERVAL_SECONDS = 1800  # 30 minutes
BATCH_TTL_SECONDS = 3600  # 1 hour
DEFAULT_OCR_LANG = "eng"
DEFAULT_DPI = 300
