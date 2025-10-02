# FeynLearn Backend

**Last Updated:** 2025-10-02T16:35:00Z

Backend implementation for the FeynLearn - Feynman Technique Learning System.

## Overview

This is the Python backend for FeynLearn, providing data models, storage, and API functionality for tracking learning progress using the Feynman Technique.

## Project Structure

```
backend/
├── feynlearn/              # Main package
│   ├── models/            # Data models (Pydantic & SQLAlchemy)
│   │   ├── schemas.py     # Pydantic validation models
│   │   ├── database.py    # SQLAlchemy database models
│   │   └── converters.py  # Model conversion utilities
│   ├── storage/           # Storage layer (to be implemented)
│   ├── import_engine/     # JSON import engine (to be implemented)
│   ├── knowledge/         # Knowledge tracking (to be implemented)
│   ├── llm/              # LLM integration (to be implemented)
│   ├── reports/          # Report generation (to be implemented)
│   ├── api/              # REST API (to be implemented)
│   └── cli/              # CLI interface (to be implemented)
├── tests/                # Test suite (to be added)
├── pyproject.toml        # Project configuration
├── requirements.txt      # Core dependencies
├── requirements-dev.txt  # Development dependencies
├── .env.example         # Environment configuration template
└── .gitignore           # Git ignore rules
```

## Installation

### Prerequisites

- Python 3.11 or higher
- pip or poetry for package management

### Setup

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install the package in development mode:
```bash
pip install -e .
```

Or install with development dependencies:
```bash
pip install -e ".[dev]"
```

3. Copy the environment template:
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Current Implementation Status

### ✅ Phase 1, Part 1 - Complete

The following components have been implemented:

#### 1. Project Structure
- Complete directory structure with all module placeholders
- Proper Python package organization with `__init__.py` files

#### 2. Dependencies
- [`pyproject.toml`](pyproject.toml:1) with all required dependencies
- [`requirements.txt`](requirements.txt:1) for core dependencies
- [`requirements-dev.txt`](requirements-dev.txt:1) for development tools

#### 3. Pydantic Models ([`schemas.py`](feynlearn/models/schemas.py:1))
- [`Claim`](feynlearn/models/schemas.py:18) - Knowledge claims with validation
- [`UnknownFact`](feynlearn/models/schemas.py:97) - Knowledge gaps
- [`LearningSession`](feynlearn/models/schemas.py:143) - Complete learning sessions
- [`SessionMetadata`](feynlearn/models/schemas.py:127) - Session metadata
- Full validation with field validators
- Comprehensive docstrings

#### 4. SQLAlchemy Models ([`database.py`](feynlearn/models/database.py:1))
- [`SessionDB`](feynlearn/models/database.py:29) - Sessions table
- [`ClaimDB`](feynlearn/models/database.py:73) - Claims table
- [`UnknownFactDB`](feynlearn/models/database.py:119) - Unknown facts table
- [`DeweyCategoryDB`](feynlearn/models/database.py:157) - Dewey categories cache
- Proper relationships and foreign keys
- Performance indexes

#### 5. Model Converters ([`converters.py`](feynlearn/models/converters.py:1))
- Bidirectional conversion between Pydantic and SQLAlchemy models
- [`claim_to_db()`](feynlearn/models/converters.py:13) / [`claim_from_db()`](feynlearn/models/converters.py:36)
- [`unknown_fact_to_db()`](feynlearn/models/converters.py:57) / [`unknown_fact_from_db()`](feynlearn/models/converters.py:78)
- [`session_to_db()`](feynlearn/models/converters.py:101) / [`session_from_db()`](feynlearn/models/converters.py:139)

#### 6. Configuration Files
- [`.env.example`](.env.example:1) - Environment configuration template
- [`.gitignore`](.gitignore:1) - Python-specific ignore rules

## Usage

### Starting the Application (Single Command)

FeynLearn now features a **single-server setup** that automatically builds the frontend and starts everything with one command:

```bash
# Start the complete application (backend + frontend)
feynlearn serve
```

This command will:
1. ✅ Check if the frontend is built, and build it automatically if needed
2. 🚀 Start the FastAPI backend server
3. 🌐 Serve the frontend from the same server
4. 🔗 Open your browser automatically to the application
5. 📊 Print a clickable link to the application

**Options:**
```bash
# Start with custom host and port
feynlearn serve --host 0.0.0.0 --port 8080

# Skip frontend build (if already built)
feynlearn serve --no-build

# Don't open browser automatically
feynlearn serve --no-browser

# Enable auto-reload for development
feynlearn serve --reload
```

The application will be available at:
- **Full Application**: `http://localhost:8000/`
- API endpoints: `http://localhost:8000/api/`
- Interactive docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

**Stop the server:** Press `Ctrl+C`

### API Endpoints

The REST API provides the following endpoint groups:

#### Sessions (`/api/sessions`)
- `GET /api/sessions` - List all sessions with filters
- `GET /api/sessions/{session_id}` - Get specific session
- `GET /api/sessions/count` - Get session count
- `DELETE /api/sessions/{session_id}` - Delete a session

#### Visualization (`/api/visualization`)
- `GET /api/visualization/tree` - Get knowledge tree
- `GET /api/visualization/stats` - Get overall statistics
- `GET /api/visualization/timeline` - Get timeline data
- `GET /api/visualization/dewey/{code}` - Get Dewey category stats

