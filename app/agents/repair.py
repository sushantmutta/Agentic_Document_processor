import json
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm_client import UnifiedLLMManager
from app.state import DocState

llm_manager = UnifiedLLMManager()


def repair_data(state: DocState) -> DocState:
    print("--- 🔧 Agent: Repairman ---")

    # 1. Initialize or increment the attempt counter
    current_attempts = state.get("repair_attempts", 0)
    state["repair_attempts"] = current_attempts + 1

    errors = state.get("errors", [])
    bad_json = state.get("extracted_data", {})
    doc_type = state.get("doc_type")

    # 2. Build schema information based on document type
    schema_info = ""
    if doc_type == "invoice":
        schema_info = """
INVOICE SCHEMA:
- invoice_number (string, required): Alphanumeric identifier
- vendor_name (string, required): Company/person name
- total_amount (float, required): Numeric value without currency symbols
- date (string, required): Format YYYY-MM-DD"""
    elif doc_type == "id_card":
        schema_info = """
ID CARD SCHEMA:
- full_name (string, required): First and last name
- id_number (string, required): Alphanumeric identifier
- date_of_birth (string, required): Format YYYY-MM-DD
- expiry_date (string, required): Format YYYY-MM-DD"""
    else:
        schema_info = "Schema information not available for this document type."

    # 3. Construct the enhanced prompt with specific validation errors and schema
    system_prompt = f"""You are an expert data validation and repair specialist.

TASK: Fix the JSON data to pass schema validation.

DOCUMENT TYPE: {doc_type}

VALIDATION ERRORS:
{', '.join(errors)}

{schema_info}

COMMON FIXES:
1. Date Format: Must be YYYY-MM-DD
   - Wrong: "15/01/2024", "Jan 15, 2024", "15.01.2024"
   - Correct: "2024-01-15"

2. Amount Format: Must be float without currency symbols
   - Wrong: "$1,234.56", "1.234,56 EUR", "€8.028,26"
   - Correct: 1234.56, 8028.26

3. Required Fields: Cannot be null or empty string
   - If missing, try to infer from original document context
   - If impossible to infer, use null

4. String Cleaning: Remove extra whitespace
   - Wrong: "  John   Doe  ", "\\nAcme Corp\\n"
   - Correct: "John Doe", "Acme Corp"

5. Type Conversion:
   - Amounts must be numbers (float), not strings
   - Dates must be strings in YYYY-MM-DD format

REPAIR STRATEGY:
1. Read the validation errors carefully
2. Identify which fields are problematic
3. Apply the appropriate fix from COMMON FIXES above
4. Verify all required fields are present and correctly formatted
5. Ensure data types match schema requirements

OUTPUT FORMAT: Return ONLY the corrected raw JSON object (no markdown, no ```json tags, no explanations)

ORIGINAL DATA TO FIX:
{json.dumps(bad_json, indent=2)}"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content="Please fix the JSON data according to the schema and validation errors.")
    ]

    # 4. Invoke LLM with fallback
    response = llm_manager.invoke_with_fallback(messages)

    try:
        # 5. Clean and Parse the response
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
