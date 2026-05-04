# AgentOps Monitor - Complete Documentation

## 📋 Overview

AgentOps Monitor is a premium multi-agent orchestration pipeline built with **LangGraph**, **FastAPI**, and **SQLite**. It automates backend workflows like code reviews, API documentation, and bug triaging using specialized AI agents.

### Key Capabilities

- **Multi-Agent Pipeline**: Orchestrates specialized agents for different analysis tasks
- **GitHub Integration**: Fetches and analyzes repositories directly from GitHub
- **Static Code Analysis**: Uses AST parsing for Python code analysis
- **Security Scanning**: Detects common security vulnerabilities and anti-patterns
- **Persistent Memory**: SQLite-based storage for task history and pattern recall
- **Modern Web UI**: Dark-mode, glassmorphic single-page application

---

## 🌟 Features

### 4 Specialized Agents

1. **Orchestrator Agent**
   - Routes tasks to appropriate agents
   - Manages workflow state and execution order
   - Combines multiple inputs (GitHub repo + user content)

2. **Code Review Agent**
   - Static analysis using AST (for Python)
   - Security vulnerability scanning
   - Code quality assessment
   - Complexity scoring (0-100)
   - Language detection (Python, C#, JavaScript, Java, Go)

3. **API Documentation Agent**
   - Extracts function signatures
   - Generates Markdown documentation
   - Supports multiple programming languages
   - Creates technical specifications

4. **Bug Triage Agent**
   - Analyzes stack traces and error logs
   - Provides severity assessment (P1-P4)
   - Suggests fixes with code examples
   - Identifies root causes
   - References similar past issues

### Additional Features

- **Persistent Memory**: SQLite database stores task history and learns patterns
- **Tool Calling**: Integrated GitHub API, AST parsing, regex pattern matching
- **Modern UI**: Real-time monitoring with polling for task status
- **Flexible Input**: Accepts code snippets, GitHub URLs, or both combined

---

## 🏗️ Architecture

### System Flow

```
User Input (UI)
    ↓
FastAPI Backend (/api/run)
    ↓
Orchestrator Agent
    ↓
┌─────────────────────────────────┐
│ 1. Repo Ingest (if GitHub URL)  │
│ 2. Code Review Agent            │
│ 3. API Documentation Agent       │
│ 4. Bug Triage Agent             │
└─────────────────────────────────┘
    ↓
SQLite Database (Task Storage)
    ↓
UI Polling → Display Results
```

### Technology Stack

- **Backend**: FastAPI (Python 3.10+)
- **Agent Framework**: LangGraph
- **LLM Integration**: OpenAI or Groq API
- **Database**: SQLite (aiosqlite)
- **Frontend**: Vanilla JavaScript + HTML + CSS
- **Code Analysis**: Python AST, regex patterns

---

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- OpenAI API Key OR Groq API Key (Groq recommended for free tier)
- GitHub Token (optional, for private repo access)

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AgentOpsMonitor
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API keys:
   ```env
   # Choose one LLM provider
   LLM_PROVIDER=groq
   GROQ_API_KEY=gsk_your_key_here
   GROQ_MODEL=llama-3.3-70b-versatile
   
   # OR use OpenAI
   # LLM_PROVIDER=openai
   # OPENAI_API_KEY=sk-your_key_here
   # OPENAI_MODEL=gpt-4o-mini
   
   # Optional: GitHub token for private repos
   GITHUB_TOKEN=ghp_your_token_here
   
   # App settings
   APP_HOST=0.0.0.0
   APP_PORT=8000
   DB_PATH=agentops.db
   ```

5. **Run the application**
   ```bash
   # With auto-reload (development)
   python -m uvicorn app.main:app --reload
   
   # Without reload (production)
   python -m uvicorn app.main:app
   ```

6. **Access the UI**
   Open `http://localhost:8000` in your browser

---

## 📡 API Endpoints

### POST `/api/run`
Submit a task to the multi-agent pipeline.

**Request Body:**
```json
{
  "content": "Your code or bug report here",
  "context": "https://github.com/owner/repo (optional)",
  "task_id": "auto-generated if not provided"
}
```

**Response:**
```json
{
  "task_id": "uuid",
  "task_type": "orchestrated",
  "status": "running"
}
```

### GET `/api/tasks`
List all tasks and their current status.

**Response:**
```json
[
  {
    "task_id": "uuid",
    "task_type": "orchestrated",
    "status": "completed",
    "created_at": "2024-04-24T10:00:00",
    "preview": "First 100 chars of result..."
  }
]
```

### GET `/api/tasks/{task_id}`
Get detailed results for a specific task.

**Response:**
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
      "output": "Detected: python"
    }
  ],
  "created_at": "2024-04-24T10:00:00",
  "completed_at": "2024-04-24T10:05:00",
  "error": null
}
```

### GET `/api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

