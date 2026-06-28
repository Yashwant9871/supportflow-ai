import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.sla import SLA
from app.schemas.sla import SLAResponse, SLACreate, SLAUpdate
from app.auth.deps import get_current_user, require_roles
from app.services.audit_service import log_audit

router = APIRouter(prefix="/sla", tags=["sla"])

@router.get("", response_model=List[SLAResponse])
def list_sla_rules(db: Session = Depends(get_db)):
    rules = db.query(SLA).all()
    return rules

@router.post("", response_model=SLAResponse, status_code=status.HTTP_201_CREATED)
def create_sla_rule(
    sla_in: SLACreate,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    existing = db.query(SLA).filter(SLA.name == sla_in.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="SLA rule with this name already exists")
        
    db_sla = SLA(
        name=sla_in.name,
        priority=sla_in.priority,
        first_response_minutes=sla_in.first_response_mins,
        resolution_minutes=sla_in.resolution_mins,
        applies_to=sla_in.applies_to
    )
    db.add(db_sla)
    db.commit()
    db.refresh(db_sla)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="QUEUE_UPDATED", # Represents management update
        entity_type="sla",
        entity_id=str(db_sla.id),
        detail=f"Created SLA policy '{db_sla.name}'"
    )
    
    return db_sla

@router.patch("/{sla_id}", response_model=SLAResponse)
def update_sla_rule(
    sla_id: str,
    sla_update: SLAUpdate,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    try:
        sla_uuid = uuid.UUID(sla_id)
        db_sla = db.query(SLA).filter(SLA.id == sla_uuid).first()
    except ValueError:
        raise HTTPException(status_code=404, detail="SLA rule not found")
        
    if not db_sla:
        raise HTTPException(status_code=404, detail="SLA rule not found")
        
    update_data = sla_update.model_dump(exclude_unset=True)
    if "first_response_mins" in update_data:
        db_sla.first_response_minutes = update_data.pop("first_response_mins")
    if "resolution_mins" in update_data:
        db_sla.resolution_minutes = update_data.pop("resolution_mins")
        
    for field in update_data:
        setattr(db_sla, field, update_data[field])
        
    db.commit()
    db.refresh(db_sla)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="QUEUE_UPDATED",
        entity_type="sla",
        entity_id=str(db_sla.id),
        detail=f"Updated SLA policy '{db_sla.name}'"
    )
    
    return db_sla
