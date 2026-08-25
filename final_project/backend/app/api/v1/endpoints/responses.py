from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db

from app.models.user import User
from app.models.form import Form
from app.models.form_version import FormVersion
from app.models.form_response import FormResponse
from app.models.response_detail import ResponseDetail
from app.models.form_field import FormField

from app.schemas.response import (
    FormResponseCreate,
    FormResponseOut,
    FormResponseListItem,
    ResponseDetailOut,
)

from app.api.deps import (
    get_current_user,
    get_current_user_optional,
)

from app.services.activity_service import log_activity
from app.services.validation_service import validate_answers


router = APIRouter()


# =========================================================
# Helpers
# =========================================================

def _serialize(value):
    """
    Convert submitted values into a string
    before saving into response_details.field_value.
    """

    if value is None:
        return None

    if isinstance(value, list):
        return ",".join(str(x) for x in value)

    return str(value)


def _get_latest_version(form: Form) -> Optional[FormVersion]:
    """
    Get the latest version of the form.
    """

    if not form.versions:
        return None

    return max(
        form.versions,
        key=lambda version: version.version_number,
    )


def _fields(form: Form):
    """
    Get fields from the latest form version.
    """

    version = _get_latest_version(form)

    if not version:
        return []

    return sorted(
        version.fields,
        key=lambda field: field.display_order,
    )


def _out(response: FormResponse):
    """
    Convert FormResponse ORM object into FormResponseOut.
    """

    return FormResponseOut(
        id=response.id,
        form_id=response.form_id,
        submitted_by=response.submitted_by,
        submitted_at=response.submitted_at,
        updated_at=response.updated_at,
        details=[
            ResponseDetailOut(
                id=detail.id,
                field_id=detail.field_id,
                field_label=(
                    detail.field.label
                    if detail.field
                    else None
                ),
                value=detail.field_value,
                file_path=None,
            )
            for detail in response.details
        ],
    )


# =========================================================
# Submit Response
# =========================================================

@router.post(
    "/forms/{form_id}/submit",
    response_model=FormResponseOut,
    status_code=201,
)
def submit_response(
    form_id: str,
    payload: FormResponseCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(
        get_current_user_optional
    ),
):

    # -----------------------------------------------------
    # Get form + latest version + fields
    # -----------------------------------------------------

    form = (
        db.query(Form)
        .options(
            joinedload(Form.versions)
            .joinedload(FormVersion.fields)
        )
        .filter(Form.id == form_id)
        .first()
    )

    if not form:
        raise HTTPException(
            status_code=404,
            detail="Form not found",
        )

    if not form.is_enabled:
        raise HTTPException(
            status_code=404,
            detail="Form is disabled",
        )

    if form.status != "published":
        raise HTTPException(
            status_code=404,
            detail="Form not available for submission",
        )

    # -----------------------------------------------------
    # Public / authenticated submission
    # -----------------------------------------------------

    if not current_user and not form.is_public:
        raise HTTPException(
            status_code=401,
            detail="Login required to submit this form",
        )

    # -----------------------------------------------------
    # Get latest form version
    # -----------------------------------------------------

    version = _get_latest_version(form)

    if not version:
        raise HTTPException(
            status_code=400,
            detail="Form version not found",
        )

    fields = sorted(
        version.fields,
        key=lambda field: field.display_order,
    )

    # -----------------------------------------------------
    # Validate field IDs
    # -----------------------------------------------------

    valid_field_ids = {
        field.id
        for field in fields
    }

    unknown_fields = [
        answer.field_id
        for answer in payload.answers
        if answer.field_id not in valid_field_ids
    ]

    if unknown_fields:
        raise HTTPException(
            status_code=422,
            detail={
                "validation_errors": [
                    f"Unknown field id: {field_id}"
                    for field_id in unknown_fields
                ]
            },
        )

    # -----------------------------------------------------
    # Validate answers
    # -----------------------------------------------------

    errors = validate_answers(
        fields,
        payload.answers,
    )

    if errors:
        raise HTTPException(
            status_code=422,
            detail={
                "validation_errors": errors
            },
        )

    # -----------------------------------------------------
    # Client information
    # -----------------------------------------------------

    client_ip = (
        request.client.host
        if request.client
        else None
    )

    user_agent = request.headers.get(
        "user-agent"
    )

    # -----------------------------------------------------
    # Create FormResponse
    # -----------------------------------------------------

    response = FormResponse(
        form_id=form.id,
        form_version_id=version.id,

        user_id=(
            current_user.id
            if current_user
            else None
        ),

        submitted_by=(
            current_user.id
            if current_user
            else None
        ),

        status="submitted",

        submitted_at=datetime.now(),

        ip_address=client_ip,

        user_agent=user_agent,
    )

    db.add(response)

    # Generate response.id before creating details
    db.flush()

    # -----------------------------------------------------
    # Save response details
    # -----------------------------------------------------

    field_map = {
        field.id: field
        for field in fields
    }

    for answer in payload.answers:

        field = field_map.get(answer.field_id)

        if not field:
            raise HTTPException(
                status_code=422,
                detail=f"Field not found: {answer.field_id}",
            )

        detail = ResponseDetail(
            response_id=response.id,
            field_id=answer.field_id,
            field_key=field.field_key,
            field_value=_serialize(answer.value),
        )

        db.add(detail)

    # -----------------------------------------------------
    # Commit
    # -----------------------------------------------------

    db.commit()

    # -----------------------------------------------------
    # Reload complete response
    # -----------------------------------------------------

    response = (
        db.query(FormResponse)
        .options(
            joinedload(FormResponse.details)
            .joinedload(ResponseDetail.field)
        )
        .filter(
            FormResponse.id == response.id
        )
        .first()
    )

    # -----------------------------------------------------
    # Activity log
    # -----------------------------------------------------

    log_activity(
        db,
        current_user.id if current_user else None,
        "SUBMIT_RESPONSE",
        "FormResponse",
        response.id,
        {
            "form_id": form.id,
        },
    )

    return _out(response)


