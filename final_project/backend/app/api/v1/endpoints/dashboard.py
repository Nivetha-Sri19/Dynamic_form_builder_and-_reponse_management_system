from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.db.session import get_db
from app.models.user import User
from app.models.form import Form
from app.models.form_version import FormVersion
from app.models.form_response import FormResponse
from app.schemas.dashboard import DashboardData, DashboardSummary, TopForm, TrendPoint, FormAnalytics
from app.api.deps import get_current_user
from app.services.analytics_service import compute_form_analytics
router=APIRouter()

@router.get("",response_model=DashboardData)
def get_dashboard(db:Session=Depends(get_db),current_user:User=Depends(get_current_user),days:int=Query(default=14,ge=1,le=90)):
    admin=current_user.role_name=="admin"; forms_q=db.query(Form)
    if not admin:forms_q=forms_q.filter(Form.created_by==current_user.id)
    total_forms=forms_q.count();active_forms=forms_q.filter(Form.is_enabled.is_(True)).count()
    rq=db.query(FormResponse).join(Form,FormResponse.form_id==Form.id)
    if not admin:rq=rq.filter(Form.created_by==current_user.id)
    total_responses=rq.count(); total_users=db.query(User).count() if admin else 0
    tq=db.query(Form.id,Form.title,func.count(FormResponse.id).label("cnt")).outerjoin(FormResponse,FormResponse.form_id==Form.id)
    if not admin:tq=tq.filter(Form.created_by==current_user.id)
    top=[TopForm(form_id=i,title=t,response_count=c) for i,t,c in tq.group_by(Form.id).order_by(func.count(FormResponse.id).desc()).limit(5).all()]
    since=datetime.utcnow()-timedelta(days=days); tr=db.query(func.date(FormResponse.submitted_at).label("d"),func.count(FormResponse.id)).join(Form,FormResponse.form_id==Form.id).filter(FormResponse.submitted_at>=since)
    if not admin:tr=tr.filter(Form.created_by==current_user.id)
    trend=[TrendPoint(date=d,count=c) for d,c in tr.group_by("d").order_by("d").all()]
    return DashboardData(summary=DashboardSummary(total_forms=total_forms,total_responses=total_responses,active_forms=active_forms,total_users=total_users),top_forms=top,submission_trend=trend)

@router.get("/forms/{form_id}/analytics",response_model=FormAnalytics)
def form_analytics(form_id:str,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    form=db.query(Form).options(joinedload(Form.versions).joinedload(FormVersion.fields)).filter(Form.id==form_id).first()
    if not form:raise HTTPException(status_code=404,detail="Form not found")
    if current_user.role_name!="admin" and form.created_by!=current_user.id:raise HTTPException(status_code=403,detail="Not authorized")
    return compute_form_analytics(db,form)
