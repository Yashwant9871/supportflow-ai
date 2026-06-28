from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from datetime import datetime, timezone, time, timedelta

from app.database import get_db
from app.models.user import User
from app.models.ticket import Ticket, TicketStatus, TicketPriority
from app.models.queue import Queue
from app.models.category import Category
from app.models.audit import AuditLog
from app.schemas.dashboard import DashboardSummary, QueueVolume, PriorityVolume, StatusVolume, AgentWorkload
from app.schemas.user import UserResponse
from app.schemas.audit import AuditLogResponse
from app.auth.deps import get_current_user
from app.services.intelligence_service import calculate_sla_risk

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    today_start = datetime.combine(now.date(), time.min, tzinfo=timezone.utc)
    
    # Base queries
    tickets_q = db.query(Ticket)
    # If requester, restrict to owned tickets
    if current_user.role == "REQUESTER":
        tickets_q = tickets_q.filter(Ticket.requester_id == current_user.id)
        
    all_tickets = tickets_q.all()
    
    # 1. Counts
    open_tickets = len([t for t in all_tickets if t.status not in ["RESOLVED", "CLOSED"]])
    pending_tickets = len([t for t in all_tickets if t.status in ["WAITING_ON_REQUESTER", "WAITING_ON_VENDOR", "WAITING_ON_USER"]])
    overdue_tickets = len([t for t in all_tickets if t.status not in ["RESOLVED", "CLOSED"] and t.due_date and t.due_date < now])
    
    resolved_today = len([t for t in all_tickets if t.resolved_at and t.resolved_at >= today_start])
    reopened_tickets = len([t for t in all_tickets if t.status == "REOPENED"])
    
    # 2. SLA compliance
    sla_compliance = 100.0
    if open_tickets > 0:
        sla_compliance = round((1.0 - (overdue_tickets / max(open_tickets, 1))) * 100.0, 1)
        
    # 3. Avg response/resolution times
    response_diffs = [
        (t.first_response_at - t.created_at).total_seconds() 
        for t in all_tickets if t.first_response_at
    ]
    avg_resp = "14m"
    if response_diffs:
        avg_resp_secs = sum(response_diffs) / len(response_diffs)
        avg_resp_mins = int(avg_resp_secs / 60)
        avg_resp = f"{avg_resp_mins}m" if avg_resp_mins < 60 else f"{avg_resp_mins // 60}h {avg_resp_mins % 60}m"
        
    res_diffs = [
        (t.resolved_at - t.created_at).total_seconds()
        for t in all_tickets if t.resolved_at
    ]
    avg_res = "3h 42m"
    if res_diffs:
        avg_res_secs = sum(res_diffs) / len(res_diffs)
        avg_res_mins = int(avg_res_secs / 60)
        if avg_res_mins < 60:
            avg_res = f"{avg_res_mins}m"
        else:
            avg_res = f"{avg_res_mins // 60}h {avg_res_mins % 60}m"
            
    critical_tickets = len([t for t in all_tickets if t.priority == "CRITICAL" and t.status not in ["RESOLVED", "CLOSED"]])
    escalations = len([t for t in all_tickets if t.status == "ESCALATED"])
    
    # 4. Distribution by queue
    queues = db.query(Queue).all()
    tickets_by_queue = []
    for q in queues:
        count = len([t for t in all_tickets if t.queue_id == q.id])
        tickets_by_queue.append(QueueVolume(name=q.name, count=count))
        
    # 5. Distribution by priority
    priority_colors = {
        "LOW": "oklch(0.70 0.02 250)",
        "MEDIUM": "oklch(0.62 0.14 240)",
        "HIGH": "oklch(0.75 0.15 75)",
        "CRITICAL": "oklch(0.58 0.22 27)"
    }
    tickets_by_priority = []
    for p in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
        count = len([t for t in all_tickets if t.priority == p])
        tickets_by_priority.append(
            PriorityVolume(name=p, value=count, color=priority_colors.get(p, "oklch(0.62 0.14 240)"))
        )
        
    # 6. Distribution by status
    status_list = ["NEW", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "WAITING_ON_REQUESTER", "WAITING_ON_VENDOR", "ESCALATED", "RESOLVED", "CLOSED", "REOPENED"]
    tickets_by_status = []
    for s in status_list:
        count = len([t for t in all_tickets if t.status == s])
        tickets_by_status.append(StatusVolume(name=s, count=count))
        
    # 7. Agent workload
    agents = db.query(User).filter(User.role == "AGENT").all()
    agent_workload = []
    for a in agents:
        count = len([t for t in all_tickets if t.assigned_agent_id == a.id and t.status not in ["RESOLVED", "CLOSED"]])
        agent_workload.append(
            AgentWorkload(
                agent=UserResponse.model_validate(a),
                count=count
            )
        )
    # Sort workload descending
    agent_workload.sort(key=lambda x: x.count, reverse=True)
    
    # 8. Recent activity (audit logs)
    audit_logs_query = db.query(AuditLog)
    if current_user.role == "REQUESTER":
        ticket_ids = [str(t.id) for t in all_tickets]
        audit_logs_query = audit_logs_query.filter(
            (AuditLog.actor_id == current_user.id) | 
            ((AuditLog.entity_type == "ticket") & (AuditLog.entity_id.in_(ticket_ids)))
        )
    recent_logs = audit_logs_query.order_by(AuditLog.created_at.desc()).limit(10).all()
    recent_activity = [AuditLogResponse.model_validate(l) for l in recent_logs]

    # --- Phase 2: Intelligence Calculations ---
    
    # Tickets At Risk count
    tickets_at_risk = 0
    for t in all_tickets:
        if t.status not in ["RESOLVED", "CLOSED"]:
            risk = calculate_sla_risk(db, t)
            if risk.risk_status in ["Warning", "At Risk", "Breached"]:
                tickets_at_risk += 1

    # Audit logs events counting
    potential_duplicates_count = db.query(func.count(AuditLog.id)).filter(
        AuditLog.action == "DUPLICATE_WARNING"
    ).scalar()
    
    knowledge_suggestions_used_count = db.query(func.count(AuditLog.id)).filter(
        AuditLog.action == "KNOWLEDGE_SUGGESTED"
    ).scalar()

    # Most Common Categories
    categories = db.query(Category).all()
    most_common_categories = []
    for cat in categories:
        count = len([t for t in all_tickets if t.category_id == cat.id])
        most_common_categories.append({"name": cat.name, "count": count})
    most_common_categories.sort(key=lambda x: x["count"], reverse=True)

    # Queue Health overview
    queue_health = []
    for q in queues:
        q_tickets = [t for t in all_tickets if t.queue_id == q.id]
        q_open = [t for t in q_tickets if t.status not in ["RESOLVED", "CLOSED"]]
        q_overdue = len([t for t in q_open if t.due_date and t.due_date < now])
        
        health_score = 100.0
        health_score -= min(len(q_open) * 2, 30)
        health_score -= min(q_overdue * 10, 40)
        health_score = max(health_score, 0.0)
        
        status_label = "Healthy" if health_score > 80 else ("Warning" if health_score > 50 else "Overloaded")
        
        queue_health.append({
            "queueId": str(q.id),
            "queueName": q.name,
            "healthScore": round(health_score, 1),
            "status": status_label,
            "openTicketsCount": len(q_open)
        })

    # Average queue ticket age
    open_ticket_ages = [
        (now - t.created_at).total_seconds() / 3600 
        for t in all_tickets if t.status not in ["RESOLVED", "CLOSED"]
    ]
    average_queue_age_hours = sum(open_ticket_ages) / len(open_ticket_ages) if open_ticket_ages else 0.0

    # Duplicate rate percentage
    total_tickets_count = len(all_tickets)
    duplicate_rate_percentage = (potential_duplicates_count / max(total_tickets_count, 1)) * 100

    # Top Agents by resolution count
    top_agents = []
    for agent in agents:
        res_count = len([t for t in all_tickets if t.assigned_agent_id == agent.id and t.status in ["RESOLVED", "CLOSED"]])
        top_agents.append({"agentName": agent.name, "resolvedCount": res_count})
    top_agents.sort(key=lambda x: x["resolvedCount"], reverse=True)
    top_agents = top_agents[:5]

    # Top Requesters
    requesters = db.query(User).filter(User.role == "REQUESTER").all()
    top_requesters = []
    for req in requesters:
        req_tickets_count = len([t for t in all_tickets if t.requester_id == req.id])
        top_requesters.append({"requesterName": req.name, "ticketCount": req_tickets_count})
    top_requesters.sort(key=lambda x: x["ticketCount"], reverse=True)
    top_requesters = top_requesters[:5]

    return DashboardSummary(
        open_tickets=open_tickets,
        pending_tickets=pending_tickets,
        overdue_tickets=overdue_tickets,
        resolved_today=resolved_today,
        sla_compliance=sla_compliance,
        average_response_time=avg_resp,
        average_resolution_time=avg_res,
        critical_tickets=critical_tickets,
        escalations=escalations,
        tickets_by_queue=tickets_by_queue,
        tickets_by_priority=tickets_by_priority,
        tickets_by_status=tickets_by_status,
        agent_workload=agent_workload,
        recent_activity=recent_activity,
        potential_duplicates_count=potential_duplicates_count,
        tickets_at_risk_count=tickets_at_risk,
        knowledge_suggestions_used_count=knowledge_suggestions_used_count,
        most_common_categories=most_common_categories,
        queue_health=queue_health,
        average_queue_age_hours=round(average_queue_age_hours, 1),
        duplicate_rate_percentage=round(duplicate_rate_percentage, 1),
        top_agents=top_agents,
        top_requesters=top_requesters,
        reopened_tickets_count=reopened_tickets
    )
