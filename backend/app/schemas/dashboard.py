from typing import List, Optional
from pydantic import BaseModel
from datetime import date

class DashboardSummary(BaseModel):
    total_forms: int
    total_responses: int
    active_forms: int
    total_users: int

class TopForm(BaseModel):
    form_id: str
    title: str
    response_count: int

class TrendPoint(BaseModel):
    date: date
    count: int

class DashboardData(BaseModel):
    summary: DashboardSummary
    top_forms: List[TopForm]
    submission_trend: List[TrendPoint]

class FieldAnalytics(BaseModel):
    field_id: str
    label: str
    field_type: str
    total_answers: int
    breakdown: Optional[dict] = None
    average: Optional[float] = None

class FormAnalytics(BaseModel):
    form_id: str
    title: str
    total_responses: int
    fields: List[FieldAnalytics]
