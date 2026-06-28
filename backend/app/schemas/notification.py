import uuid
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

class NotificationResponse(BaseModel):
    id: uuid.UUID
    title: str
    message: str
    is_read: bool = Field(..., serialization_alias="isRead")
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    created_at: datetime = Field(..., serialization_alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
