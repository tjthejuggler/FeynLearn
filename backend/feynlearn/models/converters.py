"""
Conversion utilities between Pydantic and SQLAlchemy models.

These functions handle bidirectional conversion between the validation models
(Pydantic) and database models (SQLAlchemy).
"""

from uuid import UUID

from .database import ClaimDB, SessionDB, UnknownFactDB
from .schemas import Claim, LearningSession, SessionMetadata, UnknownFact


def claim_to_db(claim: Claim, session_id: str) -> ClaimDB:
    """
    Convert a Pydantic Claim model to a SQLAlchemy ClaimDB model.
    
    Args:
        claim: The Pydantic Claim model to convert
        session_id: The session ID this claim belongs to
        
    Returns:
        ClaimDB: The SQLAlchemy database model
    """
    return ClaimDB(
        claim_id=str(claim.claim_id),
        session_id=session_id,
        text=claim.text,
        is_true=claim.is_true,
        error_type=claim.error_type,
        correct_version=claim.correct_version,
        reasoning_gap=claim.reasoning_gap,
        confidence=claim.confidence,
    )


def claim_from_db(claim_db: ClaimDB) -> Claim:
    """
    Convert a SQLAlchemy ClaimDB model to a Pydantic Claim model.
    
    Args:
        claim_db: The SQLAlchemy ClaimDB model to convert
        
    Returns:
        Claim: The Pydantic validation model
    """
    return Claim(
        claim_id=UUID(claim_db.claim_id),
        text=claim_db.text,
        is_true=claim_db.is_true,
        error_type=claim_db.error_type,
        correct_version=claim_db.correct_version,
        reasoning_gap=claim_db.reasoning_gap,
        confidence=claim_db.confidence,  # type: ignore
    )


def unknown_fact_to_db(unknown_fact: UnknownFact, session_id: str) -> UnknownFactDB:
    """
    Convert a Pydantic UnknownFact model to a SQLAlchemy UnknownFactDB model.
    
    Args:
        unknown_fact: The Pydantic UnknownFact model to convert
        session_id: The session ID this unknown fact belongs to
        
    Returns:
        UnknownFactDB: The SQLAlchemy database model
    """
    return UnknownFactDB(
        fact_id=str(unknown_fact.fact_id),
        session_id=session_id,
        description=unknown_fact.description,
        category=unknown_fact.category,
        related_claims=[str(claim_id) for claim_id in unknown_fact.related_claims],
    )


def unknown_fact_from_db(unknown_fact_db: UnknownFactDB) -> UnknownFact:
    """
    Convert a SQLAlchemy UnknownFactDB model to a Pydantic UnknownFact model.
    
    Args:
        unknown_fact_db: The SQLAlchemy UnknownFactDB model to convert
        
    Returns:
        UnknownFact: The Pydantic validation model
    """
    # Handle related_claims which is stored as JSON
    related_claims_list = unknown_fact_db.related_claims
    if isinstance(related_claims_list, dict):
        # If it's stored as a dict, extract the list
        related_claims_list = related_claims_list.get("claims", [])
    
    return UnknownFact(
        fact_id=UUID(unknown_fact_db.fact_id),
        description=unknown_fact_db.description,
        category=unknown_fact_db.category,  # type: ignore
        related_claims=[UUID(claim_id) for claim_id in related_claims_list],
    )


def session_to_db(session: LearningSession) -> SessionDB:
    """
    Convert a Pydantic LearningSession model to a SQLAlchemy SessionDB model.
    
    This function converts the session and all its related claims and unknown facts.
    
    Args:
        session: The Pydantic LearningSession model to convert
        
    Returns:
        SessionDB: The SQLAlchemy database model with all relationships
    """
    session_id_str = str(session.session_id)
    
    # Convert the session itself
    session_db = SessionDB(
        session_id=session_id_str,
        timestamp=session.timestamp,
        dewey_decimal=session.dewey_decimal,
        subject_title=session.subject_title,
        subject_hierarchy=session.subject_hierarchy,
        session_metadata={
            "duration_minutes": session.metadata.duration_minutes,
            "llm_model": session.metadata.llm_model,
            "session_type": session.metadata.session_type,
        },
    )
    
    # Convert and attach claims
    session_db.claims = [claim_to_db(claim, session_id_str) for claim in session.claims]
    
    # Convert and attach unknown facts
    session_db.unknown_facts = [
        unknown_fact_to_db(unknown_fact, session_id_str)
        for unknown_fact in session.unknown_facts
    ]
    
    return session_db


def session_from_db(session_db: SessionDB) -> LearningSession:
    """
    Convert a SQLAlchemy SessionDB model to a Pydantic LearningSession model.
    
    This function converts the session and all its related claims and unknown facts.
    
    Args:
        session_db: The SQLAlchemy SessionDB model to convert
        
    Returns:
        LearningSession: The Pydantic validation model with all relationships
    """
    # Extract metadata
    metadata_dict = session_db.session_metadata or {}
    metadata = SessionMetadata(
        duration_minutes=metadata_dict.get("duration_minutes"),
        llm_model=metadata_dict.get("llm_model"),
        session_type=metadata_dict.get("session_type", "explanation"),
    )
    
    # Handle subject_hierarchy which is stored as JSON
    subject_hierarchy = session_db.subject_hierarchy
    if isinstance(subject_hierarchy, dict):
        # If it's stored as a dict, extract the list
        subject_hierarchy = subject_hierarchy.get("hierarchy", [])
    
    return LearningSession(
        session_id=UUID(session_db.session_id),
        timestamp=session_db.timestamp,
        dewey_decimal=session_db.dewey_decimal,
        subject_title=session_db.subject_title,
        subject_hierarchy=subject_hierarchy,
        claims=[claim_from_db(claim_db) for claim_db in session_db.claims],
        unknown_facts=[
            unknown_fact_from_db(unknown_fact_db)
            for unknown_fact_db in session_db.unknown_facts
        ],
        metadata=metadata,
    )