"""
Storage layer for FeynLearn.

This module provides database connection management and repository pattern
implementations for accessing learning sessions, claims, and unknown facts.
"""

from .database import (
    DatabaseManager,
    get_database_manager,
    get_engine,
    get_session,
    init_database,
)
from .repositories import (
    ClaimRepository,
    SessionRepository,
    UnknownFactRepository,
)

__all__ = [
    # Database management
    "DatabaseManager",
    "get_database_manager",
    "get_engine",
    "get_session",
    "init_database",
    # Repositories
    "SessionRepository",
    "ClaimRepository",
    "UnknownFactRepository",
]