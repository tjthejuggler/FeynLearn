"""
Housekeeping API endpoints for managing Dewey decimal labels.
"""

import json
from typing import Dict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from feynlearn.api.dependencies import get_db, get_session_repo
from feynlearn.housekeeping import HousekeepingManager, HousekeepingStorage
from feynlearn.storage import SessionRepository

router = APIRouter()


class ImportLabelsRequest(BaseModel):
    """Request model for importing labels."""
    labels: Dict[str, str]
    merge: bool = True


class ImportLabelsResponse(BaseModel):
    """Response model for import operation."""
    imported_count: int
    merge: bool
    total_labels: int
    message: str


class PromptResponse(BaseModel):
    """Response model for prompt generation."""
    prompt: str
    unlabeled_count: int


class LabelsResponse(BaseModel):
    """Response model for getting all labels."""
    labels: Dict[str, str]
    count: int


class StatisticsResponse(BaseModel):
    """Response model for label statistics."""
    total_dewey_codes: int
    labeled_codes: int
    unlabeled_codes: int
    coverage_percentage: float


def get_housekeeping_manager(
    db=Depends(get_db)
) -> HousekeepingManager:
    """Dependency to get housekeeping manager."""
    session_repo = SessionRepository(db)
    storage = HousekeepingStorage()
    return HousekeepingManager(session_repo, storage)


@router.get("/prompt", response_model=PromptResponse)
def generate_label_prompt(
    manager: HousekeepingManager = Depends(get_housekeeping_manager)
):
    """
    Generate a prompt for an LLM to provide labels for unlabeled Dewey codes.
    
    This endpoint analyzes the database to find Dewey decimal codes that don't
    have labels yet and generates a prompt that can be sent to an LLM to get
    descriptive labels for those codes.
    """
    try:
        prompt = manager.generate_prompt_for_labels()
        unlabeled_codes = manager.get_unlabeled_dewey_codes()
        
        return PromptResponse(
            prompt=prompt,
            unlabeled_count=len(unlabeled_codes)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate prompt: {str(e)}")


@router.post("/import", response_model=ImportLabelsResponse)
def import_labels(
    request: ImportLabelsRequest,
    manager: HousekeepingManager = Depends(get_housekeeping_manager)
):
    """
    Import Dewey decimal labels from a JSON object.
    
    This endpoint accepts a dictionary mapping Dewey codes to their labels.
    By default, it merges with existing labels. Set merge=false to replace all labels.
    
    Example request body:
    ```json
    {
      "labels": {
        "791.34": "Juggling and object manipulation",
        "530.11": "Special relativity"
      },
      "merge": true
    }
    ```
    """
    try:
        result = manager.import_labels_from_json(request.labels, request.merge)
        
        return ImportLabelsResponse(
            imported_count=result["imported_count"],
            merge=result["merge"],
            total_labels=result["total_labels"],
            message=f"Successfully imported {result['imported_count']} labels"
        )
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to import labels: {str(e)}")


@router.get("/labels", response_model=LabelsResponse)
def get_all_labels(
    manager: HousekeepingManager = Depends(get_housekeeping_manager)
):
    """
    Get all stored Dewey decimal labels.
    
    Returns a dictionary mapping Dewey codes to their descriptive labels.
    """
    try:
        labels = manager.get_all_labels()
        
        return LabelsResponse(
            labels=labels,
            count=len(labels)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get labels: {str(e)}")


@router.get("/statistics", response_model=StatisticsResponse)
def get_label_statistics(
    manager: HousekeepingManager = Depends(get_housekeeping_manager)
):
    """
    Get statistics about label coverage.
    
    Returns information about how many Dewey codes have labels vs. how many don't.
    """
    try:
        stats = manager.get_statistics()
        
        return StatisticsResponse(
            total_dewey_codes=stats["total_dewey_codes"],
            labeled_codes=stats["labeled_codes"],
            unlabeled_codes=stats["unlabeled_codes"],
            coverage_percentage=stats["coverage_percentage"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")


@router.delete("/labels")
def clear_all_labels(
    manager: HousekeepingManager = Depends(get_housekeeping_manager)
):
    """
    Clear all stored labels.
    
    WARNING: This will delete all Dewey decimal labels from storage.
    """
    try:
        storage = HousekeepingStorage()
        storage.clear_labels()
        
        return {"message": "All labels cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear labels: {str(e)}")