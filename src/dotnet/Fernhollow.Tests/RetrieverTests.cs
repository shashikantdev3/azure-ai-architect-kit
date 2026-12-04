using System.Net;
using System.Text;
using Azure.Search.Documents.Indexes;
using Fernhollow.Core;

namespace Fernhollow.Tests;

public class RetrieverTests
{
    private static AzureSearchRetriever Azure(string mode) =>
        new(new SearchIndexClient(new Uri("https://example.search.windows.net"), new FakeCredential()), "fernhollow-docs", mode);

    [Fact]
    public void Hybrid_sends_text_and_vector()
    {
        var retriever = Azure("hybrid");
        var options = retriever.SearchOptionsFor(new float[] { 0.1f, 0.2f }, 4);
        Assert.Equal("Y-310", retriever.SearchTextFor("Y-310"));
        Assert.Equal(4, options.Size);
        Assert.Equal(4, options.VectorSearch.Queries.Single().KNearestNeighborsCount);
        Assert.Equal(["id", "doc_id", "title", "source", "section", "text"], options.Select);
    }

    [Fact]
    public void Vector_mode_sends_no_text_and_keyword_mode_no_vector()
    {
        Assert.Null(Azure("vector").SearchTextFor("Y-310"));
        Assert.Null(Azure("keyword").SearchOptionsFor(new float[] { 0.1f }, 4).VectorSearch);
        Assert.Throws<ArgumentException>(() => Azure("semantic"));
    }

    [Fact]
    public void Index_has_the_same_fields_as_the_python_app()
    {
        var index = Azure("hybrid").IndexDefinition(1536);
        Assert.Equal(["id", "doc_id", "source", "title", "section", "text", "text_vector"], index.Fields.Select(f => f.Name));
        var vector = index.Fields.Single(f => f.Name == "text_vector");
        Assert.Equal(1536, vector.VectorSearchDimensions);
        Assert.True(vector.IsHidden);
    }

    [Fact]
    public void Qdrant_point_ids_match_python_uuid5()
    {
        // Python: uuid.uuid5(uuid.NAMESPACE_URL, "lockout-tagout-000")
        Assert.Equal("f1aeef89-34de-5b4b-b27e-8818d8135c6e", QdrantRetriever.PointId("lockout-tagout-000").ToString());
    }

    [Fact]
    public async Task Qdrant_search_reads_payload_and_score()
    {
        const string body = """
            {"result": [{"score": 0.87, "payload": {"id": "a-000", "doc_id": "a", "title": "A",
             "source": "a.md", "section": "S", "text": "hello"}}]}
            """;
        var http = new HttpClient(new FakeHandler(HttpStatusCode.OK, body));
        var hits = await new QdrantRetriever("http://qdrant:6333", "docs", http).SearchAsync("q", new float[] { 1f }, 4);
        Assert.Equal(new Chunk("a-000", "a", "A", "a.md", "S", "hello"), hits.Single().Chunk);
        Assert.Equal(0.87, hits.Single().Score);
    }

    [Fact]
    public async Task Qdrant_count_is_zero_when_the_collection_is_missing()
    {
        var http = new HttpClient(new FakeHandler(HttpStatusCode.NotFound, "{}"));
        Assert.Equal(0, await new QdrantRetriever("http://qdrant:6333", "docs", http).CountAsync());
    }

    private sealed class FakeHandler(HttpStatusCode status, string body) : HttpMessageHandler
    {
        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct) =>
            Task.FromResult(new HttpResponseMessage(status) { Content = new StringContent(body, Encoding.UTF8, "application/json") });
    }

    private sealed class FakeCredential : global::Azure.Core.TokenCredential
    {
        public override global::Azure.Core.AccessToken GetToken(global::Azure.Core.TokenRequestContext context, CancellationToken ct) =>
            new("fake", DateTimeOffset.UtcNow.AddHours(1));

        public override ValueTask<global::Azure.Core.AccessToken> GetTokenAsync(global::Azure.Core.TokenRequestContext context, CancellationToken ct) =>
            ValueTask.FromResult(GetToken(context, ct));
    }
}
