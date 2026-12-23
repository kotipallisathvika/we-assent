"""Telugu & Native Language Document Content Extraction Backend Package."""

def __getattr__(name: str):
    """Lazy imports to prevent circular and heavy dependencies on package load."""
    if name == "TeluguExtractorService":
        from backend.services.extractor_service import TeluguExtractorService
        return TeluguExtractorService
    if name == "TeluguOCRService":
        from backend.services.ocr_service import TeluguOCRService
        return TeluguOCRService
    if name == "SarvamService":
        from backend.services.sarvam_service import SarvamService
        return SarvamService
    if name == "TranslationService":
        from backend.services.translation_service import TranslationService
        return TranslationService
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "TeluguExtractorService",
    "TeluguOCRService",
    "TranslationService",
    "SarvamService",
]
