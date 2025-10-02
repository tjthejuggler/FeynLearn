"""
SQLAlchemy database models for FeynLearn.

These models define the database schema for storing learning sessions,
claims, and unknown facts in SQLite.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    JSON,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


class SessionDB(Base):
    """
    Database model for learning sessions.
    
    Stores information about a learning session including its Dewey Decimal
    classification, subject information, and metadata.
    """
    
    __tablename__ = "sessions"
    
    # Primary key
    session_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    
    # Session information
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    dewey_decimal: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    subject_title: Mapped[str] = mapped_column(Text, nullable=False)
    subject_hierarchy: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    
    # Session metadata (renamed from 'metadata' to avoid SQLAlchemy reserved name)
    session_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )
    
    # Relationships
    claims: Mapped[list["ClaimDB"]] = relationship(
        "ClaimDB",
        back_populates="session",
        cascade="all, delete-orphan"
    )
    unknown_facts: Mapped[list["UnknownFactDB"]] = relationship(
        "UnknownFactDB",
        back_populates="session",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<SessionDB(session_id={self.session_id}, subject={self.subject_title})>"


class ClaimDB(Base):
    """
    Database model for knowledge claims.
    
    Stores individual claims made during a learning session, including
    their truth value, error classification, and confidence level.
    """
    
    __tablename__ = "claims"
    
    # Primary key
    claim_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    
    # Foreign key
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("sessions.session_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Claim information
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_true: Mapped[bool] = mapped_column(Boolean, nullable=False, index=True)
    
    # Error information (optional, only for false claims)
    error_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    correct_version: Mapped[str | None] = mapped_column(Text, nullable=True)
    reasoning_gap: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Confidence level
    confidence: Mapped[str] = mapped_column(String(10), nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )
    
    # Relationships
    session: Mapped["SessionDB"] = relationship("SessionDB", back_populates="claims")
    
    def __repr__(self) -> str:
        return f"<ClaimDB(claim_id={self.claim_id}, is_true={self.is_true})>"


class UnknownFactDB(Base):
    """
    Database model for unknown facts.
    
    Stores things the user doesn't know yet or has identified as knowledge gaps.
    """
    
    __tablename__ = "unknown_facts"
    
    # Primary key
    fact_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    
    # Foreign key
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("sessions.session_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Fact information
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Related claims (stored as JSON array of UUIDs)
    related_claims: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )
    
    # Relationships
    session: Mapped["SessionDB"] = relationship("SessionDB", back_populates="unknown_facts")
    
    def __repr__(self) -> str:
        return f"<UnknownFactDB(fact_id={self.fact_id}, category={self.category})>"


class DeweyCategoryDB(Base):
    """
    Database model for Dewey Decimal categories cache.
    
    Stores the Dewey Decimal classification hierarchy for quick lookups.
    """
    
    __tablename__ = "dewey_categories"
    
    # Primary key
    dewey_decimal: Mapped[str] = mapped_column(String(20), primary_key=True)
    
    # Category information
    title: Mapped[str] = mapped_column(Text, nullable=False)
    parent_decimal: Mapped[str | None] = mapped_column(String(20), nullable=True)
    level: Mapped[int] = mapped_column(Integer, nullable=False)
    
    def __repr__(self) -> str:
        return f"<DeweyCategoryDB(dewey_decimal={self.dewey_decimal}, title={self.title})>"


# Create additional indexes for performance
Index("idx_sessions_timestamp", SessionDB.timestamp)
Index("idx_claims_session_truth", ClaimDB.session_id, ClaimDB.is_true)