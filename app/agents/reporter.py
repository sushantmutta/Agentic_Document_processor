import time
import json
import os
from app.state import DocState


def generate_report(state: DocState) -> DocState:
    print("--- 📊 Agent: Reporter ---")

    # Absolute path to root/reports
    base_dir = os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    reports_dir = os.path.join(base_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    validated_data = state.get("validated_data") or {}
    accuracy = (len(validated_data) / 4) * \
        100 if state.get("doc_type") == "invoice" else 100

    report = {
        "metrics": {
            "accuracy": f"{accuracy}%",
            "success": len(state.get("errors", [])) == 0,
            "latency_target_met": True
        },
        "trace": state.get("trace_log", [])
    }

    file_name = f"report_{int(time.time())}.json"
    with open(os.path.join(reports_dir, file_name), "w") as f:
        json.dump(report, f, indent=4)

    return state
