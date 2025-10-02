#!/usr/bin/env python3
"""
Comprehensive test script for the knowledge tracking system.

Tests all components of the knowledge tracking engine including:
- Dewey Decimal Classification
- Knowledge state calculation
- Statistics generation
- Knowledge tree building
- Timeline data
- Session comparison
- Claim analysis
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from feynlearn.knowledge import (
    ClaimAnalyzer,
    DeweyClassifier,
    KnowledgeState,
    KnowledgeTracker,
    StateColors,
    get_state_description,
    get_state_priority,
)
from feynlearn.models import Claim, LearningSession, SessionMetadata, UnknownFact
from feynlearn.storage import DatabaseManager
from feynlearn.storage.repositories import (
    ClaimRepository,
    SessionRepository,
    UnknownFactRepository,
)


def print_section(title: str):
    """Print a section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print(f"{'=' * 70}\n")


def test_dewey_classifier():
    """Test Dewey Decimal Classification functionality."""
    print_section("Testing Dewey Classifier")
    
    classifier = DeweyClassifier()
    
    # Test validation
    print("1. Testing code validation:")
    test_codes = ["500", "530", "531.5", "999", "abc", ""]
    for code in test_codes:
        is_valid = classifier.validate_code(code)
        print(f"   {code:10s} -> {'✓ Valid' if is_valid else '✗ Invalid'}")
    
    # Test category retrieval
    print("\n2. Testing category retrieval:")
    category = classifier.get_category("530")
    if category:
        print(f"   530: {category['title']} (Level {category['level']})")
    
    # Test hierarchy
    print("\n3. Testing hierarchy retrieval:")
    hierarchy = classifier.get_hierarchy("531")
    for cat in hierarchy:
        indent = "  " * (cat['level'] - 1)
        print(f"   {indent}{cat['code']}: {cat['title']}")
    
    # Test children
    print("\n4. Testing children retrieval:")
    children = classifier.get_children("530")
    print(f"   Found {len(children)} children of 530 (Physics):")
    for child in children[:5]:  # Show first 5
        print(f"     - {child['code']}: {child['title']}")
    
    # Test parent
    print("\n5. Testing parent retrieval:")
    parent = classifier.get_parent("531")
    if parent:
        print(f"   Parent of 531: {parent['code']} - {parent['title']}")
    
    # Test search
    print("\n6. Testing category search:")
    results = classifier.search_categories("physics")
    print(f"   Found {len(results)} categories matching 'physics':")
    for result in results[:3]:  # Show first 3
        print(f"     - {result['code']}: {result['title']}")
    
    # Test top-level categories
    print("\n7. Testing top-level categories:")
    top_level = classifier.get_top_level_categories()
    print(f"   Found {len(top_level)} top-level categories")
    for cat in top_level:
        print(f"     - {cat['code']}: {cat['title']}")
    
    print("\n✓ Dewey Classifier tests completed")


def test_knowledge_states():
    """Test knowledge state enums and utilities."""
    print_section("Testing Knowledge States")
    
    print("1. Testing all knowledge states:")
    for state in KnowledgeState:
        color = StateColors.get_color(state)
        description = get_state_description(state)
        priority = get_state_priority(state)
        print(f"   {state.value:15s} | Color: {color} | Priority: {priority}")
        print(f"   {'':15s}   {description}")
    
    print("\n2. Testing color mappings:")
    all_colors = StateColors.get_all_colors()
    for state_name, color in all_colors.items():
        print(f"   {state_name:15s} -> {color}")
    
    print("\n✓ Knowledge States tests completed")


