# Multi-Agent Code Analyzer - Complete Technical Documentation

## Overview

Multi-Agent Code Analyzer is a sophisticated multi-agent orchestration pipeline built with **FastAPI**, **LangGraph**, and **SQLite**. It automates backend workflows including code reviews, API documentation generation, and bug triaging using specialized AI agents with persistent memory and real-time web interface.

### Key Capabilities

- **Multi-Agent Pipeline**: Orchestrates 4 specialized agents for different analysis tasks
- **GitHub Integration**: Direct repository analysis with automatic file prioritization
- **Static Code Analysis**: AST parsing for Python, regex patterns for multiple languages
- **Security Scanning**: Vulnerability detection and anti-pattern identification
- **Persistent Memory**: SQLite-based storage with task history and pattern recall
- **Modern Web UI**: Real-time polling interface with dark-mode glassmorphic design
- **Flexible LLM Support**: OpenAI or Groq API integration with automatic fallback

## Technology Stack

### Backend Framework
- **FastAPI 0.115.5**: Modern async web framework with automatic OpenAPI documentation
- **Uvicorn 0.32.0**: ASGI server with standard extensions
- **Python 3.10+**: Core runtime environment

### Agent & AI Framework
- **LangGraph 0.2.55**: Multi-agent orchestration and state management
- **LangChain 0.3.9**: LLM integration framework
- **LangChain-OpenAI 0.2.11**: OpenAI API integration
- **LangChain-Groq 0.2.1**: Groq API integration
- **LangChain-Community 0.3.9**: Community tools and integrations

### LLM Providers
- **OpenAI 1.55.3**: GPT-4o-mini model support
- **Groq**: Llama-3.3-70b-versatile model (recommended for free tier)

### Database & Storage
- **SQLite 3**: Built-in database with aiosqlite 0.20.0 for async operations
- **Pydantic 2.10.2**: Data validation and serialization

### Code Analysis Tools
- **AST**: Python Abstract Syntax Tree parsing
- **Astroid 3.3.5**: Advanced static analysis
- **Pygments 2.18.0**: Syntax highlighting
- **GitPython 3.1.44**: Git repository operations

### Web & Networking
- **HTTPX 0.27.2**: Async HTTP client for API calls
- **Requests 2.32.3**: Synchronous HTTP operations
- **Python-Multipart 0.0.17**: File upload handling
- **SSE-Starlette 2.1.3**: Server-sent events support

## Architecture

### System Flow

```
User Interface (HTML/JS/CSS)
    ↓ HTTP Requests
FastAPI Backend (app/main.py)
    ↓ Route Handling
API Router (app/api/routes.py)
    ↓ Background Task
Orchestrator Agent (app/agents/orchestrator.py)
    ↓ Sequential Pipeline
┌─────────────────────────────────┐
│ 1. Repo Ingestion (if GitHub)   │ ← app/tools/repo_ingest.py
│ 2. Code Review Agent             │ ← app/agents/code_review.py
│ 3. API Documentation Agent       │ ← app/agents/api_doc_generator.py
│ 4. Bug Triage Agent             │ ← app/agents/bug_triage.py
└─────────────────────────────────┘
    ↓ Results Storage
SQLite Database (app/memory/store.py)
    ↓ Real-time Updates
UI Polling → Display Results
```

### Agent Pipeline Implementation

**Fixed Orchestration Flow**: The system uses a deterministic pipeline (Code Review → API Doc → Bug Triage) rather than dynamic routing. Each agent receives the output of previous agents as context.

**State Management**: Uses LangGraph's TypedDict pattern for agent state with:
- `task_id`: Unique identifier
- `task_type`: Enum (orchestrated, code_review, api_doc, bug_triage)
- `content`: User input
- `context`: GitHub URL or additional context
- `result`: Final compiled output
- `steps`: List of agent execution steps
- `error`: Error information if any

## API Endpoints

### POST `/api/run`
**Purpose**: Submit task to multi-agent pipeline
**Request Body**:
```json
{
  "content": "string - Code snippet, GitHub URL, or bug report",
  "context": "string|null - Extra context/repo URL",
  "task_id": "string - Auto-generated UUID if not provided"
}
```
**Response**:
```json
{
  "task_id": "uuid",
  "task_type": "orchestrated",
  "status": "running"
}
```

