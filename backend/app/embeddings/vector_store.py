
from pathlib import Path
from langchain_community.vectorstores import FAISS


VECTOR_STORE_PATH = Path("data/faiss_db")


def create_vector_store(documents, embedding_model):

    if not documents:
        raise ValueError("No documents provided!")

    VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)

    batch_size = 8
    vector_store = None

    for start in range(0, len(documents), batch_size):

        batch = documents[start:start + batch_size]

        if vector_store is None:
            vector_store = FAISS.from_documents(
                documents=batch,
                embedding=embedding_model
            )
        else:
            vector_store.add_documents(batch)

        completed = min(start + batch_size, len(documents))
        print(f"Indexed {completed}/{len(documents)} documents")

    vector_store.save_local(str(VECTOR_STORE_PATH))

    print("FAISS index saved successfully!")

    return vector_store


def get_existing_vector_store(embedding_model):

    if not VECTOR_STORE_PATH.exists():
        raise FileNotFoundError(
            f"FAISS index not found at: {VECTOR_STORE_PATH}"
        )

    index_file = VECTOR_STORE_PATH / "index.faiss"

    if not index_file.exists():
        raise FileNotFoundError(
            f"FAISS index file not found: {index_file}"
        )

    vector_store = FAISS.load_local(
        folder_path=str(VECTOR_STORE_PATH),
        embeddings=embedding_model,
        allow_dangerous_deserialization=True
    )

    print("Connected to existing FAISS index!")

    return vector_store
