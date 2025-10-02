"""API routes for search functionality."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_db
from feynlearn.storage.repositories import ClaimRepository

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/claims")
def search_claims(
    q: str = Query(..., description="Search query"),
    limit: int = Query(50, ge=1, le=200, description="Maximum results"),
    db: Session = Depends(get_db)
) -> dict:
    """
    Search claims by text content.
    
    Args:
        q: Search query string (case-insensitive)
        limit: Maximum number of results to return
        db: Database session
        
    Returns:
        dict: Search results with claims and metadata
    """
    claim_repo = ClaimRepository(db)
    
    # Get claims with session info
    results = claim_repo.get_claims_with_sessions(query=q, limit=limit)
    
    return {
        "query": q,
        "count": len(results),
        "limit": limit,
        "results": results
    }


@router.get("/stats")
def get_search_stats(
    q: str = Query(..., description="Search query"),
    db: Session = Depends(get_db)
) -> dict:
    """
    Get statistics for search results.
    
    Args:
        q: Search query string
        db: Database session
        
    Returns:
        dict: Statistics about matching claims
    """
    claim_repo = ClaimRepository(db)
    
    # Get all matching claims
    claims = claim_repo.search_claims(q, limit=200)
    
    # Calculate statistics
    total = len(claims)
    true_count = sum(1 for c in claims if c.is_true)
    false_count = total - true_count
    
    # Group by Dewey category
    dewey_counts = {}
    for claim in claims:
        dewey = claim.dewey_decimal[:3] if len(claim.dewey_decimal) >= 3 else claim.dewey_decimal
        dewey_counts[dewey] = dewey_counts.get(dewey, 0) + 1
    
    # Get top domains
    top_domains = sorted(
        dewey_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]
    
    return {
        "query": q,
        "total_matches": total,
        "true_claims": true_count,
        "false_claims": false_count,
        "accuracy_rate": round(true_count / total * 100, 1) if total > 0 else 0,
        "top_domains": [
            {"dewey": dewey, "count": count}
            for dewey, count in top_domains
        ]
    }