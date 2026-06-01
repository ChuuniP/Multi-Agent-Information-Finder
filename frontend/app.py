import streamlit as st
import httpx
import os
import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv

# Ensure the project root is on sys.path when running the frontend directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# from src.utils.pdf_export import markdown_to_pdf


load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern design and layout (sleek dark mode / high aesthetics)
st.markdown("""
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Main container background */
    .stApp {
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    /* Sidebar customization */
    .css-1d391zw, [data-testid="stSidebar"] {
        background-color: #1e293b;
        border-right: 1px solid #334155;
    }
    
    /* Card design */
    .source-card {
        background-color: #1e293b;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        border: 1px solid #334155;
        transition: transform 0.2s, border-color 0.2s;
    }
    
    .source-card:hover {
        transform: translateY(-2px);
        border-color: #3b82f6;
    }
    
    .score-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    .score-high {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    
    .score-medium {
        background-color: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }
    
    .score-low {
        background-color: rgba(239, 68, 68, 0.15);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }
    
    /* Headers styling */
    h1, h2, h3 {
        color: #f8fafc !important;
    }
    
    /* Custom divider line with gradient */
    .gradient-line {
        height: 4px;
        background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
        border-radius: 2px;
        margin-bottom: 25px;
    }
    
    /* Hide sidebar completely */
    [data-testid="stSidebar"] {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

# Define backend parameters (sidebar is hidden)
api_port = int(os.getenv("PORT", "8000"))
backend_url = os.getenv("BACKEND_URL", "https://multi-agent-information-finder.onrender.com")
max_sources = 5

# Main header UI
st.title("🔍 Multi-Agent Information Finder")
st.markdown("<div class='gradient-line'></div>", unsafe_allow_html=True)
st.markdown("Enter a topic or question to retrieve related sources and detailed summaries of their contents.")

# Search controls
topic_input = st.text_input("Enter Topic to Find Sources:", placeholder="e.g., Deep learning advancements in healthcare 2026")

col1, col2 = st.columns([1, 4])
with col1:
    search_button = st.button("Find Sources & Summaries", type="primary", use_container_width=True)

if search_button and topic_input.strip():
    with st.status("🔬 Initiating multi-agent research process...", expanded=True) as status:
        try:
            # Step 1 notification
            status.update(label="📡 Agent 1: Searching the web via Tavily...", state="running")
            
            # Request payload to FastAPI server
            payload = {
                "topic": topic_input,
                "max_results": max_sources
            }
            
            # API endpoint
            api_url = f"{backend_url}/api/research"
            
            # Call FastAPI endpoint with an increased timeout (180s) to allow multi-agent flow to complete
            with httpx.Client(timeout=180.0) as client:
                response = client.post(api_url, json=payload)
                
            if response.status_code == 200:
                report_data = response.json()
                
                status.update(label="📝 Sources found successfully!", state="complete")
                
                # Store report in session state
                st.session_state["report"] = report_data
            else:
                status.update(label=f"❌ Backend API error: {response.text}", state="error")
                st.error(f"Failed to find sources: {response.text}")
                
        except Exception as e:
            status.update(label=f"❌ Request failed: {type(e).__name__}", state="error")
            st.error(f"Error communicating with backend: {str(e)}")
            st.info(f"Please make sure the backend server is running on port {api_port} and accessible. (URL: {api_url})")

# Render Results
if "report" in st.session_state:
    report = st.session_state["report"]
    summaries = report.get("summaries", [])

    st.subheader("Sources")
    for summary in summaries:
        st.markdown(f"""
        <div class="source-card">
            <h4><a href="{summary.get('url')}" target="_blank" style="color: #60a5fa; text-decoration: none;">{summary.get('title')}</a></h4>
            <p style="margin-top: 10px; color: #cbd5e1; line-height: 1.6;">{summary.get('summary')}</p>
        </div>
        """, unsafe_allow_html=True)

    # Writer summary display removed per user request
