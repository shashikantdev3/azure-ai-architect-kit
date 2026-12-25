// A small evaluation harness, the twin of src/fernhollow/evaluation.py. Same golden file,
// same metrics, same JSON field names, so result files from both apps can be compared.
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Fernhollow.Core;

public sealed record GoldenItem(
    [property: JsonPropertyName("id")] string Id,
    [property: JsonPropertyName("question")] string Question,
    [property: JsonPropertyName("expected_docs")] IReadOnlyList<string> ExpectedDocs,
    [property: JsonPropertyName("must_include")] IReadOnlyList<string>? MustInclude = null,
    [property: JsonPropertyName("category")] string Category = "answerable");

public sealed record ItemResult(
    [property: JsonPropertyName("id")] string Id,
    [property: JsonPropertyName("category")] string Category,
    [property: JsonPropertyName("retrieved_docs")] IReadOnlyList<string> RetrievedDocs,
    [property: JsonPropertyName("expected_docs")] IReadOnlyList<string> ExpectedDocs,
    [property: JsonPropertyName("recall")] double Recall,
    [property: JsonPropertyName("ndcg")] double Ndcg,
    [property: JsonPropertyName("hit")] bool Hit,
    [property: JsonPropertyName("reciprocal_rank")] double ReciprocalRank,
    [property: JsonPropertyName("keyword_coverage")] double KeywordCoverage,
    [property: JsonPropertyName("cited")] bool Cited,
    [property: JsonPropertyName("refused")] bool Refused,
    [property: JsonPropertyName("answer")] string Answer,
    [property: JsonPropertyName("latency_ms")] int LatencyMs = 0,
    [property: JsonPropertyName("prompt_tokens")] int PromptTokens = 0,
    [property: JsonPropertyName("completion_tokens")] int CompletionTokens = 0);

public static class Evaluation
{
    public static IReadOnlyList<GoldenItem> LoadGolden(string path) =>
        File.ReadAllLines(path)
            .Where(line => line.Trim().Length > 0)
            .Select(line => JsonSerializer.Deserialize<GoldenItem>(line)!)
            .ToList();

    public static bool IsRefusal(string answer)
    {
        var lowered = answer.ToLowerInvariant();
        return lowered.StartsWith("i don't know", StringComparison.Ordinal)
            || lowered.Contains(Text.NoAnswer.ToLowerInvariant(), StringComparison.Ordinal);
    }
  public const int RetrievalK = 5;

  public static double PrecisionAtK(
      IReadOnlyList<string> ranked,
      IReadOnlyList<string> expected,
      int k = RetrievalK)
  {
    if (k <= 0)
      throw new ArgumentOutOfRangeException(nameof(k));

    var relevant = expected.ToHashSet(StringComparer.Ordinal);
    var hits = ranked.Take(k).Count(relevant.Contains);

    return (double)hits / k;
  }

  public static double RecallAtK(
      IReadOnlyList<string> ranked,
      IReadOnlyList<string> expected,
      int k = RetrievalK)
  {
    if (k <= 0)
      throw new ArgumentOutOfRangeException(nameof(k));

    var relevant = expected.ToHashSet(StringComparer.Ordinal);

    if (relevant.Count == 0)
      return 0.0;

    var hits = ranked.Take(k).Count(relevant.Contains);

    return (double)hits / relevant.Count;
  }

  public static double NdcgAtK(
      IReadOnlyList<string> ranked,
      IReadOnlyList<string> expected,
      int k = RetrievalK)
  {
    if (k <= 0)
      throw new ArgumentOutOfRangeException(nameof(k));

    var relevant = expected.ToHashSet(StringComparer.Ordinal);

    if (relevant.Count == 0)
      return 0.0;

    var dcg = ranked
        .Take(k)
        .Select((doc, index) =>
            relevant.Contains(doc)
                ? 1.0 / Math.Log2(index + 2)
                : 0.0)
        .Sum();

    var idealHits = Math.Min(relevant.Count, k);

    var idcg = Enumerable.Range(0, idealHits)
        .Sum(index => 1.0 / Math.Log2(index + 2));

    return idcg == 0 ? 0.0 : dcg / idcg;
  }

