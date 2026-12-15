from rag.embeddings import EmbeddingProvider

def test_fallback_embedding_dimensions():
    embeddings = EmbeddingProvider().encode(["Python"])
    assert len(embeddings[0]) == 384
