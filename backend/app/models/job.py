from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Literal


class JobInDB(BaseModel):
    document_id: str
    task_id: str | None = None

    task_type: Literal[
        "process_document",
        "reindex_document",
        "delete_document"
    ]

    status: Literal[
        "pending",
        "processing",
        "completed",
        "failed"
    ] = "pending"

    error_message: str | None = None

    retry_count: int = 0

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )