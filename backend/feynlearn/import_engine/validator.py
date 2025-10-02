"""
Import Engine Validator

Validates JSON files and session data before importing.
"""

import json
import re
from pathlib import Path
from typing import Dict, Any

from pydantic import ValidationError as PydanticValidationError

from feynlearn.models.schemas import LearningSession
from .exceptions import ValidationError, FileNotFoundError


def validate_json_file(file_path: Path) -> Dict[str, Any]:
    """
    Load and validate JSON file structure.
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        Parsed JSON data as dictionary
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValidationError: If JSON is invalid
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if not file_path.is_file():
        raise ValidationError(f"Path is not a file: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValidationError(f"Invalid JSON in {file_path}: {e}")
    except Exception as e:
        raise ValidationError(f"Error reading {file_path}: {e}")
    
    if not isinstance(data, dict):
        raise ValidationError(f"JSON root must be an object, got {type(data).__name__}")
    
    return data


def validate_session_data(data: Dict[str, Any]) -> LearningSession:
    """
    Validate session data using Pydantic model.
    
    Args:
        data: Dictionary containing session data
        
    Returns:
        Validated LearningSession instance
        
    Raises:
        ValidationError: If data doesn't match schema
    """
    try:
        session = LearningSession(**data)
        return session
    except PydanticValidationError as e:
        # Format Pydantic errors into a more readable message
        errors = []
        for error in e.errors():
            loc = " -> ".join(str(x) for x in error['loc'])
            msg = error['msg']
            errors.append(f"  • {loc}: {msg}")
        
        error_msg = "Session data validation failed:\n" + "\n".join(errors)
        raise ValidationError(error_msg)
    except Exception as e:
        raise ValidationError(f"Unexpected validation error: {e}")


def validate_dewey_code(code: str) -> bool:
    """
    Basic Dewey Decimal code format validation.
    
    Validates that the code matches XXX or XXX.X format where X is a digit.
    This is a basic format check, not a full Dewey classification validation.
    
    Args:
        code: Dewey Decimal code to validate
        
    Returns:
        True if format is valid, False otherwise
        
    Examples:
        >>> validate_dewey_code("500")
        True
        >>> validate_dewey_code("530.1")
        True
        >>> validate_dewey_code("53")
        False
        >>> validate_dewey_code("5301")
        False
    """
    if not code or not isinstance(code, str):
        return False
    
    # Pattern: exactly 3 digits, optionally followed by a dot and 1+ digits
    pattern = r'^\d{3}(?:\.\d+)?$'
    return bool(re.match(pattern, code))