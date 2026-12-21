
import re
from difflib import SequenceMatcher



UI_NOISE = {
    "home",
    "insert",
    "page layout",
    "references",
    "review",
    "view",
    "tools",
    "menu",
    "sign in",
    "upgrade",
    "format painter",
    "find and select",
    "replace",
    "spell check",
    "type here to search",
    "normal web",
    "html code",
    "hyperlink",
    "share",
}


def normalize_text(text: str) -> str:
    """Normalize whitespace and remove unwanted characters."""

    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[|_]+", " ", text)

    return text.strip()


def remove_ui_noise(text: str) -> str:
    """Remove common application interface labels."""

    for phrase in UI_NOISE:
        pattern = r"\b" + re.escape(phrase) + r"\b"
        text = re.sub(pattern, " ", text, flags=re.IGNORECASE)

    return normalize_text(text)


def remove_short_fragments(text: str) -> str:
    """Remove isolated initials and very short OCR fragments."""

    words = text.split()
    cleaned_words = []

    for word in words:
        # Remove isolated initials such as UD, SB, AK
        if re.fullmatch(r"[A-Z]{1,2}", word):
            continue

        cleaned_words.append(word)

    return " ".join(cleaned_words)


def is_duplicate(text: str, previous_texts: list) -> bool:
    """Check whether similar content was already extracted."""

    normalized = text.lower()

    for previous in previous_texts:

        similarity = SequenceMatcher(
            None,
            normalized,
            previous.lower()
        ).ratio()

        if similarity >= 0.92:
            return True

    return False


def clean_ocr_results(ocr_results: list) -> list:
    """Clean OCR output while preserving timestamps and source paths."""

    cleaned_results = []
    previous_texts = []

    for result in ocr_results:

        original_text = result.get("text", "")

        if not original_text.strip():
            continue

        text = normalize_text(original_text)
        text = remove_ui_noise(text)
        text = remove_short_fragments(text)

        # Ignore very short remaining text
        if len(text) < 20:
            continue

        # Avoid storing nearly identical consecutive slide content
        if is_duplicate(text, previous_texts):
            continue

        cleaned_results.append({
            "timestamp": result.get("timestamp"),
            "frame_path": result.get("frame_path"),
            "text": text
        })

        previous_texts.append(text)

    return cleaned_results
