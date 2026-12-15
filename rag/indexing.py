from rag.document_loader import load_knowledge_documents
from rag.chunker import chunk_documents
from rag.embeddings import EmbeddingProvider
from rag.qdrant_store import QdrantStore
from rag.bm25_search import BM25Index

class KnowledgeIndex:
    def __init__(self, qdrant_url: str = "http://localhost:6333", qdrant_api_key: str = ""):
        documents = load_knowledge_documents()
        self.chunks = chunk_documents(documents)
        self.embeddings = EmbeddingProvider()
        vectors = self.embeddings.encode([chunk["text"] for chunk in self.chunks])
        self.vector_store = QdrantStore(qdrant_url, qdrant_api_key)
        self.vector_store.upsert(vectors, self.chunks)
        self.bm25 = BM25Index(self.chunks)
