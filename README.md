# Enterprise Agentic Data Platform: Pipeline Monitor Agent

An AI agent that reads pipeline failures from Databricks, diagnoses each one with an LLM, and stores the root cause and suggested fix. It is exposed through a FastAPI backend, a web portal, and MCP tools.

## Portal

![Pipeline Monitor portal](docs/portal.png)

## Architecture

```mermaid
flowchart LR
    A[Databricks Delta tables<br/>pipeline_failures] --> B[Agent<br/>Python]
    B --> C[Databricks Foundation Model API<br/>Llama 3.3 70B]
    C --> B
    B --> D[Databricks Delta tables<br/>failure_diagnoses]
    D --> E[FastAPI backend]
    E --> F[Web portal]
    D --> G[MCP server]
    G --> H[AI assistants<br/>VS Code Copilot and others]
```

## What it does

- Finds open pipeline failures that have no diagnosis yet
- Sends each failure to an LLM and gets back a root cause, a suggested fix and a confidence level
- Saves the results to a Delta table
- Lets you ask plain-English questions about the failures
- Exposes the agent as MCP tools so other AI assistants can use it

## Tech stack

Databricks (Delta Lake, SQL Warehouse, Foundation Model API), Python, FastAPI, HTML/CSS/JavaScript, Model Context Protocol (MCP)

## Project structure

```
agent/
  db.py        Databricks SQL connection
  llm.py       LLM diagnosis and question answering
  agent.py     Agent loop: find, diagnose, store
main.py        FastAPI backend and portal hosting
mcp_server.py  MCP tools
static/        Portal UI
```

## API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | /failures | List failures with their diagnoses |
| POST | /run-agent | Diagnose all new open failures |
| POST | /ask | Ask a question about the failures |

## MCP tools

- `list_failures`: list failures with diagnoses
- `diagnose_open_failures`: run the agent on new failures
- `ask_agent`: answer a question about the failures

## Run locally

1. Create the Delta tables in a Databricks catalog and update `CATALOG` in `agent/agent.py`.
2. Create a `.env` file:

```
DATABRICKS_HOST=
DATABRICKS_HTTP_PATH=
DATABRICKS_TOKEN=
```

3. Install and start:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install databricks-sql-connector python-dotenv openai fastapi uvicorn "mcp<2"
python -m uvicorn main:app --reload
```

4. Open `http://127.0.0.1:8000/`.