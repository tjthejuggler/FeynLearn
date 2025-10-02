# FeynLearn - Feynman Learning System Architecture

**Last Updated:** 2025-10-02T14:16:43Z

## Overview

FeynLearn is a knowledge tracking and learning system based on the Feynman Technique. It allows users to track their learning progress by importing conversation summaries, visualizing knowledge gaps, and generating targeted learning materials.

## System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI[CLI Interface]
        WebUI[Web Visualization UI]
    end
    
    subgraph "Application Layer"
        API[REST API Server]
        ImportEngine[JSON Import Engine]
        ReportGen[Report Generator]
        PromptGen[Prompt Generator]
    end
    
    subgraph "Core Logic Layer"
        DataModels[Data Models]
        KnowledgeTracker[Knowledge Tracking Engine]
        ClaimAnalyzer[Claim Comparison Analyzer]
        DeweySystem[Dewey Decimal Classifier]
    end
    
    subgraph "Integration Layer"
        LLMIntegration[LLM Integration Module]
        OpenAIClient[OpenAI Client]
        AnthropicClient[Anthropic Client]
    end
    
    subgraph "Data Layer"
        Storage[Storage Manager]
        SessionDB[(Session Database)]
        ClaimDB[(Claim Database)]
        ConfigStore[(Configuration)]
    end
    
    CLI --> API
    WebUI --> API
    API --> ImportEngine
    API --> ReportGen
    API --> PromptGen
    ImportEngine --> DataModels
    ReportGen --> KnowledgeTracker
    PromptGen --> KnowledgeTracker
    DataModels --> Storage
    KnowledgeTracker --> ClaimAnalyzer
    KnowledgeTracker --> DeweySystem
    ClaimAnalyzer --> Storage
    LLMIntegration --> OpenAIClient
    LLMIntegration --> AnthropicClient
    ReportGen --> LLMIntegration
    Storage --> SessionDB
    Storage --> ClaimDB
    Storage --> ConfigStore
```

## Component Breakdown

### 1. Data Models

**Purpose:** Define the core data structures for the system.

**Key Classes:**
- `LearningSession`: Represents a single learning session with timestamp, topic, and claims
- `Claim`: Individual knowledge claim with truth value, type (factual/logical), and metadata
- `KnowledgeArea`: Dewey Decimal classification node with aggregated statistics
- `UnknownFact`: Things the user doesn't know yet
- `LearningProgress`: Tracks changes in knowledge over time

### 2. JSON Schema

**Session Import Format:**
```json
{
  "session_id": "uuid-v4",
  "timestamp": "ISO-8601-datetime",
  "dewey_decimal": "500.2",
  "subject_title": "Physics - Mechanics",
  "subject_hierarchy": ["500 Science", "530 Physics", "531 Mechanics"],
  "claims": [
    {
      "claim_id": "uuid-v4",
      "text": "Newton's first law states that objects in motion stay in motion",
      "is_true": true,
      "error_type": null,
      "confidence": "high"
    },
    {
      "claim_id": "uuid-v4",
      "text": "Force equals mass times velocity",
      "is_true": false,
      "error_type": "factual",
      "correct_version": "Force equals mass times acceleration (F=ma)",
      "confidence": "medium"
    },
    {
      "claim_id": "uuid-v4",
      "text": "If all forces are balanced, acceleration must be zero",
      "is_true": false,
      "error_type": "logical",
      "reasoning_gap": "Confused balanced forces with zero net force",
      "confidence": "low"
    }
  ],
  "unknown_facts": [
    {
      "fact_id": "uuid-v4",
      "description": "The relationship between torque and angular momentum",
      "category": "gap",
      "related_claims": ["claim-uuid-1", "claim-uuid-2"]
    }
  ],
  "metadata": {
    "duration_minutes": 45,
    "llm_model": "claude-3-5-sonnet",
    "session_type": "explanation"
  }
}
```

### 3. Knowledge Tracking Engine

**Purpose:** Analyze learning progress and identify patterns.

**Key Features:**
- Track claim evolution over time (false → true, true → false)
- Identify knowledge areas with most/least mastery
- Calculate confidence trends
- Detect areas of overconfidence (false claims with high confidence)
- Generate learning trajectory visualizations

**Knowledge States:**
1. **Mastered** (green): Consistently true claims over time
2. **Learning** (yellow): Recently corrected false claims
3. **Confused** (orange): Mix of true and false claims in same area
4. **Unknown** (blue): Areas with many unknown facts
5. **Regressed** (red): Previously true claims now false
6. **Overconfident** (purple): False claims with high confidence

### 4. Interactive Visualization

**Technology Stack:**
- **Backend:** FastAPI (Python) for REST API
- **Frontend:** React + D3.js for 2D visualization OR Three.js for 3D cloud
- **Data Format:** JSON API responses

**Visualization Features:**
- Zoomable Dewey Decimal hierarchy (tree/sunburst/force-directed graph)
- Color-coded nodes by knowledge state
- Size represents number of claims in area
- Timeline slider for temporal navigation
- Filters: date range, knowledge state, confidence level, subject area
- Click nodes to see detailed claims and progress
- Hover tooltips with statistics

**Recommended Approach:** Start with D3.js force-directed graph for simplicity, can upgrade to Three.js 3D later.

### 5. LLM Integration Module

**Purpose:** Interact with LLM APIs for analysis and report generation.

**Supported Providers:**
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude 3.5 Sonnet, Claude 3 Opus)

**Configuration:**
```python
# .env file or config.yaml
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_MODEL=claude-3-5-sonnet-20241022
```

**Key Functions:**
- `analyze_claims()`: Compare claims across sessions
- `generate_report()`: Create targeted learning reports
- `generate_socratic_prompt()`: Create questioning prompts
- `export_for_manual_llm()`: Format data for copy-paste to web LLM

### 6. Prompt Template System

**Template Types:**

**A. Initial Explanation Session Prompt:**
```
You are a learning assistant using the Feynman Technique. The user will explain 
a topic to you. Your job is to:
1. Listen carefully to their explanation
2. Identify claims they make
3. Determine if claims are true, false, or uncertain
4. For false claims, classify as "factual" (wrong information) or "logical" 
   (reasoning error)
