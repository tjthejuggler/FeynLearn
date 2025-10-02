#!/usr/bin/env python3
"""
Integration test for the import engine and CLI.

Tests JSON validation, session import, duplicate detection, and CLI commands.
"""

import json
import os
import tempfile
from pathlib import Path
from uuid import uuid4

from click.testing import CliRunner

from feynlearn.cli.main import cli
from feynlearn.import_engine import (
    SessionImporter,
    ValidationError,
    DuplicateSessionError,
    validate_dewey_code,
)
from feynlearn.storage import get_session, init_database, SessionRepository


def setup_test_db():
    """Initialize a test database."""
    # Use a test database file
    os.environ['DATABASE_URL'] = 'sqlite:///test_feynlearn.db'
    init_database()
    print("✓ Test database initialized")


def cleanup_test_db():
    """Clean up test database."""
    db_path = Path('test_feynlearn.db')
    if db_path.exists():
        db_path.unlink()
        print("✓ Test database cleaned up")


def test_dewey_validation():
    """Test Dewey code validation."""
    print("\n=== Testing Dewey Code Validation ===")
    
    # Valid codes
    assert validate_dewey_code("500") == True
    assert validate_dewey_code("531.1") == True
    assert validate_dewey_code("571.6") == True
    print("✓ Valid Dewey codes accepted")
    
    # Invalid codes
    assert validate_dewey_code("50") == False
    assert validate_dewey_code("5000") == False
    assert validate_dewey_code("abc") == False
    assert validate_dewey_code("") == False
    print("✓ Invalid Dewey codes rejected")


def test_json_validation():
    """Test JSON file validation."""
    print("\n=== Testing JSON Validation ===")
    
    importer = SessionImporter()
    
    # Test valid JSON files
    physics_path = Path("examples/physics_session.json")
    biology_path = Path("examples/biology_session.json")
    
    try:
        importer.validate_only(physics_path)
        print(f"✓ Physics session validated: {physics_path}")
    except ValidationError as e:
        print(f"✗ Physics validation failed: {e}")
        raise
    
    try:
        importer.validate_only(biology_path)
        print(f"✓ Biology session validated: {biology_path}")
    except ValidationError as e:
        print(f"✗ Biology validation failed: {e}")
        raise
    
    # Test invalid JSON
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write("{ invalid json }")
        invalid_path = Path(f.name)
    
    try:
        importer.validate_only(invalid_path)
        print("✗ Invalid JSON should have been rejected")
        raise AssertionError("Invalid JSON was not rejected")
    except ValidationError:
        print("✓ Invalid JSON rejected")
    finally:
        invalid_path.unlink()


def test_session_import():
    """Test importing sessions."""
    print("\n=== Testing Session Import ===")
    
    importer = SessionImporter()
    
    # Import physics session
    physics_path = Path("examples/physics_session.json")
    session_id = importer.import_session(physics_path)
    print(f"✓ Physics session imported: {session_id}")
    
    # Verify it's in the database
    with get_session() as db_session:
        repo = SessionRepository(db_session)
        session = repo.get_by_id(session_id)
        
        assert session is not None, "Session not found in database"
        assert session.subject_title == "Classical Mechanics - Newton's Laws"
        assert session.dewey_decimal == "531.1"
        assert len(session.claims) == 5
        assert len(session.unknown_facts) == 3
        print(f"✓ Session verified in database")
        print(f"  - Title: {session.subject_title}")
        print(f"  - Claims: {len(session.claims)}")
        print(f"  - Unknown Facts: {len(session.unknown_facts)}")


def test_duplicate_detection():
    """Test duplicate session detection."""
    print("\n=== Testing Duplicate Detection ===")
    
    importer = SessionImporter()
    physics_path = Path("examples/physics_session.json")
    
    # Try to import the same session again (should fail)
    try:
        importer.import_session(physics_path, skip_duplicates=False)
        print("✗ Duplicate should have been rejected")
        raise AssertionError("Duplicate was not rejected")
    except DuplicateSessionError:
        print("✓ Duplicate session rejected")
    
    # Try with skip_duplicates=True (should succeed silently)
    session_id = importer.import_session(physics_path, skip_duplicates=True)
    print(f"✓ Duplicate session skipped: {session_id}")


