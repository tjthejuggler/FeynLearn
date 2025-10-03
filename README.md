# FeynLearn - Feynman Technique Learning System

**Last Updated:** 2025-10-02T23:01:30Z

A comprehensive knowledge tracking and learning system based on the Feynman Technique. Track your learning progress, visualize knowledge gaps, and generate targeted study materials.

## 🚀 Quick Start

### First Time Setup (Already Done!)
All setup has been completed! The system is ready to use with:
- ✅ Backend installed in virtual environment
- ✅ Frontend dependencies installed and built
- ✅ Database initialized
- ✅ Database cleared (0 sessions - ready for your data!)

### Every Time You Want to Use FeynLearn

**Linux/Mac:**
```bash
./start.sh
```

**Windows:**
```batch
start.bat
```

**Or directly:**
```bash
source venv/bin/activate
cd backend
feynlearn serve
```

The app will:
- ✅ Start the server on http://localhost:8000
- ✅ Open your browser automatically
- ✅ Display a clickable link in the console

**To stop:** Press `Ctrl+C` in the terminal

### Check Installation Status

```bash
source venv/bin/activate
cd backend
feynlearn status
```

## 🗑️ Starting Fresh

If you want to clear all data and start with an empty database:

```bash
source venv/bin/activate
cd backend
feynlearn clear
```

This will:
- ✅ Delete all sessions from the database
- ✅ Require confirmation before proceeding
- ✅ Show how many sessions were deleted

**Alternative method (manual):**
```bash
rm -f backend/data/feynlearn.db
cd backend
feynlearn init-db
```

**Note:** The example JSON files in `backend/examples/` are kept for reference. You can re-import them anytime using:
```bash
feynlearn import-directory backend/examples/
```

After clearing, restart the server to see the empty state:
```bash
./start.sh
```


## 🎯 Overview

FeynLearn helps you learn more effectively by:
- **Tracking your explanations** of topics to identify what you truly understand
- **Visualizing your knowledge** across all subjects using the Dewey Decimal System
- **Identifying gaps** between what you think you know and what you actually know
- **Generating targeted learning materials** for areas where you need improvement
- **Using Socratic questioning** to help you discover correct reasoning yourself

## 🌟 Key Features

### 📊 Interactive Knowledge Visualization
- Zoomable, filterable cloud of your entire knowledge base
- Color-coded by knowledge state (mastered, learning, confused, unknown, regressed)
- Timeline navigation to see your learning progress over time
- Organized by Dewey Decimal System for comprehensive coverage

### 🧠 Knowledge States Tracked
1. **Mastered** (🟢 Green) - Consistently correct understanding
2. **Learning** (🟡 Yellow) - Recently corrected misconceptions
3. **Confused** (🟠 Orange) - Mixed correct and incorrect claims
4. **Unknown** (🔵 Blue) - Areas with knowledge gaps
5. **Regressed** (🔴 Red) - Previously understood, now forgotten
6. **Overconfident** (🟣 Purple) - Incorrect but confident claims

### 🤖 LLM Integration
- Automated analysis of learning progress
- Generate targeted study reports
- Create Socratic questioning sessions
- Support for OpenAI and Anthropic APIs
- Export functionality for manual LLM interaction

### 📝 Report Generation
- **Knowledge Gap Reports** - What you don't know yet
- **Error Correction Reports** - What you got wrong (factual vs logical)
- **Progress Reports** - How you're improving over time
- **Socratic Session Plans** - Questions to guide self-discovery

## 🏗️ Architecture

The system consists of:
- **Python Backend** - FastAPI server with SQLite database
- **React Frontend** - Interactive D3.js visualization
- **CLI Interface** - Command-line tools for all operations
- **LLM Integration** - OpenAI and Anthropic API clients

See [`ARCHITECTURE.md`](ARCHITECTURE.md) for detailed technical documentation.

## 📋 JSON Schema

When you explain a topic to an LLM, it should output a JSON in this format:

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2024-01-15T14:30:00Z",
  "dewey_decimal": "530.1",
  "subject_title": "Physics - Classical Mechanics",
  "subject_hierarchy": ["500 Science", "530 Physics", "531 Classical Mechanics"],
  "claims": [
    {
      "claim_id": "claim-001",
      "text": "Newton's first law states that objects in motion stay in motion unless acted upon by a force",
      "is_true": true,
      "error_type": null,
      "confidence": "high"
    },
    {
      "claim_id": "claim-002",
      "text": "Force equals mass times velocity",
      "is_true": false,
      "error_type": "factual",
      "correct_version": "Force equals mass times acceleration (F=ma)",
      "confidence": "medium"
    },
    {
      "claim_id": "claim-003",
      "text": "If all forces are balanced, the object must be stationary",
      "is_true": false,
      "error_type": "logical",
      "reasoning_gap": "Confused balanced forces with zero velocity; balanced forces mean zero acceleration, not zero velocity",
      "confidence": "low"
    }
  ],
  "unknown_facts": [
    {
      "fact_id": "unknown-001",
      "description": "The relationship between torque and angular momentum",
      "category": "gap",
      "related_claims": ["claim-001"]
    }
  ],
  "metadata": {
    "duration_minutes": 45,
    "llm_model": "claude-3-5-sonnet",
    "session_type": "explanation"
  }
}
```

### Key Fields Explained

- **dewey_decimal**: Classification code (e.g., "530" for Physics)
- **subject_hierarchy**: Path from general to specific topic
- **claims**: Individual statements you made
  - **is_true**: Whether the claim is correct
  - **error_type**: "factual" (wrong info) or "logical" (reasoning error)
  - **confidence**: Your confidence level when making the claim
- **unknown_facts**: Things you explicitly don't know or couldn't explain

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/feynlearn.git
cd feynlearn

# Install backend dependencies
cd backend
pip install -e .

# Install frontend dependencies
cd ../frontend
npm install

# Build frontend
npm run build
```

