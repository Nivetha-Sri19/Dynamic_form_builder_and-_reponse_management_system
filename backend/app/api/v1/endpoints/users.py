from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate, PasswordChange
from app.core.security import verify_password, hash_password
from app.api.deps import get_current_user
router=APIRouter()

def _out(u:User)->UserOut:
    return UserOut(id=u.id,username=u.username,first_name=u.first_name,last_name=u.last_name,email=u.email,is_active=u.is_active,role=u.role_name,created_at=u.created_at)

@router.put("/me",response_model=UserOut)
def update_me(payload:UserUpdate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    if payload.name is not None:
        parts=payload.name.strip().split(" ",1); current_user.first_name=parts[0]; current_user.last_name=parts[1] if len(parts)>1 else ""
    if payload.first_name is not None: current_user.first_name=payload.first_name
    if payload.last_name is not None: current_user.last_name=payload.last_name
    db.commit();db.refresh(current_user);return _out(current_user)

@router.post("/me/change-password")
def change_password(payload:PasswordChange,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    if not verify_password(payload.current_password,current_user.password_hash): raise HTTPException(status_code=400,detail="Current password is incorrect")
    current_user.password_hash=hash_password(payload.new_password);db.commit();return {"message":"Password updated successfully"}
