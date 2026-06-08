"""Streamlit dashboard for the Notion notes agent.

This UI is intentionally separate from `adk web .`. It gives judges a one-page
demo without needing to spin up the full ADK chat shell, and it falls back to
the in-process stub toolset when no `NOTION_API_KEY` is configured.
"""

from __future__ import annotations

import os

import streamlit as st

from agent.tools import STUB_TOOLS, WORKSPACE_FIXTURE


st.set_page_config(page_title="Notion notes agent", page_icon="N", layout="wide")
st.title("Notion notes agent")
st.caption(
    "Gemini 2.0 Flash + Notion MCP. Ask about tasks, meeting notes, or projects."
)

mode = "real-tenant" if os.environ.get("NOTION_API_KEY") else "stub workspace"
st.sidebar.markdown(f"**Mode:** `{mode}`")
st.sidebar.markdown("**Tool surface:**")
for name in STUB_TOOLS:
    st.sidebar.markdown(f"- `{name}`")

st.sidebar.markdown("---")
st.sidebar.markdown("**Stub workspace:**")
st.sidebar.markdown(f"- Workspace: `{WORKSPACE_FIXTURE['workspace']['name']}`")
for db in WORKSPACE_FIXTURE["databases"].values():
    count = sum(1 for p in WORKSPACE_FIXTURE["pages"] if p["parent_db"] == db["id"])
    st.sidebar.markdown(f"- {db['title']}: {count} pages")

col_q, col_a = st.columns([1, 1])

with col_q:
    st.subheader("Ask the workspace")
    examples = [
        "What tasks did I create this week?",
        "Summarise the Eva content sync meeting note.",
        "Which tasks are still in progress and overdue?",
        "What projects are currently active?",
    ]
    question = st.text_area(
        "Question",
        value=examples[0],
        height=80,
    )
    st.caption("Try one of these:")
    for ex in examples:
        if st.button(ex, key=f"ex_{ex}"):
            question = ex

with col_a:
    st.subheader("Direct tool inspector")
    db_choice = st.selectbox(
        "Database",
        options=[d["id"] for d in WORKSPACE_FIXTURE["databases"].values()],
        format_func=lambda i: WORKSPACE_FIXTURE["databases"][i]["title"],
    )
    res = STUB_TOOLS["query_database"](database_id=db_choice)
    st.json(res)

st.markdown("---")
st.subheader("Agent (stub)")
st.info(
    "This Streamlit page exercises the MCP tool surface against the stub "
    "fixture. To run a live Gemini-driven session, use `adk web .` from the "
    "project root with `GOOGLE_GENAI_USE_VERTEXAI=TRUE` and your project / "
    "location configured."
)

# Lightweight stub-only answer path so the dashboard is fully runnable offline.
if question.strip():
    q = question.lower()
    if "this week" in q and "task" in q:
        from datetime import datetime, timedelta, timezone

        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        recent = [
            p
            for p in WORKSPACE_FIXTURE["pages"]
            if p["parent_db"] == "db_tasks"
            and datetime.fromisoformat(p["created_time"]) >= cutoff
        ]
        st.success(f"{len(recent)} tasks created in the last 7 days:")
        for p in recent:
            st.markdown(f"- **{p['title']}** ({p['status']}, project: {p['project']})")
    elif "active" in q and "project" in q:
        active = STUB_TOOLS["query_database"](
            database_id="db_projects", filter_status="Active"
        )["results"]
        st.success(f"{len(active)} active projects:")
        for p in active:
            st.markdown(f"- **{p['title']}** (owner: {p['owner']})")
    elif "meeting" in q or "sync" in q or "summari" in q:
        hits = (
            STUB_TOOLS["search"](query="sync")["results"]
            or STUB_TOOLS["search"](query="meeting")["results"]
        )
        st.success(f"{len(hits)} matching notes:")
        for p in hits:
            st.markdown(f"- **{p['title']}** — {p.get('body', '')}")
    else:
        hits = STUB_TOOLS["search"](query=question)["results"]
        if not hits:
            st.warning("No pages matched. Try one of the example questions.")
        else:
            st.success(f"{len(hits)} hits:")
            for p in hits:
                st.markdown(f"- **{p['title']}** ({p['parent_db']})")
