from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
import config

class LLMService:
    @staticmethod
    def get_llm(mode: str = "groq"):
        """
        Returns a LangChain LLM based on the selected mode.
        If mode is 'groq', it uses the Groq API.
        If mode is 'ollama', it uses the local Ollama instance.
        """
        if mode == "groq":
            if not config.GROQ_API_KEY or config.GROQ_API_KEY == "your_groq_key_here":
                raise ValueError("❌ GROQ_API_KEY is not set or still has placeholder value. Please update your .env file.")
            return ChatGroq(
                api_key=config.GROQ_API_KEY,
                model=config.DEFAULT_MODEL
            )
        elif mode == "ollama":
            try:
                return ChatOllama(
                    base_url=config.OLLAMA_BASE_URL,
                    model="llama3.2"
                )
            except Exception as e:
                raise ValueError(f"❌ Failed to connect to Ollama: {str(e)}. Is Ollama running?")
        else:
            # Default to Groq if an unknown mode is provided
            if not config.GROQ_API_KEY or config.GROQ_API_KEY == "your_groq_key_here":
                raise ValueError("❌ GROQ_API_KEY is not set or still has placeholder value. Please update your .env file.")
            return ChatGroq(
                api_key=config.GROQ_API_KEY,
                model=config.DEFAULT_MODEL
            )
