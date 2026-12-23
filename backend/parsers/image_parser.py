"""Parser for image formats (PNG, JPG, JPEG, TIFF, BMP, WebP)."""

from pathlib import Path
from typing import Any, Dict, Union
import numpy as np
from PIL import Image
from backend.utils.preprocessor import ImagePreprocessor

class ImageParser:
    """Processes image files or bytes through preprocessing and Telugu OCR."""

    def __init__(self, ocr_service, preprocessor: ImagePreprocessor):
        self.ocr_service = ocr_service
        self.preprocessor = preprocessor

    def parse(
        self,
        source: Union[str, Path, bytes, np.ndarray, Image.Image],
        enable_deskew: bool = True,
        enable_contrast: bool = True,
        min_confidence: float = 0.20,
        is_handwritten: bool = False,
    ) -> Dict[str, Any]:
        """Runs image enhancement and OCR text extraction."""
        processed_img = self.preprocessor.preprocess(
            source,
            enable_deskew=enable_deskew,
            enable_contrast=enable_contrast,
            is_handwritten=is_handwritten,
        )

        ocr_result = self.ocr_service.extract_text_from_image(
            processed_img,
            min_confidence=min_confidence,
            is_handwritten=is_handwritten,
        )

        return {
            "file_type": "image",
            "extraction_method": "offline_ocr",
            "total_pages": 1,
            "full_text": ocr_result["full_text"],
            "auto_corrections": ocr_result.get("auto_corrections", []),
            "pages": [
                {
                    "page_number": 1,
                    "text": ocr_result["full_text"],
                    "is_scanned": True,
                    "elements": ocr_result["elements"],
                }
            ],
        }
