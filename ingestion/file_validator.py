from pathlib import Path

ALLOWED_EXTENSIONS = {".pdf", ".docx"}

def validate_upload(filename: str, content: bytes, max_mb: int = 10) -> tuple[bool, str]:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return False, "Unsupported file type. Upload a PDF or DOCX resume."
    if not content:
        return False, "The uploaded file is empty."
    if len(content) > max_mb * 1024 * 1024:
        return False, f"The file exceeds the {max_mb} MB upload limit."
    return True, ""
