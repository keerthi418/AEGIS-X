
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.database.connection import Base, engine

# Import models so SQLAlchemy registers all database tables
from app.database import models

# Import API routes
from app.api.routes import auth, users, devices


# ==========================================
# APPLICATION LIFECYCLE
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("\n========================================")
    print("          STARTING AEGIS-X")
    print("========================================")

    # Initialize database tables
    Base.metadata.create_all(bind=engine)

    print("[OK] Database initialized")

    print("[OK] Authentication module loaded")
    print("[OK] User management module loaded")
    print("[OK] Device inventory module loaded")

    print("[OK] AEGIS-X backend is ready")
    print("========================================\n")

    yield

    print("\nAEGIS-X backend shutting down...")


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    AEGIS-X

    AI-Powered Cyber Threat Detection,
    Investigation and Response Platform.

    Modules:
    1. FastAPI Application Setup
    2. Database Connection and Models
    3. Authentication and Role Management
    4. Device Inventory Management
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.CORS_ORIGINS.split(",")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# REGISTER API ROUTES
# ==========================================

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(devices.router)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/", tags=["System"])
def root():

    return {
        "project": "AEGIS-X",
        "version": settings.APP_VERSION,
        "description": "Cyber Threat Detection and Response Platform",
        "status": "online",
        "message": "AEGIS-X Backend is running successfully"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health", tags=["System"])
def health_check():

    return {
        "status": "healthy",
        "service": "AEGIS-X Backend",
        "version": settings.APP_VERSION
    }


# ==========================================
# DATABASE STATUS
# ==========================================

@app.get("/api/database/status", tags=["System"])
def database_status():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "SQLite",
            "status": "connected",
            "message": "Database connection successful"
        }

    except Exception:
        return {
            "database": "SQLite",
            "status": "disconnected",
            "message": "Database connection failed"
        }


# ==========================================
# SYSTEM INFORMATION
# ==========================================

@app.get("/api/system/info", tags=["System"])
def system_information():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "modules": [
            "Application Setup",
            "Database Management",
            "Authentication and RBAC",
            "Device Inventory"
        ],
        "api_documentation": "/docs",
        "health_endpoint": "/health"
    }


# ==========================================
# ROOT STATUS
# ==========================================

@app.get("/api/system/status", tags=["System"])
def system_status():

    return {
        "platform": "AEGIS-X",
        "backend": "running",
        "authentication": "enabled",
        "database": "configured",
        "device_inventory": "enabled"
    }
