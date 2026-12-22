from datetime import date, datetime
from decimal import Decimal
from app.db import query_connect
from app.config import settings

def json_value(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value

def execute_readonly(sql: str):
    with query_connect() as conn:
        with conn.transaction():
            conn.execute("SET TRANSACTION READ ONLY")
            conn.execute(f"SET LOCAL statement_timeout = {int(settings.query_timeout_ms)}")
            with conn.cursor() as cur:
                cur.execute(sql)
                columns = [desc.name for desc in cur.description]
                rows = cur.fetchmany(settings.max_result_rows)
                data = [
                    {columns[i]: json_value(value) for i, value in enumerate(row)}
                    for row in rows
                ]
                return {"columns": columns, "rows": data, "row_count": len(data)}
