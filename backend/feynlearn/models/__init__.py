"""
Data models for FeynLearn.

This module contains Pydantic schemas, SQLAlchemy database models,
and conversion utilities between them.
"""

from .schemas import Claim, UnknownFact, LearningSession, SessionMetadata
from .database import ClaimDB, UnknownFactDB, SessionDB
from .converters import (
    claim_to_db,
    claim_from_db,
    unknown_fact_to_db,
    unknown_fact_from_db,
    session_to_db,
    session_from_db,
)

__all__ = [
    # Pydantic models
    "Claim",
    "UnknownFact",
    "LearningSession",
    "SessionMetadata",
    # SQLAlchemy models
    "ClaimDB",
    "UnknownFactDB",
    "SessionDB",
    # Converters
    "claim_to_db",
    "claim_from_db",
    "unknown_fact_to_db",
    "unknown_fact_from_db",
    "session_to_db",
    "session_from_db",
]