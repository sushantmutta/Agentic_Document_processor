import re
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm_client import GroqManager
from app.state import DocState

llm_manager = GroqManager()


def redact_pii(state: DocState) -> DocState:
    print("--- 🔒 Agent: Redactor ---")
    doc_type = (state.get("doc_type") or "document").lower().strip()
    text_to_redact = state["raw_text"]

    # 1. Regex Layer: High-Precision for Structured Data
    # Updated to catch the specific patterns in your 60475 invoice and common ID cards
    patterns = {
        "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "IBAN": r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b",
        "PHONE": r"\b(?:\+?\d{1,3}[- ]?)?\(?\d{3}\)?[- ]?\d{3}[- ]?\d{4}\b",
        "ID_NUMBER": r"\b[A-Z0-9]{6,12}\b",  # Common for Passports/DLs
        "DATE": r"\b\d{2}[./-]\d{2}[./-]\d{4}\b"
    }

    # 2. LLM Layer: High-Recall for Contextual Sensitive Data
    # We ask the LLM to focus on Names, Addresses, and Signatures
    system_prompt = (
        f"You are a Privacy Compliance Officer specializing in {doc_type} redaction. "
        "Your task is to identify and mask PERSONAL NAMES, BUSINESS NAMES (if sensitive), "
        "PHYSICAL ADDRESSES, and SIGNATURE placeholders. "
        "Replace them with [NAME_REDACTED] or [ADDRESS_REDACTED]. "
        "Return the FULL original text with only these masks applied. Do not summarize."
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=text_to_redact)
    ]

    # Invoke LLM for contextual PII
    response = llm_manager.invoke_with_fallback(messages)
    redacted_text = response.content

    # 3. Final Regex Scrub
    # This acts as a safety net to ensure common patterns are caught even if LLM misses them
    pii_types_found = []
    for label, pattern in patterns.items():
        if re.search(pattern, redacted_text):
            pii_types_found.append(label)
            redacted_text = re.sub(
                pattern, f"[{label}_REDACTED]", redacted_text)

    # 4. Update State
    state["redacted_text"] = redacted_text
    state["trace_log"].append({
        "agent": "redactor",
        "pii_types_scrubbed": pii_types_found + ["NAMES", "ADDRESSES"],
        "status": "completed",
        "doc_context": doc_type
    })

    return state
