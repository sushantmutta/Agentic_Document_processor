from langchain_core.messages import HumanMessage, SystemMessage
from app.llm_client import GroqManager
from app.state import DocState

# Initialize the Groq Manager
llm_manager = GroqManager()


def classify_doc(state: DocState) -> DocState:
    """
    Determines document type using Groq Llama models.
    Routes to: [invoice, id_card, other]
    """
    print("--- 🔍 Agent: Classifier (Groq) ---")

    # Access the model name dynamically from the manager
    # Assuming your GroqManager has a 'model_name' or 'model' attribute
    active_model = getattr(llm_manager, 'model_name', 'llama-3.3-70b')

    system_prompt = (
        "You are a professional document classifier. "
        "Categorize the input text into exactly ONE of the following: "
        "[invoice, id_card, other]. Return ONLY the word. Do not explain."
    )

    # Send a snippet to minimize token usage on the free tier
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=f"Classify this text:\n\n{state['raw_text'][:2000]}")
    ]

    response = llm_manager.invoke_with_fallback(messages)
    doc_type = response.content.strip().lower()

    # Update State
    state["doc_type"] = doc_type

    # Log for Responsible AI reporting - now using the variable
    state["trace_log"].append({
        "agent": "classifier",
        "output": doc_type,
        "model": active_model,
        "provider": "groq"
    })

    return state
