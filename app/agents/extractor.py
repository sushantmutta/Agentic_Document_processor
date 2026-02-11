import json
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm_client import GroqManager
from app.state import DocState

llm_manager = GroqManager()

# Specialized prompts for different document types
PROMPTS = {
    "invoice": (
        "Extract: invoice_number, vendor_name, total_amount, and date. "
        "Convert European amounts (8.028,26) to standard floats (8028.26)."
    ),
    "id_card": (
        "Extract: full_name, id_number, date_of_birth, and expiry_date. "
        "Clean all whitespace and return exactly as written on the card."
    )
}


def extract_data(state: DocState) -> DocState:
    """
    Agent: Extractor
    Logic: Uses specialized prompts to extract structured JSON from raw text.
    """
    doc_type = (state.get("doc_type") or "other").lower().strip()
    print(f"--- 📝 Agent: Extractor ({doc_type}) ---")

    # Handle unsupported types early
    if doc_type not in PROMPTS:
        state["errors"].append(
            f"Unsupported document type for extraction: {doc_type}")
        state["trace_log"].append(
            {"agent": "extractor", "status": "skipped", "reason": "unsupported_type"})
        return state

    system_prompt = (
        f"You are a specialized {doc_type} extractor. {PROMPTS[doc_type]} "
        "CRITICAL: Return ONLY the raw JSON object. Do not include markdown formatting like ```json. "
        "If a field is missing, use null."
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Document Text:\n\n{state['raw_text']}")
    ]

    # Invoke Groq with fallback
    response = llm_manager.invoke_with_fallback(messages)

    try:
        # Clean the response string of any common LLM debris
        clean_content = response.content.replace(
            "```json", "").replace("```", "").strip()
        extracted_json = json.loads(clean_content)

        state["extracted_data"] = extracted_json
        state["trace_log"].append({
            "agent": f"extractor_{doc_type}",
            "status": "success",
            "fields_found": list(extracted_json.keys())
        })

    except Exception as e:
        error_msg = f"Extraction parse error: {str(e)}"
        state["errors"].append(error_msg)
        state["trace_log"].append(
            {"agent": "extractor", "status": "failed", "error": error_msg})

    return state
