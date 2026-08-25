from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, ConfigDict, Field
from app.models.form_field import FieldType


class FieldOptionBase(BaseModel):
    label: str
    value: str
    display_order: int = 0

class FieldOptionCreate(FieldOptionBase):
    pass

class FieldOptionOut(FieldOptionBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    is_active: bool = True


class ConditionalLogic(BaseModel):
    depends_on_field_id: Optional[str] = None
    operator: Optional[str] = None
    value: Optional[str] = None


class FormFieldBase(BaseModel):
    label: str
    field_type: FieldType
    description: Optional[str] = None
    placeholder: Optional[str] = None
    is_required: bool = False
    is_visible: bool = True
    display_order: int = 0
    validation_rules: Optional[Dict[str, Any]] = None
    conditional_logic: Optional[Dict[str, Any]] = None
    default_value: Optional[str] = None

class FormFieldCreate(FormFieldBase):
    id: Optional[str] = None
    field_key: Optional[str] = None
    options: List[FieldOptionCreate] = Field(default_factory=list)

class FormFieldOut(FormFieldBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    form_version_id: str
    field_key: str
    options: List[FieldOptionOut] = Field(default_factory=list)


class FormBase(BaseModel):
    title: str
    description: Optional[str] = None
    is_published: bool = False
    is_active: bool = True
    allow_public_submission: bool = True
    allow_response_editing: bool = False

class FormCreate(FormBase):
    fields: List[FormFieldCreate] = Field(default_factory=list)

class FormUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_published: Optional[bool] = None
    is_active: Optional[bool] = None
    allow_public_submission: Optional[bool] = None
    allow_response_editing: Optional[bool] = None
    fields: Optional[List[FormFieldCreate]] = None

class FormOut(FormBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    created_by: str
    slug: str
    status: str
    is_public: bool
    is_enabled: bool
    allow_response_edit: bool
    current_version: int
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    fields: List[FormFieldOut] = Field(default_factory=list)

class FormListItem(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    is_published: bool
    is_active: bool
    created_at: datetime
    response_count: int = 0
