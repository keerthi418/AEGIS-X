
from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile,
    Form,
    HTTPException
)

from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.connection import get_db

from app.database.models import (
    User,
    FileIntegrityBaseline,
    Alert
)

from app.services.file_analysis import (
    analyse_file,
    verify_file_integrity,
    save_file_baseline
)

from app.services.alert_storage import save_alerts


router = APIRouter(
    prefix="/api/file-analysis",
    tags=["File Analysis"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024


# ==========================================
# 1. UPLOAD AND ANALYSE FILE
# ==========================================

@router.post("/upload")
async def upload_file_for_analysis(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required."
            )

        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File exceeds the 10 MB size limit."
            )

        result = analyse_file(
            file_content=content,
            filename=file.filename
        )

        baseline = save_file_baseline(
            db=db,
            analysis_result=result,
            created_by=current_user.id
        )

        return {
            "status": "success",
            "uploaded_by": current_user.username,
            "analysis": result,
            "baseline": baseline
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="File analysis or baseline storage failed."
        )

    finally:
        await file.close()


# ==========================================
# 2. MANUAL FILE INTEGRITY VERIFICATION
# ==========================================

@router.post("/verify-integrity")
async def verify_uploaded_file_integrity(
    file: UploadFile = File(...),
    original_sha256: str = Form(...),
    current_user: User = Depends(get_current_user)
):

    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required."
            )

        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File exceeds the 10 MB size limit."
            )

        result = verify_file_integrity(
            current_file_content=content,
            original_sha256=original_sha256
        )

        return {
            "status": "success",
            "uploaded_by": current_user.username,
            "filename": file.filename,
            "integrity_analysis": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Integrity verification failed."
        )

    finally:
        await file.close()


# ==========================================
# 3. GET SAVED FILE BASELINES
# ==========================================