### GET `/api/tasks`
**Purpose**: List all tasks with pagination
**Response**:
```json
[
  {
    "task_id": "uuid",
    "task_type": "orchestrated",
    "status": "completed|running|error",
    "created_at": "2024-04-24T10:00:00",
    "preview": "First 100 chars of result..."
  }
]
```

### GET `/api/tasks/{task_id}`
**Purpose**: Get detailed task results
**Response**:
```json
{
  "task_id": "uuid",
  "task_type": "orchestrated",
  "status": "completed",
  "result": "Full markdown report...",
  "steps": [
    {
      "agent": "CodeReviewAgent",
      "action": "detect_language",
      "output": "Detected: python",
      "timestamp": "2024-04-24T10:01:00"
    }
  ],
  "created_at": "2024-04-24T10:00:00",
  "completed_at": "2024-04-24T10:05:00",
  "error": null
}
```

### GET `/api/health`
**Purpose**: Health check
**Response**: `{"status": "healthy"}`

### GET `/api/debug/llm`
**Purpose**: Debug LLM configuration (no secrets exposed)
**Response**:
```json
{
  "LLM_PROVIDER": "groq",
  "GROQ_MODEL_env": "llama-3.3-70b-versatile",
  "OPENAI_MODEL_env": "gpt-4o-mini",
  "llm_type": "ChatGroq",
  "llm_model_name": "llama-3.3-70b-versatile"
}
```

## Project Structure

```
Multi-Agent-Code-Analyser/
├── app/
│   ├── agents/                    # Agent implementations
│   │   ├── orchestrator.py       # Main workflow orchestration (3863 bytes)
│   │   ├── code_review.py        # Code review agent (4991 bytes)
│   │   ├── api_doc_generator.py  # API documentation agent (2969 bytes)
│   │   └── bug_triage.py         # Bug triage agent (2915 bytes)
│   ├── api/                      # FastAPI routes
│   │   └── routes.py             # API endpoint definitions (95 lines)
│   ├── memory/                   # SQLite persistence
│   │   └── store.py              # Database operations (132 lines)
│   ├── models/                   # Pydantic schemas
│   │   └── schemas.py            # Request/response models (51 lines)
│   ├── tools/                    # Utility functions
│   │   ├── code_tools.py         # AST analysis, language detection
│   │   ├── github_tools.py       # GitHub API integration
│   │   ├── repo_ingest.py        # Repo snapshot builder
│   │   └── llm_factory.py        # LLM provider factory (44 lines)
│   └── main.py                   # FastAPI application entry (46 lines)
├── ui/                           # Frontend assets
│   ├── index.html                # Main HTML page
│   ├── app.js                    # JavaScript application logic
│   └── styles.css                # Glassmorphic styling
├── .env.example                  # Environment template (19 lines)
├── .env                          # Environment variables (not in git)
├── requirements.txt              # Python dependencies (19 packages)
├── agentops.db                   # SQLite database (auto-created)
├── groq_probe.py                 # Groq API testing utility
├── smoke_test.py                 # System integration tests
├── README.md                     # Basic project overview
└── DOCUMENTATION.md              # Extended technical documentation
```

## Specialized Agents

### 1. Orchestrator Agent
- **Function**: Fixed pipeline orchestration (Code Review → API Doc → Bug Triage)
- **State Management**: TypedDict-based state tracking
- **GitHub Integration**: Automatic repo ingestion when URL detected
- **Error Handling**: Comprehensive exception handling with status updates
- **Context Passing**: Routes previous agent outputs to subsequent agents

### 2. Code Review Agent
- **Language Detection**: Supports Python, C#, JavaScript, Java, Go
- **Static Analysis**: AST parsing for Python, regex patterns for others
- **Security Scanning**: Vulnerability pattern matching
- **Complexity Scoring**: 0-100 scale quality assessment
- **LLM Enhancement**: Deep analysis using configured LLM

### 3. API Documentation Agent
- **Function Extraction**: Signature parsing for multiple languages
- **Markdown Generation**: Structured documentation format
- **Context Integration**: Uses code review output for enhanced docs
- **Technical Specs**: Parameter descriptions and usage examples

