import sys
import os

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from app.rag.chain import build_rag_chain
import sqlite3
from datetime import datetime

# ----------------------------
# Database Setup
# ----------------------------
def init_db():
    conn = sqlite3.connect("chat_history.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT,
        role TEXT,
        content TEXT,
        feedback INTEGER DEFAULT NULL,
        timestamp TEXT
    )''')
    conn.commit()
    conn.close()

def save_message(session_id, role, content):
    conn = sqlite3.connect("chat_history.db")
    c = conn.cursor()
    c.execute("INSERT INTO conversations (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
              (session_id, role, content, datetime.now().isoformat()))
    msg_id = c.lastrowid
    conn.commit()
    conn.close()
    return msg_id

def save_feedback(msg_id, feedback):
    conn = sqlite3.connect("chat_history.db")
    c = conn.cursor()
    c.execute("UPDATE conversations SET feedback=? WHERE id=?", (feedback, msg_id))
    conn.commit()
    conn.close()

init_db()

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(
    page_title="MediChat — AI Medical Assistant",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ----------------------------
# Custom CSS
# ----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600&family=DM+Sans:wght@300;400;500&display=swap');

/* Root */
:root {
    --cream: #FAF7F2;
    --warm-white: #FFFFFF;
    --sage: #7C9A7E;
    --sage-light: #A8C5AA;
    --sage-dark: #4A6B4C;
    --terracotta: #C17B5C;
    --charcoal: #2C2C2C;
    --mid-gray: #6B6B6B;
    --light-gray: #E8E4DE;
    --border: #DDD8D0;
}

/* Hide Streamlit defaults */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
[data-testid="stSidebar"] { display: none; }

/* App background */
.stApp {
    background: var(--cream);
    font-family: 'DM Sans', sans-serif;
}

/* Main container */
.block-container {
    max-width: 780px !important;
    padding: 0 !important;
    margin: 0 auto !important;
}

/* Header */
.medichat-header {
    text-align: center;
    padding: 48px 24px 32px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 8px;
}
.medichat-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 2.4rem;
    font-weight: 600;
    color: var(--charcoal);
    letter-spacing: -0.5px;
    margin: 0 0 8px 0;
}
.medichat-header h1 span {
    color: var(--sage-dark);
}
.medichat-header p {
    font-size: 0.9rem;
    color: var(--mid-gray);
    font-weight: 300;
    margin: 0;
    letter-spacing: 0.3px;
}
.medichat-header .badge {
    display: inline-block;
    background: var(--sage-light);
    color: var(--sage-dark);
    font-size: 0.72rem;
    font-weight: 500;
    padding: 3px 10px;
    border-radius: 20px;
    margin-top: 10px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 16px 24px !important;
}

[data-testid="stChatMessage"][data-testid*="user"] {
    background: var(--warm-white) !important;
    border-radius: 16px !important;
    margin: 6px 24px !important;
    border: 1px solid var(--border) !important;
}

/* All chat text - user and assistant */
[data-testid="stChatMessageContent"] p,
[data-testid="stChatMessageContent"] li,
[data-testid="stChatMessageContent"] ul,
[data-testid="stChatMessageContent"] ol {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    line-height: 1.6 !important;
    color: #2C2C2C !important;
}
/* Chat input */
[data-testid="stChatInput"] {
    border-top: 1px solid var(--border) !important;
    background: var(--cream) !important;
    padding: 16px 24px !important;
}

[data-testid="stChatInput"] textarea {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    background: var(--warm-white) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--charcoal) !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInput"] textarea:focus {
    border-color: var(--sage-light) !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stBottom"] {
    background: var(--cream) !important;
    border-top: 1px solid var(--border) !important;
}

[data-testid="stBottom"] > div {
    background: var(--cream) !important;
}
/* Feedback buttons */
.feedback-row {
    display: flex;
    gap: 8px;
    margin-top: 8px;
    padding: 0 24px;
}
.feedback-btn {
    background: none;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 4px 12px;
    font-size: 0.8rem;
    color: var(--mid-gray);
    cursor: pointer;
    transition: all 0.15s;
    font-family: 'DM Sans', sans-serif;
}
.feedback-btn:hover { background: var(--light-gray); }
.feedback-btn.active-up { background: #E8F5E9; border-color: var(--sage); color: var(--sage-dark); }
.feedback-btn.active-down { background: #FBE9E7; border-color: var(--terracotta); color: var(--terracotta); }

/* Disclaimer */
.disclaimer {
    text-align: center;
    font-size: 0.75rem;
    color: var(--mid-gray);
    padding: 12px 24px 24px;
    font-weight: 300;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------
# Header
# ----------------------------
st.markdown("""
<div class="medichat-header">
    <h1>Medi<span>Chat</span></h1>
    <p>Your intelligent medical information assistant</p>
    <span class="badge">⚕ Powered by RAG + Groq</span>
</div>
""", unsafe_allow_html=True)

# ----------------------------
# Session State
# ----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "session_id" not in st.session_state:
    st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
if "feedback" not in st.session_state:
    st.session_state.feedback = {}
if "msg_ids" not in st.session_state:
    st.session_state.msg_ids = []

if "qa_chain" not in st.session_state:
    with st.spinner("Initialising MediChat..."):
        try:
            st.session_state.qa_chain, st.session_state.retriever = build_rag_chain()
        except Exception as e:
            st.error(f"Failed to load: {e}")
            st.stop()

# ----------------------------
# Safety Filter
# ----------------------------
def safe_display(text):
    unsafe = ["prescribe", "take medicine", "drug dose"]
    for w in unsafe:
        if w in text.lower():
            return "⚠️ For specific medication advice, please consult a qualified healthcare professional."
    return text

# ----------------------------
# Chat History Display
# ----------------------------
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

    # Feedback buttons under assistant messages
    if message["role"] == "assistant":
        msg_id = st.session_state.msg_ids[i // 2] if i // 2 < len(st.session_state.msg_ids) else None
        fb_key = f"fb_{i}"
        current_fb = st.session_state.feedback.get(fb_key)

        col1, col2, col3 = st.columns([0.05, 0.05, 0.9])
        with col1:
            up_style = "primary" if current_fb == 1 else "secondary"
            if st.button("👍", key=f"up_{i}", help="Helpful"):
                st.session_state.feedback[fb_key] = 1
                if msg_id:
                    save_feedback(msg_id, 1)
                st.rerun()
        with col2:
            if st.button("👎", key=f"dn_{i}", help="Not helpful"):
                st.session_state.feedback[fb_key] = -1
                if msg_id:
                    save_feedback(msg_id, -1)
                st.rerun()

# ----------------------------
# Input
# ----------------------------
query = st.chat_input("Ask a medical question...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    save_message(st.session_state.session_id, "user", query)

    with st.chat_message("user"):
        st.markdown(query)

    with st.spinner(""):
        try:
            answer = st.session_state.qa_chain.invoke({
                "question": query,
                "chat_history": st.session_state.chat_history
            })
        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.stop()

    st.session_state.chat_history.append(HumanMessage(content=query))
    st.session_state.chat_history.append(AIMessage(content=answer))

    safe_answer = safe_display(answer)
    msg_id = save_message(st.session_state.session_id, "assistant", safe_answer)
    st.session_state.msg_ids.append(msg_id)
    st.session_state.messages.append({"role": "assistant", "content": safe_answer})

    with st.chat_message("assistant"):
        st.markdown(safe_answer)

    st.rerun()

# ----------------------------
# Disclaimer
# ----------------------------
st.markdown("""
<div class="disclaimer">
    MediChat provides general medical information only — not professional medical advice.<br>
    Always consult a qualified healthcare provider for diagnosis and treatment.
</div>
""", unsafe_allow_html=True)