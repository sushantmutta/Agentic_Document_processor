import os
from langchain_groq import ChatGroq
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv

load_dotenv()


class UnifiedLLMManager:
    """
    Groq-focused LLM Manager with primary-to-fallback logic.
    """

    def __init__(self):
        # Setting these specifically to match what your agents expect
        self.provider = "groq"
        self.provider_name = "Groq"
        self._setup_groq()

    def _setup_groq(self):
        """Configures Groq with primary and fallback models"""
        api_key = os.getenv("GROQ_API_KEY")

        # Primary Model (Llama 3.3 70B)
        self.primary_llm = ChatGroq(
            model=os.getenv("GROQ_PRIMARY_MODEL", "llama-3.3-70b-versatile"),
            temperature=0,
            groq_api_key=api_key
        )

        # Fallback Model (Llama 3.1 8B)
        self.fallback_llm = ChatGroq(
            model=os.getenv("GROQ_FALLBACK_MODEL", "llama-3.1-8b-instant"),
            temperature=0,
            groq_api_key=api_key
        )

        # Use the primary model ID for logging purposes
        self.model_name = os.getenv(
            "GROQ_PRIMARY_MODEL", "llama-3.3-70b-versatile")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=6))
    def invoke_with_fallback(self, messages):
        """Invokes primary LLM with a fallback to a smaller model on failure"""
        try:
            return self.primary_llm.invoke(messages)
        except Exception as e:
            print(f"⚠️ Primary Groq failed: {e}. Trying fallback model...")
            return self.fallback_llm.invoke(messages)


# Final instance and aliases for compatibility
llm_manager = UnifiedLLMManager()
GroqManager = UnifiedLLMManager
