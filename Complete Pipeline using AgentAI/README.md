# AgentOps Monitor ⚡

A premium multi-agent orchestration pipeline built with **LangGraph**, **FastAPI**, and **SQLite**. AgentOps Monitor automates backend workflows like code reviews, API documentation, and bug triaging using specialized AI agents.

## 🌟 Features

- **4 Specialized Agents**: 
  - `Orchestrator`: Routes tasks and manages state.
  - `Code Review`: Statically analyzes code (AST) and scans for security risks.
  - `API Doc Gen`: Extracts function signatures and generates Markdown docs.
  - `Bug Triage`: Analyzes stack traces and suggests fixes with severity ranking.
- **Persistent Memory**: Uses SQLite to store task history and "recall" patterns across sessions.
- **Tool Calling**: Integrated tools for GitHub API, AST parsing, and regex pattern matching.
- **Modern UI**: Dark-mode, glassmorphic single-page application for real-time monitoring.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- OpenAI API Key or Groq API Key (Recommended: Groq is faster and free-tier friendly)
- GitHub Token (Optional, for private repo access)

### Installation

1. **Clone and Setup**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

3. **Run the App**
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   Open `http://localhost:8000` in your browser.

## 🏗️ Project Structure
- `app/agents/`: specialized agent logic and LangGraph orchestrator.
- `app/tools/`: GitHub and Code analysis utilities.
- `app/memory/`: SQLite persistence layer.
- `ui/`: Frontend assets.

## 🛠️ Usage
- **Code Review**: Paste a Python snippet to see security scans and quality scoring.
- **API Doc**: Provide code or a GitHub repo to generate technical specifications.
- **Bug Triage**: Paste a traceback or error log to get a severity assessment and fix.

---
Built with ❤️ using LangGraph & FastAPI.
