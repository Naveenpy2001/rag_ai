from uuid import UUID

from app.domain.repositories.ai_provider import AIProvider
from app.domain.repositories.doc_repo import DocumentRepository


class QuestionService:

    def __init__(
        self,
        ai_provider: AIProvider,
        document_repository: DocumentRepository,
        top_k: int = 5,
    ):

        self.ai_provider = ai_provider
        self.document_repository = document_repository
        self.top_k = top_k

    async def ask_question(
        self,
        document_id: UUID,
        question: str,
    ) -> dict:

        # Step 1: Check whether document exists
        document = await self.document_repository.get_document(
            document_id
        )

        if document is None:
            raise ValueError("Document not found.")

        # Step 2: Convert question into embedding
        question_embeddings = await self.ai_provider.generate_embeddings(
            [question]
        )

        question_embedding = question_embeddings[0]

        # Step 3: Search similar chunks in PostgreSQL
        relevant_chunks = (
            await self.document_repository.search_similar_chunks(
                document_id=document_id,
                embedding=question_embedding,
                limit=self.top_k,
            )
        )

        if not relevant_chunks:
            raise ValueError(
                "No relevant information found in document."
            )

        # Step 4: Prepare context for LLM
        context_parts = []

        for chunk in relevant_chunks:

            context_parts.append(
                f"""
                [Page {chunk['page_number']}]

                {chunk['content']}
                """
            )

        context = "\n\n".join(context_parts)

        # Step 5: Generate answer using AI
        answer = await self.ai_provider.generate_answer(
            question=question,
            context=context,
        )

        # Step 6: Return answer and source pages
        sources = [
            {
                "page_number": chunk["page_number"],
                "similarity": round(
                    float(chunk["similarity"]),
                    4,
                ),
            }
            for chunk in relevant_chunks
        ]

        return {
            "document_id": str(document_id),
            "question": question,
            "answer": answer,
            "sources": sources,
        }