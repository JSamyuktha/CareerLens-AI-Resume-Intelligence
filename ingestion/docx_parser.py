from docx import Document
from ingestion.text_cleaner import clean_text

def parse_docx(path: str) -> tuple[str, list[str], list[dict]]:
    try:
        document = Document(path)
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            paragraphs.extend(" | ".join(cell.text.strip() for cell in row.cells)
                              for row in table.rows)
    except Exception as exc:
        return "", [f"Could not read DOCX: {exc}"], []
    text = clean_text("\n".join(paragraphs))
    if not text:
        return "", ["The DOCX file contains no readable text."], []
    return text, [], [{"section": "Document", "text_preview": text[:200]}]
