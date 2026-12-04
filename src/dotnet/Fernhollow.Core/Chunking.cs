// Split Markdown documents into chunks for retrieval. Same rules as src/fernhollow/chunking.py:
// 1. Split on Markdown headings, so a chunk never mixes two sections.
// 2. If a section is too long, split it on paragraphs, and keep a small overlap.
using System.Text.RegularExpressions;

namespace Fernhollow.Core;

public sealed record Document(string DocId, string Title, string Source, string Text);

public sealed record Chunk(string Id, string DocId, string Title, string Source, string Section, string Text);

public static partial class Chunking
{
    [GeneratedRegex(@"^(#{1,6})\s+(.+?)\s*$", RegexOptions.Multiline)]
    private static partial Regex Heading();

    [GeneratedRegex(@"[^a-z0-9]+")]
    private static partial Regex NotSlug();

    [GeneratedRegex(@"\n\s*\n")]
    private static partial Regex BlankLine();

    public static string Slug(string value) => NotSlug().Replace(value.ToLowerInvariant(), "-").Trim('-');

    /// <summary>Read text the way Python's read_text does: \r\n and \r become \n.</summary>
    public static string ReadText(string path) =>
        File.ReadAllText(path, System.Text.Encoding.UTF8).Replace("\r\n", "\n").Replace('\r', '\n');

    public static Document LoadMarkdown(string path, string? root = null)
    {
        var text = ReadText(path);
        var match = Heading().Match(text);
        var stem = Path.GetFileNameWithoutExtension(path);
        var title = match.Success ? match.Groups[2].Value : stem;
        var source = root is null
            ? Path.GetFileName(path)
            : Path.GetRelativePath(root, path).Replace('\\', '/');
        return new Document(Slug(stem), title, source, text);
    }

    public static IReadOnlyList<Document> LoadFolder(string folder)
    {
        if (!Directory.Exists(folder))
        {
            throw new DirectoryNotFoundException($"Data folder not found: {Path.GetFullPath(folder)}");
        }
        return Directory.GetFiles(folder, "*.md", SearchOption.AllDirectories)
            .OrderBy(p => Path.GetRelativePath(folder, p).Replace('\\', '/'), StringComparer.Ordinal)
            .Select(p => LoadMarkdown(p, folder))
            .ToList();
    }

    internal static List<(string Section, string Body)> Sections(string text)
    {
        var matches = Heading().Matches(text);
        if (matches.Count == 0)
        {
            return [("", text.Trim())];
        }
        var sections = new List<(string, string)>();
        var preamble = text[..matches[0].Index].Trim();
        if (preamble.Length > 0)
        {
            sections.Add(("", preamble));
        }
        for (var i = 0; i < matches.Count; i++)
        {
            var start = matches[i].Index + matches[i].Length;
            var end = i + 1 < matches.Count ? matches[i + 1].Index : text.Length;
            var body = text[start..end].Trim();
            if (body.Length > 0)
            {
                sections.Add((matches[i].Groups[2].Value, body));
            }
        }
        return sections;
    }

    internal static List<string> SplitLong(string body, int maxChars, int overlap)
    {
        var paragraphs = BlankLine().Split(body).Select(p => p.Trim()).Where(p => p.Length > 0);
        var pieces = new List<string>();
        var current = "";
        foreach (var paragraph in paragraphs)
        {
            if (current.Length > 0 && current.Length + paragraph.Length + 2 > maxChars)
            {
                pieces.Add(current);
                var tail = overlap > 0 ? current[Math.Max(0, current.Length - overlap)..] : "";
                current = tail.Length > 0 ? $"{tail}\n\n{paragraph}" : paragraph;
            }
            else
            {
                current = current.Length > 0 ? $"{current}\n\n{paragraph}" : paragraph;
            }
        }
        if (current.Length > 0)
        {
            pieces.Add(current);
        }
        return pieces;
    }

    public static IReadOnlyList<Chunk> ChunkDocument(Document doc, int maxChars = 1200, int overlap = 150)
    {
        var chunks = new List<Chunk>();
        foreach (var (section, body) in Sections(doc.Text))
        {
            foreach (var piece in SplitLong(body, maxChars, overlap))
            {
                var text = section.Length > 0 ? $"{section}\n{piece}" : piece;
                chunks.Add(new Chunk($"{doc.DocId}-{chunks.Count:000}", doc.DocId, doc.Title, doc.Source, section, text));
            }
        }
        return chunks;
    }
}
