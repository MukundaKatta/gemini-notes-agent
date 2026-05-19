"""Import-time smoke tests for the Notion notes agent.

These run without a real Notion API key, without Vertex AI credentials, and
without spawning the `npx @notionhq/notion-mcp-server` subprocess. The
`notion_toolset()` factory falls back to the in-process `StubToolset` so
`_build_root_agent()` produces a fully wired `Agent` object.
"""

from __future__ import annotations

import sys


def _reset_agent_module() -> None:
    """Drop cached imports so each test gets a fresh module state."""
    for mod in ("agent", "agent.agent", "agent.tools"):
        sys.modules.pop(mod, None)


def test_import_does_not_require_real_credentials(monkeypatch):
    """Importing the package must not raise even with no env vars set."""
    monkeypatch.delenv("NOTION_API_KEY", raising=False)
    _reset_agent_module()

    import agent  # noqa: F401

    assert "root_agent" not in vars(agent)


def test_stub_toolset_lists_databases(monkeypatch):
    """The stub toolset matches the documented Notion MCP tool surface."""
    monkeypatch.delenv("NOTION_API_KEY", raising=False)
    _reset_agent_module()

    from agent.tools import StubToolset, list_databases, notion_toolset

    toolset = notion_toolset()
    assert isinstance(toolset, StubToolset)
    names = {fn.__name__ for fn in toolset.tools}
    assert names == {
        "list_databases",
        "query_database",
        "get_page",
        "search",
        "get_block_children",
    }
    dbs = list_databases()["results"]
    assert {d["title"] for d in dbs} == {"Tasks", "Meeting Notes", "Projects"}


def test_query_database_filters(monkeypatch):
    """Status + project filters narrow the result set."""
    monkeypatch.delenv("NOTION_API_KEY", raising=False)
    _reset_agent_module()

    from agent.tools import query_database

    todo = query_database(database_id="db_tasks", filter_status="Todo")["results"]
    assert todo and all(p["status"] == "Todo" for p in todo)

    hackathon = query_database(
        database_id="db_tasks", filter_project="Hackathon"
    )["results"]
    assert hackathon and all(p["project"] == "Hackathon" for p in hackathon)


def test_root_agent_shape_with_stub(monkeypatch):
    """`agent.root_agent` returns an ADK Agent backed by the stub toolset."""
    monkeypatch.delenv("NOTION_API_KEY", raising=False)
    _reset_agent_module()

    import agent.agent as agent_mod
    from agent.tools import StubToolset
    from google.adk.agents import Agent

    root = agent_mod.root_agent  # triggers lazy build via __getattr__

    assert isinstance(root, Agent)
    assert root.name == "notion_workspace_agent"
    assert len(root.tools) == 1
    assert isinstance(root.tools[0], StubToolset)
    assert "Notion" in root.instruction
    assert "list_databases" in root.instruction
