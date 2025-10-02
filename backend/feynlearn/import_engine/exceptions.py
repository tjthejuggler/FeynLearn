"""
Import Engine Exceptions

Custom exceptions for the JSON import engine.
"""


class ImportError(Exception):
    """Base exception for import errors."""
    pass


class ValidationError(ImportError):
    """JSON validation failed."""
    pass


class DuplicateSessionError(ImportError):
    """Session ID already exists in the database."""
    pass


class FileNotFoundError(ImportError):
    """JSON file not found."""
    pass