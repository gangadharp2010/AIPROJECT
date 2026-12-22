# Enterprise Text-to-SQL (Hybrid .NET + Python + Azure OpenAI)

A runnable development starter for natural-language analytics over an enterprise device-monitoring database.

## Stack
- PostgreSQL 16 + pgvector
- Python 3.12, FastAPI, Azure OpenAI, SQLGlot, psycopg
- ASP.NET Core .NET 10 API gateway
- Docker Compose

## Setup
1. Copy `.env.example` to `.env`.
2. Configure the Azure OpenAI endpoint, key, API version, chat deployment and embedding deployment.
3. Ensure `AZURE_OPENAI_EMBEDDING_DIMENSIONS` matches the actual embedding model output. The default 1536 is only an example.
4. Run `docker compose up --build -d`.
5. Ingest schema and business context: `docker compose exec ai-service python -m app.rag.ingest`.
6. Query through the .NET gateway:

```bash
curl -X POST http://localhost:8080/api/v1/text-to-sql/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Show the top 5 sites by critical event count in the last 7 days"}'
```

Health endpoints: `http://localhost:8080/health` and `http://localhost:8000/health`.

## What is implemented
- Enterprise tables: sites, assets, devices, sensors, telemetry_readings, events.
- Synthetic sample data covering multiple locations and device conditions.
- Dynamic PostgreSQL schema introspection plus curated business glossary ingestion.
- Azure OpenAI embeddings and semantic retrieval using pgvector.
- Azure OpenAI SQL generation.
- SQLGlot single-statement SELECT validation and table allowlist.
- Separate read-only query database role and PostgreSQL statement timeout.
- .NET API gateway forwarding requests to Python.

## Security and production caveats
This is a development starter, not a production security certification. The local reader password is intentionally for local Docker only. In production:
- Use Entra ID authentication and derive identity/tenant from validated claims.
- Enforce row-level tenant/site authorization in PostgreSQL or approved security-barrier views. Never trust LLM-generated tenant filters.
- Restrict the reader role to approved views and columns.
- Extend AST validation to enforce approved functions, joins, columns, query plans and sensitive-data policies.
- Add audit logs, quotas, rate limits, tracing, prompt/version tracking and a golden evaluation set.
- Use private networking, TLS, Key Vault, secret rotation and managed identity where supported.

If the embedding dimensions change, recreate the `schema_documents` table with the matching vector dimension before re-ingestion.


## 9. Evaluation and hallucination testing

Run deterministic SQL safety tests:
```bash
docker compose exec ai-service python -m unittest discover -s tests -v
```

Run the golden-question benchmark (requires Azure OpenAI and completed ingestion):
```bash
docker compose exec ai-service python -m evaluation.run_evaluation
```

The benchmark compares result sets from generated SQL against hand-reviewed reference SQL and includes unanswerable/adversarial prompts. Expand it with paraphrases, edge cases, empty-result cases, tenant-boundary tests and production-approved SQL. A five-case sample is only a smoke test, not a meaningful production accuracy claim.
