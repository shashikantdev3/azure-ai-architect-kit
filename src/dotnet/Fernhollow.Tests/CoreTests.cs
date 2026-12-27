using Fernhollow.Core;
using Microsoft.Extensions.AI;

namespace Fernhollow.Tests;

public class ChunkingTests
{
    [Fact]
    public void Slug_matches_python()
    {
        Assert.Equal("lockout-tagout", Chunking.Slug("Lockout Tagout"));
        Assert.Equal("yaw-system-fault-codes", Chunking.Slug("yaw-system_fault codes!"));
    }

    [Fact]
    public void Sections_keep_preamble_and_skip_empty_headings()
    {
        var sections = Chunking.Sections("Intro line\n\n# One\nBody one\n## Empty\n## Two\nBody two\n");
        Assert.Equal([("", "Intro line"), ("One", "Body one"), ("Two", "Body two")], sections);
    }

    [Fact]
    public void Long_sections_split_with_overlap()
    {
        var body = string.Join("\n\n", Enumerable.Range(1, 6).Select(i => new string((char)('a' + i), 50)));
        var pieces = Chunking.SplitLong(body, maxChars: 120, overlap: 10);
        Assert.True(pieces.Count > 1);
        Assert.StartsWith(pieces[0][^10..], pieces[1]);
    }

    [Fact]
    public void Sample_data_gives_the_same_chunk_count_as_python()
    {
        // Python: 9 documents, 47 chunks (src/fernhollow/chunking.py on data/docs).
        var docs = Chunking.LoadFolder(Repo.DataDir);
        Assert.Equal(9, docs.Count);
        Assert.Equal(47, docs.Sum(d => Chunking.ChunkDocument(d).Count));
    }

    [Fact]
    public void Long_synthetic_document_is_split_at_paragraphs_with_overlap()
    {
        var paragraphs = Enumerable.Range(1, 4)
            .Select(i => new string((char)('a' + i), 300))
            .ToList();
        var document = new Document(
            "test",
            "Test",
            "test.md",
            "# Limits\n" + string.Join("\n\n", paragraphs));

        var chunks = Chunking.ChunkDocument(document, maxChars: 150, overlap: 20);

        Assert.Equal(4, chunks.Count);
        Assert.Contains(paragraphs[0][^20..], chunks[1].Text);
        Assert.Contains(paragraphs[1], chunks[1].Text);
    }
}

public class StubTests
{
    [Fact]
    public void Hash_embedder_matches_python_values()
    {
        // From Python: HashEmbedder(256)._vector("Rotor lock pin, then lock the rotor").
        var vector = new HashEmbeddingGenerator(256).Vector("Rotor lock pin, then lock the rotor");
        var nonZero = vector.Select((v, i) => (i, Math.Round(v, 6))).Where(x => x.Item2 != 0).ToList();
        Assert.Equal([(14, 0.316228), (138, 0.316228), (220, 0.632456), (230, -0.632456)], nonZero);
    }

    [Fact]
    public async Task Hash_embedder_works_as_an_IEmbeddingGenerator()
    {
        IEmbeddingGenerator<string, Embedding<float>> generator = new HashEmbeddingGenerator(64);
        var vector = await generator.GenerateVectorAsync("gearbox oil");
        Assert.Equal(64, vector.Length);
    }

    [Fact]
    public void Stub_chat_cites_the_best_sentences()
    {
        var user = "Sources:\n[1] Climbing > Limits (source: c.md)\nDo not climb above 15 m/s wind speed. Check the forecast.\n\n"
            + "[2] Oil (source: o.md)\nChange the gearbox oil yearly.\n\nQuestion: What is the wind speed limit for climbing?";
        Assert.StartsWith("Do not climb above 15 m/s wind speed. [1]", StubChatClient.Answer(user));
    }

    [Fact]
    public void Stub_chat_says_it_does_not_know()
    {
        var user = "Sources:\n[1] Oil (source: o.md)\nChange the gearbox oil yearly.\n\nQuestion: Who won the football?";
        Assert.Equal(Text.NoAnswer, StubChatClient.Answer(user));
    }
}

