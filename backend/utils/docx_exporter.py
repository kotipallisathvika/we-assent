"""Executive Word (.docx) export generation with Telugu typography and translation tables."""

import io
from typing import Any, Dict, Optional

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Pt, RGBColor


def set_cell_background(cell, fill_hex: str = "F1F5F9") -> None:
    """Sets background shading color for a Word table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def generate_docx_export(
    filename: str,
    text: str,
    metadata: Dict[str, Any],
    translation: Optional[Dict[str, Any]] = None,
) -> bytes:
    """Generates an executive-grade Word (.docx) document with Telugu typography and English translation."""
    doc = docx.Document()

    # Configure default styles with Telugu Nirmala UI font
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Nirmala UI"
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    # Document Header Title
    title = doc.add_heading("తెలుగు పత్ర సమాచార సంగ్రహణ & అనువాద నివేదిక", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = "Nirmala UI"
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    sub = doc.add_paragraph("Telugu Document Intelligence & Neural Translation Executive Report")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in sub.runs:
        run.font.italic = True
        run.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    doc.add_paragraph("")

    is_en_source = bool(translation and translation.get("source_language") == "en")

    # 1. Summary Metadata Table
    doc.add_heading("1. పత్ర సారాంశ వివరాలు (Document Metadata)", level=2)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "వివరణ (Property)"
    hdr[1].text = "విలువ (Value)"
    for cell in hdr:
        set_cell_background(cell, "E2E8F0")
        for p in cell.paragraphs:
            p.runs[0].font.bold = True
            p.runs[0].font.name = "Nirmala UI"

    has_trans = bool(translation and translation.get("translated_text"))
    trans_status = "అందుబాటులో ఉంది (Completed)" if has_trans else "లేదు (None)"
    lang_flow = "ఆంగ్లం ➔ తెలుగు (English to Telugu)" if is_en_source else "తెలుగు ➔ ఆంగ్లం (Telugu to English)"

    props = [
        ("ఫైల్ పేరు (File Name)", filename),
        ("పత్ర రకం (File Type)", str(metadata.get("file_type", "N/A")).upper()),
        ("అనువాద మార్గం (Translation Direction)", lang_flow),
        ("మొత్తం పేజీలు (Total Pages)", str(metadata.get("total_pages", 1))),
        ("ప్రాసెసింగ్ సమయం (Processing Time)", f"{metadata.get('processing_time_seconds', 0)} seconds"),
        ("హార్డ్‌వేర్ (Hardware)", "NVIDIA GPU (CUDA)" if metadata.get("hardware_accelerated") else "Intel CPU Multi-Core"),
        ("అనువాద స్థితి (Translation Status)", trans_status),
        ("AI ఇంజిన్ (Engine)", "Sarvam AI Indic Intelligence" if metadata.get("extraction_method") == "sarvam_indic_vision" else "Fast Offline Engine"),
    ]
    for p_name, p_val in props:
        row = table.add_row().cells
        row[0].text = p_name
        row[1].text = p_val
        for c in row:
            for para in c.paragraphs:
                for r in para.runs:
                    r.font.name = "Nirmala UI"

    doc.add_paragraph("")

    # 2. Extracted Source Content
    sec2_title = (
        "2. సంగ్రహించిన ఆంగ్ల మూలం (Extracted English Source Content)"
        if is_en_source
        else "2. సంగ్రహించిన తెలుగు మూలం (Extracted Telugu Source Content)"
    )
    doc.add_heading(sec2_title, level=1)
    for para in text.split("\n"):
        if para.strip():
            p = doc.add_paragraph(para.strip())
            p.paragraph_format.line_spacing = 1.35
            for r in p.runs:
                r.font.name = "Calibri" if is_en_source else "Nirmala UI"

    # 3. Translation
    if has_trans:
        doc.add_paragraph("")
        sec3_title = (
            "3. తెలుగు అనువాదం (Telugu Translation)"
            if is_en_source
            else "3. ఆంగ్ల అనువాదం (English Neural Translation)"
        )
        doc.add_heading(sec3_title, level=1)
        for para in translation["translated_text"].split("\n"):
            if para.strip():
                p = doc.add_paragraph(para.strip())
                p.paragraph_format.line_spacing = 1.3
                for r in p.runs:
                    r.font.name = "Nirmala UI" if is_en_source else "Calibri"

        # 4. Sentence Mapping Table
        if translation.get("line_pairs"):
            doc.add_paragraph("")
            doc.add_heading("4. వాక్య వారీ సమాంతర పోలిక (Sentence-by-Sentence Mapping)", level=2)
            comp_table = doc.add_table(rows=1, cols=2)
            comp_table.style = "Table Grid"
            chdr = comp_table.rows[0].cells
            if is_en_source:
                chdr[0].text = "ఆంగ్ల వాక్యం (English Source)"
                chdr[1].text = "తెలుగు అనువాదం (Telugu Translation)"
            else:
                chdr[0].text = "తెలుగు వాక్యం (Telugu Source)"
                chdr[1].text = "ఆంగ్ల అర్ధం (English Translation)"
            for cell in chdr:
                set_cell_background(cell, "E2E8F0")
                for p in cell.paragraphs:
                    p.runs[0].font.bold = True
                    p.runs[0].font.name = "Nirmala UI"

            for pair in translation["line_pairs"]:
                crow = comp_table.add_row().cells
                if is_en_source:
                    crow[0].text = pair.get("english", "")
                    crow[1].text = pair.get("telugu", "")
                    for r in crow[0].paragraphs[0].runs:
                        r.font.name = "Calibri"
                    for r in crow[1].paragraphs[0].runs:
                        r.font.name = "Nirmala UI"
                else:
                    crow[0].text = pair.get("telugu", "")
                    crow[1].text = pair.get("english", "")
                    for r in crow[0].paragraphs[0].runs:
                        r.font.name = "Nirmala UI"
                    for r in crow[1].paragraphs[0].runs:
                        r.font.name = "Calibri"

    # Footer note
    doc.add_paragraph("")
    footer_p = doc.add_paragraph("Report generated by We Assent Studio • Confidential")
    footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in footer_p.runs:
        r.font.size = Pt(8.5)
        r.font.italic = True
        r.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
