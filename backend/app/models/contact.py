import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin, SoftDeleteMixin

class Contact(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "contacts"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=True, index=True) # Без Optional
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=True, index=True)  # Без Optional
    phone: Mapped[str] = mapped_column(String(50), nullable=True)               # Без Optional

from app.models.company import Company
from app.models.lead import Lead
from app.models.deal import Deal

Contact.company = relationship(Company, back_populates="contacts")
Contact.leads = relationship(Lead, back_populates="contact")
Contact.deals = relationship(Deal, back_populates="contact")