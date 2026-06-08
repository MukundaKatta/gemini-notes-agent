"""Notion MCP tool surface — stub server for offline demos + real-tenant adapter.

The stub mirrors the public tool names exposed by the official Notion MCP server
(https://github.com/makenotion/notion-mcp-server): `list_databases`,
`query_database`, `get_page`, `search`, `get_block_children`. Each stub tool reads
from an in-memory workspace fixture so the demo runs deterministically without
a real Notion API token.

When `NOTION_API_KEY` is set, `notion_toolset()` returns a real `McpToolset`
wired to the official Notion MCP server over stdio. Otherwise it returns a
local `StubToolset` that the ADK agent can call exactly the same way.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from google.adk.tools.base_toolset import BaseToolset


# ---------------------------------------------------------------------------
# In-memory fixture: 1 workspace, 3 databases, ~10 sample pages.
# Schema mirrors what `query_database` returns from the real Notion API so the
# agent's prompt examples work on both stub + real backends.
# ---------------------------------------------------------------------------

_NOW = datetime(2026, 5, 18, 9, 0, tzinfo=timezone.utc)


def _iso(days_ago: int) -> str:
    return (_NOW - timedelta(days=days_ago)).isoformat()


WORKSPACE_FIXTURE: dict[str, Any] = {
    "workspace": {"name": "Mukunda's Workspace", "id": "ws_demo_001"},
    "databases": {
        "db_tasks": {
            "id": "db_tasks",
            "title": "Tasks",
            "properties": ["Name", "Status", "Due", "Project"],
        },
        "db_notes": {
            "id": "db_notes",
            "title": "Meeting Notes",
            "properties": ["Title", "Date", "Attendees", "Project"],
        },
        "db_projects": {
            "id": "db_projects",
            "title": "Projects",
            "properties": ["Name", "Status", "Owner"],
        },
    },
    "pages": [
        # --- Tasks ---
        {
            "id": "pg_t1",
            "parent_db": "db_tasks",
            "title": "Draft Q3 hackathon submission",
            "status": "In Progress",
            "due": _iso(0),
            "project": "Hackathon",
            "created_time": _iso(1),
            "last_edited_time": _iso(0),
        },
        {
            "id": "pg_t2",
            "parent_db": "db_tasks",
            "title": "Reply to Linear MCP issue thread",
            "status": "Todo",
            "due": _iso(-2),
            "project": "OSS",
            "created_time": _iso(2),
            "last_edited_time": _iso(1),
        },
        {
            "id": "pg_t3",
            "parent_db": "db_tasks",
            "title": "Record demo video for notes agent",
            "status": "Todo",
            "due": _iso(-1),
            "project": "Hackathon",
            "created_time": _iso(3),
            "last_edited_time": _iso(2),
        },
        {
            "id": "pg_t4",
            "parent_db": "db_tasks",
            "title": "Schedule 1:1 with eva-content lead",
            "status": "Done",
            "due": _iso(5),
            "project": "Eva",
            "created_time": _iso(7),
            "last_edited_time": _iso(5),
        },
        {
            "id": "pg_t5",
            "parent_db": "db_tasks",
            "title": "Refactor agent-stack retry helpers",
            "status": "In Progress",
            "due": _iso(-3),
            "project": "Agent Stack",
            "created_time": _iso(4),
            "last_edited_time": _iso(2),
        },
        # --- Meeting Notes ---
        {
            "id": "pg_n1",
            "parent_db": "db_notes",
            "title": "Eva content sync — May 16",
            "date": _iso(2),
            "attendees": ["Mukunda", "Hermes"],
            "project": "Eva",
            "created_time": _iso(2),
            "last_edited_time": _iso(2),
            "body": "Decided to ship Hermes as lead author. Mukunda owns the research loop.",
        },
        {
            "id": "pg_n2",
            "parent_db": "db_notes",
            "title": "Hackathon planning",
            "date": _iso(3),
            "attendees": ["Mukunda"],
            "project": "Hackathon",
            "created_time": _iso(3),
            "last_edited_time": _iso(3),
            "body": "Three MCP agents to ship: Notion, Linear, Slack. All due within 7 days.",
        },
        {
            "id": "pg_n3",
            "parent_db": "db_notes",
            "title": "Agent Stack retro",
            "date": _iso(6),
            "attendees": ["Mukunda"],
            "project": "Agent Stack",
            "created_time": _iso(6),
            "last_edited_time": _iso(6),
            "body": "10 Rust crates shipped. Next: pair llm-retry with circuit breaker by default.",
        },
        # --- Projects ---
        {
            "id": "pg_p1",
            "parent_db": "db_projects",
            "title": "Hackathon",
            "status": "Active",
            "owner": "Mukunda",
            "created_time": _iso(10),
            "last_edited_time": _iso(0),
        },
        {
            "id": "pg_p2",
            "parent_db": "db_projects",
            "title": "Eva",
            "status": "Active",
            "owner": "Mukunda",
            "created_time": _iso(30),
            "last_edited_time": _iso(2),
        },
        {
            "id": "pg_p3",
            "parent_db": "db_projects",
            "title": "Agent Stack",
            "status": "Active",
            "owner": "Mukunda",
            "created_time": _iso(20),
            "last_edited_time": _iso(2),
        },
    ],
}


# ---------------------------------------------------------------------------
# Stub tools — name + signature mirror the official Notion MCP server.
# ---------------------------------------------------------------------------


def list_databases() -> dict[str, Any]:
    """Return all databases in the workspace."""
    return {"results": list(WORKSPACE_FIXTURE["databases"].values())}


def query_database(
    database_id: str,
    filter_status: str | None = None,
    filter_project: str | None = None,
    page_size: int = 25,
) -> dict[str, Any]:
    """Pages in a database, optionally filtered by status or project."""
    pages = [p for p in WORKSPACE_FIXTURE["pages"] if p["parent_db"] == database_id]
    if filter_status:
        pages = [p for p in pages if p.get("status") == filter_status]
    if filter_project:
        pages = [p for p in pages if p.get("project") == filter_project]
    return {"results": pages[:page_size], "has_more": False}


def get_page(page_id: str) -> dict[str, Any]:
    """Single page by ID, or `{}` if not found."""
    for p in WORKSPACE_FIXTURE["pages"]:
        if p["id"] == page_id:
            return p
    return {}


def search(query: str, page_size: int = 10) -> dict[str, Any]:
    """Full-text search across page titles + bodies."""
    q = query.lower()
    hits = [
        p
        for p in WORKSPACE_FIXTURE["pages"]
        if q in p.get("title", "").lower() or q in p.get("body", "").lower()
    ]
    return {"results": hits[:page_size]}


def get_block_children(block_id: str) -> dict[str, Any]:
    """For a page, return its body text as a single paragraph block."""
    page = get_page(block_id)
    if not page:
        return {"results": []}
    body = page.get("body") or page.get("title", "")
    return {"results": [{"type": "paragraph", "text": body}]}


STUB_TOOLS: dict[str, Callable[..., dict[str, Any]]] = {
    "list_databases": list_databases,
    "query_database": query_database,
    "get_page": get_page,
    "search": search,
    "get_block_children": get_block_children,
}


class StubToolset(BaseToolset):
    """An in-process stand-in for `google.adk.tools.mcp_tool.McpToolset`.

    This is a real ADK `BaseToolset`: the agent discovers its tools via the
    async `get_tools()` hook, which wraps each stub callable in a `FunctionTool`
    so Gemini can call `list_databases`, `query_database`, etc. exactly as it
    would against the official Notion MCP server. When `NOTION_API_KEY` is set
    we swap this out for the real `McpToolset`.

    `.tools` is preserved as the list of raw stub callables (each with a
    `__name__`) for direct, offline inspection by the Streamlit demo and tests.
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.tools: list[Callable[..., Any]] = list(STUB_TOOLS.values())

    async def get_tools(self, readonly_context: Any = None) -> list[Any]:
        """Expose the stub callables to ADK as `FunctionTool` instances."""
        from google.adk.tools.function_tool import FunctionTool

        return [FunctionTool(func=fn) for fn in self.tools]

    def call(self, name: str, **kwargs: Any) -> Any:
        if name not in STUB_TOOLS:
            raise KeyError(f"unknown Notion MCP tool: {name}")
        return STUB_TOOLS[name](**kwargs)


def notion_toolset() -> Any:
    """Return the right toolset for the current environment.

    - If `NOTION_API_KEY` is set, spawn the official Notion MCP server over stdio
      via `npx @notionhq/notion-mcp-server`. This matches what production tenants run.
    - Otherwise return the in-process `StubToolset` so the demo works offline.
    """
    if os.environ.get("NOTION_API_KEY"):
        # Real-tenant path: spawn the official Notion MCP server.
        from google.adk.tools.mcp_tool import McpToolset
        from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
        from mcp import StdioServerParameters

        token = os.environ["NOTION_API_KEY"]
        headers = (
            '{"Authorization":"Bearer ' + token + '","Notion-Version":"2022-06-28"}'
        )
        return McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="npx",
                    args=["-y", "@notionhq/notion-mcp-server"],
                    env={"OPENAPI_MCP_HEADERS": headers},
                ),
                timeout=30,
            ),
        )
    return StubToolset()
