"""Parser for Word (.docx) documents."""

import io
from pathlib import Path
from typing import Any, Dict, List, Union
import docx
from backend.utils.unicode_cleaner import normalize_telugu_text

class DocxParser:
    """Extracts native text, tables, and paragraphs from Word documents."""

    def parse(self, source: Union[str, Path, bytes, io.BytesIO]) -> Dict[str, Any]:
        """Parses a .docx file or byte stream and extracts normalized Telugu text."""
        try:
            if isinstance(source, bytes):
                file_stream = io.BytesIO(source)
                doc = docx.Document(file_stream)
            elif isinstance(source, io.BytesIO):
                doc = docx.Document(source)
            else:
                doc = docx.Document(str(source))
        except Exception as e:
            if "PackageNotFoundError" in type(e).__name__ or "not a Word file" in str(e).lower():
                raise ValueError("The uploaded file is not a valid modern .docx document or is in older binary .doc format. Please upload a standard .docx file or convert it to .pdf.")
            raise ValueError(f"Unable to read Word document: {str(e)}")

        extracted_sections: List[str] = []

        # Extract paragraphs
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                extracted_sections.append(text)

        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_texts = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_texts:
                    extracted_sections.append(" | ".join(row_texts))

        raw_combined = "\n\n".join(extracted_sections)
        clean_text = normalize_telugu_text(raw_combined)

        return {
            "file_type": "docx",
            "extraction_method": "direct_native",
            "total_pages": 1,
            "full_text": clean_text,
            "auto_corrections": [],
            "pages": [
                {
                    "page_number": 1,
                    "text": clean_text,
                    "is_scanned": False,
                }
            ],
        }
