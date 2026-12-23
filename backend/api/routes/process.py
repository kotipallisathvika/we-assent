"""Document upload, OCR, extraction, and pipeline processing endpoint."""

import logging
import os
from pathlib import Path
from flask import Blueprint, jsonify, request
from backend.config import SUPPORTED_ALL_EXTENSIONS
from backend.db.database import get_db_session
from backend.db.repository import save_document
from backend.services.extractor_service import TeluguExtractorService
from backend.services.legal_agreement_service import is_sale_agreement, translate_sale_agreement

logger = logging.getLogger(__name__)

bp = Blueprint("process", __name__)
extractor_service = TeluguExtractorService()


def parse_bool(val, default=True) -> bool:
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    return str(val).lower() in ("true", "1", "yes")


@bp.route("", methods=["POST"])
@bp.route("/", methods=["POST"])
def process_document_file():
    """Processes an uploaded document file: extracts text, applies OCR/Sarvam AI, and performs neural translation."""
    if "file" not in request.files:
        return jsonify({"detail": "No file uploaded. Please include 'file' in multipart/form-data."}), 400

    uploaded_file = request.files["file"]
    original_filename = uploaded_file.filename or "uploaded_document"
    ext = Path(original_filename).suffix.lower()

    if ext not in SUPPORTED_ALL_EXTENSIONS:
        return jsonify({
            "detail": f"Unsupported file format '{ext}'. Supported formats: {', '.join(sorted(SUPPORTED_ALL_EXTENSIONS))}"
        }), 400

    translate_to_english = parse_bool(request.form.get("translate_to_english"), True)
    document_mode = request.form.get("document_mode", "sarvam")
    translation_method = request.form.get("translation_method", "auto")
    force_ocr = parse_bool(request.form.get("force_ocr"), False)
    enable_deskew = parse_bool(request.form.get("enable_deskew"), True)
    enable_contrast = parse_bool(request.form.get("enable_contrast"), True)

    sarvam_form_key = request.form.get("sarvam_api_key")
    sarvam_header_key = request.headers.get("X-Sarvam-Key")
    effective_sarvam_key = (sarvam_form_key or sarvam_header_key or os.getenv("SARVAM_API_KEY", "")).strip()

    try:
        file_bytes = uploaded_file.read()
        if not file_bytes:
            return jsonify({"detail": "Uploaded file is empty."}), 400

        res = extractor_service.process(
            source=file_bytes,
            filename=original_filename,
            enable_deskew=enable_deskew,
            enable_contrast=enable_contrast,
            translate_to_english=translate_to_english,
            translation_method=translation_method,
            force_ocr=force_ocr,
            document_mode=document_mode,
            sarvam_api_key=effective_sarvam_key or None,
            auto_polish=True,
            enable_legal_ai=True,
        )

        full_text = res.get("full_text", "")
        is_legal = is_sale_agreement(full_text)
        legal_data = translate_sale_agreement(full_text) if is_legal else None

        res["is_legal_agreement"] = is_legal
        res["legal_analysis"] = legal_data

        with get_db_session() as db:
            if db:
                saved_rec = save_document(db, res)
                if saved_rec:
                    res["database_id"] = saved_rec.id

        return jsonify(res)

    except ValueError as ve:
        logger.warning(f"[Process API] Bad Request for '{original_filename}': {ve}")
        return jsonify({"detail": str(ve)}), 400
    except Exception as e:
        logger.exception(f"[Process API] Unexpected error processing '{original_filename}': {e}")
        return jsonify({"detail": f"Document processing failed: {str(e)}"}), 500
