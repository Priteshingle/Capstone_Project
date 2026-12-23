from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    file_type: str
    uploaded_by: str
    uploaded_at: datetime
    status: str = "processed"