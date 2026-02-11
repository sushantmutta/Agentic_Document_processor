from app.schemas.invoice_schema import InvoiceSchema
from app.schemas.base_schema import IDCardSchema
from app.state import DocState
from pydantic import ValidationError

# Mapping doc types to their specific Pydantic models
SCHEMA_MAP = {
    "invoice": InvoiceSchema,
    "id_card": IDCardSchema
}


def validate_data(state: DocState) -> DocState:
    doc_type = state.get("doc_type")
    print(f"--- ✅ Agent: Validator ({doc_type}) ---")

    data = state.get("extracted_data")
    if not data:
        state["errors"].append("No data extracted to validate.")
        return state

    schema_class = SCHEMA_MAP.get(doc_type)
    if not schema_class:
        state["errors"].append(f"No validation schema for: {doc_type}")
        return state

    try:
        # Pydantic validates the data and cleans it (e.g., float conversion)
        validated_obj = schema_class(**data)
        state["validated_data"] = validated_obj.model_dump()
        state["errors"] = []  # Clear errors on success
        state["trace_log"].append({"agent": "validator", "status": "passed"})

    except ValidationError as e:
        # Extract precise error messages for the RepairAgent
        error_messages = [
            f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
        state["errors"] = error_messages
        state["trace_log"].append({
            "agent": "validator",
            "status": "failed",
            "errors": error_messages
        })
        print(f"⚠️ Validation failed for {doc_type}: {error_messages}")

    return state