### 4. Bug Triage Agent
- **Stack Trace Analysis**: Error pattern recognition
- **Severity Assessment**: P1-P4 priority classification
- **Fix Suggestions**: Code examples and implementation guidance
- **Memory Integration**: References similar past issues from database

## Configuration

### Environment Variables (.env)

```bash
# ── LLM Provider Selection ────────────────────────────────────────
# Choose one provider: "openai" or "groq"
LLM_PROVIDER=groq

# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-key-here
OPENAI_MODEL=gpt-4o-mini

# Groq Configuration (Recommended - Free & Fast)
GROQ_API_KEY=gsk_your-groq-key-here
GROQ_MODEL=llama-3.3-70b-versatile

# ── GitHub Integration (Optional) ───────────────────────────────────
GITHUB_TOKEN=ghp_your-github-token-here

# ── Application Settings ─────────────────────────────────────────────
APP_HOST=0.0.0.0
APP_PORT=8000
DB_PATH=agentops.db
```

### LLM Provider Factory

The system uses a factory pattern (`app/tools/llm_factory.py`) with:
- **Automatic Detection**: Based on `LLM_PROVIDER` environment variable
- **Cached Instances**: LRU cache for performance optimization
- **Error Handling**: Clear error messages for missing API keys
- **Temperature Setting**: Fixed at 0.2 for consistent responses

## Database Schema

### Tasks Table
```sql
CREATE TABLE IF NOT EXISTS tasks (
    task_id     TEXT PRIMARY KEY,
    task_type   TEXT NOT NULL,
    content     TEXT NOT NULL,
    context     TEXT,
    status      TEXT NOT NULL DEFAULT 'running',
    result      TEXT,
    steps       TEXT DEFAULT '[]',
    error       TEXT,
    created_at  TEXT NOT NULL,
    completed_at TEXT
);
```

### Memory Table
```sql
CREATE TABLE IF NOT EXISTS memory (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    task_type   TEXT NOT NULL,
    key         TEXT NOT NULL,
    value       TEXT NOT NULL,
    created_at  TEXT NOT NULL
);
```

## Usage Guide

### Input Combinations

The Multi-Agent Code Analyzer accepts input through three distinct patterns, each processed differently by the orchestration pipeline:

#### 1. Code Only Mode
**Interface**: Paste code directly in "Input Content" field, leave "Extra Context" empty

**Processing Flow**:
- System detects programming language automatically
- Code Review Agent performs static analysis using AST (Python) or regex patterns
- API Documentation Agent extracts function signatures
- Bug Triage Agent analyzes for potential issues

**Supported Languages**: Python, C#, JavaScript, Java, Go

**Example Input**:
```python
def calculate(a, b):
    return a + b
```

**Expected Output**: Security vulnerability scan, complexity score (0-100), improvement suggestions, API documentation with function signature, bug analysis

#### 2. GitHub URL Only Mode
**Interface**: Paste GitHub repository URL in "Extra Context" field, leave "Input Content" empty

**Processing Flow**:
- System parses GitHub URL using regex pattern matching
- Repo Ingest Agent fetches repository tree and prioritizes important files
- Downloads up to 8 files with 25,000 character limit total
- Creates markdown snapshot of repository structure
- Processes entire repo through agent pipeline

**URL Formats Accepted**:
- `https://github.com/owner/repo` (default branch)
- `https://github.com/owner/repo/tree/main` (specific branch)

**File Prioritization System**:
1. **Priority 0**: README files (README.md, README.rst, README.txt)
2. **Priority 1**: Configuration files (pyproject.toml, requirements.txt, package.json, pom.xml, go.mod)
3. **Priority 2**: Docker files (Dockerfile, compose.yml, docker-compose.yml)
4. **Priority 3**: CI/CD workflows (.yml/.yaml in github/workflows or ci/)
5. **Priority 4**: Documentation files (.md/.txt in docs/ or doc/)
6. **Priority 5**: Entry points (main.py, app.py, wsgi.py, asgi.py, index.js, server.js, program.cs, startup.cs)
7. **Priority 6**: Source files (in /src/, /app/, /backend/, /api/)
8. **Priority 50**: All other files

**Allowed File Extensions**: .py, .js, .ts, .tsx, .cs, .java, .go, .md, .txt, .toml, .json, .yml, .yaml, .ini

