from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin

class User(Base, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="REQUESTER") # ADMIN, SUPPORT_MANAGER, AGENT, REQUESTER
    team: Mapped[str] = mapped_column(String(255), nullable=True)
    avatar_color: Mapped[str] = mapped_column(String(100), nullable=False, default="oklch(0.55 0.13 220)")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
