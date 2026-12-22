using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc.Testing;

namespace Fernhollow.Tests;

public sealed class StubApiFactory : WebApplicationFactory<Program>
{
    protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
    {
        builder.UseSetting("LLM_PROVIDER", "stub");
        builder.UseSetting("SEARCH_PROVIDER", "memory");
        builder.UseSetting("MIN_RETRIEVAL_SCORE", "0.2");
        builder.UseSetting("DATA_DIR", Repo.DataDir);
        builder.UseSetting("ANSWER_FORMAT", "text");
    }
}

public sealed class JsonStubApiFactory : WebApplicationFactory<Program>
{
    protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
    {
        builder.UseSetting("LLM_PROVIDER", "stub");
        builder.UseSetting("SEARCH_PROVIDER", "memory");
        builder.UseSetting("MIN_RETRIEVAL_SCORE", "0.2");
        builder.UseSetting("DATA_DIR", Repo.DataDir);
        builder.UseSetting("ANSWER_FORMAT", "json");
    }
}

public class ApiTests(StubApiFactory factory) : IClassFixture<StubApiFactory>
{
    private readonly HttpClient _client = factory.CreateClient();

    [Fact]
    public async Task Health_reports_the_profile()
    {
        var body = await _client.GetFromJsonAsync<JsonElement>("/health", TestContext.Current.CancellationToken);
        Assert.Equal("ok", body.GetProperty("status").GetString());
        Assert.Equal("stub", body.GetProperty("llm_provider").GetString());
        Assert.Equal("memory", body.GetProperty("search_provider").GetString());
        Assert.Equal("text", body.GetProperty("answer_format").GetString());
    }

    [Fact]
    public async Task Chat_returns_answer_with_citations_in_the_python_shape()
    {
        var response = await _client.PostAsJsonAsync(
            "/api/chat", new { question = "Who must approve a part order of 8,000 EUR?" }, TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
        Assert.Contains("site manager", body.GetProperty("answer").GetString());
        Assert.Equal("stub-extractive", body.GetProperty("model").GetString());
        Assert.True(body.TryGetProperty("latency_ms", out _));
        var sources = body.GetProperty("citations").EnumerateArray().Select(c => c.GetProperty("source").GetString());
        Assert.Contains("parts-ordering.md", sources);
        var first = body.GetProperty("citations")[0];
        Assert.Equal(["number", "title", "source", "section"], first.EnumerateObject().Select(p => p.Name));
    }

    [Fact]
    public async Task Json_answer_format_returns_the_structured_contract()
    {
        using var factory = new JsonStubApiFactory();
        using var client = factory.CreateClient();
        var response = await client.PostAsJsonAsync(
            "/api/chat", new { question = "Who must approve a part order of 8,000 EUR?" }, TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
        Assert.True(body.TryGetProperty("status", out _));
        Assert.True(body.TryGetProperty("answer", out _));
        Assert.True(body.TryGetProperty("steps", out _));
        Assert.True(body.TryGetProperty("safety_warnings", out _));
        Assert.True(body.TryGetProperty("parsed", out var parsed));
        Assert.True(parsed.GetBoolean(), "JSON mode should return a schema-shaped stub response");
        Assert.True(body.TryGetProperty("citations", out _));
    }

    [Fact]
    public async Task Empty_question_is_422_and_too_long_is_400()
    {
        var empty = await _client.PostAsJsonAsync("/api/chat", new { question = "" }, TestContext.Current.CancellationToken);
        Assert.Equal((HttpStatusCode)422, empty.StatusCode);
        var tooLong = await _client.PostAsJsonAsync("/api/chat", new { question = new string('x', 2500) }, TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.BadRequest, tooLong.StatusCode);
        var body = await tooLong.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
        Assert.Contains("2000", body.GetProperty("detail").GetString());
    }

    [Fact]
    public async Task Chat_page_and_static_files_are_served()
    {
        var page = await _client.GetStringAsync("/", TestContext.Current.CancellationToken);
        Assert.Contains("Fernhollow Assist", page);
        var script = await _client.GetAsync("/static/app.js", TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.OK, script.StatusCode);
        var scriptText = await script.Content.ReadAsStringAsync(TestContext.Current.CancellationToken);
        Assert.Contains("JSON.stringify(data, null, 2)", scriptText);
    }

    [Fact]
    public void Version_matches_the_python_package()
    {
        var init = File.ReadAllText(Path.Combine(Repo.Root, "src", "fernhollow", "__init__.py"));
        var python = Regex.Match(init, "__version__ = \"([^\"]+)\"").Groups[1].Value;
        Assert.Equal(AppInfo.Version, python);
    }
}
