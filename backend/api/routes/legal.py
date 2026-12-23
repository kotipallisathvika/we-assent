"""Legal agreement intelligence and deed export endpoints."""

import io
from flask import Blueprint, jsonify, request, send_file
from backend.services.legal_agreement_service import (
    generate_english_sale_deed_docx_bytes,
    generate_english_sale_deed_pdf_bytes,
    is_sale_agreement,
    translate_sale_agreement,
)

bp = Blueprint("legal", __name__)


@bp.route("/analyze", methods=["POST"])
def analyze_legal_document():
    """Analyzes Telugu text for Sale Agreement entities (Vendor, Vendee, Sale Price, Boundaries)."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "").strip()
    if not text:
        return jsonify({"detail": "Document text cannot be empty."}), 400

    is_agreement = is_sale_agreement(text)
    if not is_agreement:
        return jsonify({
            "is_legal_agreement": False,
            "agreement_title": "",
            "vendor": {},
            "vendee": {},
            "financials": {},
            "schedule": {},
            "date_info": {},
            "witnesses": [],
            "metadata": {"message": "No sale deed or agreement patterns detected in text."},
        })

    parsed = translate_sale_agreement(text)
    return jsonify({
        "is_legal_agreement": True,
        "agreement_title": parsed.get("agreement_title", "Agreement of Sale / Sale Deed"),
        "vendor": parsed.get("vendor", {}),
        "vendee": parsed.get("vendee", {}),
        "financials": parsed.get("financials", {}),
        "schedule": parsed.get("schedule", {}),
        "date_info": parsed.get("date_info", {}),
        "witnesses": parsed.get("witnesses", []),
        "metadata": parsed.get("metadata", {}),
    })


@bp.route("/export-docx", methods=["POST"])
def export_stamped_docx():
    """Generates an executive ₹100 Indian Stamp Paper Sale Deed in Word (.docx) format."""
    data = request.get_json(silent=True) or {}
    try:
        file_bytes = generate_english_sale_deed_docx_bytes(data)
        return send_file(
            io.BytesIO(file_bytes),
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            as_attachment=True,
            download_name="Stamped_Sale_Deed_English.docx",
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate stamped DOCX: {e}"}), 500


@bp.route("/export-pdf", methods=["POST"])
def export_stamped_pdf():
    """Generates an authentic 2-Page ₹100 Non-Judicial Stamped PDF Deed."""
    data = request.get_json(silent=True) or {}
    try:
        file_bytes = generate_english_sale_deed_pdf_bytes(data)
        return send_file(
            io.BytesIO(file_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="Stamped_Sale_Deed_English.pdf",
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate stamped PDF: {e}"}), 500
