from fastapi import Request

from app.services.chunking_service import ChunkingService
from app.services.document_service import DocumentService
from app.services.question_service import QuestionService

from app.infrastructure.repositories.postgres_vector_repo import (
    PostgresVectorRepository,
)

from app.infrastructure.pdf.pdf_extractor import PyMuPDFExtractor


def get_document_repository(request: Request):

    return PostgresVectorRepository(
        pool=request.app.state.db_pool
    )


def get_document_service(request: Request):

    settings = request.app.state.settings

    repository = get_document_repository(request)

    return DocumentService(
        pdf_extractor=PyMuPDFExtractor(),

        chunking_service=ChunkingService(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        ),

        ai_provider=request.app.state.ai_provider,

        document_repository=repository,
    )


def get_question_service(request: Request):

    settings = request.app.state.settings

    repository = get_document_repository(request)

    return QuestionService(
        ai_provider=request.app.state.ai_provider,
        document_repository=repository,
        top_k=settings.TOP_K,
    )