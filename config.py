import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys and URLs
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama-3.3-70b-versatile")

# Email Settings
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")

# Database Path
DB_PATH = "sqlite:///database/todos.db"

# Ensure database directory exists
os.makedirs("database", exist_ok=True)