def create_test_sessions(session_repo: SessionRepository):
    """Create test sessions for knowledge tracking tests."""
    print_section("Creating Test Sessions")
    
    sessions = []
    base_time = datetime.now() - timedelta(days=30)
    
    # Session 1: Physics - mostly correct
    session1 = LearningSession(
        session_id=uuid4(),
        timestamp=base_time,
        dewey_decimal="530",
        subject_title="Classical Mechanics",
        subject_hierarchy=["500 Science", "530 Physics"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="Newton's first law states that an object at rest stays at rest",
                is_true=True,
                confidence="high"
            ),
            Claim(
                claim_id=uuid4(),
                text="Force equals mass times acceleration",
                is_true=True,
                confidence="high"
            ),
            Claim(
                claim_id=uuid4(),
                text="Momentum is conserved in all collisions",
                is_true=False,
                confidence="medium",
                error_type="factual",
                correction="Momentum is conserved in elastic collisions, not all collisions"
            ),
        ],
        unknown_facts=[],
        metadata=SessionMetadata(session_type="explanation")
    )
    
    # Session 2: Physics - improving
    session2 = LearningSession(
        session_id=uuid4(),
        timestamp=base_time + timedelta(days=7),
        dewey_decimal="530",
        subject_title="Classical Mechanics",
        subject_hierarchy=["500 Science", "530 Physics"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="Momentum is conserved in elastic collisions",
                is_true=True,
                confidence="high"
            ),
            Claim(
                claim_id=uuid4(),
                text="Energy is always conserved",
                is_true=True,
                confidence="high"
            ),
        ],
        unknown_facts=[],
        metadata=SessionMetadata(session_type="explanation")
    )
    
    # Session 3: Mathematics - confused
    session3 = LearningSession(
        session_id=uuid4(),
        timestamp=base_time + timedelta(days=14),
        dewey_decimal="512",
        subject_title="Algebra",
        subject_hierarchy=["500 Science", "510 Mathematics", "512 Algebra"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="The quadratic formula is x = -b ± sqrt(b² - 4ac) / 2a",
                is_true=True,
                confidence="medium"
            ),
            Claim(
                claim_id=uuid4(),
                text="A polynomial of degree n has exactly n roots",
                is_true=False,
                confidence="high",
                error_type="factual",
                correction="A polynomial of degree n has at most n roots (counting multiplicity)"
            ),
            Claim(
                claim_id=uuid4(),
                text="All quadratic equations have two distinct real roots",
                is_true=False,
                confidence="high",
                error_type="factual",
                correction="Quadratic equations can have 0, 1, or 2 real roots"
            ),
        ],
        unknown_facts=[],
        metadata=SessionMetadata(session_type="explanation")
    )
    
    # Session 4: Biology - unknown territory
    session4 = LearningSession(
        session_id=uuid4(),
        timestamp=base_time + timedelta(days=21),
        dewey_decimal="570",
        subject_title="Cell Biology",
        subject_hierarchy=["500 Science", "570 Life sciences"],
        claims=[
            Claim(
                claim_id=uuid4(),
                text="Cells have a nucleus",
                is_true=False,
                confidence="low",
                error_type="factual",
                correction="Only eukaryotic cells have a nucleus, prokaryotic cells do not"
            ),
        ],
        unknown_facts=[
            UnknownFact(
                fact_id=uuid4(),
                description="What is the difference between prokaryotic and eukaryotic cells?",
                category="question"
            ),
            UnknownFact(
                fact_id=uuid4(),
                description="What organelles are found in cells?",
                category="question"
            ),
            UnknownFact(
                fact_id=uuid4(),
                description="How do cells reproduce?",
                category="question"
            ),
        ],
        metadata=SessionMetadata(session_type="explanation")
    )
    
    sessions = [session1, session2, session3, session4]
    
    # Save sessions
    for session in sessions:
        session_repo.create(session)
        print(f"   Created session: {session.subject_title} ({session.dewey_decimal})")
    
    print(f"\n✓ Created {len(sessions)} test sessions")
    return sessions


def test_knowledge_tracker(
    session_repo: SessionRepository,
    claim_repo: ClaimRepository,
    unknown_fact_repo: UnknownFactRepository
):
    """Test knowledge tracking functionality."""
    print_section("Testing Knowledge Tracker")
    
    tracker = KnowledgeTracker(session_repo, claim_repo, unknown_fact_repo)
    
    # Test Dewey stats calculation
    print("1. Testing Dewey statistics calculation:")
    dewey_codes = ["530", "512", "570"]
    for dewey in dewey_codes:
        stats = tracker.calculate_dewey_stats(dewey)
        print(f"\n   {dewey} Statistics:")
        print(f"     Total claims: {stats['total_claims']}")
        print(f"     True claims: {stats['true_claims']}")
        print(f"     False claims: {stats['false_claims']}")
        print(f"     Accuracy: {stats['accuracy']}%")
        print(f"     Unknown facts: {stats['unknown_facts']}")
        print(f"     Knowledge state: {stats['knowledge_state'].value}")
        print(f"     Sessions: {stats['sessions_count']}")
    
    # Test knowledge state determination
    print("\n2. Testing knowledge state determination:")
    for dewey in dewey_codes:
        state = tracker.get_knowledge_state(dewey)
        print(f"   {dewey}: {state.value}")
    
    # Test all Dewey stats
    print("\n3. Testing all Dewey stats:")
    all_stats = tracker.get_all_dewey_stats()
    print(f"   Found statistics for {len(all_stats)} Dewey categories")
    for dewey, stats in all_stats.items():
        print(f"     {dewey}: {stats['total_claims']} claims, "
              f"{stats['accuracy']}% accuracy, "
              f"state: {stats['knowledge_state'].value}")
    
    # Test knowledge tree
    print("\n4. Testing knowledge tree building:")
    tree = tracker.get_knowledge_tree()
    print(f"   Built knowledge tree with {len(tree)} top-level categories")
    for code, node in list(tree.items())[:3]:  # Show first 3
        print(f"     {code}: {node['title']}")
        if node['children']:
            print(f"       Children: {len(node['children'])}")
    
    # Test timeline data
    print("\n5. Testing timeline data:")
    start = datetime.now() - timedelta(days=35)
    end = datetime.now()
    timeline = tracker.get_timeline_data(start, end, group_by="week")
    print(f"   Generated timeline with {len(timeline)} periods")
    for period in timeline:
        print(f"     {period['period_start'].strftime('%Y-%m-%d')}: "
              f"{period['sessions_count']} sessions, "
              f"{period['accuracy']}% accuracy")
    
    # Test session comparison
    print("\n6. Testing session comparison:")
    all_sessions = session_repo.get_all()
    if len(all_sessions) >= 2:
        session_ids = [str(s.session_id) for s in all_sessions[:2]]
        comparison = tracker.compare_sessions(session_ids)
        print(f"   Learning progress: {len(comparison['learning_progress'])} items")
        print(f"   Regressions: {len(comparison['regressions'])} items")
        print(f"   Persistent errors: {len(comparison['persistent_errors'])} items")
        print(f"   New knowledge: {len(comparison['new_knowledge'])} items")
    
    print("\n✓ Knowledge Tracker tests completed")


