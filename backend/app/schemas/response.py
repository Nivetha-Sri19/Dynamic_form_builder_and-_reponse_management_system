from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, ConfigDict, Field


class ResponseDetailIn(BaseModel):
    field_id: str
    value: Optional[Any] = None

class ResponseDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    field_id: str
    field_label: Optional[str] = None
    value: Optional[str] = None
    file_path: Optional[str] = None

class FormResponseCreate(BaseModel):
    answers: List[ResponseDetailIn]

class FormResponseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    form_id: str
    submitted_by: Optional[str] = None
    submitted_at: datetime
    updated_at: datetime
    details: List[ResponseDetailOut] = Field(default_factory=list)

class FormResponseListItem(BaseModel):
    id: str
    form_id: str
    form_title: Optional[str] = None
    submitted_by: Optional[str] = None
    submitter_name: Optional[str] = None
    submitted_at: datetime
