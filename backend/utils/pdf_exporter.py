"""Executive PDF report generation using PyMuPDF with Telugu typography and bilingual tables."""

import html
from typing import Any, Dict, List, Optional
import pymupdf


def _escape(text: Any) -> str:
    """Escapes HTML characters safely."""
    return html.escape(str(text or ""))


def generate_single_text_pdf(title: str, text: str, language: str = "en") -> bytes:
    """Generates a clean, professional single-pane PDF for either Telugu source or English translation."""
    doc = pymupdf.open()
    page_width = 595.3  # A4
    page_height = 841.9
    margin = 45.0

    font_family = "'Nirmala UI', 'Noto Sans Telugu', sans-serif" if language == "te" else "'Plus Jakarta Sans', Arial, sans-serif"
    lang_label = "Telugu Source Document" if language == "te" else "English Translation Draft"
    badge_bg = "#ecfdf5" if language == "te" else "#eff6ff"
    badge_color = "#059669" if language == "te" else "#2563eb"

    # Split text into manageable paragraphs
    paragraphs = [p.strip() for p in (text or "").split("\n") if p.strip()]
    if not paragraphs:
        paragraphs = ["(No content provided)"]

    paragraphs_html = "".join([f"<p style='margin-bottom: 12pt;'>{_escape(p)}</p>" for p in paragraphs])

    html_content = f"""
    <div style="font-family: {font_family}; font-size: 11pt; line-height: 1.6; color: #1e293b;">
      <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 12pt; margin-bottom: 18pt;">
        <div>
          <h1 style="font-size: 16pt; font-weight: bold; color: #0f172a; margin: 0 0 4pt 0;">{_escape(title)}</h1>
          <span style="display: inline-block; background: {badge_bg}; color: {badge_color}; font-size: 8.5pt; font-weight: bold; padding: 2pt 8pt; border-radius: 4pt;">{lang_label}</span>
        </div>
        <div style="text-align: right; font-size: 8.5pt; color: #64748b;">
          We Assent Studio
        </div>
      </div>

      <div style="text-align: justify;">
        {paragraphs_html}
      </div>
    </div>
    """

    page = doc.new_page(width=page_width, height=page_height)
    rect = pymupdf.Rect(margin, margin, page_width - margin, page_height - margin - 25)
    page.insert_htmlbox(rect, html_content)

    # Footer
    page.insert_text(
        (margin, page_height - 30),
        f"We Assent • Indic Document Studio • Page 1 of {len(doc)}",
        fontsize=8,
        color=(0.4, 0.45, 0.5),
    )

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def generate_pdf_report(
    filename: str,
    text: str,
    metadata: Dict[str, Any],
    translation: Optional[Dict[str, Any]] = None,
) -> bytes:
    """Generates an executive-grade Bilingual PDF Report with metadata summary, source text, and translation."""
    doc = pymupdf.open()
    page_width = 595.3  # A4
    page_height = 841.9
    margin = 40.0
    content_width = page_width - (margin * 2)

    trans = translation or {}
    trans_text = trans.get("translated_text", "")
    line_pairs: List[Dict[str, str]] = trans.get("line_pairs", [])

    src_words = len(text.strip().split()) if text.strip() else 0
    trg_words = len(trans_text.strip().split()) if trans_text.strip() else 0

    engine = (
        "Sarvam AI Indic Vision 2.1 🇮🇳"
        if metadata.get("extraction_method") == "sarvam_indic_vision"
        else "Offline Open-Source Engine"
    )

    # Page 1: Overview & Texts
    page1 = doc.new_page(width=page_width, height=page_height)
    rect1 = pymupdf.Rect(margin, margin, page_width - margin, page_height - margin - 30)

    # Format source and translation paragraphs
    src_paragraphs = [p.strip() for p in (text or "").split("\n") if p.strip()][:8]
    trg_paragraphs = [p.strip() for p in (trans_text or "").split("\n") if p.strip()][:8]

    src_html = "".join([f"<p style='margin-bottom: 8pt;'>{_escape(p)}</p>" for p in src_paragraphs]) or "<p>N/A</p>"
    trg_html = "".join([f"<p style='margin-bottom: 8pt;'>{_escape(p)}</p>" for p in trg_paragraphs]) or "<p>N/A</p>"

    html_p1 = f"""
    <div style="font-family: 'Nirmala UI', 'Plus Jakarta Sans', Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1e293b;">
      <!-- Title -->
      <div style="text-align: center; margin-bottom: 16pt;">
        <h1 style="font-size: 16pt; color: #1e3a8a; margin: 0 0 3pt 0; font-weight: bold; letter-spacing: -0.2px;">
          తెలుగు పత్ర సమాచార సంగ్రహణ & అనువాద నివేదిక
        </h1>
        <div style="font-size: 9pt; color: #64748b; font-weight: 500;">
          Telugu Document Intelligence & Neural Translation Executive Report
        </div>
      </div>

      <!-- Metadata Box -->
      <table style="width: 100%; border-collapse: collapse; margin-bottom: 16pt; font-size: 8.5pt; background: #f8fafc; border: 1px solid #e2e8f0;">
        <tr>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0; font-weight: bold; width: 25%; background: #f1f5f9;">ఫైల్ పేరు (File Name)</td>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0; width: 25%;">{_escape(filename)}</td>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0; font-weight: bold; width: 25%; background: #f1f5f9;">AI ఇంజిన్ (Engine)</td>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0; width: 25%;">{_escape(engine)}</td>
        </tr>
        <tr>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0; font-weight: bold; background: #f1f5f9;">ప్రాసెసింగ్ సమయం (Time)</td>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0;">{metadata.get('processing_time_seconds', 0)}s</td>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0; font-weight: bold; background: #f1f5f9;">పదాల సంఖ్య (Words)</td>
          <td style="padding: 6pt 10pt; border: 1px solid #e2e8f0;">Telugu: {src_words} | English: {trg_words}</td>
        </tr>
      </table>

      <!-- Two Column / Split view of Source and Translation -->
      <div style="margin-bottom: 14pt;">
        <div style="font-size: 11pt; font-weight: bold; color: #0f172a; border-left: 3px solid #059669; padding-left: 6pt; margin-bottom: 6pt;">
          1. తెలుగు మూల పాఠ్యం (Extracted Telugu Source)
        </div>
        <div style="background: #fafaf9; border: 1px solid #e7e5e4; border-radius: 4pt; padding: 10pt; font-size: 9.5pt; text-align: justify; line-height: 1.6;">
          {src_html}
        </div>
      </div>

      <div>
        <div style="font-size: 11pt; font-weight: bold; color: #0f172a; border-left: 3px solid #2563eb; padding-left: 6pt; margin-bottom: 6pt;">
          2. ఆంగ్ల అనువాదం (English Neural Translation)
        </div>
        <div style="background: #eff6ff; border: 1px solid #dbeafe; border-radius: 4pt; padding: 10pt; font-size: 9.5pt; text-align: justify; line-height: 1.6; color: #1e3a8a;">
          {trg_html}
        </div>
      </div>
    </div>
    """
    page1.insert_htmlbox(rect1, html_p1)
    page1.insert_text(
        (margin, page_height - 25),
        "We Assent • Indic Document Studio • Page 1",
        fontsize=8,
        color=(0.4, 0.45, 0.5),
    )

    # Page 2: Sentence Alignment Table if line pairs exist
    if line_pairs and len(line_pairs) > 1:
        page2 = doc.new_page(width=page_width, height=page_height)
        rect2 = pymupdf.Rect(margin, margin, page_width - margin, page_height - margin - 30)

        rows_html = ""
        for i, pair in enumerate(line_pairs[:20], 1):
            bg = "#ffffff" if i % 2 != 0 else "#f8fafc"
            rows_html += f"""
            <tr style="background: {bg};">
              <td style="padding: 6pt 8pt; border: 1px solid #e2e8f0; width: 8%; text-align: center; font-weight: bold; color: #64748b;">{i}</td>
              <td style="padding: 6pt 8pt; border: 1px solid #e2e8f0; width: 46%; font-size: 9pt; line-height: 1.4;">{_escape(pair.get('telugu', ''))}</td>
              <td style="padding: 6pt 8pt; border: 1px solid #e2e8f0; width: 46%; font-size: 9pt; line-height: 1.4; color: #1e3a8a;">{_escape(pair.get('english', ''))}</td>
            </tr>
            """

        html_p2 = f"""
        <div style="font-family: 'Nirmala UI', 'Plus Jakarta Sans', Arial, sans-serif; font-size: 10pt; color: #1e293b;">
          <div style="border-left: 3px solid #7c3aed; padding-left: 6pt; margin-bottom: 12pt;">
            <h2 style="font-size: 13pt; color: #0f172a; margin: 0 0 2pt 0; font-weight: bold;">
              3. వాక్య సమన్వయ పట్టిక (Sentence-by-Sentence Bilingual Alignment)
            </h2>
            <div style="font-size: 8.5pt; color: #64748b;">
              1-to-1 synchronized mapping between original Telugu sentences and polished English translations.
            </div>
          </div>

          <table style="width: 100%; border-collapse: collapse; border: 1px solid #cbd5e1;">
            <thead>
              <tr style="background: #1e3a8a; color: #ffffff; font-size: 9pt;">
                <th style="padding: 6pt; border: 1px solid #1e3a8a;">#</th>
                <th style="padding: 6pt; border: 1px solid #1e3a8a; text-align: left;">తెలుగు మూల వాక్యం (Telugu Source)</th>
                <th style="padding: 6pt; border: 1px solid #1e3a8a; text-align: left;">ఆంగ్ల అనువాదం (English Translation)</th>
              </tr>
            </thead>
            <tbody>
              {rows_html}
            </tbody>
          </table>
        </div>
        """
        page2.insert_htmlbox(rect2, html_p2)
        page2.insert_text(
            (margin, page_height - 25),
            "We Assent • Indic Document Studio • Page 2",
            fontsize=8,
            color=(0.4, 0.45, 0.5),
        )

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def generate_combined_batch_pdf_report(
    items: List[Dict[str, Any]],
    batch_title: str = "We Assent - Batch Document Intelligence Report",
) -> bytes:
    """Generates a comprehensive executive multi-document PDF combining all processed documents in the batch."""
    doc = pymupdf.open()
    page_width = 595.3  # A4
    page_height = 841.9
    margin = 40.0

    total_files = len(items)
    total_words_src = sum(len((it.get("source_text") or "").split()) for it in items)
    total_words_trg = sum(len((it.get("translated_text") or "").split()) for it in items)

    # 1. Cover Page / Summary Overview
    cover_page = doc.new_page(width=page_width, height=page_height)
    rect_cover = pymupdf.Rect(margin, margin, page_width - margin, page_height - margin - 30)

    # Build Document Summary rows
    rows_html = ""
    for idx, it in enumerate(items, 1):
        fn = it.get("filename", f"Document {idx}")
        pages = it.get("pages", 1)
        src_w = len((it.get("source_text") or "").split())
        trg_w = len((it.get("translated_text") or "").split())
        engine = it.get("engine", "Offline Engine")
        bg = "#ffffff" if idx % 2 != 0 else "#f8fafc"
        rows_html += f"""
        <tr style="background: {bg};">
          <td style="padding: 5pt 8pt; border: 1px solid #e2e8f0; text-align: center; font-weight: bold; width: 6%; color: #64748b;">{idx}</td>
          <td style="padding: 5pt 8pt; border: 1px solid #e2e8f0; font-weight: 600; width: 38%;">{_escape(fn)}</td>
          <td style="padding: 5pt 8pt; border: 1px solid #e2e8f0; width: 20%; font-size: 8.5pt;">{_escape(engine)}</td>
          <td style="padding: 5pt 8pt; border: 1px solid #e2e8f0; text-align: center; width: 12%;">{pages}</td>
          <td style="padding: 5pt 8pt; border: 1px solid #e2e8f0; text-align: center; width: 12%;">{src_w}</td>
          <td style="padding: 5pt 8pt; border: 1px solid #e2e8f0; text-align: center; width: 12%; color: #1e3a8a; font-weight: bold;">{trg_w}</td>
        </tr>
        """

    cover_html = f"""
    <div style="font-family: 'Nirmala UI', 'Plus Jakarta Sans', Arial, sans-serif; font-size: 10pt; color: #1e293b;">
      <div style="text-align: center; border-bottom: 2px solid #1e3a8a; padding-bottom: 12pt; margin-bottom: 16pt;">
        <h1 style="font-size: 17pt; color: #1e3a8a; margin: 0 0 4pt 0; font-weight: bold;">
          {_escape(batch_title)}
        </h1>
        <div style="font-size: 9.5pt; color: #64748b; font-weight: 500;">
          బ్యాచ్ పత్ర సమాచార సంగ్రహణ & సమగ్ర ఆంగ్ల అనువాద నివేదిక (Consolidated Audit Report)
        </div>
      </div>

      <!-- Metrics KPI Cards -->
      <table style="width: 100%; border-collapse: collapse; margin-bottom: 16pt;">
        <tr>
          <td style="width: 28%; padding: 8pt; background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 4pt; text-align: center;">
            <div style="font-size: 8pt; color: #1d4ed8; font-weight: bold; text-transform: uppercase;">Total Documents</div>
            <div style="font-size: 16pt; font-weight: bold; color: #1e3a8a; margin-top: 2pt;">{total_files}</div>
          </td>
          <td style="width: 4%;"></td>
          <td style="width: 32%; padding: 8pt; background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 4pt; text-align: center;">
            <div style="font-size: 8pt; color: #047857; font-weight: bold; text-transform: uppercase;">Telugu Source Words</div>
            <div style="font-size: 16pt; font-weight: bold; color: #065f46; margin-top: 2pt;">{total_words_src}</div>
          </td>
          <td style="width: 4%;"></td>
          <td style="width: 32%; padding: 8pt; background: #fdf4ff; border: 1px solid #f0abfc; border-radius: 4pt; text-align: center;">
            <div style="font-size: 8pt; color: #a21caf; font-weight: bold; text-transform: uppercase;">Translated English Words</div>
            <div style="font-size: 16pt; font-weight: bold; color: #86198f; margin-top: 2pt;">{total_words_trg}</div>
          </td>
        </tr>
      </table>

      <!-- Index Table -->
      <div style="font-size: 11pt; font-weight: bold; color: #0f172a; margin-bottom: 6pt; border-left: 3px solid #2563eb; padding-left: 6pt;">
        పత్రాల సూచిక & గణాంకాలు (Document Registry & Summary Metrics)
      </div>
      <table style="width: 100%; border-collapse: collapse; font-size: 8.5pt; border: 1px solid #cbd5e1;">
        <thead>
          <tr style="background: #1e3a8a; color: #ffffff;">
            <th style="padding: 5pt; border: 1px solid #1e3a8a;">#</th>
            <th style="padding: 5pt; border: 1px solid #1e3a8a; text-align: left;">File Name</th>
            <th style="padding: 5pt; border: 1px solid #1e3a8a; text-align: left;">Engine</th>
            <th style="padding: 5pt; border: 1px solid #1e3a8a;">Pages</th>
            <th style="padding: 5pt; border: 1px solid #1e3a8a;">TE Words</th>
            <th style="padding: 5pt; border: 1px solid #1e3a8a;">EN Words</th>
          </tr>
        </thead>
        <tbody>
          {rows_html}
        </tbody>
      </table>
    </div>
    """
    cover_page.insert_htmlbox(rect_cover, cover_html)
    cover_page.insert_text(
        (margin, page_height - 25),
        "We Assent • Batch Executive Report • Summary Index",
        fontsize=8,
        color=(0.4, 0.45, 0.5),
    )

    # 2. Individual Document Sections (Each Document Gets its own dedicated page)
    for idx, it in enumerate(items, 1):
        doc_page = doc.new_page(width=page_width, height=page_height)
        rect_doc = pymupdf.Rect(margin, margin, page_width - margin, page_height - margin - 30)

        fn = it.get("filename", f"Document {idx}")
        src_text = it.get("source_text", "").strip() or "(No source text extracted)"
        trg_text = it.get("translated_text", "").strip() or "(No English translation provided)"

        src_paragraphs = [p.strip() for p in src_text.split("\n") if p.strip()][:8]
        trg_paragraphs = [p.strip() for p in trg_text.split("\n") if p.strip()][:8]

        src_html = "".join([f"<p style='margin-bottom: 6pt;'>{_escape(p)}</p>" for p in src_paragraphs]) or "<p>N/A</p>"
        trg_html = "".join([f"<p style='margin-bottom: 6pt;'>{_escape(p)}</p>" for p in trg_paragraphs]) or "<p>N/A</p>"

        doc_html = f"""
        <div style="font-family: 'Nirmala UI', 'Plus Jakarta Sans', Arial, sans-serif; font-size: 9.5pt; color: #1e293b;">
          <!-- Document Header -->
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1.5px solid #e2e8f0; padding-bottom: 8pt; margin-bottom: 12pt;">
            <div>
              <span style="font-size: 8pt; background: #e0f2fe; color: #0369a1; font-weight: bold; padding: 2pt 6pt; border-radius: 3pt;">DOCUMENT #{idx}</span>
              <h2 style="font-size: 13pt; color: #0f172a; margin: 3pt 0 0 0; font-weight: bold;">{_escape(fn)}</h2>
            </div>
            <div style="text-align: right; font-size: 8.5pt; color: #64748b;">
              Engine: {_escape(it.get("engine", "Offline Engine"))}
            </div>
          </div>

          <!-- Telugu Source -->
          <div style="margin-bottom: 12pt;">
            <div style="font-size: 10pt; font-weight: bold; color: #059669; margin-bottom: 4pt; border-left: 3px solid #059669; padding-left: 5pt;">
              1. తెలుగు మూల పాఠ్యం (Extracted Telugu Source)
            </div>
            <div style="background: #fafaf9; border: 1px solid #e7e5e4; border-radius: 4pt; padding: 8pt; font-size: 9pt; text-align: justify; line-height: 1.5;">
              {src_html}
            </div>
          </div>

          <!-- English Translation -->
          <div>
            <div style="font-size: 10pt; font-weight: bold; color: #1d4ed8; margin-bottom: 4pt; border-left: 3px solid #2563eb; padding-left: 5pt;">
              2. ఆంగ్ల అనువాదం (Polished English Translation)
            </div>
            <div style="background: #eff6ff; border: 1px solid #dbeafe; border-radius: 4pt; padding: 8pt; font-size: 9pt; text-align: justify; line-height: 1.5; color: #1e3a8a;">
              {trg_html}
            </div>
          </div>
        </div>
        """
        doc_page.insert_htmlbox(rect_doc, doc_html)
        doc_page.insert_text(
            (margin, page_height - 25),
            f"We Assent • Batch Executive Report • Document {idx} of {total_files} • Page {idx + 1}",
            fontsize=8,
            color=(0.4, 0.45, 0.5),
        )

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes
