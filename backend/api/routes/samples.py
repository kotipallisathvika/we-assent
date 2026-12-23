"""Sample demo document endpoints."""

import logging
import mimetypes
from pathlib import Path
from flask import Blueprint, jsonify, request, send_file
from backend.config import SAMPLES_DIR
from backend.services.extractor_service import TeluguExtractorService
from backend.services.legal_agreement_service import is_sale_agreement, translate_sale_agreement

logger = logging.getLogger(__name__)

bp = Blueprint("samples", __name__)
extractor_service = TeluguExtractorService()

SAMPLE_DESCRIPTIONS = {
    "telugu_sale_agreement.docx": "ఆస్తి విక్రయ ఒప్పంద పత్రం (Word Deed - Ready for ₹100 Stamp Export)",
    "telugu_sale_agreement.pdf": "స్థిరాస్తి విక్రయ ఒప్పందం (Scanned / Digital 300 DPI PDF)",
    "telugu_sample.docx": "తెలుగు ఆధునిక వచన పత్రం (Word Document)",
    "telugu_sample.pdf": "తెలుగు పత్రం (High-Resolution Multi-page PDF)",
    "user_news_test.png": "వార్తాపత్రిక క్లిప్పింగ్ (Telugu News Image)",
    "complex_test_document.docx": "క్లిష్టమైన తెలుగు వత్తులు & లీగల్ టెక్స్ట్ (.docx)",
    "complex_test_document.pdf": "కాంప్లెక్స్ ఫాంట్స్ PDF (Font Recovery Auto-Test)",
    "complex_test_image.png": "కాంప్లెక్స్ శాంపిల్ ఇమేజ్ (Image OCR)",
    "telugu_daily_life.docx": "నిత్యజీవిత వ్యాసం (Word Document)",
    "telugu_daily_life.pdf": "నిత్యజీవిత వ్యాసం (PDF Document)",
}


@bp.route("", methods=["GET"])
@bp.route("/", methods=["GET"])
def list_samples():
    """Lists ready-to-test sample files available in data/samples/."""
    items = []
    if not SAMPLES_DIR.exists():
        return jsonify(items)

    for f in sorted(SAMPLES_DIR.iterdir()):
        if f.is_file() and not f.name.startswith("."):
            ext = f.suffix.lower()
            category = "Legal Agreement" if "sale_agreement" in f.name else "General Document"
            desc = SAMPLE_DESCRIPTIONS.get(f.name, f"Sample Telugu {ext.replace('.', '').upper()} file")
            items.append({
                "filename": f.name,
                "size_bytes": f.stat().st_size,
                "extension": ext,
                "category": category,
                "description": desc,
            })
    return jsonify(items)


@bp.route("/<path:filename>/process", methods=["POST"])
def process_sample(filename: str):
    """Processes a chosen sample document directly without manual upload."""
    sample_path = SAMPLES_DIR / filename
    if not sample_path.exists() or not sample_path.is_file():
        return jsonify({"detail": f"Sample file '{filename}' not found."}), 404

    translate_to_english = request.args.get("translate_to_english", "true").lower() in ("true", "1")
    document_mode = request.args.get("document_mode", "sarvam")
    sarvam_api_key = request.args.get("sarvam_api_key") or None

    try:
        res = extractor_service.process(
            sample_path,
            translate_to_english=translate_to_english,
            document_mode=document_mode,
            sarvam_api_key=sarvam_api_key,
            auto_polish=True,
            enable_legal_ai=True,
        )

        full_text = res.get("full_text", "")
        is_legal = is_sale_agreement(full_text)
        legal_data = translate_sale_agreement(full_text) if is_legal else None

        res["is_legal_agreement"] = is_legal
        res["legal_analysis"] = legal_data

        return jsonify(res)

    except ValueError as ve:
        return jsonify({"detail": str(ve)}), 400
    except Exception as e:
        logger.exception(f"[Samples API] Processing failed for '{filename}': {e}")
        return jsonify({"detail": f"Sample processing failed: {str(e)}"}), 500


@bp.route("/<path:filename>/raw", methods=["GET", "HEAD"])
def get_sample_raw_file(filename: str):
    """Serves the raw sample file for browser in-line preview (image or PDF)."""
    sample_path = SAMPLES_DIR / filename
    if not sample_path.exists() or not sample_path.is_file():
        return jsonify({"detail": f"Sample file '{filename}' not found."}), 404

    media_type, _ = mimetypes.guess_type(str(sample_path))
    return send_file(str(sample_path), mimetype=media_type or "application/octet-stream")
