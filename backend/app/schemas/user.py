import uuid
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List

class UserResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    role: str
    team: Optional[str] = None
    avatar_color: str = Field(..., serialization_alias="avatarColor")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class UserListResponse(BaseModel):
    users: List[UserResponse]
