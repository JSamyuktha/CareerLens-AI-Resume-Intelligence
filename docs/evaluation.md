# Evaluation

Use synthetic or consented test resumes and job descriptions. Track parsing success,
extraction precision/recall/F1, retrieval Precision@K, Recall@K, MRR, reranking improvement,
evidence classification accuracy, unsupported-recommendation rate, and latency.

The initial runner is in `evaluation/run_evaluation.py`. Labels in `evaluation/labels/` are
small examples and must be expanded before drawing production-quality conclusions.
