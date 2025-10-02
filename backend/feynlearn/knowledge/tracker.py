"""
Knowledge tracking and analysis engine.

This module provides functionality for tracking learning progress, calculating
knowledge states, and analyzing patterns across learning sessions.
"""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from feynlearn.models.schemas import LearningSession
from feynlearn.storage.repositories import (
    ClaimRepository,
    SessionRepository,
    UnknownFactRepository,
)
from .dewey import DeweyClassifier
from .states import KnowledgeState


class KnowledgeTracker:
    """
    Tracks and analyzes knowledge across learning sessions.
    
    Provides methods for calculating statistics, determining knowledge states,
    building knowledge trees, and analyzing learning progress over time.
    """
    
    def __init__(
        self,
        session_repo: SessionRepository,
        claim_repo: ClaimRepository,
        unknown_fact_repo: UnknownFactRepository
    ):
        """
        Initialize the KnowledgeTracker.
        
        Args:
            session_repo: Repository for accessing sessions
            claim_repo: Repository for accessing claims
            unknown_fact_repo: Repository for accessing unknown facts
        """
        self.session_repo = session_repo
        self.claim_repo = claim_repo
        self.unknown_fact_repo = unknown_fact_repo
        self.dewey_classifier = DeweyClassifier()
    
    def calculate_dewey_stats(self, dewey: str) -> Dict:
        """
        Calculate comprehensive statistics for a Dewey category.
        
        Args:
            dewey: The Dewey Decimal code to analyze
            
        Returns:
            Dictionary containing:
                - total_claims: Total number of claims
                - true_claims: Number of true claims
                - false_claims: Number of false claims
                - accuracy: Percentage of true claims
                - unknown_facts: Number of unknown facts
                - confidence_distribution: Counts by confidence level
                - error_type_distribution: Counts by error type
                - knowledge_state: Determined KnowledgeState
                - sessions_count: Number of sessions in this category
        """
        # Get sessions for this Dewey category
        sessions = self.session_repo.get_by_dewey(dewey, exact=False)
        
        if not sessions:
            return {
                "total_claims": 0,
                "true_claims": 0,
                "false_claims": 0,
                "accuracy": 0.0,
                "unknown_facts": 0,
                "confidence_distribution": {"low": 0, "medium": 0, "high": 0},
                "error_type_distribution": {"factual": 0, "logical": 0},
                "knowledge_state": KnowledgeState.UNKNOWN,
                "sessions_count": 0
            }
        
        # Aggregate statistics
        total_claims = 0
        true_claims = 0
        false_claims = 0
        unknown_facts = 0
        confidence_dist = {"low": 0, "medium": 0, "high": 0}
        error_type_dist = {"factual": 0, "logical": 0}
        high_confidence_false = 0
        
        for session in sessions:
            # Count claims
            for claim in session.claims:
                total_claims += 1
                if claim.is_true:
                    true_claims += 1
                else:
                    false_claims += 1
                    if claim.confidence == "high":
                        high_confidence_false += 1
                    if claim.error_type:
                        error_type_dist[claim.error_type] = error_type_dist.get(
                            claim.error_type, 0
                        ) + 1
                
                # Count confidence levels
                if claim.confidence:
                    confidence_dist[claim.confidence] = confidence_dist.get(
                        claim.confidence, 0
                    ) + 1
            
            # Count unknown facts
            unknown_facts += len(session.unknown_facts)
        
        # Calculate accuracy
        accuracy = (true_claims / total_claims * 100) if total_claims > 0 else 0.0
        
        # Determine knowledge state
        knowledge_state = self._determine_knowledge_state(
            total_claims=total_claims,
            true_claims=true_claims,
            false_claims=false_claims,
            unknown_facts=unknown_facts,
            high_confidence_false=high_confidence_false,
            sessions=sessions
        )
        
        return {
            "total_claims": total_claims,
            "true_claims": true_claims,
            "false_claims": false_claims,
            "accuracy": round(accuracy, 2),
            "unknown_facts": unknown_facts,
            "confidence_distribution": confidence_dist,
            "error_type_distribution": error_type_dist,
            "knowledge_state": knowledge_state,
            "sessions_count": len(sessions)
        }
    
    def _determine_knowledge_state(
        self,
        total_claims: int,
        true_claims: int,
        false_claims: int,
        unknown_facts: int,
        high_confidence_false: int,
        sessions: List[LearningSession]
    ) -> KnowledgeState:
        """
        Determine the knowledge state based on claim patterns.
        
        Args:
            total_claims: Total number of claims
            true_claims: Number of true claims
            false_claims: Number of false claims
            unknown_facts: Number of unknown facts
            high_confidence_false: Number of false claims with high confidence
            sessions: List of sessions for temporal analysis
            
        Returns:
            The determined KnowledgeState
        """
        if total_claims == 0:
            return KnowledgeState.UNKNOWN
        
        accuracy = true_claims / total_claims
        false_ratio = false_claims / total_claims
        
        # Check for overconfidence (false claims with high confidence)
        if high_confidence_false > 0 and false_ratio > 0.2:
            return KnowledgeState.OVERCONFIDENT
        
        # Check for regression (requires multiple sessions)
        if len(sessions) >= 2:
            if self._detect_regression_pattern(sessions):
                return KnowledgeState.REGRESSED
        
        # Check for mastery
        if accuracy > 0.8 and false_claims == 0:
            return KnowledgeState.MASTERED
        
        # Check for confusion
        if false_ratio > 0.5:
            return KnowledgeState.CONFUSED
        
        # Check for unknown (high ratio of unknown facts to claims)
        if unknown_facts > total_claims:
            return KnowledgeState.UNKNOWN
        
        # Default to learning
        return KnowledgeState.LEARNING
    
    def _detect_regression_pattern(self, sessions: List[LearningSession]) -> bool:
        """
        Detect if there's a regression pattern in sessions.
        
        Looks for evidence of knowledge that was correct becoming incorrect.
        
        Args:
            sessions: List of sessions sorted by timestamp
            
        Returns:
            True if regression detected, False otherwise
        """
        if len(sessions) < 2:
            return False
        
        # Sort sessions by timestamp
        sorted_sessions = sorted(sessions, key=lambda s: s.timestamp)
        
        # Calculate accuracy for first half and second half
        mid_point = len(sorted_sessions) // 2
        first_half = sorted_sessions[:mid_point]
        second_half = sorted_sessions[mid_point:]
        
        def calculate_accuracy(session_list):
            total = 0
            correct = 0
            for session in session_list:
                for claim in session.claims:
                    total += 1
                    if claim.is_true:
                        correct += 1
            return correct / total if total > 0 else 0
        
        first_accuracy = calculate_accuracy(first_half)
        second_accuracy = calculate_accuracy(second_half)
        
        # Regression if accuracy dropped by more than 20%
        return first_accuracy > 0.6 and second_accuracy < first_accuracy - 0.2
    
    def get_knowledge_state(self, dewey: str) -> KnowledgeState:
        """
        Get the knowledge state for a Dewey category.
        
        Args:
            dewey: The Dewey Decimal code
            
        Returns:
            The KnowledgeState for this category
        """
        stats = self.calculate_dewey_stats(dewey)
        return stats["knowledge_state"]
    
    def get_all_dewey_stats(self) -> Dict[str, Dict]:
        """
        Get statistics for all Dewey categories that have data.
        
        Returns:
            Dictionary mapping Dewey codes to their statistics
        """
        # Get all sessions
        all_sessions = self.session_repo.get_all()
        
        # Collect unique Dewey codes
        dewey_codes = set()
        for session in all_sessions:
            # Extract base Dewey code (before decimal point)
            base_code = session.dewey_decimal.split('.')[0]
            dewey_codes.add(base_code)
        
        # Calculate stats for each Dewey code
        stats = {}
        for dewey in dewey_codes:
            stats[dewey] = self.calculate_dewey_stats(dewey)
        
        return stats
    
    def get_knowledge_tree(self) -> Dict:
        """
        Build a hierarchical tree of knowledge with stats at each node.
        
        Returns:
            Nested dictionary representing the knowledge tree with statistics
        """
        # Get stats for all Dewey categories
        all_stats = self.get_all_dewey_stats()
        
        # Build tree structure
        tree = {}
        
        for dewey_code, stats in all_stats.items():
            # Get hierarchy for this code
            hierarchy = self.dewey_classifier.get_hierarchy(dewey_code)
            
            # Build nested structure
            current_level = tree
            for category in hierarchy:
                code = category['code']
                if code not in current_level:
                    current_level[code] = {
                        'title': category['title'],
                        'level': category['level'],
                        'stats': stats if code == dewey_code else None,
                        'children': {}
                    }
                current_level = current_level[code]['children']
        
        return tree
    
    def get_timeline_data(
        self,
        start: datetime,
        end: datetime,
        group_by: str = "day"
    ) -> List[Dict]:
        """
        Get sessions grouped by time periods.
        
        Args:
            start: Start datetime
            end: End datetime
            group_by: Grouping period ('day', 'week', 'month')
            
        Returns:
            List of dictionaries with period and session data
        """
        sessions = self.session_repo.get_by_date_range(start, end)
        
        if not sessions:
            return []
        
        # Determine grouping interval
        if group_by == "day":
            delta = timedelta(days=1)
        elif group_by == "week":
            delta = timedelta(weeks=1)
        elif group_by == "month":
            delta = timedelta(days=30)
        else:
            delta = timedelta(days=1)
        
        # Group sessions by period
        grouped = defaultdict(list)
        
        for session in sessions:
            # Calculate period start
            if group_by == "day":
                period_start = session.timestamp.replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
            elif group_by == "week":
                days_since_monday = session.timestamp.weekday()
                period_start = (session.timestamp - timedelta(days=days_since_monday)).replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
            elif group_by == "month":
                period_start = session.timestamp.replace(
                    day=1, hour=0, minute=0, second=0, microsecond=0
                )
            else:
                period_start = session.timestamp.replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
            
            grouped[period_start].append(session)
        
        # Build timeline data
        timeline = []
        for period_start in sorted(grouped.keys()):
            period_sessions = grouped[period_start]
            
            # Calculate aggregate stats for period
            total_claims = 0
            true_claims = 0
            false_claims = 0
            
            for session in period_sessions:
                for claim in session.claims:
                    total_claims += 1
                    if claim.is_true:
                        true_claims += 1
                    else:
                        false_claims += 1
            
            accuracy = (true_claims / total_claims * 100) if total_claims > 0 else 0.0
            
            timeline.append({
                'period_start': period_start,
                'sessions_count': len(period_sessions),
                'total_claims': total_claims,
                'true_claims': true_claims,
                'false_claims': false_claims,
                'accuracy': round(accuracy, 2)
            })
        
        return timeline
    
    def compare_sessions(self, session_ids: List[str]) -> Dict:
        """
        Compare claims across multiple sessions to detect patterns.
        
        Args:
            session_ids: List of session IDs to compare
            
        Returns:
            Dictionary containing:
                - learning_progress: Claims that went from false to true
                - regressions: Claims that went from true to false
                - persistent_errors: Claims that remain false
                - new_knowledge: New true claims
        """
        if len(session_ids) < 2:
            return {
                "learning_progress": [],
                "regressions": [],
                "persistent_errors": [],
                "new_knowledge": []
            }
        
        # Get sessions
        sessions = []
        for session_id in session_ids:
            session = self.session_repo.get_by_id(session_id)
            if session:
                sessions.append(session)
        
        if len(sessions) < 2:
            return {
                "learning_progress": [],
                "regressions": [],
                "persistent_errors": [],
                "new_knowledge": []
            }
        
        # Sort by timestamp
        sessions.sort(key=lambda s: s.timestamp)
        
        # Track claim patterns (simplified - using text similarity)
        learning_progress = []
        regressions = []
        persistent_errors = []
        new_knowledge = []
        
        # Compare consecutive sessions
        for i in range(len(sessions) - 1):
            current_session = sessions[i]
            next_session = sessions[i + 1]
            
            # Build claim maps
            current_claims = {claim.text: claim for claim in current_session.claims}
            next_claims = {claim.text: claim for claim in next_session.claims}
            
            # Find patterns
            for text, current_claim in current_claims.items():
                if text in next_claims:
                    next_claim = next_claims[text]
                    
                    # Learning progress: false -> true
                    if not current_claim.is_true and next_claim.is_true:
                        learning_progress.append({
                            'text': text,
                            'from_session': str(current_session.session_id),
                            'to_session': str(next_session.session_id)
                        })
                    
                    # Regression: true -> false
                    elif current_claim.is_true and not next_claim.is_true:
                        regressions.append({
                            'text': text,
                            'from_session': str(current_session.session_id),
                            'to_session': str(next_session.session_id)
                        })
                    
                    # Persistent error: false -> false
                    elif not current_claim.is_true and not next_claim.is_true:
                        persistent_errors.append({
                            'text': text,
                            'sessions': [
                                str(current_session.session_id),
                                str(next_session.session_id)
                            ]
                        })
            
            # New knowledge: claims in next but not in current (and true)
            for text, next_claim in next_claims.items():
                if text not in current_claims and next_claim.is_true:
                    new_knowledge.append({
                        'text': text,
                        'session': str(next_session.session_id)
                    })
        
        return {
            "learning_progress": learning_progress,
            "regressions": regressions,
            "persistent_errors": persistent_errors,
            "new_knowledge": new_knowledge
        }