5. Note what they don't know (unknown facts)

When the user says they're done, output a JSON in this exact format:
[JSON schema here]
```

**B. Socratic Questioning Prompt:**
```
Based on these logical errors in the user's understanding:
[List of logical errors]

Generate 3-5 Socratic questions that will guide them to discover the correct 
reasoning themselves. Don't give answers, ask questions that reveal the gaps 
in their logic.

Output format:
{
  "questions": [
    {
      "question": "...",
      "targets_claim": "claim-id",
      "reasoning_goal": "..."
    }
  ]
}
```

**C. Research Report Generation Prompt:**
```
The user needs to learn about these topics where they have gaps:
[List of unknown facts and false claims]

Create a comprehensive but concise report covering these topics. Focus on:
- Clear explanations of concepts they got wrong
- Information about things they don't know yet
- Connections between concepts
- Examples and analogies

Format as markdown with sections for each major topic.
```

**D. Claim Comparison Analysis Prompt:**
```
Compare these claims the user made at different times:
[Claims with timestamps]

Analyze:
1. Which claims show learning progress (false → true)?
2. Which show regression (true → false)?
3. Which show persistent misconceptions?
4. What patterns emerge?

Output JSON:
{
  "learning_progress": [...],
  "regressions": [...],
  "persistent_errors": [...],
  "insights": [...]
}
```

### 7. Report Generation System

**Report Types:**

1. **Knowledge Gap Report**
   - Lists all unknown facts in filtered areas
   - Grouped by Dewey Decimal category
   - Prioritized by relevance to existing knowledge

2. **Error Correction Report**
   - Lists false claims (factual and logical separately)
   - Includes correct versions where available
   - Suggests learning resources

3. **Progress Report**
   - Shows learning trajectory over time
   - Highlights areas of improvement
   - Identifies areas needing attention

4. **Socratic Session Plan**
   - Generates questions for logical errors
   - Provides guidance for self-discovery learning

**Export Formats:**
- JSON (for LLM API)
- Markdown (for manual LLM or reading)
- PDF (for printing/archiving)

### 8. Storage Layer

**Technology:** SQLite for simplicity, can migrate to PostgreSQL later

**Schema:**

```sql
-- Sessions table
CREATE TABLE sessions (
    session_id TEXT PRIMARY KEY,
    timestamp DATETIME NOT NULL,
    dewey_decimal TEXT NOT NULL,
    subject_title TEXT NOT NULL,
    subject_hierarchy JSON NOT NULL,
    metadata JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Claims table
CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    text TEXT NOT NULL,
    is_true BOOLEAN NOT NULL,
    error_type TEXT,
    correct_version TEXT,
    reasoning_gap TEXT,
    confidence TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

-- Unknown facts table
CREATE TABLE unknown_facts (
    fact_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT,
    related_claims JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

-- Dewey categories cache
CREATE TABLE dewey_categories (
    dewey_decimal TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    parent_decimal TEXT,
    level INTEGER NOT NULL
);

-- Indexes for performance
CREATE INDEX idx_sessions_dewey ON sessions(dewey_decimal);
CREATE INDEX idx_sessions_timestamp ON sessions(timestamp);
CREATE INDEX idx_claims_session ON claims(session_id);
CREATE INDEX idx_claims_truth ON claims(is_true);
CREATE INDEX idx_unknown_session ON unknown_facts(session_id);
```

### 9. CLI Interface

**Commands:**

```bash
# Import a learning session
feynlearn import session.json

# Launch visualization server
feynlearn visualize [--port 8000]

# Generate reports
feynlearn report gaps --dewey 500 --output gaps.md
feynlearn report errors --type logical --output errors.md
feynlearn report progress --from 2024-01-01 --to 2024-12-31

# Generate prompts
feynlearn prompt socratic --session-id abc123
feynlearn prompt research --dewey 500 --unknown-only

# LLM analysis
feynlearn analyze compare --session-ids id1,id2,id3
feynlearn analyze progress --dewey 500

# Export for manual LLM use
feynlearn export gaps --dewey 500 --format markdown
feynlearn export claims --session-id abc123

# Configuration
feynlearn config set llm.provider openai
feynlearn config set llm.model gpt-4
```

## Technology Stack

### Backend
- **Language:** Python 3.11+
- **Web Framework:** FastAPI
- **Database:** SQLite (with SQLAlchemy ORM)
- **LLM Clients:** openai, anthropic libraries
- **CLI:** Click or Typer
- **Data Validation:** Pydantic
- **Testing:** pytest

### Frontend
- **Framework:** React 18+
- **Visualization:** D3.js v7
- **State Management:** React Context or Zustand
- **HTTP Client:** Axios
- **Build Tool:** Vite
- **Styling:** Tailwind CSS

### DevOps
- **Package Management:** Poetry or pip-tools
- **Code Quality:** black, ruff, mypy
- **Documentation:** Sphinx or MkDocs

## Project Structure

```
feynlearn/
├── backend/
│   ├── feynlearn/
│   │   ├── __init__.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── session.py
│   │   │   ├── claim.py
│   │   │   └── knowledge_area.py
│   │   ├── storage/
│   │   │   ├── __init__.py
│   │   │   ├── database.py
│   │   │   └── repositories.py
│   │   ├── import_engine/
│   │   │   ├── __init__.py
│   │   │   ├── validator.py
│   │   │   └── importer.py
│   │   ├── knowledge/
│   │   │   ├── __init__.py
│   │   │   ├── tracker.py
│   │   │   ├── analyzer.py
│   │   │   └── dewey.py
│   │   ├── llm/
│   │   │   ├── __init__.py
│   │   │   ├── client.py
│   │   │   ├── openai_client.py
│   │   │   ├── anthropic_client.py
│   │   │   └── prompts.py
│   │   ├── reports/
│   │   │   ├── __init__.py
│   │   │   ├── generator.py
│   │   │   └── exporters.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   └── routes/
│   │   │       ├── sessions.py
│   │   │       ├── visualization.py
│   │   │       └── reports.py
│   │   └── cli/
│   │       ├── __init__.py
│   │       └── main.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── KnowledgeCloud.jsx
│   │   │   ├── Timeline.jsx
│   │   │   ├── Filters.jsx
│   │   │   └── DetailPanel.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── docs/
│   ├── user_guide.md
│   ├── api_reference.md
│   └── examples/
│       ├── example_session.json
│       └── example_prompts.md
├── config/
│   ├── config.example.yaml
│   └── dewey_decimal_system.json
├── .env.example
├── README.md
└── ARCHITECTURE.md
```

## Development Phases

### Phase 1: Core Foundation (MVP)
1. Data models and JSON schema
2. SQLite storage layer
3. JSON import engine with validation
4. Basic CLI for import and data viewing
5. Simple Dewey Decimal classification

### Phase 2: Visualization
1. FastAPI backend with REST endpoints
2. Basic React frontend
3. D3.js force-directed graph visualization
4. Color-coding by knowledge state
5. Basic filtering

### Phase 3: Analysis & LLM Integration
1. Knowledge tracking engine
2. Claim comparison analyzer
3. LLM client integration (OpenAI + Anthropic)
4. Prompt template system
5. Basic report generation

### Phase 4: Advanced Features
1. Timeline navigation
2. Advanced filtering
3. Socratic questioning generator
4. Progress tracking over time
5. Export functionality

### Phase 5: Polish & Documentation
1. Comprehensive testing
2. User documentation
3. Example data and tutorials
4. Performance optimization
5. Error handling and logging

## Security Considerations

1. **API Keys:** Store in environment variables or encrypted config
2. **Input Validation:** Validate all JSON imports against schema
3. **SQL Injection:** Use parameterized queries (SQLAlchemy handles this)
4. **CORS:** Configure properly for web UI
5. **Rate Limiting:** Implement for LLM API calls to avoid costs

## Performance Considerations

1. **Database Indexing:** Index frequently queried fields
2. **Caching:** Cache Dewey Decimal hierarchy and aggregated stats
3. **Pagination:** Paginate large result sets in API
4. **Lazy Loading:** Load visualization data progressively
5. **Background Jobs:** Use async for LLM API calls

## Future Enhancements

1. **3D Visualization:** Upgrade to Three.js for immersive experience
2. **Mobile App:** React Native version
3. **Collaborative Learning:** Share sessions with others
4. **Spaced Repetition:** Integrate SRS for review scheduling
5. **Voice Input:** Record and transcribe explanation sessions
6. **AI Tutor:** Real-time feedback during explanation sessions
7. **Export to Anki:** Generate flashcards from claims
8. **Knowledge Graph:** Neo4j for complex relationship mapping

## Conclusion

This architecture provides a solid foundation for the FeynLearn system while remaining flexible for future enhancements. The modular design allows for incremental development and easy testing of individual components.