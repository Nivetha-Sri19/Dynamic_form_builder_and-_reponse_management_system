from datetime import datetime
from uuid import uuid4

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FormVersion(Base):
    __tablename__ = "form_versions"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
        index=True,
    )

    form_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("forms.id"),
        nullable=False,
        index=True,
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    version_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    created_by: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    published_at: Mapped[datetime | None] = mapped_column(
        DateTime,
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

    form = relationship(
        "Form",
        back_populates="versions",
    )

    fields = relationship(
        "FormField",
        back_populates="form_version",
        cascade="all, delete-orphan",
        order_by="FormField.display_order",
    )

    responses = relationship(
    "FormResponse",
    back_populates="form_version",
    cascade="all, delete-orphan",
    )