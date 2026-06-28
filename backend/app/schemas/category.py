import uuid
from pydantic import BaseModel, ConfigDict
from typing import List, Optional

class CategoryResponse(BaseModel):
    id: uuid.UUID
    name: str
    subcategories: List[str]

    model_config = ConfigDict(from_attributes=True)

class CategoryCreate(BaseModel):
    name: str
    subcategories: Optional[List[str]] = []

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    subcategories: Optional[List[str]] = None
