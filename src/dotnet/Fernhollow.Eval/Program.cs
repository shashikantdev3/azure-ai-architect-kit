// Evaluate the .NET app on the golden set. Run it from the repository root:
//   dotnet run --project src/dotnet/Fernhollow.Eval -- --out eval-dotnet-stub.json --min-hit-rate 0.87
// It reads the same environment variables as the API and writes the same JSON as the Python harness.
using System.Globalization;
using System.Text.Json;
using Fernhollow.Core;

var options = new Dictionary<string, string>
{
    ["--golden"] = "eval/golden.jsonl",
    ["--min-hit-rate"] = "0",
    ["--min-refusal-accuracy"] = "0",
};
var ingestFirst = false;



var compareFewShot = false;
for (var i = 0; i < args.Length; i++)
{
    if (args[i] == "--ingest")
    {
        ingestFirst = true;
    }
    else if (args[i] == "--few-shot-experiment")
    {
        compareFewShot = true;
    }
    else if (args[i] is "--golden" or "--out" or "--min-hit-rate" or "--min-refusal-accuracy" && i + 1 < args.Length)
    {
        options[args[i]] = args[++i];
    }
    else
    {
        Console.Error.WriteLine($"Unknown argument: {args[i]}");
        Console.Error.WriteLine("Usage: [--golden file] [--out file] [--ingest] [--few-shot-experiment] [--min-hit-rate x] [--min-refusal-accuracy x]");
        return 2;
    }
}

var settings = Settings.FromEnvironment();
if (compareFewShot && settings.LlmProvider != "openai_compatible")
{
    Console.Error.WriteLine("--few-shot-experiment requires LLM_PROVIDER=openai_compatible (a local model).");
    return 2;
}
if (compareFewShot
    && (!Uri.TryCreate(settings.LlmBaseUrl, UriKind.Absolute, out var modelEndpoint)
        || !modelEndpoint.IsLoopback))
{
    Console.Error.WriteLine("--few-shot-experiment requires a loopback LLM_BASE_URL for local inference.");
    return 2;
}
if (compareFewShot && settings.SearchProvider == "azure")
{
    Console.Error.WriteLine("--few-shot-experiment requires local SEARCH_PROVIDER=memory or qdrant.");
    return 2;
}
if (compareFewShot && settings.AnswerFormat != "json")
{
    Console.Error.WriteLine("--few-shot-experiment requires ANSWER_FORMAT=json.");
    return 2;
}
if (compareFewShot && !options.ContainsKey("--out"))
{
    Console.Error.WriteLine("--few-shot-experiment requires --out for its report.");
    return 2;
}

var variants = compareFewShot
    ? new[] { (Name: "zero_shot", Enabled: false), (Name: "few_shot", Enabled: true) }
    : new[] { (Name: settings.FewShotExamples ? "few_shot" : "zero_shot", Enabled: settings.FewShotExamples) };
var runs = new List<(string Name, Dictionary<string, double> Summary, IReadOnlyList<ItemResult> Items, int? ChunkCount)>();
foreach (var variant in variants)
{
    var variantSettings = settings with { FewShotExamples = variant.Enabled };
    var service = Factory.BuildService(variantSettings);
    int? chunkCount = null;
    if (ingestFirst || variantSettings.SearchProvider == "memory")
    {
        var ingestReport = await Ingestion.IngestAsync(
            variantSettings.DataDir,
            service.Embedder,
            service.Retriever,
            variantSettings.EmbeddingDimensions,
            variantSettings.ChunkMaxChars,
            variantSettings.ChunkOverlap);
        chunkCount = ingestReport.Chunks;
    }
    var (summary, items) = await Evaluation.RunAsync(options["--golden"], service);
    runs.Add((variant.Name, summary, items, chunkCount));
}

// Relaxed escaping keeps answers readable in the file (for example "+" and quotes), like Python's json.dumps.
var pretty = new JsonSerializerOptions { WriteIndented = true, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };
object consoleSummary = compareFewShot
    ? runs.ToDictionary(run => run.Name, run => run.Summary)
    : runs[0].Summary;
Console.WriteLine(JsonSerializer.Serialize(consoleSummary, pretty));
if (options.TryGetValue("--out", out var outPath))
{
    var model = settings.LlmProvider == "stub"
        ? StubChatClient.ModelName
        : settings.LlmProvider == "azure" ? settings.ChatDeployment : settings.LocalChatModel;
    object report = compareFewShot
        ? new
        {
            run_at = DateTimeOffset.UtcNow.ToString("yyyy-MM-ddTHH:mm:sszzz", CultureInfo.InvariantCulture),
            profile = settings.Profile,
            llm_provider = settings.LlmProvider,
            search_provider = settings.SearchProvider,
            app = "dotnet",
            model,
            golden = Path.GetFullPath(options["--golden"]),
            cost_basis = "Local model API cost is $0; hardware and electricity are excluded.",
            variants = runs.ToDictionary(
                run => run.Name,
                run => new
                {
                    few_shot_examples = run.Name == "few_shot",
                    summary = run.Summary,
                    items = run.Items,
                    chunk_count = run.ChunkCount,
                    cost_per_1000_questions_usd = 0.0,
                }),
        }
        : new
        {
            run_at = DateTimeOffset.UtcNow.ToString("yyyy-MM-ddTHH:mm:sszzz", CultureInfo.InvariantCulture),
            profile = settings.Profile,
            llm_provider = settings.LlmProvider,
            search_provider = settings.SearchProvider,
            app = "dotnet",
            model,
            summary = runs[0].Summary,
            items = runs[0].Items,
            chunk_count = runs[0].ChunkCount,
        };
    Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outPath))!);
    await File.WriteAllTextAsync(outPath, JsonSerializer.Serialize(report, pretty) + "\n");
}

var failed = new List<string>();
var minHit = double.Parse(options["--min-hit-rate"], CultureInfo.InvariantCulture);
var minRefusal = double.Parse(options["--min-refusal-accuracy"], CultureInfo.InvariantCulture);
foreach (var run in runs)
{
    if (run.Summary["hit_rate"] < minHit)
    {
        failed.Add($"{run.Name} hit_rate {run.Summary["hit_rate"]} < {minHit}");
    }
    if (run.Summary["refusal_accuracy"] < minRefusal)
    {
        failed.Add($"{run.Name} refusal_accuracy {run.Summary["refusal_accuracy"]} < {minRefusal}");
    }
}
if (failed.Count > 0)
{
    Console.Error.WriteLine("EVAL GATE FAILED: " + string.Join("; ", failed));
    return 1;
}
return 0;
