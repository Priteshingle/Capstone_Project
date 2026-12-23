
import re
from pathlib import Path

from langchain_core.documents import Document

from app.ingestion.loaders.pdf_loader import load_pdf
from app.ingestion.loaders.word_loader import load_word
from app.ingestion.loaders.excel_loader import load_excel

from app.ingestion.video.video_document_builder import (
    build_video_documents
)

from app.chunking.document_chunker import chunk_documents
from app.chunking.video_chunker import chunk_video_documents

from app.embeddings.embedding_model import get_embedding_model
from app.embeddings.vector_store import (
    create_vector_store,
    get_existing_vector_store
)

from app.retrieval.bm25_retriever import create_bm25_retriever
from app.retrieval.hybrid_retriever import hybrid_search
from app.retrieval.reranker import rerank_results

from app.generation.answer_generator import generate_answer


DATA_DIR = Path("data")
VECTOR_STORE_PATH = Path("data/faiss_db")

VIDEO_PATH = (
    DATA_DIR / "FMP (2)" / "Client_Shared"
    / "Session on VLM-20231215_150341-Meeting Recording.mp4"
)

TRANSCRIPT_PATH = VIDEO_PATH.with_suffix(".txt")

OCR_PATH = (
    DATA_DIR / "extracted_frames" / "cleaned_ocr_results.txt"
)