#### Analysis (`/api/analysis`)
- `GET /api/analysis/progress/{dewey}` - Get learning progress
- `GET /api/analysis/regressions` - Get detected regressions
- `GET /api/analysis/overconfident` - Get overconfident errors
- `GET /api/analysis/persistent-errors` - Get persistent errors
- `POST /api/analysis/compare` - Compare multiple sessions

#### Claims (`/api/claims`)
- `GET /api/claims` - List claims with filters
- `GET /api/claims/{claim_id}` - Get specific claim
- `GET /api/claims/false` - Get all false claims

#### Dewey Classification (`/api/dewey`)
- `GET /api/dewey/categories` - Get all categories
- `GET /api/dewey/{code}` - Get specific category
- `GET /api/dewey/{code}/hierarchy` - Get hierarchy path
- `GET /api/dewey/{code}/children` - Get child categories
- `GET /api/dewey/search?q={query}` - Search categories

#### Prompts (`/api/prompts`) 🆕
- `GET /api/prompts/feynman` - Get standard Feynman technique prompt
- `GET /api/prompts/exploration` - Get exploration prompt for new topics
- `GET /api/prompts/expansion/{dewey}` - Get expansion prompt for a domain
- `POST /api/prompts/socratic` - Get Socratic questioning prompt for false claims
- `GET /api/prompts/research/{dewey}` - Get research prompt for knowledge gaps

#### Search (`/api/search`) 🆕
- `GET /api/search/claims?q={query}` - Search claims by text
- `GET /api/search/stats?q={query}` - Get statistics for search results

### Importing Models

```python
from feynlearn.models import (
    Claim,
    UnknownFact,
    LearningSession,
    SessionMetadata,
    ClaimDB,
    UnknownFactDB,
    SessionDB,
    session_to_db,
    session_from_db,
)
```

### Creating a Learning Session

```python
from datetime import datetime
from uuid import uuid4

# Create a claim
claim = Claim(
    claim_id=uuid4(),
    text="Newton's first law states that objects in motion stay in motion",
    is_true=True,
    confidence="high"
)

# Create a session
session = LearningSession(
    session_id=uuid4(),
    timestamp=datetime.now(),
    dewey_decimal="531.1",
    subject_title="Physics - Classical Mechanics",
    subject_hierarchy=["500 Science", "530 Physics", "531 Mechanics"],
    claims=[claim],
    metadata=SessionMetadata(
        duration_minutes=45,
        llm_model="claude-3-5-sonnet",
        session_type="explanation"
    )
)

# Convert to database model
session_db = session_to_db(session)
```

## Testing

Run the model tests:
```bash
python test_models.py
```

Run the storage tests:
```bash
python test_storage.py
```

Run the knowledge tracking tests:
```bash
python test_knowledge.py
```

Run the API tests:
```bash
python test_api.py
```

For full test suite:
```bash
pytest
```

## Development

### Code Quality Tools

The project uses the following tools (configured in [`pyproject.toml`](pyproject.toml:1)):

- **black**: Code formatting
- **ruff**: Linting
- **mypy**: Type checking
- **pytest**: Testing

Run code quality checks:
```bash
# Format code
black feynlearn/

# Lint code
ruff check feynlearn/

# Type check
mypy feynlearn/
```

## Features

### 🎯 Prompt Generation System

FeynLearn includes a comprehensive prompt generation system that creates ready-to-use prompts for various learning scenarios:

1. **Feynman Technique Prompt** - Start a new learning session
2. **Exploration Prompt** - Discover completely new topics
3. **Expansion Prompt** - Deepen understanding in a specific domain
4. **Socratic Prompt** - Correct misconceptions through guided questioning
5. **Research Prompt** - Fill knowledge gaps systematically

All prompts are:
- ✅ Complete and self-contained
- ✅ Include clear instructions for the LLM
- ✅ Incorporate relevant user data (claims, gaps, etc.)
- ✅ Specify expected output format (JSON schema when applicable)
- ✅ Optimized for the specific learning goal

### 🔍 Search Functionality

Search through your knowledge claims with:
- **Text Search** - Find claims by content (case-insensitive)
- **Statistics** - Get accuracy rates and domain breakdowns
- **Filtering** - Focus on true/false claims
- **Integration** - Generate prompts directly from search results

### 🚀 Single-Server Architecture

- **One Command Startup** - `feynlearn serve` starts everything
- **Automatic Frontend Build** - Builds frontend if needed
- **Unified Serving** - Backend and frontend from one server
- **Browser Auto-Open** - Launches your browser automatically
- **Clean Shutdown** - Graceful handling of Ctrl+C

## Implementation Status

### ✅ Completed (Phase 1, 2 & 3)

1. **Data Models** - Pydantic and SQLAlchemy models
2. **Storage Layer** - Database connection and repository classes
3. **Import Engine** - JSON validation and import functionality
4. **CLI Interface** - Command-line tools with single-server startup
5. **Knowledge Tracking** - Analysis and progress tracking with Dewey classification
6. **REST API** - FastAPI server with comprehensive endpoints
7. **Prompt Generation** - Complete prompt system for all learning scenarios
8. **Search System** - Full-text search with statistics
9. **Visualization** - Web UI with D3.js knowledge cloud

### 📋 Planned

10. **LLM Integration** - OpenAI and Anthropic API clients (Phase 4)
11. **Report Generation** - Learning reports and exports (Phase 5)

See [`ARCHITECTURE.md`](../ARCHITECTURE.md:1) and [`docs/DEVELOPMENT_PLAN.md`](../docs/DEVELOPMENT_PLAN.md:1) for complete details.

## License

MIT

## Contributing

This project follows PEP 8 style guidelines and uses type hints throughout. All code should be well-documented with docstrings.