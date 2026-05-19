#!/usr/bin/env bash
# Start the local demo: stub MCP via in-process StubToolset + Streamlit dashboard.
# No NOTION_API_KEY required. To run against a real Notion workspace, export
# NOTION_API_KEY before invoking this script and the agent will spawn the
# official @notionhq/notion-mcp-server subprocess instead of the stub.
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ -z "${NOTION_API_KEY:-}" ]]; then
  echo "[notes-agent] NOTION_API_KEY not set — using in-process stub workspace."
else
  echo "[notes-agent] NOTION_API_KEY detected — will spawn @notionhq/notion-mcp-server."
fi

# Install if needed (idempotent).
python -m pip install -e . >/dev/null

exec streamlit run app/streamlit_app.py --server.port "${PORT:-8501}"
