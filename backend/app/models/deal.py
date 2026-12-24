import uuid
import enum
from datetime import date
from sqlalchemy import String, ForeignKey, Numeric, Enum, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin, SoftDeleteMixin

class DealStatus(str, enum.Enum):
    OPEN = "open"
    WON = "won"
    LOST = "lost"

class Deal(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "deals"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)       # Без Optional
    lead_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("leads.id", ondelete="SET NULL"), nullable=True, index=True, unique=True) # Без Optional
    contact_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True, index=True)  # Без Optional
    stage_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("stages.id", ondelete="RESTRICT"), nullable=False, index=True)
    
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False, default=0.0)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    expected_close_date: Mapped[date] = mapped_column(Date, nullable=True) # Без Optional
    status: Mapped[DealStatus] = mapped_column(Enum(DealStatus), default=DealStatus.OPEN, nullable=False, index=True)

from app.models.user import User
from app.models.lead import Lead
from app.models.contact import Contact
from app.models.stage import Stage

Deal.owner = relationship(User, back_populates="created_deals", foreign_keys="[Deal.owner_id]")
Deal.lead = relationship(Lead, back_populates="deal")
Deal.contact = relationship(Contact, back_populates="deals")
Deal.stage = relationship(Stage, back_populates="deals")