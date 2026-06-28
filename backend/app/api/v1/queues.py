import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.queue import Queue
from app.models.ticket import Ticket
from app.schemas.queue import QueueResponse, QueueCreate, QueueUpdate
from app.auth.deps import get_current_user, require_roles
from app.services.audit_service import log_audit

router = APIRouter(prefix="/queues", tags=["queues"])

@router.get("", response_model=List[QueueResponse])
def list_queues(db: Session = Depends(get_db)):
    queues = db.query(Queue).all()
    results = []
    
    for q in queues:
        # Count open tickets
        ticket_count = db.query(func.count(Ticket.id)).filter(
            Ticket.queue_id == q.id,
            ~Ticket.status.in_(["RESOLVED", "CLOSED"])
        ).scalar()
        
        member_ids = [str(u.id) for u in q.members]
        
        results.append(
            QueueResponse(
                id=str(q.id),
                name=q.name,
                description=q.description,
                members=member_ids,
                ticketCount=ticket_count
            )
        )
    return results

@router.post("", response_model=QueueResponse, status_code=status.HTTP_201_CREATED)
def create_queue(
    queue_in: QueueCreate,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    # Check if name exists
    existing = db.query(Queue).filter(Queue.name == queue_in.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Queue with this name already exists")
        
    db_queue = Queue(
        name=queue_in.name,
        description=queue_in.description or ""
    )
    db.add(db_queue)
    db.commit()
    db.refresh(db_queue)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="QUEUE_UPDATED",
        entity_type="queue",
        entity_id=str(db_queue.id),
        detail=f"Created queue '{db_queue.name}'"
    )
    
    return QueueResponse(
        id=str(db_queue.id),
        name=db_queue.name,
        description=db_queue.description,
        members=[],
        ticketCount=0
    )

@router.patch("/{queue_id}", response_model=QueueResponse)
def update_queue(
    queue_id: str,
    queue_update: QueueUpdate,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    try:
        q_uuid = uuid.UUID(queue_id)
        db_queue = db.query(Queue).filter(Queue.id == q_uuid).first()
    except ValueError:
        raise HTTPException(status_code=404, detail="Queue not found")
        
    if not db_queue:
        raise HTTPException(status_code=404, detail="Queue not found")
        
    update_data = queue_update.model_dump(exclude_unset=True)
    for field in update_data:
        setattr(db_queue, field, update_data[field])
        
    db.commit()
    db.refresh(db_queue)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="QUEUE_UPDATED",
        entity_type="queue",
        entity_id=str(db_queue.id),
        detail=f"Updated queue '{db_queue.name}'"
    )
    
    ticket_count = db.query(func.count(Ticket.id)).filter(
        Ticket.queue_id == db_queue.id,
        ~Ticket.status.in_(["RESOLVED", "CLOSED"])
    ).scalar()
    
    member_ids = [str(u.id) for u in db_queue.members]
    
    return QueueResponse(
        id=str(db_queue.id),
        name=db_queue.name,
        description=db_queue.description,
        members=member_ids,
        ticketCount=ticket_count
    )

@router.delete("/{queue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_queue(
    queue_id: str,
    current_user: User = Depends(require_roles(["ADMIN"])),
    db: Session = Depends(get_db)
):
    try:
        q_uuid = uuid.UUID(queue_id)
        db_queue = db.query(Queue).filter(Queue.id == q_uuid).first()
    except ValueError:
        raise HTTPException(status_code=404, detail="Queue not found")
        
    if not db_queue:
        raise HTTPException(status_code=404, detail="Queue not found")
        
    db.delete(db_queue)
    db.commit()
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="QUEUE_UPDATED",
        entity_type="queue",
        entity_id=str(q_uuid),
        detail=f"Deleted queue '{db_queue.name}'"
    )
    
    return None
