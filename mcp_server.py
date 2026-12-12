import json
from mcp.server.fastmcp import FastMCP
from agent.db import run_query
from agent.agent import run_agent, SCHEMA
from agent.llm import ask

mcp = FastMCP("pipeline-monitor")

def _failures(status: str | None = None) -> list[dict]:
    where = ""
    if status in ("open", "resolved"):
        where = f"WHERE f.status = '{status}'"
    return run_query(f"""
        SELECT f.failure_id, f.pipeline_name, f.source_system, f.failed_at,
               f.error_type, f.error_message, f.severity, f.status,
               d.root_cause, d.suggested_fix, d.confidence
        FROM {SCHEMA}.pipeline_failures f
        LEFT JOIN {SCHEMA}.failure_diagnoses d ON f.failure_id = d.failure_id
        {where}
        ORDER BY f.failed_at DESC
    """)

@mcp.tool()
def list_failures(status: str = "open") -> str:
    """List pipeline failures with their diagnosis. status: open or resolved."""
    return json.dumps(_failures(status), default=str)

@mcp.tool()
def diagnose_open_failures() -> str:
    """Run the agent on all open failures that have no diagnosis yet."""
    return f"{run_agent()} failures diagnosed"

@mcp.tool()
def ask_agent(question: str) -> str:
    """Ask a plain-English question about the pipeline failures."""
    return ask(question, _failures())

if __name__ == "__main__":
    mcp.run()