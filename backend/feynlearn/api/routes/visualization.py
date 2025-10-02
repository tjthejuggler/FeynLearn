"""
Visualization data API endpoints.

Provides endpoints for retrieving data needed for frontend visualizations,
including knowledge trees, statistics, and timeline data.
"""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import (
    get_claim_repo,
    get_db,
    get_dewey_classifier,
    get_session_repo,
    get_unknown_fact_repo,
)
from feynlearn.api.models import (
    DeweyStatsResponse,
    OverallStatsResponse,
    TimelineResponse,
    TreeNodeResponse,
    TreeResponse,
)
from feynlearn.knowledge import DeweyClassifier, KnowledgeTracker
from feynlearn.storage import ClaimRepository, SessionRepository, UnknownFactRepository

router = APIRouter()


@router.get("/tree", response_model=TreeResponse)
def get_knowledge_tree(
    db: Session = Depends(get_db),
):
    """
    Get the complete knowledge tree with statistics for all Dewey categories.
    
    Returns a hierarchical tree structure with stats at each node.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    unknown_fact_repo = UnknownFactRepository(db)
    
    tracker = KnowledgeTracker(session_repo, claim_repo, unknown_fact_repo)
    dewey_classifier = DeweyClassifier()
    
    try:
        # Get all sessions to determine which Dewey codes have data
        # CRITICAL: Must get ALL sessions without any limit
        all_sessions = session_repo.get_all(limit=10000)  # Use high limit instead of None
        
        # Debug logging
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"TREE BUILD: Retrieved {len(all_sessions)} sessions")
        for sess in all_sessions:
            logger.warning(f"  TREE BUILD Session: {sess.dewey_decimal} - {sess.subject_title}")
        
        if not all_sessions:
            return TreeResponse(nodes=[], root_categories=[])
        
        # Collect all unique Dewey codes from sessions (including full specificity)
        dewey_codes = set()
        for session in all_sessions:
            if session.dewey_decimal and session.dewey_decimal.strip():
                dewey_codes.add(session.dewey_decimal)
        
        # Helper function to build full hierarchy including decimal extensions
        def build_full_hierarchy_path(code: str) -> List[str]:
            """Build complete path from root to specific code, including decimal levels."""
            path = []
            
            # Build base hierarchy manually (e.g., 791 -> [700, 790, 791])
            base_code = code.split('.')[0]
            
            # Try to get hierarchy from classifier first
            base_hierarchy = dewey_classifier.get_hierarchy(base_code)
            if base_hierarchy:
                path.extend([cat['code'] for cat in base_hierarchy])
            else:
                # Build hierarchy manually if not in classifier
                # For 791: add 700, 790, 791
                if len(base_code) >= 1:
                    path.append(base_code[0] + '00')  # 700
                if len(base_code) >= 2:
                    path.append(base_code[:2] + '0')  # 790
                if len(base_code) >= 3:
                    path.append(base_code)  # 791
            
            # If there's a decimal part, build intermediate decimal nodes
            if '.' in code:
                decimal_part = code.split('.')[1]
                # Build intermediate levels: 791.34 -> 791.3, 791.34
                for i in range(1, len(decimal_part) + 1):
                    decimal_code = f"{base_code}.{decimal_part[:i]}"
                    path.append(decimal_code)
            
            return path
        
        # Build tree nodes - process each Dewey code and build full hierarchy
        nodes = []
        root_categories = []
        processed_codes = set()  # Track which codes we've already created nodes for
        
        for dewey_code in sorted(dewey_codes):
            # Get the full hierarchy path for this code
            hierarchy_path = build_full_hierarchy_path(dewey_code)
            
            # Create nodes for each level in the hierarchy
            for i, code in enumerate(hierarchy_path):
                # Skip if we've already processed this code
                if code in processed_codes:
                    continue
                
                processed_codes.add(code)
                
                # Determine parent code
                parent_code = hierarchy_path[i-1] if i > 0 else None
                
                # Get category info
                base_code = code.split('.')[0]
                category = dewey_classifier.get_category(base_code)
                
                if not category:
                    # If category doesn't exist in classifier, create a generic one
                    logger.warning(f"Category {base_code} not found in classifier, using generic title")
                    category = {
                        'code': base_code,
                        'title': f'Category {base_code}',
                        'level': len(base_code) // 3 + 1 if len(base_code) <= 3 else 3
                    }
                
                # For decimal codes, use the base category title with the specific code
                if '.' in code:
                    title = f"{category['title']} ({code})"
                    level = category['level'] + code.count('.') + 1  # Increment level for each decimal
                else:
                    title = category['title']
                    level = category['level']
                
                # Get children - for decimal codes, check if any sessions have more specific codes
                children = []
                if '.' in code:
                    # Check for more specific decimal codes
                    decimal_part = code.split('.')[1]
                    for session_code in dewey_codes:
                        if session_code.startswith(code + '.') or (
                            session_code.startswith(base_code + '.') and
                            len(session_code.split('.')[1]) == len(decimal_part) + 1 and
                            session_code.startswith(code.rsplit('.', 1)[0])
                        ):
                            children.append(session_code)
                else:
                    # For base codes, get children from classifier
                    children_cats = dewey_classifier.get_children(code)
                    children = [c['code'] for c in children_cats]
                    # Also add any decimal codes that start with this base
                    for session_code in dewey_codes:
                        if '.' in session_code and session_code.split('.')[0] == code:
                            # Add first decimal level only
                            decimal_part = session_code.split('.')[1]
                            first_decimal = f"{code}.{decimal_part[0]}"
                            if first_decimal not in children:
                                children.append(first_decimal)
                
                children = sorted(set(children))
                
                # Calculate stats for this specific code
                node_stats = tracker.calculate_dewey_stats(code)
                
                # Find last session for this code (including descendants)
                matching_sessions = [s for s in all_sessions if s.dewey_decimal and s.dewey_decimal.startswith(code)]
                last_session = max(s.timestamp for s in matching_sessions) if matching_sessions else None
                
                node = TreeNodeResponse(
                    dewey_code=code,
                    title=title,
                    level=level,
                    parent_code=parent_code,
                    children=children,
                    stats=DeweyStatsResponse(
                        dewey_code=code,
                        title=title,
                        total_sessions=node_stats['sessions_count'],
                        total_claims=node_stats['total_claims'],
                        true_claims=node_stats['true_claims'],
                        false_claims=node_stats['false_claims'],
                        factual_errors=node_stats['error_type_distribution'].get('factual', 0),
                        logical_errors=node_stats['error_type_distribution'].get('logical', 0),
                        knowledge_gaps=node_stats['unknown_facts'],
                        accuracy_rate=node_stats['accuracy'],
                        last_session=last_session,
                    )
                )
                nodes.append(node)
                
                # Track root categories (level 1 in Dewey - the main 10 categories)
                if level == 1 and code not in root_categories:
                    root_categories.append(code)
        
        return TreeResponse(
            nodes=nodes,
            root_categories=sorted(root_categories)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to build knowledge tree: {str(e)}")


@router.get("/stats", response_model=OverallStatsResponse)
def get_overall_stats(
    db: Session = Depends(get_db),
):
    """
    Get overall statistics across all sessions.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    unknown_fact_repo = UnknownFactRepository(db)
    
    tracker = KnowledgeTracker(session_repo, claim_repo, unknown_fact_repo)
    
    try:
        all_sessions = session_repo.get_all()
        
        if not all_sessions:
            return OverallStatsResponse(
                total_sessions=0,
                total_claims=0,
                true_claims=0,
                false_claims=0,
                factual_errors=0,
                logical_errors=0,
                knowledge_gaps=0,
                accuracy_rate=0.0,
                unique_dewey_categories=0,
                date_range=None,
            )
        
        # Aggregate statistics
        total_claims = 0
        true_claims = 0
        false_claims = 0
        factual_errors = 0
        logical_errors = 0
        knowledge_gaps = 0
        dewey_codes = set()
        
        for session in all_sessions:
            dewey_codes.add(session.dewey_decimal.split('.')[0])
            knowledge_gaps += len(session.unknown_facts)
            
            for claim in session.claims:
                total_claims += 1
                if claim.is_true:
                    true_claims += 1
                else:
                    false_claims += 1
                    if claim.error_type == "factual":
                        factual_errors += 1
                    elif claim.error_type == "logical":
                        logical_errors += 1
        
        accuracy_rate = (true_claims / total_claims * 100) if total_claims > 0 else 0.0
        
        # Get date range
        timestamps = [s.timestamp for s in all_sessions]
        date_range = {
            "start": min(timestamps),
            "end": max(timestamps)
        }
        
        return OverallStatsResponse(
            total_sessions=len(all_sessions),
            total_claims=total_claims,
            true_claims=true_claims,
            false_claims=false_claims,
            factual_errors=factual_errors,
            logical_errors=logical_errors,
            knowledge_gaps=knowledge_gaps,
            accuracy_rate=round(accuracy_rate, 2),
            unique_dewey_categories=len(dewey_codes),
            date_range=date_range,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate overall stats: {str(e)}")


@router.get("/timeline", response_model=TimelineResponse)
def get_timeline(
    start_date: Optional[datetime] = Query(None, description="Start date for timeline"),
    end_date: Optional[datetime] = Query(None, description="End date for timeline"),
    group_by: str = Query("day", regex="^(day|week|month)$", description="Grouping period"),
    db: Session = Depends(get_db),
):
    """
    Get timeline data showing sessions grouped by time periods.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    unknown_fact_repo = UnknownFactRepository(db)
    
    tracker = KnowledgeTracker(session_repo, claim_repo, unknown_fact_repo)
    
    try:
        # Get all sessions if no date range specified
        if not start_date or not end_date:
            all_sessions = session_repo.get_all()
            if all_sessions:
                timestamps = [s.timestamp for s in all_sessions]
                start_date = min(timestamps)
                end_date = max(timestamps)
            else:
                return TimelineResponse(
                    data=[],
                    date_range={"start": datetime.now(), "end": datetime.now()}
                )
        
        # Get timeline data
        timeline_data = tracker.get_timeline_data(start_date, end_date, group_by)
        
        # Convert to response format
        from feynlearn.api.models import TimelineDataPoint
        
        data_points = []
        for point in timeline_data:
            # Get Dewey categories for this period
            period_sessions = session_repo.get_by_date_range(
                point['period_start'],
                point['period_start']
            )
            dewey_categories = list(set(s.dewey_decimal.split('.')[0] for s in period_sessions))
            
            data_points.append(TimelineDataPoint(
                date=point['period_start'],
                session_count=point['sessions_count'],
                total_claims=point['total_claims'],
                true_claims=point['true_claims'],
                false_claims=point['false_claims'],
                accuracy_rate=point['accuracy'],
                dewey_categories=dewey_categories,
            ))
        
        return TimelineResponse(
            data=data_points,
            date_range={"start": start_date, "end": end_date}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get timeline data: {str(e)}")


@router.get("/dewey/{code}", response_model=DeweyStatsResponse)
def get_dewey_stats(
    code: str,
    db: Session = Depends(get_db),
):
    """
    Get detailed statistics for a specific Dewey category.
    """
    session_repo = SessionRepository(db)
    claim_repo = ClaimRepository(db)
    unknown_fact_repo = UnknownFactRepository(db)
    dewey_classifier = DeweyClassifier()
    
    tracker = KnowledgeTracker(session_repo, claim_repo, unknown_fact_repo)
    
    try:
        # Get category info
        category = dewey_classifier.get_category(code)
        if not category:
            raise HTTPException(status_code=404, detail=f"Dewey category {code} not found")
        
        # Get stats
        stats = tracker.calculate_dewey_stats(code)
        
        # Get last session timestamp
        sessions = session_repo.get_by_dewey(code, exact=False)
        last_session = max(s.timestamp for s in sessions) if sessions else None
        
        return DeweyStatsResponse(
            dewey_code=code,
            title=category['title'],
            total_sessions=stats['sessions_count'],
            total_claims=stats['total_claims'],
            true_claims=stats['true_claims'],
            false_claims=stats['false_claims'],
            factual_errors=stats['error_type_distribution'].get('factual', 0),
            logical_errors=stats['error_type_distribution'].get('logical', 0),
            knowledge_gaps=stats['unknown_facts'],
            accuracy_rate=stats['accuracy'],
            last_session=last_session,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get Dewey stats: {str(e)}")