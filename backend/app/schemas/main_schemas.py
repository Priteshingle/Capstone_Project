from pydantic import BaseModel,Field,field_validator,EmailStr



from pydantic import model_validator

class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):
        if not value.strip():
            raise ValueError(
                "Question cannot be empty or whitespace!"
            )
        return value.strip()




class SourceResponse(BaseModel):
    document_number: int
    source: str
    page: int | None = None
    start_time: float | None = None
    end_time: float | None = None
    timestamp: float | None = None


class AnswerResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceResponse]




class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    user_id: str
    email: EmailStr
    role: str







class ChangePasswordRequest(BaseModel):

    current_password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )

    new_password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )

    confirm_password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )

    @model_validator(mode="after")
    def validate_passwords(self):

        if self.new_password != self.confirm_password:
            raise ValueError(
                "New password and confirm password do not match!"
            )

        if self.current_password == self.new_password:
            raise ValueError(
                "New password must be different from current password!"
            )

        return self
