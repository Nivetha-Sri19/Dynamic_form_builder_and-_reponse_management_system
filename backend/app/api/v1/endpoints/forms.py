from datetime import datetime, timezone
from typing import List, Optional
from uuid import uuid4
import re
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.form import Form
from app.models.form_version import FormVersion
from app.models.form_field import FormField
from app.models.field_option import FieldOption
from app.models.form_response import FormResponse
from app.schemas.form import FormCreate, FormUpdate, FormOut, FormListItem, FormFieldOut, FieldOptionOut
from app.services.activity_service import log_activity
router = APIRouter()

def _slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "form"

def _generate_slug(db: Session, title: str, exclude_id: Optional[str] = None) -> str:
    base = _slugify(title); slug = base; n = 2
    while True:
        q = db.query(Form).filter(Form.slug == slug)
        if exclude_id: q = q.filter(Form.id != exclude_id)
        if not q.first(): return slug
        slug = f"{base}-{n}"; n += 1

def _current_version(form: Form) -> Optional[FormVersion]:
    return max(form.versions, key=lambda v: v.version_number) if form.versions else None

def _form_out(form: Form) -> FormOut:
    version = _current_version(form); fields = []
    if version:
        for field in sorted(version.fields, key=lambda f: f.display_order):
            fields.append(FormFieldOut(
                id=field.id, form_version_id=field.form_version_id, field_key=field.field_key,
                label=field.label, field_type=field.field_type, description=field.description,
                placeholder=field.placeholder, is_required=field.is_required, is_visible=field.is_visible,
                display_order=field.display_order, validation_rules=field.validation_rules,
                conditional_logic=None, default_value=field.default_value,
                options=[FieldOptionOut(id=o.id, label=o.label, value=o.value, display_order=o.display_order, is_active=o.is_active)
                         for o in sorted(field.options, key=lambda o: o.display_order)],
            ))
    return FormOut(
        id=form.id, created_by=form.created_by, title=form.title, description=form.description,
        is_published=form.status == "published", is_active=form.is_enabled,
        allow_public_submission=form.is_public, allow_response_editing=form.allow_response_edit,
        slug=form.slug, status=form.status, is_public=form.is_public, is_enabled=form.is_enabled,
        allow_response_edit=form.allow_response_edit, current_version=form.current_version,
        published_at=form.published_at, created_at=form.created_at, updated_at=form.updated_at, fields=fields,
    )

def _get_form(db: Session, form_id: str, current_user: Optional[User] = None) -> Form:
    form = db.query(Form).options(joinedload(Form.versions).joinedload(FormVersion.fields).joinedload(FormField.options)).filter(Form.id == form_id).first()
    if not form: raise HTTPException(status_code=404, detail="Form not found")
    if current_user and current_user.role_name != "admin" and form.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this form")
    return form

def _create_version(db: Session, form: Form, user: User, fields_payload, version_number: int) -> FormVersion:
    published = form.status == "published"
    version = FormVersion(id=str(uuid4()), form_id=form.id, version_number=version_number,
                          version_name=f"Version {version_number}", is_published=published,
                          created_by=user.id, published_at=form.published_at if published else None)
    db.add(version); db.flush()
    for idx, item in enumerate(fields_payload):
        field = FormField(id=str(uuid4()), form_version_id=version.id,
                          field_key=item.field_key or f"field_{idx + 1}", label=item.label,
                          field_type=item.field_type, description=item.description,
                          placeholder=item.placeholder, is_required=item.is_required,
                          is_visible=item.is_visible, display_order=item.display_order if item.display_order is not None else idx,
                          validation_rules=item.validation_rules, default_value=item.default_value)
        db.add(field); db.flush()
        for opt_idx, opt in enumerate(item.options or []):
            db.add(FieldOption(id=str(uuid4()), field_id=field.id, label=opt.label, value=opt.value,
                               display_order=opt.display_order if opt.display_order is not None else opt_idx, is_active=True))
    db.flush(); return version

