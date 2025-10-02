"""
Dewey Decimal Classification API endpoints.

Provides endpoints for browsing and searching the Dewey Decimal Classification system.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query

from feynlearn.api.dependencies import get_dewey_classifier
from feynlearn.api.models import (
    DeweyCategory,
    DeweyHierarchyResponse,
    DeweySearchResult,
)
from feynlearn.knowledge import DeweyClassifier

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