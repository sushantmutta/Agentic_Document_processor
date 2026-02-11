# validate_classifier.py
from app.agents.classifier import classify_doc
from app.state import DocState


def validate():
    # Text snippet from your 60475 invoice
    invoice_text = "Morar Inc. Wisoky Fords 153. Invoice 60475. Date: 11.02.2026."

    state: DocState = {
        "raw_text": invoice_text,
        "doc_type": None,
        "trace_log": [],
        "errors": []
    }

    result = classify_doc(state)
    print(f"🎯 Classifier Result: {result['doc_type']}")

    if result["doc_type"] == "invoice":
        print("✅ SUCCESS: Groq is live and classifying correctly.")


if __name__ == "__main__":
    validate()
