import json
from pathlib import Path
from evaluation.retrieval_metrics import precision_at_k, recall_at_k, reciprocal_rank

def run():
    base = Path(__file__).parent
    judgments = json.loads((base / "labels" / "relevance_judgments.json").read_text())
    outputs = []
    for query in judgments:
        ranked = query["baseline_ranking"]
        relevant = set(query["relevant"])
        outputs.append({
            "query": query["query"],
            "precision_at_3": precision_at_k(relevant, ranked, 3),
            "recall_at_3": recall_at_k(relevant, ranked, 3),
            "mrr": reciprocal_rank(relevant, ranked),
        })
    print(json.dumps(outputs, indent=2))

if __name__ == "__main__":
    run()
