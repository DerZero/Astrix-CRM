import uuid
import enum
from sqlalchemy import String, ForeignKey, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin, SoftDeleteMixin

class LeadStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"

class Lead(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "leads"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)       # Без Optional
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id", ondelete="SET NULL"), nullable=True, index=True) # Без Optional
    contact_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True, index=True)  # Без Optional
    
    source: Mapped[str] = mapped_column(String(100), nullable=True)        # Без Optional
    status: Mapped[LeadStatus] = mapped_column(Enum(LeadStatus), default=LeadStatus.NEW, nullable=False, index=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)                # Без Optional

from app.models.user import User
from app.models.company import Company
from app.models.contact import Contact
from app.models.deal import Deal

Lead.owner = relationship(User, back_populates="created_leads", foreign_keys="[Lead.owner_id]")
Lead.company = relationship(Company, back_populates="leads")
Lead.contact = relationship(Contact, back_populates="leads")
Lead.deal = relationship(Deal, back_populates="lead", uselist=False)