### Configuration

```bash
# Copy example config
cp .env.example .env

# Edit .env with your API keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
DEFAULT_LLM_PROVIDER=anthropic
DEFAULT_MODEL=claude-3-5-sonnet-20241022
```

### Basic Usage

```bash
# Import a learning session
feynlearn import my_session.json

# Start the backend API server
cd backend
uvicorn feynlearn.api.main:app --reload

# In another terminal, start the frontend dev server
cd frontend
npm run dev

# Open http://localhost:3000 in your browser

# Generate a knowledge gap report
feynlearn report gaps --dewey 500 --output gaps.md

# Generate Socratic questions for logical errors
feynlearn prompt socratic --session-id abc123
```

## 📖 Usage Guide

### 1. Explaining to an LLM

Use this prompt template when explaining topics:

```
You are a learning assistant using the Feynman Technique. I will explain a topic to you. 
Your job is to:
1. Listen carefully to my explanation
2. Identify claims I make
3. Determine if claims are true, false, or uncertain
4. For false claims, classify as "factual" (wrong information) or "logical" (reasoning error)
5. Note what I don't know (unknown facts)

When I say I'm done, output a JSON following the FeynLearn schema.

Topic: [Your topic here]
Dewey Decimal: [e.g., 530 for Physics]

[Your explanation here]
```

### 2. Importing Sessions

```bash
# Import a single session
feynlearn import session.json

# Import multiple sessions
feynlearn import sessions/*.json

# Validate without importing
feynlearn import --validate-only session.json
```

### 3. Visualizing Knowledge

```bash
# Start the backend API (in backend directory)
uvicorn feynlearn.api.main:app --reload --port 8000

# Start the frontend dev server (in frontend directory)
npm run dev

# Or build and serve production version
npm run build
npm run preview
```

Access the visualization at `http://localhost:3000`

The visualization shows:
- **Nodes**: Knowledge areas (sized by number of claims)
- **Colors**: Knowledge states (see legend)
- **Connections**: Related topics
- **Timeline**: Slider to navigate through time

### 4. Generating Reports

```bash
# Knowledge gaps in a specific area
feynlearn report gaps --dewey 500 --output science_gaps.md

# All errors (factual and logical)
feynlearn report errors --output my_errors.md

# Only logical errors (for Socratic questioning)
feynlearn report errors --type logical --output logical_errors.md

# Progress over time
feynlearn report progress --from 2024-01-01 --to 2024-12-31
```

### 5. LLM-Assisted Analysis

```bash
# Compare claims across sessions
feynlearn analyze compare --session-ids id1,id2,id3

# Analyze progress in an area
feynlearn analyze progress --dewey 500

# Generate Socratic questions
feynlearn prompt socratic --session-id abc123

# Generate research report prompt
feynlearn prompt research --dewey 500 --unknown-only
```

### 6. Exporting for Manual LLM Use

```bash
# Export gaps as markdown for copy-paste
feynlearn export gaps --dewey 500 --format markdown

# Export claims for analysis
feynlearn export claims --session-id abc123 --format json
```

## 🎨 Knowledge State Color Coding

| State | Color | Meaning |
|-------|-------|---------|
| Mastered | 🟢 Green | Consistently correct over time |
| Learning | 🟡 Yellow | Recently corrected false claims |
| Confused | 🟠 Orange | Mix of true and false claims |
| Unknown | 🔵 Blue | Many unknown facts |
| Regressed | 🔴 Red | Previously true, now false |
| Overconfident | 🟣 Purple | False claims with high confidence |

## 📚 Example Workflow

1. **Explain a topic to an LLM** using the Feynman Technique
2. **Get the JSON output** from the LLM
3. **Import it**: `feynlearn import physics_session.json`
4. **Visualize**: `feynlearn visualize` to see your knowledge state
5. **Generate a gap report**: `feynlearn report gaps --dewey 530`
6. **Study the gaps** using the generated report
7. **Explain again** after studying to track improvement
8. **Compare progress**: `feynlearn analyze compare --session-ids old,new`

## 🔧 CLI Reference

### Import Commands
```bash
feynlearn import <file>              # Import a session
feynlearn import --validate-only     # Validate without importing
```

