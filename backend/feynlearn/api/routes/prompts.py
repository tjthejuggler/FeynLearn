"""API routes for prompt generation."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from feynlearn.api.dependencies import get_db
from feynlearn.reports import PromptGenerator
from feynlearn.storage.repositories import ClaimRepository, UnknownFactRepository

router = APIRouter(prefix="/prompts", tags=["prompts"])


@router.get("/feynman")
def get_feynman_prompt() -> dict:
    """
    Get standard Feynman technique explanation prompt.
    
    Returns a complete prompt ready to use with an LLM for starting
    a new Feynman technique learning session.
    
    Returns:
        dict: Prompt text and metadata
    """
    generator = PromptGenerator()
    prompt = generator.generate_feynman_prompt()
    
    return {
        "prompt": prompt,
        "type": "feynman",
        "description": "Standard Feynman technique learning session"
    }


@router.get("/exploration")
def get_exploration_prompt(dewey: Optional[str] = None) -> dict:
    """
    Get prompt for exploring new topics.
    
    Args:
        dewey: Optional Dewey Decimal classification to focus exploration
        
    Returns:
        dict: Prompt text and metadata
    """
    generator = PromptGenerator()
    prompt = generator.generate_exploration_prompt(dewey)
    
    return {
        "prompt": prompt,
        "type": "exploration",
        "description": "Explore something completely new",
        "dewey": dewey
    }


@router.get("/expansion/{dewey}")
def get_expansion_prompt(
    dewey: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Get prompt to expand knowledge in specific domain.
    
    Args:
        dewey: Dewey Decimal classification of the domain
        db: Database session
        
    Returns:
        dict: Prompt text and metadata
    """
    # Get existing claims in this domain
    claim_repo = ClaimRepository(db)
    
    # Get claims by joining with sessions
    from feynlearn.models.database import ClaimDB, SessionDB
    from sqlalchemy import select
    
    stmt = (
        select(ClaimDB)
        .join(SessionDB)
        .where(SessionDB.dewey_decimal.like(f"{dewey}%"))
        .where(ClaimDB.is_true == True)
        .order_by(ClaimDB.created_at.desc())
        .limit(20)
    )
    
    claims_db = db.execute(stmt).scalars().all()
    
    from feynlearn.models.converters import claim_from_db
    claims = [claim_from_db(c) for c in claims_db]
    
    generator = PromptGenerator()
    prompt = generator.generate_expansion_prompt(dewey, claims)
    
    return {
        "prompt": prompt,
        "type": "expansion",
        "description": f"Expand knowledge in domain {dewey}",
        "dewey": dewey,
        "existing_claims_count": len(claims)
    }


@router.post("/socratic")
def get_socratic_prompt(
    claim_ids: List[str],
    db: Session = Depends(get_db)
) -> dict:
    """
    Get Socratic questioning prompt for specific claims.
    
    Args:
        claim_ids: List of claim IDs to work on
        db: Database session
        
    Returns:
        dict: Prompt text and metadata
    """
    if not claim_ids:
        raise HTTPException(
            status_code=400,
            detail="At least one claim ID must be provided"
        )
    
    # Get the claims
    from feynlearn.models.database import ClaimDB
    from sqlalchemy import select
    
    stmt = select(ClaimDB).where(ClaimDB.claim_id.in_(claim_ids))
    claims_db = db.execute(stmt).scalars().all()
    
    if not claims_db:
        raise HTTPException(
            status_code=404,
            detail="No claims found with the provided IDs"
        )
    
    from feynlearn.models.converters import claim_from_db
    claims = [claim_from_db(c) for c in claims_db]
    
    # Filter to only false claims
    false_claims = [c for c in claims if not c.is_true]
    
    if not false_claims:
        raise HTTPException(
            status_code=400,
            detail="All provided claims are marked as true. Socratic prompts are for false claims."
        )
    
    generator = PromptGenerator()
    prompt = generator.generate_socratic_prompt(false_claims)
    
    return {
        "prompt": prompt,
        "type": "socratic",
        "description": "Socratic questioning for misconceptions",
        "claim_count": len(false_claims)
    }


@router.get("/research/{dewey}")
def get_research_prompt(
    dewey: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Get research prompt for gaps in specific domain.
    
    Args:
        dewey: Dewey Decimal classification
        db: Database session
        
    Returns:
        dict: Prompt text and metadata
    """
    # Get unknown facts in this domain
    unknown_repo = UnknownFactRepository(db)
    unknown_facts = unknown_repo.get_by_dewey(dewey)
    
    # Get false claims in this domain
    claim_repo = ClaimRepository(db)
    false_claims = claim_repo.get_false_claims(dewey=dewey)
    
    generator = PromptGenerator()
    prompt = generator.generate_research_prompt(unknown_facts, false_claims)
    
    return {
        "prompt": prompt,
        "type": "research",
        "description": f"Research gaps and errors in domain {dewey}",
        "dewey": dewey,
        "unknown_facts_count": len(unknown_facts),
        "false_claims_count": len(false_claims)
    }