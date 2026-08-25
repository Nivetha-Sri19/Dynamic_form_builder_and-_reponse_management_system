# Dynamic Form Builder Backend - UUID/Versioned DB Fix

This backend has been aligned to the confirmed MySQL `dynamic_form_db` design used in the project:

users -> forms -> form_versions -> form_fields -> field_options

## Important

Use the existing MySQL database. Do not run the old `alembic/versions/0001_initial_schema.py` against the existing database; it describes the older integer-ID schema.

## Environment

Copy `.env.example` to `.env` and set the MySQL credentials. The user's existing `.env` should keep:

`DATABASE_URL=mysql+pymysql://.../dynamic_form_db`

## Run

From `backend`:

```powershell
uvicorn app.main:app --reload
```

Swagger:

`http://127.0.0.1:8000/api/v1/docs`

## Authentication

1. POST `/api/v1/auth/login`
2. Use the returned `access_token`.
3. Click Swagger `Authorize` and enter the token as `Bearer <token>` (Swagger's bearer dialog may accept the token without the word Bearer depending on the UI).
4. Test `/api/v1/forms`.

## Form creation

The API keeps the frontend-friendly request names (`is_published`, `is_active`, `allow_public_submission`, `allow_response_editing`) but maps them to the database columns:

- `status`
- `is_enabled`
- `is_public`
- `allow_response_edit`

A form creation creates version 1 and then its fields/options.