### Visualization Commands
```bash
feynlearn visualize                  # Launch web UI
feynlearn visualize --port 3000      # Custom port
feynlearn visualize --open           # Auto-open browser
```

### Report Commands
```bash
feynlearn report gaps [--dewey CODE] [--output FILE]
feynlearn report errors [--type TYPE] [--output FILE]
feynlearn report progress [--from DATE] [--to DATE]
```

### Prompt Commands
```bash
feynlearn prompt socratic --session-id ID
feynlearn prompt research --dewey CODE [--unknown-only]
```

### Analysis Commands
```bash
feynlearn analyze compare --session-ids ID1,ID2,ID3
feynlearn analyze progress --dewey CODE
```

### Export Commands
```bash
feynlearn export gaps --dewey CODE [--format FORMAT]
feynlearn export claims --session-id ID [--format FORMAT]
```

### Configuration Commands
```bash
feynlearn config set KEY VALUE        # Set config value
feynlearn config get KEY              # Get config value
feynlearn config list                 # List all config
```

## 🧪 Development

### Running Tests
```bash
cd backend
pytest tests/
```

### Code Quality
```bash
# Format code
black feynlearn/

# Lint
ruff check feynlearn/

# Type check
mypy feynlearn/
```

### Building Frontend
```bash
cd frontend
npm run build        # Build for production
npm run preview      # Preview production build
npm run dev          # Start development server
```

See [`frontend/README.md`](frontend/README.md) for detailed frontend documentation.

## 📊 Project Structure

```
feynlearn/
├── backend/           # Python backend
│   ├── feynlearn/    # Main package
│   └── tests/        # Unit tests
├── frontend/         # React frontend
│   └── src/          # Source code
├── docs/             # Documentation
├── config/           # Configuration files
├── ARCHITECTURE.md   # Technical architecture
└── README.md         # This file
```

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Based on the Feynman Technique for learning
- Uses the Dewey Decimal System for knowledge classification
- Inspired by spaced repetition and active recall principles

## 📞 Support

- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Email**: support@feynlearn.example.com

## 🗺️ Roadmap

### Phase 1: Core Foundation (MVP) ✅ In Progress
- [x] **Phase 1.1 - Project Setup & Data Models** (Completed 2025-10-02)
  - [x] Backend directory structure
  - [x] Pydantic validation models
  - [x] SQLAlchemy database models
  - [x] Model converters
  - [x] Dependencies and configuration
- [x] **Phase 1.2 - Storage Layer** (Completed 2025-10-02)
  - [x] Database connection management
  - [x] SessionRepository with full CRUD operations
  - [x] ClaimRepository for querying claims
  - [x] UnknownFactRepository for knowledge gaps
  - [x] Transaction handling and error management
  - [x] Comprehensive test suite
- [ ] Phase 1.3 - Import Engine
- [ ] Phase 1.4 - Basic CLI

### Phase 2: Visualization ✅ Completed (2025-10-02)
- [x] **Phase 2.1 - Backend API** (Completed 2025-10-02)
  - [x] FastAPI backend with REST endpoints
  - [x] Knowledge tracking engine
  - [x] Dewey Decimal System integration
  - [x] Session, claim, and analysis endpoints
  - [x] Visualization data endpoints
- [x] **Phase 2.2 - Frontend Application** (Completed 2025-10-02)
  - [x] React 18 with Vite build system
  - [x] D3.js force-directed graph visualization
  - [x] Interactive filtering system
  - [x] Timeline navigation with play/pause
  - [x] Detail panel for categories
  - [x] Statistics dashboard
  - [x] Color-coding by knowledge state
  - [x] Responsive design
  - [x] Complete styling with CSS
- [x] **Phase 2.3 - Settings Panel** (Completed 2025-10-02T23:01:30Z)
  - [x] Backend restore endpoint with file upload validation
  - [x] SettingsPanel component with slide-out design
  - [x] Database backup functionality
  - [x] Database restore with file validation
  - [x] Database clear with double confirmation
  - [x] Success/error message handling
  - [x] Loading states and user feedback
  - [x] Integration with App.jsx header

### Phase 3: Analysis & LLM Integration 📋 Planned
- [ ] Knowledge tracking engine
- [ ] Claim comparison analyzer
- [ ] LLM client integration (OpenAI + Anthropic)
- [ ] Prompt template system
- [ ] Basic report generation

### Phase 4: Advanced Features 🎯 Future
- [ ] Timeline navigation
- [ ] Advanced filtering
- [ ] Socratic questioning generator
- [ ] Progress tracking over time
- [ ] Export functionality

### Phase 5: Polish & Documentation 📚 Future
- [ ] Comprehensive testing
- [ ] User documentation
- [ ] Example data and tutorials
- [ ] Performance optimization
- [ ] Error handling and logging

### Future Enhancements 🚀
- [ ] Mobile app
- [ ] Collaborative features
- [ ] 3D visualization
- [ ] Voice input
- [ ] Spaced repetition integration

---

**Happy Learning! 🎓**