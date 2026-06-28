import uuid
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from datetime import datetime, timezone, timedelta

from app.database import get_db
from app.models.user import User
from app.models.ticket import Ticket, TicketComment, TicketAttachment, TicketStatus, TicketPriority
from app.models.queue import Queue
from app.models.category import Category
from app.models.sla import SLA
from app.models.notification import Notification
from app.schemas.ticket import (
    TicketResponse, TicketCreate, TicketUpdate, 
    CommentResponse, CommentCreate, StatusUpdate, AssignRequest,
    DuplicateCheckRequest, DuplicateCheckResponse, SimilarTicketResponse,
    RecommendationResponse, KbSuggestionResponse, SlaRiskResponse
)
from app.auth.deps import get_current_user, require_roles
from app.services.audit_service import log_audit
from app.services.intelligence_service import (
    calculate_similarity_score, find_similar_tickets, 
    get_category_suggestions, calculate_sla_risk, get_knowledge_suggestions
)

router = APIRouter(prefix="/tickets", tags=["tickets"])

def calculate_due_date(db: Session, priority: str, category_id: Optional[uuid.UUID]) -> datetime:
    now = datetime.now(timezone.utc)
    category_name = None
    if category_id:
        cat = db.query(Category).filter(Category.id == category_id).first()
        if cat:
            category_name = cat.name
            
    # Try finding category-specific SLA rule first
    sla_rule = None
    if category_name:
        sla_rule = db.query(SLA).filter(
            SLA.priority == priority,
            SLA.applies_to == category_name
        ).first()
        
    # Fallback to ALL category SLA rule
    if not sla_rule:
        sla_rule = db.query(SLA).filter(
            SLA.priority == priority,
            SLA.applies_to == "ALL"
        ).first()
        
    duration_mins = 24 * 60 # default 24 hours
    if sla_rule:
        duration_mins = sla_rule.resolution_minutes
        
    return now + timedelta(minutes=duration_mins)

@router.get("", response_model=List[TicketResponse])
def list_tickets(
    status_filter: Optional[str] = None,
    priority_filter: Optional[str] = None,
    queue_id: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Ticket)
    
    # RBAC: Requesters can only see their own tickets
    if current_user.role == "REQUESTER":
        query = query.filter(Ticket.requester_id == current_user.id)
        
    if status_filter and status_filter != "ALL":
        query = query.filter(Ticket.status == status_filter)
    if priority_filter and priority_filter != "ALL":
        query = query.filter(Ticket.priority == priority_filter)
    if queue_id and queue_id != "ALL":
        try:
            q_uuid = uuid.UUID(queue_id)
            query = query.filter(Ticket.queue_id == q_uuid)
        except ValueError:
            pass
            
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Ticket.title.ilike(search_term)) | 
            (Ticket.ticket_number.ilike(search_term))
        )
        
    return query.order_by(desc(Ticket.created_at)).all()

@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(
    ticket_in: TicketCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Determine requester
    requester_id = current_user.id
    if current_user.role in ["ADMIN", "SUPPORT_MANAGER", "AGENT"] and ticket_in.requester_id:
        try:
            req_uuid = uuid.UUID(ticket_in.requester_id)
            # Verify requester user exists
            req_user = db.query(User).filter(User.id == req_uuid).first()
            if req_user:
                requester_id = req_uuid
        except ValueError:
            pass

    # Check queue exists
    queue_uuid = uuid.UUID(ticket_in.queue_id)
    queue = db.query(Queue).filter(Queue.id == queue_uuid).first()
    if not queue:
        raise HTTPException(status_code=400, detail="Specified Queue does not exist")
        
    # Check category exists
    cat_uuid = None
    if ticket_in.category_id:
        try:
            cat_uuid = uuid.UUID(ticket_in.category_id)
            cat = db.query(Category).filter(Category.id == cat_uuid).first()
            if not cat:
                cat_uuid = None
        except ValueError:
            pass

    # Auto-generate ticket number SF-XXXX
    count = db.query(func.count(Ticket.id)).scalar()
    ticket_number = f"SF-{1024 + count}"
    
    # Calculate due date based on SLA
    due_date = calculate_due_date(db, ticket_in.priority, cat_uuid)
    
    # Create ticket
    db_ticket = Ticket(
        ticket_number=ticket_number,
        title=ticket_in.title,
        description=ticket_in.description,
        requester_id=requester_id,
        queue_id=queue_uuid,
        category_id=cat_uuid,
        subcategory=ticket_in.subcategory or "",
        tags=ticket_in.tags or "",
        priority=ticket_in.priority,
        status="NEW",
        due_date=due_date
    )
    
    if ticket_in.assigned_agent_id:
        try:
            agent_uuid = uuid.UUID(ticket_in.assigned_agent_id)
            agent = db.query(User).filter(User.id == agent_uuid, User.role == "AGENT").first()
            if agent:
                db_ticket.assigned_agent_id = agent_uuid
                db_ticket.status = "ASSIGNED"
        except ValueError:
            pass
            
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="TICKET_CREATED",
        entity_type="ticket",
        entity_id=str(db_ticket.id),
        detail=f"Ticket {db_ticket.ticket_number} created: '{db_ticket.title}'"
    )
    
    # If assigned, notify agent
    if db_ticket.assigned_agent_id:
        notification = Notification(
            user_id=db_ticket.assigned_agent_id,
            title="New ticket assigned",
            message=f"Ticket {db_ticket.ticket_number} has been assigned to you.",
            entity_type="ticket",
            entity_id=str(db_ticket.id)
        )
        db.add(notification)
        db.commit()
        
    return db_ticket

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        # Fallback to key lookup
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    # RBAC check
    if current_user.role == "REQUESTER" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this ticket")
        
    return ticket