class RAGPipeline:

    def __init__(self):

        self.embedding_model = None
        self.vector_store = None
        self.bm25_retriever = None

        self.is_initialized = False

   

    def load_company_documents(self):

        documents = []

        loaders = {
            ".pdf": load_pdf,
            ".docx": load_word,
            ".xlsx": load_excel
        }

        for file_path in DATA_DIR.rglob("*"):

            if not file_path.is_file():
                continue

            if VECTOR_STORE_PATH in file_path.parents:
                continue

            loader = loaders.get(file_path.suffix.lower())

            if loader is None:
                continue

            print(f"Loading: {file_path.name}")

            loaded_documents = loader(str(file_path))

            for document in loaded_documents:

                document.metadata["source"] = str(
                    file_path.relative_to(DATA_DIR)
                )

                document.metadata["file_type"] = (
                    file_path.suffix.lower()
                )

            documents.extend(loaded_documents)

        return documents

    

    def load_video_documents(self):

        for path in [VIDEO_PATH, TRANSCRIPT_PATH, OCR_PATH]:

            if not path.exists():
                raise FileNotFoundError(
                    f"Required video file not found: {path}"
                )

        transcript_text = TRANSCRIPT_PATH.read_text(
            encoding="utf-8"
        )

        transcript_pattern = re.compile(
            r"\[(\d+(?:\.\d+)?)s\s*-\s*"
            r"(\d+(?:\.\d+)?)s\]\s*(.*?)"
            r"(?=\[\d+(?:\.\d+)?s\s*-|\Z)",
            re.DOTALL
        )

        transcript_documents = []

        for match in transcript_pattern.finditer(transcript_text):

            content = match.group(3).strip()

            if not content:
                continue

            transcript_documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "start_time": float(match.group(1)),
                        "end_time": float(match.group(2))
                    }
                )
            )

        print(f"Transcript segments: {len(transcript_documents)}")

        ocr_text = OCR_PATH.read_text(encoding="utf-8")

        ocr_pattern = re.compile(
            r"\[Timestamp:\s*(\d+(?:\.\d+)?)s\]"
            r"\s*(.*?)(?=\[Timestamp:|\Z)",
            re.DOTALL
        )

        cleaned_ocr_results = []

        for match in ocr_pattern.finditer(ocr_text):

            content = match.group(2).strip()

            if not content:
                continue

            cleaned_ocr_results.append({
                "timestamp": float(match.group(1)),
                "text": content
            })

        print(f"OCR records: {len(cleaned_ocr_results)}")

        return build_video_documents(
            transcript_documents=transcript_documents,
            cleaned_ocr_results=cleaned_ocr_results,
            video_path=str(VIDEO_PATH)
        )

   

    def load_all_documents(self):

        documents = self.load_company_documents()

        print(f"Regular documents loaded: {len(documents)}")

        video_documents = self.load_video_documents()

        print(f"Video documents loaded: {len(video_documents)}")

        return documents, video_documents

   

    def create_chunks(self, documents, video_documents):

        document_chunks = []

        video_chunks = []

        if documents:
            document_chunks = chunk_documents(documents)

        if video_documents:
            video_chunks = chunk_video_documents(video_documents)

        all_chunks = document_chunks + video_chunks

        print(f"Total chunks: {len(all_chunks)}")

        if not all_chunks:
            raise ValueError("No chunks generated!")

        return all_chunks

   

    def create_index(self):

        print("\nLoading company documents...")

        documents, video_documents = self.load_all_documents()

        chunks = self.create_chunks(
            documents,
            video_documents
        )

        print("\nCreating FAISS index...")

        self.vector_store = create_vector_store(
            documents=chunks,
            embedding_model=self.embedding_model
        )

        print("FAISS index created and saved successfully!")

    

    def add_uploaded_document(
        self,
        file_path: str,
        document_id: str,
        original_filename: str
    ):

        if not self.is_initialized:
            raise ValueError("Initialize RAG pipeline first!")

        file_path = Path(file_path)

        loaders = {
            ".pdf": load_pdf,
            ".docx": load_word,
            ".xlsx": load_excel
        }

        loader = loaders.get(file_path.suffix.lower())

        if loader is None:
            raise ValueError("Unsupported document type!")

        print(f"Processing uploaded document: {original_filename}")

        
        documents = loader(str(file_path))

        if not documents:
            raise ValueError("No content extracted from document!")

        
        for document in documents:

            document.metadata["document_id"] = document_id

            document.metadata["source"] = str(
                file_path.relative_to(DATA_DIR)
            )

            document.metadata["filename"] = original_filename

            document.metadata["file_type"] = (
                file_path.suffix.lower()
            )

        
        chunks = chunk_documents(documents)

        if not chunks:
            raise ValueError("No chunks generated!")

        
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id

       
        vector_ids = self.vector_store.add_documents(chunks)

        self.vector_store.save_local(str(VECTOR_STORE_PATH))

        
        indexed_documents = list(
            self.vector_store.docstore._dict.values()
        )

        self.bm25_retriever = create_bm25_retriever(
            documents=indexed_documents,
            top_k=10
        )

        print(
            f"Successfully added {len(chunks)} chunks "
            f"for {original_filename}"
        )

        return vector_ids



    
   

    def remove_uploaded_document(self, vector_ids: list):

        if not self.is_initialized:
            raise ValueError("Initialize RAG pipeline first!")

        if not vector_ids:
            print("No FAISS vectors found for deletion.")
            return 0

        print(f"Removing {len(vector_ids)} chunks from FAISS...")

        
        deleted = self.vector_store.delete(
            ids=vector_ids
        )

        if not deleted:
            raise RuntimeError("FAISS vector deletion failed!")

        
        self.vector_store.save_local(
            str(VECTOR_STORE_PATH)
        )

        
        indexed_documents = list(
            self.vector_store.docstore._dict.values()
        )

        if not indexed_documents:
            raise ValueError(
                "No documents remaining in FAISS index!"
            )

        
        new_bm25_retriever = create_bm25_retriever(
            documents=indexed_documents,
            top_k=10
        )

        self.bm25_retriever = new_bm25_retriever

        print(
            f"Successfully removed {len(vector_ids)} chunks."
        )

        return len(vector_ids)



    
    def initialize(self):

        if self.is_initialized:
            print("RAG pipeline is already initialized.")
            return

        print("\nInitializing RAG pipeline...")

        self.embedding_model = get_embedding_model()

        index_file = VECTOR_STORE_PATH / "index.faiss"
        metadata_file = VECTOR_STORE_PATH / "index.pkl"

        if index_file.exists() and metadata_file.exists():

            print("Existing FAISS index found. Loading...")

            self.vector_store = get_existing_vector_store(
                embedding_model=self.embedding_model
            )

        else:

            print("FAISS index not found. Creating index...")

            self.create_index()

        # Build BM25 once from existing indexed documents
        documents = list(
            self.vector_store.docstore._dict.values()
        )

        if not documents:
            raise ValueError("No indexed documents found!")

        print(f"Documents loaded for BM25: {len(documents)}")

        self.bm25_retriever = create_bm25_retriever(
            documents=documents,
            top_k=10
        )

        self.is_initialized = True

        print("\nRAG pipeline initialized successfully!")

    # ----------------------------------
    # Query
    # ----------------------------------

    def query(self, question: str):

        if not self.is_initialized:
            raise ValueError("Initialize RAG pipeline first!")

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty!")

        print("\nPerforming hybrid retrieval...")

        retrieved_results = hybrid_search(
            vector_store=self.vector_store,
            bm25_retriever=self.bm25_retriever,
            query=question,
            vector_top_k=10,
            bm25_top_k=10,
            final_top_k=10
        )

        print(f"Hybrid results: {len(retrieved_results)}")

        if not retrieved_results:
            return "I couldn't find relevant information in the indexed company documents."

        print("\nReranking results...")

        reranked_results = rerank_results(
            query=question,
            retrieved_results=retrieved_results,
            top_k=5
        )

        print(f"Reranked results: {len(reranked_results)}")

        if not reranked_results:
            return "I couldn't find sufficiently relevant information in the indexed company documents."

        print("\nGenerating answer...")

        answer = generate_answer(
            question=question,
            retrieved_results=reranked_results
        )

        sources = []

        for index, result in enumerate(reranked_results, start=1):
            metadata = result.get("metadata", {})

            source = {
                "document_number": index,
                "source": metadata.get("source", "Unknown"),
                "page": metadata.get("page"),
                "start_time": metadata.get("start_time"),
                "end_time": metadata.get("end_time"),
                "timestamp": metadata.get("timestamp")
            }

            sources.append(source)

        return {
            "answer": answer,
            "sources": sources
        }

if __name__ == "__main__":

    rag = RAGPipeline()

    # Runs only once when the application starts
    rag.initialize()

    while True:

        question = input("\nEnter your question (or 'exit'): ")

        if question.strip().lower() == "exit":
            break

        try:

            answer = rag.query(question)

            print("\nAnswer:")
            print(answer)

        except Exception as error:

            print(f"\nQuery error: {error}")
