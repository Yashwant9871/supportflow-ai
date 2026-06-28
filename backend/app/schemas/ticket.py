import uuid
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List

class CommentResponse(BaseModel):
    id: uuid.UUID
    author_id: uuid.UUID = Field(..., serialization_alias="authorId")
    body: str
    is_internal: bool = Field(True, serialization_alias="isInternal")
    created_at: datetime = Field(..., serialization_alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class AttachmentResponse(BaseModel):
    id: uuid.UUID
    name: str = Field(..., validation_alias="filename")
    size: str = Field(..., validation_alias="file_size")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class TicketResponse(BaseModel):
    id: uuid.UUID
    key: str = Field(..., validation_alias="ticket_number")
    title: str
    description: str
    requester_id: uuid.UUID = Field(..., serialization_alias="requesterId")
    assigned_agent_id: Optional[uuid.UUID] = Field(None, serialization_alias="assignedAgentId")
    queue_id: uuid.UUID = Field(..., serialization_alias="queueId")
    category_id: Optional[uuid.UUID] = Field(None, serialization_alias="categoryId")
    subcategory: str
    tags: Optional[str] = ""
    priority: str
    status: str
    sla_due_at: Optional[datetime] = Field(None, serialization_alias="slaDueAt", validation_alias="due_date")
    created_at: datetime = Field(..., serialization_alias="createdAt")
    updated_at: datetime = Field(..., serialization_alias="updatedAt")
    first_response_at: Optional[datetime] = Field(None, serialization_alias="firstResponseAt")
    resolved_at: Optional[datetime] = Field(None, serialization_alias="resolvedAt")
    notes: List[CommentResponse] = Field([], validation_alias="comments")
    attachments: List[AttachmentResponse] = Field([])

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class TicketCreate(BaseModel):
    title: str
    description: str
    requester_id: Optional[str] = Field(None, alias="requesterId")
    queue_id: str = Field(..., alias="queueId")
    category_id: Optional[str] = Field(None, alias="categoryId")
    subcategory: Optional[str] = ""
    tags: Optional[str] = ""
    priority: Optional[str] = "MEDIUM"
    assigned_agent_id: Optional[str] = Field(None, alias="assignedAgentId")

    model_config = ConfigDict(populate_by_name=True)

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    queue_id: Optional[str] = Field(None, alias="queueId")
    category_id: Optional[str] = Field(None, alias="categoryId")
    subcategory: Optional[str] = None
    tags: Optional[str] = None
    assigned_agent_id: Optional[str] = Field(None, alias="assignedAgentId")
    resolution_notes: Optional[str] = None

    model_config = ConfigDict(populate_by_name=True)

class StatusUpdate(BaseModel):
    status: str

class AssignRequest(BaseModel):
    agent_id: Optional[str] = Field(None, alias="agentId")

    model_config = ConfigDict(populate_by_name=True)

class CommentCreate(BaseModel):
    body: str
    is_internal: Optional[bool] = True

# --- Intelligence Schemas ---

class DuplicateCheckRequest(BaseModel):
    title: str
    description: str
    category_id: Optional[str] = Field(None, alias="categoryId")

    model_config = ConfigDict(populate_by_name=True)

class DuplicateCheckResponse(BaseModel):
    duplicate_score: float = Field(..., serialization_alias="duplicateScore")
    potential_duplicate: bool = Field(..., serialization_alias="potentialDuplicate")
    suggested_ticket_id: Optional[uuid.UUID] = Field(None, serialization_alias="suggestedTicketId")
    suggested_ticket_key: Optional[str] = Field(None, serialization_alias="suggestedTicketKey")
    match_reason: Optional[str] = Field(None, serialization_alias="matchReason")

    suggested_category_id: Optional[uuid.UUID] = Field(None, serialization_alias="suggestedCategoryId")
    suggested_category_name: Optional[str] = Field(None, serialization_alias="suggestedCategoryName")
    suggested_subcategory: Optional[str] = Field(None, serialization_alias="suggestedSubcategory")
    suggested_queue_id: Optional[uuid.UUID] = Field(None, serialization_alias="suggestedQueueId")
    suggested_queue_name: Optional[str] = Field(None, serialization_alias="suggestedQueueName")
    suggested_priority: Optional[str] = Field(None, serialization_alias="suggestedPriority")
    recommendation_reason: Optional[str] = Field(None, serialization_alias="recommendationReason")

    model_config = ConfigDict(populate_by_name=True)

class SimilarTicketResponse(BaseModel):
    id: uuid.UUID
    key: str
    title: str
    score: float
    match_reason: str = Field(..., serialization_alias="matchReason")
    status: str

    model_config = ConfigDict(populate_by_name=True)

class RecommendationResponse(BaseModel):
    category_id: Optional[uuid.UUID] = Field(None, serialization_alias="categoryId")
    category_name: str = Field(..., serialization_alias="categoryName")
    subcategory: str
    queue_id: uuid.UUID = Field(..., serialization_alias="queueId")
    queue_name: str = Field(..., serialization_alias="queueName")
    priority: str
    reason: str

    model_config = ConfigDict(populate_by_name=True)

class KbSuggestionResponse(BaseModel):
    id: str
    title: str
    category: str
    reason: str
    confidence: float

class SlaRiskResponse(BaseModel):
    risk_status: str = Field(..., serialization_alias="riskStatus") # Healthy, Warning, At Risk, Breached
    remaining_minutes: int = Field(..., serialization_alias="remainingMinutes")
    countdown_label: str = Field(..., serialization_alias="countdownLabel")

    model_config = ConfigDict(populate_by_name=True)