@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: str,
    ticket_update: TicketUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    # RBAC check: Requesters cannot update tickets (except closing/reopening, handled separately)
    if current_user.role == "REQUESTER":
        raise HTTPException(status_code=403, detail="Not authorized to edit ticket fields")
        
    update_data = ticket_update.model_dump(exclude_unset=True)
    
    # Audit tracking
    changes = []
    
    if "status" in update_data and update_data["status"] != ticket.status:
        old_status = ticket.status
        new_status = update_data["status"]
        ticket.status = new_status
        changes.append(f"status: {old_status} -> {new_status}")
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="STATUS_CHANGED",
            entity_type="ticket",
            entity_id=str(ticket.id),
            detail=f"Status changed from {old_status} to {new_status}"
        )
        
        # Capture timestamps
        if new_status in ["RESOLVED"]:
            ticket.resolved_at = datetime.now(timezone.utc)
        if new_status in ["CLOSED"]:
            ticket.closed_at = datetime.now(timezone.utc)
            
    if "assigned_agent_id" in update_data:
        old_agent_id = ticket.assigned_agent_id
        new_agent_val = update_data["assigned_agent_id"]
        
        if new_agent_val:
            new_agent_uuid = uuid.UUID(new_agent_val) if isinstance(new_agent_val, str) else new_agent_val
            if old_agent_id != new_agent_uuid:
                ticket.assigned_agent_id = new_agent_uuid
                if ticket.status == "NEW":
                    ticket.status = "ASSIGNED"
                agent_name = db.query(User.name).filter(User.id == new_agent_uuid).scalar()
                changes.append(f"assigned_agent: {agent_name or 'Unknown'}")
                log_audit(
                    db=db,
                    actor_id=current_user.id,
                    action="ASSIGNED",
                    entity_type="ticket",
                    entity_id=str(ticket.id),
                    detail=f"Assigned to agent {agent_name or new_agent_uuid}"
                )
                
                # Notify
                notification = Notification(
                    user_id=new_agent_uuid,
                    title="Ticket Assigned",
                    message=f"Ticket {ticket.ticket_number} has been assigned to you.",
                    entity_type="ticket",
                    entity_id=str(ticket.id)
                )
                db.add(notification)
        else:
            if old_agent_id is not None:
                ticket.assigned_agent_id = None
                changes.append("assigned_agent: unassigned")
                log_audit(
                    db=db,
                    actor_id=current_user.id,
                    action="ASSIGNED",
                    entity_type="ticket",
                    entity_id=str(ticket.id),
                    detail="Ticket unassigned"
                )

    # Apply other fields
    for field in ["title", "description", "priority", "resolution_notes", "subcategory", "tags"]:
        if field in update_data and update_data[field] != getattr(ticket, field):
            old_val = getattr(ticket, field)
            new_val = update_data[field]
            setattr(ticket, field, new_val)
            changes.append(f"{field}: updated")
            
    if "queue_id" in update_data:
        old_q = ticket.queue_id
        new_q = uuid.UUID(update_data["queue_id"]) if isinstance(update_data["queue_id"], str) else update_data["queue_id"]
        if old_q != new_q:
            ticket.queue_id = new_q
            changes.append("queue: updated")
            log_audit(
                db=db,
                actor_id=current_user.id,
                action="TICKET_UPDATED",
                entity_type="ticket",
                entity_id=str(ticket.id),
                detail=f"Queue routed from {old_q} to {new_q}"
            )
            
    if "category_id" in update_data:
        old_c = ticket.category_id
        new_c = uuid.UUID(update_data["category_id"]) if update_data["category_id"] else None
        if old_c != new_c:
            ticket.category_id = new_c
            changes.append("category: updated")
            
    db.commit()
    db.refresh(ticket)
    
    if changes:
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="TICKET_UPDATED",
            entity_type="ticket",
            entity_id=str(ticket.id),
            detail=f"Updated: {', '.join(changes)}"
        )
        
    return ticket

