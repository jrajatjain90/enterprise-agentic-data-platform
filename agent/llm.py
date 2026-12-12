import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DATABRICKS_TOKEN"),
    base_url=f"https://{os.getenv('DATABRICKS_HOST')}/serving-endpoints",
)

MODEL = "databricks-meta-llama-3-3-70b-instruct"

SYSTEM = """You are a data pipeline reliability agent.
Given a pipeline failure, return ONLY valid JSON with keys:
root_cause, suggested_fix, confidence (high, medium or low)."""

def diagnose(failure: dict) -> dict:
    msg = (
        f"Pipeline: {failure['pipeline_name']}\n"
        f"Source: {failure['source_system']}\n"
        f"Error type: {failure['error_type']}\n"
        f"Message: {failure['error_message']}"
    )
    r = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": msg},
        ],
    )
    txt = r.choices[0].message.content.strip()
    txt = txt.replace("```json", "").replace("```", "").strip()
    return json.loads(txt)


def ask(question: str, failures: list[dict]) -> str:
    context = "\n".join(
        f"{f['failure_id']} | {f['pipeline_name']} | {f['error_type']} | "
        f"{f['severity']} | {f.get('root_cause')} | {f.get('suggested_fix')}"
        for f in failures
    )
    r = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": "You are a data pipeline reliability agent. Answer only from the failures provided. Be concise."},
            {"role": "user", "content": f"Failures:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return r.choices[0].message.content.strip()