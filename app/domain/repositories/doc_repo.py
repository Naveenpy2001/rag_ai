from typing import Protocol
from uuid import UUID

from app.domain.entities.document import Document
from app.domain.entities.chunk import DocumentChunk


class DocumentRepository(Protocol):

    async def save_document(
        self,
        document: Document,
        chunks: list[DocumentChunk],
    ) -> Document:
        ...

    async def get_document(
        self,
        document_id: UUID,
    ) -> Document | None:
        ...

    async def delete_document(
        self,
        document_id: UUID,
    ) -> bool:
        ...

    async def search_similar_chunks(
        self,
        document_id: UUID,
        embedding: list[float],
        limit: int,
    ) -> list[dict]:
        ...