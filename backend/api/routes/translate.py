"""Text translation, word suggestion, and grammar proofreading endpoints."""

from flask import Blueprint, jsonify, request
from backend.services.sarvam_service import SarvamService
from backend.services.translation_service import TranslationService

bp = Blueprint("translate", __name__)
translation_service = TranslationService()


@bp.route("", methods=["POST"])
@bp.route("/", methods=["POST"])
def translate_text():
    """Translates text between Telugu and English using neural, rule-based, or Sarvam AI engines."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "").strip()
    if not text:
        return jsonify({"detail": "Text cannot be empty."}), 400

    method = payload.get("method", "auto")
    auto_polish = payload.get("auto_polish", True)
    enable_legal_ai = payload.get("enable_legal_ai", True)

    x_sarvam_key = request.headers.get("X-Sarvam-Key")
    if x_sarvam_key:
        SarvamService().set_api_key(x_sarvam_key)

    try:
        res = translation_service.translate_text(
            text=text,
            method=method,
            auto_polish=auto_polish,
            enable_legal_ai=enable_legal_ai,
        )
        return jsonify({
            "original_text": res.get("original_text", text),
            "translated_text": res.get("translated_text", ""),
            "source_language": res.get("source_language", "te"),
            "target_language": res.get("target_language", "en"),
            "engine_used": res.get("engine_used", method),
            "line_pairs": res.get("line_pairs", []),
            "unclear_words": res.get("unclear_words", []),
        })
    except Exception as e:
        return jsonify({"detail": f"Translation failed: {str(e)}"}), 500


@bp.route("/suggest-word", methods=["POST"])
def suggest_word():
    """Suggests smart contextual corrections or vocabulary alternatives for a word in Telugu or English."""
    payload = request.get_json(silent=True) or {}
    word = payload.get("word", "").strip()
    language = payload.get("language", "te")
    context_sentence = payload.get("context_sentence", "")

    if not word:
        return jsonify({
            "original_word": "",
            "suggestions": [],
            "language": language,
        })

    x_sarvam_key = request.headers.get("X-Sarvam-Key")
    if x_sarvam_key:
        SarvamService().set_api_key(x_sarvam_key)

    try:
        sarvam_svc = SarvamService()
        suggestions = sarvam_svc.suggest_word_alternatives(
            word=word,
            context_sentence=context_sentence,
            language=language,
        )
        return jsonify({
            "original_word": word,
            "suggestions": suggestions,
            "language": language,
        })
    except Exception as e:
        return jsonify({"detail": f"Word suggestion failed: {str(e)}"}), 500


@bp.route("/proofread-grammar", methods=["POST"])
def proofread_grammar():
    """Proofreads and fixes Telugu grammar and OCR spelling mistakes."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "").strip()

    if not text:
        return jsonify({
            "original_text": "",
            "corrected_text": "",
            "changes_made": False,
        })

    x_sarvam_key = request.headers.get("X-Sarvam-Key")
    if x_sarvam_key:
        SarvamService().set_api_key(x_sarvam_key)

    try:
        sarvam_svc = SarvamService()
        corrected = sarvam_svc.proofread_telugu_grammar(text)
        return jsonify({
            "original_text": text,
            "corrected_text": corrected,
            "changes_made": (corrected != text),
        })
    except Exception as e:
        return jsonify({"detail": f"Grammar proofread failed: {str(e)}"}), 500
