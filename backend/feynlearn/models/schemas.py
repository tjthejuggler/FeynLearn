"""
Pydantic models for FeynLearn data validation.

These models define the structure and validation rules for learning sessions,
claims, and unknown facts based on the JSON schema specification.
"""

from datetime import datetime
from typing import Any, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class Claim(BaseModel):
    """
    Represents a single knowledge claim made during a learning session.
    
    A claim can be true or false, and if false, it's classified as either
    a factual error (wrong information) or a logical error (reasoning gap).
    """
    
    claim_id: UUID = Field(
        ...,
        description="Unique identifier for the claim"
    )
    text: str = Field(
        ...,
        min_length=1,
        description="The actual claim text made by the user"
    )
    is_true: bool = Field(
        ...,
        description="Whether the claim is factually and logically correct"
    )
    error_type: Optional[Literal["factual", "logical"]] = Field(
        default=None,
        description="Type of error if claim is false: 'factual' for wrong information, 'logical' for reasoning error"
    )
    correct_version: Optional[str] = Field(
        default=None,
        description="The correct version of the claim (for factual errors)"
    )
    reasoning_gap: Optional[str] = Field(
        default=None,
        description="Explanation of the reasoning error (for logical errors)"
    )
    confidence: Literal["low", "medium", "high"] = Field(
        ...,
        description="User's confidence level in this claim"
    )
    
    @field_validator("error_type")
    @classmethod
    def validate_error_type(cls, v: Optional[str], info: Any) -> Optional[str]:
        """Ensure error_type is only set when is_true is False."""
        if v is not None and info.data.get("is_true", False):
            raise ValueError("error_type should only be set when is_true is False")
        return v
    
    @field_validator("correct_version")
    @classmethod
    def validate_correct_version(cls, v: Optional[str], info: Any) -> Optional[str]:
        """Ensure correct_version is only set for factual errors."""
        if v is not None:
            if info.data.get("is_true", False):
                raise ValueError("correct_version should only be set when is_true is False")
            if info.data.get("error_type") != "factual":
                raise ValueError("correct_version should only be set for factual errors")
        return v
    
    @field_validator("reasoning_gap")
    @classmethod
    def validate_reasoning_gap(cls, v: Optional[str], info: Any) -> Optional[str]:
        """Ensure reasoning_gap is only set for logical errors."""
        if v is not None:
            if info.data.get("is_true", False):
                raise ValueError("reasoning_gap should only be set when is_true is False")
            if info.data.get("error_type") != "logical":
                raise ValueError("reasoning_gap should only be set for logical errors")
        return v
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "claim_id": "550e8400-e29b-41d4-a716-446655440000",
                    "text": "Newton's first law states that objects in motion stay in motion",
                    "is_true": True,
                    "error_type": None,
                    "confidence": "high"
                },
                {
                    "claim_id": "550e8400-e29b-41d4-a716-446655440001",
                    "text": "Force equals mass times velocity",
                    "is_true": False,
                    "error_type": "factual",
                    "correct_version": "Force equals mass times acceleration (F=ma)",
                    "confidence": "medium"
                }
            ]
        }
    }


class UnknownFact(BaseModel):
    """
    Represents something the user doesn't know yet or identified as a knowledge gap.
    """
    
    fact_id: UUID = Field(
        ...,
        description="Unique identifier for the unknown fact"
    )
    description: str = Field(
        ...,
        min_length=1,
        description="Description of what the user doesn't know"
    )
    category: Literal["gap", "uncertainty", "question"] = Field(
        default="gap",
        description="Category of the unknown: gap (missing knowledge), uncertainty (unsure), or question (explicit question)"
    )
    related_claims: list[UUID] = Field(
        default_factory=list,
        description="List of claim IDs that are related to this unknown fact"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "fact_id": "550e8400-e29b-41d4-a716-446655440002",
                    "description": "The relationship between torque and angular momentum",
                    "category": "gap",
                    "related_claims": ["550e8400-e29b-41d4-a716-446655440000"]
                }
            ]
        }
    }


class SessionMetadata(BaseModel):
    """
    Metadata about a learning session.
    """
    
    duration_minutes: Optional[int] = Field(
        default=None,
        ge=0,
        description="Duration of the session in minutes"
    )
    llm_model: Optional[str] = Field(
        default=None,
        description="LLM model used for analysis (e.g., 'claude-3-5-sonnet')"
    )
    session_type: Literal["explanation", "review", "practice", "other"] = Field(
        default="explanation",
        description="Type of learning session"
    )


class LearningSession(BaseModel):
    """
    Represents a complete learning session with all claims and unknown facts.
    
    A session is organized by Dewey Decimal classification and contains
    all the knowledge claims and gaps identified during the session.
    """
    
    session_id: UUID = Field(
        ...,
        description="Unique identifier for the session"
    )
    timestamp: datetime = Field(
        ...,
        description="When the session occurred (ISO-8601 format)"
    )
    dewey_decimal: str = Field(
        ...,
        pattern=r"^\d{3}(\.\d+)?$",
        description="Dewey Decimal classification code (e.g., '500.2')"
    )
    subject_title: str = Field(
        ...,
        min_length=1,
        description="Human-readable subject title (e.g., 'Physics - Mechanics')"
    )
    subject_hierarchy: list[str] = Field(
        ...,
        min_length=1,
        description="Hierarchical path of subjects (e.g., ['500 Science', '530 Physics', '531 Mechanics'])"
    )
    claims: list[Claim] = Field(
        default_factory=list,
        description="List of knowledge claims made during the session"
    )
    unknown_facts: list[UnknownFact] = Field(
        default_factory=list,
        description="List of things the user doesn't know yet"
    )
    metadata: SessionMetadata = Field(
        default_factory=SessionMetadata,
        description="Additional metadata about the session"
    )
    
    @field_validator("subject_hierarchy")
    @classmethod
    def validate_hierarchy_not_empty(cls, v: list[str]) -> list[str]:
        """Ensure subject hierarchy is not empty."""
        if not v:
            raise ValueError("subject_hierarchy must contain at least one element")
        return v
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "session_id": "550e8400-e29b-41d4-a716-446655440003",
                    "timestamp": "2024-01-15T14:30:00Z",
                    "dewey_decimal": "531.1",
                    "subject_title": "Physics - Classical Mechanics",
                    "subject_hierarchy": ["500 Science", "530 Physics", "531 Mechanics"],
                    "claims": [],
                    "unknown_facts": [],
                    "metadata": {
                        "duration_minutes": 45,
                        "llm_model": "claude-3-5-sonnet",
                        "session_type": "explanation"
                    }
                }
            ]
        }
    }