@router.post("/{ticket_id}/assign", response_model=TicketResponse)
def assign_ticket(
    ticket_id: str,
    assign_in: AssignRequest,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    agent_uuid = None
    if assign_in.agent_id:
        agent_uuid = uuid.UUID(assign_in.agent_id)
        agent = db.query(User).filter(User.id == agent_uuid, User.role == "AGENT").first()
        if not agent:
            raise HTTPException(status_code=400, detail="User is not a valid Agent")
            
    ticket.assigned_agent_id = agent_uuid
    if agent_uuid:
        if ticket.status == "NEW":
            ticket.status = "ASSIGNED"
        agent_name = db.query(User.name).filter(User.id == agent_uuid).scalar()
        detail = f"Assigned to agent {agent_name}"
    else:
        detail = "Unassigned ticket"
        
    db.commit()
    db.refresh(ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="ASSIGNED",
        entity_type="ticket",
        entity_id=str(ticket.id),
        detail=detail
    )
    
    if agent_uuid:
        notification = Notification(
            user_id=agent_uuid,
            title="Ticket Assigned",
            message=f"Ticket {ticket.ticket_number} has been assigned to you by manager.",
            entity_type="ticket",
            entity_id=str(ticket.id)
        )
        db.add(notification)
        db.commit()
        
    return ticket

@router.post("/{ticket_id}/comment", response_model=TicketResponse)
def add_comment(
    ticket_id: str,
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    # RBAC: Requester can comment on own ticket. Agent/Manager/Admin can comment on any.
    if current_user.role == "REQUESTER" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to comment on this ticket")
        
    # Requester comments are NEVER internal
    is_internal = comment_in.is_internal
    if current_user.role == "REQUESTER":
        is_internal = False
        
    comment = TicketComment(
        ticket_id=ticket.id,
        author_id=current_user.id,
        body=comment_in.body,
        is_internal=is_internal
    )
    db.add(comment)
    
    # Mark first response if Agent/Manager responds to a NEW/ASSIGNED ticket
    if current_user.role in ["AGENT", "SUPPORT_MANAGER", "ADMIN"] and not ticket.first_response_at:
        ticket.first_response_at = datetime.now(timezone.utc)
        if ticket.status in ["NEW", "ASSIGNED"]:
            ticket.status = "IN_PROGRESS"
            
    db.commit()
    db.refresh(ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="COMMENT_ADDED",
        entity_type="ticket",
        entity_id=str(ticket.id),
        detail=f"Added {'internal' if is_internal else 'public'} comment"
    )
    
    # Notify creator if Agent commented
    if current_user.role in ["AGENT", "SUPPORT_MANAGER", "ADMIN"] and not is_internal:
        notification = Notification(
            user_id=ticket.requester_id,
            title="New comment on ticket",
            message=f"An agent has commented on ticket {ticket.ticket_number}.",
            entity_type="ticket",
            entity_id=str(ticket.id)
        )
        db.add(notification)
        db.commit()
        
    return ticket

@router.post("/{ticket_id}/status", response_model=TicketResponse)
def update_status(
    ticket_id: str,
    status_in: StatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    # RBAC: Requesters cannot update status directly via this endpoint
    if current_user.role == "REQUESTER":
        raise HTTPException(status_code=403, detail="Not authorized to change status directly")
        
    old_status = ticket.status
    new_status = status_in.status
    
    ticket.status = new_status
    if new_status == "RESOLVED":
        ticket.resolved_at = datetime.now(timezone.utc)
    elif new_status == "CLOSED":
        ticket.closed_at = datetime.now(timezone.utc)
        
    db.commit()
    db.refresh(ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="STATUS_CHANGED",
        entity_type="ticket",
        entity_id=str(ticket.id),
        detail=f"Status changed from {old_status} to {new_status}"
    )
    
    return ticket

@router.post("/{ticket_id}/attachments", response_model=TicketResponse)
def upload_attachment(
    ticket_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    if current_user.role == "REQUESTER" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    # Save metadata (no actual disk file write required for mock metadata simulation)
    attachment = TicketAttachment(
        ticket_id=ticket.id,
        filename=file.filename,
        file_size=f"{round(100)} KB", # simulated size
        content_type=file.content_type,
        uploaded_by=current_user.id
    )
    db.add(attachment)
    db.commit()
    db.refresh(ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="ATTACHMENT_UPLOADED",
        entity_type="ticket",
        entity_id=str(ticket.id),
        detail=f"Uploaded file '{file.filename}'"
    )
    
    return ticket

@router.post("/{ticket_id}/close", response_model=TicketResponse)
def close_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    if current_user.role == "REQUESTER" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    ticket.status = "CLOSED"
    ticket.closed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="CLOSED",
        entity_type="ticket",
        entity_id=str(ticket.id),
        detail="Ticket closed"
    )
    
    return ticket

@router.post("/{ticket_id}/reopen", response_model=TicketResponse)
def reopen_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    if current_user.role == "REQUESTER" and ticket.requester_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    ticket.status = "REOPENED"
    ticket.closed_at = None
    ticket.resolved_at = None
    db.commit()
    db.refresh(ticket)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="REOPENED",
        entity_type="ticket",
        entity_id=str(ticket.id),
        detail="Ticket reopened"
    )
    
    return ticket

@router.post("/check-duplicates", response_model=DuplicateCheckResponse)
def check_duplicates(
    req: DuplicateCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find all recent tickets (e.g. < 30 days) to compare
    recent_limit = datetime.now(timezone.utc) - timedelta(days=30)
    tickets = db.query(Ticket).filter(Ticket.created_at >= recent_limit).all()
    
    max_score = 0.0
    suggested_id = None
    suggested_key = None
    match_reason = None
    
    dept = current_user.team
    
    for t in tickets:
        t_dept = t.requester.team if t.requester else None
        
        # Parse category UUID
        cat_uuid = None
        if req.category_id:
            try:
                cat_uuid = uuid.UUID(req.category_id)
            except ValueError:
                pass
                
        score, reasons = calculate_similarity_score(
            req.title, req.description, cat_uuid, "", "", dept,
            t.title, t.description, t.category_id, t.subcategory, t.tags, t_dept
        )
        
        if score > max_score:
            max_score = score
            suggested_id = t.id
            suggested_key = t.ticket_number
            match_reason = " & ".join(reasons) if reasons else "Keyword match"
            
    is_duplicate = max_score >= 0.60
    
    # Calculate routing recommendations dynamically
    rec = get_category_suggestions(db, req.title, req.description)
    
    if req.title:
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="CATEGORY_SUGGESTED",
            entity_type="ticket",
            entity_id=None,
            detail=f"Suggested Category: {rec.category_name} based on title keywords"
        )
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="QUEUE_SUGGESTED",
            entity_type="ticket",
            entity_id=None,
            detail=f"Suggested Queue: {rec.queue_name} based on category routing"
        )
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="PRIORITY_SUGGESTED",
            entity_type="ticket",
            entity_id=None,
            detail=f"Suggested Priority: {rec.priority} based on keywords"
        )
    
    if is_duplicate:
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="DUPLICATE_WARNING",
            entity_type="ticket",
            entity_id=str(suggested_id) if suggested_id else None,
            detail=f"Duplicate warning triggered for title: '{req.title}' (matched: {suggested_key})"
        )
        
    return {
        "duplicate_score": max_score,
        "potential_duplicate": is_duplicate,
        "suggested_ticket_id": suggested_id,
        "suggested_ticket_key": suggested_key,
        "match_reason": match_reason,
        "suggested_category_id": rec.category_id,
        "suggested_category_name": rec.category_name,
        "suggested_subcategory": rec.subcategory,
        "suggested_queue_id": rec.queue_id,
        "suggested_queue_name": rec.queue_name,
        "suggested_priority": rec.priority,
        "recommendation_reason": rec.reason
    }

