import json
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm_client import GroqManager
from app.state import DocState

llm_manager = GroqManager()


def repair_data(state: DocState) -> DocState:
    print("--- 🔧 Agent: Repairman ---")

    # 1. Initialize or increment the attempt counter
    current_attempts = state.get("repair_attempts", 0)
    state["repair_attempts"] = current_attempts + 1

    errors = state.get("errors", [])
    bad_json = state.get("extracted_data", {})
    doc_type = state.get("doc_type")

    # 2. Construct the prompt with the specific validation errors
    system_prompt = (
        f"You are a data correction specialist for {doc_type}s. "
        f"The following JSON failed validation with these errors: {', '.join(errors)}. "
        "Fix the JSON so it is 100% compliant with the schema. "
        "IMPORTANT: Return ONLY the corrected RAW JSON. No markdown (no ```json), no conversation."
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Original Bad JSON: {json.dumps(bad_json)}")
    ]

    # 3. Invoke Groq (Llama 3.3 70B)
    response = llm_manager.invoke_with_fallback(messages)

    try:
        # 4. Clean and Parse the response
        clean_content = response.content.replace(
            "```json", "").replace("```", "").strip()
        state["extracted_data"] = json.loads(clean_content)

        # Log success in the trace
        state["trace_log"].append({
            "agent": "repairman",
            "status": "fixed_attempted",
            "attempt": state["repair_attempts"]
        })

    except Exception as e:
        error_msg = f"Repairman parsing error: {str(e)}"
        state["errors"].append(error_msg)
        state["trace_log"].append({
            "agent": "repairman",
            "status": "failed",
            "error": error_msg
        })

    return state
