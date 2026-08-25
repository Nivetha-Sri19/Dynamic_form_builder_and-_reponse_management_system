# Dynamic Form Builder & Response Management System

This package contains a working local full-stack version based on the supplied backend baseline.

## Backend

Requirements: Python 3.11+.

```powershell
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Backend: http://127.0.0.1:8000
Swagger: http://127.0.0.1:8000/api/v1/docs
Health: http://127.0.0.1:8000/health

The local `.env` uses SQLite, so MySQL is NOT required for this package.
A SQLite database file `formbuilder.db` is created automatically on first startup.

Default admin:
- Email: `admin@formbuilder.com`
- Password: `Admin@12345`

## Frontend

Requirements: Node.js 18+.

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

The frontend automatically calls the backend at `http://127.0.0.1:8000/api/v1`.

## Main workflow

1. Login with the default admin or create a user account.
2. Create a form.
3. Add fields.
4. Open the form to see its ID and field IDs.
5. Publish the form.
6. Submit responses through Swagger or a future public form page.
7. View responses in the form details page.
8. Use dashboard and export endpoints for analytics/reporting.

## Notes

The application creates database tables automatically at startup for easy local setup. Alembic files from the supplied backend are retained, but no MySQL/Redis services are required for the basic local workflow.
