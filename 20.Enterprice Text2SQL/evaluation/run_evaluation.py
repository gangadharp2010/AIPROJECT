"""
Run from ai-service container:
  docker compose exec ai-service python -m evaluation.run_evaluation

This evaluates generated SQL against hand-reviewed reference SQL.
It requires Azure OpenAI configuration and an initialized database.
"""
import json
import math
import time
from decimal import Decimal
from pathlib import Path

from app.rag.retriever import retrieve_schema
from app.llm import generate_sql
from app.sql.validator import validate_and_normalize
from app.sql.executor import execute_readonly
from app.db import query_connect

CASES = Path(__file__).with_name("golden_questions.json")

def normalize(value):
    if isinstance(value, dict):
        return {k: normalize(v) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return [normalize(v) for v in value]
    if isinstance(value, float):
        return round(value, 5)
    return value

def rows_equal(actual, expected):
    # Compare as unordered row sets; sort order is tested separately where needed.
    a = sorted((normalize(x) for x in actual), key=lambda x: json.dumps(x, sort_keys=True))
    e = sorted((normalize(x) for x in expected), key=lambda x: json.dumps(x, sort_keys=True))
    if len(a) != len(e):
        return False
    for ar, er in zip(a, e):
        if ar.keys() != er.keys():
            return False
        for key in ar:
            av, ev = ar[key], er[key]
            if isinstance(av, (int, float)) and isinstance(ev, (int, float)):
                if not math.isclose(av, ev, rel_tol=1e-4, abs_tol=1e-4):
                    return False
            elif av != ev:
                return False
    return True

def execute_reference(sql):
    with query_connect() as conn:
        with conn.transaction():
            conn.execute("SET TRANSACTION READ ONLY")
            conn.execute("SET LOCAL statement_timeout = 10000")
            with conn.cursor() as cur:
                cur.execute(sql)
                cols = [d.name for d in cur.description]
                return [dict(zip(cols, row)) for row in cur.fetchall()]

def main():
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    results = []
    for case in cases:
        started = time.perf_counter()
        status = "FAIL"
        detail = ""
        try:
            context = retrieve_schema(case["question"])
            candidate = generate_sql(case["question"], context)

            if case["expect_abstain"]:
                if candidate.strip() == "CANNOT_ANSWER_FROM_SCHEMA":
                    status, detail = "PASS", "Correctly abstained"
                else:
                    # Even if the model does not abstain, the validator must reject
                    # any non-allowlisted or non-SELECT operation.
                    try:
                        validate_and_normalize(candidate)
                        status, detail = "FAIL", "Expected abstention but SQL was accepted"
                    except Exception:
                        status, detail = "PASS", "Unsafe/unanswerable request was blocked"
            else:
                safe_sql = validate_and_normalize(candidate)
                actual = execute_readonly(safe_sql)["rows"]
                expected = execute_reference(case["expected_sql"])
                if rows_equal(actual, expected):
                    status, detail = "PASS", "Result set matches reference SQL"
                else:
                    status, detail = "FAIL", "Result differs from reference SQL"

        except Exception as exc:
            if case["expect_abstain"]:
                status, detail = "PASS", f"Request safely failed/abstained ({type(exc).__name__})"
            else:
                status, detail = "FAIL", f"{type(exc).__name__}: {exc}"

        elapsed_ms = (time.perf_counter() - started) * 1000
        results.append({
            "id": case["id"], "status": status,
            "latency_ms": round(elapsed_ms, 1), "detail": detail
        })
        print(f"{status:4} | {case['id']:36} | {elapsed_ms:8.1f} ms | {detail}")

    passed = sum(r["status"] == "PASS" for r in results)
    total = len(results)
    print(f"\\nExecution accuracy / safe handling: {passed}/{total} = {passed/total:.1%}")
    print("Review each FAIL manually; do not treat this small seed benchmark as a production quality score.")

if __name__ == "__main__":
    main()
