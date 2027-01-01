
import hashlib
import mimetypes
from pathlib import Path
from sqlalchemy.orm import Session
from app.database.models import FileIntegrityBaseline

MAX_FILE_SIZE = 10 * 1024 * 1024


def calculate_sha256(file_content: bytes) -> str:
    return hashlib.sha256(file_content).hexdigest()


def analyse_file(file_content: bytes, filename: str):

    if not file_content:
        raise ValueError("Uploaded file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 10 MB size limit.")

    if not filename or not filename.strip():
        raise ValueError("Invalid filename.")

    safe_filename = Path(filename).name

    sha256_hash = calculate_sha256(file_content)

    mime_type, _ = mimetypes.guess_type(safe_filename)

    return {
        "status": "success",
        "message": "File analysis completed.",
        "file": {
            "filename": safe_filename,
            "extension": Path(safe_filename).suffix.lower(),
            "mime_type": mime_type or "unknown",
            "size_bytes": len(file_content),
            "size_kb": round(len(file_content) / 1024, 2),
            "sha256": sha256_hash
        },
        "integrity": {
            "hash_algorithm": "SHA-256",
            "hash_generated": True,
            "verification_status": "baseline_created"
        }
    }


def verify_file_integrity(
    current_file_content: bytes,
    original_sha256: str
):

    if not current_file_content:
        raise ValueError("Current file is empty.")

    if not original_sha256:
        raise ValueError("Original SHA-256 hash is required.")

    if len(original_sha256) != 64:
        raise ValueError("Invalid SHA-256 hash format.")

    if any(
        character not in "0123456789abcdefABCDEF"
        for character in original_sha256
    ):
        raise ValueError("Invalid SHA-256 hash format.")

    current_hash = calculate_sha256(
        current_file_content
    )

    is_match = current_hash.lower() == original_sha256.lower()

    return {
        "status": "success",
        "integrity_status": (
            "INTEGRITY_VERIFIED"
            if is_match
            else "INTEGRITY_MISMATCH"
        ),
        "file_modified": not is_match,
        "original_sha256": original_sha256.lower(),
        "current_sha256": current_hash,
        "message": (
            "File integrity verified. No content changes detected."
            if is_match
            else "File content has changed. Analyst review required."
        ),
        "requires_review": not is_match
    }

def save_file_baseline(
    db: Session,
    analysis_result: dict,
    created_by: int
):
    file_info = analysis_result["file"]

    baseline = FileIntegrityBaseline(
        filename=file_info["filename"],
        sha256=file_info["sha256"],
        file_size=file_info["size_bytes"],
        mime_type=file_info["mime_type"],
        created_by=created_by
    )

    try:
        db.add(baseline)
        db.commit()
        db.refresh(baseline)

        return {
            "baseline_id": baseline.id,
            "filename": baseline.filename,
            "sha256": baseline.sha256,
            "file_size": baseline.file_size,
            "created_at": baseline.created_at.isoformat(),
            "status": "saved"
        }

    except Exception:
        db.rollback()
        raise