def test_claim_analyzer(
    session_repo: SessionRepository,
    claim_repo: ClaimRepository
):
    """Test claim analysis functionality."""
    print_section("Testing Claim Analyzer")
    
    analyzer = ClaimAnalyzer(session_repo, claim_repo)
    
    # Test similar claims
    print("1. Testing similar claim detection:")
    test_text = "Newton's first law"
    similar = analyzer.find_similar_claims(test_text, threshold=0.3)
    print(f"   Found {len(similar)} claims similar to '{test_text}'")
    for claim in similar[:3]:  # Show first 3
        print(f"     - {claim.text[:60]}...")
    
    # Test learning progress detection
    print("\n2. Testing learning progress detection:")
    dewey_codes = ["530", "512"]
    for dewey in dewey_codes:
        progress = analyzer.detect_learning_progress(dewey)
        print(f"\n   {dewey} Progress:")
        print(f"     Trend: {progress['trend']}")
        print(f"     Recent accuracy: {progress['recent_accuracy']}%")
        print(f"     Overall accuracy: {progress['overall_accuracy']}%")
        print(f"     Improvement rate: {progress['improvement_rate']}% per session")
    
    # Test regression detection
    print("\n3. Testing regression detection:")
    for dewey in dewey_codes:
        regressions = analyzer.detect_regressions(dewey)
        print(f"   {dewey}: Found {len(regressions)} regressions")
        for reg in regressions[:2]:  # Show first 2
            print(f"     - {reg['claim_text'][:50]}...")
    
    # Test overconfident errors
    print("\n4. Testing overconfident error detection:")
    overconfident = analyzer.get_overconfident_errors()
    print(f"   Found {len(overconfident)} overconfident errors")
    for error in overconfident[:3]:  # Show first 3
        print(f"     - {error['claim'].text[:50]}... ({error['dewey']})")
    
    # Test persistent errors
    print("\n5. Testing persistent error detection:")
    persistent = analyzer.get_persistent_errors(min_occurrences=1)
    print(f"   Found {len(persistent)} persistent errors")
    for error in persistent[:3]:  # Show first 3
        print(f"     - {error['claim_text'][:50]}... "
              f"({error['occurrences']} occurrences)")
    
    # Test overall statistics
    print("\n6. Testing overall claim statistics:")
    stats = analyzer.get_claim_statistics()
    print(f"   Total claims: {stats['total_claims']}")
    print(f"   True claims: {stats['true_claims']}")
    print(f"   False claims: {stats['false_claims']}")
    print(f"   Overall accuracy: {stats['overall_accuracy']}%")
    print(f"   By confidence: {stats['by_confidence']}")
    print(f"   By error type: {stats['by_error_type']}")
    
    print("\n✓ Claim Analyzer tests completed")


def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("  FEYNLEARN KNOWLEDGE TRACKING SYSTEM - COMPREHENSIVE TEST")
    print("=" * 70)
    
    # Test Dewey Classifier (no database needed)
    test_dewey_classifier()
    
    # Test Knowledge States (no database needed)
    test_knowledge_states()
    
    # Initialize database for remaining tests
    print_section("Initializing Test Database")
    db_manager = DatabaseManager("sqlite:///:memory:")  # Use in-memory database
    db_manager.init_database()
    print("✓ Test database initialized")
    
    # Create repositories
    with db_manager.get_session() as db_session:
        session_repo = SessionRepository(db_session)
        claim_repo = ClaimRepository(db_session)
        unknown_fact_repo = UnknownFactRepository(db_session)
        
        # Create test data
        test_sessions = create_test_sessions(session_repo)
        db_session.commit()
        
        # Test Knowledge Tracker
        test_knowledge_tracker(session_repo, claim_repo, unknown_fact_repo)
        
        # Test Claim Analyzer
        test_claim_analyzer(session_repo, claim_repo)
    
    # Final summary
    print_section("Test Summary")
    print("✓ All knowledge tracking tests completed successfully!")
    print("\nComponents tested:")
    print("  ✓ Dewey Decimal Classification")
    print("  ✓ Knowledge States and Colors")
    print("  ✓ Knowledge Tracker")
    print("  ✓ Claim Analyzer")
    print("  ✓ Statistics Generation")
    print("  ✓ Knowledge Tree Building")
    print("  ✓ Timeline Data")
    print("  ✓ Session Comparison")
    print("  ✓ Pattern Detection")
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)