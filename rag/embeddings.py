class EmbeddingProvider:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
            except Exception:
                self._model = False
        return self._model

    def encode(self, texts: list[str]) -> list[list[float]]:
        model = self._load()
        if not model:
            return [[float(sum(map(ord, text)) % 997) / 997] * 384 for text in texts]
        return model.encode(texts, normalize_embeddings=True).tolist()
