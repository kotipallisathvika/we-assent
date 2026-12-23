"""Pydantic request and response schemas for We Assent REST API."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "healthy"
    gpu_available: bool
    sarvam_sdk_installed: bool
    sarvam_configured: bool
    postgres_connected: bool = False
    supported_extensions: List[str]
    version: str = "2.0.0"


class TranslateRequest(BaseModel):
    text: str = Field(..., description="Text to translate")
    method: str = Field("auto", description="Translation engine: auto, sarvam, or local")
    auto_polish: bool = Field(True, description="Post-process and polish translated text")
    enable_legal_ai: bool = Field(True, description="Use legal glossary and rule-based legal alignment")


class LinePair(BaseModel):
    telugu: str = ""
    english: str = ""


class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str = "te"
    target_language: str = "en"
    engine_used: str = "auto"
    line_pairs: List[Dict[str, str]] = []
    unclear_words: List[str] = []


class WordSuggestRequest(BaseModel):
    word: str = Field(..., description="Target word to correct or suggest alternatives for")
    context_sentence: str = Field("", description="Sentence or line containing the word")
    language: str = Field("te", description="Language: 'te' or 'en'")


class WordSuggestResponse(BaseModel):
    original_word: str
    suggestions: List[str] = []
    language: str = "te"


class GrammarProofreadRequest(BaseModel):
    text: str = Field(..., description="Telugu text to proofread and correct grammar/OCR errors")


class GrammarProofreadResponse(BaseModel):
    original_text: str
    corrected_text: str
    changes_made: bool = False



class LegalAnalyzeRequest(BaseModel):
    text: str = Field(..., description="Telugu document text to analyze for legal agreement entities")


class LegalAnalyzeResponse(BaseModel):
    is_legal_agreement: bool
    agreement_title: str = ""
    vendor: Dict[str, Any] = {}
    vendee: Dict[str, Any] = {}
    financials: Dict[str, Any] = {}
    schedule: Dict[str, Any] = {}
    date_info: Dict[str, Any] = {}
    witnesses: List[str] = []
    metadata: Dict[str, Any] = {}


class ExportDocxRequest(BaseModel):
    filename: str = "document_report"
    text: str
    metadata: Dict[str, Any] = {}
    translation: Optional[Dict[str, Any]] = None


class ExportPdfRequest(BaseModel):
    filename: str = "document_report"
    text: str
    metadata: Dict[str, Any] = {}
    translation: Optional[Dict[str, Any]] = None


class SingleTextPdfRequest(BaseModel):
    title: str = "Document"
    text: str
    language: str = "en"


class SampleItem(BaseModel):
    filename: str
    size_bytes: int
    extension: str
    category: str
    description: str


class BatchItemExport(BaseModel):
    filename: str
    source_text: str = ""
    translated_text: str = ""
    status: str = "completed"
    processing_time: float = 0.0
    pages: int = 1
    engine: str = "Offline Engine"


class BatchZipExportRequest(BaseModel):
    items: List[BatchItemExport]
    zip_name: str = "we_assent_batch_export.zip"


class BatchPdfExportRequest(BaseModel):
    items: List[BatchItemExport]
    title: str = "We Assent - Batch Document Intelligence Report"
    filename: str = "we_assent_batch_report.pdf"
