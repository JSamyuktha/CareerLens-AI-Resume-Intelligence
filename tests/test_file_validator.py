from ingestion.file_validator import validate_upload

def test_accepts_pdf():
    assert validate_upload("resume.pdf", b"%PDF-1.4", 10)[0]

def test_rejects_txt():
    assert not validate_upload("resume.txt", b"text", 10)[0]
