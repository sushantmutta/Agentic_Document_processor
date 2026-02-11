import os
from langchain_groq import ChatGroq
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv

load_dotenv()


class GroqManager:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in .env")

        # Primary: High reasoning for complex extraction
        self.primary_llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            groq_api_key=self.api_key
        )

        # Fallback: Instant model if 70B hits a rate limit
        self.fallback_llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            groq_api_key=self.api_key
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=6))
    def invoke_with_fallback(self, messages):
        try:
            return self.primary_llm.invoke(messages)
        except Exception as e:
            print(f"⚠️ Groq Primary failed: {e}. Trying fallback...")
            return self.fallback_llm.invoke(messages)
