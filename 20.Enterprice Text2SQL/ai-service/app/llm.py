from openai import AzureOpenAI
from app.config import settings

client = AzureOpenAI(
    azure_endpoint=settings.azure_openai_endpoint,
    api_key=settings.azure_openai_api_key,
    api_version=settings.azure_openai_api_version,
)

def embed_text(text: str) -> list[float]:
    result = client.embeddings.create(
        model=settings.azure_openai_embedding_deployment, input=text
    )
    vector = result.data[0].embedding
    if len(vector) != settings.azure_openai_embedding_dimensions:
        raise ValueError(
            f"Embedding dimension {len(vector)} differs from configured "
            f"dimension {settings.azure_openai_embedding_dimensions}"
        )
    return vector

def generate_sql(question: str, schema_context: str) -> str:
    system_prompt = (
        "You are an enterprise PostgreSQL Text-to-SQL generator. "
        "Use only the supplied schema and business rules. Return exactly one "
        "PostgreSQL SELECT statement and nothing else. Never use INSERT, UPDATE, "
        "DELETE, DDL, COPY, stored procedures, system catalogs, unlisted tables "
        "or unlisted columns. Do not guess relationships or business definitions. "
        "Use explicit joins. Always include a numeric LIMIT no greater than 200. "
        "If the question cannot be answered from supplied context, return exactly "
        "CANNOT_ANSWER_FROM_SCHEMA. No markdown fences or explanation."
    )
    response = client.chat.completions.create(
        model=settings.azure_openai_chat_deployment,
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Question:\n{question}\n\nSchema/business context:\n{schema_context}"},
        ],
    )
    return (response.choices[0].message.content or "").strip()
