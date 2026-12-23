
from datetime import datetime, timezone


def create_document_record(
    database,
    document_id: str,
    filename: str,
    file_type: str,
    uploaded_by: str,
    storage_path: str,
    vector_ids: list
):

    document = {
        "document_id": document_id,
        "filename": filename,
        "file_type": file_type,
        "uploaded_by": uploaded_by,
        "storage_path": storage_path,
        "vector_ids": vector_ids,
        "uploaded_at": datetime.now(timezone.utc),
        "status": "uploaded"
    }

    database["documents"].insert_one(document)

    return document
