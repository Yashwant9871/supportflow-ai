import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.category import Category, Subcategory
from app.schemas.category import CategoryResponse, CategoryCreate, CategoryUpdate
from app.auth.deps import get_current_user, require_roles
from app.services.audit_service import log_audit

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("", response_model=List[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    categories = db.query(Category).all()
    results = []
    for c in categories:
        sub_names = [s.name for s in c.subcategories_rel]
        results.append(
            CategoryResponse(
                id=str(c.id),
                name=c.name,
                subcategories=sub_names
            )
        )
    return results

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    cat_in: CategoryCreate,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    existing = db.query(Category).filter(Category.name == cat_in.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category with this name already exists")
        
    db_cat = Category(name=cat_in.name)
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    
    sub_names = []
    if cat_in.subcategories:
        for name in cat_in.subcategories:
            db_sub = Subcategory(name=name, category_id=db_cat.id)
            db.add(db_sub)
            sub_names.append(name)
        db.commit()
        db.refresh(db_cat)
        
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="CATEGORY_UPDATED",
        entity_type="category",
        entity_id=str(db_cat.id),
        detail=f"Created category '{db_cat.name}' with {len(sub_names)} subcategories"
    )
    
    return CategoryResponse(
        id=str(db_cat.id),
        name=db_cat.name,
        subcategories=sub_names
    )

@router.patch("/{cat_id}", response_model=CategoryResponse)
def update_category(
    cat_id: str,
    cat_update: CategoryUpdate,
    current_user: User = Depends(require_roles(["ADMIN", "SUPPORT_MANAGER"])),
    db: Session = Depends(get_db)
):
    try:
        cat_uuid = uuid.UUID(cat_id)
        db_cat = db.query(Category).filter(Category.id == cat_uuid).first()
    except ValueError:
        raise HTTPException(status_code=404, detail="Category not found")
        
    if not db_cat:
        raise HTTPException(status_code=404, detail="Category not found")
        
    update_data = cat_update.model_dump(exclude_unset=True)
    if "name" in update_data:
        db_cat.name = update_data["name"]
        
    if "subcategories" in update_data:
        # Clear existing subcategories
        db.query(Subcategory).filter(Subcategory.category_id == db_cat.id).delete()
        for name in update_data["subcategories"]:
            db_sub = Subcategory(name=name, category_id=db_cat.id)
            db.add(db_sub)
            
    db.commit()
    db.refresh(db_cat)
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="CATEGORY_UPDATED",
        entity_type="category",
        entity_id=str(db_cat.id),
        detail=f"Updated category '{db_cat.name}'"
    )
    
    sub_names = [s.name for s in db_cat.subcategories_rel]
    return CategoryResponse(
        id=str(db_cat.id),
        name=db_cat.name,
        subcategories=sub_names
    )

@router.delete("/{cat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    cat_id: str,
    current_user: User = Depends(require_roles(["ADMIN"])),
    db: Session = Depends(get_db)
):
    try:
        cat_uuid = uuid.UUID(cat_id)
        db_cat = db.query(Category).filter(Category.id == cat_uuid).first()
    except ValueError:
        raise HTTPException(status_code=404, detail="Category not found")
        
    if not db_cat:
        raise HTTPException(status_code=404, detail="Category not found")
        
    db.delete(db_cat)
    db.commit()
    
    log_audit(
        db=db,
        actor_id=current_user.id,
        action="CATEGORY_UPDATED",
        entity_type="category",
        entity_id=str(cat_uuid),
        detail=f"Deleted category '{db_cat.name}'"
    )
    
    return None
