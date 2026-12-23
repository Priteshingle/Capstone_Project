# from app.rag_pipeline import RAGPipeline
# from app.retrieval.hybrid_retriever import hybrid_search
# from app.retrieval.reranker import rerank_results

# rag = RAGPipeline()
# rag.initialize()

# query = "What is the meant by Shipping?"

# # Step 1: Hybrid retrieval
# results = hybrid_search(
#     vector_store=rag.vector_store,
#     bm25_retriever=rag.bm25_retriever,
#     query=query,
#     vector_top_k=10,
#     bm25_top_k=10,
#     final_top_k=10
# )

# # Step 2: Reranking
# reranked_results = rerank_results(
#     query=query,
#     retrieved_results=results,
#     top_k=5
# )

# # Step 3: Display results
# print("\n========== BEFORE RERANKING ==========")

# for index, result in enumerate(results, start=1):
#     print(f"\nRank: {index}")
#     print("Source:", result["metadata"].get("source"))
#     print("RRF Score:", result["rrf_score"])
#     print("Content:", result["content"][:200])

# print("\n========== AFTER RERANKING ==========")

# for index, result in enumerate(reranked_results, start=1):
#     print(f"\nRank: {index}")
#     print("Source:", result["metadata"].get("source"))
#     print("Reranker Score:", result["rerank_score"])
#     print("Content:", result["content"][:200])



from app.rag_pipeline import RAGPipeline

# Initialize RAG
rag = RAGPipeline()
rag.initialize()

# Ask a question
query = "What is the meant by Shipping?"

# Run complete RAG pipeline
answer = rag.query(query)

# Display final answer
print("\n========== FINAL RAG ANSWER ==========")
print(answer)