// Fernhollow Assist API, .NET edition: the same endpoints and JSON as the Python app in src/api.
//   GET  /            chat page (the same files as the Python app)
//   GET  /health      liveness and the active profile (no secrets)
//   POST /api/chat    {"question": "..."} -> answer with citations
using System.Text.Json;
using System.Text.Json.Serialization;
using Azure.Monitor.OpenTelemetry.AspNetCore;
using Fernhollow.Core;
using Microsoft.Extensions.FileProviders;

var builder = WebApplication.CreateBuilder(args);

// Settings come from the same environment variable names as the Python app. Reading them through
// configuration also lets tests pass values with UseSetting.
var settings = Settings.FromEnvironment(key => builder.Configuration[key]);
builder.Services.AddSingleton(settings);
builder.Services.AddSingleton(_ => Factory.BuildService(settings));
builder.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower);

// Send traces, logs and metrics to Application Insights when it is configured.
if (!string.IsNullOrEmpty(builder.Configuration["APPLICATIONINSIGHTS_CONNECTION_STRING"]))
{
    builder.Services.AddOpenTelemetry().UseAzureMonitor();
}

var app = builder.Build();
var log = app.Services.GetRequiredService<ILoggerFactory>().CreateLogger("fernhollow.api");

if (settings.IngestOnStartup)
{
    var service = app.Services.GetRequiredService<RagService>();
    try
    {
        if (await service.Retriever.CountAsync() == 0)
        {
            var report = await Ingestion.IngestAsync(
                settings.DataDir,
                service.Embedder,
                service.Retriever,
                settings.EmbeddingDimensions,
                settings.ChunkMaxChars,
                settings.ChunkOverlap);
            log.LogInformation("Indexed {Chunks} chunks on startup", report.Chunks);
        }
    }
    catch (Exception err)
    {
        // Keep serving; /health shows the app is up.
        log.LogError(err, "Ingestion on startup failed");
    }
}

app.MapGet("/health", () => new HealthResponse("ok", AppInfo.Version, settings.Profile, settings.LlmProvider, settings.SearchProvider, settings.AnswerFormat));

app.MapPost("/api/chat", async (ChatRequest? request, RagService service, CancellationToken ct) =>
{
    // Same limits as the Python request model: a string of 1 to 4,000 characters, else 422.
    if (request?.Question is not { Length: >= 1 and <= 4000 } question)
    {
        return Results.Json(new ErrorResponse("question must be a string of 1 to 4000 characters."), statusCode: 422);
    }
    try
    {
        var answer = await service.AnswerAsync(question, ct);
        log.LogInformation("chat answered in {LatencyMs} ms with {Citations} citations", answer.LatencyMs, answer.Citations.Count);
        var body = settings.AnswerFormat == "json"
            ? new ChatResponseBody(answer.Text, answer.Citations, answer.Model, answer.LatencyMs,
                answer.Status, answer.Steps ?? [], answer.SafetyWarnings ?? [], answer.Parsed)
            : new ChatResponseBody(answer.Text, answer.Citations, answer.Model, answer.LatencyMs);
        return Results.Ok(body);
    }
    catch (QuestionException err)
    {
        return Results.Json(new ErrorResponse(err.Message), statusCode: 400);
    }
    catch (ModelException err)
    {
        log.LogError("Model call failed: {Message}", err.Message);
        return Results.Json(new ErrorResponse("The model is busy or unavailable."), statusCode: err.StatusCode == 429 ? 429 : 502);
    }
});

// The chat page. The files are linked from src/api/app/static at build time (see the .csproj).
var staticDir = builder.Configuration["STATIC_DIR"] is { Length: > 0 } configured
    ? configured
    : Path.Combine(AppContext.BaseDirectory, "static");
if (Directory.Exists(staticDir))
{
    var files = new PhysicalFileProvider(Path.GetFullPath(staticDir));
    app.UseStaticFiles(new StaticFileOptions { FileProvider = files, RequestPath = "/static" });
    app.MapGet("/", () => Results.File(Path.Combine(files.Root, "index.html"), "text/html"));
}
else
{
    log.LogWarning("Static folder {Folder} not found; the chat page is off", staticDir);
}

app.Run();

/// <summary>Kept in step with __version__ in src/fernhollow/__init__.py (a test checks it).</summary>
public static class AppInfo
{
    public const string Version = "0.1.0";
}

public sealed record ChatRequest(string? Question);

public sealed record ChatResponseBody(
    string Answer,
    IReadOnlyList<Citation> Citations,
    string Model,
    int LatencyMs,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? Status = null,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] IReadOnlyList<string>? Steps = null,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] IReadOnlyList<string>? SafetyWarnings = null,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] bool? Parsed = null);

public sealed record HealthResponse(string Status, string Version, string Profile, string LlmProvider, string SearchProvider, string AnswerFormat);

public sealed record ErrorResponse(string Detail);

// Lets the tests start the app with WebApplicationFactory<Program>.
public partial class Program;
