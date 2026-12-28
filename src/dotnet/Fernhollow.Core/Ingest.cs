// Load the Fernhollow documents, chunk them, embed them and push them to the index.
using Microsoft.Extensions.AI;

namespace Fernhollow.Core;

public sealed record IngestReport(int Documents, int Chunks);

public static class Ingestion
{
    public static async Task<IngestReport> IngestAsync(
        string source,
        IEmbeddingGenerator<string, Embedding<float>> embedder,
        IRetriever retriever,
        int dimensions,
        int chunkMaxChars = 1200,
        int chunkOverlap = 150,
        int batchSize = 16,
        CancellationToken ct = default)
    {
        var documents = Chunking.LoadFolder(source);
        var chunks = documents.SelectMany(d => Chunking.ChunkDocument(d, chunkMaxChars, chunkOverlap)).ToList();
        await retriever.EnsureIndexAsync(dimensions, ct);
        for (var start = 0; start < chunks.Count; start += batchSize)
        {
            var batch = chunks.Skip(start).Take(batchSize).ToList();
            var vectors = await embedder.GenerateAsync(batch.Select(c => c.Text), cancellationToken: ct);
            await retriever.UpsertAsync(batch, vectors.Select(v => v.Vector).ToList(), ct);
        }
        return new IngestReport(documents.Count, chunks.Count);
    }
}
