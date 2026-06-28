import uuid
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional

class QueueResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    members: List[uuid.UUID]
    ticket_count: int = Field(0, serialization_alias="ticketCount")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class QueueCreate(BaseModel):
    name: str
    description: Optional[str] = ""

class QueueUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
