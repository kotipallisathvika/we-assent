"""Sovereign Indian AI Engine Service (Sarvam AI).

Provides high-accuracy Indic document intelligence and translation:
1. Sarvam Vision 2.1 (Doc AI): Telugu & English handwritten OCR, complex layouts, stamp papers.
2. Sarvam Translate (sarvam-translate:v1 / mayura): Indic-to-English legal translation.
3. Smart Post-Correction & Low-Confidence Filtering for unreadable/cursive handwriting.
"""

import io
import logging
import mimetypes
import os
from pathlib import Path
import re
import time
from typing import Any, Dict, List, Optional, Tuple, Union

try:
    from sarvamai import SarvamAI
    from sarvamai.core.api_error import ApiError
    SARVAM_SDK_AVAILABLE = True
except ImportError:
    SarvamAI = None
    ApiError = Exception
    SARVAM_SDK_AVAILABLE = False

from backend.config import SARVAM_API_KEY
from backend.services.legal_agreement_service import clean_ocr_legal_text
from backend.utils.unicode_cleaner import find_auto_corrections, normalize_telugu_text

logger = logging.getLogger(__name__)

DEFAULT_TRANSLATION_SYSTEM_PROMPT = (
    "You are an expert bilingual Telugu-to-English translator and linguistic specialist. "
    "Translate the text accurately into fluent, natural English.\n"
    "CRITICAL RULES:\n"
    "1. Preserve all proper names, places, entities, and original meaning faithfully.\n"
    "2. Preserve grammatical tenses (maintain past tense if source is in past tense), narrative voice, and context.\n"
    "3. Use consistent terminology and strictly preserve grammatical number (never convert plural nouns or collective entities into singular forms).\n"
    "4. Do NOT add extra information, assumptions, commentary, or unrequested sentences (such as extrapolating that crops were destroyed or villagers were poor). Translate ONLY what is explicitly stated in the source text.\n"
    "5. Return ONLY the direct English translation without preamble, conversational notes, or markdown fences."
)


def _safe_val(obj: Any, key: str, default: Any = None) -> Any:
    """Safely retrieves a property from either a dictionary or Pydantic/SDK object."""
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(key, default)
    val = getattr(obj, key, None)
    return val if val is not None else default


