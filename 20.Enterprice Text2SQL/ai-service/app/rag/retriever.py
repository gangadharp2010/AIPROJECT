from app.db import query_connect
from app.config import settings
from app.llm import embed_text

def retrieve_schema(question: str) -> str:
    vector = embed_text(question)
    literal = "[" + ",".join(str(x) for x in vector) + "]"
    # Runtime retrieval uses the restricted reader identity, not the ingestion/admin identity.
    with query_connect() as conn:
        rows = conn.execute(
            "SELECT content FROM schema_documents WHERE embedding IS NOT NULL "
            "ORDER BY embedding <=> %s::vector LIMIT %s",
            (literal, settings.top_k_schema_docs),
        ).fetchall()
    if not rows:
        raise RuntimeError("No schema context. Run the schema ingestion job first.")
    return "\n\n".join(row[0] for row in rows)
