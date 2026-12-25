using Fernhollow.Core;

namespace Fernhollow.Tests;

/// <summary>Paths in the repository, found by walking up from the test output folder.</summary>
internal static class Repo
{
    public static readonly string Root = FindRoot();

    public static string DataDir => Path.Combine(Root, "data", "docs");

    public static string Golden => Path.Combine(Root, "eval", "golden.jsonl");

    private static string FindRoot()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir is not null && !File.Exists(Path.Combine(dir.FullName, "azure.yaml")))
        {
            dir = dir.Parent;
        }
        return dir?.FullName ?? throw new InvalidOperationException("Repository root (azure.yaml) not found");
    }

    /// <summary>The stub settings CI uses: stub model, in-memory index, minimum score 0.2.</summary>
    public static Settings StubSettings() => Settings.FromEnvironment(name => name switch
    {
        "LLM_PROVIDER" => "stub",
        "SEARCH_PROVIDER" => "memory",
        "MIN_RETRIEVAL_SCORE" => "0.2",
        "DEPLOYMENT_PROFILE" => "stub",
        "DATA_DIR" => DataDir,
        _ => null,
    });

    public static async Task<RagService> StubServiceAsync()
    {
        var settings = StubSettings();
        var service = Factory.BuildService(settings);
        await Ingestion.IngestAsync(
            settings.DataDir,
            service.Embedder,
            service.Retriever,
            settings.EmbeddingDimensions,
            settings.ChunkMaxChars,
            settings.ChunkOverlap);
        return service;
    }
}
