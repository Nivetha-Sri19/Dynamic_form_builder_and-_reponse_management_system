from app.tasks.celery_app import celery_app


@celery_app.task(name="tasks.notify_new_response")
def notify_new_response(form_id: int, response_id: int) -> dict:
    """Placeholder for async notification logic (email/webhook) triggered
    whenever a new response is submitted to a form. Wire up an email/SMTP
    or webhook integration here as needed."""
    return {"form_id": form_id, "response_id": response_id, "status": "queued"}
