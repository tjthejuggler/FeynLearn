#!/usr/bin/env python3
"""Quick test to verify models work correctly."""

from datetime import datetime
from uuid import uuid4

from feynlearn.models import (
    Claim,
    LearningSession,
    SessionMetadata,
    UnknownFact,
    session_to_db,
    session_from_db,
)


def test_models():
    """Test that models can be instantiated and converted."""
    print("Testing FeynLearn models...")
    
    # Create a test claim
    claim = Claim(
        claim_id=uuid4(),
        text="Test claim",
        is_true=True,
        confidence="high"
    )
    print("✓ Claim model created")
    
    # Create a test unknown fact
    unknown_fact = UnknownFact(
        fact_id=uuid4(),
        description="Test unknown fact",
        category="gap",
        related_claims=[claim.claim_id]
    )
    print("✓ UnknownFact model created")
    
    # Create a test session
    session = LearningSession(
        session_id=uuid4(),
        timestamp=datetime.now(),
        dewey_decimal="500.1",
        subject_title="Test Subject",
        subject_hierarchy=["500 Science"],
        claims=[claim],
        unknown_facts=[unknown_fact],
        metadata=SessionMetadata(session_type="explanation")
    )
    print("✓ LearningSession model created")
    
    # Test conversion to database model
    session_db = session_to_db(session)
    print("✓ Converted to database model")
    
    # Test conversion back to Pydantic model
    session_back = session_from_db(session_db)
    print("✓ Converted back to Pydantic model")
    
    # Verify data integrity
    assert str(session.session_id) == str(session_back.session_id)
    assert session.subject_title == session_back.subject_title
    assert len(session.claims) == len(session_back.claims)
    assert len(session.unknown_facts) == len(session_back.unknown_facts)
    print("✓ Data integrity verified")
    
    print("\n✅ All tests passed!")
    print(f"   Session ID: {session.session_id}")
    print(f"   Claims: {len(session.claims)}")
    print(f"   Unknown Facts: {len(session.unknown_facts)}")


if __name__ == "__main__":
    test_models()