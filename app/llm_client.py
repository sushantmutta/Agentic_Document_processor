import os
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv

load_dotenv()


class UnifiedLLMManager:
    """
    Unified LLM Manager supporting multiple providers (Ollama, Groq).
    Provider is selected via LLM_PROVIDER environment variable.
    """
    
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.provider_name = self.provider  # For logging
        
        if self.provider == "ollama":
            self._setup_ollama()
        elif self.provider == "groq":
            self._setup_groq()
        else:
            raise ValueError(
                f"Unsupported LLM provider: '{self.provider}'. "
                f"Supported providers: 'ollama', 'groq'"
            )
    
    def _setup_ollama(self):
        """Configure Ollama (local) LLM provider"""
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        primary_model = os.getenv("OLLAMA_PRIMARY_MODEL", "llama3.1:8b")
        fallback_model = os.getenv("OLLAMA_FALLBACK_MODEL", "llama3.1:8b")
        
        print(f"🤖 Initializing Ollama provider: {primary_model}")
        
        self.primary_llm = ChatOllama(
            model=primary_model,
            base_url=base_url,
            temperature=0
        )
        
        self.fallback_llm = ChatOllama(
            model=fallback_model,
            base_url=base_url,
            temperature=0
        )
        
        self.model_name = primary_model
    
    def _setup_groq(self):
        """Configure Groq (cloud) LLM provider"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found in .env. "
                "Get your key from: https://console.groq.com"
            )
        
        primary_model = os.getenv("GROQ_PRIMARY_MODEL", "llama-3.3-70b-versatile")
        fallback_model = os.getenv("GROQ_FALLBACK_MODEL", "llama-3.1-8b-instant")
        
        print(f"🤖 Initializing Groq provider: {primary_model}")
        
        self.primary_llm = ChatGroq(
            model=primary_model,
            temperature=0,
            groq_api_key=api_key
        )
        
        self.fallback_llm = ChatGroq(
            model=fallback_model,
            temperature=0,
            groq_api_key=api_key
        )
        
        self.model_name = primary_model
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=6))
    def invoke_with_fallback(self, messages):
        """
        Invoke LLM with automatic fallback on failure.
        
        Args:
            messages: List of LangChain messages (SystemMessage, HumanMessage, etc.)
            
        Returns:
            LLM response object with .content attribute
            
        Raises:
            Exception: If both primary and fallback models fail
        """
        try:
            return self.primary_llm.invoke(messages)
        except Exception as e:
            print(f"⚠️ {self.provider.capitalize()} Primary failed: {e}. Trying fallback...")
            try:
                return self.fallback_llm.invoke(messages)
            except Exception as fallback_error:
                print(f"❌ Fallback also failed: {fallback_error}")
                raise Exception(
                    f"Both primary and fallback LLMs failed for provider '{self.provider}'"
                ) from fallback_error


# Backward compatibility: Keep GroqManager as alias
# This allows existing code to work without changes
GroqManager = UnifiedLLMManager
