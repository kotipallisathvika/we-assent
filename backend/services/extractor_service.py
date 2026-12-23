"""Backend Extractor Service coordinating document parsers, preprocessor, and OCR."""

import json
import logging
from pathlib import Path
import time
from typing import Any, Dict, Optional, Union

from backend.config import (
    DEFAULT_MIN_CONFIDENCE,
    OUTPUT_DIR,
    SUPPORTED_ALL_EXTENSIONS,
    SUPPORTED_DOCX_EXTENSIONS,
    SUPPORTED_IMAGE_EXTENSIONS,
    SUPPORTED_PDF_EXTENSIONS,
    USE_GPU,
)
from backend.parsers.docx_parser import DocxParser
from backend.parsers.image_parser import ImageParser
from backend.parsers.pdf_parser import PDFParser
from backend.services.ocr_service import TeluguOCRService
from backend.services.sarvam_service import SarvamService
from backend.services.translation_service import TranslationService
from backend.utils.preprocessor import ImagePreprocessor
from backend.utils.unicode_cleaner import detect_and_mark_unclear_words

logger = logging.getLogger(__name__)


class TeluguExtractorService:
    """Core backend service for processing documents across all formats."""

    def __init__(self, use_gpu: bool = USE_GPU):
        self.use_gpu = use_gpu
        self._ocr_service: Optional[TeluguOCRService] = None
        self._preprocessor: Optional[ImagePreprocessor] = None
        self._docx_parser: Optional[DocxParser] = None
        self._pdf_parser: Optional[PDFParser] = None
        self._image_parser: Optional[ImageParser] = None
        self._translation_service: Optional[TranslationService] = None
        self._sarvam_service: Optional[SarvamService] = None

    @property
    def sarvam_service(self) -> SarvamService:
        if self._sarvam_service is None:
            self._sarvam_service = SarvamService()
        return self._sarvam_service

    @property
    def translation_service(self) -> TranslationService:
        if self._translation_service is None:
            self._translation_service = TranslationService()
        return self._translation_service

    @property
    def preprocessor(self) -> ImagePreprocessor:
        if self._preprocessor is None:
            self._preprocessor = ImagePreprocessor()
        return self._preprocessor

    @property
    def ocr_service(self) -> TeluguOCRService:
        if self._ocr_service is None:
            self._ocr_service = TeluguOCRService(use_gpu=self.use_gpu)
        return self._ocr_service

    @property
    def docx_parser(self) -> DocxParser:
        if self._docx_parser is None:
            self._docx_parser = DocxParser()
        return self._docx_parser

    @property
    def pdf_parser(self) -> PDFParser:
        if self._pdf_parser is None:
            self._pdf_parser = PDFParser(self.ocr_service, self.preprocessor)
        return self._pdf_parser

    @property
    def image_parser(self) -> ImageParser:
        if self._image_parser is None:
            self._image_parser = ImageParser(self.ocr_service, self.preprocessor)
        return self._image_parser

    def _parse_locally(
        self,
        ext: str,
        file_data: Union[Path, bytes],
        enable_deskew: bool = True,
        enable_contrast: bool = True,
        min_confidence: float = DEFAULT_MIN_CONFIDENCE,
        force_ocr: bool = False,
        is_hw: bool = False,
    ) -> Dict[str, Any]:
        """Parses PDF or Image documents using local offline parsers."""
        if ext in SUPPORTED_PDF_EXTENSIONS:
            return self.pdf_parser.parse(
                file_data,
                enable_deskew=enable_deskew,
                enable_contrast=enable_contrast,
                min_confidence=min_confidence,
                force_ocr=force_ocr or is_hw,
                is_handwritten=is_hw,
            )
        elif ext in SUPPORTED_IMAGE_EXTENSIONS:
            return self.image_parser.parse(
                file_data,
                enable_deskew=enable_deskew,
                enable_contrast=enable_contrast,
                min_confidence=min_confidence,
                is_handwritten=is_hw,
            )
        raise ValueError(f"Unsupported file extension for local parser: {ext}")

    def process(
        self,
        source: Union[str, Path, bytes],
        filename: Optional[str] = None,
        output_dir: Optional[Union[str, Path]] = None,
        enable_deskew: bool = True,
        enable_contrast: bool = True,
        min_confidence: float = DEFAULT_MIN_CONFIDENCE,
        translate_to_english: bool = False,
        translation_method: str = "auto",
        auto_polish: bool = True,
        force_ocr: bool = False,
        enable_legal_ai: bool = True,
        document_mode: str = "sarvam",  # 'sarvam' (High Accuracy) or 'local' (EasyOCR + MarianMT)
        sarvam_api_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Extracts content from a file path or in-memory byte stream."""
        if sarvam_api_key:
            self.sarvam_service.set_api_key(sarvam_api_key)

        if isinstance(source, (str, Path)):
            path = Path(source).resolve()
            if not path.exists():
                raise FileNotFoundError(f"File not found: {path}")
            fname = path.name
            stem = path.stem
            ext = path.suffix.lower()
            file_data = path
        elif isinstance(source, bytes):
            if not filename:
                raise ValueError("Filename must be provided when passing bytes.")
            fname = filename
            stem = Path(filename).stem
            ext = Path(filename).suffix.lower()
            file_data = source
        else:
            raise TypeError(f"Unsupported source type: {type(source)}")

        if ext not in SUPPORTED_ALL_EXTENSIONS:
            raise ValueError(
                f"Unsupported format '{ext}'. Supported: {', '.join(sorted(SUPPORTED_ALL_EXTENSIONS))}"
            )

        start_time = time.time()

        use_sarvam = bool(document_mode == "sarvam" and self.sarvam_service.is_available())
        is_hw = bool(document_mode == "handwritten")

        # Route extraction based on user mode
        sarvam_failed = False
        if ext in SUPPORTED_DOCX_EXTENSIONS:
            result = self.docx_parser.parse(file_data)
        elif use_sarvam:
            content_type = "handwritten" if (is_hw or ext in SUPPORTED_IMAGE_EXTENSIONS) else "mixed"
            try:
                result = self.sarvam_service.digitise_document(
                    file_data,
                    filename=fname,
                    content_type=content_type,
                    language="te-IN",
                )
            except Exception as sarvam_err:
                logger.warning(
                    f"[ExtractorService] Sarvam AI processing failed for '{fname}': {sarvam_err}. "
                    "Automatically falling back to local extraction engine..."
                )
                sarvam_failed = True
                result = self._parse_locally(
                    ext=ext,
                    file_data=file_data,
                    enable_deskew=enable_deskew,
                    enable_contrast=enable_contrast,
                    min_confidence=min_confidence,
                    force_ocr=force_ocr,
                    is_hw=is_hw,
                )
                result["sarvam_fallback"] = True
                result["sarvam_notice"] = f"Sarvam AI was unavailable ({str(sarvam_err)}). Extracted using local engine."
        elif ext in SUPPORTED_PDF_EXTENSIONS or ext in SUPPORTED_IMAGE_EXTENSIONS:
            result = self._parse_locally(
                ext=ext,
                file_data=file_data,
                enable_deskew=enable_deskew,
                enable_contrast=enable_contrast,
                min_confidence=min_confidence,
                force_ocr=force_ocr,
                is_hw=is_hw,
            )
        else:
            raise ValueError(f"Unhandled extension: {ext}")

        elapsed = round(time.time() - start_time, 2)
        result["file_name"] = fname
        result["processing_time_seconds"] = elapsed
        result["hardware_accelerated"] = self.use_gpu
        result["document_mode"] = "local_fallback" if sarvam_failed else ("sarvam" if use_sarvam else "local")

        # Detect and mark unclear words requiring human review
        clean_ft, unclear_words = detect_and_mark_unclear_words(result.get("full_text", ""))
        result["full_text"] = clean_ft
        result["unclear_words"] = unclear_words

        # Save to output folder
        target_dir = Path(output_dir) if output_dir else OUTPUT_DIR
        target_dir.mkdir(parents=True, exist_ok=True)

        txt_file = target_dir / f"{stem}_extracted.txt"
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(result["full_text"])

        # Optional English Translation
        if translate_to_english and result.get("full_text"):
            trans_method = "sarvam" if (use_sarvam and not sarvam_failed) else "local"
            trans_res = self.translation_service.translate_text(
                result["full_text"],
                method=trans_method,
                auto_polish=auto_polish,
                enable_legal_ai=enable_legal_ai,
            )
            result["translation"] = trans_res
            if trans_res.get("unclear_words"):
                for uw in trans_res["unclear_words"]:
                    if uw not in result["unclear_words"]:
                        result["unclear_words"].append(uw)
            en_txt_file = target_dir / f"{stem}_english_translation.txt"
            with open(en_txt_file, "w", encoding="utf-8") as f:
                f.write(trans_res["translated_text"])
            result["translation_txt_path"] = str(en_txt_file)

        json_file = target_dir / f"{stem}_metadata.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        result["txt_path"] = str(txt_file)
        result["json_path"] = str(json_file)

        return result