  public static async Task<ItemResult> ScoreItemAsync(GoldenItem item, RagService service, CancellationToken ct = default)
    {
        var result = await service.AnswerAsync(item.Question, ct);
        var docs = new List<string>();
        foreach (var hit in result.Hits)
        {
            if (!docs.Contains(hit.Chunk.DocId))
            {
                docs.Add(hit.Chunk.DocId);
            }
        }
        var rank = docs.FindIndex(item.ExpectedDocs.Contains) + 1;
        var answerLower = result.Text.ToLowerInvariant();
        var mustInclude = item.MustInclude ?? [];
        var coverage = mustInclude.Count > 0
            ? (double)mustInclude.Count(w => answerLower.Contains(w.ToLowerInvariant(), StringComparison.Ordinal)) / mustInclude.Count
            : 1.0;
        return new ItemResult(
            item.Id,
            item.Category,
            docs,
            item.ExpectedDocs,
            RecallAtK(docs, item.ExpectedDocs),
            NdcgAtK(docs, item.ExpectedDocs),
            rank > 0,
            rank > 0 ? 1.0 / rank : 0.0,
            coverage,
            result.Citations.Count > 0,
            IsRefusal(result.Text),
            result.Text,
            result.LatencyMs,
            result.PromptTokens,
            result.CompletionTokens);
    }

    /// <summary>Nearest-rank percentile, like the Python version.</summary>
    public static int Percentile(IReadOnlyList<int> values, int pct)
    {
        if (values.Count == 0)
        {
            return 0;
        }
        var ordered = values.Order().ToList();
        var rank = Math.Max(1, (pct * ordered.Count + 99) / 100);
        return ordered[rank - 1];
    }

    public static Dictionary<string, double> Summarise(IReadOnlyList<ItemResult> results)
    {
        var answerable = results.Where(r => r.Category == "answerable").ToList();
        var outOfScope = results.Where(r => r.Category == "out_of_scope").ToList();
        static double Mean(IEnumerable<double> values)
        {
            var list = values.ToList();
            return list.Count > 0 ? Math.Round(list.Average(), 3, MidpointRounding.ToEven) : 0.0;
        }
        return new Dictionary<string, double>
        {
            ["questions"] = results.Count,
            ["hit_rate"] = Mean(answerable.Select(r => r.Hit ? 1.0 : 0.0)),
            ["mrr"] = Mean(answerable.Select(r => r.ReciprocalRank)),
            ["precision_at_5"] = Mean(answerable.Select(r => PrecisionAtK(r.RetrievedDocs, r.ExpectedDocs, 5))),
            ["recall_at_5"] = Mean(answerable.Select(r => r.Recall)),
            ["ndcg_at_5"] = Mean(answerable.Select(r => r.Ndcg)),
            ["keyword_coverage"] = Mean(answerable.Select(r => r.KeywordCoverage)),
            ["citation_rate"] = Mean(answerable.Select(r => r.Cited ? 1.0 : 0.0)),
            ["refusal_accuracy"] = Mean(outOfScope.Select(r => r.Refused ? 1.0 : 0.0)),
            ["avg_prompt_tokens"] = Mean(results.Select(r => (double)r.PromptTokens)),
            ["avg_completion_tokens"] = Mean(results.Select(r => (double)r.CompletionTokens)),
            ["avg_latency_ms"] = Mean(results.Select(r => (double)r.LatencyMs)),
            ["p95_latency_ms"] = Percentile(results.Select(r => r.LatencyMs).ToList(), 95),
        };
    }

    public static async Task<(Dictionary<string, double> Summary, IReadOnlyList<ItemResult> Items)> RunAsync(
        string golden, RagService service, CancellationToken ct = default)
    {
        var items = new List<ItemResult>();
        foreach (var item in LoadGolden(golden))
        {
            items.Add(await ScoreItemAsync(item, service, ct));
        }
        return (Summarise(items), items);
    }
}
