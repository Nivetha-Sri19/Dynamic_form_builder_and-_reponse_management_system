from collections import Counter
from typing import List

from sqlalchemy.orm import Session

from app.models.form import Form
from app.models.form_response import FormResponse
from app.models.response_detail import ResponseDetail
from app.models.form_field import FormField, FieldType
from app.schemas.dashboard import FieldAnalytics, FormAnalytics


def _fields(form):
    if not form.versions:
        return []

    version = max(
        form.versions,
        key=lambda x: x.version_number,
    )

    return sorted(
        version.fields,
        key=lambda x: x.display_order,
    )


def compute_form_analytics(
    db: Session,
    form: Form,
) -> FormAnalytics:

    # -----------------------------------------------------
    # Total responses
    # -----------------------------------------------------

    total = (
        db.query(FormResponse)
        .filter(
            FormResponse.form_id == form.id
        )
        .count()
    )

    result = []

    # -----------------------------------------------------
    # Analytics for every field
    # -----------------------------------------------------

    for field in _fields(form):

        details = (
            db.query(ResponseDetail)
            .filter(
                ResponseDetail.field_id == field.id,
                ResponseDetail.field_value.isnot(None),
            )
            .all()
        )

        values = [
            detail.field_value
            for detail in details
            if detail.field_value not in (None, "")
        ]

        breakdown = None
        average = None

        # -------------------------------------------------
        # Dropdown / Radio / Checkbox
        # -------------------------------------------------

        if field.field_type in (
            FieldType.DROPDOWN,
            FieldType.RADIO,
            FieldType.CHECKBOX,
        ):
            counter = Counter()

            for value in values:
                parts = str(value).split(",")

                for part in parts:
                    part = part.strip()

                    if part:
                        counter.update([part])

            breakdown = dict(counter)

        # -------------------------------------------------
        # Number / Rating
        # -------------------------------------------------

        elif field.field_type in (
            FieldType.NUMBER,
            FieldType.RATING,
        ):
            numbers = []

            for value in values:
                try:
                    numbers.append(float(value))
                except (ValueError, TypeError):
                    pass

            if numbers:
                average = sum(numbers) / len(numbers)

        # -------------------------------------------------
        # Add field analytics
        # -------------------------------------------------

        result.append(
            FieldAnalytics(
                field_id=field.id,
                label=field.label,
                field_type=field.field_type.value,
                total_answers=len(values),
                breakdown=breakdown,
                average=average,
            )
        )

    # -----------------------------------------------------
    # Return form analytics
    # -----------------------------------------------------

    return FormAnalytics(
        form_id=form.id,
        title=form.title,
        total_responses=total,
        fields=result,
    )