public class RagTests
{
    private sealed class ReplyChat(string reply) : IChatClient
    {
        public IReadOnlyList<ChatMessage> LastMessages { get; private set; } = [];

        public Task<ChatResponse> GetResponseAsync(
            IEnumerable<ChatMessage> messages,
            ChatOptions? options = null,
            CancellationToken cancellationToken = default)
        {
            LastMessages = messages.ToList();
            return Task.FromResult(new ChatResponse(new ChatMessage(ChatRole.Assistant, reply)));
        }

        public async IAsyncEnumerable<ChatResponseUpdate> GetStreamingResponseAsync(
            IEnumerable<ChatMessage> messages,
            ChatOptions? options = null,
            [System.Runtime.CompilerServices.EnumeratorCancellation] CancellationToken cancellationToken = default)
        {
            var response = await GetResponseAsync(messages, options, cancellationToken);
            foreach (var update in response.ToChatResponseUpdates())
            {
                yield return update;
            }
        }

        public object? GetService(Type serviceType, object? serviceKey = null) =>
            serviceKey is null && serviceType.IsInstanceOfType(this) ? this : null;

        public void Dispose()
        {
        }
    }

    [Fact]
    public async Task Empty_and_long_questions_are_rejected()
    {
        var service = await Repo.StubServiceAsync();
        await Assert.ThrowsAsync<QuestionException>(() => service.AnswerAsync("   "));
        await Assert.ThrowsAsync<QuestionException>(() => service.AnswerAsync(new string('x', 2001)));
    }

    [Fact]
    public async Task No_hits_means_no_model_call()
    {
        var service = new RagService(new StubChatClient(), new HashEmbeddingGenerator(), new InMemoryRetriever());
        var answer = await service.AnswerAsync("Anything?");
        Assert.Equal(Text.NoAnswer, answer.Text);
        Assert.Equal("none", answer.Model);
    }

    [Fact]
    public void Citations_are_unique_and_in_range()
    {
        var hits = Enumerable.Range(1, 2)
            .Select(i => new Hit(new Chunk($"c{i}", $"d{i}", $"T{i}", $"s{i}.md", "", "text"), 1))
            .ToList();
        var citations = RagService.ExtractCitations("A [2]. B [1]. C [2]. D [7].", hits);
        Assert.Equal([2, 1], citations.Select(c => c.Number));
        Assert.Equal("s2.md", citations[0].Source);
    }

    [Fact]
    public async Task Json_mode_parses_answers_and_examples_are_opt_in()
    {
        var indexed = await Repo.StubServiceAsync();
        const string validJson = """{"answer":"Tower climbing is not allowed above 15 m/s [1].","citations":[1]}""";
        var fewShotChat = new ReplyChat(validJson);
        var fewShot = new RagService(fewShotChat, indexed.Embedder, indexed.Retriever)
        {
            AnswerFormat = "json",
            FewShotExamples = true,
        };

        var answer = await fewShot.AnswerAsync("What is the wind speed limit for climbing the tower?");

        Assert.True(answer.JsonValid);
        Assert.Equal("Tower climbing is not allowed above 15 m/s [1].", answer.Text);
        Assert.Equal([1], answer.Citations.Select(citation => citation.Number));
        Assert.Contains("Worked example 1", fewShotChat.LastMessages[0].Text);
        Assert.Contains("Worked example 2", fewShotChat.LastMessages[0].Text);

        const string wrongShape = """{"answer":"not valid","citations":[{}]}""";
        var zeroShotChat = new ReplyChat(wrongShape);
        var zeroShot = new RagService(zeroShotChat, indexed.Embedder, indexed.Retriever)
        {
            AnswerFormat = "json",
        };
        var invalid = await zeroShot.AnswerAsync("What is the wind speed limit for climbing the tower?");

        Assert.False(invalid.JsonValid);
        Assert.Equal(wrongShape, invalid.Text);
        Assert.DoesNotContain("Worked example", zeroShotChat.LastMessages[0].Text);
    }

    [Fact]
    public void Unknown_provider_fails_fast()
    {
        var err = Assert.Throws<ArgumentException>(() =>
            Settings.FromEnvironment(name => name == "LLM_PROVIDER" ? "nope" : null));
        Assert.Contains("LLM_PROVIDER", err.Message);
    }
}

