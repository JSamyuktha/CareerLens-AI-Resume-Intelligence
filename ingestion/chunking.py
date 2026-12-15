from rag.chunker import chunk_text

def chunk_document(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    return chunk_text(text, chunk_size, overlap)
