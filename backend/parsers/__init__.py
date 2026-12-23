"""Document parsers package for Word, Image, and PDF formats."""

from backend.parsers.docx_parser import DocxParser
from backend.parsers.image_parser import ImageParser
from backend.parsers.pdf_parser import PDFParser

__all__ = ["DocxParser", "ImageParser", "PDFParser"]
