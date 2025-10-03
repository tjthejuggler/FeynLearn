"""
Pydantic response models for the FeynLearn API.

These models define the structure of API responses, separate from the
database models and input schemas.
"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# Error response models
class ErrorResponse(BaseModel):
    """Standard error response format."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")


# Claim response models
class ClaimResponse(BaseModel):
    """Response model for a single claim."""
    claim_id: UUID
    text: str
    is_true: bool
    error_type: Optional[Literal["factual", "logical"]] = None
    correct_version: Optional[str] = None
    reasoning_gap: Optional[str] = None
    confidence: Literal["low", "medium", "high"]
    session_id: UUID
    dewey_decimal: str


class ClaimListResponse(BaseModel):
    """Response model for a list of claims with pagination."""
    data: List[ClaimResponse]
    total: int
    limit: int
    offset: int


# Unknown fact response models
class UnknownFactResponse(BaseModel):
    """Response model for an unknown fact."""
    fact_id: UUID
    description: str
    category: Literal["gap", "uncertainty", "question"]
    related_claims: List[UUID]
    session_id: UUID


# Session response models
class SessionResponse(BaseModel):
    """Response model for a single session with all details."""
    session_id: UUID
    timestamp: datetime
    dewey_decimal: str
    subject_title: str
    subject_hierarchy: List[str]
    claims: List[ClaimResponse]
    unknown_facts: List[UnknownFactResponse]
    metadata: Dict[str, Any]
    
    # Computed statistics
    total_claims: int
    true_claims: int
    false_claims: int
    factual_errors: int
    logical_errors: int
    knowledge_gaps: int


class SessionSummaryResponse(BaseModel):
    """Response model for session summary (without full claim details)."""
    session_id: UUID
    timestamp: datetime
    dewey_decimal: str
    subject_title: str
    subject_hierarchy: List[str]
    total_claims: int
    true_claims: int
    false_claims: int
    factual_errors: int
    logical_errors: int
    knowledge_gaps: int
    unknown_facts: List[UnknownFactResponse]
    metadata: Dict[str, Any]


class SessionListResponse(BaseModel):
    """Response model for a paginated list of sessions."""
    data: List[SessionSummaryResponse]
    total: int
    limit: int
    offset: int


# Statistics response models
class DeweyStatsResponse(BaseModel):
    """Statistics for a specific Dewey category."""
    dewey_code: str
    title: str
    total_sessions: int
    total_claims: int
    true_claims: int
    false_claims: int
    factual_errors: int
    logical_errors: int
    knowledge_gaps: int
    accuracy_rate: float
    last_session: Optional[datetime] = None


class OverallStatsResponse(BaseModel):
    """Overall statistics across all sessions."""
    total_sessions: int
    total_claims: int
    true_claims: int
    false_claims: int
    factual_errors: int
    logical_errors: int
    knowledge_gaps: int
    accuracy_rate: float
    unique_dewey_categories: int
    date_range: Optional[Dict[str, datetime]] = None


# Tree visualization models
class TreeNodeResponse(BaseModel):
    """Node in the knowledge tree visualization."""
    dewey_code: str
    title: str
    level: int
    parent_code: Optional[str] = None
    children: List[str] = Field(default_factory=list)
    stats: DeweyStatsResponse


class TreeResponse(BaseModel):
    """Complete knowledge tree with all nodes."""
    nodes: List[TreeNodeResponse]
    root_categories: List[str]


# Timeline models
class TimelineDataPoint(BaseModel):
    """Single data point in the timeline."""
    date: datetime
    session_count: int
    total_claims: int
    true_claims: int
    false_claims: int
    accuracy_rate: float
    dewey_categories: List[str]


class TimelineResponse(BaseModel):
    """Timeline data for visualization."""
    data: List[TimelineDataPoint]
    date_range: Dict[str, datetime]


# Analysis response models
class ProgressDataPoint(BaseModel):
    """Progress data point for a specific session."""
    session_id: UUID
    timestamp: datetime
    accuracy_rate: float
    total_claims: int
    true_claims: int
    false_claims: int


class ProgressResponse(BaseModel):
    """Learning progress over time for a Dewey category."""
    dewey_code: str
    title: str
    data_points: List[ProgressDataPoint]
    overall_trend: Literal["improving", "stable", "declining", "insufficient_data"]
    average_accuracy: float


class RegressionResponse(BaseModel):
    """Detected regression in learning."""
    dewey_code: str
    title: str
    previous_session_id: UUID
    current_session_id: UUID
    previous_accuracy: float
    current_accuracy: float
    accuracy_drop: float
    timestamp: datetime


class OverconfidentErrorResponse(BaseModel):
    """Overconfident error (high confidence but wrong)."""
    claim_id: UUID
    session_id: UUID
    timestamp: datetime
    dewey_code: str
    text: str
    error_type: Literal["factual", "logical"]
    confidence: Literal["high"]
    correct_version: Optional[str] = None
    reasoning_gap: Optional[str] = None


class PersistentErrorResponse(BaseModel):
    """Persistent error across multiple sessions."""
    error_pattern: str
    occurrences: int
    sessions: List[UUID]
    dewey_codes: List[str]
    first_seen: datetime
    last_seen: datetime
    example_claims: List[ClaimResponse]


class ComparisonResponse(BaseModel):
    """Comparison between multiple sessions."""
    sessions: List[SessionSummaryResponse]
    common_topics: List[str]
    accuracy_comparison: Dict[UUID, float]
    improvement_areas: List[str]
    regression_areas: List[str]


# Dewey classification models
class DeweyCategory(BaseModel):
    """Dewey Decimal category information."""
    code: str
    title: str
    level: int
    parent_code: Optional[str] = None
    description: Optional[str] = None


class DeweyHierarchyResponse(BaseModel):
    """Hierarchy path for a Dewey code."""
    code: str
    hierarchy: List[DeweyCategory]


class DeweySearchResult(BaseModel):
    """Search result for Dewey categories."""
    categories: List[DeweyCategory]
    total: int