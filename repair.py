# test_repair_loop.py
from app.agents.validator import validate_data
from app.agents.repair import repair_data


def test_heal():
    # Simulate a mistake from your European PDF
    bad_invoice_data = {
        "invoice_number": "60475",
        "vendor_name": "Morar Inc",
        "total_amount": "8.028,26 €",  # LLM forgot to convert to float
        "date": "11.02.2026"
    }

    state = {
        "doc_type": "invoice",
        "extracted_data": bad_invoice_data,
        "validated_data": None,
        "errors": [],
        "trace_log": []
    }

    # Validate -> Repair -> Validate Again
    state = validate_data(state)
    if state["errors"]:
        state = repair_data(state)
        state = validate_data(state)

    if not state["errors"] and isinstance(state["validated_data"]["total_amount"], float):
        print("✅ SUCCESS: The system self-healed and converted the currency string to a float!")


if __name__ == "__main__":
    test_heal()