@router.get("/{ticket_id}/similar", response_model=List[SimilarTicketResponse])
def get_similar_tickets(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    similar = find_similar_tickets(db, ticket)
    
    if similar:
        log_audit(
            db=db,
            actor_id=current_user.id,
            action="SIMILAR_TICKET_DETECTED",
            entity_type="ticket",
            entity_id=str(ticket.id),
            detail=f"Detected {len(similar)} similar tickets for {ticket.ticket_number}"
        )
        
    return similar

@router.get("/{ticket_id}/recommendations", response_model=RecommendationResponse)
def get_ticket_recommendations(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    rec = get_category_suggestions(db, ticket.title, ticket.description)
    
    return rec

@router.get("/{ticket_id}/knowledge", response_model=List[KbSuggestionResponse])
def get_kb_suggestions(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    sugs = get_knowledge_suggestions(ticket.title, ticket.description)
    
    return sugs

@router.get("/{ticket_id}/sla-risk", response_model=SlaRiskResponse)
def get_ticket_sla_risk(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        t_uuid = uuid.UUID(ticket_id)
        ticket = db.query(Ticket).filter(Ticket.id == t_uuid).first()
    except ValueError:
        ticket = db.query(Ticket).filter(Ticket.ticket_number == ticket_id).first()
        
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    risk = calculate_sla_risk(db, ticket)
    
    return risk
