from uuid import UUID

import pytest

from app.domain.entities.document import Document
from app.services.chunking_service import ChunkingService
from app.services.document_service import DocumentService


def test_chunking_service():

    service = ChunkingService(
        chunk_size=20,
        chunk_overlap=5,
    )

    pages = [
        (1, "FastAPI is a Python framework for building APIs.")
    ]

    chunks = service.create_chunks(pages)

    assert len(chunks) > 1

    assert chunks[0][0] == 1

    assert chunks[0][2]


class FakePDFExtractor:

    def extract_pages(self, pdf_bytes):

        return [
            (1, "FastAPI is a Python framework.")
        ]


class FakeAIProvider:

    async def generate_embeddings(self, texts):

        return [
            [0.1] * 1536
            for _ in texts
        ]

    async def generate_answer(self, question, context):

        return "FastAPI is a Python framework."


class FakeDocumentRepository:

    async def save_document(self, document, chunks):

        return document

    async def get_document(self, document_id):

        return None

    async def delete_document(self, document_id):

        return False

    async def search_similar_chunks(
        self,
        document_id,
        embedding,
        limit,
    ):

        return []


@pytest.mark.asyncio
async def test_upload_document():

    service = DocumentService(
        pdf_extractor=FakePDFExtractor(),
        chunking_service=ChunkingService(),
        ai_provider=FakeAIProvider(),
        document_repository=FakeDocumentRepository(),
    )

    result = await service.upload_document(
        filename="fastapi.pdf",
        pdf_bytes=b"fake-pdf-content",
    )

    assert isinstance(result.id, UUID)

    assert result.filename == "fastapi.pdf"