@router.post("", response_model=FormOut, status_code=201)
def create_form(payload: FormCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    published = payload.is_published; now = datetime.now(timezone.utc).replace(tzinfo=None)
    form = Form(id=str(uuid4()), created_by=current_user.id, title=payload.title, description=payload.description,
                slug=_generate_slug(db, payload.title), status="published" if published else "draft",
                is_public=payload.allow_public_submission, is_enabled=payload.is_active,
                allow_response_edit=payload.allow_response_editing, current_version=1,
                published_at=now if published else None)
    db.add(form); db.flush(); _create_version(db, form, current_user, payload.fields, 1); db.commit()
    form = _get_form(db, form.id, current_user); log_activity(db, current_user.id, "CREATE_FORM", "Form", form.id, {"title": form.title})
    return _form_out(form)

@router.get("", response_model=List[FormListItem])
def list_forms(db: Session = Depends(get_db), current_user: User = Depends(get_current_user), search: Optional[str] = None, mine_only: bool = Query(default=True)):
    q = db.query(Form, func.count(FormResponse.id).label("response_count")).outerjoin(FormResponse, FormResponse.form_id == Form.id)
    if current_user.role_name != "admin" or mine_only: q = q.filter(Form.created_by == current_user.id)
    if search: q = q.filter(Form.title.ilike(f"%{search}%"))
    return [FormListItem(id=f.id, title=f.title, description=f.description, is_published=f.status == "published", is_active=f.is_enabled, created_at=f.created_at, response_count=count)
            for f, count in q.group_by(Form.id).order_by(Form.created_at.desc()).all()]

@router.get("/public/{form_id}", response_model=FormOut)
def get_public_form(form_id: str, db: Session = Depends(get_db)):
    form = _get_form(db, form_id)
    if not form.is_public or not form.is_enabled or form.status != "published": raise HTTPException(status_code=404, detail="Form not available")
    return _form_out(form)

@router.get("/{form_id}", response_model=FormOut)
def get_form(form_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return _form_out(_get_form(db, form_id, current_user))

@router.put("/{form_id}", response_model=FormOut)
def update_form(form_id: str, payload: FormUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    form = _get_form(db, form_id, current_user)
    if payload.title is not None: form.title = payload.title; form.slug = _generate_slug(db, payload.title, form.id)
    if payload.description is not None: form.description = payload.description
    if payload.is_published is not None:
        form.status = "published" if payload.is_published else "draft"; form.published_at = datetime.now(timezone.utc).replace(tzinfo=None) if payload.is_published else None
    if payload.is_active is not None: form.is_enabled = payload.is_active
    if payload.allow_public_submission is not None: form.is_public = payload.allow_public_submission
    if payload.allow_response_editing is not None: form.allow_response_edit = payload.allow_response_editing
    if payload.fields is not None:
        form.current_version += 1; _create_version(db, form, current_user, payload.fields, form.current_version)
    else:
        latest = _current_version(form)
        if latest: latest.is_published = form.status == "published"; latest.published_at = form.published_at
    db.commit(); form = _get_form(db, form.id, current_user); log_activity(db, current_user.id, "UPDATE_FORM", "Form", form.id)
    return _form_out(form)

@router.delete("/{form_id}", status_code=204)
def delete_form(form_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    form = _get_form(db, form_id, current_user); db.delete(form); db.commit(); log_activity(db, current_user.id, "DELETE_FORM", "Form", form_id); return None

@router.patch("/{form_id}/toggle-active", response_model=FormOut)
def toggle_active(form_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    form = _get_form(db, form_id, current_user); form.is_enabled = not form.is_enabled; db.commit(); form = _get_form(db, form.id, current_user)
    log_activity(db, current_user.id, "TOGGLE_FORM_ACTIVE", "Form", form.id, {"is_active": form.is_enabled}); return _form_out(form)
