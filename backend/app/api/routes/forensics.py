
from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)

from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.database.models import User

from app.services.csv_forensics import analyze_csv_file
from app.services.alert_storage import save_alerts

router = APIRouter(
    prefix="/api/forensics",
    tags=["CSV Forensics"]
)


@router.post("/upload")
async def upload_security_logs(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed."
        )

    try:
        content = await file.read()

        # Analyse uploaded CSV
        result = analyze_csv_file(content)

        # Get classified alerts
        classified_alerts = (
            result["classification"]["alerts"]
        )

        # Save alerts into SQLite
        saved_alerts = save_alerts(
            db=db,
            alerts=classified_alerts,
            uploaded_by=current_user.id
        )

        return {
            "filename": file.filename,
            "uploaded_by": current_user.username,

            "forensics": result,

            "storage": {
                "status": "success",
                "saved_alerts": len(saved_alerts),
                "message": "Detected alerts saved to database."
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to process or store security alerts."
        )

    finally:
        await file.close()