# =========================================================
# List responses for a form
# =========================================================

@router.get(
    "/forms/{form_id}/responses",
    response_model=List[FormResponseListItem],
)
def list_form_responses(
    form_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    search: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
):

    form = db.get(Form, form_id)

    if not form:
        raise HTTPException(
            status_code=404,
            detail="Form not found",
        )

    # Only admin or form owner
    if (
        current_user.role_name != "admin"
        and form.created_by != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="Not authorized",
        )

    query = (
        db.query(FormResponse)
        .filter(
            FormResponse.form_id == form_id
        )
    )

    if date_from:
        query = query.filter(
            FormResponse.submitted_at >= date_from
        )

    if date_to:
        query = query.filter(
            FormResponse.submitted_at <= date_to
        )

    if search:
        query = (
            query.join(ResponseDetail)
            .filter(
                ResponseDetail.field_value.ilike(
                    f"%{search}%"
                )
            )
            .distinct()
        )

    responses = (
        query
        .order_by(
            FormResponse.submitted_at.desc()
        )
        .all()
    )

    result = []

    for response in responses:

        submitter_name = "Anonymous"

        if response.submitted_by_user:
            submitter_name = (
                response.submitted_by_user.name
            )

        result.append(
            FormResponseListItem(
                id=response.id,
                form_id=response.form_id,
                form_title=form.title,
                submitted_by=response.submitted_by,
                submitter_name=submitter_name,
                submitted_at=response.submitted_at,
            )
        )

    return result


# =========================================================
# My response history
# =========================================================

@router.get(
    "/me/history",
    response_model=List[FormResponseListItem],
)
def my_response_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    responses = (
        db.query(FormResponse)
        .filter(
            FormResponse.submitted_by
            == current_user.id
        )
        .order_by(
            FormResponse.submitted_at.desc()
        )
        .all()
    )

    return [
        FormResponseListItem(
            id=response.id,
            form_id=response.form_id,
            form_title=(
                response.form.title
                if response.form
                else None
            ),
            submitted_by=response.submitted_by,
            submitter_name=current_user.name,
            submitted_at=response.submitted_at,
        )
        for response in responses
    ]


