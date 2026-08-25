import enum
from datetime import datetime
from uuid import uuid4

from sqlalchemy import (
    String,
    Boolean,
    Integer,
    ForeignKey,
    Text,
    JSON,
    Enum,
    DateTime,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FieldType(str, enum.Enum):
    TEXT = "text"
    TEXTAREA = "textarea"
    NUMBER = "number"
    EMAIL = "email"
    DATE = "date"
    DROPDOWN = "dropdown"
    CHECKBOX = "checkbox"
    RADIO = "radio"
    FILE = "file"
    RATING = "rating"


class FormField(Base):
    __tablename__ = "form_fields"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
        index=True,
    )

    form_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("form_versions.id"),
        nullable=False,
        index=True,
    )

    field_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    label: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    field_type: Mapped[FieldType] = mapped_column(
        Enum(
            FieldType,
            values_callable=lambda enum_cls: [
                item.value for item in enum_cls
            ],
        ),
        nullable=False,
        index=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    placeholder: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    is_required: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    is_visible: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    validation_rules: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    default_value: Mapped[str | None] = mapped_column(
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

    form_version = relationship(
        "FormVersion",
        back_populates="fields",
    )

    options = relationship(
    "FieldOption",
    back_populates="field",
    cascade="all, delete-orphan",
    order_by="FieldOption.display_order",
    )

    response_details = relationship(
        "ResponseDetail",
        back_populates="field",
    )