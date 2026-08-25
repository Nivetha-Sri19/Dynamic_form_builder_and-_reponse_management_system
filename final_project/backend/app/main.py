import os
import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.api.v1.api import api_router
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.core.security import hash_password
from app.models import Role, User


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description=(
        "Dynamic form creation, submission, "
        "analytics and export API."
    ),
    openapi_url=(
        f"{settings.API_V1_STR}/openapi.json"
    ),
    docs_url=(
        f"{settings.API_V1_STR}/docs"
    ),
    redoc_url=(
        f"{settings.API_V1_STR}/redoc"
    ),
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# STATIC FILES
# ============================================================

os.makedirs(
    settings.UPLOAD_DIR,
    exist_ok=True,
)

app.mount(
    "/uploads",
    StaticFiles(
        directory=settings.UPLOAD_DIR
    ),
    name="uploads",
)


# ============================================================
# API ROUTES
# ============================================================

app.include_router(
    api_router,
    prefix=settings.API_V1_STR,
)


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup():
    """
    Create database tables and ensure that
    default roles and the configured first
    administrator account exist.
    """

    Base.metadata.create_all(
        bind=engine
    )

    db = SessionLocal()

    try:
        # ----------------------------------------------------
        # CREATE DEFAULT ROLES
        # ----------------------------------------------------

        default_roles = [
            (
                "admin",
                "Full administrative access",
            ),
            (
                "user",
                "Standard user",
            ),
        ]

        for role_name, description in default_roles:

            existing_role = (
                db.query(Role)
                .filter(
                    Role.name == role_name
                )
                .first()
            )

            if existing_role is None:

                db.add(
                    Role(
                        id=str(uuid.uuid4()),
                        name=role_name,
                        description=description,
                        is_active=True,
                    )
                )

        db.commit()

        # ----------------------------------------------------
        # GET ADMIN ROLE
        # ----------------------------------------------------

        admin_role = (
            db.query(Role)
            .filter(
                Role.name == "admin"
            )
            .first()
        )

        if admin_role is None:
            return

        # ----------------------------------------------------
        # FIND FIRST ADMIN
        # ----------------------------------------------------

        admin = (
            db.query(User)
            .filter(
                User.email
                == settings.FIRST_ADMIN_EMAIL
            )
            .first()
        )

        # ----------------------------------------------------
        # CREATE FIRST ADMIN
        # ----------------------------------------------------

        if admin is None:

            admin = User(
                id=str(uuid.uuid4()),
                username="admin",
                first_name="System",
                last_name="Administrator",
                email=settings.FIRST_ADMIN_EMAIL,
                password_hash=hash_password(
                    settings.FIRST_ADMIN_PASSWORD
                ),
                role_id=admin_role.id,
                is_active=True,
                email_verified=True,
            )

            db.add(admin)
            db.commit()

        else:

            # ------------------------------------------------
            # ENSURE CONFIGURED ADMIN IS ACTUALLY ADMIN
            # ------------------------------------------------

            admin.role_id = admin_role.id
            admin.is_active = True
            admin.email_verified = True

            db.commit()

    finally:
        db.close()


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get(
    "/health",
    tags=["Health"],
)
def health_check():
    return {
        "status": "ok",
        "service": settings.PROJECT_NAME,
    }


# ============================================================
# ROOT
# ============================================================

@app.get(
    "/",
    tags=["Health"],
)
def root():
    return {
        "message": settings.PROJECT_NAME,
        "docs": (
            f"{settings.API_V1_STR}/docs"
        ),
    }