# =========================================================
# Get single response
# =========================================================

@router.get(
    "/{response_id}",
    response_model=FormResponseOut,
)
def get_response(
    response_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    response = (
        db.query(FormResponse)
        .options(
            joinedload(FormResponse.details)
            .joinedload(ResponseDetail.field)
        )
        .filter(
            FormResponse.id == response_id
        )
        .first()
    )

    if not response:
        raise HTTPException(
            status_code=404,
            detail="Response not found",
        )

    form = db.get(
        Form,
        response.form_id,
    )

    if not form:
        raise HTTPException(
            status_code=404,
            detail="Form not found",
        )

    allowed = (
        current_user.role_name == "admin"
        or form.created_by == current_user.id
        or response.submitted_by == current_user.id
    )

    if not allowed:
        raise HTTPException(
            status_code=403,
            detail="Not authorized",
        )

    return _out(response)


# =========================================================
# Edit response
# =========================================================

@router.put(
    "/{response_id}",
    response_model=FormResponseOut,
)
def edit_response(
    response_id: str,
    payload: FormResponseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    response = (
        db.query(FormResponse)
        .filter(
            FormResponse.id == response_id
        )
        .first()
    )

    if not response:
        raise HTTPException(
            status_code=404,
            detail="Response not found",
        )

    form = (
        db.query(Form)
        .options(
            joinedload(Form.versions)
            .joinedload(FormVersion.fields)
        )
        .filter(
            Form.id == response.form_id
        )
        .first()
    )

    if not form:
        raise HTTPException(
            status_code=404,
            detail="Form not found",
        )

    fields = _fields(form)

    owner = (
        current_user.role_name == "admin"
        or form.created_by == current_user.id
    )

    submitter = (
        response.submitted_by
        == current_user.id
    )

    if not (
        owner
        or (
            submitter
            and form.allow_response_edit
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="Not authorized",
        )

    # -----------------------------------------------------
    # Validate updated answers
    # -----------------------------------------------------

    errors = validate_answers(
        fields,
        payload.answers,
    )

    if errors:
        raise HTTPException(
            status_code=422,
            detail={
                "validation_errors": errors
            },
        )

    # -----------------------------------------------------
    # Replace response details
    # -----------------------------------------------------

    db.query(ResponseDetail).filter(
        ResponseDetail.response_id
        == response.id
    ).delete()

    field_map = {
        field.id: field
        for field in fields
    }

    for answer in payload.answers:

        field = field_map.get(answer.field_id)

        if not field:
            raise HTTPException(
                status_code=422,
                detail=f"Field not found: {answer.field_id}",
            )

        detail = ResponseDetail(
            response_id=response.id,
            field_id=answer.field_id,
            field_key=field.field_key,
            field_value=_serialize(answer.value),
        )

        db.add(detail)

    db.commit()

    # -----------------------------------------------------
    # Reload
    # -----------------------------------------------------

    response = (
        db.query(FormResponse)
        .options(
            joinedload(FormResponse.details)
            .joinedload(ResponseDetail.field)
        )
        .filter(
            FormResponse.id == response_id
        )
        .first()
    )

    return _out(response)


# =========================================================
# Delete response
# =========================================================

@router.delete(
    "/{response_id}",
    status_code=204,
)
def delete_response(
    response_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    response = db.get(
        FormResponse,
        response_id,
    )

    if not response:
        raise HTTPException(
            status_code=404,
            detail="Response not found",
        )

    form = db.get(
        Form,
        response.form_id,
    )

    if not form:
        raise HTTPException(
            status_code=404,
            detail="Form not found",
        )

    if (
        current_user.role_name != "admin"
        and form.created_by != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="Not authorized",
        )

    db.delete(response)
    db.commit()

    log_activity(
        db,
        current_user.id,
        "DELETE_RESPONSE",
        "FormResponse",
        response_id,
    )

    return None