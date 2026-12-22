import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {
    "sites", "assets", "devices", "sensors", "telemetry_readings", "events"
}
FORBIDDEN_FUNCTIONS = {
    "PG_SLEEP", "DBLINK", "LO_IMPORT", "LO_EXPORT",
    "PG_READ_FILE", "PG_READ_BINARY_FILE", "SET_CONFIG"
}

def validate_and_normalize(sql: str, max_rows: int = 200) -> str:
    if not sql or sql.strip() == "CANNOT_ANSWER_FROM_SCHEMA":
        raise ValueError("Question cannot be answered from available schema context.")
    statements = sqlglot.parse(sql, read="postgres")
    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Exactly one SQL statement is required.")
    tree = statements[0]
    if not isinstance(tree, exp.Select):
        raise ValueError("Only SELECT statements are permitted.")

    # Also inspect nested CTEs/subqueries: a top-level SELECT can contain
    # data-modifying CTEs in PostgreSQL.
    forbidden_nodes = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Alter, exp.Create)
    if any(tree.find_all(node_type) for node_type in forbidden_nodes):
        raise ValueError("Data-modifying or DDL operations are prohibited anywhere in the query.")

    if tree.args.get("into") or tree.args.get("locks"):
        raise ValueError("SELECT INTO and row-locking clauses are prohibited.")

    for table in tree.find_all(exp.Table):
        if table.db and table.db.lower() != "public":
            raise ValueError("Only the public schema is permitted.")
        if table.name.lower() not in ALLOWED_TABLES:
            raise ValueError(f"Table is not allowlisted: {table.name}")

    for func in tree.find_all(exp.Func):
        if func.sql_name().upper() in FORBIDDEN_FUNCTIONS:
            raise ValueError(f"Function is not permitted: {func.sql_name()}")

    limit = tree.args.get("limit")
    if limit is None:
        tree = tree.limit(max_rows)
    else:
        try:
            requested = int(limit.expression.this)
        except Exception:
            raise ValueError("LIMIT must be a numeric literal.")
        if requested < 1:
            raise ValueError("LIMIT must be positive.")
        if requested > max_rows:
            tree = tree.limit(max_rows)
    return tree.sql(dialect="postgres")
