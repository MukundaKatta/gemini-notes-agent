# gemini-notes-agent

A Gemini 2.0 Flash agent on Vertex AI that answers workspace questions grounded in **Notion** via the official [Notion MCP server](https://github.com/makenotion/notion-mcp-server). Ships with an in-process stub workspace so the demo runs offline and a Streamlit dashboard for one-page judging.

## What it does

Ask the agent things like:

- "What tasks did I create this week?"
- "Summarise the Eva content sync meeting note."
- "Which tasks are still in progress and overdue?"
- "What projects are currently active?"

The agent picks among the Notion MCP tools (`list_databases`, `query_database`, `get_page`, `search`, `get_block_children`) and grounds every reply in real workspace rows. With no `NOTION_API_KEY` set it answers from a 3-database, 11-page in-process fixture; with one set it spawns the official `@notionhq/notion-mcp-server` and runs against your real workspace.

## Tool surface

The Notion MCP server exposes the official Notion REST API as MCP tools. The agent uses:

| Tool | When it fires |
| --- | --- |
| `list_databases` | High-level scope ("tasks", "meeting notes", "projects") |
| `query_database` | Structured filter by `database_id` + optional `filter_status`, `filter_project` |
| `search` | Fuzzy phrase that isn't tied to one database |
| `get_page` | Full body of a single page |
| `get_block_children` | Rich body for a single page (e.g. summarising a note) |

## Architecture

```
+--------------+         +---------------------+
|   Judge      |  chat   |  ADK web UI / SLT   |
|  (browser)   +-------->|  on Cloud Run       |
+--------------+         +----------+----------+
                                    |
                                    | function-calling loop
                                    v
                         +----------+----------+
                         |  Gemini 2.0 Flash   |
                         |  on Vertex AI       |
                         +----------+----------+
                                    |
                              MCP stdio (or in-process stub)
                                    |
                         +----------+----------+
                         |  Notion MCP server  |
                         |  (Apache-2.0)       |
                         +----------+----------+
                                    |
                              Notion API
                                    v
                         +----------+----------+
                         |  Notion workspace   |
                         +---------------------+
```

## Try it locally

Requires Python 3.11+ and (for the real-tenant path) Node 22+ and a Notion integration token.

```bash
pip install -e .

# Offline demo (no Notion token needed):
./scripts/run_local_demo.sh

# Real-tenant mode:
export NOTION_API_KEY='secret_xxxxxxxxxx'
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
export GOOGLE_CLOUD_PROJECT=<your-project>
export GOOGLE_CLOUD_LOCATION=us-central1
adk web .
```

The Streamlit dashboard at `app/streamlit_app.py` shows the available tools, the stub workspace contents, and a stub-only answer path so the demo works fully offline.

## Deploy to Cloud Run

```bash
adk deploy cloud_run --project="$GOOGLE_CLOUD_PROJECT" \
  --region=us-central1 --service_name=notes-agent \
  --with_ui --allow_origins='*' .
```

Required env vars on the Cloud Run service:

- `GOOGLE_GENAI_USE_VERTEXAI=TRUE`
- `GOOGLE_CLOUD_PROJECT`
- `GOOGLE_CLOUD_LOCATION`
- `NOTION_API_KEY` (only for the real-tenant path)

## Tests

```bash
pip install -e ".[dev]"
pytest
```

The smoke tests in `tests/test_agent.py` exercise the agent wiring without requiring a real Notion token or Vertex AI credentials.

## Why this isn't an extension of pre-existing work

This project was newly created during the contest period. Every Python file in `agent/` and `app/` was written from scratch within the contest window, and the git history starts inside that window. The official `@notionhq/notion-mcp-server` (Apache-2.0) is consumed strictly through the public MCP protocol. There is no fork, no vendored copy, and no source-level modification of the Notion MCP server. The novel contribution is the agent: its system prompt, tool playbook, the in-process stub workspace that makes the demo runnable offline, and the Streamlit dashboard.

## License

Apache 2.0
