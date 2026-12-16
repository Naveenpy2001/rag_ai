from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_question_service

from app.infrastructure.ai.gemini_provider import AIProviderError

from app.schemas.question import (
    QuestionRequest,
    QuestionResponse,
)

from app.services.question_service import QuestionService


router = APIRouter(
    prefix="/api/v1/questions",
    tags=["AI Questions"],
)


@router.post(
    "/{document_id}",
    response_model=QuestionResponse,
)
async def ask_question(
    document_id: UUID,

    payload: QuestionRequest,

    service: QuestionService = Depends(
        get_question_service
    ),
):

    try:

        result = await service.ask_question(
            document_id=document_id,
            question=payload.question,
        )

        return result

    except ValueError as exc:
        message = str(exc)

        code = (
            404 if message == "Document not found."
            else 422
        )

        raise HTTPException(
            status_code=code,
            detail=message,
        ) from exc

    except AIProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc