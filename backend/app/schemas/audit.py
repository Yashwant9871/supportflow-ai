import uuid
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

class AuditLogResponse(BaseModel):
    id: uuid.UUID
    actor_id: Optional[uuid.UUID] = Field(None, serialization_alias="actorId")
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = Field(None, serialization_alias="ticketId")
    detail: Optional[str] = None
    created_at: datetime = Field(..., serialization_alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
