from ingestion.pdf_parser import parse_pdf

def test_missing_pdf(tmp_path):
    text, errors, _ = parse_pdf(str(tmp_path / "missing.pdf"))
    assert text == ""
    assert errors
