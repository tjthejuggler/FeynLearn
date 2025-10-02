"""
Repository pattern implementation for FeynLearn data access.

This module provides repository classes for accessing and manipulating
learning sessions, claims, and unknown facts in the database.
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, joinedload

from feynlearn.models.converters import (
    claim_from_db,
    session_from_db,
    session_to_db,
    unknown_fact_from_db,
)
from feynlearn.models.database import ClaimDB, SessionDB, UnknownFactDB
from feynlearn.models.schemas import Claim, LearningSession, UnknownFact

logger = logging.getLogger(__name__)


class SessionRepository:
    """
    Repository for managing learning sessions in the database.
    
    Provides methods to create, retrieve, query, and delete learning sessions
    along with their associated claims and unknown facts.
    """
    
    def __init__(self, session: Session):
        """
        Initialize the SessionRepository.
        
        Args:
            session: SQLAlchemy session for database operations
        """
        self.session = session
    
    def create(self, learning_session: LearningSession) -> None:
        """
        Create a new learning session with all claims and unknown facts.
        
        Args:
            learning_session: The LearningSession to create
            
        Raises:
            Exception: If the session already exists or database error occurs
        """
        try:
            # Convert to database model
            session_db = session_to_db(learning_session)
            
            # Add to session and commit
            self.session.add(session_db)
            self.session.flush()
            
            logger.info(f"Created session {learning_session.session_id} with "
                       f"{len(learning_session.claims)} claims and "
                       f"{len(learning_session.unknown_facts)} unknown facts")
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            raise
    
    def get_by_id(self, session_id: str) -> Optional[LearningSession]:
        """
        Retrieve a session by its ID.
        
        Args:
            session_id: The session ID to retrieve
            
        Returns:
            Optional[LearningSession]: The session if found, None otherwise
        """
        try:
            # Use joinedload to eagerly load relationships
            stmt = (
                select(SessionDB)
                .options(
                    joinedload(SessionDB.claims),
                    joinedload(SessionDB.unknown_facts)
                )
                .where(SessionDB.session_id == session_id)
            )
            
            session_db = self.session.execute(stmt).unique().scalar_one_or_none()
            
            if session_db is None:
                logger.debug(f"Session {session_id} not found")
                return None
            
            return session_from_db(session_db)
        except Exception as e:
            logger.error(f"Failed to retrieve session {session_id}: {e}")
            raise
    
    def get_by_dewey(
        self,
        dewey: str,
        exact: bool = False
    ) -> List[LearningSession]:
        """
        Get sessions by Dewey Decimal code.
        
        Args:
            dewey: The Dewey Decimal code to search for
            exact: If True, match exactly. If False, match by prefix
            
        Returns:
            List[LearningSession]: List of matching sessions
        """
        try:
            stmt = (
                select(SessionDB)
                .options(
                    joinedload(SessionDB.claims),
                    joinedload(SessionDB.unknown_facts)
                )
            )
            
            if exact:
                stmt = stmt.where(SessionDB.dewey_decimal == dewey)
            else:
                # Prefix match for hierarchical search
                stmt = stmt.where(SessionDB.dewey_decimal.like(f"{dewey}%"))
            
            stmt = stmt.order_by(SessionDB.timestamp.desc())
            
            sessions_db = self.session.execute(stmt).unique().scalars().all()
            
            logger.debug(f"Found {len(sessions_db)} sessions for Dewey {dewey} "
                        f"(exact={exact})")
            
            return [session_from_db(s) for s in sessions_db]
        except Exception as e:
            logger.error(f"Failed to retrieve sessions by Dewey {dewey}: {e}")
            raise
    
    def get_by_date_range(
        self,
        start: datetime,
        end: datetime
    ) -> List[LearningSession]:
        """
        Get sessions within a date range.
        
        Args:
            start: Start datetime (inclusive)
            end: End datetime (inclusive)
            
        Returns:
            List[LearningSession]: List of sessions in the date range
        """
        try:
            stmt = (
                select(SessionDB)
                .options(
                    joinedload(SessionDB.claims),
                    joinedload(SessionDB.unknown_facts)
                )
                .where(
                    and_(
                        SessionDB.timestamp >= start,
                        SessionDB.timestamp <= end
                    )
                )
                .order_by(SessionDB.timestamp.desc())
            )
            
            sessions_db = self.session.execute(stmt).unique().scalars().all()
            
            logger.debug(f"Found {len(sessions_db)} sessions between "
                        f"{start} and {end}")
            
            return [session_from_db(s) for s in sessions_db]
        except Exception as e:
            logger.error(f"Failed to retrieve sessions by date range: {e}")
            raise
    
    def get_all(
        self,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[LearningSession]:
        """
        Get all sessions with optional pagination.
        
        Args:
            limit: Maximum number of sessions to return (None for all)
            offset: Number of sessions to skip
            
        Returns:
            List[LearningSession]: List of sessions
        """
        try:
            stmt = (
                select(SessionDB)
                .options(
                    joinedload(SessionDB.claims),
                    joinedload(SessionDB.unknown_facts)
                )
                .order_by(SessionDB.timestamp.desc())
                .offset(offset)
            )
            
            if limit is not None:
                stmt = stmt.limit(limit)
            
            sessions_db = self.session.execute(stmt).unique().scalars().all()
            
            logger.debug(f"Retrieved {len(sessions_db)} sessions "
                        f"(limit={limit}, offset={offset})")
            
            return [session_from_db(s) for s in sessions_db]
        except Exception as e:
            logger.error(f"Failed to retrieve all sessions: {e}")
            raise
    
    def delete(self, session_id: str) -> bool:
        """
        Delete a session and all related data.
        
        Args:
            session_id: The session ID to delete
            
        Returns:
            bool: True if deleted, False if not found
        """
        try:
            stmt = select(SessionDB).where(SessionDB.session_id == session_id)
            session_db = self.session.execute(stmt).scalar_one_or_none()
            
            if session_db is None:
                logger.debug(f"Session {session_id} not found for deletion")
                return False
            
            self.session.delete(session_db)
            self.session.flush()
            
            logger.info(f"Deleted session {session_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            raise
    
    def exists(self, session_id: str) -> bool:
        """
        Check if a session exists.
        
        Args:
            session_id: The session ID to check
            
        Returns:
            bool: True if exists, False otherwise
        """
        try:
            stmt = select(SessionDB.session_id).where(
                SessionDB.session_id == session_id
            )
            result = self.session.execute(stmt).scalar_one_or_none()
            return result is not None
        except Exception as e:
            logger.error(f"Failed to check if session {session_id} exists: {e}")
            raise


class ClaimRepository:
    """
    Repository for managing claims in the database.
    
    Provides methods to query and analyze claims across sessions.
    """
    
    def __init__(self, session: Session):
        """
        Initialize the ClaimRepository.
        
        Args:
            session: SQLAlchemy session for database operations
        """
        self.session = session
    
    def get_by_session(self, session_id: str) -> List[Claim]:
        """
        Get all claims for a specific session.
        
        Args:
            session_id: The session ID
            
        Returns:
            List[Claim]: List of claims for the session
        """
        try:
            stmt = (
                select(ClaimDB)
                .where(ClaimDB.session_id == session_id)
                .order_by(ClaimDB.created_at)
            )
            
            claims_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Found {len(claims_db)} claims for session {session_id}")
            
            return [claim_from_db(c) for c in claims_db]
        except Exception as e:
            logger.error(f"Failed to retrieve claims for session {session_id}: {e}")
            raise
    
    def get_false_claims(
        self,
        dewey: Optional[str] = None,
        error_type: Optional[str] = None
    ) -> List[Claim]:
        """
        Get false claims with optional filters.
        
        Args:
            dewey: Optional Dewey code prefix to filter by
            error_type: Optional error type ('factual' or 'logical')
            
        Returns:
            List[Claim]: List of false claims matching the filters
        """
        try:
            # Join with sessions to filter by Dewey code
            stmt = (
                select(ClaimDB)
                .join(SessionDB)
                .where(ClaimDB.is_true == False)
            )
            
            if dewey is not None:
                stmt = stmt.where(SessionDB.dewey_decimal.like(f"{dewey}%"))
            
            if error_type is not None:
                stmt = stmt.where(ClaimDB.error_type == error_type)
            
            stmt = stmt.order_by(ClaimDB.created_at.desc())
            
            claims_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Found {len(claims_db)} false claims "
                        f"(dewey={dewey}, error_type={error_type})")
            
            return [claim_from_db(c) for c in claims_db]
        except Exception as e:
            logger.error(f"Failed to retrieve false claims: {e}")
            raise
    
    def get_by_confidence(
        self,
        confidence: str,
        is_true: Optional[bool] = None
    ) -> List[Claim]:
        """
        Get claims by confidence level.
        
        Args:
            confidence: Confidence level ('low', 'medium', 'high')
            is_true: Optional filter for true/false claims
            
        Returns:
            List[Claim]: List of claims with the specified confidence
        """
        try:
            stmt = select(ClaimDB).where(ClaimDB.confidence == confidence)
            
            if is_true is not None:
                stmt = stmt.where(ClaimDB.is_true == is_true)
            
            stmt = stmt.order_by(ClaimDB.created_at.desc())
            
            claims_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Found {len(claims_db)} claims with confidence "
                        f"{confidence} (is_true={is_true})")
            
            return [claim_from_db(c) for c in claims_db]
        except Exception as e:
            logger.error(f"Failed to retrieve claims by confidence: {e}")
            raise
    
    def count_by_dewey(self, dewey: str) -> Dict[str, int]:
        """
        Count true and false claims for a Dewey category.
        
        Args:
            dewey: Dewey code prefix to count claims for
            
        Returns:
            Dict[str, int]: Dictionary with 'true' and 'false' counts
        """
        try:
            # Count true claims
            true_stmt = (
                select(func.count(ClaimDB.claim_id))
                .join(SessionDB)
                .where(
                    and_(
                        SessionDB.dewey_decimal.like(f"{dewey}%"),
                        ClaimDB.is_true == True
                    )
                )
            )
            true_count = self.session.execute(true_stmt).scalar() or 0
            
            # Count false claims
            false_stmt = (
                select(func.count(ClaimDB.claim_id))
                .join(SessionDB)
                .where(
                    and_(
                        SessionDB.dewey_decimal.like(f"{dewey}%"),
                        ClaimDB.is_true == False
                    )
                )
            )
            false_count = self.session.execute(false_stmt).scalar() or 0
            
            result = {
                "true": true_count,
                "false": false_count,
                "total": true_count + false_count
            }
            
            logger.debug(f"Claim counts for Dewey {dewey}: {result}")
            
            return result
        except Exception as e:
            logger.error(f"Failed to count claims by Dewey {dewey}: {e}")
            raise
    
    def search_claims(self, query: str, limit: int = 50) -> List[Claim]:
        """
        Search claims by text content (case-insensitive).
        
        Args:
            query: Search query string
            limit: Maximum number of results to return
            
        Returns:
            List[Claim]: List of matching claims
        """
        try:
            # Case-insensitive search in claim text
            stmt = (
                select(ClaimDB)
                .where(ClaimDB.text.ilike(f"%{query}%"))
                .order_by(ClaimDB.created_at.desc())
                .limit(limit)
            )
            
            claims_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Found {len(claims_db)} claims matching '{query}'")
            
            return [claim_from_db(c) for c in claims_db]
        except Exception as e:
            logger.error(f"Failed to search claims: {e}")
            raise
    
    def get_claims_with_sessions(
        self,
        query: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get claims with their session information.
        
        Args:
            query: Optional search query to filter claims
            limit: Maximum number of results
            
        Returns:
            List[Dict]: List of dicts with claim and session info
        """
        try:
            stmt = (
                select(ClaimDB, SessionDB)
                .join(SessionDB)
                .order_by(ClaimDB.created_at.desc())
                .limit(limit)
            )
            
            if query:
                stmt = stmt.where(ClaimDB.text.ilike(f"%{query}%"))
            
            results = self.session.execute(stmt).all()
            
            output = []
            for claim_db, session_db in results:
                claim = claim_from_db(claim_db)
                output.append({
                    "claim": claim.model_dump(),
                    "session": {
                        "session_id": session_db.session_id,
                        "topic": session_db.topic,
                        "dewey_decimal": session_db.dewey_decimal,
                        "timestamp": session_db.timestamp.isoformat()
                    }
                })
            
            logger.debug(f"Retrieved {len(output)} claims with session info")
            
            return output
        except Exception as e:
            logger.error(f"Failed to get claims with sessions: {e}")
            raise


