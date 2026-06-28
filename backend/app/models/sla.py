from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin

class SLA(Base, TimestampMixin):
    __tablename__ = "slas"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    priority: Mapped[str] = mapped_column(String(50), nullable=False) # LOW, MEDIUM, HIGH, CRITICAL
    first_response_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    resolution_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    applies_to: Mapped[str] = mapped_column(String(255), nullable=False, default="ALL") # category name or "ALL"
    business_hours_start: Mapped[str] = mapped_column(String(50), nullable=False, default="08:00")
    business_hours_end: Mapped[str] = mapped_column(String(50), nullable=False, default="18:00")
    escalation_threshold_minutes: Mapped[int] = mapped_column(Integer, nullable=True)
    escalation_level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
