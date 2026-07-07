"""Streamlit chat UI for Workforce Policy Advisor."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from rag import ask, rebuild_index

st.set_page_config(
    page_title="Workforce Policy Advisor",
    page_icon="👥",
    layout="wide",
)

st.title("Workforce Policy Advisor")
st.caption(
    "RAG demo for HR & people policy Q&A — grounded answers with source citations. "
    "Portfolio project for GenAI / people analytics consulting."
)

with st.sidebar:
    st.header("Settings")
    if st.button("Rebuild FAISS index", help="Use after editing files in data/"):
        with st.spinner("Rebuilding index..."):
            rebuild_index()
        st.success("Index rebuilt.")
        st.cache_resource.clear()

    st.divider()
    st.markdown("**Try these questions:**")
    for q in [
        "How many annual leave days do employees with 3 years tenure get?",
        "What is the performance rating scale?",
        "What are the 2025 I&D targets for women in manager roles?",
        "What is the default hybrid work arrangement?",
        "How long is the probation period for new hires?",
    ]:
        if st.button(q, key=q, use_container_width=True):
            st.session_state["pending_question"] = q

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Retrieved sources"):
                for src in msg["sources"]:
                    st.markdown(f"**{src['file']}**")
                    st.caption(src["excerpt"])

pending = st.session_state.pop("pending_question", None)
user_input = st.chat_input("Ask a workforce / HR policy question...")
question = pending or user_input

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching policies..."):
            result = ask(question)

        answer = result.get("answer", "No answer returned.")
        st.markdown(answer)

        sources = []
        for doc in result.get("context", []):
            source_path = doc.metadata.get("source", "unknown")
            sources.append(
                {
                    "file": Path(source_path).name,
                    "excerpt": doc.page_content[:400].replace("\n", " "),
                }
            )

        if sources:
            with st.expander("Retrieved sources"):
                for src in sources:
                    st.markdown(f"**{src['file']}**")
                    st.caption(src["excerpt"])

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )

    log_path = Path(__file__).parent / "queries.jsonl"
    with log_path.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "question": question,
                    "answer": answer,
                    "sources": [s["file"] for s in sources],
                }
            )
            + "\n"
        )