class UnknownFactRepository:
    """
    Repository for managing unknown facts in the database.
    
    Provides methods to query and retrieve unknown facts (knowledge gaps).
    """
    
    def __init__(self, session: Session):
        """
        Initialize the UnknownFactRepository.
        
        Args:
            session: SQLAlchemy session for database operations
        """
        self.session = session
    
    def get_by_session(self, session_id: str) -> List[UnknownFact]:
        """
        Get all unknown facts for a specific session.
        
        Args:
            session_id: The session ID
            
        Returns:
            List[UnknownFact]: List of unknown facts for the session
        """
        try:
            stmt = (
                select(UnknownFactDB)
                .where(UnknownFactDB.session_id == session_id)
                .order_by(UnknownFactDB.created_at)
            )
            
            facts_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Found {len(facts_db)} unknown facts for "
                        f"session {session_id}")
            
            return [unknown_fact_from_db(f) for f in facts_db]
        except Exception as e:
            logger.error(f"Failed to retrieve unknown facts for "
                        f"session {session_id}: {e}")
            raise
    
    def get_by_dewey(self, dewey: str) -> List[UnknownFact]:
        """
        Get unknown facts by Dewey Decimal code.
        
        Args:
            dewey: Dewey code prefix to search for
            
        Returns:
            List[UnknownFact]: List of unknown facts in the Dewey category
        """
        try:
            stmt = (
                select(UnknownFactDB)
                .join(SessionDB)
                .where(SessionDB.dewey_decimal.like(f"{dewey}%"))
                .order_by(UnknownFactDB.created_at.desc())
            )
            
            facts_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Found {len(facts_db)} unknown facts for Dewey {dewey}")
            
            return [unknown_fact_from_db(f) for f in facts_db]
        except Exception as e:
            logger.error(f"Failed to retrieve unknown facts by Dewey {dewey}: {e}")
            raise
    
    def get_all(self) -> List[UnknownFact]:
        """
        Get all unknown facts.
        
        Returns:
            List[UnknownFact]: List of all unknown facts
        """
        try:
            stmt = (
                select(UnknownFactDB)
                .order_by(UnknownFactDB.created_at.desc())
            )
            
            facts_db = self.session.execute(stmt).scalars().all()
            
            logger.debug(f"Retrieved {len(facts_db)} unknown facts")
            
            return [unknown_fact_from_db(f) for f in facts_db]
        except Exception as e:
            logger.error(f"Failed to retrieve all unknown facts: {e}")
            raise