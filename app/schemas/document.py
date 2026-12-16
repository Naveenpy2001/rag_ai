from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DocumentResponse(BaseModel):

    id: UUID

    filename: str

    total_pages: int

    created_at: datetime