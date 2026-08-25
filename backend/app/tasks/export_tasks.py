import os
from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.form import Form
from app.models.form_response import FormResponse
from app.core.config import settings
from app.services.export_service import export_responses_to_excel, export_responses_to_pdf


@celery_app.task(name="tasks.generate_export")
def generate_export(form_id: int, file_format: str = "excel") -> str:
    """Generates a report file on disk and returns its path. Used for large
    exports that would otherwise block a synchronous request/response cycle."""
    db = SessionLocal()
    try:
        form = db.get(Form, form_id)
        if not form:
            raise ValueError("Form not found")

        responses = (
            db.query(FormResponse)
            .filter(FormResponse.form_id == form_id)
            .order_by(FormResponse.submitted_at.desc())
            .all()
        )

        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        safe_title = form.title.replace(" ", "_")

        if file_format == "pdf":
            content = export_responses_to_pdf(form, responses)
            path = os.path.join(settings.UPLOAD_DIR, f"{safe_title}_{form_id}.pdf")
        else:
            content = export_responses_to_excel(form, responses)
            path = os.path.join(settings.UPLOAD_DIR, f"{safe_title}_{form_id}.xlsx")

        with open(path, "wb") as f:
            f.write(content)

        return path
    finally:
        db.close()
