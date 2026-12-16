from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

@dataclass
class Document:
    id: UUID
    filename: str
    total_pages: int
    created_at: datetime | None = None
    