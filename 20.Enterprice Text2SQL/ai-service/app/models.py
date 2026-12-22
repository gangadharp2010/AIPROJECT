from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)

class QueryResponse(BaseModel):
    question: str
    generated_sql: str
    execution_status: str
    row_count: int
    columns: list[str]
    data: list[dict]
    summary: str