@router.get("/baselines")
def get_file_baselines(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        baselines = (
            db.query(FileIntegrityBaseline)
            .filter(
                FileIntegrityBaseline.created_by == current_user.id
            )
            .order_by(
                FileIntegrityBaseline.created_at.desc()
            )
            .all()
        )

        return {
            "status": "success",
            "total_baselines": len(baselines),
            "baselines": [
                {
                    "baseline_id": item.id,
                    "filename": item.filename,
                    "sha256": item.sha256,
                    "file_size": item.file_size,
                    "mime_type": item.mime_type,
                    "created_at": item.created_at.isoformat()
                }
                for item in baselines
            ]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve file integrity baselines."
        )


# ==========================================
# 4. VERIFY FILE USING SAVED BASELINE
#    WITH DUPLICATE ALERT PREVENTION
# ==========================================

@router.post("/verify-baseline/{baseline_id}")
async def verify_file_using_baseline(
    baseline_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required."
            )

        # Retrieve baseline belonging to current user
        baseline = (
            db.query(FileIntegrityBaseline)
            .filter(
                FileIntegrityBaseline.id == baseline_id,
                FileIntegrityBaseline.created_by == current_user.id
            )
            .first()
        )

        if baseline is None:
            raise HTTPException(
                status_code=404,
                detail="File integrity baseline not found."
            )

        # Read uploaded file safely
        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File exceeds the 10 MB size limit."
            )

        # Compare current file with saved SHA-256
        result = verify_file_integrity(
            current_file_content=content,
            original_sha256=baseline.sha256
        )

        alert_id = None
        alert_created = False

        # ==================================
        # DUPLICATE ALERT PREVENTION
        # ==================================

        if result["file_modified"]:

            description = (
                f"File integrity mismatch detected for "
                f"'{baseline.filename}'. "
                f"Baseline ID: {baseline.id}. "
                f"Uploaded content does not match "
                f"the original SHA-256 fingerprint."
            )

            # Search for an existing active alert
            existing_alert = (
                db.query(Alert)
                .filter(
                    Alert.alert_type == "FILE_INTEGRITY_MISMATCH",
                    Alert.username == current_user.username,
                    Alert.description == description,
                    Alert.is_archived.is_(False),
                    Alert.status.in_(["open", "investigating"])
                )
                .first()
            )

            if existing_alert:

                # Reuse existing alert
                alert_id = existing_alert.id

            else:

                # Create new alert
                alert_data = {
                    "alert_type": "FILE_INTEGRITY_MISMATCH",
                    "severity": "HIGH",
                    "username": current_user.username,
                    "source_ip": None,
                    "description": description,
                    "recommendation": (
                        "Review the file modification, verify its source, "
                        "and investigate whether the change was authorised."
                    ),
                    "requires_review": True
                }

                saved_alerts = save_alerts(
                    db=db,
                    alerts=[alert_data],
                    uploaded_by=current_user.id
                )

                alert_id = saved_alerts[0].id
                alert_created = True

        # ==================================
        # API RESPONSE
        # ==================================

        return {
            "status": "success",
            "message": "File integrity verification completed.",
            "uploaded_by": current_user.username,
            "baseline_id": baseline.id,
            "original_filename": baseline.filename,
            "uploaded_filename": file.filename,

            "integrity_analysis": result,

            "alert": {
                "created": alert_created,
                "duplicate_prevented": (
                    result["file_modified"] and not alert_created
                ),
                "alert_id": alert_id,
                "alert_type": (
                    "FILE_INTEGRITY_MISMATCH"
                    if result["file_modified"]
                    else None
                )
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Baseline integrity verification failed."
        )

    finally:
        await file.close()

# ==========================================
# 5. GET INDIVIDUAL BASELINE DETAILS
# ==========================================

@router.get("/baselines/{baseline_id}")
def get_baseline_details(
    baseline_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    baseline = (
        db.query(FileIntegrityBaseline)
        .filter(
            FileIntegrityBaseline.id == baseline_id,
            FileIntegrityBaseline.created_by == current_user.id
        )
        .first()
    )

    if baseline is None:
        raise HTTPException(
            status_code=404,
            detail="File integrity baseline not found."
        )

    return {
        "status": "success",
        "baseline": {
            "baseline_id": baseline.id,
            "filename": baseline.filename,
            "sha256": baseline.sha256,
            "file_size": baseline.file_size,
            "mime_type": baseline.mime_type,
            "created_at": baseline.created_at.isoformat(),
            "created_by": baseline.created_by
        }
    }


# ==========================================
# 6. DELETE FILE INTEGRITY BASELINE
# ==========================================

@router.delete("/baselines/{baseline_id}")
def delete_file_baseline(
    baseline_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    baseline = (
        db.query(FileIntegrityBaseline)
        .filter(
            FileIntegrityBaseline.id == baseline_id,
            FileIntegrityBaseline.created_by == current_user.id
        )
        .first()
    )

    if baseline is None:
        raise HTTPException(
            status_code=404,
            detail="File integrity baseline not found."
        )

    try:
        filename = baseline.filename

        db.delete(baseline)
        db.commit()

        return {
            "status": "success",
            "message": "File integrity baseline deleted successfully.",
            "deleted_baseline_id": baseline_id,
            "filename": filename
        }

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to delete file integrity baseline."
        )


# ==========================================
# 7. FILE INTEGRITY BASELINE STATISTICS
# ==========================================

@router.get("/statistics")
def get_file_analysis_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    baselines = (
        db.query(FileIntegrityBaseline)
        .filter(
            FileIntegrityBaseline.created_by == current_user.id
        )
        .all()
    )

    total_files = len(baselines)

    total_size = sum(
        item.file_size for item in baselines
    )

    file_types = {}

    for item in baselines:

        extension = (
            item.filename.rsplit(".", 1)[-1].lower()
            if "." in item.filename
            else "unknown"
        )

        file_types[extension] = (
            file_types.get(extension, 0) + 1
        )

    return {
        "status": "success",
        "statistics": {
            "total_baselines": total_files,
            "total_storage_bytes": total_size,
            "total_storage_kb": round(
                total_size / 1024, 2
            ),
            "file_types": file_types
        }
    }
