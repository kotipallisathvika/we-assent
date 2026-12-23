"""Backend business services."""

from backend.services.ocr_service import TeluguOCRService
from backend.services.extractor_service import TeluguExtractorService
from backend.services.translation_service import TranslationService
from backend.services.sarvam_service import SarvamService
from backend.services.legal_agreement_service import (
    is_sale_agreement,
    translate_sale_agreement,
    generate_english_sale_deed_pdf_bytes,
    generate_english_sale_deed_docx_bytes,
)

__all__ = [
    "TeluguOCRService",
    "TeluguExtractorService",
    "TranslationService",
    "SarvamService",
    "is_sale_agreement",
    "translate_sale_agreement",
    "generate_english_sale_deed_pdf_bytes",
    "generate_english_sale_deed_docx_bytes",
]
