import streamlit as st
import requests
import json
from datetime import datetime
import time

# Page Configuration
st.set_page_config(
    page_title="Agentic Document Processor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme with readable fonts
st.markdown("""
    <style>
    .stApp { background-color: #1a1a1a; }
    [data-testid="stSidebar"] { background-color: #2d2d2d; }
    .stMarkdown, .stText, p, span, div { color: #e0e0e0 !important; font-size: 16px !important; line-height: 1.6 !important; }
    h1 { color: #ffffff !important; font-size: 42px !important; font-weight: 600 !important; margin-bottom: 20px !important; }
    .stButton > button { background-color: #4a9eff; color: white; font-size: 18px !important; font-weight: 500; padding: 12px 30px; border-radius: 8px; border: none; }
    .stButton > button:hover { background-color: #357abd; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(74, 158, 255, 0.4); }
    [data-testid="stMetricValue"] { font-size: 28px !important; color: #4a9eff !important; font-weight: 600 !important; }
    .streamlit-expanderHeader { background-color: #2d2d2d; color: #e0e0e0 !important; font-size: 18px !important; font-weight: 500; border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)

API_URL = "http://localhost:8000/process"

st.title("📄 Agentic Document Processor")
st.markdown(
    "### Intelligent document classification, extraction, validation, and redaction powered by LangGraph")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    try:
        response = requests.get("http://localhost:8000/docs", timeout=2)
        if response.status_code == 200:
            st.success("✅ API Server: Online")
        else:
            st.error("❌ API Server: Offline")
    except:
        st.error("❌ API Server: Not Running")

uploaded_file = st.file_uploader("Upload a PDF document", type=['pdf'])

if uploaded_file is not None:
    if st.button("🚀 Process Document", use_container_width=True):
        with st.spinner("🔄 Processing document journey..."):
            try:
                files = {"file": (uploaded_file.name,
                                  uploaded_file.getvalue(), "application/pdf")}
                response = requests.post(API_URL, files=files, timeout=300)

                if response.status_code == 200:
                    result = response.json()
                    st.success(
                        f"✅ Processed in {result.get('latency_ms', 0)}ms")

                    # Functional Tabs
                    tab1, tab2, tab3, tab4 = st.tabs(
                        ["📋 Data", "🔒 Redaction", "🔍 Agent Journey", "📄 Raw Response"])

                    with tab1:
                        st.markdown("### Validated Data")
                        val_data = result.get('validated_data', {})
                        if val_data:
                            for key, val in val_data.items():
                                st.write(
                                    f"**{key.replace('_', ' ').title()}:** `{val}`")
                        else:
                            st.info("No structured data extracted.")

                    with tab2:
                        st.markdown("### PII-Redacted Text")
                        st.text_area("Final Redacted Output", result.get(
                            'redacted_text', ''), height=300, label_visibility="collapsed")

                    # --- FIXED AGENT EXECUTION JOURNEY ---
                    with tab3:
                        st.markdown("### 🔍 Agent Execution Journey")

                        # CHANGED: Now looking for 'trace_log' to match your Raw JSON output
                        trace = result.get('trace_log', [])

                        if trace:
                            for i, step in enumerate(trace, 1):
                                agent = step.get('agent', 'Unknown Agent').replace(
                                    '_', ' ').title()
                                status = step.get(
                                    'status', 'Completed').title()

                                with st.expander(f"**Step {i}: {agent}** — *{status}*", expanded=(i == len(trace))):
                                    sa, sb = st.columns(2)
                                    with sa:
                                        if "model" in step:
                                            st.write(
                                                f"🤖 **Model:** `{step['model']}`")
                                        if "provider" in step:
                                            st.write(
                                                f"🌐 **Backend:** `{step['provider']}`")
                                    with sb:
                                        if "pii_types_scrubbed" in step:
                                            st.write(
                                                f"🔒 **Redacted:** {step['pii_types_scrubbed']}")
                                        if "fields_found" in step:
                                            st.write(
                                                f"📋 **Extracted:** {step['fields_found']}")

                                    st.markdown("---")
                                    st.json(step)

                                if i < len(trace):
                                    st.markdown(
                                        "<div style='text-align: center; color: #4a9eff; font-size: 20px;'>↓</div>", unsafe_allow_html=True)
                        else:
                            st.warning(
                                "⚠️ No trace log found. Please check backend state output.")

                    with tab4:
                        st.json(result)

                else:
                    st.error(f"❌ Backend Error: {response.text}")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: #808080;'>Built with ❤️ using LangGraph & FastAPI | Multi-Provider Support</div>", unsafe_allow_html=True)
