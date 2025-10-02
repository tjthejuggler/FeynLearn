"""
Import Engine Module

Handles importing learning sessions from JSON files with validation.
"""

from .exceptions import (
    ImportError,
    ValidationError,
    DuplicateSessionError,
    FileNotFoundError,
)
from .importer import SessionImporter
from .validator import (
    validate_json_file,
    validate_session_data,
    validate_dewey_code,
)

__all__ = [
    # Exceptions
    "ImportError",
    "ValidationError",
    "DuplicateSessionError",
    "FileNotFoundError",
    # Importer
    "SessionImporter",
    # Validators
    "validate_json_file",
    "validate_session_data",
    "validate_dewey_code",
]