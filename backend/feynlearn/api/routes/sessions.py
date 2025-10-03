"""
Session-related API endpoints.

Provides endpoints for listing, retrieving, and managing learning sessions.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_db, get_session_repo
from feynlearn.api.models import (
    ErrorResponse,
    SessionListResponse,
    SessionResponse,
    SessionSummaryResponse,
)
from feynlearn.storage import SessionRepository

router = APIRouter()


def _session_to_response(session) -> SessionResponse:
    """Convert a LearningSession to SessionResponse."""
    true_claims = sum(1 for c in session.claims if c.is_true)
    false_claims = sum(1 for c in session.claims if not c.is_true)
    factual_errors = sum(1 for c in session.claims if not c.is_true and c.error_type == "factual")
    logical_errors = sum(1 for c in session.claims if not c.is_true and c.error_type == "logical")
    
    return SessionResponse(
        session_id=session.session_id,
        timestamp=session.timestamp,
        dewey_decimal=session.dewey_decimal,
        subject_title=session.subject_title,
        subject_hierarchy=session.subject_hierarchy,
        claims=[
            {
                "claim_id": c.claim_id,
                "text": c.text,
                "is_true": c.is_true,
                "error_type": c.error_type,
                "correct_version": c.correct_version,
                "reasoning_gap": c.reasoning_gap,
                "confidence": c.confidence,
                "session_id": session.session_id,
                "dewey_decimal": session.dewey_decimal,
            }
            for c in session.claims
        ],
        unknown_facts=[
            {
                "fact_id": f.fact_id,
                "description": f.description,
                "category": f.category,
                "related_claims": f.related_claims,
                "session_id": session.session_id,
            }
            for f in session.unknown_facts
        ],
        metadata=session.metadata.model_dump() if hasattr(session.metadata, 'model_dump') else session.metadata.__dict__,
        total_claims=len(session.claims),
        true_claims=true_claims,
        false_claims=false_claims,
        factual_errors=factual_errors,
        logical_errors=logical_errors,
        knowledge_gaps=len(session.unknown_facts),
    )


def _session_to_summary(session) -> SessionSummaryResponse:
    """Convert a LearningSession to SessionSummaryResponse."""
    true_claims = sum(1 for c in session.claims if c.is_true)
    false_claims = sum(1 for c in session.claims if not c.is_true)
    factual_errors = sum(1 for c in session.claims if not c.is_true and c.error_type == "factual")
    logical_errors = sum(1 for c in session.claims if not c.is_true and c.error_type == "logical")
    
    return SessionSummaryResponse(
        session_id=session.session_id,
        timestamp=session.timestamp,
        dewey_decimal=session.dewey_decimal,
        subject_title=session.subject_title,
        subject_hierarchy=session.subject_hierarchy,
        total_claims=len(session.claims),
        true_claims=true_claims,
        false_claims=false_claims,
        factual_errors=factual_errors,
        logical_errors=logical_errors,
        knowledge_gaps=len(session.unknown_facts),
        unknown_facts=[
            {
                "fact_id": f.fact_id,
                "description": f.description,
                "category": f.category,
                "related_claims": f.related_claims,
                "session_id": session.session_id,
            }
            for f in session.unknown_facts
        ],
        metadata=session.metadata.model_dump() if hasattr(session.metadata, 'model_dump') else session.metadata.__dict__,
    )


@router.get("/sessions", response_model=SessionListResponse)
def list_sessions(
    dewey: Optional[str] = Query(None, description="Filter by Dewey code prefix"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date"),
    limit: int = Query(50, ge=1, le=1000, description="Maximum number of sessions to return"),
    offset: int = Query(0, ge=0, description="Number of sessions to skip"),
    db: Session = Depends(get_db),
):
    """
    List all sessions with optional filters.
    
    Supports filtering by Dewey code, date range, and pagination.
    """
    repo = SessionRepository(db)
    
    try:
        # Apply filters
        if dewey:
            sessions = repo.get_by_dewey(dewey, exact=False)
        elif start_date and end_date:
            sessions = repo.get_by_date_range(start_date, end_date)
        else:
            sessions = repo.get_all(limit=None, offset=0)
        
        # Apply date range filter if only one date is provided
        if start_date and not end_date:
            sessions = [s for s in sessions if s.timestamp >= start_date]
        elif end_date and not start_date:
            sessions = [s for s in sessions if s.timestamp <= end_date]
        
        total = len(sessions)
        
        # Apply pagination
        paginated_sessions = sessions[offset:offset + limit]
        
        return SessionListResponse(
            data=[_session_to_summary(s) for s in paginated_sessions],
            total=total,
            limit=limit,
            offset=offset,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve sessions: {str(e)}")


@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get a specific session by ID.
    
    Returns the complete session with all claims and unknown facts.
    """
    repo = SessionRepository(db)
    
    try:
        session = repo.get_by_id(str(session_id))
        
        if session is None:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        return _session_to_response(session)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve session: {str(e)}")


@router.get("/sessions/count")
def count_sessions(
    dewey: Optional[str] = Query(None, description="Filter by Dewey code prefix"),
    db: Session = Depends(get_db),
):
    """
    Get total session count with optional Dewey filter.
    """
    repo = SessionRepository(db)
    
    try:
        if dewey:
            sessions = repo.get_by_dewey(dewey, exact=False)
        else:
            sessions = repo.get_all(limit=None, offset=0)
        
        return {"count": len(sessions)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to count sessions: {str(e)}")


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Delete a session and all related data.
    """
    repo = SessionRepository(db)
    
    try:
        deleted = repo.delete(str(session_id))
        
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        db.commit()
        
        return {"message": f"Session {session_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}")