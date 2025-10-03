"""
Admin API endpoints for database management.

Provides endpoints for clearing, backing up, and restoring the database.
"""

import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict

import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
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
async def restore_database(file: UploadFile = File(...)) -> Dict[str, str]:
    """
    Restore database from an uploaded backup file.
    
    Args:
        file: Uploaded SQLite database file
        
    Returns:
        Dict with success message
        
    Raises:
        HTTPException: If restore fails or file is invalid
    """
    try:
        # Validate file extension
        if not file.filename.endswith('.db'):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload a .db file"
            )
        
        # Create temporary file to store upload
        temp_dir = Path("backups")
        temp_dir.mkdir(exist_ok=True)
        temp_path = temp_dir / f"temp_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        
        # Save uploaded file
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Validate it's a valid SQLite database
        try:
            conn = sqlite3.connect(str(temp_path))
            cursor = conn.cursor()
            # Try to query sqlite_master to verify it's a valid database
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            conn.close()
            
            # Check if it has the expected tables
            table_names = [t[0] for t in tables]
            if 'sessions' not in table_names:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid database file. Missing required 'sessions' table"
                )
        except sqlite3.Error as e:
            temp_path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=400,
                detail=f"Invalid SQLite database file: {str(e)}"
            )
        
        db_path = get_db_path()
        
        # Create a backup of current database before restoring
        if db_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = Path("backups")
            backup_dir.mkdir(exist_ok=True)
            pre_restore_backup = backup_dir / f"pre_restore_backup_{timestamp}.db"
            shutil.copy2(db_path, pre_restore_backup)
        
        # Ensure parent directory exists
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Restore from backup
        shutil.copy2(temp_path, db_path)
        
        # Clean up temp file
        temp_path.unlink(missing_ok=True)
        
        return {
            "message": f"Database restored successfully from {file.filename}"
        }
    except HTTPException:
        raise
    except Exception as e:
        # Clean up temp file on error
        if 'temp_path' in locals():
            temp_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to restore database: {str(e)}"
        )