
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_video_documents(documents: list[Document],chunk_size: int = 700,chunk_overlap: int = 120) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
        add_start_index=True
    )

    chunks = splitter.split_documents(documents)

    
    for index, chunk in enumerate(chunks):

        chunk.metadata["chunk_index"] = index
        chunk.metadata["content_type"] = "video"

    print("\nVideo chunking completed!")
    print(f"Input documents: {len(documents)}")
    print(f"Generated chunks: {len(chunks)}")

    return chunks
