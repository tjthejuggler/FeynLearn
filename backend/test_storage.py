#!/usr/bin/env python3
"""
Test script for FeynLearn storage layer.

This script demonstrates database initialization, session creation,
and all repository methods for querying data.
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

# Add the backend directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from feynlearn.models import Claim, LearningSession, SessionMetadata, UnknownFact
from feynlearn.storage import (
    ClaimRepository,
    SessionRepository,
    UnknownFactRepository,
    get_session,
    init_database,
)


def print_section(title: str) -> None:
    """Print a section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print(f"{'=' * 70}\n")


def create_sample_data() -> list[LearningSession]:
    """Create sample learning sessions for testing."""
    sessions = []
    
    # Session 1: Physics - Mechanics (with false claims)
    session1 = LearningSession(
        session_id=uuid4(),
        timestamp=datetime.now() - timedelta(days=2),
        dewey_decimal="531.1",
        subject_title="Physics - Classical Mechanics",
        subject_hierarchy=["500 Science", "530 Physics", "531 Mechanics"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="Newton's first law states that objects in motion stay in motion",
                is_true=True,
                confidence="high"
            ),
            Claim(
                claim_id=uuid4(),
                text="Force equals mass times velocity",
                is_true=False,
                error_type="factual",
                correct_version="Force equals mass times acceleration (F=ma)",
                confidence="medium"
            ),
            Claim(
                claim_id=uuid4(),
                text="Momentum is conserved in all collisions",
                is_true=False,
                error_type="logical",
                reasoning_gap="Momentum is only conserved in isolated systems with no external forces",
                confidence="low"
            ),
        ],
        unknown_facts=[
            UnknownFact(
                fact_id=uuid4(),
                description="The relationship between torque and angular momentum",
                category="gap",
                related_claims=[]
            ),
        ],
        metadata=SessionMetadata(
            duration_minutes=45,
            llm_model="claude-3-5-sonnet",
            session_type="explanation"
        )
    )
    sessions.append(session1)
    
    # Session 2: Mathematics - Calculus (all true claims)
    session2 = LearningSession(
        session_id=uuid4(),
        timestamp=datetime.now() - timedelta(days=1),
        dewey_decimal="515.1",
        subject_title="Mathematics - Differential Calculus",
        subject_hierarchy=["500 Science", "510 Mathematics", "515 Calculus"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="The derivative represents the rate of change",
                is_true=True,
                confidence="high"
            ),
            Claim(
                claim_id=uuid4(),
                text="The chain rule is used for composite functions",
                is_true=True,
                confidence="high"
            ),
        ],
        unknown_facts=[
            UnknownFact(
                fact_id=uuid4(),
                description="How to apply L'Hôpital's rule",
                category="question",
                related_claims=[]
            ),
        ],
        metadata=SessionMetadata(
            duration_minutes=30,
            llm_model="claude-3-5-sonnet",
            session_type="review"
        )
    )
    sessions.append(session2)
    
    # Session 3: Chemistry - Organic Chemistry
    session3 = LearningSession(
        session_id=uuid4(),
        timestamp=datetime.now(),
        dewey_decimal="547.2",
        subject_title="Chemistry - Organic Reactions",
        subject_hierarchy=["500 Science", "540 Chemistry", "547 Organic Chemistry"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="Alkanes are saturated hydrocarbons",
                is_true=True,
                confidence="high"
            ),
            Claim(
                claim_id=uuid4(),
                text="All organic reactions require a catalyst",
                is_true=False,
                error_type="factual",
                correct_version="Many organic reactions occur spontaneously without catalysts",
                confidence="low"
            ),
        ],
        unknown_facts=[],
        metadata=SessionMetadata(
            duration_minutes=60,
            session_type="practice"
        )
    )
    sessions.append(session3)
    
    return sessions


def test_database_initialization() -> None:
    """Test database initialization."""
    print_section("1. Database Initialization")
    
    # Set test database path
    test_db_path = Path("./data/test_feynlearn.db")
    os.environ["DATABASE_URL"] = f"sqlite:///{test_db_path}"
    
    # Remove existing test database
    if test_db_path.exists():
        test_db_path.unlink()
        print(f"✓ Removed existing test database")
    
    # Initialize database
    init_database()
    print(f"✓ Database initialized at: {test_db_path}")
    print(f"✓ Database file exists: {test_db_path.exists()}")


