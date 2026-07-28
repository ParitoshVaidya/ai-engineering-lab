"""Streamlit UI for the RAG workflow."""

import uuid
import streamlit as st

from ui.sync_runner import SyncFlowRunner

st.set_page_config(page_title="RAG System", page_icon="🤖")

st.title("RAG System")
st.caption("GST and Indian taxation · LangGraph orchestration")

# Manage thread_id in session state
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

@st.cache_resource
def initialize_workflow():
    """Keep one thread-safe workflow adapter across Streamlit reruns."""
    return SyncFlowRunner()

try:
    flow_runner = initialize_workflow()
except Exception as e:
    st.error(f"Initialization Error: {e}")
    flow_runner = None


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

    if flow_runner:
        with st.spinner("🤖 Processing..."):
            result = flow_runner.run(
                prompt,
                thread_id=st.session_state.thread_id,
            )
            
            ans = result.get("answer", "No answer found.")
            st.session_state.messages.append({"role": "assistant", "content": ans})
            
            with st.chat_message("assistant"):
                st.markdown(ans)
                if "context" in result and result["context"]:
                    with st.expander("📚 View Grounding Sources"):
                        for s in result["context"]:
                            st.caption(f"- {s}")
