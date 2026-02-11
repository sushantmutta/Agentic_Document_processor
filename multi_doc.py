# test_multi_doc.py
from app.agents.classifier import classify_doc
from app.agents.extractor import extract_data


def test_id_flow():
    # Simulated ID Card text
    id_text = "REPUBLIC OF INDIA. Name: FELIX STEHR. ID: 1234-5678-9012. DOB: 01/01/1990."

    state = {"raw_text": id_text, "doc_type": None,
             "extracted_data": None, "trace_log": [], "errors": []}

    # 1. Classify
    state = classify_doc(state)
    print(f"Doc Type: {state['doc_type']}")

    # 2. Extract (Should use ID prompt)
    state = extract_data(state)
    print(f"Extracted: {state['extracted_data']}")


if __name__ == "__main__":
    test_id_flow()
