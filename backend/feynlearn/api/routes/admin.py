"""
Admin API endpoints for database management.

Provides endpoints for clearing, backing up, and restoring the database.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Dict

import shutil
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_db
from feynlearn.storage import SessionRepository

router = APIRouter(prefix="/api/admin", tags=["admin"])


def get_db_path() -> Path:
    """Get the path to the database file."""
    # Check environment variable first
    env_url = os.getenv("DATABASE_URL")
    if env_url and env_url.startswith("sqlite:///"):
        return Path(env_url.replace("sqlite:///", ""))
    
    # Use default path
    return Path("./data/feynlearn.db")


@router.post("/clear")
async def clear_database(db: Session = Depends(get_db)) -> Dict[str, str]:
    """
    Clear all data from the database.
    
    Returns:
        Dict with success message
        
    Raises:
        HTTPException: If clearing fails
    """
    try:
        # Use direct SQL to delete all data (cascades will handle related tables)
        from feynlearn.models.database import SessionDB
        
        # Count sessions before deletion
        count_before = db.query(SessionDB).count()
        
        # Delete all sessions (cascades to claims and unknown facts due to foreign key constraints)
        deleted_count = db.query(SessionDB).delete()
        
        # Commit the transaction
        db.commit()
        
        return {
            "message": f"Database cleared successfully. Deleted {deleted_count} sessions."
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear database: {str(e)}"
        )


@router.get("/backup")
async def backup_database():
    """
    Create a backup of the database and download it.
    
    Returns:
        FileResponse with the database backup file
        
    Raises:
        HTTPException: If backup creation fails
    """
    try:
        db_path = get_db_path()
        
        if not db_path.exists():
            raise HTTPException(
                status_code=404,
                detail="Database file not found"
            )
        
        # Create backups directory if it doesn't exist
        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)
        
        # Create backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"feynlearn_backup_{timestamp}.db"
        backup_path = backup_dir / backup_filename
        
        # Copy database file to backup location
        shutil.copy2(db_path, backup_path)
        
        # Return the backup file for download
        return FileResponse(
            path=str(backup_path),
            filename=backup_filename,
            media_type="application/octet-stream"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create backup: {str(e)}"
        )


@router.post("/restore")
async def restore_database(backup_file: str) -> Dict[str, str]:
    """
    Restore database from a backup file.
    
    Args:
        backup_file: Path to the backup file to restore from
        
    Returns:
        Dict with success message
        
    Raises:
        HTTPException: If restore fails or backup file not found
    """
    try:
        backup_path = Path(backup_file)
        
        if not backup_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Backup file not found: {backup_file}"
            )
        
        db_path = get_db_path()
        
        # Create a backup of current database before restoring
        if db_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pre_restore_backup = db_path.parent / f"pre_restore_backup_{timestamp}.db"
            shutil.copy2(db_path, pre_restore_backup)
        
        # Restore from backup
        shutil.copy2(backup_path, db_path)
        
        return {
            "message": f"Database restored successfully from {backup_file}"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to restore database: {str(e)}"
        )