### GET `/api/debug/llm`
Debug endpoint to verify LLM configuration (does not expose secrets).

**Response:**
```json
{
  "LLM_PROVIDER": "groq",
  "GROQ_MODEL_env": "llama-3.3-70b-versatile",
  "llm_type": "ChatGroq",
  "llm_model_name": "llama-3.3-70b-versatile"
}
```

---

## 📁 Project Structure

```
AgentOpsMonitor/
├── app/
│   ├── agents/              # Agent implementations
│   │   ├── orchestrator.py  # Main workflow orchestration
│   │   ├── code_review.py   # Code review agent
│   │   ├── api_doc_generator.py  # API documentation agent
│   │   └── bug_triage.py    # Bug triage agent
│   ├── api/                 # FastAPI routes
│   │   └── routes.py        # API endpoint definitions
│   ├── memory/              # SQLite persistence
│   │   └── store.py         # Database operations
│   ├── models/              # Pydantic schemas
│   │   └── schemas.py       # Request/response models
│   ├── tools/               # Utility functions
│   │   ├── code_tools.py    # AST analysis, language detection
│   │   ├── github_tools.py  # GitHub API integration
│   │   ├── repo_ingest.py   # Repo snapshot builder
│   │   └── llm_factory.py   # LLM provider factory
│   └── main.py              # FastAPI application entry point
├── ui/                      # Frontend assets
│   ├── index.html           # Main HTML page
│   ├── app.js               # JavaScript application logic
│   └── styles.css           # Styling
├── .env                     # Environment variables (not in git)
├── .env.example             # Environment template
├── requirements.txt         # Python dependencies
├── agentops.db             # SQLite database (auto-created)
└── README.md               # Basic project info
```

---

## 🛠️ Usage Guide

### Input Options

The system accepts input in three ways:

1. **Code Only**: Paste code in "Input Content" field
2. **GitHub URL Only**: Provide repo URL in "Extra Context" field
3. **Both Combined**: Provide GitHub URL + specific code/instructions

### Use Cases

#### 1. Code Review
Paste a Python snippet to get:
- Security vulnerability scan
- Code quality assessment
- Complexity scoring
- Improvement suggestions

**Example Input:**
```python
def calculate(a, b):
    return a + b
```

#### 2. API Documentation
Provide code or a GitHub repo to generate:
- Function signatures
- Parameter descriptions
- Return type documentation
- Usage examples

**Example Input:**
```
https://github.com/tiangolo/fastapi
```

#### 3. Bug Triage
Paste a traceback or error log to get:
- Severity assessment (P1-P4)
- Root cause analysis
- Suggested fixes
- Similar past issues

**Example Input:**
```
Traceback (most recent call last):
  File "app.py", line 42, in <module>
    main()
  File "app.py", line 38, in main
    process_data(data)
ValueError: invalid literal for int() with base 10: 'abc'
```

#### 4. Combined Analysis
Provide both GitHub URL and specific instructions:
- GitHub URL: `https://github.com/owner/repo`
- Input Content: "Review the authentication module for security issues"

The system will analyze the entire repo but focus on the authentication aspects.

---

## 🔧 Configuration

### LLM Provider Selection

