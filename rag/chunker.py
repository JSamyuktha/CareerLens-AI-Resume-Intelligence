import re

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks

def chunk_documents(documents: list[dict], chunk_size: int = 800, overlap: int = 100) -> list[dict]:
    chunks = []
    for document in documents:
        for order, text in enumerate(chunk_text(document["content"], chunk_size, overlap)):
            chunks.append({
                "document_id": document["id"],
                "chunk_id": f'{document["id"]}-{order}',
                "title": document["title"],
                "category": document["category"],
                "canonical_skill": document["canonical_skill"],
                "source_url": document["source_url"],
                "source_type": document["source_type"],
                "text": text,
                "chunk_order": order,
            })
    return chunks