**Excluded Directories**: /node_modules/, /dist/, /build/, /.git/, /.venv/, /venv/

**Example Input**:
```
https://github.com/tiangolo/fastapi
```

**Expected Output**: Comprehensive repository analysis including architecture overview, API documentation for all public functions, security assessment, and potential issues

#### 3. Combined Analysis Mode
**Interface**: Provide both GitHub URL in "Extra Context" AND specific instructions/code in "Input Content"

**Processing Flow**:
- System first ingests repository snapshot from GitHub URL
- Merges user input with repository content using separator: `=== USER INPUT ===`
- Processes combined content through all agents
- Repository context provides background for focused analysis

**Use Cases**:
- **Focused Security Review**: GitHub URL + "Review authentication module for security issues"
- **Specific API Documentation**: GitHub URL + "Generate docs for user management endpoints"
- **Targeted Bug Analysis**: GitHub URL + "Analyze this specific error in payment processing"

**Example Input**:
- **Extra Context**: `https://github.com/owner/repo`
- **Input Content**: `Review the authentication module for security issues`

**Expected Output**: Repository-wide analysis with special focus on authentication components, including security vulnerabilities, API docs for auth endpoints, and potential bugs in authentication flow

### Real-World Use Cases

#### Code Review Example
**Input**:
```python
def calculate(a, b):
    return a + b
```

**Processing**:
1. Language Detection: Python detected
2. Static Analysis: AST parsing reveals simple function
3. Security Scan: No vulnerabilities found
4. Complexity Score: 5/100 (very simple)
5. API Documentation: Function signature documented
6. Bug Triage: No issues detected

**Output**:
```
### Code Review
- Language: Python
- Complexity Score: 5/100
- Security: No vulnerabilities detected
- Suggestions: Add type hints, docstring, and input validation

### API Documentation
```python
def calculate(a, b) -> Any:
    """Calculate sum of two values."""
    return a + b
```

### Bug Triage
No issues detected in the provided code.
```

#### GitHub Repository Analysis Example
**Input**: `https://github.com/tiangolo/fastapi`

**Processing**:
1. Repo Ingestion: Downloads 8 priority files (README, requirements, main modules)
2. Language Detection: Mixed Python project
3. Architecture Analysis: Web framework with routing, middleware, dependency injection
4. Security Assessment: Analyzes authentication, CORS, input validation
5. API Documentation: Extracts all public endpoints and their signatures

**Output**: Comprehensive technical documentation including:
- Project overview and architecture
- Complete API reference
- Security assessment report
- Code quality metrics
- Potential improvements

#### Bug Triage with Context Example
**Input**:
```
Traceback (most recent call last):
  File "app.py", line 42, in <module>
    main()
  File "app.py", line 38, in main
    process_data(data)
ValueError: invalid literal for int() with base 10: 'abc'
```

**Processing**:
1. Error Pattern Recognition: ValueError in type conversion
2. Severity Assessment: P3 (medium) - causes crash but no data loss
3. Root Cause Analysis: String passed where integer expected
4. Memory Lookup: Checks for similar type conversion issues
5. Fix Generation: Provides multiple solution approaches

**Output**:
```
### Bug Triage Report
- **Severity**: P3 (Medium)
- **Root Cause**: Type conversion error in process_data()
- **Location**: app.py:38
- **Impact**: Application crash on invalid input

**Suggested Fixes**:
1. Add input validation:
```python
def process_data(data):
    if not isinstance(data, (int, str)):
        raise TypeError("Expected int or str")
    return int(data) if isinstance(data, str) else data
```

2. Use try-catch block:
```python
try:
    result = int(data)
except ValueError:
    print(f"Invalid input: {data}")
    return None
```

**Similar Issues**: Found 3 previous type conversion issues in database
```

### Advanced Usage Patterns

#### Multi-Repository Comparison
**Input**: Multiple GitHub URLs in context with comparison request
```
Context: https://github.com/repo1 https://github.com/repo2
Content: Compare the authentication approaches between these repositories
```

#### Incremental Analysis
**Input**: Previous task ID + new code changes
```
Context: task_id:uuid-of-previous-analysis
Content: Here's the updated authentication code with JWT implementation
```

#### Performance Optimization Request
**Input**: Repository URL + performance focus
```
Context: https://github.com/owner/performance-critical-app
Content: Analyze database queries and suggest optimizations
```

