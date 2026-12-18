"""Language detection, validation, and response language helpers."""

import re
from typing import Optional

DEFAULT_LANGUAGE = "te"

SUPPORTED_LANGUAGES = {
    "te": "Telugu",
    "en": "English",
}

TELUGU_CHAR_RE = re.compile(r"[\u0c00-\u0c7f]")


def detect_language(text: str) -> str:
    """Detect Telugu script vs English fallback from user text."""
    if text and TELUGU_CHAR_RE.search(text):
        return "te"
    return "en"


def normalize_language(language: Optional[str]) -> Optional[str]:
    """Normalize language codes or full names to ISO-639-1 codes."""
    if not language:
        return None
    cleaned = language.strip().lower()
    aliases = {
        "te": "te",
        "telugu": "te",
        "తెలుగు": "te",
        "en": "en",
        "english": "en",
    }
    return aliases.get(cleaned, cleaned)


def validate_language(language: Optional[str]) -> str:
    """Validate requested language; raise ValueError for unsupported languages."""
    if not language:
        return DEFAULT_LANGUAGE
    normalized = normalize_language(language)
    if normalized not in SUPPORTED_LANGUAGES:
        raise ValueError(
            f"Language '{language}' is not supported yet. "
            "Supported languages are Telugu ('te') and English ('en')."
        )
    return normalized


def resolve_response_language(
    question: str,
    requested_language: Optional[str] = None,
) -> str:
    """Resolve the target response language from explicit request or question text."""
    if requested_language:
        return validate_language(requested_language)
    return detect_language(question)


def get_language_instruction(language_code: str) -> str:
    """Return strict Gemini prompt instructions for the chosen output language."""
    if language_code == "te":
        return (
            "RESPONSE LANGUAGE: Telugu (తెలుగు).\n"
            "- Write the entire response, including introduction, headings, bullet points, "
            "source section labels, and expert-verification notes, in clear, natural, "
            "farmer-friendly Telugu script.\n"
            "- Preserve exact crop variety codes (e.g., RNR-15048, BPT-5204), numeric "
            "measurements, official document filenames, and page numbers accurately.\n"
            "- If the retrieved passages are in English, translate and explain ONLY the "
            "evidence supported by those passages into Telugu without adding new claims."
        )
    return (
        "RESPONSE LANGUAGE: English.\n"
        "- Write the entire response in clear, simple, farmer-friendly English.\n"
        "- If any retrieved passage is in Telugu, translate and explain ONLY the "
        "evidence supported by that passage into English without adding new claims."
    )


def get_empty_question_message(language_code: str) -> str:
    """Return localized prompt when question is empty."""
    if language_code == "te":
        return "దయచేసి వ్యవసాయానికి సంబంధించిన ప్రశ్నను నమోదు చేయండి."
    return "Please enter an agricultural question."


def get_no_results_message(language_code: str, state: str) -> str:
    """Return localized fallback when no supporting documents are retrieved."""
    if language_code == "te":
        return (
            f"అందుబాటులో ఉన్న {state} వ్యవసాయ పత్రాలలో ఈ ప్రశ్నకు సరిపోయే తగిన సమాచారం "
            "కనుగొనబడలేదు. దయచేసి మరింత స్పష్టమైన ప్రశ్న అడగండి లేదా మీ స్థానిక "
            "వ్యవసాయ అధికారిని సంప్రదించండి."
        )
    return (
        "I could not find sufficiently relevant information "
        f"for this question in the available {state} documents. "
        "Please try a more specific question or consult a "
        "local agricultural expert."
    )


def get_generation_error_message(language_code: str) -> str:
    """Return localized fallback when LLM generation fails."""
    if language_code == "te":
        return (
            "సంబంధిత వ్యవసాయ పత్రాలు కనుగొనబడ్డాయి, కానీ AI సమాధాన సేవ తాత్కాలికంగా "
            "అందుబాటులో లేదు. దయచేసి కొద్దిసేపటి తర్వాత మళ్లీ ప్రయత్నించండి. పత్రాల "
            "ఆధారాలు క్రింద ఇవ్వబడ్డాయి."
        )
    return (
        "The relevant agricultural documents were retrieved, "
        "but the AI answer service is temporarily unavailable. "
        "Please try again later. Your source references "
        "are provided below."
    )

