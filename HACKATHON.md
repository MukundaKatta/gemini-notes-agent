# gemini-notes-agent — Hackathon submission

## Elevator pitch (<200 chars)

A Gemini 2.0 Flash agent that answers workspace questions grounded in Notion via the official Notion MCP server. Ships with an offline stub workspace and a Streamlit demo.

## Description (~400 words)

`gemini-notes-agent` is a Gemini-on-Vertex-AI agent that turns a Notion workspace into a question-answering surface. It is built on Google's Agent Development Kit (ADK) and the Model Context Protocol (MCP), and it is wired specifically to the official [Notion MCP server](https://github.com/makenotion/notion-mcp-server) published by Notion under Apache-2.0.

The user asks free-form questions like "what tasks did I create this week?" or "summarise the Eva content sync meeting note." Gemini picks among five Notion MCP tools — `list_databases`, `query_database`, `get_page`, `search`, `get_block_children` — and grounds every answer in real Notion rows. The system prompt enforces a strict tool playbook: structured questions go through `query_database` with `filter_status` and `filter_project`; fuzzy phrases go through `search`; page bodies go through `get_page` / `get_block_children`. Every answer cites the page title in quotes, and zero-result queries say so plainly instead of hallucinating.

To make the demo runnable end-to-end without a Notion integration token, the repo ships with an in-process `StubToolset` that exposes the exact same five tool names against a fixture workspace (3 databases: Tasks, Meeting Notes, Projects; 11 sample pages). The `notion_toolset()` factory inspects `NOTION_API_KEY`: if it's set, it spawns the real `@notionhq/notion-mcp-server` subprocess; if not, it returns the stub. Judges can run the full demo with a single command, then flip a single env var to point at a real workspace.

The Streamlit dashboard in `app/streamlit_app.py` gives a one-page demo: a tool inspector, the stub workspace contents, and a stub-only answer path so the demo works fully offline. The ADK web UI is also available via `adk web .` for the live Gemini-driven session.

Deployment is one command: `adk deploy cloud_run --with_ui`. The repo includes a Dockerfile that pre-installs Node 22 and the Notion MCP server so cold starts are fast.

The novel contribution is the agent itself: the system prompt, the tool playbook, the offline-runnable stub workspace, the Streamlit dashboard, and the Cloud Run packaging. The MCP server is consumed strictly over its public protocol — no fork, no vendored copy.

## Built with

- google-cloud-aiplatform
- vertex-ai
- gemini-2.0-flash
- google-adk
- model-context-protocol
- notion-mcp-server
- streamlit
- python-3.12
- cloud-run
- docker

## Try it out

- Repo: https://github.com/MukundaKatta/gemini-notes-agent
- Hosted demo: https://notes-agent-PROJECT-uc.a.run.app  *(placeholder — fill after Cloud Run deploy)*
- 3-min demo video: https://www.youtube.com/watch?v=PLACEHOLDER  *(placeholder — fill when recorded)*

## Rule compliance

| Rule | Compliance |
| --- | --- |
| Newly created during contest period | Yes. Git history starts inside the contest window; no forked or vendored code. |
| Uses Google Cloud | Vertex AI (Gemini 2.0 Flash) + Cloud Run (`adk deploy cloud_run`) |
| Uses MCP integration | Notion MCP server (Apache-2.0) via stdio; agent has zero hard-coded Notion logic |
| Open source license | Apache 2.0 |
| Includes working demo | `./scripts/run_local_demo.sh` runs offline; ADK web for live Gemini session |
| Smoke tests | `pytest` covers tool surface + agent wiring without real credentials |
