from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any
from app.schemas.user import UserResponse
from app.schemas.ticket import TicketResponse
from app.schemas.audit import AuditLogResponse

class QueueVolume(BaseModel):
    name: str
    count: int

class PriorityVolume(BaseModel):
    name: str
    value: int
    color: str

class StatusVolume(BaseModel):
    name: str
    count: int

class AgentWorkload(BaseModel):
    agent: UserResponse
    count: int

class DashboardSummary(BaseModel):
    open_tickets: int = Field(..., serialization_alias="openTickets")
    pending_tickets: int = Field(..., serialization_alias="pendingTickets")
    overdue_tickets: int = Field(..., serialization_alias="overdueTickets")
    resolved_today: int = Field(..., serialization_alias="resolvedToday")
    sla_compliance: float = Field(..., serialization_alias="slaCompliance")
    average_response_time: str = Field(..., serialization_alias="averageResponseTime")
    average_resolution_time: str = Field(..., serialization_alias="averageResolutionTime")
    critical_tickets: int = Field(..., serialization_alias="criticalTickets")
    escalations: int
    tickets_by_queue: List[QueueVolume] = Field(..., serialization_alias="ticketsByQueue")
    tickets_by_priority: List[PriorityVolume] = Field(..., serialization_alias="ticketsByPriority")
    tickets_by_status: List[StatusVolume] = Field(..., serialization_alias="ticketsByStatus")
    agent_workload: List[AgentWorkload] = Field(..., serialization_alias="agentWorkload")
    recent_activity: List[AuditLogResponse] = Field(..., serialization_alias="recentActivity")
    
    potential_duplicates_count: int = Field(0, serialization_alias="potentialDuplicatesCount")
    tickets_at_risk_count: int = Field(0, serialization_alias="ticketsAtRiskCount")
    knowledge_suggestions_used_count: int = Field(0, serialization_alias="knowledgeSuggestionsUsedCount")
    most_common_categories: List[Dict[str, Any]] = Field([], serialization_alias="mostCommonCategories")
    queue_health: List[Dict[str, Any]] = Field([], serialization_alias="queueHealth")
    average_queue_age_hours: float = Field(0.0, serialization_alias="averageQueueAgeHours")
    duplicate_rate_percentage: float = Field(0.0, serialization_alias="duplicateRatePercentage")
    top_agents: List[Dict[str, Any]] = Field([], serialization_alias="topAgents")
    top_requesters: List[Dict[str, Any]] = Field([], serialization_alias="topRequesters")
    reopened_tickets_count: int = Field(0, serialization_alias="reopenedTicketsCount")

    model_config = ConfigDict(populate_by_name=True)

class DailyTrend(BaseModel):
    day: str
    created: int
    resolved: int

class SlaComplianceTrend(BaseModel):
    week: str
    compliance: float

class QueueDistribution(BaseModel):
    queue: str
    open: int
    resolved: int

class AnalyticsResponse(BaseModel):
    ticket_trends: List[DailyTrend] = Field(..., serialization_alias="ticketTrends")
    queue_distribution: List[QueueDistribution] = Field(..., serialization_alias="queueDistribution")
    priority_distribution: List[PriorityVolume] = Field(..., serialization_alias="priorityDistribution")
    sla_compliance: List[SlaComplianceTrend] = Field(..., serialization_alias="slaCompliance")
    resolution_trends: List[DailyTrend] = Field(..., serialization_alias="resolutionTrends")
    agent_workload: List[AgentWorkload] = Field(..., serialization_alias="agentWorkload")

    model_config = ConfigDict(populate_by_name=True)
