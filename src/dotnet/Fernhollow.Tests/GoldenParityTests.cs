using System.Text.Json;
using Fernhollow.Core;

namespace Fernhollow.Tests;

/// <summary>
/// The .NET stub must behave like the Python stub on the golden set. The reference is
/// eval/results/stub.json, written by the Python harness. If you change the Python app or the
/// golden set, regenerate that file (see eval/README.md) and this test tells you whether the
/// .NET twin still matches.
/// </summary>
public class GoldenParityTests
{
    [Fact]
    public async Task Stub_passes_the_ci_gate()
    {
        var (summary, _) = await Evaluation.RunAsync(Repo.Golden, await Repo.StubServiceAsync());
        Assert.True(summary["hit_rate"] >= 0.87, $"hit_rate {summary["hit_rate"]} is under the 0.87 gate");
    }

    [Fact]
    public async Task Stub_answers_match_the_python_stub_item_by_item()
    {
        var reference = JsonDocument.Parse(File.ReadAllText(Path.Combine(Repo.Root, "eval", "results", "stub.json")));
        var expected = reference.RootElement.GetProperty("items").EnumerateArray()
            .ToDictionary(item => item.GetProperty("id").GetString()!);
        var (summary, items) = await Evaluation.RunAsync(Repo.Golden, await Repo.StubServiceAsync());

        Assert.Equal(expected.Count, items.Count);
        foreach (var item in items)
        {
            var python = expected[item.Id];
            Assert.Equal(python.GetProperty("retrieved_docs").EnumerateArray().Select(d => d.GetString()), item.RetrievedDocs);
            Assert.Equal(python.GetProperty("hit").GetBoolean(), item.Hit);
            Assert.Equal(python.GetProperty("cited").GetBoolean(), item.Cited);
            Assert.Equal(python.GetProperty("refused").GetBoolean(), item.Refused);
            Assert.Equal(python.GetProperty("answer").GetString(), item.Answer);
        }
        var pythonSummary = reference.RootElement.GetProperty("summary");
        foreach (var metric in new[] { "hit_rate", "mrr", "keyword_coverage", "citation_rate", "refusal_accuracy" })
        {
            Assert.Equal(pythonSummary.GetProperty(metric).GetDouble(), summary[metric]);
        }
    }
}
