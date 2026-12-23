from sentence_transformers import CrossEncoder


RERANKER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_reranker = None


def get_reranker():
    global _reranker

    if _reranker is None:
        _reranker = CrossEncoder(
            RERANKER_MODEL_NAME,
            device="cpu"
        )

    return _reranker


def rerank_results(query: str,retrieved_results: list,top_k: int = 5):

    
    if not query.strip():
        raise ValueError("Search query cannot be empty!")

    if not retrieved_results:
        return []

    reranker = get_reranker()

    pairs = [
        (query, result["content"])
        for result in retrieved_results
    ]

    scores = reranker.predict(
        pairs,
        batch_size=16,
        show_progress_bar=False
    )

    reranked_results = []

    for result, score in zip(retrieved_results, scores):
        reranked_results.append({
            **result,
            "rerank_score": float(score)
        })

    reranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return reranked_results[:top_k]