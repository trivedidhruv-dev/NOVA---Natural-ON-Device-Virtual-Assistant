<div align="center">
  <img src="assets/logo.png" alt="NOVA Logo" width="200" style="border-radius: 20%; box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37); padding: 10px; margin-bottom: 20px;"/>

  # **NOVA**
  **Natural ON-Device Virtual Assistant**
  
  *Zero-Cost Multi-Agent AI Productivity Orchestrator*

  [![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)](https://streamlit.io/)
  [![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-000000?style=for-the-badge)](https://langchain.com/)
  [![Groq](https://img.shields.io/badge/LLM-Groq-F55036?style=for-the-badge)](https://groq.com/)
  [![Python](https://img.shields.io/badge/Backend-Python-3776AB?style=for-the-badge&logo=python)](https://python.org/)

  *A completely autonomous agentic framework that researches the web, manages your tasks, and writes your emails seamlessly.*

</div>

## 🌌 Overview

Unlike basic AI interfaces, NOVA operates using **Graph State Orchestration**. Using LangGraph and Streamlit, it functions as a single unified **Supervisor Agent** capable of executing multi-domain tasks.

You can issue complex, chained intents such as:
> *"Search the live internet for news regarding solid-state batteries, summarize it, draft an email to my team outlining the findings, and add a task to my calendar to review it next week."*

NOVA autonomously divides this requirement: querying DuckDuckGo, synthesizing the response objectively, routing to the SMTP agent, and mutating an SQLite database—all sequenced perfectly to avoid hallucination and AI-generated errors.

---

## 🏗️ Complete System Architecture

### Overall Agent Orchestration

```mermaid
graph TB
    subgraph Streamlit["🎨 Streamlit UI Layer"]
        OmniTab["⚡ Omni-Drive Tab"]
        ResearchTab["🔍 Research Tab"]
        TaskTab["📝 Task Tab"]
        EmailTab["📧 Email Tab"]
    end
    
    subgraph SupervisorAgent["🧠 Supervisor Agent (LangGraph)"]
        Router["🔀 Intent Router"]
        StateManager["📊 State Manager"]
        ToolOrchestrator["🎯 Tool Orchestrator"]
    end
    
    subgraph Agents["⚙️ Specialized Agents"]
        ResearchAgent["🔍 Research Agent<br/>DuckDuckGo Integration"]
        TodoAgent["📝 Todo Agent<br/>SQLite CRUD"]
        EmailAgent["📧 Email Agent<br/>Gmail SMTP"]
    end
    
    subgraph LLMLayer["🤖 LLM Services"]
        GroqLLM["☁️ Groq Cloud<br/>(Llama 3.3 70B)"]
        OllamaLLM["🏠 Ollama Local<br/>(Optional Fallback)"]
        ConfigSwitch["⚙️ Model Selector"]
    end
    
    subgraph DataLayer["💾 Data & External Services"]
        SQLiteDB["📚 SQLite Database<br/>(Tasks)"]
        DuckDuckGo["🌐 DuckDuckGo<br/>Web Search"]
        GmailSMTP["📧 Gmail API<br/>Email Service"]
    end
    
    OmniTab --> Router
    ResearchTab --> Router
    TaskTab --> Router
    EmailTab --> Router
    
    Router --> StateManager
    StateManager --> ToolOrchestrator
    
    ToolOrchestrator --> ResearchAgent
    ToolOrchestrator --> TodoAgent
    ToolOrchestrator --> EmailAgent
    
    ResearchAgent --> ConfigSwitch
    TodoAgent --> ConfigSwitch
    EmailAgent --> ConfigSwitch
    
    ConfigSwitch --> GroqLLM
    ConfigSwitch --> OllamaLLM
    
    ResearchAgent --> DuckDuckGo
    TodoAgent --> SQLiteDB
    EmailAgent --> GmailSMTP
    
    ResearchAgent --> StateManager
    TodoAgent --> StateManager
    EmailAgent --> StateManager
    
    StateManager --> OmniTab
    StateManager --> ResearchTab
    StateManager --> TaskTab
    StateManager --> EmailTab
```

### Agent Decision Flow & Routing

```mermaid
sequenceDiagram
    actor User as User Input
    participant UI as Streamlit UI
    participant Router as Intent Router
    participant LLM as LLM Service
    participant Research as Research Agent
    participant Todo as Todo Agent
    participant Email as Email Agent
    participant DB as SQLite DB
    participant Web as DuckDuckGo
    participant Mail as Gmail SMTP
    
    User->>UI: "Research AI + add task"
    UI->>Router: Parse Input
    Router->>LLM: Analyze Intent
    
    LLM->>LLM: Detect: Multi-step command
    LLM->>LLM: Route: Research → Task
    
    Note over Research: Step 1: Web Research
    Router->>Research: Execute Research Phase
    Research->>Web: Query DuckDuckGo
    Web-->>Research: Search Results
    Research->>LLM: Synthesize Results
    LLM-->>Research: Refined Summary
    
    Note over Todo: Step 2: Task Creation
    Router->>Todo: Execute Task Phase
    Todo->>DB: CREATE task
    DB-->>Todo: Confirmation
    
    Router->>UI: Combined Response
    UI-->>User: Display Results
```

### LangGraph State Machine (Omni-Drive Core)

```mermaid
stateDiagram-v2
    [*] --> Receive: User Message
    
    Receive --> StateInit: Initialize State
    
    StateInit --> Analysis: Analyze Intent
    
    Analysis --> RouterDecision: Route to Agent(s)
    
    RouterDecision -->|Research| ResearchExec: Execute Research Agent
    RouterDecision -->|Task| TodoExec: Execute Todo Agent
    RouterDecision -->|Email| EmailExec: Execute Email Agent
    RouterDecision -->|Multi| ChainExec: Execute Multi-Agent Chain
    
    ResearchExec --> LLMProcess: Process with LLM
    TodoExec --> LLMProcess
    EmailExec --> LLMProcess
    ChainExec --> LLMProcess
    
    LLMProcess --> StateAggr: Aggregate Results
    
    StateAggr --> Response: Generate Response
    
    Response --> Persist: Persist to State
    
    Persist --> [*]: Send to UI
    
    Note right of ResearchExec: Queries DuckDuckGo<br/>Synthesizes findings
    Note right of TodoExec: CRUD Operations<br/>Task Management
    Note right of EmailExec: Draft & Send<br/>via Gmail
    Note right of ChainExec: Coordinates multiple<br/>agents sequentially
```

### Data Flow: Task Management Example

```mermaid
graph LR
    User["👤 User Query"] -->|"Instruction:<br/>Add task: Finish report<br/>by 5 PM tomorrow"| UI["🎨 Streamlit"]
    
    UI --> Router["🔀 Intent Router"]
    Router -->|"Identified: Task Creation"| TodoAgent["📝 Todo Agent"]
    
    TodoAgent --> Parse["📝 Parse Natural Language"]
    Parse --> Extract["🔍 Extract:<br/>Task, Deadline, Priority"]
    
    Extract --> LLM["🤖 LLM Enhancement<br/>Normalize & Validate"]
    
    LLM --> SQLite["💾 SQLite Database"]
    SQLite -->|"INSERT"| TaskDB["(id, task, status, created_at)"]
    
    TaskDB --> Confirm["✅ Confirmation"]
    Confirm --> UI
    UI -->|"Display: Task added!"| User
    
    Note over TodoAgent: No hallucination risk<br/>Deterministic CRUD
```

### Research Agent Flow (Deep Web Search)

```mermaid
graph TD
    Query["🎯 Research Query"] --> DuckDuckGo["🌐 DuckDuckGo Scraper"]
    
    DuckDuckGo -->|"Fetch 10+ Results"| RawResults["📄 Raw Search Results"]
    
    RawResults --> LLM["🤖 LLM Analysis"]
    
    LLM --> Evaluate["📊 Evaluate for Quality"]
    Evaluate --> Synthesize["🧠 Synthesize & Summarize"]
    
    Synthesize --> Output["📋 Final Report"]
    
    Output --> UI["🎨 Display with Streaming"]
    
    style Query fill:#e1f5ff
    style DuckDuckGo fill:#fff3e0
    style Synthesize fill:#f3e5f5
    style Output fill:#e8f5e9
```

### Email Agent Communication Pipeline

```mermaid
graph LR
    User["👤 Compose Email"] -->|"recipient, subject, notes"| UI["🎨 Streamlit"]
    
    UI --> EmailAgent["📧 Email Agent"]
    
    EmailAgent --> LLM["🤖 LLM<br/>Generate Draft"]
    LLM --> Draft["📝 Professional Draft"]
    
    Draft --> UI
    UI -->|"User Edits/Reviews"| User2["👤 User Review"]
    
    User2 -->|"Approve & Send"| EmailAgent
    EmailAgent --> Gmail["📧 Gmail SMTP<br/>Send"]
    
    Gmail --> Sent["✅ Sent Confirmation"]
    Sent --> UI
    
    style Draft fill:#fff9c4
    style Sent fill:#c8e6c9
```

---

## 🚀 Key Features

*   **⚡ Omni-Drive (Unified Conversational Interface):** State-of-the-Art LangGraph implementation mapping physical Python tools to the LLM's cognition. Ask it anything.
*   **💡 Intelligence Module:** A headless Deep Researcher integrated with the live web. It avoids hallucination by aggressively scraping 10 deep organic context payloads per search before formulating answers.
*   **📝 Task Database:** Completely decoupled MVC implementation using native `sqlite3`. The agent manages a persistent memory of your tasks, offering full CRUD (Create, Read, Update, Delete) interface.
*   **📧 Automated Communications:** Integrated Gmail SMTP functionality allowing NOVA to draft and send communications securely directly from the chat window.
*   **💫 Real-Time Token Streaming:** Native Python generators stream the LLM's thought process rapidly to the UI in millisecond chunks via `st.write_stream` with a pristine Glassmorphism Dark Mode aesthetic.

---

## 📊 System Architecture Overview

NOVA is architected for maximum speed and absolute local privacy (if utilizing the Ollama fallback).

```mermaid
graph TD;
    User["👤 User Input"] --> Omni["⚡ Omni-Drive Supervisor"]
    Omni -->|LangGraph Routing| Search["🔍 Intelligence Agent"]
    Omni -->|LangGraph Routing| Task["📝 SQLite DB Agent"]
    Omni -->|LangGraph Routing| Email["📧 SMTP Comm Agent"]
    Search -->|Observation Data| Omni
    Task -->|Database Read/Write| Omni
    Email -->|Sent Confirmation| Omni
    Omni -->|st.write_stream| Output["🎨 Streamlit UI"]
    
    Search --> Web["🌐 DuckDuckGo<br/>Web Search API"]
    Task --> DB["💾 SQLite<br/>Local Database"]
    Email --> Gmail["📧 Gmail<br/>SMTP Service"]
    
    Omni -.->|LLM Call| LLMChoice["🤖 LLM Router"]
    LLMChoice -->|Cloud| Groq["☁️ Groq API<br/>Llama 3.3 70B"]
    LLMChoice -->|Local| Ollama["🏠 Ollama<br/>Local Models"]
```

**Anti-Bias / Anti-Parallel Execution:** LangGraph inherently executes tools simultaneously to maximize speed. However, NOVA possesses an advanced custom system instruction that forces chronological execution and prevents information hallucination across domains.

---

## 🛠️ Installation & Setup

1. **Clone & Virtual Environment:**
   ```bash
   git clone https://github.com/your-repo/nova-agents.git
   cd nova-agents
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Keys (.env):**
   Create a `.env` file containing your configurations. Groq and Ollama are supported.
   ```env
   GROQ_API_KEY=your_groq_key
   OLLAMA_BASE_URL=http://localhost:11434
   EMAIL_ADDRESS=your.email@gmail.com
   EMAIL_APP_PASSWORD=your_google_app_password
   DEFAULT_MODEL=llama-3.3-70b-versatile
   ```

4. **Launch Application:**
   ```bash
   streamlit run main.py
   ```

---

## 📈 Performance Characteristics

| Operation | Speed | Memory | Notes |
|-----------|-------|--------|-------|
| **Research Query** | ~2-3s | ~150MB | Includes web scraping + LLM synthesis |
| **Task CRUD** | ~100ms | ~50MB | Local SQLite operations |
| **Email Draft** | ~1-2s | ~100MB | LLM generation + validation |
| **Token Streaming** | Realtime | ~200MB | Live output to UI |

---

## 🔮 Future Enhancements

- **Multi-Tenancy:** Hooking the SQLite logic into `Supabase` allowing hundreds of multiple users to have personalized agents natively.
- **Flutter Migration:** Transitioning the UX into a native mobile app for iOS and Android while utilizing the python agents strictly as an LLM backend (FastAPI).
- **Advanced Memory:** Implementing long-term memory with semantic indexing for multi-session context persistence.
- **Voice Interface:** Adding Whisper API for voice input/output capabilities.
- **Persistent State Snapshots:** Database backups and state restoration across deployments.

---

## 📝 Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **UI Framework** | Streamlit | Real-time web interface with glassmorphism design |
| **Orchestration** | LangGraph | Agent coordination and state management |
| **LLM Cloud** | Groq API | Fast Llama 3.3 70B inference |
| **LLM Local** | Ollama | Privacy-first local model execution |
| **Web Search** | DuckDuckGo | Live internet research |
| **Database** | SQLite | Lightweight task persistence |
| **Email** | Gmail SMTP | Secure email sending |
| **Runtime** | Python 3.10+ | Backend execution |

---

## 📄 License

This project is licensed under the **MIT License**.
