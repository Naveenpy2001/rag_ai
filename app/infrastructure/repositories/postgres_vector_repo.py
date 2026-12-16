from uuid import UUID
import asyncpg
from pgvector import Vector

from app.domain.entities.document import Document
from app.domain.entities.chunk import DocumentChunk
from app.domain.repositories.doc_repo import DocumentRepository

class PostgresVectorRepository(DocumentRepository):
    def __init__(self, pool: asyncpg.Pool):
        self.pool = pool

    async def  save_document(self, document: Document, chunks: list[DocumentChunk]) -> Document:
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                query = """
                    INSERT INTO 
                        documents (
                            id,
                            filename,
                            total_pages
                        )
                    VALUES ($1, $2, $3)
                    RETURNING *
                """
                row = await conn.fetchrow(
                    query,
                    document.id,
                    document.filename,
                    document.total_pages
                )

                chunk_query = """
                INSERT INTO
                    document_chunks (
                        document_id,
                        content,
                        page_number,
                        chunk_index,
                        embedding
                    )
                VALUES ($1, $2, $3, $4, $5)
                """
                records = [
                    (
                        document.id,
                        chunk.content,
                        chunk.page_number,
                        chunk.chunk_index,
                        Vector(chunk.embedding),
                    )
                        for chunk in chunks
                ]

                await conn.executemany(
                    chunk_query,
                    records
                )
            return Document(
                id=row["id"],
                filename=row["filename"],
                total_pages=row["total_pages"],
                created_at=row["created_at"],
            )

    async def get_document(self, document_id: UUID) -> Document | None:
        query = """SELECT * FROM documents WHERE id = $1 """

        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, document_id)

        if row is None:
            return None
        return Document(
            id=row['id'],
            filename=row['filename'],
            total_pages=row['total_pages'],
            created_at=row['created_at']
        )


    async def delete_document(
        self,
        document_id: UUID,
    ) -> bool:

        query = """
            DELETE FROM documents
            WHERE id = $1
        """

        async with self.pool.acquire() as connection:

            result = await connection.execute(
                query,
                document_id,
            )

        return result == "DELETE 1"

    async def search_similar_chunks(
        self,
        document_id: UUID,
        embedding: list[float],
        limit: int,
    ) -> list[dict]:

        query = """
            SELECT
                content,
                page_number,
                chunk_index,
                1 - (embedding <=> $2) AS similarity

            FROM document_chunks

            WHERE document_id = $1

            ORDER BY embedding <=> $2

            LIMIT $3
        """

        async with self.pool.acquire() as connection:

            rows = await connection.fetch(
                query,
                document_id,
                Vector(embedding),
                limit,
            )

        return [
            dict(row)
            for row in rows
        ]