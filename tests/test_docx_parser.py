from ingestion.docx_parser import parse_docx
from docx import Document

def test_docx_parser(tmp_path):
    path = tmp_path / "resume.docx"
    doc = Document()
    doc.add_paragraph("Python developer built FastAPI services.")
    doc.save(path)
    text, errors, locations = parse_docx(str(path))
    assert "FastAPI" in text
    assert not errors