def test_session_repository(sessions: list[LearningSession]) -> None:
    """Test SessionRepository methods."""
    print_section("2. SessionRepository - Create Sessions")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        # Create all sessions
        for learning_session in sessions:
            repo.create(learning_session)
            print(f"✓ Created session: {learning_session.subject_title}")
            print(f"  - Session ID: {learning_session.session_id}")
            print(f"  - Dewey: {learning_session.dewey_decimal}")
            print(f"  - Claims: {len(learning_session.claims)}")
            print(f"  - Unknown Facts: {len(learning_session.unknown_facts)}")
    
    print_section("3. SessionRepository - Retrieve by ID")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        # Get first session by ID
        retrieved = repo.get_by_id(str(sessions[0].session_id))
        if retrieved:
            print(f"✓ Retrieved session: {retrieved.subject_title}")
            print(f"  - Claims: {len(retrieved.claims)}")
            print(f"  - Unknown Facts: {len(retrieved.unknown_facts)}")
        else:
            print("✗ Failed to retrieve session")
    
    print_section("4. SessionRepository - Query by Dewey")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        # Get all science sessions (500)
        science_sessions = repo.get_by_dewey("5", exact=False)
        print(f"✓ Found {len(science_sessions)} sessions in Science (500)")
        for s in science_sessions:
            print(f"  - {s.dewey_decimal}: {s.subject_title}")
        
        # Get exact match
        exact_sessions = repo.get_by_dewey("531.1", exact=True)
        print(f"\n✓ Found {len(exact_sessions)} sessions with exact Dewey 531.1")
    
    print_section("5. SessionRepository - Query by Date Range")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        # Get sessions from last 3 days
        start = datetime.now() - timedelta(days=3)
        end = datetime.now()
        recent_sessions = repo.get_by_date_range(start, end)
        print(f"✓ Found {len(recent_sessions)} sessions in last 3 days")
        for s in recent_sessions:
            print(f"  - {s.timestamp.strftime('%Y-%m-%d %H:%M')}: {s.subject_title}")
    
    print_section("6. SessionRepository - Get All with Pagination")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        # Get all sessions
        all_sessions = repo.get_all()
        print(f"✓ Total sessions: {len(all_sessions)}")
        
        # Get with pagination
        paginated = repo.get_all(limit=2, offset=0)
        print(f"✓ First 2 sessions (pagination):")
        for s in paginated:
            print(f"  - {s.subject_title}")
    
    print_section("7. SessionRepository - Check Existence")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        exists = repo.exists(str(sessions[0].session_id))
        print(f"✓ Session exists: {exists}")
        
        fake_id = str(uuid4())
        not_exists = repo.exists(fake_id)
        print(f"✓ Fake session exists: {not_exists}")


def test_claim_repository() -> None:
    """Test ClaimRepository methods."""
    print_section("8. ClaimRepository - Get Claims by Session")
    
    with get_session() as session:
        # Get first session
        session_repo = SessionRepository(session)
        sessions = session_repo.get_all()
        first_session_id = str(sessions[0].session_id)
        
        # Get claims for that session
        claim_repo = ClaimRepository(session)
        claims = claim_repo.get_by_session(first_session_id)
        print(f"✓ Found {len(claims)} claims for session")
        for claim in claims:
            status = "✓" if claim.is_true else "✗"
            print(f"  {status} {claim.text[:60]}...")
    
    print_section("9. ClaimRepository - Get False Claims")
    
    with get_session() as session:
        claim_repo = ClaimRepository(session)
        
        # Get all false claims
        false_claims = claim_repo.get_false_claims()
        print(f"✓ Total false claims: {len(false_claims)}")
        
        # Get factual errors
        factual_errors = claim_repo.get_false_claims(error_type="factual")
        print(f"✓ Factual errors: {len(factual_errors)}")
        for claim in factual_errors:
            print(f"  - {claim.text[:50]}...")
            print(f"    Correct: {claim.correct_version[:50]}...")
        
        # Get logical errors
        logical_errors = claim_repo.get_false_claims(error_type="logical")
        print(f"\n✓ Logical errors: {len(logical_errors)}")
        for claim in logical_errors:
            print(f"  - {claim.text[:50]}...")
            print(f"    Gap: {claim.reasoning_gap[:50]}...")
    
    print_section("10. ClaimRepository - Get by Confidence")
    
    with get_session() as session:
        claim_repo = ClaimRepository(session)
        
        # Get high confidence claims
        high_conf = claim_repo.get_by_confidence("high")
        print(f"✓ High confidence claims: {len(high_conf)}")
        
        # Get low confidence false claims
        low_conf_false = claim_repo.get_by_confidence("low", is_true=False)
        print(f"✓ Low confidence false claims: {len(low_conf_false)}")
    
    print_section("11. ClaimRepository - Count by Dewey")
    
    with get_session() as session:
        claim_repo = ClaimRepository(session)
        
        # Count claims in Science (500)
        counts = claim_repo.count_by_dewey("5")
        print(f"✓ Claims in Science (500):")
        print(f"  - True: {counts['true']}")
        print(f"  - False: {counts['false']}")
        print(f"  - Total: {counts['total']}")
        
        # Count claims in Physics (530)
        physics_counts = claim_repo.count_by_dewey("53")
        print(f"\n✓ Claims in Physics (530):")
        print(f"  - True: {physics_counts['true']}")
        print(f"  - False: {physics_counts['false']}")
        print(f"  - Total: {physics_counts['total']}")


