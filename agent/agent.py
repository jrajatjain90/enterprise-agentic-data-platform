from agent.db import run_query, get_connection
from agent.llm import diagnose

CATALOG = "ai_pipeline_assistant"
SCHEMA = f"{CATALOG}.pipeline_monitor"

def run_agent() -> int:
    failures = run_query(f"""
        SELECT f.* FROM {SCHEMA}.pipeline_failures f
        LEFT JOIN {SCHEMA}.failure_diagnoses d
          ON f.failure_id = d.failure_id
        WHERE f.status = 'open' AND d.failure_id IS NULL
    """)

    with get_connection() as conn:
        with conn.cursor() as cur:
            for f in failures:
                d = diagnose(f)
                cur.execute(
                    f"""
                    INSERT INTO {SCHEMA}.failure_diagnoses
                    VALUES (:id, :cause, :fix, :conf, current_timestamp())
                    """,
                    {
                        "id": f["failure_id"],
                        "cause": d["root_cause"],
                        "fix": d["suggested_fix"],
                        "conf": d["confidence"],
                    },
                )
    return len(failures)