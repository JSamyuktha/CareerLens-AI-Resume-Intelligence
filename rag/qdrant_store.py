class QdrantStore:
    def __init__(self, url: str = "http://localhost:6333", api_key: str = ""):
        self.url = url
        self.api_key = api_key
        self._points: list[dict] = []

    def upsert(self, vectors: list[list[float]], chunks: list[dict]) -> None:
        self._points = [{"vector": vector, "chunk": chunk} for vector, chunk in zip(vectors, chunks)]

    def search(self, vector: list[float], top_k: int = 10) -> list[dict]:
        if not self._points:
            return []
        def dot(a: list[float], b: list[float]) -> float:
            return sum(x * y for x, y in zip(a, b))
        ranked = sorted(self._points, key=lambda point: dot(vector, point["vector"]), reverse=True)[:top_k]
        return [{"chunk": point["chunk"], "score": dot(vector, point["vector"])} for point in ranked]
