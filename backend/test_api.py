"""
API endpoint tests for FeynLearn.

Tests all API endpoints to ensure they work correctly.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi.testclient import TestClient

from feynlearn.api.main import app
from feynlearn.storage import init_database

# Initialize test client
client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "FeynLearn API"


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_list_sessions():
    """Test listing sessions."""
    response = client.get("/api/sessions")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total" in data
    assert "limit" in data
    assert "offset" in data
    assert isinstance(data["data"], list)


def test_list_sessions_with_filters():
    """Test listing sessions with filters."""
    # Test with limit
    response = client.get("/api/sessions?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert data["limit"] == 5
    
    # Test with offset
    response = client.get("/api/sessions?offset=10")
    assert response.status_code == 200
    data = response.json()
    assert data["offset"] == 10


def test_session_count():
    """Test session count endpoint."""
    response = client.get("/api/sessions/count")
    assert response.status_code == 200
    data = response.json()
    assert "count" in data
    assert isinstance(data["count"], int)


def test_get_session_not_found():
    """Test getting a non-existent session."""
    fake_uuid = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/sessions/{fake_uuid}")
    assert response.status_code == 404


def test_visualization_stats():
    """Test overall statistics endpoint."""
    response = client.get("/api/visualization/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_sessions" in data
    assert "total_claims" in data
    assert "accuracy_rate" in data


def test_visualization_tree():
    """Test knowledge tree endpoint."""
    response = client.get("/api/visualization/tree")
    assert response.status_code == 200
    data = response.json()
    assert "nodes" in data
    assert "root_categories" in data
    assert isinstance(data["nodes"], list)
    assert isinstance(data["root_categories"], list)


def test_visualization_timeline():
    """Test timeline endpoint."""
    response = client.get("/api/visualization/timeline")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "date_range" in data
    assert isinstance(data["data"], list)


def test_list_claims():
    """Test listing claims."""
    response = client.get("/api/claims")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total" in data
    assert isinstance(data["data"], list)


def test_list_claims_with_filters():
    """Test listing claims with filters."""
    # Test with is_true filter
    response = client.get("/api/claims?is_true=true")
    assert response.status_code == 200
    
    # Test with confidence filter
    response = client.get("/api/claims?confidence=high")
    assert response.status_code == 200
    
    # Test with error_type filter
    response = client.get("/api/claims?error_type=factual")
    assert response.status_code == 200


def test_list_false_claims():
    """Test listing false claims."""
    response = client.get("/api/claims/false")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)


def test_get_claim_not_found():
    """Test getting a non-existent claim."""
    fake_uuid = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/claims/{fake_uuid}")
    assert response.status_code == 404


def test_analysis_overconfident():
    """Test overconfident errors endpoint."""
    response = client.get("/api/analysis/overconfident")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_analysis_persistent_errors():
    """Test persistent errors endpoint."""
    response = client.get("/api/analysis/persistent-errors")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_analysis_regressions():
    """Test regressions endpoint."""
    response = client.get("/api/analysis/regressions")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_compare_sessions_invalid():
    """Test session comparison with invalid input."""
    # Test with less than 2 sessions
    response = client.post(
        "/api/analysis/compare",
        json={"session_ids": ["00000000-0000-0000-0000-000000000000"]}
    )
    assert response.status_code == 400


def test_dewey_categories():
    """Test getting all Dewey categories."""
    response = client.get("/api/dewey/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_dewey_categories_by_level():
    """Test getting Dewey categories by level."""
    response = client.get("/api/dewey/categories?level=0")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_dewey_category():
    """Test getting a specific Dewey category."""
    # Test with a valid category (500 - Science)
    response = client.get("/api/dewey/500")
    assert response.status_code == 200
    data = response.json()
    assert "code" in data
    assert "title" in data
    assert "level" in data


def test_dewey_category_not_found():
    """Test getting a non-existent Dewey category."""
    response = client.get("/api/dewey/999")
    assert response.status_code == 404


def test_dewey_hierarchy():
    """Test getting Dewey hierarchy."""
    response = client.get("/api/dewey/500/hierarchy")
    assert response.status_code == 200
    data = response.json()
    assert "code" in data
    assert "hierarchy" in data
    assert isinstance(data["hierarchy"], list)


def test_dewey_children():
    """Test getting Dewey children."""
    response = client.get("/api/dewey/500/children")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_dewey_search():
    """Test searching Dewey categories."""
    response = client.get("/api/dewey/search?q=science")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert "total" in data
    assert isinstance(data["categories"], list)


def test_dewey_search_no_query():
    """Test searching without query parameter."""
    response = client.get("/api/dewey/search")
    assert response.status_code == 422  # Validation error


def run_all_tests():
    """Run all tests and report results."""
    print("=" * 70)
    print("FeynLearn API Test Suite")
    print("=" * 70)
    print()
    
    # Initialize database
    print("Initializing database...")
    try:
        init_database()
        print("✓ Database initialized")
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return
    
    print()
    
    # Get all test functions
    test_functions = [
        (name, obj) for name, obj in globals().items()
        if name.startswith('test_') and callable(obj)
    ]
    
    passed = 0
    failed = 0
    errors = []
    
    for test_name, test_func in test_functions:
        try:
            test_func()
            print(f"✓ {test_name}")
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_name}: {e}")
            failed += 1
            errors.append((test_name, str(e)))
        except Exception as e:
            print(f"✗ {test_name}: Unexpected error: {e}")
            failed += 1
            errors.append((test_name, f"Unexpected error: {e}"))
    
    # Print summary
    print()
    print("=" * 70)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 70)
    
    if errors:
        print()
        print("Failed Tests:")
        for test_name, error in errors:
            print(f"  • {test_name}: {error}")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)