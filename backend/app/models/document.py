from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Literal


class DocumentCreate(BaseModel):
    filename: str
    file_type: Literal[
        "pdf",
        "excel",
        "word",
        "video",
        "other"
    ]
    uploaded_by: str





class DocumentInDB(BaseModel):
    filename: str
    original_filename: str
    file_type: str

    s3_key: str

    uploaded_by: str

    allowed_user_ids: list[str] = Field(default_factory=list)

    status: Literal[
        "pending",
        "processing",
        "completed",
        "failed"
    ] = "pending"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )



