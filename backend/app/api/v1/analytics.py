from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import datetime, timezone, timedelta

from app.database import get_db
from app.models.user import User
from app.models.ticket import Ticket, TicketPriority
from app.models.queue import Queue
from app.schemas.dashboard import (
    AnalyticsResponse, DailyTrend, QueueDistribution, 
    PriorityVolume, SlaComplianceTrend, AgentWorkload
)
from app.schemas.user import UserResponse
from app.auth.deps import get_current_user, require_roles

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("", response_model=AnalyticsResponse)
def get_analytics(
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    
    # 1. 14 Days Ticket Trend (Created vs Resolved)
    ticket_trends = []
    for i in range(13, -1, -1):
        day_date = (now - timedelta(days=i)).date()
        day_start = datetime.combine(day_date, datetime.min.time(), tzinfo=timezone.utc)
        day_end = datetime.combine(day_date, datetime.max.time(), tzinfo=timezone.utc)
        
        created_count = db.query(func.count(Ticket.id)).filter(
            Ticket.created_at >= day_start,
            Ticket.created_at <= day_end
        ).scalar()
        
        resolved_count = db.query(func.count(Ticket.id)).filter(
            Ticket.resolved_at >= day_start,
            Ticket.resolved_at <= day_end
        ).scalar()
        
        ticket_trends.append(
            DailyTrend(
                day=f"D{14 - i}",
                created=created_count,
                resolved=resolved_count
            )
        )
        
    # 2. Queue Distribution
    queues = db.query(Queue).all()
    queue_distribution = []
    for q in queues:
        open_count = db.query(func.count(Ticket.id)).filter(
            Ticket.queue_id == q.id,
            ~Ticket.status.in_(["RESOLVED", "CLOSED"])
        ).scalar()
        
        resolved_count = db.query(func.count(Ticket.id)).filter(
            Ticket.queue_id == q.id,
            Ticket.status.in_(["RESOLVED", "CLOSED"])
        ).scalar()
        
        queue_distribution.append(
            QueueDistribution(
                queue=q.name,
                open=open_count,
                resolved=resolved_count
            )
        )
        
    # 3. Priority Distribution
    priority_colors = {
        "LOW": "oklch(0.70 0.02 250)",
        "MEDIUM": "oklch(0.62 0.14 240)",
        "HIGH": "oklch(0.75 0.15 75)",
        "CRITICAL": "oklch(0.58 0.22 27)"
    }
    priority_distribution = []
    for p in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
        count = db.query(func.count(Ticket.id)).filter(Ticket.priority == p).scalar()
        priority_distribution.append(
            PriorityVolume(name=p, value=count, color=priority_colors.get(p, "oklch(0.62 0.14 240)"))
        )
        
    # 4. SLA Compliance trend (12 weeks compliance)
    sla_compliance = []
    for i in range(11, -1, -1):
        week_start = now - timedelta(weeks=i+1)
        week_end = now - timedelta(weeks=i)
        
        overdue_count = db.query(func.count(Ticket.id)).filter(
            Ticket.created_at >= week_start,
            Ticket.created_at <= week_end,
            Ticket.due_date < Ticket.resolved_at, # resolved after SLA
            Ticket.resolved_at.isnot(None)
        ).scalar()
        
        # count tickets that are resolved within SLA or open and not overdue
        compliant_resolved = db.query(func.count(Ticket.id)).filter(
            Ticket.created_at >= week_start,
            Ticket.created_at <= week_end,
            Ticket.resolved_at.isnot(None),
            Ticket.resolved_at <= Ticket.due_date
        ).scalar()
        
        total_resolved = db.query(func.count(Ticket.id)).filter(
            Ticket.created_at >= week_start,
            Ticket.created_at <= week_end,
            Ticket.resolved_at.isnot(None)
        ).scalar()
        
        compliance_pct = 95.0 # baseline if no tickets
        if total_resolved > 0:
            compliance_pct = round((compliant_resolved / total_resolved) * 100.0, 1)
            
        sla_compliance.append(
            SlaComplianceTrend(
                week=f"W{12 - i}",
                compliance=compliance_pct
            )
        )
        
    # 5. Resolution Trends (Created vs Resolved over 14 days - similar query or different offset)
    resolution_trends = ticket_trends
    
    # 6. Agent Workload
    agents = db.query(User).filter(User.role == "AGENT").all()
    agent_workload = []
    for a in agents:
        count = db.query(func.count(Ticket.id)).filter(
            Ticket.assigned_agent_id == a.id,
            ~Ticket.status.in_(["RESOLVED", "CLOSED"])
        ).scalar()
        agent_workload.append(
            AgentWorkload(
                agent=UserResponse.model_validate(a),
                count=count
            )
        )
    agent_workload.sort(key=lambda x: x.count, reverse=True)
    
    return AnalyticsResponse(
        ticket_trends=ticket_trends,
        queue_distribution=queue_distribution,
        priority_distribution=priority_distribution,
        sla_compliance=sla_compliance,
        resolution_trends=resolution_trends,
        agent_workload=agent_workload
    )
