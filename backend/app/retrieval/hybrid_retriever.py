from app.retrieval.vector_retriever import vector_search
from app.retrieval.bm25_retriever import bm25_search


def reciprocal_rank_fusion(
    vector_results: list,
    bm25_results: list,
    top_k: int = 10,
    rrf_constant: int = 60
):

    fused_results = {}

    result_lists = [
        vector_results,
        bm25_results
    ]

    for results in result_lists:

        for rank, result in enumerate(results, start=1):

            content = result["content"]
            metadata = result["metadata"]

            key = (
                content,
                metadata.get("source"),
                metadata.get("start_time"),
                metadata.get("timestamp"),
                metadata.get("page")
            )

            if key not in fused_results:

                fused_results[key] = {
                    **result,
                    "rrf_score": 0
                }

            fused_results[key]["rrf_score"] += (
                1 / (rrf_constant + rank)
            )

    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    return ranked_results[:top_k]


def hybrid_search(
    vector_store,
    bm25_retriever,
    query: str,
    vector_top_k: int = 10,
    bm25_top_k: int = 10,
    final_top_k: int = 10
):

    vector_results = vector_search(
        vector_store,
        query,
        vector_top_k
    )

    bm25_retriever.k = bm25_top_k

    bm25_results = bm25_search(
        bm25_retriever,
        query
    )

    return reciprocal_rank_fusion(
        vector_results,
        bm25_results,
        top_k=final_top_k
    )