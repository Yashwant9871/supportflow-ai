import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timezone

from app.database import get_db
from app.models.user import User
from app.models.queue import Queue
from app.models.ticket import Ticket
from app.auth.deps import get_current_user, require_roles
from pydantic import BaseModel, Field, ConfigDict

router = APIRouter(prefix="/analytics", tags=["analytics-intelligence"])

class QueueHealthResponse(BaseModel):
    queue_id: uuid.UUID = Field(..., serialization_alias="queueId")
    queue_name: str = Field(..., serialization_alias="queueName")
    open_tickets_count: int = Field(..., serialization_alias="openTicketsCount")
    resolved_tickets_count: int = Field(..., serialization_alias="resolvedTicketsCount")
    overdue_percentage: float = Field(..., serialization_alias="overduePercentage")
    average_age_hours: float = Field(..., serialization_alias="averageAgeHours")
    average_resolution_time_hours: float = Field(..., serialization_alias="averageResolutionTimeHours")
    critical_tickets_count: int = Field(..., serialization_alias="criticalTicketsCount")
    health_score: float = Field(..., serialization_alias="healthScore")
    status: str

    model_config = ConfigDict(populate_by_name=True)

class AgentWorkloadResponse(BaseModel):
    agent_id: uuid.UUID = Field(..., serialization_alias="agentId")
    agent_name: str = Field(..., serialization_alias="agentName")
    assigned_count: int = Field(..., serialization_alias="assignedCount")
    critical_count: int = Field(..., serialization_alias="criticalCount")
    open_work_count: int = Field(..., serialization_alias="openWorkCount")
    overdue_work_count: int = Field(..., serialization_alias="overdueWorkCount")
    average_resolution_time_hours: float = Field(..., serialization_alias="averageResolutionTimeHours")

    model_config = ConfigDict(populate_by_name=True)

@router.get("/queue-health", response_model=List[QueueHealthResponse])
def get_queue_health(
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    queues = db.query(Queue).all()
    now = datetime.now(timezone.utc)
    results = []

    for q in queues:
        tickets = db.query(Ticket).filter(Ticket.queue_id == q.id).all()
        
        open_tickets = [t for t in tickets if t.status not in ["RESOLVED", "CLOSED"]]
        resolved_tickets = [t for t in tickets if t.status in ["RESOLVED", "CLOSED"]]
        
        open_count = len(open_tickets)
        resolved_count = len(resolved_tickets)
        
        # Overdue percentage
        overdue_tickets = [t for t in open_tickets if t.due_date and t.due_date < now]
        overdue_count = len(overdue_tickets)
        overdue_pct = (overdue_count / max(open_count, 1)) * 100
        
        # Average open ticket age in hours
        ages = [(now - t.created_at).total_seconds() / 3600 for t in open_tickets]
        avg_age = sum(ages) / len(ages) if ages else 0.0
        
        # Average resolution time in hours
        res_times = []
        for t in resolved_tickets:
            end_time = t.resolved_at or t.closed_at
            if end_time:
                res_times.append((end_time - t.created_at).total_seconds() / 3600)
        avg_res_time = sum(res_times) / len(res_times) if res_times else 0.0
        
        critical_count = len([t for t in open_tickets if t.priority == "CRITICAL"])
        
        # Deduct health points based on load and breaches
        health = 100.0
        health -= min(open_count * 2, 30) # Deduct up to 30 for high volume
        health -= min(overdue_count * 10, 40) # Deduct up to 40 for overdue tickets
        health -= min(critical_count * 5, 20) # Deduct up to 20 for critical workload
        health = max(health, 0.0)
        
        if health > 80:
            status = "Healthy"
        elif health > 50:
            status = "Warning"
        else:
            status = "Overloaded"

        results.append(
            QueueHealthResponse(
                queue_id=q.id,
                queue_name=q.name,
                open_tickets_count=open_count,
                resolved_tickets_count=resolved_count,
                overdue_percentage=round(overdue_pct, 1),
                average_age_hours=round(avg_age, 1),
                average_resolution_time_hours=round(avg_res_time, 1),
                critical_tickets_count=critical_count,
                health_score=round(health, 1),
                status=status
            )
        )
    return results

@router.get("/agent-workload", response_model=List[AgentWorkloadResponse])
def get_agent_workload(
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    agents = db.query(User).filter(User.role == "AGENT").all()
    now = datetime.now(timezone.utc)
    results = []

    for a in agents:
        tickets = db.query(Ticket).filter(Ticket.assigned_agent_id == a.id).all()
        
        open_tickets = [t for t in tickets if t.status not in ["RESOLVED", "CLOSED"]]
        resolved_tickets = [t for t in tickets if t.status in ["RESOLVED", "CLOSED"]]
        
        assigned_count = len(tickets)
        open_count = len(open_tickets)
        critical_count = len([t for t in open_tickets if t.priority == "CRITICAL"])
        overdue_count = len([t for t in open_tickets if t.due_date and t.due_date < now])
        
        # Average resolution time in hours
        res_times = []
        for t in resolved_tickets:
            end_time = t.resolved_at or t.closed_at
            if end_time:
                res_times.append((end_time - t.created_at).total_seconds() / 3600)
        avg_res_time = sum(res_times) / len(res_times) if res_times else 0.0

        results.append(
            AgentWorkloadResponse(
                agent_id=a.id,
                agent_name=a.name,
                assigned_count=assigned_count,
                critical_count=critical_count,
                open_work_count=open_count,
                overdue_work_count=overdue_count,
                average_resolution_time_hours=round(avg_res_time, 1)
            )
        )
    return results
