from typing import Protocol

class PDFExtractor(Protocol):
    def extract_pages(self, pdf_bytes: bytes) -> list[tuple[int, str]]:
        ...