
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document


def create_bm25_retriever(
    documents: list[Document],
    top_k: int = 5
):

    if not documents:
        raise ValueError("No documents provided for BM25!")

    retriever = BM25Retriever.from_documents(
        documents
    )

    retriever.k = top_k

    return retriever


def bm25_search(
    retriever,
    query: str
):

    if not query.strip():
        raise ValueError("Search query cannot be empty!")

    results = retriever.invoke(query)

    retrieved_documents = []

    for document in results:

        retrieved_documents.append({
            "content": document.page_content,
            "metadata": document.metadata,
            "score": None,
            "retrieval_type": "bm25"
        })

    return retrieved_documents
