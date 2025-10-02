"""
Dependency injection for FastAPI routes.

Provides database sessions, repositories, and service instances
for use in API endpoints.
"""

from typing import Generator

from sqlalchemy.orm import Session

from feynlearn.knowledge import ClaimAnalyzer, DeweyClassifier, KnowledgeTracker
from feynlearn.storage import (
    ClaimRepository,
    SessionRepository,
    UnknownFactRepository,
    get_session,
)


def get_db() -> Generator[Session, None, None]:
    """
    Get database session for dependency injection.
    
    Yields:
        Database session that will be automatically closed after use.
    """
    with get_session() as session:
        yield session


def get_session_repo(db: Session) -> SessionRepository:
    """
    Get session repository instance.
    
    Args:
        db: Database session from get_db dependency
        
    Returns:
        SessionRepository instance
    """
    return SessionRepository(db)


def get_claim_repo(db: Session) -> ClaimRepository:
    """
    Get claim repository instance.
    
    Args:
        db: Database session from get_db dependency
        
    Returns:
        ClaimRepository instance
    """
    return ClaimRepository(db)


def get_unknown_fact_repo(db: Session) -> UnknownFactRepository:
    """
    Get unknown fact repository instance.
    
    Args:
        db: Database session from get_db dependency
        
    Returns:
        UnknownFactRepository instance
    """
    return UnknownFactRepository(db)


def get_knowledge_tracker() -> KnowledgeTracker:
    """
    Get knowledge tracker instance.
    
    Returns:
        KnowledgeTracker instance
    """
    return KnowledgeTracker()


def get_claim_analyzer() -> ClaimAnalyzer:
    """
    Get claim analyzer instance.
    
    Returns:
        ClaimAnalyzer instance
    """
    return ClaimAnalyzer()


def get_dewey_classifier() -> DeweyClassifier:
    """
    Get Dewey classifier instance.
    
    Returns:
        DeweyClassifier instance
    """
    return DeweyClassifier()