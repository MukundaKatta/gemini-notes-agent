"""Gemini agent that answers workspace questions grounded in Notion via MCP.

Architecture:
  - Gemini 2.0 Flash on Vertex AI is the planner / responder.
  - The Notion MCP tool surface is exposed by `agent.tools.notion_toolset()`.
    Without credentials it returns an in-process `StubToolset` over a fixture
    workspace (3 databases, 11 pages); with `NOTION_API_KEY` it spawns the
    official `@notionhq/notion-mcp-server` subprocess.
  - The agent picks among `list_databases`, `query_database`, `get_page`,
    `search`, `get_block_children` to ground every answer in real Notion data.

Run locally with `streamlit run app/streamlit_app.py` for the demo dashboard,
or `adk web .` for the ADK chat UI. Deploy with `adk deploy cloud_run --with_ui`.
"""

from __future__ import annotations

import os
from typing import Any

from google.adk.agents import Agent

from .tools import notion_toolset


SYSTEM_PROMPT = """\
You are a workspace research agent that answers questions about a Notion workspace.
Your only data source is the Notion MCP tool surface; never invent page titles,
statuses, due dates, or attendees.

Tool playbook:
1. Start with `list_databases` if the user mentions a high-level scope ("tasks",
   "meeting notes", "projects").
2. Use `query_database` with the right `database_id` + optional `filter_status` /
   `filter_project` for structured questions.
3. Use `search` when the user gives a fuzzy phrase that isn't tied to one database.
4. Use `get_page` or `get_block_children` only when you need the body of a single
   page (for example to summarise a meeting note).

Answer rules:
- Always cite the page title in quotes when you reference a task or note.
- Group multi-page answers by database (Tasks / Meeting Notes / Projects).
- Treat status values literally: "Todo", "In Progress", "Done".
- If a query returns zero results, say so plainly. Do not pad the answer.
- Keep replies under six sentences unless the user asks for a long form.
"""


def _build_root_agent() -> Agent:
    toolset = notion_toolset()
    return Agent(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-001"),
        name="notion_workspace_agent",
        instruction=SYSTEM_PROMPT,
        tools=[toolset],
    )


def __getattr__(name: str) -> Any:
    """Lazy module attribute access.

    `root_agent` is built on first access, not at import time. That keeps imports
    cheap (and testable) without requiring a live Notion token. ADK's loader reads
    `agent.root_agent`, which triggers this hook the first time it's referenced.
    """
    if name == "root_agent":
        value = _build_root_agent()
        globals()["root_agent"] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
