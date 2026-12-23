"""Report and archive export endpoints (DOCX, PDF, batch ZIP, batch PDF)."""

import csv
import io
from pathlib import Path
import zipfile
from flask import Blueprint, jsonify, request, send_file
from backend.utils.docx_exporter import generate_docx_export
from backend.utils.pdf_exporter import (
    generate_combined_batch_pdf_report,
    generate_pdf_report,
    generate_single_text_pdf,
)

bp = Blueprint("export", __name__)


@bp.route("/docx", methods=["POST"])
def export_general_docx():
    """Generates an executive bilingual Word (.docx) report with summary metadata and sentence mappings."""
    payload = request.get_json(silent=True) or {}
    filename = payload.get("filename", "document_report")
    text = payload.get("text", "")
    metadata = payload.get("metadata", {})
    translation = payload.get("translation")

    try:
        file_bytes = generate_docx_export(
            filename=filename,
            text=text,
            metadata=metadata,
            translation=translation,
        )
        safe_fname = filename.replace(" ", "_")
        if not safe_fname.endswith(".docx"):
            safe_fname = f"{safe_fname}_Report.docx"

        return send_file(
            io.BytesIO(file_bytes),
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            as_attachment=True,
            download_name=safe_fname,
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate Word document: {str(e)}"}), 500


@bp.route("/pdf", methods=["POST"])
def export_general_pdf():
    """Generates an executive bilingual PDF (.pdf) report with summary metadata and sentence mappings."""
    payload = request.get_json(silent=True) or {}
    filename = payload.get("filename", "document_report")
    text = payload.get("text", "")
    metadata = payload.get("metadata", {})
    translation = payload.get("translation")

    try:
        file_bytes = generate_pdf_report(
            filename=filename,
            text=text,
            metadata=metadata,
            translation=translation,
        )
        safe_fname = filename.replace(" ", "_")
        if not safe_fname.endswith(".pdf"):
            safe_fname = f"{safe_fname}_Report.pdf"

        return send_file(
            io.BytesIO(file_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=safe_fname,
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate PDF document: {str(e)}"}), 500


@bp.route("/single-pdf", methods=["POST"])
def export_single_text_pdf():
    """Generates a standalone formatted PDF (.pdf) for either source or translation."""
    payload = request.get_json(silent=True) or {}
    title = payload.get("title", "Document")
    text = payload.get("text", "")
    language = payload.get("language", "en")

    try:
        file_bytes = generate_single_text_pdf(
            title=title,
            text=text,
            language=language,
        )
        safe_fname = f"{title.replace(' ', '_')}.pdf"
        return send_file(
            io.BytesIO(file_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=safe_fname,
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate standalone PDF: {str(e)}"}), 500


@bp.route("/batch-zip", methods=["POST"])
def export_batch_zip():
    """Packages multiple processed documents into a structured ZIP archive with text files, translations, and a summary CSV."""
    payload = request.get_json(silent=True) or {}
    items = payload.get("items", [])
    zip_name = payload.get("zip_name", "we_assent_batch_export.zip")

    try:
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            # 1. Summary CSV
            csv_buffer = io.StringIO()
            csv_writer = csv.writer(csv_buffer)
            csv_writer.writerow([
                "Index",
                "Filename",
                "Status",
                "Engine",
                "Pages",
                "Processing Time (s)",
                "Source Word Count",
                "Translated Word Count",
            ])

            for idx, item in enumerate(items, start=1):
                fname = item.get("filename", f"doc_{idx}")
                stem = Path(fname).stem
                src_text = item.get("source_text", "")
                trg_text = item.get("translated_text", "")
                src_words = len(src_text.split()) if src_text else 0
                trg_words = len(trg_text.split()) if trg_text else 0

                csv_writer.writerow([
                    idx,
                    fname,
                    item.get("status", "completed"),
                    item.get("engine", "Offline Engine"),
                    item.get("pages", 1),
                    item.get("processing_time", 0.0),
                    src_words,
                    trg_words,
                ])

                if src_text:
                    zip_file.writestr(f"documents/{stem}_source_telugu.txt", src_text)
                if trg_text:
                    zip_file.writestr(f"documents/{stem}_english_translation.txt", trg_text)

                if src_text or trg_text:
                    bilingual_text = (
                        f"=== TELUGU SOURCE ({fname}) ===\n\n{src_text}\n\n"
                        f"=== ENGLISH TRANSLATION ===\n\n{trg_text}\n"
                    )
                    zip_file.writestr(f"documents/{stem}_bilingual.txt", bilingual_text)

            zip_file.writestr("batch_summary_report.csv", csv_buffer.getvalue().encode("utf-8-sig"))

            readme_text = (
                "We Assent - Batch Processing Archive\n"
                "====================================\n\n"
                f"Total Processed Documents: {len(items)}\n"
                "Directory Structure:\n"
                "  - documents/             : Individual Telugu and English extracted texts\n"
                "  - batch_summary_report.csv: Excel-compatible summary statistics and audit log\n"
            )
            zip_file.writestr("README.txt", readme_text)

        buffer.seek(0)
        safe_zip_name = zip_name or "we_assent_batch_export.zip"
        if not safe_zip_name.endswith(".zip"):
            safe_zip_name = f"{safe_zip_name}.zip"

        return send_file(
            io.BytesIO(buffer.getvalue()),
            mimetype="application/zip",
            as_attachment=True,
            download_name=safe_zip_name,
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate batch ZIP archive: {str(e)}"}), 500


@bp.route("/batch-pdf", methods=["POST"])
def export_batch_pdf():
    """Generates an executive combined PDF report compiling all processed documents in the batch."""
    payload = request.get_json(silent=True) or {}
    items = payload.get("items", [])
    title = payload.get("title", "We Assent - Batch Document Intelligence Report")
    filename = payload.get("filename", "we_assent_batch_report.pdf")

    try:
        pdf_bytes = generate_combined_batch_pdf_report(items, batch_title=title)
        safe_fname = filename or "we_assent_batch_report.pdf"
        if not safe_fname.endswith(".pdf"):
            safe_fname = f"{safe_fname}.pdf"

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=safe_fname,
        )
    except Exception as e:
        return jsonify({"detail": f"Failed to generate combined batch PDF: {str(e)}"}), 500
