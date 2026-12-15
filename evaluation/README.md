# CareerLens Evaluation

The evaluation package provides repeatable synthetic and consented-example metrics:
precision, recall, F1, Precision@K, Recall@K, MRR, reranking review, and evidence
classification accuracy.

Run `python -m evaluation.run_evaluation`. Extend the labels and sample data before
reporting quality results; do not use LLM self-evaluation as the only evidence.
