"""
Claim analysis and pattern detection.

This module provides functionality for analyzing claims, finding similar claims,
detecting learning progress, and identifying persistent errors.
"""

from collections import defaultdict
from typing import Dict, List

from feynlearn.models.schemas import Claim, LearningSession
from feynlearn.storage.repositories import (
    ClaimRepository,
    SessionRepository,
)


class ClaimAnalyzer:
    """
    Analyzes claims to detect patterns and learning progress.
    
    Provides methods for finding similar claims, detecting learning progress,
    identifying regressions, and finding persistent errors.
    """
    
    def __init__(
        self,
        session_repo: SessionRepository,
        claim_repo: ClaimRepository
    ):
        """
        Initialize the ClaimAnalyzer.
        
        Args:
            session_repo: Repository for accessing sessions
            claim_repo: Repository for accessing claims
        """
        self.session_repo = session_repo
        self.claim_repo = claim_repo
    
    def find_similar_claims(
        self,
        claim_text: str,
        threshold: float = 0.8
    ) -> List[Claim]:
        """
        Find claims similar to the given text.
        
        Uses simple text similarity (case-insensitive substring matching).
        For production, this could be enhanced with more sophisticated
        similarity algorithms (e.g., Levenshtein distance, embeddings).
        
        Args:
            claim_text: The claim text to find similar claims for
            threshold: Similarity threshold (0.0 to 1.0)
            
        Returns:
            List of similar claims
        """
        # Get all sessions to access all claims
        all_sessions = self.session_repo.get_all()
        
        similar_claims = []
        claim_text_lower = claim_text.lower()
        claim_words = set(claim_text_lower.split())
        
        for session in all_sessions:
            for claim in session.claims:
                # Calculate simple word overlap similarity
                claim_words_set = set(claim.text.lower().split())
                
                if not claim_words or not claim_words_set:
                    continue
                
                # Jaccard similarity
                intersection = len(claim_words & claim_words_set)
                union = len(claim_words | claim_words_set)
                similarity = intersection / union if union > 0 else 0
                
                if similarity >= threshold:
                    similar_claims.append(claim)
        
        return similar_claims
    
    def detect_learning_progress(self, dewey: str) -> Dict:
        """
        Analyze learning progress in a Dewey category over time.
        
        Args:
            dewey: The Dewey Decimal code to analyze
            
        Returns:
            Dictionary containing:
                - trend: 'improving', 'stable', 'declining', or 'insufficient_data'
                - accuracy_over_time: List of (timestamp, accuracy) tuples
                - recent_accuracy: Accuracy in most recent sessions
                - overall_accuracy: Overall accuracy across all sessions
                - improvement_rate: Rate of improvement (percentage points per session)
        """
        sessions = self.session_repo.get_by_dewey(dewey, exact=False)
        
        if len(sessions) < 2:
            return {
                "trend": "insufficient_data",
                "accuracy_over_time": [],
                "recent_accuracy": 0.0,
                "overall_accuracy": 0.0,
                "improvement_rate": 0.0
            }
        
        # Sort by timestamp
        sessions.sort(key=lambda s: s.timestamp)
        
        # Calculate accuracy for each session
        accuracy_over_time = []
        total_true = 0
        total_claims = 0
        
        for session in sessions:
            session_true = sum(1 for claim in session.claims if claim.is_true)
            session_total = len(session.claims)
            
            if session_total > 0:
                session_accuracy = (session_true / session_total) * 100
                accuracy_over_time.append((session.timestamp, session_accuracy))
                
                total_true += session_true
                total_claims += session_total
        
        # Calculate overall accuracy
        overall_accuracy = (total_true / total_claims * 100) if total_claims > 0 else 0.0
        
        # Calculate recent accuracy (last 3 sessions or 30% of sessions, whichever is larger)
        recent_count = max(3, len(sessions) // 3)
        recent_sessions = sessions[-recent_count:]
        recent_true = sum(
            sum(1 for claim in s.claims if claim.is_true)
            for s in recent_sessions
        )
        recent_total = sum(len(s.claims) for s in recent_sessions)
        recent_accuracy = (recent_true / recent_total * 100) if recent_total > 0 else 0.0
        
        # Determine trend
        if len(accuracy_over_time) >= 3:
            # Compare first third vs last third
            third = len(accuracy_over_time) // 3
            first_third_avg = sum(acc for _, acc in accuracy_over_time[:third]) / third
            last_third_avg = sum(acc for _, acc in accuracy_over_time[-third:]) / third
            
            improvement = last_third_avg - first_third_avg
            
            if improvement > 10:
                trend = "improving"
            elif improvement < -10:
                trend = "declining"
            else:
                trend = "stable"
            
            # Calculate improvement rate (percentage points per session)
            improvement_rate = improvement / third if third > 0 else 0.0
        else:
            trend = "insufficient_data"
            improvement_rate = 0.0
        
        return {
            "trend": trend,
            "accuracy_over_time": accuracy_over_time,
            "recent_accuracy": round(recent_accuracy, 2),
            "overall_accuracy": round(overall_accuracy, 2),
            "improvement_rate": round(improvement_rate, 2)
        }
    
    def detect_regressions(self, dewey: str) -> List[Dict]:
        """
        Find knowledge that was correct but became incorrect.
        
        Args:
            dewey: The Dewey Decimal code to analyze
            
        Returns:
            List of dictionaries containing:
                - claim_text: The claim that regressed
                - first_correct_session: Session where it was first correct
                - regression_session: Session where it became incorrect
                - timestamps: Timestamps of both sessions
        """
        sessions = self.session_repo.get_by_dewey(dewey, exact=False)
        
        if len(sessions) < 2:
            return []
        
        # Sort by timestamp
        sessions.sort(key=lambda s: s.timestamp)
        
        # Track claim states across sessions
        claim_history = defaultdict(list)
        
        for session in sessions:
            for claim in session.claims:
                claim_history[claim.text].append({
                    'session_id': str(session.session_id),
                    'timestamp': session.timestamp,
                    'is_true': claim.is_true
                })
        
        # Find regressions
        regressions = []
        
        for claim_text, history in claim_history.items():
            if len(history) < 2:
                continue
            
            # Look for pattern: true -> false
            for i in range(len(history) - 1):
                if history[i]['is_true'] and not history[i + 1]['is_true']:
                    regressions.append({
                        'claim_text': claim_text,
                        'first_correct_session': history[i]['session_id'],
                        'regression_session': history[i + 1]['session_id'],
                        'timestamps': {
                            'correct': history[i]['timestamp'],
                            'regression': history[i + 1]['timestamp']
                        }
                    })
        
        return regressions
    
    def get_overconfident_errors(self) -> List[Dict]:
        """
        Find false claims made with high confidence.
        
        Returns:
            List of dictionaries containing:
                - claim: The Claim object
                - session_id: Session where the claim was made
                - dewey: Dewey category
                - subject: Subject title
        """
        # Get all sessions
        all_sessions = self.session_repo.get_all()
        
        overconfident_errors = []
        
        for session in all_sessions:
            for claim in session.claims:
                if not claim.is_true and claim.confidence == "high":
                    overconfident_errors.append({
                        'claim': claim,
                        'session_id': str(session.session_id),
                        'dewey': session.dewey_decimal,
                        'subject': session.subject_title,
                        'timestamp': session.timestamp
                    })
        
        # Sort by timestamp (most recent first)
        overconfident_errors.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return overconfident_errors
    
    def get_persistent_errors(self, min_occurrences: int = 2) -> List[Dict]:
        """
        Find errors that have been made repeatedly.
        
        Args:
            min_occurrences: Minimum number of times an error must occur
            
        Returns:
            List of dictionaries containing:
                - claim_text: The repeated error
                - occurrences: Number of times it occurred
                - sessions: List of session IDs where it occurred
                - dewey_categories: Set of Dewey categories where it occurred
                - first_occurrence: Timestamp of first occurrence
                - last_occurrence: Timestamp of last occurrence
        """
        # Get all sessions
        all_sessions = self.session_repo.get_all()
        
        # Track false claims
        false_claim_history = defaultdict(list)
        
        for session in all_sessions:
            for claim in session.claims:
                if not claim.is_true:
                    false_claim_history[claim.text].append({
                        'session_id': str(session.session_id),
                        'timestamp': session.timestamp,
                        'dewey': session.dewey_decimal,
                        'error_type': claim.error_type
                    })
        
        # Find persistent errors
        persistent_errors = []
        
        for claim_text, occurrences in false_claim_history.items():
            if len(occurrences) >= min_occurrences:
                # Sort by timestamp
                occurrences.sort(key=lambda x: x['timestamp'])
                
                persistent_errors.append({
                    'claim_text': claim_text,
                    'occurrences': len(occurrences),
                    'sessions': [occ['session_id'] for occ in occurrences],
                    'dewey_categories': list(set(occ['dewey'] for occ in occurrences)),
                    'error_types': list(set(
                        occ['error_type'] for occ in occurrences
                        if occ['error_type']
                    )),
                    'first_occurrence': occurrences[0]['timestamp'],
                    'last_occurrence': occurrences[-1]['timestamp']
                })
        
        # Sort by number of occurrences (most frequent first)
        persistent_errors.sort(key=lambda x: x['occurrences'], reverse=True)
        
        return persistent_errors
    
    def get_claim_statistics(self) -> Dict:
        """
        Get overall claim statistics across all sessions.
        
        Returns:
            Dictionary containing:
                - total_claims: Total number of claims
                - true_claims: Number of true claims
                - false_claims: Number of false claims
                - overall_accuracy: Overall accuracy percentage
                - by_confidence: Statistics broken down by confidence level
                - by_error_type: Statistics for false claims by error type
        """
        all_sessions = self.session_repo.get_all()
        
        total_claims = 0
        true_claims = 0
        false_claims = 0
        by_confidence = {"low": 0, "medium": 0, "high": 0}
        by_error_type = {"factual": 0, "logical": 0}
        
        for session in all_sessions:
            for claim in session.claims:
                total_claims += 1
                
                if claim.is_true:
                    true_claims += 1
                else:
                    false_claims += 1
                    if claim.error_type:
                        by_error_type[claim.error_type] = by_error_type.get(
                            claim.error_type, 0
                        ) + 1
                
                if claim.confidence:
                    by_confidence[claim.confidence] = by_confidence.get(
                        claim.confidence, 0
                    ) + 1
        
        overall_accuracy = (true_claims / total_claims * 100) if total_claims > 0 else 0.0
        
        return {
            "total_claims": total_claims,
            "true_claims": true_claims,
            "false_claims": false_claims,
            "overall_accuracy": round(overall_accuracy, 2),
            "by_confidence": by_confidence,
            "by_error_type": by_error_type
        }