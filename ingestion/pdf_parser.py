from pathlib import Path
from ingestion.text_cleaner import clean_text

def parse_pdf(path: str) -> tuple[str, list[str], list[dict]]:
    try:
        import fitz
    except ImportError:
        return "", ["PyMuPDF is not installed."], []
    pages: list[str] = []
    locations: list[dict] = []
    try:
        with fitz.open(path) as document:
            for index, page in enumerate(document, start=1):
                text = page.get_text("text")
                if text.strip():
                    pages.append(text)
                    locations.append({"page": index, "text_preview": text[:200]})
    except Exception as exc:
        return "", [f"Could not read PDF: {exc}"], []
    text = clean_text("\n".join(pages))
    if not text:
        return "", ["This appears to be an image-only or scanned PDF. Text extraction is unsupported in this release."], locations
    return text, [], locations
