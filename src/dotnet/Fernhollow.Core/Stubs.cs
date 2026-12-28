// Stubs: deterministic, no network. They match the Python stubs in src/fernhollow/models.py
// word for word, so the .NET and Python apps give the same answers on the golden set.
// They test the plumbing and the evaluation harness; they are NOT a measure of answer quality.
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.Extensions.AI;

namespace Fernhollow.Core;

public static partial class Text
{
    public const string NoAnswer =
        "I don't know. The Fernhollow documents I can search do not cover that question.";

    private static readonly HashSet<string> Stop =
    [
        "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from", "how",
        "i", "if", "in", "is", "it", "of", "on", "or", "our", "should", "the", "to", "we", "what",
        "when", "where", "which", "who", "why", "with", "you", "your",
    ];

    [GeneratedRegex("[a-z0-9]+")]
    private static partial Regex Word();

    public static List<string> Tokenize(string text) =>
        Word().Matches(text.ToLowerInvariant())
            .Select(m => m.Value)
            .Where(w => !Stop.Contains(w) && w.Length > 1)
            .ToList();
}

/// <summary>Bag-of-words hashing embedder. Similar words give similar vectors; no meaning.</summary>
public sealed class HashEmbeddingGenerator(int dimensions = 256) : IEmbeddingGenerator<string, Embedding<float>>
{
    public int Dimensions { get; } = dimensions;

    public float[] Vector(string text)
    {
        var vec = new double[Dimensions];
        foreach (var word in Text.Tokenize(text))
        {
            // MD5 is used as a fast, stable hash here, not for security.
            var digest = MD5.HashData(Encoding.UTF8.GetBytes(word));
            var index = (int)(BitConverter.ToUInt32(digest, 0) % (uint)Dimensions);
            vec[index] += digest[4] % 2 == 0 ? 1.0 : -1.0;
        }
        var norm = Math.Sqrt(vec.Sum(v => v * v));
        if (norm == 0)
        {
            norm = 1.0;
        }
        return vec.Select(v => (float)(v / norm)).ToArray();
    }

    public Task<GeneratedEmbeddings<Embedding<float>>> GenerateAsync(
        IEnumerable<string> values,
        EmbeddingGenerationOptions? options = null,
        CancellationToken cancellationToken = default) =>
        Task.FromResult(new GeneratedEmbeddings<Embedding<float>>(
            values.Select(v => new Embedding<float>(Vector(v)))));

    public object? GetService(Type serviceType, object? serviceKey = null) =>
        serviceKey is null && serviceType.IsInstanceOfType(this) ? this : null;

    public void Dispose()
    {
    }
}

/// <summary>
/// Extractive "model": answers with the source sentences that best match the question.
/// It follows the same contract as the real system prompt: cite sources as [n], and say
/// it does not know when the sources do not cover the question.
/// </summary>
public sealed partial class StubChatClient : IChatClient
{
    public const string ModelName = "stub-extractive";

    [GeneratedRegex(@"\[([0-9]+)\][^\n]*\n(.*?)(?=\n\[[0-9]+\]|\z)", RegexOptions.Singleline)]
    private static partial Regex SourceBlock();

    [GeneratedRegex(@"(?<=[.!?])\s+")]
    private static partial Regex SentenceBreak();

    public static string Answer(string user)
    {
        // Same as Python's str.rpartition("\n\nQuestion:").
        const string marker = "\n\nQuestion:";
        var at = user.LastIndexOf(marker, StringComparison.Ordinal);
        var sources = at >= 0 ? user[..at] : "";
        var question = at >= 0 ? user[(at + marker.Length)..] : user;
        var questionWords = Text.Tokenize(question).ToHashSet();
        var best = new List<(int Overlap, int Number, string Sentence)>();
        foreach (Match block in SourceBlock().Matches(sources))
        {
            var number = int.Parse(block.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture);
            foreach (var sentence in SentenceBreak().Split(block.Groups[2].Value.Trim()))
            {
                var overlap = Text.Tokenize(sentence).ToHashSet().Count(questionWords.Contains);
                if (overlap > 0)
                {
                    best.Add((overlap, number, sentence.Trim()));
                }
            }
        }
        if (best.Count == 0)
        {
            return Text.NoAnswer;
        }
        // OrderByDescending is a stable sort, like Python's list.sort.
        return string.Join(" ", best.OrderByDescending(b => b.Overlap).Take(2).Select(b => $"{b.Sentence} [{b.Number}]"));
    }

    public Task<ChatResponse> GetResponseAsync(
        IEnumerable<ChatMessage> messages,
        ChatOptions? options = null,
        CancellationToken cancellationToken = default)
    {
        var user = messages.Last().Text;
        var answer = Answer(user);
        var reply = answer;
        if (options?.ResponseFormat is not null
            && options.ResponseFormat != ChatResponseFormat.Text)
        {
            var citations = Regex.Matches(answer, @"\[(\d+)\]")
                .Select(match => int.Parse(match.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture))
                .Distinct()
                .OrderBy(number => number)
                .ToArray();
            var status = Text.NoAnswer.Equals(answer, StringComparison.OrdinalIgnoreCase)
                ? "not_in_sources"
                : "answered";
            reply = JsonSerializer.Serialize(new
            {
                status,
                answer = status == "not_in_sources" ? Text.NoAnswer : answer,
                steps = Array.Empty<string>(),
                safety_warnings = Array.Empty<string>(),
                citations = status == "not_in_sources" ? Array.Empty<int>() : citations,
            });
        }
        var response = new ChatResponse(new ChatMessage(ChatRole.Assistant, reply)) { ModelId = ModelName };
        return Task.FromResult(response);
    }

    public async IAsyncEnumerable<ChatResponseUpdate> GetStreamingResponseAsync(
        IEnumerable<ChatMessage> messages,
        ChatOptions? options = null,
        [EnumeratorCancellation] CancellationToken cancellationToken = default)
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
