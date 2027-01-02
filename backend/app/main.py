
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.database.connection import Base, engine
from app.database import models

from app.api.routes import (
    auth,
    users,
    devices,
    network,
    forensics,
    alerts,
    file_analysis,
    timeline,
    investigation,
    incident,
    incident_notes,
    incident_action
)

from app.api.routes import reports
from app.api.routes.audit_logs import router as audit_logs_router


# =====================================
# APPLICATION LIFESPAN
# =====================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("\n========================================")
    print("          STARTING AEGIS-X")
    print("========================================")

    Base.metadata.create_all(bind=engine)

    print("[OK] Database initialized")
    print("[OK] Authentication module loaded")
    print("[OK] User management module loaded")
    print("[OK] Device inventory module loaded")
    print("[OK] CSV Forensics module loaded")
    print("[OK] Alert Management module loaded")
    print("[OK] File Analysis module loaded")
    print("[OK] Network Monitoring module loaded")
    print("[OK] Attack Timeline module loaded")
    print("[OK] AI Investigation module loaded")
    print("[OK] Incident Response module loaded")
    print("[OK] Security Reports module loaded")
    print("[OK] Audit Log Management module loaded")
    print("[OK] AEGIS-X backend is ready")

    print("========================================\n")

    yield

    print("\nAEGIS-X backend shutting down...")


# =====================================
# FASTAPI APPLICATION
# =====================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,

    description="""
    AEGIS-X

    AI-Powered Cyber Threat Detection,
    Investigation and Response Platform.

    Modules:

    1. Authentication and RBAC
    2. Device Inventory
    3. CSV Forensics
    4. Alert Management
    5. File Integrity Analysis
    6. Network Monitoring
    7. Attack Timeline
    8. AI Investigation
    9. Incident Response
    10. Security Reports
    11. Audit Log Management

    Features:
    - Secure Authentication
    - Role-Based Access Control
    - Security Event Detection
    - File Integrity Verification
    - Network Threat Monitoring
    - Attack Timeline Analysis
    - AI-Assisted Investigation
    - Incident Management
    - Security Report Generation
    - Audit Log Management
    """,

    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)


# =====================================
# CORS CONFIGURATION
# =====================================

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


# =====================================
# API ROUTE REGISTRATION
# =====================================

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(devices.router)
app.include_router(forensics.router)
app.include_router(alerts.router)
app.include_router(file_analysis.router)
app.include_router(network.router)
app.include_router(timeline.router)
app.include_router(investigation.router)
app.include_router(incident.router)
app.include_router(incident_notes.router)
app.include_router(incident_action.router)
app.include_router(reports.router)
app.include_router(audit_logs_router)


# =====================================
# SYSTEM ENDPOINTS
# =====================================

@app.get("/", tags=["System"])
def root():

    return {
        "project": "AEGIS-X",
        "version": settings.APP_VERSION,
        "status": "online",
        "message": "AEGIS-X Backend is running successfully"
    }


@app.get("/health", tags=["System"])
def health_check():

    return {
        "status": "healthy",
        "service": "AEGIS-X Backend",
        "version": settings.APP_VERSION
    }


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


@app.get("/api/system/info", tags=["System"])
def system_information():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,

        "modules": [
            "Application Setup",
            "Database Management",
            "Authentication and RBAC",
            "Device Inventory",
            "CSV Forensics",
            "Alert Management",
            "File Analysis",
            "Network Monitoring",
            "Attack Timeline",
            "AI Investigation",
            "Incident Response",
            "Security Reports",
            "Audit Log Management"
        ],

        "api_documentation": "/docs",
        "health_endpoint": "/health"
    }


@app.get("/api/system/status", tags=["System"])
def system_status():

    return {
        "platform": "AEGIS-X",
        "backend": "running",
        "authentication": "enabled",
        "database": "configured",
        "device_inventory": "enabled",
        "csv_forensics": "enabled",
        "alert_management": "enabled",
        "file_analysis": "enabled",
        "network_monitoring": "enabled",
        "attack_timeline": "enabled",
        "ai_investigation": "enabled",
        "incident_response": "enabled",
        "security_reports": "enabled",
        "audit_log_management": "enabled"
    }
