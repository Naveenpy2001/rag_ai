from app.domain.entities.chunk import DocumentChunk


class ChunkingService:
    def __init__(self, chunk_size: int = 1000, chunk_overlap:int = 150):
        if chunk_size <=0:
            raise ValueError("Chunk size must be postive.")

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def create_chunks(self, pages:list[tuple[int, str]]) -> list[tuple[int, str]]:
        chunks = []
        chunk_index = 0

        step = self.chunk_size - self.chunk_overlap

        for page_number, text in pages:
            start = 0

            while start < len(text):

                end = start + self.chunk_size
                content = text[start:end].strip()

                if content:
                    chunks.append(
                        (
                            page_number,
                            chunk_index,
                            content
                        )
                    )

                    chunk_index += 1

                start += step
                
        return chunks