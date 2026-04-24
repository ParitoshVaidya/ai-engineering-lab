"""
app.py
------
Streamlit frontend for the Production RAG chatbot.
"""

import sys
import os
import uuid
import streamlit as st

# Add the project root to python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

st.set_page_config(page_title="RAG Agent", page_icon="🤖")

st.title("🤖 RAG System")
st.markdown("🚀 **Modular RAG System Architecture**")

# Manage thread_id in session state
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

@st.cache_resource
def get_agent():
    """Initializes and caches the RAG agent pipeline."""
    # Updated import path
    from app.services.rag_pipeline import app, run_pipeline
    return app, run_pipeline

try:
    agent_app, run_pipeline = get_agent()
except Exception as e:
    st.error(f"Initialization Error: {e}")
    agent_app = None


# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your documents...", key="chat_input"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if agent_app:
        with st.spinner("🤖 Processing..."):
            config = {"configurable": {"thread_id": st.session_state.thread_id}}
            
            result = run_pipeline(prompt, config=config)
            
            ans = result.get("answer", "No answer found.")
            st.session_state.messages.append({"role": "assistant", "content": ans})
            
            with st.chat_message("assistant"):
                st.markdown(ans)
                if "context" in result and result["context"]:
                    with st.expander("📚 View Grounding Sources"):
                        for s in result["context"]:
                            st.caption(f"- {s}")
