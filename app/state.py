from typing import TypedDict, List, Optional, Any


class DocState(TypedDict):
    raw_text: str
    file_path: str
    doc_type: Optional[str]
    extracted_data: Optional[dict]
    validated_data: Optional[dict]
    redacted_text: Optional[str]
    errors: List[str]
    trace_log: List[dict]
    repair_attempts: int
