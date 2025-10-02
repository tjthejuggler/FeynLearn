"""
Claim-related API endpoints.

Provides endpoints for querying and filtering claims across sessions.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_claim_repo, get_db, get_session_repo
from feynlearn.api.models import ClaimListResponse, ClaimResponse
from feynlearn.storage import ClaimRepository, SessionRepository

router = APIRouter()


@router.get("/claims", response_model=ClaimListResponse)
def list_claims(
    session_id: Optional[UUID] = Query(None, description="Filter by session ID"),
    is_true: Optional[bool] = Query(None, description="Filter by true/false"),
    error_type: Optional[str] = Query(None, regex="^(factual|logical)$", description="Filter by error type"),
    confidence: Optional[str] = Query(None, regex="^(low|medium|high)$", description="Filter by confidence level"),
    dewey: Optional[str] = Query(None, description="Filter by Dewey code prefix"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of claims to return"),
    offset: int = Query(0, ge=0, description="Number of claims to skip"),
    db: Session = Depends(get_db),
):
    """
    List claims with optional filters.
    
    Supports filtering by session, truth value, error type, confidence, and Dewey category.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    
    try:
        # Get claims based on filters
        if session_id:
            # Get claims for specific session
            claims = claim_repo.get_by_session(str(session_id))
            session = session_repo.get_by_id(str(session_id))
            if not session:
                raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
            
            # Build claim responses with session context
            claim_responses = [
                ClaimResponse(
                    claim_id=c.claim_id,
                    text=c.text,
                    is_true=c.is_true,
                    error_type=c.error_type,
                    correct_version=c.correct_version,
                    reasoning_gap=c.reasoning_gap,
                    confidence=c.confidence,
                    session_id=session.session_id,
                    dewey_decimal=session.dewey_decimal,
                )
                for c in claims
            ]
        else:
            # Get all sessions and extract claims
            if dewey:
                sessions = session_repo.get_by_dewey(dewey, exact=False)
            else:
                sessions = session_repo.get_all()
            
            claim_responses = []
            for session in sessions:
                for claim in session.claims:
                    claim_responses.append(ClaimResponse(
                        claim_id=claim.claim_id,
                        text=claim.text,
                        is_true=claim.is_true,
                        error_type=claim.error_type,
                        correct_version=claim.correct_version,
                        reasoning_gap=claim.reasoning_gap,
                        confidence=claim.confidence,
                        session_id=session.session_id,
                        dewey_decimal=session.dewey_decimal,
                    ))
        
        # Apply additional filters
        if is_true is not None:
            claim_responses = [c for c in claim_responses if c.is_true == is_true]
        
        if error_type:
            claim_responses = [c for c in claim_responses if c.error_type == error_type]
        
        if confidence:
            claim_responses = [c for c in claim_responses if c.confidence == confidence]
        
        total = len(claim_responses)
        
        # Apply pagination
        paginated_claims = claim_responses[offset:offset + limit]
        
        return ClaimListResponse(
            data=paginated_claims,
            total=total,
            limit=limit,
            offset=offset,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve claims: {str(e)}")


@router.get("/claims/{claim_id}", response_model=ClaimResponse)
def get_claim(
    claim_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get a specific claim by ID.
    """
    session_repo = SessionRepository(db)
    
    try:
        # Search through all sessions to find the claim
        all_sessions = session_repo.get_all()
        
        for session in all_sessions:
            for claim in session.claims:
                if claim.claim_id == claim_id:
                    return ClaimResponse(
                        claim_id=claim.claim_id,
                        text=claim.text,
                        is_true=claim.is_true,
                        error_type=claim.error_type,
                        correct_version=claim.correct_version,
                        reasoning_gap=claim.reasoning_gap,
                        confidence=claim.confidence,
                        session_id=session.session_id,
                        dewey_decimal=session.dewey_decimal,
                    )
        
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve claim: {str(e)}")


@router.get("/claims/false", response_model=ClaimListResponse)
def list_false_claims(
    error_type: Optional[str] = Query(None, regex="^(factual|logical)$", description="Filter by error type"),
    confidence: Optional[str] = Query(None, regex="^(low|medium|high)$", description="Filter by confidence level"),
    dewey: Optional[str] = Query(None, description="Filter by Dewey code prefix"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of claims to return"),
    offset: int = Query(0, ge=0, description="Number of claims to skip"),
    db: Session = Depends(get_db),
):
    """
    Get all false claims with optional filters.
    
    This is a convenience endpoint for quickly accessing incorrect claims.
    """
    session_repo = SessionRepository(db)
    
    try:
        # Get sessions based on Dewey filter
        if dewey:
            sessions = session_repo.get_by_dewey(dewey, exact=False)
        else:
            sessions = session_repo.get_all()
        
        # Extract false claims
        false_claims = []
        for session in sessions:
            for claim in session.claims:
                if not claim.is_true:
                    false_claims.append(ClaimResponse(
                        claim_id=claim.claim_id,
                        text=claim.text,
                        is_true=claim.is_true,
                        error_type=claim.error_type,
                        correct_version=claim.correct_version,
                        reasoning_gap=claim.reasoning_gap,
                        confidence=claim.confidence,
                        session_id=session.session_id,
                        dewey_decimal=session.dewey_decimal,
                    ))
        
        # Apply filters
        if error_type:
            false_claims = [c for c in false_claims if c.error_type == error_type]
        
        if confidence:
            false_claims = [c for c in false_claims if c.confidence == confidence]
        
        total = len(false_claims)
        
        # Apply pagination
        paginated_claims = false_claims[offset:offset + limit]
        
        return ClaimListResponse(
            data=paginated_claims,
            total=total,
            limit=limit,
            offset=offset,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve false claims: {str(e)}")