import io
import time
import traceback
import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from pypdf import PdfReader
from app.graph import app as langgraph_pipeline
from app.state import DocState

# Disable LangSmith tracing if no key is present to prevent 401 errors
if not os.getenv("LANGCHAIN_API_KEY"):
    os.environ["LANGCHAIN_TRACING_V2"] = "false"

api = FastAPI(title="Groq-Agentic Processor")


@api.post("/process")
async def process_document(file: UploadFile = File(...)):
    start_time = time.time()
    try:
        content = await file.read()
        pdf_reader = PdfReader(io.BytesIO(content))
        raw_text = "\n".join([p.extract_text()
                             for p in pdf_reader.pages if p.extract_text()])

        if not raw_text.strip():
            raise ValueError("No extractable text found in PDF.")

        initial_state = DocState(
            raw_text=raw_text, file_path=file.filename, doc_type=None,
            extracted_data={}, validated_data={}, redacted_text="",
            errors=[], trace_log=[], repair_attempts=0
        )

        final_state = langgraph_pipeline.invoke(initial_state)
        latency = round((time.time() - start_time) * 1000, 2)

        # Explicitly map trace_log to trace for the frontend
        return {**final_state, "trace": final_state.get("trace_log"), "latency_ms": latency}
    except Exception as e:
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))
