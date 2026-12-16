from typing import Protocol


class AIProvider(Protocol):
    async def generate_embeddings(self, text: list[str]) -> list[list[float]]:
        ...

    async def generate_answer(self, question: str, context: str) -> str:
        ...