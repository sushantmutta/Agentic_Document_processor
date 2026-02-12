from app.graph import app
from app.state import DocState

def run_pipeline():
    # Simulated input text from your PDF
    input_text = """
    Invoice 60475. Vendor: Morar Inc. Date: 11.02.2026. 
    Total: 8.028,26 €. Bank: SM27V05466203678345813LKDPQ.
    Contact: christop95@adams.net
    """
    
    initial_state = DocState(
        raw_text=input_text,
        file_path="60475_20250304.pdf",
        doc_type=None,
        extracted_data=None,
        validated_data=None,
        redacted_text=None,
        errors=[],
        trace_log=[]
    )

    print("🚀 Starting Agentic Pipeline...")
    final_state = app.invoke(initial_state)
    
    print("\n--- FINAL OUTPUT ---")
    print(f"Redacted Text: {final_state['redacted_text'][:100]}...")
    print(f"Validated JSON: {final_state['validated_data']}")

if __name__ == "__main__":
    run_pipeline()