class CrossEncoderReranker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self._model = None

    def rerank(self, query: str, candidates: list[dict], top_k: int = 5) -> list[dict]:
        if not candidates:
            return []
        try:
            if self._model is None:
                from sentence_transformers import CrossEncoder
                self._model = CrossEncoder(self.model_name)
            scores = self._model.predict([(query, item["chunk"]["text"]) for item in candidates])
            for item, score in zip(candidates, scores):
                item["rerank_score"] = float(score)
        except Exception:
            for item in candidates:
                item["rerank_score"] = item.get("rrf_score", item.get("score", 0.0))
        return sorted(candidates, key=lambda item: item["rerank_score"], reverse=True)[:top_k]
