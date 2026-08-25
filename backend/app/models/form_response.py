from datetime import datetime
from uuid import uuid4

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FormResponse(Base):
    __tablename__ = "form_responses"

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

    form_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("form_versions.id"),
        nullable=False,
        index=True,
    )

    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    submitted_by: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="submitted",
        index=True,
    )

    submitted_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    ip_address: Mapped[str | None] = mapped_column(
        String(45),
        nullable=True,
    )

    user_agent: Mapped[str | None] = mapped_column(
        String(1000),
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

    # ---------------------------------------------------------
    # Relationships
    # ---------------------------------------------------------

    form = relationship(
        "Form",
        back_populates="responses",
    )

    form_version = relationship(
        "FormVersion",
        back_populates="responses",
    )

    user = relationship(
        "User",
        foreign_keys=[user_id],
    )

    submitted_by_user = relationship(
        "User",
        foreign_keys=[submitted_by],
        back_populates="responses",
    )

    details = relationship(
        "ResponseDetail",
        back_populates="response",
        cascade="all, delete-orphan",
    )