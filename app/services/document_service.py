from uuid import uuid4

from app.domain.entities.document import Document
from app.domain.entities.chunk import DocumentChunk

from app.domain.repositories.ai_provider import AIProvider
from app.domain.repositories.doc_repo import DocumentRepository
from app.domain.repositories.pdf_extractor import PDFExtractor

from app.services.chunking_service import ChunkingService


class DocumentService:

    def __init__(
        self,
        pdf_extractor: PDFExtractor,
        chunking_service: ChunkingService,
        ai_provider: AIProvider,
        document_repository: DocumentRepository,
    ):

        self.pdf_extractor = pdf_extractor
        self.chunking_service = chunking_service
        self.ai_provider = ai_provider
        self.document_repository = document_repository

    async def upload_document(
        self,
        filename: str,
        pdf_bytes: bytes,
    ) -> Document:

        # Step 1: Extract text from PDF
        import asyncio

        pages = await asyncio.to_thread(
            self.pdf_extractor.extract_pages,
            pdf_bytes,
        )

        if not pages:
            raise ValueError("PDF does not contain readable text.")

        # Step 2: Split extracted text into chunks
        raw_chunks = self.chunking_service.create_chunks(
            pages
        )

        if not raw_chunks:
            raise ValueError("No chunks generated from PDF.")

        # Step 3: Extract chunk texts
        chunk_texts = [
            content
            for _, _, content in raw_chunks
        ]

        # Step 4: Generate embeddings in batches
        embeddings = []

        batch_size = 100

        for start in range(0, len(chunk_texts), batch_size):

            batch = chunk_texts[start:start + batch_size]

            batch_embeddings = await self.ai_provider.generate_embeddings(
                batch
            )

            if len(batch_embeddings) != len(batch):
                raise RuntimeError(
                    "Embedding response count does not match input count."
                )

            embeddings.extend(batch_embeddings)

        # Step 5: Create domain chunk objects
        chunks = [
            DocumentChunk(
                content=content,
                page_number=page_number,
                chunk_index=chunk_index,
                embedding=embedding,
            )
            for (page_number, chunk_index, content), embedding
            in zip(raw_chunks, embeddings, strict=True)
        ]

        # Step 6: Create document entity
        document = Document(
            id=uuid4(),
            filename=filename,
            total_pages=len(pages),
        )

        # Step 7: Save document and chunks
        return await self.document_repository.save_document(
            document=document,
            chunks=chunks,
        )

    async def get_document(
        self,
        document_id,
    ) -> Document | None:

        return await self.document_repository.get_document(
            document_id
        )

    async def delete_document(
        self,
        document_id,
    ) -> bool:

        return await self.document_repository.delete_document(
            document_id
        )