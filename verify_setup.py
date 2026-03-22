#!/usr/bin/env python
"""
NOVA Setup Verification Script
This script checks if all components are properly configured.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 60)
print("[NOVA] Setup Verification")
print("=" * 60)
print()

# Check Python version
python_version = sys.version.split()[0]
print(f"[OK] Python Version: {python_version}")
print()

# Check environment file
env_file = ".env"
if os.path.exists(env_file):
    print(f"[OK] Environment file found: {env_file}")
else:
    print(f"[ERROR] Environment file not found: {env_file}")
    sys.exit(1)
print()

# Check API Keys
print("[KEYS] API Configuration:")
print("-" * 60)

groq_key = os.getenv("GROQ_API_KEY", "")
if groq_key and groq_key != "your_groq_key_here":
    print(f"[OK] GROQ_API_KEY: Configured")
else:
    print(f"[WARN] GROQ_API_KEY: Not configured (will need Groq key to use cloud mode)")
print()

ollama_url = os.getenv("OLLAMA_BASE_URL", "")
if ollama_url:
    print(f"[OK] OLLAMA_BASE_URL: {ollama_url}")
else:
    print(f"[WARN] OLLAMA_BASE_URL: Not set (will use default: http://localhost:11434)")
print()

email_address = os.getenv("EMAIL_ADDRESS", "")
if email_address and "@" in email_address:
    print(f"[OK] EMAIL_ADDRESS: Configured")
else:
    print(f"[WARN] EMAIL_ADDRESS: Not configured (will need for email sending)")
print()

email_password = os.getenv("EMAIL_APP_PASSWORD", "")
if email_password and email_password != "xxxx_xxxx_xxxx_xxxx":
    print(f"[OK] EMAIL_APP_PASSWORD: Configured")
else:
    print(f"[WARN] EMAIL_APP_PASSWORD: Not configured (will need for email sending)")
print()

# Check database
print("[DB] Database Configuration:")
print("-" * 60)
db_path = "database/todos.db"
if os.path.exists(db_path):
    print(f"[OK] Database exists: {db_path}")
else:
    print(f"[WARN] Database not found: {db_path} (will be created on first use)")
print()

# Check dependencies
print("[PKG] Dependencies:")
print("-" * 60)
try:
    import streamlit
    print(f"[OK] Streamlit: {streamlit.__version__}")
except ImportError:
    print(f"[ERROR] Streamlit: Not installed")

try:
    import langchain
    print(f"[OK] LangChain: {langchain.__version__}")
except ImportError:
    print(f"[ERROR] LangChain: Not installed")

try:
    import langchain_groq
    print(f"[OK] LangChain-Groq: Installed")
except ImportError:
    print(f"[ERROR] LangChain-Groq: Not installed")

try:
    import langchain_ollama
    print(f"[OK] LangChain-Ollama: Installed")
except ImportError:
    print(f"[ERROR] LangChain-Ollama: Not installed")

try:
    import sqlalchemy
    print(f"[OK] SQLAlchemy: Installed")
except ImportError:
    print(f"[ERROR] SQLAlchemy: Not installed")
print()

# Check agent modules
print("[AGENTS] Agent Modules:")
print("-" * 60)
try:
    from agents.todo_agent import TodoAgent
    print(f"[OK] TodoAgent: Loaded")
except Exception as e:
    print(f"[ERROR] TodoAgent: Error - {str(e)}")

try:
    from agents.research_agent import ResearchAgent
    print(f"[OK] ResearchAgent: Loaded")
except Exception as e:
    print(f"[ERROR] ResearchAgent: Error - {str(e)}")

try:
    from agents.email_agent import EmailAgent
    print(f"[OK] EmailAgent: Loaded")
except Exception as e:
    print(f"[ERROR] EmailAgent: Error - {str(e)}")
print()

# Summary
print("=" * 60)
print("[SUMMARY] Configuration Guide")
print("=" * 60)
print()
print("To use NOVA fully:")
print()
print("1. Update .env with your GROQ_API_KEY:")
print("   - Get a key at: https://console.groq.com/keys")
print()
print("2. Configure Gmail (optional, for email sending):")
print("   - Enable 2FA on your Gmail account")
print("   - Generate an app password at:")
print("     https://myaccount.google.com/apppasswords")
print()
print("3. Install and run Ollama (optional, for local inference):")
print("   - Download from: https://ollama.ai")
print("   - Run: ollama pull llama3.2")
print()
print("4. Launch the application:")
print("   streamlit run main.py")
print()
print("=" * 60)
print("[DONE] Verification Complete!")
print("=" * 60)