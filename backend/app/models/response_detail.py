from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ResponseDetail(Base):
    __tablename__ = "response_details"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
        index=True,
    )

    response_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("form_responses.id"),
        nullable=False,
        index=True,
    )

    field_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("form_fields.id"),
        nullable=False,
        index=True,
    )

    field_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    field_value: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    response = relationship(
        "FormResponse",
        back_populates="details",
    )

    field = relationship(
        "FormField",
        back_populates="response_details",
    )