from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.db.session import get_db
from app.models.user import User
from app.models.role import Role
from app.models.form import Form
from app.models.form_response import FormResponse
from app.models.activity_log import ActivityLog
from app.schemas.user import UserOut, UserUpdate
from app.schemas.form import FormListItem
from app.api.deps import require_admin
from app.services.activity_service import log_activity
router = APIRouter()

def _out(u: User) -> UserOut:
    return UserOut(id=u.id, username=u.username, first_name=u.first_name, last_name=u.last_name, email=u.email, is_active=u.is_active, role=u.role_name, created_at=u.created_at)

@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin), search: Optional[str] = None):
    q = db.query(User)
    if search:
        term=f"%{search}%"; q=q.filter((User.email.ilike(term)) | (User.username.ilike(term)) | (User.first_name.ilike(term)) | (User.last_name.ilike(term)))
    return [_out(u) for u in q.order_by(User.created_at.desc()).all()]

@router.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: str, payload: UserUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user=db.get(User,user_id)
    if not user: raise HTTPException(status_code=404,detail="User not found")
    if payload.name is not None:
        parts=payload.name.strip().split(" ",1); user.first_name=parts[0]; user.last_name=parts[1] if len(parts)>1 else ""
    if payload.first_name is not None: user.first_name=payload.first_name
    if payload.last_name is not None: user.last_name=payload.last_name
    if payload.is_active is not None: user.is_active=payload.is_active
    if payload.role is not None:
        role=db.query(Role).filter(Role.name==payload.role).first()
        if not role: raise HTTPException(status_code=400,detail="Invalid role")
        user.role_id=role.id
    db.commit(); db.refresh(user); log_activity(db,admin.id,"ADMIN_UPDATE_USER","User",user.id); return _out(user)

@router.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if user_id==admin.id: raise HTTPException(status_code=400,detail="You cannot delete your own account")
    user=db.get(User,user_id)
    if not user: raise HTTPException(status_code=404,detail="User not found")
    db.delete(user); db.commit(); log_activity(db,admin.id,"ADMIN_DELETE_USER","User",user_id); return None

@router.get("/forms", response_model=List[FormListItem])
def admin_list_all_forms(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    q=db.query(Form,func.count(FormResponse.id).label("response_count")).outerjoin(FormResponse,FormResponse.form_id==Form.id).group_by(Form.id).order_by(Form.created_at.desc())
    return [FormListItem(id=f.id,title=f.title,description=f.description,is_published=f.status=="published",is_active=f.is_enabled,created_at=f.created_at,response_count=count) for f,count in q.all()]

@router.patch("/forms/{form_id}/toggle-active")
def admin_toggle_form(form_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    form=db.get(Form,form_id)
    if not form: raise HTTPException(status_code=404,detail="Form not found")
    form.is_enabled=not form.is_enabled; db.commit(); log_activity(db,admin.id,"ADMIN_TOGGLE_FORM","Form",form.id,{"is_active":form.is_enabled}); return {"id":form.id,"is_active":form.is_enabled}

@router.get("/activity-logs")
def list_activity_logs(db: Session = Depends(get_db), admin: User = Depends(require_admin), limit: int = Query(default=100,le=500), user_id: Optional[str]=None):
    q=db.query(ActivityLog).options(joinedload(ActivityLog.user))
    if user_id: q=q.filter(ActivityLog.user_id==user_id)
    logs=q.order_by(ActivityLog.created_at.desc()).limit(limit).all()
    return [{"id":l.id,"user":l.user.name if l.user else "System/Anonymous","action":l.action,"entity_type":l.entity_type,"entity_id":l.entity_id,"details":l.details,"created_at":l.created_at} for l in logs]
