from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
import io
from app.db.session import get_db
from app.models.user import User
from app.models.form import Form
from app.models.form_version import FormVersion
from app.models.form_response import FormResponse
from app.models.response_detail import ResponseDetail
from app.api.deps import get_current_user
from app.services.export_service import export_responses_to_excel, export_responses_to_pdf
from app.services.activity_service import log_activity
router=APIRouter()

def _get_form(db:Session,form_id:str,current_user:User)->Form:
    form=db.query(Form).options(joinedload(Form.versions).joinedload(FormVersion.fields)).filter(Form.id==form_id).first()
    if not form:raise HTTPException(status_code=404,detail="Form not found")
    if current_user.role_name!="admin" and form.created_by!=current_user.id:raise HTTPException(status_code=403,detail="Not authorized")
    return form

def _responses(db:Session,form_id:str):
    return db.query(FormResponse).options(joinedload(FormResponse.details),joinedload(FormResponse.submitted_by_user)).filter(FormResponse.form_id==form_id).order_by(FormResponse.submitted_at.desc()).all()

@router.get("/forms/{form_id}/export/excel")
def export_excel(form_id:str,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    form=_get_form(db,form_id,current_user); content=export_responses_to_excel(form,_responses(db,form_id)); log_activity(db,current_user.id,"EXPORT_EXCEL","Form",form.id)
    return StreamingResponse(io.BytesIO(content),media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",headers={"Content-Disposition":f'attachment; filename="{form.title.replace(" ","_")}_responses.xlsx"'})

@router.get("/forms/{form_id}/export/pdf")
def export_pdf(form_id:str,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    form=_get_form(db,form_id,current_user); content=export_responses_to_pdf(form,_responses(db,form_id)); log_activity(db,current_user.id,"EXPORT_PDF","Form",form.id)
    return StreamingResponse(io.BytesIO(content),media_type="application/pdf",headers={"Content-Disposition":f'attachment; filename="{form.title.replace(" ","_")}_responses.pdf"'})
