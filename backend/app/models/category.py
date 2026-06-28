import uuid
from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin
from typing import List

class Category(Base, TimestampMixin):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    # Relationships
    subcategories_rel: Mapped[List["Subcategory"]] = relationship(
        "Subcategory",
        back_populates="category",
        cascade="all, delete-orphan",
        lazy="selectin"
    )

class Subcategory(Base, TimestampMixin):
    __tablename__ = "subcategories"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("categories.id", ondelete="CASCADE"), 
        nullable=False
    )

    # Relationships
    category: Mapped["Category"] = relationship("Category", back_populates="subcategories_rel")
