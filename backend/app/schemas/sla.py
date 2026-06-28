import uuid
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class SLAResponse(BaseModel):
    id: uuid.UUID
    name: str
    priority: str
    first_response_mins: int = Field(..., serialization_alias="firstResponseMins")
    resolution_mins: int = Field(..., serialization_alias="resolutionMins")
    applies_to: str = Field(..., serialization_alias="appliesTo")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class SLACreate(BaseModel):
    name: str
    priority: str
    first_response_mins: int
    resolution_mins: int
    applies_to: Optional[str] = "ALL"

class SLAUpdate(BaseModel):
    name: Optional[str] = None
    priority: Optional[str] = None
    first_response_mins: Optional[int] = None
    resolution_mins: Optional[int] = None
    applies_to: Optional[str] = None
