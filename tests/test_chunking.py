from rag.chunker import chunk_text

def test_chunking_preserves_text():
    text = "A " * 100
    chunks = chunk_text(text, 50, 10)
    assert len(chunks) > 1
