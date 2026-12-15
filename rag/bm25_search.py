import re
try:
    from rank_bm25 import BM25Okapi
except ImportError:
    BM25Okapi = None

class BM25Index:
    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        tokenized = [re.findall(r"\w+", chunk["text"].lower()) for chunk in chunks]
        self.index = BM25Okapi(tokenized) if BM25Okapi and tokenized else None

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        if not self.index:
            return []
        scores = self.index.get_scores(re.findall(r"\w+", query.lower()))
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [{"chunk": self.chunks[i], "score": float(scores[i])} for i in ranked if scores[i] > 0]
