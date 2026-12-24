import uuid
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin, SoftDeleteMixin

class Company(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    industry: Mapped[str] = mapped_column(String(100), nullable=True)   # Без Optional
    website: Mapped[str] = mapped_column(String(255), nullable=True)    # Без Optional

from app.models.contact import Contact
from app.models.lead import Lead

Company.contacts = relationship(Contact, back_populates="company", cascade="all, delete-orphan")
Company.leads = relationship(Lead, back_populates="company", cascade="all, delete-orphan")