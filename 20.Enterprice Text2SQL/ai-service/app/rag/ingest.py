import json
from app.db import admin_connect
from app.llm import embed_text
from app.rag.catalog import BUSINESS_KNOWLEDGE

def collect_documents():
    docs = []
    with admin_connect() as conn:
        rows = conn.execute(
            "SELECT table_name,column_name,data_type,is_nullable "
            "FROM information_schema.columns WHERE table_schema='public' "
            "AND table_name IN ('sites','assets','devices','sensors','telemetry_readings','events') "
            "ORDER BY table_name,ordinal_position"
        ).fetchall()
        grouped = {}
        for table, column, data_type, nullable in rows:
            grouped.setdefault(table, []).append(
                f"{column} ({data_type}, nullable={nullable})"
            )
        for table, columns in grouped.items():
            docs.append({
                "key": f"table:{table}",
                "content": f"Table public.{table}. Columns: " + "; ".join(columns),
                "metadata": {"kind": "table", "table": table},
            })

        fks = conn.execute(
            "SELECT tc.table_name,kcu.column_name,ccu.table_name,ccu.column_name "
            "FROM information_schema.table_constraints tc "
            "JOIN information_schema.key_column_usage kcu "
            "ON tc.constraint_name=kcu.constraint_name AND tc.table_schema=kcu.table_schema "
            "JOIN information_schema.constraint_column_usage ccu "
            "ON ccu.constraint_name=tc.constraint_name AND ccu.table_schema=tc.table_schema "
            "WHERE tc.constraint_type='FOREIGN KEY' AND tc.table_schema='public'"
        ).fetchall()
        for table, column, ref_table, ref_column in fks:
            docs.append({
                "key": f"fk:{table}:{column}",
                "content": f"Relationship: public.{table}.{column} references public.{ref_table}.{ref_column}.",
                "metadata": {"kind": "foreign_key", "table": table},
            })
    docs.extend(BUSINESS_KNOWLEDGE)
    return docs

def main():
    docs = collect_documents()
    with admin_connect() as conn:
        for doc in docs:
            vector = embed_text(doc["content"])
            vector_literal = "[" + ",".join(str(x) for x in vector) + "]"
            conn.execute(
                "INSERT INTO schema_documents(source_key,content,metadata,embedding,updated_at) "
                "VALUES (%s,%s,%s::jsonb,%s::vector,NOW()) "
                "ON CONFLICT(source_key) DO UPDATE SET content=EXCLUDED.content, "
                "metadata=EXCLUDED.metadata,embedding=EXCLUDED.embedding,updated_at=NOW()",
                (doc["key"], doc["content"], json.dumps(doc["metadata"]), vector_literal),
            )
        conn.commit()
    print(f"Ingested {len(docs)} schema/business documents.")

if __name__ == "__main__":
    main()