def test_directory_import():
    """Test importing from a directory."""
    print("\n=== Testing Directory Import ===")
    
    importer = SessionImporter()
    examples_dir = Path("examples")
    
    # Import biology session (physics already imported)
    imported_ids = importer.import_directory(examples_dir, skip_duplicates=True)
    print(f"✓ Directory import completed: {len(imported_ids)} new sessions")
    
    # Verify both sessions are in database
    with get_session() as db_session:
        repo = SessionRepository(db_session)
        sessions = repo.get_all()
        
        assert len(sessions) >= 2, f"Expected at least 2 sessions, found {len(sessions)}"
        print(f"✓ Total sessions in database: {len(sessions)}")


def test_cli_commands():
    """Test CLI commands using Click's test runner."""
    print("\n=== Testing CLI Commands ===")
    
    runner = CliRunner()
    
    # Test list_sessions command
    result = runner.invoke(cli, ['list-sessions', '--limit', '5'])
    assert result.exit_code == 0, f"list-sessions failed: {result.output}"
    print("✓ list-sessions command works")
    
    # Test show_session command
    with get_session() as db_session:
        repo = SessionRepository(db_session)
        sessions = repo.get_all(limit=1)
        if sessions:
            session_id = str(sessions[0].session_id)
            result = runner.invoke(cli, ['show-session', session_id])
            assert result.exit_code == 0, f"show-session failed: {result.output}"
            print(f"✓ show-session command works for {session_id}")
    
    # Test list with Dewey filter
    result = runner.invoke(cli, ['list-sessions', '--dewey', '531'])
    assert result.exit_code == 0, f"list-sessions with dewey filter failed: {result.output}"
    print("✓ list-sessions with Dewey filter works")


def test_data_integrity():
    """Test that imported data maintains integrity."""
    print("\n=== Testing Data Integrity ===")
    
    with get_session() as db_session:
        repo = SessionRepository(db_session)
        
        # Get physics session
        sessions = repo.get_by_dewey("531", exact=False)
        assert len(sessions) > 0, "Physics session not found"
        
        physics_session = sessions[0]
        
        # Verify claims
        true_claims = [c for c in physics_session.claims if c.is_true]
        false_claims = [c for c in physics_session.claims if not c.is_true]
        
        print(f"✓ Claims integrity verified:")
        print(f"  - True claims: {len(true_claims)}")
        print(f"  - False claims: {len(false_claims)}")
        
        # Verify false claims have error types
        for claim in false_claims:
            assert claim.error_type in ['factual', 'logical'], \
                f"False claim missing error_type: {claim.text}"
        print(f"✓ All false claims have error types")
        
        # Verify unknown facts
        assert len(physics_session.unknown_facts) > 0, "No unknown facts found"
        print(f"✓ Unknown facts present: {len(physics_session.unknown_facts)}")


def run_all_tests():
    """Run all integration tests."""
    print("=" * 70)
    print("FeynLearn Import Engine Integration Tests")
    print("=" * 70)
    
    try:
        # Setup
        setup_test_db()
        
        # Run tests
        test_dewey_validation()
        test_json_validation()
        test_session_import()
        test_duplicate_detection()
        test_directory_import()
        test_cli_commands()
        test_data_integrity()
        
        # Summary
        print("\n" + "=" * 70)
        print("✓ ALL TESTS PASSED")
        print("=" * 70)
        
    except Exception as e:
        print("\n" + "=" * 70)
        print(f"✗ TEST FAILED: {e}")
        print("=" * 70)
        raise
    
    finally:
        # Cleanup
        cleanup_test_db()


if __name__ == '__main__':
    run_all_tests()