### Input Validation Rules

The system enforces these validation rules:
- **At least one field required**: Either content or context must be non-empty
- **GitHub URL validation**: Must match pattern `https://github.com/owner/repo`
- **Content length limit**: 25,000 characters total for repo mode
- **File size limits**: 4,000 characters per file in repo ingestion
- **Rate limiting**: Implicit through GitHub API limits

### Error Handling for Invalid Inputs

**Empty Input**: Returns error "At least one of content or context must be provided"
**Invalid GitHub URL**: Continues with content-only analysis, ignores context
**Private Repository**: Requires valid GITHUB_TOKEN in environment
**Large Repository**: Automatically limits to 8 most important files
**Unsupported File Types**: Skipped during repo ingestion with warning

## Troubleshooting

### Common Issues and Solutions

**Issue**: Database corruption or "Failed to load history"
- **Cause**: Malformed task records or database file corruption
- **Solution**: Delete `agentops.db` and restart server
- **Prevention**: Regular database backups

**Issue**: GitHub repository not fetching
- **Cause**: Invalid URL format, private repo without token, or rate limits
- **Solution**: Verify URL format `https://github.com/owner/repo`, add `GITHUB_TOKEN` for private repos
- **Debug**: Check GitHub token permissions and rate limit status

**Issue**: LLM API authentication errors
- **Cause**: Invalid API keys, incorrect provider selection, or rate limits
- **Solution**: Verify `.env` configuration, test API keys, check provider status
- **Debug**: Use `/api/debug/llm` endpoint to verify configuration

**Issue**: Python AST parsing errors
- **Cause**: Syntax errors in Python code or unsupported Python features
- **Solution**: Ensure valid Python syntax, use non-Python code for other languages
- **Alternative**: System falls back to regex-based analysis

**Issue**: CORS errors in browser
- **Cause**: Frontend trying to access API from different origin
- **Solution**: Current config allows all origins (`*`), restrict in production
- **Production**: Set specific allowed origins in CORS middleware

## Security Considerations

### API Key Management
- **Environment Variables**: Never commit `.env` file to version control
- **GitHub Tokens**: Use fine-grained tokens with minimal `repo:read` scope
- **LLM Keys**: Rotate regularly, monitor usage for unusual activity

### Code Processing
- **Local Analysis**: All static code analysis happens locally
- **LLM Transmission**: Only code snippets and analysis results sent to LLM APIs
- **Input Validation**: All inputs validated before processing
- **Output Sanitization**: Results sanitized before storage

### Network Security
- **HTTPS**: Use reverse proxy (nginx/traefik) in production
- **CORS**: Currently permissive, restrict to specific domains in production
- **Rate Limiting**: Consider implementing rate limiting for API endpoints

## Deployment

### Production Setup

1. **WSGI Server**:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Environment Configuration**:
   - Set `APP_HOST` to server IP address
   - Use production database (PostgreSQL instead of SQLite for scale)
   - Configure CORS origins to specific domains

3. **SSL/TLS**:
   - Configure reverse proxy with SSL certificates
   - Use Let's Encrypt or organization certificates

4. **Monitoring**:
   - Set up application logging
   - Monitor LLM API usage and costs
   - Health check monitoring via `/api/health`

### Docker Deployment (Recommended)

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Performance Optimization

### Database Optimization
- **Indexing**: Add indexes on frequently queried columns
- **Connection Pooling**: Implement for high-load scenarios
- **Cleanup**: Regular cleanup of old task records

### LLM Optimization
- **Caching**: Response caching for repeated analyses
- **Batch Processing**: Process multiple files in single LLM calls
- **Model Selection**: Choose appropriate model based on task complexity

### Frontend Optimization
- **Polling**: Current 2-second polling, consider WebSocket for real-time updates
- **Lazy Loading**: Load task results on demand
- **Compression**: Enable gzip compression for API responses

---

**Document Version**: 2.0  
**Last Updated**: Based on actual source code analysis  
**Technology Stack**: FastAPI + LangGraph + SQLite + Python 3.10+  
**Total Dependencies**: 19 Python packages  
**Database**: SQLite with async operations  
**Frontend**: Vanilla JavaScript with glassmorphic UI
