from uuid import UUID

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000,
    )


class SourceResponse(BaseModel):

    page_number: int

    similarity: float


class QuestionResponse(BaseModel):

    document_id: UUID

    question: str

    answer: str

    sources: list[SourceResponse]