Choose between OpenAI and Groq in your `.env` file:

**Groq (Recommended - Free & Fast):**
```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_...
GROQ_MODEL=llama-3.3-70b-versatile
```

**OpenAI:**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

### GitHub Integration

For public repositories, no token is required. For private repos:
```env
GITHUB_TOKEN=ghp_...
```

### Database Configuration

Default SQLite database location:
```env
DB_PATH=agentops.db
```

---

## 🔍 How It Works

### 1. Input Processing

When you submit a task:
- The UI validates that at least one input is provided
- The backend creates a task record with "running" status
- The orchestrator starts the workflow in the background

### 2. GitHub Repo Ingestion (if URL provided)

The system:
- Parses the GitHub URL to extract owner/repo and branch
- Fetches the repository file tree
- Prioritizes important files (README, config files, source code)
- Downloads up to 8 files (configurable)
- Creates a markdown snapshot of the repo

### 3. Agent Pipeline Execution

**Step 1: Code Review Agent**
- Detects programming language
- Performs static analysis (AST for Python)
- Scans for security patterns
- Runs LLM-based deep review
- Stores findings in memory

**Step 2: API Documentation Agent**
- Extracts function signatures
- Generates structured documentation
- Uses code review output as context

**Step 3: Bug Triage Agent**
- Analyzes input for error patterns
- Provides severity assessment
- Suggests fixes with examples
- References similar past issues from memory

### 4. Result Compilation

The orchestrator combines all agent outputs into a final markdown report:
```markdown
## Final Output

### Code Review
[Code review results...]

### API Documentation
[API documentation...]

### Bug Triage
[Bug triage results...]
```

### 5. Storage and Retrieval

- All tasks are stored in SQLite
- Task history is preserved across sessions
- UI polls for task status every 2 seconds
- Results are displayed in real-time

---

## 🐛 Troubleshooting

### Common Issues

**Issue**: "Failed to load history" error
- **Cause**: Database corruption or malformed task records
- **Fix**: Delete `agentops.db` and restart the server

**Issue**: `'line_count'` error
- **Cause**: SyntaxError in Python code analysis
- **Fix**: Fixed in latest version - ensure code is valid or use non-Python code

**Issue**: GitHub repo not fetching
- **Cause**: Invalid URL or private repo without token
- **Fix**: Verify URL format, add GITHUB_TOKEN for private repos

**Issue**: LLM API errors
- **Cause**: Invalid API key or rate limits
- **Fix**: Check `.env` configuration, verify API key is valid

---

## 📊 Database Schema

### Tasks Table
```sql
CREATE TABLE tasks (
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
CREATE TABLE memory (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    task_type   TEXT NOT NULL,
    key         TEXT NOT NULL,
    value       TEXT NOT NULL,
    created_at  TEXT NOT NULL
);
```

---

## 🔐 Security Considerations

- **API Keys**: Never commit `.env` file to version control
- **GitHub Tokens**: Use fine-grained tokens with minimal permissions
- **Code Analysis**: Local processing - code is not sent to external services except LLM API
- **Input Validation**: All inputs are validated before processing
- **CORS**: Configured for development - restrict origins in production

---

## 🚀 Deployment

### Production Considerations

1. **Use a production WSGI server**:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Configure environment variables**:
   - Set `APP_HOST` to your server IP
   - Use strong database credentials if using PostgreSQL instead of SQLite
   - Restrict CORS origins to your domain

3. **Enable HTTPS**:
   - Use a reverse proxy (nginx, traefik)
   - Configure SSL certificates

4. **Monitoring**:
   - Add logging configuration
   - Set up health check monitoring
   - Monitor LLM API usage and costs

---

## 📝 License

Built with ❤️ using LangGraph & FastAPI.

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:
- Write clear commit messages
- Add tests for new features
- Update documentation as needed
- Follow existing code style

---

## 📞 Support

For issues or questions:
- Check the troubleshooting section
- Review the GitHub issues
- Check the API debug endpoint: `/api/debug/llm`
