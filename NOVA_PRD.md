# NOVA — Product Requirements Document

> **3-Agent AI Productivity App**
> Python + Streamlit + Groq API + Ollama

---

## 1. Product Overview

| Field | Detail |
|---|---|
| **App Name** | NOVA |
| **Type** | Python + Streamlit AI Agent App |
| **Version** | v1.0 |
| **Goal** | 3 independent AI agents in one app — Research, Todo, Email |
| **LLM Primary** | Groq API (free, no credit card) |
| **LLM Fallback** | Ollama (local, offline) |
| **Target User** | Anyone who wants free personal AI agents |

---

## 2. Problem Statement

Most AI productivity tools either:
- Cost money (ChatGPT Plus, Notion AI)
- Require technical setup
- Only do one thing

**NOVA solves this** — 3 agents, fully free, one app, zero complexity for the user.

---

## 3. Tech Stack

| Layer | Tool | Cost |
|---|---|---|
| UI | Streamlit | Free |
| LLM Primary | Groq API (Llama 3.3-70b) | Free |
| LLM Fallback | Ollama (llama3.2 local) | Free |
| Agent Framework | LangChain | Free |
| Todo Storage | SQLite | Free |
| Research | DuckDuckGo Search API | Free |
| Email Sending | Gmail SMTP | Free |
| Env Management | python-dotenv | Free |

**Total Infrastructure Cost: ₹0**

---

## 4. Project Structure

```
nova/
├── main.py                  # Streamlit entry point
├── config.py                # API keys & settings loader
├── llm_service.py           # Groq + Ollama switcher class
│
├── agents/
│   ├── todo_agent.py        # Todo logic + SQLite + LangChain tools
│   ├── research_agent.py    # DuckDuckGo + LLM summarizer
│   └── email_agent.py       # Draft email + Gmail SMTP sender
│
├── database/
│   └── todos.db             # Auto-created SQLite database
│
├── .env                     # API keys (never commit this)
└── requirements.txt         # All dependencies
```

---

## 5. Environment Variables

```env
GROQ_API_KEY=your_groq_key_here
EMAIL_ADDRESS=your@gmail.com
EMAIL_APP_PASSWORD=xxxx_xxxx_xxxx_xxxx
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=llama-3.3-70b-versatile
```

> **Note:** Get Groq API key free at console.groq.com — no credit card needed.
> Get Gmail App Password at myaccount.google.com → Security → App Passwords

---

## 6. LLM Switcher Logic

```
User toggles in sidebar
        ↓
if mode == "groq"   → ChatGroq(api_key, model)
if mode == "ollama" → OllamaLLM(base_url, model)
        ↓
Same LLM interface used by all 3 agents
```

- **Default:** Groq (works for everyone, no download needed)
- **Ollama:** Only works if Ollama is running on user's PC locally

---

## 7. Agent Specifications

---

### 7.1 ✅ Todo Agent

| Field | Detail |
|---|---|
| **Input** | Natural language text |
| **LLM Role** | Parse intent and call correct tool |
| **Storage** | SQLite — todos table |
| **Framework** | LangChain Agent with tools |

**Database Schema:**
```sql
CREATE TABLE todos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    task        TEXT NOT NULL,
    status      TEXT DEFAULT 'pending',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

**LangChain Tools:**
- `add_todo_tool` — adds new task
- `list_todos_tool` — returns all tasks
- `complete_todo_tool` — marks task done by id
- `delete_todo_tool` — removes task by id

**Example Natural Language Inputs:**
```
"Add buy groceries to my list"
"Show all my tasks"
"Mark task 3 as complete"
"Delete task 1"
```

**UI Elements:**
- Chat-style text input
- Run button
- Checklist display with Complete + Delete buttons per task

---

### 7.2 🔬 Research Agent

| Field | Detail |
|---|---|
| **Input** | Any search query |
| **Search Tool** | DuckDuckGoSearchRun (free, no API key) |
| **LLM Role** | Summarize raw search results clearly |
| **Output** | Clean markdown formatted summary |

**Flow:**
```
User types query
        ↓
DuckDuckGo fetches live results
        ↓
Raw results fed to LLM:
"Summarize these search results clearly: {results}"
        ↓
Clean AI summary returned to user
```

**UI Elements:**
- Text input for query
- Search & Summarize button
- Result displayed in st.markdown

---

### 7.3 📧 Email Agent

| Field | Detail |
|---|---|
| **Input** | Recipient email, subject, rough notes |
| **LLM Role** | Draft professional email from rough notes |
| **Sending** | Gmail SMTP (smtp.gmail.com, port 587) |
| **Auth** | Gmail App Password (not main password) |

**Flow:**
```
User fills: To + Subject + rough notes
        ↓
LLM drafts full professional email
        ↓
User previews and edits if needed
        ↓
User clicks Send
        ↓
smtplib sends via Gmail SMTP
        ↓
Success confirmation shown
```

**UI Elements:**
- st.text_input — To (email address)
- st.text_input — Subject
- st.text_area — Rough notes
- Draft Email button → shows preview
- Send Email button → sends + confirmation

---

## 8. UI Layout

```
┌─────────────────────────────────────────────┐
│  SIDEBAR                                    │
│  ─────────────────────────────────────────  │
│  🤖 NOVA                                    │
│                                             │
│  LLM Mode:                                  │
│  ● Groq (Online)   ○ Ollama (Offline)       │
│                                             │
│  Current Model: llama-3.3-70b-versatile     │
│  Status: ✅ Connected                       │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│  MAIN AREA                                  │
│  ─────────────────────────────────────────  │
│  [ 🔬 Research ] [ ✅ Todo ] [ 📧 Email ]   │
│                                             │
│  (Active tab content here)                  │
└─────────────────────────────────────────────┘
```

---

## 9. Requirements.txt

```
streamlit
langchain
langchain-groq
langchain-ollama
langchain-community
duckduckgo-search
sqlalchemy
python-dotenv
```

---

## 10. Error Handling

| Scenario | Handling |
|---|---|
| Groq API key missing | st.error — prompt user to add key in .env |
| Groq rate limit hit | st.warning — suggest switching to Ollama |
| Ollama not running | st.error — show how to start Ollama |
| Email send failed | st.error — check App Password setup |
| DuckDuckGo no results | st.info — suggest rephrasing query |

---

## 11. Build Order

| Step | Task | Estimated Time |
|---|---|---|
| 1 | config.py + llm_service.py | 30 mins |
| 2 | Todo Agent (SQLite + LangChain tools) | 1–2 hrs |
| 3 | Research Agent (DuckDuckGo + summary) | 1 hr |
| 4 | Email Agent (draft + SMTP send) | 1–2 hrs |
| 5 | main.py Streamlit UI (all 3 tabs) | 1 hr |
| 6 | Testing + error handling | 1 hr |

**Total: ~6–7 hours of focused work**

---

## 12. Run Instructions

```bash
# 1. Clone / create project
cd nova

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your keys to .env file

# 4. Run the app
streamlit run main.py

# 5. (Optional) For Ollama fallback
ollama serve
ollama pull llama3.2
```

---

## 13. Future Enhancements (v2.0)

| Feature | Description |
|---|---|
| Voice input | Speak to agents using mic |
| Flutter mobile app | Wrap this backend in a Flutter UI |
| Memory | Agents remember past conversations |
| WhatsApp integration | Send messages via WhatsApp API |
| Calendar Agent | 4th agent — manage Google Calendar |
| RAG Research | Upload PDFs, chat with them offline |

---

*NOVA v1.0 — Built for learning. Built to ship.*
