"""
Dewey Decimal Classification API endpoints.

Provides endpoints for browsing and searching the Dewey Decimal Classification system.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_db, get_dewey_classifier
from feynlearn.api.models import (
    DeweyCategory,
    DeweyHierarchyResponse,
    DeweySearchResult,
)
from feynlearn.knowledge import DeweyClassifier
from feynlearn.storage import ClaimRepository

router = APIRouter()


@router.get("/categories", response_model=List[DeweyCategory])
def get_all_categories(
    level: int = Query(None, ge=0, le=3, description="Filter by hierarchy level (0=top level)"),
    classifier: DeweyClassifier = Depends(get_dewey_classifier),
):
    """
    Get all Dewey Decimal categories.
    
    Optionally filter by hierarchy level (0 for top-level categories).
    """
    try:
        if level == 0 or level == 1:
            # Get top-level categories
            categories = classifier.get_top_level_categories()
        else:
            # Get all categories
            all_cats = classifier.get_all_categories()
            categories = [
                {
                    'code': code,
                    **cat_data
                }
                for code, cat_data in all_cats.items()
            ]
            
            # Filter by level if specified
            if level is not None:
                categories = [c for c in categories if c.get('level') == level]
        
        # Convert to response format
        return [
            DeweyCategory(
                code=cat['code'],
                title=cat['title'],
                level=cat['level'],
                parent_code=cat.get('parent'),
                description=cat.get('description'),
            )
            for cat in categories
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve categories: {str(e)}")


@router.get("/{code}", response_model=DeweyCategory)
def get_category(
    code: str,
    classifier: DeweyClassifier = Depends(get_dewey_classifier),
):
    """
    Get information about a specific Dewey category.
    """
    try:
        category = classifier.get_category(code)
        
        if not category:
            raise HTTPException(status_code=404, detail=f"Dewey category {code} not found")
        
        return DeweyCategory(
            code=code.split('.')[0],  # Use base code
            title=category['title'],
            level=category['level'],
            parent_code=category.get('parent'),
            description=category.get('description'),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve category: {str(e)}")


@router.get("/{code}/hierarchy", response_model=DeweyHierarchyResponse)
def get_hierarchy(
    code: str,
    classifier: DeweyClassifier = Depends(get_dewey_classifier),
):
    """
    Get the full hierarchy path for a Dewey code.
    
    Returns all categories from the top level down to the specified code.
    """
    try:
        hierarchy = classifier.get_hierarchy(code)
        
        if not hierarchy:
            raise HTTPException(status_code=404, detail=f"Dewey category {code} not found")
        
        # Convert to response format
        hierarchy_categories = [
            DeweyCategory(
                code=cat['code'],
                title=cat['title'],
                level=cat['level'],
                parent_code=cat.get('parent'),
                description=cat.get('description'),
            )
            for cat in hierarchy
        ]
        
        return DeweyHierarchyResponse(
            code=code,
            hierarchy=hierarchy_categories,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve hierarchy: {str(e)}")


@router.get("/{code}/children", response_model=List[DeweyCategory])
def get_children(
    code: str,
    classifier: DeweyClassifier = Depends(get_dewey_classifier),
):
    """
    Get immediate children of a Dewey category.
    """
    try:
        children = classifier.get_children(code)
        
        if children is None:
            raise HTTPException(status_code=404, detail=f"Dewey category {code} not found")
        
        # Convert to response format
        return [
            DeweyCategory(
                code=child['code'],
                title=child['title'],
                level=child['level'],
                parent_code=child.get('parent'),
                description=child.get('description'),
            )
            for child in children
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve children: {str(e)}")


@router.get("/search", response_model=DeweySearchResult)
def search_categories(
    q: str = Query(..., min_length=1, description="Search query"),
    classifier: DeweyClassifier = Depends(get_dewey_classifier),
):
    """
    Search Dewey categories by title.
    
    Performs case-insensitive substring search on category titles.
    """
    try:
        results = classifier.search_categories(q)
        
        # Convert to response format
        categories = [
            DeweyCategory(
                code=result['code'],
                title=result['title'],
                level=result['level'],
                parent_code=result.get('parent'),
                description=result.get('description'),
            )
            for result in results
        ]
        
        return DeweySearchResult(
            categories=categories,
            total=len(categories),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search categories: {str(e)}")


@router.get("/{code}/stats")
def get_dewey_stats(
    code: str,
    db: Session = Depends(get_db),
):
    """
    Get statistics for a specific Dewey code, including all child categories.
    
    Returns aggregated counts of claims (total, true, false) and unknown facts
    for the specified Dewey code and all its descendants.
    """
    try:
        from feynlearn.storage import SessionRepository
        
        # Use SessionRepository to get ALL sessions, then filter manually
        session_repo = SessionRepository(db)
        all_sessions = session_repo.get_all(limit=None)
        
        # Filter sessions that match the Dewey code hierarchy
        # Dewey codes work like this:
        # - "700" (ends in 00) = top level, should match 700-799 (prefix "7")
        # - "790" (ends in 0, not 00) = second level, should match 790-799 (prefix "79")
        # - "791" (3 digits, doesn't end in 0) = third level, should match 791.x (prefix "791")
        # - "791.3" = fourth level, should match 791.3x (prefix "791.3")
        # - "791.34" = fifth level, exact match (prefix "791.34")
        
        if len(code) == 3 and code.endswith('00'):
            # Top-level category like "700" - match first digit only
            prefix = code[0]
        elif len(code) == 3 and code.endswith('0'):
            # Second-level category like "790" - match first two digits
            prefix = code[:2]
        else:
            # All other cases - exact prefix match
            prefix = code
        
        sessions = [s for s in all_sessions if s.dewey_decimal and s.dewey_decimal.startswith(prefix)]
        
        # Aggregate statistics across all matching sessions
        total_claims = 0
        true_claims = 0
        false_claims = 0
        unknown_facts = 0
        
        for session in sessions:
            for claim in session.claims:
                total_claims += 1
                if claim.is_true:
                    true_claims += 1
                else:
                    false_claims += 1
            
            unknown_facts += len(session.unknown_facts)
        
        return {
            "dewey_code": code,
            "total_claims": total_claims,
            "true_claims": true_claims,
            "false_claims": false_claims,
            "unknown_facts": unknown_facts,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")