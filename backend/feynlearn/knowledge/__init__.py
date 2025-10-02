"""
Knowledge tracking and analysis module.

This module provides functionality for tracking learning progress using the
Dewey Decimal Classification system, analyzing claim patterns, and determining
knowledge states.
"""

from .analyzer import ClaimAnalyzer
from .dewey import DeweyClassifier
from .states import (
    KnowledgeState,
    StateColors,
    get_state_description,
    get_state_priority,
)
from .tracker import KnowledgeTracker

__all__ = [
    # Dewey Classification
    "DeweyClassifier",
    
    # Knowledge States
    "KnowledgeState",
    "StateColors",
    "get_state_description",
    "get_state_priority",
    
    # Tracking and Analysis
    "KnowledgeTracker",
    "ClaimAnalyzer",
]