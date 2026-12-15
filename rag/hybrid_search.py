def reciprocal_rank_fusion(result_lists: list[list[dict]], k: int = 60) -> list[dict]:
    fused: dict[str, dict] = {}
    for results in result_lists:
        for rank, result in enumerate(results, start=1):
            chunk = result["chunk"]
            chunk_id = chunk["chunk_id"]
            entry = fused.setdefault(chunk_id, {"chunk": chunk, "rrf_score": 0.0})
            entry["rrf_score"] += 1.0 / (k + rank)
    return sorted(fused.values(), key=lambda item: item["rrf_score"], reverse=True)
