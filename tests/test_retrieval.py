from rag.document_loader import load_knowledge_documents
from rag.chunker import chunk_documents
from rag.hybrid_search import reciprocal_rank_fusion

def test_knowledge_loads_and_fuses():
    docs = load_knowledge_documents()
    assert docs
    chunks = chunk_documents(docs)
    fused = reciprocal_rank_fusion([
        [{"chunk": chunks[0], "score": 1.0}],
        [{"chunk": chunks[0], "score": 0.5}],
    ])
    assert fused[0]["chunk"]["chunk_id"] == chunks[0]["chunk_id"]
