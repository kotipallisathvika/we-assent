"""Backend Configuration & Environment Settings."""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SAMPLES_DIR = DATA_DIR / "samples"
OUTPUT_DIR = DATA_DIR / "output"

SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Supported Document Formats
SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp", ".webp"}
SUPPORTED_PDF_EXTENSIONS = {".pdf"}
SUPPORTED_DOCX_EXTENSIONS = {".docx", ".doc"}
SUPPORTED_ALL_EXTENSIONS = (
    SUPPORTED_IMAGE_EXTENSIONS | SUPPORTED_PDF_EXTENSIONS | SUPPORTED_DOCX_EXTENSIONS
)

# Hardware Device Detection
def get_optimal_device() -> bool:
    """Detects if NVIDIA CUDA GPU is available with sufficient memory."""
    try:
        import torch
        if torch.cuda.is_available():
            vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            return vram_gb >= 1.5
    except Exception:
        pass
    return False

USE_GPU = get_optimal_device()
OCR_LANGUAGES = ["te", "en"]  # Bilingual mode handles English names, numbers (e.g. 11,350), and Telugu

# Document Preprocessing & Extraction Constants
DPI_TARGET = 300
ENABLE_DESKEW = True
ENABLE_CONTRAST_ENHANCE = True
PDF_DIGITAL_TEXT_THRESHOLD = 50
DEFAULT_MIN_CONFIDENCE = 0.15

# Sovereign Indian AI (Sarvam AI) & Server Environment Configuration
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "").strip()
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))
TRANSLATION_PROMPT = os.getenv("TRANSLATION_PROMPT", "").strip()

# PostgreSQL Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

