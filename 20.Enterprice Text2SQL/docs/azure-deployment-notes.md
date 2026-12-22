# Azure deployment plan (next phase)

- Azure Database for PostgreSQL Flexible Server with pgvector support verified for the selected server version.
- Azure OpenAI resource with separate chat and embedding deployments.
- Azure Container Apps for Python and .NET services; use AKS only if Kubernetes is an explicit learning objective.
- Key Vault for secrets, managed identity where supported, private networking and TLS.
- Application Insights and OpenTelemetry for traces, errors and latency.

Evaluate Central India against current Azure OpenAI model availability, quota, PostgreSQL extension support and pricing before provisioning. Keep services and database in a nearby compatible region. For lowest learning cost, run PostgreSQL locally first; Azure Database for PostgreSQL and Azure OpenAI can incur charges while idle. Configure budgets and delete resources when finished.