def test_unknown_fact_repository() -> None:
    """Test UnknownFactRepository methods."""
    print_section("12. UnknownFactRepository - Get by Session")
    
    with get_session() as session:
        # Get first session
        session_repo = SessionRepository(session)
        sessions = session_repo.get_all()
        first_session_id = str(sessions[0].session_id)
        
        # Get unknown facts for that session
        fact_repo = UnknownFactRepository(session)
        facts = fact_repo.get_by_session(first_session_id)
        print(f"✓ Found {len(facts)} unknown facts for session")
        for fact in facts:
            print(f"  - [{fact.category}] {fact.description}")
    
    print_section("13. UnknownFactRepository - Get by Dewey")
    
    with get_session() as session:
        fact_repo = UnknownFactRepository(session)
        
        # Get unknown facts in Science (500)
        science_facts = fact_repo.get_by_dewey("5")
        print(f"✓ Found {len(science_facts)} unknown facts in Science")
        for fact in science_facts:
            print(f"  - {fact.description}")
    
    print_section("14. UnknownFactRepository - Get All")
    
    with get_session() as session:
        fact_repo = UnknownFactRepository(session)
        
        all_facts = fact_repo.get_all()
        print(f"✓ Total unknown facts: {len(all_facts)}")
        for fact in all_facts:
            print(f"  - [{fact.category}] {fact.description}")


def test_session_deletion() -> None:
    """Test session deletion with cascade."""
    print_section("15. SessionRepository - Delete Session")
    
    with get_session() as session:
        repo = SessionRepository(session)
        
        # Get all sessions
        all_sessions = repo.get_all()
        print(f"✓ Total sessions before deletion: {len(all_sessions)}")
        
        # Delete the last session
        session_to_delete = all_sessions[-1]
        deleted = repo.delete(str(session_to_delete.session_id))
        print(f"✓ Deleted session: {deleted}")
        print(f"  - Subject: {session_to_delete.subject_title}")
        
        # Verify deletion
        remaining = repo.get_all()
        print(f"✓ Total sessions after deletion: {len(remaining)}")


def cleanup_test_database() -> None:
    """Clean up the test database."""
    print_section("16. Cleanup")
    
    test_db_path = Path("./data/test_feynlearn.db")
    if test_db_path.exists():
        test_db_path.unlink()
        print(f"✓ Removed test database: {test_db_path}")
    else:
        print(f"✓ Test database already removed")


def main() -> None:
    """Run all storage tests."""
    print("\n" + "=" * 70)
    print("  FeynLearn Storage Layer Test Suite")
    print("=" * 70)
    
    try:
        # Initialize database
        test_database_initialization()
        
        # Create sample data
        sessions = create_sample_data()
        
        # Test SessionRepository
        test_session_repository(sessions)
        
        # Test ClaimRepository
        test_claim_repository()
        
        # Test UnknownFactRepository
        test_unknown_fact_repository()
        
        # Test deletion
        test_session_deletion()
        
        # Cleanup
        cleanup_test_database()
        
        print_section("✓ All Tests Passed!")
        print("The storage layer is working correctly.\n")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()