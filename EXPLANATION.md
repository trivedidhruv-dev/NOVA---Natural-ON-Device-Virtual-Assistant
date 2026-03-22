# 🌌 NOVA: Natural ON-Device Virtual Assistant
**Project Overview & Technical Explanation**

## 1. What is NOVA?
NOVA is a centralized, AI-powered personal productivity suite built entirely in Python. Unlike standard ChatGPT interfaces, NOVA operates as a **Multi-Agent System (MAS)**. It is capable of autonomously executing code, querying databases, searching the live internet, and communicating via email to fulfill complex, multi-step user prompts natively.

The platform is designed to be **Zero-Cost** and highly modular, utilizing powerful open-source libraries and APIs.

---

## 2. Core Capabilities (The Agents)
NOVA is composed of three specialized sub-agents and one master orchestrator:

1.  **⚡ Omni-Drive (The Supervisor):** Powered by LangGraph, this is the main conversational interface. It acts as the "brain," analyzing the user's intent and dynamically routing commands to the physical tools (e.g., "Research X, summarize it, and save it to my tasks").
2.  **🔍 Intelligence (Research Agent):** Designed to combat AI hallucinations, this agent connects directly to the Live Internet via the DuckDuckGo Search API. It gathers highly objective context payloads before generating answers.
3.  **📝 Tasks (Todo Agent):** A fully functional Database Agent. It translates natural language into direct SQLite Database queries, allowing users to add, list, complete, or delete To-Do items simply by chatting.
4.  **📧 Communications (Email Agent):** A secure networking agent connecting securely to Gmail SMTP. It can draft professional correspondence and send out live emails automatically.

---

## 3. Architecture Deep Dive

### The Tech Stack
*   **Frontend:** `Streamlit`. The UI utilizes custom CSS to implement a modern a "Glassmorphism" aesthetic with a native dark mode, typing-stream UI, and interactive widgets.
*   **AI Engine & Orchestration:** `LangChain` & `LangGraph`.
*   **LLM Providers:** `Groq API` (delivering ultra-fast open-source intelligence via Llama-3-70B) and `Ollama` (allowing the entire system to run 100% locally and offline on your own GPU/CPU for privacy).
*   **Database:** `SQLite` linked natively through standard Python libraries (`sqlite3`, `pandas`).

### How LangGraph (The Omni-Drive) Works
Traditional AI chat tools fail when asked to do multiple complex tasks. NOVA solves this using **Graph State Orchestration**:
1.  **Input:** The user types: *"Find the latest news on SpaceX, and email the summary to John."*
2.  **State Initiation:** The prompt enters the LangGraph `MessagesState`.
3.  **Supervisor Node:** The LLM processes the message and recognizes it needs two tools. 
4.  **Sequential Execution:** Instead of firing blindly, the graph halts. It triggers the `google_search_tool`, scrapes the internet, and returns the factual data as an *Observation* back to the graph.
5.  **Synthesis & Dispatch:** In the *next turn*, the LLM reads the scraped data. It then triggers the `send_email_tool`, formulating the email using the exact live data it just gathered.
6.  **Streaming Output:** Finally, the LLM streams the completion summary back to the Streamlit UI token-by-token for a blazing fast UX.

---

## 4. Key Technical Breakthroughs & Highlights
When explaining this project, emphasize these technical accomplishments:

*   **Real-Time Token Streaming:** We broke out of typical blocking UI wait-states (`st.spinner`) by natively implementing `.stream()` generators. The UI responds instantly just like ChatGPT.
*   **Sequential Tool Guardrails:** LangGraph natively attempts to execute tools in parallel (Race Conditions), meaning an AI might try to send an email *before* the search data finishes arriving. We injected strict chronologic anti-bias instructions into the LLM's core system prompt to force it to wait and sequence its actions perfectly.
*   **MVC Decoupling:** The project is strictly decoupled. the Streamlit (`main.py`) handles absolutely zero database logic. All SQL mutations are abstracted entirely into `agents/todo_agent.py`, allowing the backend to scale independently of the UI.
*   **Offline Fallback:** If the user loses internet connection, the architecture effortlessly toggles via `LLMService` to a local `Ollama` server for extreme privacy.