class SarvamService:
    """Manages Sarvam AI API interactions for Indic Handwriting OCR and Translation."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = (api_key or SARVAM_API_KEY or os.getenv("SARVAM_API_KEY", "")).strip()
        self._client: Optional[Any] = None

    def set_api_key(self, api_key: str) -> None:
        """Dynamically updates the API subscription key."""
        cleaned = (api_key or "").strip()
        if cleaned != self.api_key:
            self.api_key = cleaned
            self._client = None

    def is_available(self) -> bool:
        """Returns True if SDK is installed and an API key is provided."""
        return SARVAM_SDK_AVAILABLE and bool(self.api_key)

    @property
    def client(self) -> Any:
        """Lazily initializes and caches the SarvamAI client."""
        if not SARVAM_SDK_AVAILABLE:
            raise RuntimeError(
                "sarvamai package is not installed. Please run: pip install sarvamai"
            )
        if not self.api_key:
            raise ValueError(
                "Sarvam API Key is missing. Please enter your Sarvam API Key in the sidebar or set SARVAM_API_KEY."
            )
        if self._client is None:
            self._client = SarvamAI(api_subscription_key=self.api_key)
        return self._client

    def digitise_document(
        self,
        source: Union[str, Path, bytes, io.BytesIO],
        filename: str = "document.png",
        content_type: str = "handwritten",
        language: str = "te-IN",
        timeout_seconds: int = 60,
    ) -> Dict[str, Any]:
        """Digitizes printed or handwritten Indic documents via Sarvam Vision (Doc AI).
        
        Args:
            source: File path or raw bytes of the image or PDF.
            filename: Original or synthetic filename.
            content_type: 'handwritten', 'printed', or 'mixed'.
            language: Language code ('te-IN' for Telugu).
            timeout_seconds: Maximum seconds to poll for async job completion.

        Returns:
            Structured dictionary with full_text, pages, auto_corrections, and metadata.
        """
        # Read file bytes
        if isinstance(source, (str, Path)):
            p = Path(source)
            filename = p.name
            with open(p, "rb") as f:
                file_bytes = f.read()
        elif isinstance(source, io.BytesIO):
            file_bytes = source.getvalue()
        elif isinstance(source, bytes):
            file_bytes = source
        else:
            raise TypeError(f"Unsupported source format: {type(source)}")

        # Guess MIME type
        mime_type, _ = mimetypes.guess_type(filename)
        if not mime_type:
            ext = Path(filename).suffix.lower()
            if ext in {".png"}:
                mime_type = "image/png"
            elif ext in {".jpg", ".jpeg"}:
                mime_type = "image/jpeg"
            elif ext in {".pdf"}:
                mime_type = "application/pdf"
            else:
                mime_type = "application/octet-stream"

        # Submit Digitise Job
        try:
            logger.info(f"[Sarvam] Submitting digitise job for {filename} (Content: {content_type})...")
            start_resp = self.client.doc_ai.digitise(
                file=[(filename, file_bytes, mime_type)],
                content_type=content_type,
                language=language,
                output_format="md",
            )
            job_id = _safe_val(start_resp, "job_id")
            if not job_id:
                raise RuntimeError(f"Sarvam digitise failed to return a valid job_id: {start_resp}")

            logger.info(f"[Sarvam] Job created successfully. Job ID: {job_id}. Polling status...")

            # Poll for completion
            poll_start = time.time()
            final_status = None
            while (time.time() - poll_start) < timeout_seconds:
                status_resp = self.client.doc_ai.get_status(job_id=job_id)
                current_status = _safe_val(status_resp, "status")
                logger.info(f"[Sarvam] Job {job_id} status: {current_status}")

                if current_status in {"completed", "partially_completed"}:
                    final_status = current_status
                    break
                elif current_status in {"failed", "rejected"}:
                    raise RuntimeError(f"Sarvam digitise job {job_id} failed with status: {current_status}")

                time.sleep(1.5)

            if not final_status:
                raise TimeoutError(
                    f"Sarvam digitise job {job_id} timed out after {timeout_seconds} seconds."
                )

            # Retrieve Results - 1. Fetch via get_download_url (official Sarvam output delivery)
            extracted_text = ""
            pages_output = []
            
            try:
                dl_info = self.client.doc_ai.get_download_url(job_id=job_id)
                dl_url = _safe_val(dl_info, "url")
                if dl_url:
                    import requests
                    logger.info(f"[Sarvam] Fetching digitised content from download URL...")
                    dl_resp = requests.get(dl_url, timeout=25)
                    content_bytes = dl_resp.content
                    import zipfile
                    # Check if output is a ZIP archive
                    if content_bytes.startswith(b"PK") or zipfile.is_zipfile(io.BytesIO(content_bytes)):
                        with zipfile.ZipFile(io.BytesIO(content_bytes)) as zf:
                            namelist = zf.namelist()
                            logger.info(f"[Sarvam] Downloaded ZIP archive with files: {namelist}")
                            # Priority 1: Markdown file (.md)
                            md_files = [n for n in namelist if n.endswith(".md")]
                            if md_files:
                                extracted_text = zf.read(md_files[0]).decode("utf-8", errors="replace").strip()
                            else:
                                # Priority 2: Text / HTML files
                                txt_files = [n for n in namelist if n.endswith((".txt", ".html"))]
                                if txt_files:
                                    extracted_text = zf.read(txt_files[0]).decode("utf-8", errors="replace").strip()
                                else:
                                    # Priority 3: Page JSONs in metadata/
                                    json_pages = sorted([n for n in namelist if n.endswith(".json") and "metadata" in n.lower()])
                                    parts = []
                                    import json
                                    for jf in json_pages:
                                        try:
                                            j_data = json.loads(zf.read(jf).decode("utf-8", errors="replace"))
                                            txt = j_data.get("content") or j_data.get("text") or ""
                                            if txt:
                                                parts.append(txt)
                                        except Exception:
                                            pass
                                    if parts:
                                        extracted_text = "\n\n".join(parts)
                    else:
                        raw_data = dl_resp.text.strip()
                        # If output is JSON formatted
                        if raw_data.startswith("{") or raw_data.startswith("["):
                            try:
                                import json
                                j_obj = json.loads(raw_data)
                                if isinstance(j_obj, dict):
                                    extracted_text = j_obj.get("content") or j_obj.get("text") or ""
                                    if not extracted_text and "pages" in j_obj:
                                        p_texts = [p.get("content") or p.get("text") or "" for p in j_obj["pages"]]
                                        extracted_text = "\n\n".join(t for t in p_texts if t)
                                elif isinstance(j_obj, list):
                                    extracted_text = "\n\n".join(str(item) for item in j_obj)
                            except Exception:
                                extracted_text = raw_data
                        else:
                            extracted_text = raw_data
            except Exception as e:
                logger.warning(f"[Sarvam] get_download_url fetch error: {e}")

            # 2. Check get_results if download_url did not return text
            if not extracted_text:
                try:
                    results_resp = self.client.doc_ai.get_results(job_id=job_id)
                    documents = _safe_val(results_resp, "documents", [])
                    res_parts = []
                    for doc in documents:
                        for pg in _safe_val(doc, "pages", []):
                            pg_num = _safe_val(pg, "page_number", 1)
                            c = str(_safe_val(pg, "content", "") or "")
                            if c:
                                res_parts.append(c)
                                pages_output.append({
                                    "page_number": pg_num,
                                    "text": c,
                                    "raw_content": c,
                                    "is_scanned": True,
                                })
                    if res_parts:
                        extracted_text = "\n\n".join(res_parts)
                except Exception as e:
                    logger.warning(f"[Sarvam] get_results fallback error: {e}")

            # 3. If still empty, apply local OCR enhancement fallback
            if not extracted_text.strip():
                logger.info("[Sarvam] Sarvam returned empty text. Falling back to local OCR...")
                try:
                    from backend.parsers.pdf_parser import PDFParser
                    from backend.services.ocr_service import TeluguOCRService
                    from backend.utils.preprocessor import ImagePreprocessor
                    prep = ImagePreprocessor()
                    ocr_svc = TeluguOCRService(use_gpu=False)
                    ext = Path(filename).suffix.lower()
                    if ext == ".pdf" or (isinstance(file_bytes, bytes) and file_bytes.startswith(b"%PDF")):
                        pdf_parser = PDFParser(ocr_svc, prep)
                        pdf_res = pdf_parser.parse(file_bytes, enable_deskew=True, enable_contrast=True)
                        extracted_text = pdf_res.get("full_text", "").strip()
                        pages_output = pdf_res.get("pages", [])
                    else:
                        proc_img = prep.preprocess(file_bytes, enable_deskew=True, enable_contrast=True)
                        ocr_res = ocr_svc.extract_text_from_image(proc_img, min_confidence=0.08)
                        extracted_text = ocr_res.get("full_text", "").strip()
                except Exception as e:
                    logger.warning(f"[Sarvam] Local OCR fallback error: {e}")

            # Clean and normalize Telugu text
            if content_type == "handwritten":
                from backend.utils.unicode_cleaner import stitch_handwritten_lines
                extracted_text = stitch_handwritten_lines(extracted_text)

            full_text = normalize_telugu_text(clean_ocr_legal_text(extracted_text)).strip()
            
            # Auto-proofread grammar and OCR mistakes in extracted Telugu text
            full_text = self.proofread_telugu_grammar(full_text)

            from backend.utils.unicode_cleaner import detect_and_mark_unclear_words
            full_text, unclear_words = detect_and_mark_unclear_words(full_text)

            if not pages_output and full_text:
                pages_output = [{
                    "page_number": 1,
                    "text": full_text,
                    "raw_content": full_text,
                    "is_scanned": True,
                }]

            # Check for auto corrections
            corrections = find_auto_corrections(full_text)

            return {
                "file_type": "handwritten_document" if content_type == "handwritten" else "printed_document",
                "extraction_method": "sarvam_indic_vision",
                "engine_name": "Sarvam AI Sovereign Vision 2.1 (Indic)",
                "total_pages": len(pages_output) or 1,
                "full_text": full_text,
                "job_id": job_id,
                "pages": pages_output,
                "auto_corrections": corrections,
                "unclear_words": unclear_words,
            }

        except ApiError as ae:
            status_code = getattr(ae, "status_code", 400)
            body = getattr(ae, "body", str(ae))
            if status_code in {401, 403}:
                raise ValueError("Invalid Sarvam API Key. Please verify your API key from dashboard.sarvam.ai.")
            elif status_code == 402:
                raise ValueError("Insufficient Sarvam API credits. Please check your credit balance at dashboard.sarvam.ai.")
            raise RuntimeError(f"Sarvam API Error ({status_code}): {body}")

    def translate_text(
        self,
        text: str,
        source_language_code: str = "te-IN",
        target_language_code: str = "en-IN",
        mode: str = "formal",
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Translates Indic text into English (or vice-versa) using Sarvam AI.

        By default, uses Sarvam's high-performance neural machine translation engine
        (sarvam-translate:v1 / Mayura), delivering fast, accurate, and faithful translations.
        If an LLM/Chat model is explicitly specified (e.g., 'sarvam-105b-conversations'),
        it uses prompt-guided chat completion with automatic fallback to sarvam-translate:v1.
        """
        if not text or not text.strip():
            return {
                "translated_text": "",
                "engine": "Sarvam AI Sovereign Engine",
                "source_language": source_language_code,
                "target_language": target_language_code,
            }

        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
        if not paragraphs:
            return {
                "translated_text": "",
                "engine": "Sarvam AI Sovereign Engine",
                "source_language": source_language_code,
                "target_language": target_language_code,
            }

        is_to_en = target_language_code.startswith("en")
        src_label = "Telugu" if source_language_code.startswith("te") else "English"
        tgt_label = "English" if is_to_en else "Telugu"

        use_chat = bool(
            model and model in ("sarvam-105b", "sarvam-105b-conversations", "glm5.3", "gemma4", "llm", "chat")
        )

        # -------------------------------------------------------------
        # Mode A: LLM Chat Completion (if explicitly requested)
        # -------------------------------------------------------------
        if use_chat:
            from backend.config import TRANSLATION_PROMPT
            active_prompt = (
                system_prompt
                or TRANSLATION_PROMPT
                or DEFAULT_TRANSLATION_SYSTEM_PROMPT
            ).strip()

            chat_model = "sarvam-105b-conversations" if model in ("sarvam-105b", "sarvam-105b-conversations", "llm", "chat") else model
            translated_paragraphs = []

            try:
                for para in paragraphs:
                    user_content = f"Translate the following {src_label} text into fluent {tgt_label}:\n\n{para}"
                    resp = self.client.chat.completions(
                        model=chat_model,
                        messages=[
                            {"role": "system", "content": active_prompt},
                            {"role": "user", "content": user_content},
                        ],
                        temperature=0.1,
                    )
                    choice_text = ""
                    if hasattr(resp, "choices") and resp.choices:
                        choice_text = (resp.choices[0].message.content or "").strip()
                    elif isinstance(resp, dict) and "choices" in resp and resp["choices"]:
                        choice_text = (resp["choices"][0].get("message", {}).get("content", "")).strip()

                    choice_text = re.sub(r"^```[a-zA-Z]*\n?", "", choice_text)
                    choice_text = re.sub(r"\n?```$", "", choice_text).strip()

                    has_target_lang = bool(re.search(r"[a-zA-Z]{2,}", choice_text)) if is_to_en else bool(re.search(r"[\u0C00-\u0C7F]", choice_text))

                    if choice_text and has_target_lang:
                        translated_paragraphs.append(choice_text)
                    else:
                        raise RuntimeError(f"Untranslated or empty response from Sarvam chat completion: {choice_text[:50]}")

                final_text = "\n\n".join(translated_paragraphs).strip()
                return {
                    "translated_text": final_text,
                    "engine": f"Sarvam AI ({chat_model})",
                    "source_language": source_language_code,
                    "target_language": target_language_code,
                    "prompt_used": active_prompt,
                }
            except Exception as chat_err:
                logger.warning(
                    f"[Sarvam] Chat completion translation with {chat_model} failed ({chat_err}). Falling back to sarvam-translate:v1..."
                )

        # -------------------------------------------------------------
        # Mode B: Standard Sovereign NMT Translation (sarvam-translate:v1)
        # Default, ultra-fast, highly accurate dedicated model
        # -------------------------------------------------------------
        try:
            nmt_paragraphs = []
            for para in paragraphs:
                resp = self.client.text.translate(
                    input=para,
                    source_language_code=source_language_code,
                    target_language_code=target_language_code,
                    mode=mode,
                    model="sarvam-translate:v1",
                )
                t_text = str(_safe_val(resp, "translated_text", "") or "").strip()
                if t_text:
                    nmt_paragraphs.append(t_text)
                else:
                    nmt_paragraphs.append(para)

            final_text = "\n\n".join(nmt_paragraphs).strip()
            return {
                "translated_text": final_text,
                "engine": "Sarvam AI (sarvam-translate:v1)",
                "source_language": source_language_code,
                "target_language": target_language_code,
            }

        except ApiError as ae:
            status_code = getattr(ae, "status_code", 400)
            if status_code in {401, 403}:
                raise ValueError("Invalid Sarvam API Key for translation.")
            elif status_code == 402:
                raise ValueError("Insufficient Sarvam API credits for translation.")
            raise RuntimeError(f"Sarvam Translation Error: {ae}")

    def suggest_word_alternatives(
        self,
        word: str,
        context_sentence: str = "",
        language: str = "te",
    ) -> List[str]:
        """Suggests 2-4 contextually accurate corrections or vocabulary alternatives
        for a targeted word in Telugu or English using Sarvam AI.
        """
        if not word or not word.strip():
            return []

        word_clean = word.strip()
        lang_label = "Telugu" if language.startswith("te") else "English"

        # 1. Use Sarvam LLM if available
        if self.is_available():
            try:
                system_prompt = (
                    "You are an expert bilingual Telugu and English proofreading, OCR correction, and vocabulary specialist.\n"
                    "Given a sentence and a targeted word from that sentence:\n"
                    "- If Telugu: Analyze the sentence context and consider handwriting OCR optical confusions "
                    "(such as vowel sign or ligature errors like పాలకునికి -> పొలానికి, ఉదయానేని -> ఉదయాన్నే, రామ -> రాము, కట్టిన -> కలిసి, etc.) "
                    "as well as grammatical correctness.\n"
                    "- If English: Provide natural, grammatically fluent vocabulary synonyms or contextual phrasing alternatives.\n"
                    "Return strictly valid JSON in this exact structure: {\"suggestions\": [\"word1\", \"word2\", \"word3\"]}"
                )
                user_msg = (
                    f"Language: {lang_label}\n"
                    f"Sentence: {context_sentence or word_clean}\n"
                    f"Target Word: {word_clean}"
                )
                resp = self.client.chat.completions(
                    model="sarvam-105b-conversations",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_msg},
                    ],
                    temperature=0.1,
                )
                raw_content = ""
                if hasattr(resp, "choices") and resp.choices:
                    raw_content = (resp.choices[0].message.content or "").strip()
                elif isinstance(resp, dict) and "choices" in resp and resp["choices"]:
                    raw_content = (resp["choices"][0].get("message", {}).get("content", "")).strip()

                import json
                raw_content = re.sub(r"^```(?:json)?\s*", "", raw_content, flags=re.IGNORECASE)
                raw_content = re.sub(r"\s*```$", "", raw_content).strip()
                parsed = json.loads(raw_content)
                suggestions = parsed.get("suggestions", [])
                if isinstance(suggestions, list):
                    cleaned_suggs = []
                    for s in suggestions:
                        s_str = str(s).strip()
                        if s_str and s_str.lower() != word_clean.lower() and s_str not in cleaned_suggs:
                            cleaned_suggs.append(s_str)
                    if cleaned_suggs:
                        return cleaned_suggs[:4]
            except Exception as e:
                logger.warning(f"Sarvam AI word suggestion error: {e}")

        # 2. Resilient fallback candidates based on known pairs
        fallbacks = []
        if language.startswith("te"):
            from backend.utils.unicode_cleaner import TELUGU_CORRECTION_RULES
            for pat, repl, _ in TELUGU_CORRECTION_RULES:
                if re.search(pat, word_clean):
                    candidate = re.sub(pat, repl, word_clean)
                    if candidate != word_clean and candidate not in fallbacks:
                        fallbacks.append(candidate)
        return fallbacks[:4]

    def proofread_telugu_grammar(self, text: str) -> str:
        """Corrects OCR reading errors, spelling mistakes, and grammatical issues in Telugu text
        using Sarvam AI, without adding extra sentences or changing authentic author meaning.
        """
        if not text or not text.strip() or not self.is_available():
            return text

        # Check if text contains any Telugu characters
        if not bool(re.search(r"[\u0C00-\u0C7F]", text)):
            return text

        try:
            system_prompt = (
                "You are an expert Telugu grammar, spelling, and OCR proofreading specialist.\n"
                "Correct only OCR reading mistakes, spelling errors, and grammar errors in the provided Telugu text.\n"
                "Rules:\n"
                "- Preserve the authentic author's voice, sentences, and story faithfully.\n"
                "- Do NOT add new information or hallucinated sentences.\n"
                "- Fix obvious OCR character misreads (e.g. vowel signs, ligatures, or typos like ఉదయానేని -> ఉదయాన్నే, పాలకునికి -> పొలానికి, పెట్టవాడు -> పెట్టేవాడు, కట్టిన -> కలిసి, నీటిలో నిండింది -> నీటితో నిండింది).\n"
                "- Return ONLY the cleaned Telugu text, with no preamble, explanations, or quotes."
            )
            resp = self.client.chat.completions(
                model="sarvam-105b-conversations",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text.strip()},
                ],
                temperature=0.0,
            )
            res = ""
            if hasattr(resp, "choices") and resp.choices:
                res = (resp.choices[0].message.content or "").strip()
            elif isinstance(resp, dict) and "choices" in resp and resp["choices"]:
                res = (resp["choices"][0].get("message", {}).get("content", "")).strip()

            res = re.sub(r"^```[a-zA-Z]*\n?", "", res)
            res = re.sub(r"\n?```$", "", res).strip()

            if res and bool(re.search(r"[\u0C00-\u0C7F]", res)):
                return res
            return text
        except Exception as e:
            logger.warning(f"[Sarvam] Telugu grammar proofread warning: {e}")
            return text

