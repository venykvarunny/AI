# Demo Examples for Loom Video Recording

## 🎯 Ready-to-Use Demo Inputs

### **Demo 1: Code Review (0:30 - 1:30)**
**Input Content**:
```python
def calculate(a, b):
    return a + b
```

**Expected Results**:
- Language: Python detected
- Complexity Score: 5/100 (very simple)
- Security: No vulnerabilities
- API Documentation: Function signature with type hints
- Bug Triage: No issues detected

---

### **Demo 2: GitHub Repository Analysis (1:30 - 2:30)**
**Extra Context**: `https://github.com/tiangolo/fastapi`
**Input Content**: (leave empty)

**Expected Results**:
- Repository ingestion of 8 priority files
- Architecture overview (web framework, routing, middleware)
- Complete API documentation
- Security assessment
- Code quality metrics

---

### **Demo 3: Combined Analysis (2:30 - 3:30)**
**Extra Context**: `https://github.com/tiangolo/fastapi`
**Input Content**: `Review the authentication and security components for vulnerabilities and best practices`

**Expected Results**:
- Focused security analysis
- Authentication module documentation
- Vulnerability assessment
- Best practices recommendations
- Context-aware insights

---

### **Demo 4: Bug Triage (3:30 - 4:30)**
**Input Content**:
```
Traceback (most recent call last):
  File "app.py", line 42, in <module>
    main()
  File "app.py", line 38, in main
    process_data(data)
ValueError: invalid literal for int() with base 10: 'abc'
```

**Expected Results**:
- P3 severity classification
- Root cause: Type conversion error
- Multiple fix approaches
- Similar issue references from memory

---

## 🎬 Recording Checklist

### **Pre-Recording Setup**
- [ ] Application running at http://localhost:8000
- [ ] Loom extension installed and ready
- [ ] Microphone tested and working
- [ ] Browser window maximized (1920x1080)
- [ ] All demo inputs copied to clipboard
- [ ] API keys configured and working

### **During Recording**
- [ ] Start Loom recording (HD quality)
- [ ] Follow 5-minute timeline exactly
- [ ] Speak clearly and confidently
- [ ] Point out key UI elements
- [ ] Wait for each analysis to complete
- [ ] Show results before moving to next demo

### **Post-Recording**
- [ ] Stop Loom recording
- [ ] Review video quality
- [ ] Add title and description
- [ ] Generate shareable link
- [ ] Include in demo materials

---

## 📝 Voice Script for Recording

### **Introduction (0:00 - 0:30)**
"Welcome to the Multi-Agent Code Analyzer! This is an intelligent code analysis platform that uses specialized AI agents to automatically review code, generate documentation, and triage bugs. Let me show you how it works in just 5 minutes."

### **Code Review Demo (0:30 - 1:30)**
"First, let's analyze a Python function for security issues and code quality. I'll paste this simple function that calculates a sum. Notice how the system automatically detects this as Python code and runs it through our multi-agent pipeline. You can see the real-time progress as each agent processes the code."

### **Repository Analysis (1:30 - 2:30)**
"Now let's analyze an entire GitHub repository. I'll use the FastAPI repository as an example to show how our system intelligently ingests and analyzes multiple files. The system automatically detects this is a GitHub URL, fetches the repository structure, and prioritizes important files."

### **Combined Analysis (2:30 - 3:30)**
"Our most powerful feature is combined analysis. Let me analyze the authentication module of a repository while providing specific instructions. The system first ingests the repository, then focuses specifically on authentication components based on my instructions."

### **Bug Triage (3:30 - 4:30)**
"Finally, let's see how our bug triage agent analyzes stack traces and provides actionable fix recommendations. The system recognizes this as a type conversion error, assesses it as P3 severity, and provides multiple fix approaches."

### **Summary (4:30 - 5:00)**
"As you can see, the Multi-Agent Code Analyzer provides comprehensive analysis in seconds, not hours. Each task is stored in our persistent memory system, allowing the agents to learn from previous analyses. This platform transforms code review workflows from manual processes to automated, intelligent analysis."

---

## 🚀 Ready to Record

The application is running and all demo examples are prepared. You can now start the Loom recording and follow the 5-minute script exactly as outlined.

**Key Points to Emphasize**:
- Real-time processing and progress updates
- Multi-agent pipeline with 4 specialized agents
- Intelligent GitHub repository ingestion
- Context-aware combined analysis
- Actionable bug triage with fix suggestions

**Good luck with your recording!** 🎥
