
def vector_search(
    vector_store,
    query: str,
    top_k: int = 5
):
    """
    Retrieve relevant document chunks using vector similarity.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty!")

    results = vector_store.similarity_search_with_score(
        query=query,
        k=top_k
    )

    retrieved_documents = []

    for document, score in results:

        retrieved_documents.append({
            "content": document.page_content,
            "metadata": document.metadata,
            "score": score,
            "retrieval_type": "vector"
        })

    return retrieved_documents
