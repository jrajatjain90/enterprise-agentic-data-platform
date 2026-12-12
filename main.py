from fastapi import FastAPI
from agent.db import run_query
from agent.agent import run_agent, SCHEMA
from pydantic import BaseModel
from agent.llm import ask
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Pipeline Monitor Agent")

@app.get("/failures")
def get_failures():
    return run_query(f"""
        SELECT f.failure_id, f.pipeline_name, f.source_system, f.failed_at,
               f.error_type, f.error_message, f.severity, f.status,
               d.root_cause, d.suggested_fix, d.confidence, d.diagnosed_at
        FROM {SCHEMA}.pipeline_failures f
        LEFT JOIN {SCHEMA}.failure_diagnoses d
          ON f.failure_id = d.failure_id
        ORDER BY f.failed_at DESC
    """)

@app.post("/run-agent")
def trigger_agent():
    return {"diagnosed": run_agent()}

class AskBody(BaseModel):
    question: str

@app.post("/ask")
def ask_agent(body: AskBody):
    return {"answer": ask(body.question, get_failures())}





app.mount("/", StaticFiles(directory="static", html=True), name="static")