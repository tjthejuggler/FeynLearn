"""
Knowledge state definitions and color mappings.

This module defines the different states of knowledge mastery and their
associated visual representations.
"""

from enum import Enum


class KnowledgeState(Enum):
    """
    Represents the current state of knowledge in a subject area.
    
    States are determined by analyzing claim patterns, confidence levels,
    and temporal trends in learning sessions.
    """
    
    MASTERED = "mastered"
    """Consistently true claims with high accuracy (>80% true)"""
    
    LEARNING = "learning"
    """Recently corrected false claims, showing improvement"""
    
    CONFUSED = "confused"
    """Mix of true and false claims (>50% false)"""
    
    UNKNOWN = "unknown"
    """Many unknown facts, limited claim data"""
    
    REGRESSED = "regressed"
    """Knowledge that was correct but became incorrect over time"""
    
    OVERCONFIDENT = "overconfident"
    """False claims made with high confidence"""


class StateColors:
    """
    Color codes for each knowledge state.
    
    Uses hex color codes suitable for web visualization.
    """
    
    MASTERED = "#10b981"      # Green - success, mastery
    LEARNING = "#fbbf24"      # Yellow - progress, caution
    CONFUSED = "#f97316"      # Orange - warning, needs attention
    UNKNOWN = "#3b82f6"       # Blue - neutral, unexplored
    REGRESSED = "#ef4444"     # Red - alert, regression
    OVERCONFIDENT = "#a855f7" # Purple - special attention needed
    
    @classmethod
    def get_color(cls, state: KnowledgeState) -> str:
        """
        Get the color code for a knowledge state.
        
        Args:
            state: The knowledge state
            
        Returns:
            Hex color code string
        """
        color_map = {
            KnowledgeState.MASTERED: cls.MASTERED,
            KnowledgeState.LEARNING: cls.LEARNING,
            KnowledgeState.CONFUSED: cls.CONFUSED,
            KnowledgeState.UNKNOWN: cls.UNKNOWN,
            KnowledgeState.REGRESSED: cls.REGRESSED,
            KnowledgeState.OVERCONFIDENT: cls.OVERCONFIDENT,
        }
        return color_map.get(state, cls.UNKNOWN)
    
    @classmethod
    def get_all_colors(cls) -> dict:
        """
        Get all state-color mappings.
        
        Returns:
            Dictionary mapping state names to color codes
        """
        return {
            state.value: cls.get_color(state)
            for state in KnowledgeState
        }


def get_state_description(state: KnowledgeState) -> str:
    """
    Get a human-readable description of a knowledge state.
    
    Args:
        state: The knowledge state
        
    Returns:
        Description string
    """
    descriptions = {
        KnowledgeState.MASTERED: "Strong understanding with consistent accuracy",
        KnowledgeState.LEARNING: "Actively improving, correcting misconceptions",
        KnowledgeState.CONFUSED: "Mixed understanding, needs focused review",
        KnowledgeState.UNKNOWN: "Limited data, area not yet explored",
        KnowledgeState.REGRESSED: "Previously understood but now showing errors",
        KnowledgeState.OVERCONFIDENT: "Confident but incorrect, needs careful review",
    }
    return descriptions.get(state, "Unknown state")


def get_state_priority(state: KnowledgeState) -> int:
    """
    Get the priority level for addressing a knowledge state.
    
    Lower numbers indicate higher priority for review/study.
    
    Args:
        state: The knowledge state
        
    Returns:
        Priority level (1-6, where 1 is highest priority)
    """
    priorities = {
        KnowledgeState.REGRESSED: 1,      # Most urgent - losing knowledge
        KnowledgeState.OVERCONFIDENT: 2,  # High priority - dangerous errors
        KnowledgeState.CONFUSED: 3,       # Important - needs clarification
        KnowledgeState.LEARNING: 4,       # Medium - on the right track
        KnowledgeState.UNKNOWN: 5,        # Lower - not yet started
        KnowledgeState.MASTERED: 6,       # Lowest - already understood
    }
    return priorities.get(state, 5)