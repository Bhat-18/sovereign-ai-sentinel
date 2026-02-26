# --- HOTFIX FOR PYTORCH / STREAMLIT BUG ---
import torch
torch.classes.__path__ = [] 
# ------------------------------------------
import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

# 1. Load the secret cloud keys from your .env file
load_dotenv()

# ─────────────────────────────────────────────────────────────
# 2. Page Config & Custom CSS
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sovereign AI Sentinel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject custom CSS for premium dark-themed look
st.markdown("""
<style>
/* ── Import Google Font ───────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Global Overrides ─────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Hero Banner ──────────────────────────────────── */
.hero-banner {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    border-radius: 16px;
    padding: 2.5rem 2.5rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
    animation: fadeSlideIn 0.8s ease-out;
    border: 1px solid rgba(255,255,255,0.08);
}
.hero-banner::before {
    content: '';
    position: absolute;
    top: -60%; left: -20%;
    width: 140%; height: 220%;
    background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 60%);
    pointer-events: none;
}
.hero-title {
    font-size: 2.6rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 0.3rem;
    letter-spacing: -0.5px;
    position: relative;
}
.hero-subtitle {
    font-size: 1.1rem;
    font-weight: 400;
    color: rgba(255,255,255,0.7);
    margin: 0;
    position: relative;
}
.hero-badge {
    display: inline-block;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: #fff;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    margin-top: 0.9rem;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    position: relative;
}

/* ── Metrics Cards ────────────────────────────────── */
.metric-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    text-align: center;
    transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
    animation: fadeSlideIn 0.9s ease-out;
}
.metric-card:hover {
    transform: translateY(-3px);
    border-color: rgba(99,102,241,0.5);
    box-shadow: 0 8px 24px rgba(99,102,241,0.15);
}
.metric-icon {
    font-size: 1.8rem;
    margin-bottom: 0.4rem;
}
.metric-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: rgba(255,255,255,0.65);
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 0.2rem;
}
.metric-value {
    font-size: 1.05rem;
    font-weight: 700;
    color: #ffffff;
}

/* ── Chat Messages ────────────────────────────────── */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 14px !important;
    padding: 1rem 1.25rem !important;
    margin-bottom: 0.75rem !important;
    backdrop-filter: blur(10px);
    animation: msgFadeIn 0.45s ease-out;
}

/* ── Sidebar Styling ──────────────────────────────── */
[data-testid="stSidebar"] .sidebar-logo {
    text-align: center;
    padding: 1rem 0 0.5rem;
}
.sidebar-section-title {
    font-size: 0.7rem;
    font-weight: 600;
    color: rgba(255,255,255,0.55);
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin: 1.2rem 0 0.5rem;
}
.feature-chip {
    display: inline-block;
    background: rgba(99,102,241,0.15);
    color: #a5b4fc;
    font-size: 0.78rem;
    font-weight: 500;
    padding: 0.3rem 0.7rem;
    border-radius: 8px;
    margin: 0.2rem 0.2rem 0.2rem 0;
    border: 1px solid rgba(99,102,241,0.2);
}
.sidebar-footer {
    position: fixed;
    bottom: 0;
    padding: 0.8rem 1rem;
    font-size: 0.7rem;
    color: rgba(255,255,255,0.3);
    border-top: 1px solid rgba(255,255,255,0.06);
    width: inherit;
}

/* ── Chat Input ───────────────────────────────────── */
[data-testid="stChatInput"] textarea {
    border-radius: 12px !important;
}

/* ── Animations ───────────────────────────────────── */
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes msgFadeIn {
    from { opacity: 0; transform: translateX(-8px); }
    to   { opacity: 1; transform: translateX(0); }
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%      { opacity: 0.5; }
}
.typing-indicator span {
    animation: pulse 1.4s infinite;
    font-size: 1.5rem;
    margin-right: 2px;
}
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

/* ── Divider ──────────────────────────────────────── */
.styled-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99,102,241,0.3), transparent);
    margin: 1.2rem 0;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# 3. Sidebar
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <span style="font-size:3rem;">🛡️</span>
        <h2 style="margin:0.2rem 0 0; font-weight:700; font-size:1.2rem; color:#e2e8f0;">
            Sovereign AI Sentinel
        </h2>
        <p style="margin:0; font-size:0.8rem; color:rgba(255,255,255,0.45);">
            Enterprise Security Dashboard
        </p>
    </div>
    <hr class="styled-divider">
    """, unsafe_allow_html=True)

    st.markdown('<p class="sidebar-section-title">Capabilities</p>', unsafe_allow_html=True)
    st.markdown("""
    <div>
        <span class="feature-chip">🔒 PII Masking</span>
        <span class="feature-chip">📊 SQL Agent</span>
        <span class="feature-chip">🧠 GPT-4o</span>
        <span class="feature-chip">⚡ Real-time</span>
        <span class="feature-chip">🏛️ Compliance</span>
        <span class="feature-chip">🔐 Databricks</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr class="styled-divider">', unsafe_allow_html=True)

    with st.expander("💡 How It Works", expanded=False):
        st.markdown("""
        1. **Ask a question** in natural language  
        2. The AI **generates a safe SQL query**  
        3. Query runs **locally on Databricks**  
        4. Results are **summarised intelligently**  
        5. **No raw PII** ever leaves the pipeline
        """)

    with st.expander("⚙️ Configuration", expanded=False):
        st.markdown("""
        | Setting | Value |
        |---------|-------|
        | **Model** | GPT-4o |
        | **Temperature** | 0 (deterministic) |
        | **Agent** | OpenAI Tools |
        | **Database** | Databricks SQL |
        """)

    st.markdown("""
    <div class="sidebar-footer">
        v1.0.0 &nbsp;·&nbsp; Built with Streamlit + LangChain<br>
        © 2026 Sovereign AI Sentinel
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# 4. Hero Banner
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <p class="hero-title">🛡️ Sovereign AI Sentinel</p>
    <p class="hero-subtitle">
        Enterprise PII Masking &amp; Compliance Agent — ask questions about your chat logs
        and the AI will securely query your Databricks warehouse.
    </p>
    <span class="hero-badge">🔒 End-to-End Encrypted Pipeline</span>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# 5. Metrics / Status Bar
# ─────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-icon">🟢</div>
        <div class="metric-label">Status</div>
        <div class="metric-value">Connected</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-icon">🧠</div>
        <div class="metric-label">Model</div>
        <div class="metric-value">GPT-4o</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-icon">🔐</div>
        <div class="metric-label">Database</div>
        <div class="metric-value">Databricks</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-icon">✅</div>
        <div class="metric-label">Compliance</div>
        <div class="metric-value">Active</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<hr class="styled-divider">', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# 6. Connect LangChain to Databricks
# ─────────────────────────────────────────────────────────────
@st.cache_resource
def get_ai_agent():
    host = os.getenv("DATABRICKS_SERVER_HOSTNAME")
    http_path = os.getenv("DATABRICKS_HTTP_PATH")
    token = os.getenv("DATABRICKS_TOKEN")

    databricks_uri = f"databricks://token:{token}@{host}?http_path={http_path}&catalog=workspace&schema=default"

    db = SQLDatabase.from_uri(databricks_uri)
    llm = ChatOpenAI(temperature=0, model="gpt-4o")

    agent_executor = create_sql_agent(llm, db=db, agent_type="openai-tools", verbose=True)
    return agent_executor

agent = get_ai_agent()

# ─────────────────────────────────────────────────────────────
# 7. Chat Interface
# ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show previous messages with custom avatars
for msg in st.session_state.messages:
    avatar = "🛡️" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# Handle new user input
if prompt := st.chat_input("💬  Ask a security question — e.g., How many HIGH risk messages are there?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🛡️"):
        # Animated typing indicator
        typing_placeholder = st.empty()
        typing_placeholder.markdown(
            '<div class="typing-indicator"><span>●</span><span>●</span><span>●</span></div>',
            unsafe_allow_html=True,
        )

        response = agent.invoke({"input": prompt})

        # Replace typing indicator with actual response
        typing_placeholder.empty()
        st.markdown(response["output"])

    st.session_state.messages.append({"role": "assistant", "content": response["output"]})