public class EvaluationTests
{
    [Fact]
    public void Json_parse_rate_counts_only_model_replies()
    {
        var valid = new ItemResult("1", "answerable", [], true, 1, 1, true, false, "")
        {
            JsonValid = true,
        };
        var invalid = new ItemResult("2", "answerable", [], true, 1, 1, true, false, "")
        {
            JsonValid = false,
        };
        var noReply = new ItemResult("3", "answerable", [], false, 0, 1, false, false, "");

        Assert.Equal(0.5, Evaluation.Summarise([valid, invalid, noReply])["json_parse_rate"]);
        Assert.DoesNotContain("json_parse_rate", Evaluation.Summarise([noReply]).Keys);
    }

    [Fact]
    public void Percentile_is_nearest_rank()
    {
        Assert.Equal(0, Evaluation.Percentile([], 95));
        Assert.Equal(10, Evaluation.Percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 95));
        Assert.Equal(5, Evaluation.Percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 50));
    }

    [Fact]
    public void Refusals_are_detected()
    {
        Assert.True(Evaluation.IsRefusal(Text.NoAnswer));
        Assert.True(Evaluation.IsRefusal("I don't know."));
        Assert.False(Evaluation.IsRefusal("Lock the rotor [1]."));
    }
}
public class SettingsTests
{
    [Fact]
    public void Chunk_settings_load_from_environment()
    {
        var settings = Settings.FromEnvironment(name => name switch
        {
            "LLM_PROVIDER" => "stub",
            "SEARCH_PROVIDER" => "memory",
            "CHUNK_MAX_CHARS" => "800",
            "CHUNK_OVERLAP" => "100",
            _ => null,
        });

        Assert.Equal(800, settings.ChunkMaxChars);
        Assert.Equal(100, settings.ChunkOverlap);
    }

    [Fact]
    public void Few_shot_and_json_settings_load_from_environment()
    {
        var defaults = Settings.FromEnvironment(_ => null);
        var settings = Settings.FromEnvironment(name => name switch
        {
            "ANSWER_FORMAT" => "json",
            "FEW_SHOT_EXAMPLES" => "true",
            _ => null,
        });

        Assert.Equal("text", defaults.AnswerFormat);
        Assert.False(defaults.FewShotExamples);
        Assert.Equal("json", settings.AnswerFormat);
        Assert.True(settings.FewShotExamples);
    }

    [Fact]
    public void Unsupported_answer_format_is_rejected()
    {
        var error = Assert.Throws<ArgumentException>(() =>
            Settings.FromEnvironment(name => name == "ANSWER_FORMAT" ? "xml" : null));
        Assert.Contains("ANSWER_FORMAT", error.Message);
    }

    [Fact]
    public void Negative_overlap_is_rejected()
    {
        Assert.Throws<ArgumentException>(() =>
            Settings.FromEnvironment(name => name switch
            {
                "LLM_PROVIDER" => "stub",
                "SEARCH_PROVIDER" => "memory",
                "CHUNK_MAX_CHARS" => "1200",
                "CHUNK_OVERLAP" => "-1",
                _ => null,
            }));
    }

    [Fact]
    public void Overlap_must_be_smaller_than_maximum()
    {
        Assert.Throws<ArgumentException>(() =>
            Settings.FromEnvironment(name => name switch
            {
                "LLM_PROVIDER" => "stub",
                "SEARCH_PROVIDER" => "memory",
                "CHUNK_MAX_CHARS" => "500",
                "CHUNK_OVERLAP" => "500",
                _ => null,
            }));
    }

    [Fact]
    public void Zero_maximum_chunk_size_is_rejected()
    {
        Assert.Throws<ArgumentException>(() =>
            Settings.FromEnvironment(name => name switch
            {
                "LLM_PROVIDER" => "stub",
                "SEARCH_PROVIDER" => "memory",
                "CHUNK_MAX_CHARS" => "0",
                "CHUNK_OVERLAP" => "0",
                _ => null,
            }));
    }
}
