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
    ["--min-ndcg"] = "0"
};
var ingestFirst = false;
for (var i = 0; i < args.Length; i++)
{
    if (args[i] == "--ingest")
    {
        ingestFirst = true;
    }
    else if (args[i] is "--golden" or "--out" or "--min-hit-rate" or "--min-refusal-accuracy" or "--min-ndcg" && i + 1 < args.Length)
    {
        options[args[i]] = args[++i];
    }
    else
    {
        Console.Error.WriteLine($"Unknown argument: {args[i]}");
        Console.Error.WriteLine("Usage: [--golden file] [--out file] [--ingest] [--min-hit-rate x] [--min-refusal-accuracy x] [--min-ndcg x]"); return 2;
    }
}

var settings = Settings.FromEnvironment();
var service = Factory.BuildService(settings);
int? chunkCount = null;
if (ingestFirst || settings.SearchProvider == "memory")
{
    var ingestReport = await Ingestion.IngestAsync(
        settings.DataDir,
        service.Embedder,
        service.Retriever,
        settings.EmbeddingDimensions,
        settings.ChunkMaxChars,
        settings.ChunkOverlap);
    chunkCount = ingestReport.Chunks;
}
var (summary, items) = await Evaluation.RunAsync(options["--golden"], service);

// Relaxed escaping keeps answers readable in the file (for example "+" and quotes), like Python's json.dumps.
var pretty = new JsonSerializerOptions { WriteIndented = true, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };
Console.WriteLine(JsonSerializer.Serialize(summary, pretty));
if (options.TryGetValue("--out", out var outPath))
{
    var model = settings.LlmProvider == "stub"
        ? StubChatClient.ModelName
        : settings.LlmProvider == "azure" ? settings.ChatDeployment : settings.LocalChatModel;
    var report = new
    {
        run_at = DateTimeOffset.UtcNow.ToString("yyyy-MM-ddTHH:mm:sszzz", CultureInfo.InvariantCulture),
        profile = settings.Profile,
        llm_provider = settings.LlmProvider,
        search_provider = settings.SearchProvider,
        app = "dotnet",
        model,
        summary,
        items,
        chunk_count = chunkCount
    };
    Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outPath))!);
    await File.WriteAllTextAsync(outPath, JsonSerializer.Serialize(report, pretty) + "\n");
}

var failed = new List<string>();
var minHit = double.Parse(options["--min-hit-rate"], CultureInfo.InvariantCulture);
var minRefusal = double.Parse(options["--min-refusal-accuracy"], CultureInfo.InvariantCulture);
var minNdcg = double.Parse(options["--min-ndcg"], CultureInfo.InvariantCulture);
if (summary["hit_rate"] < minHit)
{
    failed.Add($"hit_rate {summary["hit_rate"]} < {minHit}");
}
if (summary["refusal_accuracy"] < minRefusal)
{
    failed.Add($"refusal_accuracy {summary["refusal_accuracy"]} < {minRefusal}");
}
if (summary["ndcg_at_5"] < minNdcg)
{
  failed.Add($"ndcg_at_5 {summary["ndcg_at_5"]} < {minNdcg}");
}
if (failed.Count > 0)
{
    Console.Error.WriteLine("EVAL GATE FAILED: " + string.Join("; ", failed));
    return 1;
}
return 0;
