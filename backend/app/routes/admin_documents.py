
import os
from uuid import uuid4
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    Request
)

from app.security.dependencies import get_current_admin
from app.database.document_repository import create_document_record


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)

DATA_DIR = Path("data") / "uploads"

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx"
}


# ----------------------------------
# Upload document (Admin only)
# ----------------------------------

@router.post("/upload")
def upload_document(
    request: Request,
    file: UploadFile = File(...),
    current_admin: dict = Depends(get_current_admin)
):

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type!"
        )

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    document_id = str(uuid4())
    stored_filename = f"{document_id}{extension}"
    file_path = DATA_DIR / stored_filename

    vector_ids = []
    database = None
    rag = None

    try:

        with open(file_path, "wb") as buffer:

            while content := file.file.read(1024 * 1024):
                buffer.write(content)

        database = request.app.state.database
        rag = request.app.state.rag

        vector_ids = rag.add_uploaded_document(
            file_path=str(file_path),
            document_id=document_id,
            original_filename=file.filename
        )

        document = create_document_record(
            database=database,
            document_id=document_id,
            filename=file.filename,
            file_type=extension,
            uploaded_by=current_admin["user_id"],
            storage_path=str(file_path),
            vector_ids=vector_ids
        )

        database["documents"].update_one(
            {"document_id": document_id},
            {"$set": {"status": "processed"}}
        )

        return {
            "message": "Document uploaded and indexed successfully!",
            "document_id": document_id,
            "filename": document["filename"],
            "chunks_added": len(vector_ids),
            "status": "processed"
        }

    except Exception as error:

        print(f"Document upload error: {error}")

        if rag is not None and vector_ids:

            try:
                rag.remove_uploaded_document(vector_ids)

            except Exception as rollback_error:
                print(f"FAISS rollback failed: {rollback_error}")

        if database is not None:

            try:
                database["documents"].delete_one(
                    {"document_id": document_id}
                )

            except Exception as db_error:
                print(f"MongoDB cleanup failed: {db_error}")

        if file_path.exists():

            try:
                os.remove(file_path)

            except OSError as file_error:
                print(f"File cleanup failed: {file_error}")

        raise HTTPException(
            status_code=500,
            detail="Document upload failed!"
        )

    finally:
        file.file.close()


# ----------------------------------
# List documents (Admin only)
# ----------------------------------

@router.get("/")

@router.get("/")
def get_all_documents(
    request: Request,
    current_admin: dict = Depends(get_current_admin)
):

    try:

        database = request.app.state.database

        # 1. Get uploaded documents from MongoDB
        uploaded_documents = list(
            database["documents"].find(
                {},
                {
                    "_id": 0,
                    "document_id": 1,
                    "filename": 1,
                    "file_type": 1,
                    "uploaded_at": 1,
                    "status": 1
                }
            ).sort("uploaded_at", -1)
        )

        # Mark MongoDB documents
        for document in uploaded_documents:
            document["origin"] = "uploaded"

        # 2. Scan original local data files
        local_documents = []

        data_dir = Path("data")

        allowed_extensions = {
            ".pdf",
            ".docx",
            ".xlsx",
            ".mp4"
        }

        excluded_directories = {
            "uploads",
            "faiss_db"
        }

        for file_path in data_dir.rglob("*"):

            if not file_path.is_file():
                continue

            # Exclude generated and uploaded directories
            relative_path = file_path.relative_to(data_dir)

            if any(
                part.lower() in excluded_directories
                for part in relative_path.parts[:-1]
            ):
                continue

            if file_path.suffix.lower() not in allowed_extensions:
                continue

            local_documents.append({
                "filename": file_path.name,
                "file_type": file_path.suffix.lower(),
                "storage_path": str(file_path),
                "origin": "local"
            })

        return {
            "total_documents": (
                len(uploaded_documents) +
                len(local_documents)
            ),
            "uploaded_documents": uploaded_documents,
            "local_documents": local_documents
        }

    except Exception as error:

        print(f"Document listing error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve documents!"
        )



# ----------------------------------
# Delete document (Admin only)
# ----------------------------------

@router.delete("/{document_id}")
def delete_document(
    document_id: str,
    request: Request,
    current_admin: dict = Depends(get_current_admin)
):

    database = request.app.state.database
    rag = request.app.state.rag

    # Find document in MongoDB
    document = database["documents"].find_one(
        {"document_id": document_id}
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found!"
        )

    try:

        # Remove document chunks from FAISS
        vector_ids = document.get("vector_ids", [])

        if vector_ids:
            rag.remove_uploaded_document(vector_ids)

        # Delete physical file
        file_path = Path(document["storage_path"])

        if file_path.exists():
            os.remove(file_path)

        # Delete MongoDB record
        database["documents"].delete_one(
            {"document_id": document_id}
        )

        return {
            "message": "Document deleted successfully!",
            "document_id": document_id,
            "filename": document["filename"]
        }

    except Exception as error:

        print(f"Document deletion error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Document deletion failed!"
        )
