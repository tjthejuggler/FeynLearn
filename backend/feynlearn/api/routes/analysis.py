"""
Analysis API endpoints.

Provides endpoints for analyzing learning progress, detecting regressions,
finding overconfident errors, and comparing sessions.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_claim_repo, get_db, get_session_repo
from feynlearn.api.models import (
    ComparisonResponse,
    OverconfidentErrorResponse,
    PersistentErrorResponse,
    ProgressResponse,
    RegressionResponse,
    SessionSummaryResponse,
    ClaimResponse,
)
from feynlearn.knowledge import ClaimAnalyzer
from feynlearn.storage import ClaimRepository, SessionRepository

router = APIRouter()


@router.get("/progress/{dewey}", response_model=ProgressResponse)
def get_learning_progress(
    dewey: str,
    db: Session = Depends(get_db),
):
    """
    Get learning progress for a specific Dewey category.
    
    Analyzes accuracy trends over time and determines if learning is improving,
    stable, or declining.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    
    analyzer = ClaimAnalyzer(session_repo, claim_repo)
    
    try:
        # Get progress data
        progress_data = analyzer.detect_learning_progress(dewey)
        
        if progress_data['trend'] == 'insufficient_data':
            raise HTTPException(
                status_code=404,
                detail=f"Insufficient data for Dewey category {dewey}"
            )
        
        # Get sessions for this category
        sessions = session_repo.get_by_dewey(dewey, exact=False)
        sessions.sort(key=lambda s: s.timestamp)
        
        # Build data points
        from feynlearn.api.models import ProgressDataPoint
        
        data_points = []
        for session in sessions:
            true_claims = sum(1 for c in session.claims if c.is_true)
            false_claims = sum(1 for c in session.claims if not c.is_true)
            total = len(session.claims)
            accuracy = (true_claims / total * 100) if total > 0 else 0.0
            
            data_points.append(ProgressDataPoint(
                session_id=session.session_id,
                timestamp=session.timestamp,
                accuracy_rate=round(accuracy, 2),
                total_claims=total,
                true_claims=true_claims,
                false_claims=false_claims,
            ))
        
        # Get category title
        from feynlearn.knowledge import DeweyClassifier
        dewey_classifier = DeweyClassifier()
        category = dewey_classifier.get_category(dewey)
        title = category['title'] if category else dewey
        
        return ProgressResponse(
            dewey_code=dewey,
            title=title,
            data_points=data_points,
            overall_trend=progress_data['trend'],
            average_accuracy=progress_data['overall_accuracy'],
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze progress: {str(e)}")


@router.get("/regressions", response_model=List[RegressionResponse])
def get_regressions(
    dewey: str = Query(None, description="Filter by Dewey category"),
    db: Session = Depends(get_db),
):
    """
    Get detected regressions (knowledge that was correct but became incorrect).
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    
    analyzer = ClaimAnalyzer(session_repo, claim_repo)
    
    try:
        # Get all Dewey categories if none specified
        if dewey:
            dewey_codes = [dewey]
        else:
            all_sessions = session_repo.get_all()
            dewey_codes = list(set(s.dewey_decimal.split('.')[0] for s in all_sessions))
        
        # Collect regressions from all categories
        all_regressions = []
        
        for code in dewey_codes:
            regressions = analyzer.detect_regressions(code)
            
            for reg in regressions:
                # Get session details
                prev_session = session_repo.get_by_id(reg['first_correct_session'])
                curr_session = session_repo.get_by_id(reg['regression_session'])
                
                if prev_session and curr_session:
                    # Calculate accuracies
                    prev_true = sum(1 for c in prev_session.claims if c.is_true)
                    prev_total = len(prev_session.claims)
                    prev_accuracy = (prev_true / prev_total * 100) if prev_total > 0 else 0.0
                    
                    curr_true = sum(1 for c in curr_session.claims if c.is_true)
                    curr_total = len(curr_session.claims)
                    curr_accuracy = (curr_true / curr_total * 100) if curr_total > 0 else 0.0
                    
                    from feynlearn.knowledge import DeweyClassifier
                    dewey_classifier = DeweyClassifier()
                    category = dewey_classifier.get_category(code)
                    title = category['title'] if category else code
                    
                    all_regressions.append(RegressionResponse(
                        dewey_code=code,
                        title=title,
                        previous_session_id=UUID(reg['first_correct_session']),
                        current_session_id=UUID(reg['regression_session']),
                        previous_accuracy=round(prev_accuracy, 2),
                        current_accuracy=round(curr_accuracy, 2),
                        accuracy_drop=round(prev_accuracy - curr_accuracy, 2),
                        timestamp=curr_session.timestamp,
                    ))
        
        # Sort by accuracy drop (largest first)
        all_regressions.sort(key=lambda x: x.accuracy_drop, reverse=True)
        
        return all_regressions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to detect regressions: {str(e)}")


@router.get("/overconfident", response_model=List[OverconfidentErrorResponse])
def get_overconfident_errors(
    limit: int = Query(50, ge=1, le=500, description="Maximum number of errors to return"),
    db: Session = Depends(get_db),
):
    """
    Get overconfident errors (false claims made with high confidence).
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    
    analyzer = ClaimAnalyzer(session_repo, claim_repo)
    
    try:
        errors = analyzer.get_overconfident_errors()
        
        # Convert to response format
        responses = []
        for error in errors[:limit]:
            claim = error['claim']
            responses.append(OverconfidentErrorResponse(
                claim_id=claim.claim_id,
                session_id=UUID(error['session_id']),
                timestamp=error['timestamp'],
                dewey_code=error['dewey'],
                text=claim.text,
                error_type=claim.error_type,
                confidence="high",
                correct_version=claim.correct_version,
                reasoning_gap=claim.reasoning_gap,
            ))
        
        return responses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get overconfident errors: {str(e)}")


@router.get("/persistent-errors", response_model=List[PersistentErrorResponse])
def get_persistent_errors(
    min_occurrences: int = Query(2, ge=2, le=10, description="Minimum number of occurrences"),
    db: Session = Depends(get_db),
):
    """
    Get persistent errors (errors that have been made repeatedly).
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    
    analyzer = ClaimAnalyzer(session_repo, claim_repo)
    
    try:
        errors = analyzer.get_persistent_errors(min_occurrences)
        
        # Convert to response format
        responses = []
        for error in errors:
            # Get example claims
            example_claims = []
            for session_id in error['sessions'][:3]:  # Get up to 3 examples
                session = session_repo.get_by_id(session_id)
                if session:
                    for claim in session.claims:
                        if claim.text == error['claim_text'] and not claim.is_true:
                            example_claims.append(ClaimResponse(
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
                            break
            
            responses.append(PersistentErrorResponse(
                error_pattern=error['claim_text'],
                occurrences=error['occurrences'],
                sessions=[UUID(sid) for sid in error['sessions']],
                dewey_codes=error['dewey_categories'],
                first_seen=error['first_occurrence'],
                last_seen=error['last_occurrence'],
                example_claims=example_claims,
            ))
        
        return responses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get persistent errors: {str(e)}")


@router.post("/compare", response_model=ComparisonResponse)
def compare_sessions(
    session_ids: List[UUID] = Body(..., embed=True, description="List of session IDs to compare"),
    db: Session = Depends(get_db),
):
    """
    Compare multiple sessions to identify patterns and changes.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    
    from feynlearn.knowledge import KnowledgeTracker
    from feynlearn.storage import UnknownFactRepository
    
    unknown_fact_repo = UnknownFactRepository(db)
    tracker = KnowledgeTracker(session_repo, claim_repo, unknown_fact_repo)
    
    try:
        if len(session_ids) < 2:
            raise HTTPException(status_code=400, detail="At least 2 sessions required for comparison")
        
        # Get sessions
        sessions = []
        for session_id in session_ids:
            session = session_repo.get_by_id(str(session_id))
            if not session:
                raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
            sessions.append(session)
        
        # Get comparison data
        comparison = tracker.compare_sessions([str(sid) for sid in session_ids])
        
        # Build session summaries
        from feynlearn.api.routes.sessions import _session_to_summary
        session_summaries = [_session_to_summary(s) for s in sessions]
        
        # Find common topics (Dewey categories)
        common_topics = list(set(s.dewey_decimal.split('.')[0] for s in sessions))
        
        # Calculate accuracy for each session
        accuracy_comparison = {}
        for session in sessions:
            true_claims = sum(1 for c in session.claims if c.is_true)
            total_claims = len(session.claims)
            accuracy = (true_claims / total_claims * 100) if total_claims > 0 else 0.0
            accuracy_comparison[session.session_id] = round(accuracy, 2)
        
        # Identify improvement and regression areas
        improvement_areas = []
        regression_areas = []
        
        if comparison['learning_progress']:
            improvement_areas = list(set(
                sessions[0].dewey_decimal.split('.')[0]
                for _ in comparison['learning_progress']
            ))
        
        if comparison['regressions']:
            regression_areas = list(set(
                sessions[0].dewey_decimal.split('.')[0]
                for _ in comparison['regressions']
            ))
        
        return ComparisonResponse(
            sessions=session_summaries,
            common_topics=common_topics,
            accuracy_comparison=accuracy_comparison,
            improvement_areas=improvement_areas,
            regression_areas=regression_areas,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compare sessions: {str(e)}")