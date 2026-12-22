var builder = WebApplication.CreateBuilder(args);
builder.Services.AddHttpClient("AiService", client =>
{
    var baseUrl = builder.Configuration["AiService:BaseUrl"] ?? "http://localhost:8000/";
    client.BaseAddress = new Uri(baseUrl);
    client.Timeout = TimeSpan.FromSeconds(45);
});
var app = builder.Build();

app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "api-gateway" }));

app.MapPost("/api/v1/text-to-sql/query", async (
    QueryRequest request, IHttpClientFactory factory, CancellationToken cancellationToken) =>
{
    if (string.IsNullOrWhiteSpace(request.Question) || request.Question.Length < 5 || request.Question.Length > 2000)
        return Results.BadRequest(new { error = "Question must contain 5-2000 characters." });

    var client = factory.CreateClient("AiService");
    using var response = await client.PostAsJsonAsync("query", request, cancellationToken);
    var body = await response.Content.ReadAsStringAsync(cancellationToken);
    return Results.Content(body, "application/json", statusCode: (int)response.StatusCode);
});
app.Run();

record QueryRequest(string Question);
