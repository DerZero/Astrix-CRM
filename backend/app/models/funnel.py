import uuid
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin, SoftDeleteMixin

class Funnel(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "funnels"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)  # Без Optional

from app.models.stage import Stage

Funnel.stages = relationship(Stage, back_populates="funnel", order_by="Stage.order_index", cascade="all, delete-orphan")