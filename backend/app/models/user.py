from pydantic import BaseModel,EmailStr,Field
from datetime import datetime,timezone
from typing import Literal
from bson import ObjectId



class UserCreate(BaseModel):
    full_name:str = Field(min_length=2,max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)



class UserInDB(BaseModel):
    full_name: str
    email: EmailStr
    hashed_password: str
    role: Literal["admin", "employee"] = "employee"
    is_active: bool = True
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

