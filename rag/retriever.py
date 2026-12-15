
import os
from functools import lru_cache

from rag.indexing import KnowledgeIndex
from rag.embeddings import EmbeddingProvider
from rag.hybrid_search import reciprocal_rank_fusion
from rag.reranker import CrossEncoderReranker


class Retriever:
    def __init__(self):
        self.index = KnowledgeIndex()
        self.lightweight = self.index.lightweight

        if self.lightweight:
            self.embeddings = None
            self.reranker = None
        else:
            self.embeddings = EmbeddingProvider()
            self.reranker = CrossEncoderReranker()

    def retrieve(
        self,
        query: str,
        vector_top_k: int = 10,
        bm25_top_k: int = 10,
        final_top_k: int = 5
    ) -> list[dict]:

        bm25_results = self.index.bm25.search(query, bm25_top_k)

        if self.lightweight:
            reranked = sorted(
                bm25_results,
                key=lambda item: item.get("score", 0.0),
                reverse=True
            )[:final_top_k]
        else:
            vector = self.embeddings.encode([query])[0]
            vector_results = self.vector_store_search(vector, vector_top_k)
            merged = reciprocal_rank_fusion(
                [vector_results, bm25_results]
            )
            reranked = self.reranker.rerank(
                query, merged, final_top_k
            )

        return [{
            "source_id": item["chunk"]["chunk_id"],
            "text": item["chunk"]["text"],
            "title": item["chunk"]["title"],
            "category": item["chunk"]["category"],
            "canonical_skill": item["chunk"]["canonical_skill"],
            "source_url": item["chunk"]["source_url"],
            "rerank_score": item.get(
                "rerank_score",
                item.get("score", 0.0)
            ),
        } for item in reranked]

    def vector_store_search(
        self,
        vector: list[float],
        top_k: int
    ) -> list[dict]:
        return self.index.vector_store.search(vector, top_k)


@lru_cache
def get_retriever() -> Retriever:
    return Retriever()
