from fastapi import FastAPI, HTTPException
from app.models import QueryRequest, QueryResponse
from app.rag.retriever import retrieve_schema
from app.llm import generate_sql
from app.sql.validator import validate_and_normalize
from app.sql.executor import execute_readonly

app = FastAPI(title="Enterprise Text-to-SQL AI Service", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    try:
        context = retrieve_schema(request.question)
        candidate = generate_sql(request.question, context)
        safe_sql = validate_and_normalize(candidate)
        result = execute_readonly(safe_sql)
        summary = (
            "The query executed successfully but returned no rows."
            if result["row_count"] == 0
            else f"The query executed successfully and returned {result['row_count']} row(s)."
        )
        return QueryResponse(
            question=request.question, generated_sql=safe_sql,
            execution_status="SUCCESS", row_count=result["row_count"],
            columns=result["columns"], data=result["rows"], summary=summary,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        # Avoid returning SQL driver traces, prompts or secrets to callers.
        raise HTTPException(status_code=500, detail=f"Text-to-SQL failed: {type(exc).__name__}")
