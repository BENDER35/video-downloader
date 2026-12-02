using System.Globalization;
using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace VideoDownloader;

public sealed record SearchEntry(
    int Index,
    string Title,
    string? Uploader,
    double? Duration,
    string Url);

/// <summary>Implementation of the command line subcommands.</summary>
public static class Commands
{
    public static int Download(IReadOnlyList<string> args)
    {
        var options = Options.Parse(args);
        if (options.Positionals.Count == 0)
        {
            Console.Error.WriteLine("error: at least one URL is required");
            return 2;
        }
        return DownloadUrls(options, options.Positionals);
    }

    private static int DownloadUrls(Options options, IEnumerable<string> urls)
    {
        var executable = RequireYtDlp();
        Directory.CreateDirectory(options.OutputDir);
        var ytDlpArgs = BuildDownloadArgs(options, urls);

        if (options.Verbose)
        {
            Console.Error.WriteLine("+ " + executable + " " + string.Join(' ', ytDlpArgs.Select(Quote)));
        }

        return YtDlp.Run(executable, ytDlpArgs, capture: false).ExitCode;
    }

    public static int Search(IReadOnlyList<string> args)
    {
        var options = Options.Parse(args);
        if (options.Positionals.Count == 0)
        {
            Console.Error.WriteLine("error: a search query is required");
            return 2;
        }

        var query = string.Join(' ', options.Positionals);
        var limit = Math.Clamp(options.Limit, 1, 50);
        var executable = RequireYtDlp();
        var result = YtDlp.Run(
            executable,
            new[] { "--flat-playlist", "--no-warnings", "-J", $"ytsearch{limit}:{query}" },
            capture: true);

        if (result.ExitCode != 0)
        {
            Console.Error.WriteLine((string.IsNullOrWhiteSpace(result.StdErr) ? result.StdOut : result.StdErr).Trim());
            return 1;
        }

        List<SearchEntry> entries;
        try
        {
            entries = ParseSearchEntries(result.StdOut);
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"error: could not parse search results: {ex.Message}");
            return 1;
        }

        if (entries.Count == 0)
        {
            Console.Error.WriteLine("No results found.");
            return 3;
        }

        if (options.Json)
        {
            Console.WriteLine(result.StdOut);
        }
        else
        {
            PrintSearchTable(query, entries);
        }

        var selected = new List<SearchEntry>();
        if (options.DownloadAll)
        {
            selected.AddRange(entries);
        }
        else if (!string.IsNullOrWhiteSpace(options.DownloadSelection))
        {
            List<int> indices;
            try
            {
                indices = ParseIndices(options.DownloadSelection);
            }
            catch (OptionException ex)
            {
                Console.Error.WriteLine($"error: {ex.Message}");
                return 2;
            }

            foreach (var index in indices)
            {
                if (index < 1 || index > entries.Count)
                {
                    Console.Error.WriteLine($"error: index {index} is out of range 1..{entries.Count}");
                    return 2;
                }
                selected.Add(entries[index - 1]);
            }
        }

        if (selected.Count == 0)
        {
            if (!options.Json)
            {
                Console.WriteLine("Nothing selected. Use --download 1,3 or --all to download results.");
            }
            return 0;
        }

        return DownloadUrls(options, selected.Select(entry => entry.Url));
    }

    public static int Info(IReadOnlyList<string> args)
    {
        var options = Options.Parse(args);
        if (options.Positionals.Count != 1)
        {
            Console.Error.WriteLine("error: exactly one URL is required");
            return 2;
        }

        var executable = RequireYtDlp();
        var result = YtDlp.Run(
            executable,
            new[] { "--no-playlist", "--no-warnings", "-J", options.Positionals[0] },
            capture: true);

        if (result.ExitCode != 0)
        {
            Console.Error.WriteLine((string.IsNullOrWhiteSpace(result.StdErr) ? result.StdOut : result.StdErr).Trim());
            return result.ExitCode;
        }

        if (options.Json)
        {
            Console.WriteLine(result.StdOut);
            return 0;
        }

        using var document = JsonDocument.Parse(result.StdOut);
        var root = document.RootElement;
        PrintField("Title", GetString(root, "title"));
        PrintField("ID", GetString(root, "id"));
        PrintField("Uploader", GetString(root, "uploader") ?? GetString(root, "channel"));
        PrintField("Duration", HumanDuration(GetDuration(root)));
        PrintField("Extractor", GetString(root, "extractor"));
        PrintField("Webpage", GetString(root, "webpage_url"));
        PrintField("Description", Shorten(GetString(root, "description") ?? string.Empty, 300));
        return 0;
    }

    public static int Doctor(IReadOnlyList<string> args)
    {
        var options = Options.Parse(args);

        if (options.InstallYtDlp)
        {
            Console.WriteLine("Downloading the latest official yt-dlp...");
            try
            {
                var installed = YtDlp.InstallAsync().GetAwaiter().GetResult();
                Console.WriteLine($"Installed: {installed}");
            }
            catch (Exception ex)
            {
                Console.Error.WriteLine($"error: could not install yt-dlp: {ex.Message}");
                return 1;
            }
        }

        var executable = YtDlp.Find();
        Console.WriteLine($"{Program.AppName} {Program.Version}");
        Console.WriteLine($"OS:      {RuntimeInformation.OSDescription} ({RuntimeInformation.OSArchitecture})");
        Console.WriteLine(
            $"yt-dlp:  {(executable is null ? "not found" : $"{executable} ({YtDlp.Version(executable)})")}");
        var ffmpeg = YtDlp.FindOnPath("ffmpeg") ?? YtDlp.FindOnPath("ffmpeg.exe");
        Console.WriteLine($"ffmpeg:  {ffmpeg ?? "not found (optional, needed for merging/audio)"}");
        Console.WriteLine($"Output:  {Path.GetFullPath(options.OutputDir)}");

        try
        {
            var output = Path.GetFullPath(options.OutputDir);
            Directory.CreateDirectory(output);
            var probe = Path.Combine(output, ".write-test");
            File.WriteAllText(probe, "ok");
            File.Delete(probe);
            Console.WriteLine("Output directory: writable");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Output directory: NOT writable ({ex.Message})");
            return 2;
        }

        return executable is null ? 2 : 0;
    }

    // ------------------------------------------------------------------
    // Helpers
    // ------------------------------------------------------------------
    private static string RequireYtDlp()
    {
        return YtDlp.Find() ?? throw new OptionException(
            "yt-dlp was not found. Run 'VideoDownloader doctor --install-ytdlp' " +
            "or install it from https://github.com/yt-dlp/yt-dlp");
    }

    private static List<string> BuildDownloadArgs(Options options, IEnumerable<string> urls)
    {
        var args = new List<string>
        {
            "--newline",
            "--continue",
            "--no-overwrites",
            "-P", options.OutputDir,
            "-o", Program.OutputTemplate,
        };

        if (options.AudioOnly)
        {
            args.AddRange(new[] { "-x", "--audio-format", "mp3", "--audio-quality", "0" });
        }
        else
        {
            args.AddRange(new[] { "-f", options.Format });
            if (options.Quality is int quality)
            {
                args.AddRange(new[] { "-S", $"res:{quality}" });
            }
            if (!options.NoEmbed)
            {
                args.Add("--embed-metadata");
            }
        }

        args.Add(options.Playlist ? "--yes-playlist" : "--no-playlist");

        if (!string.IsNullOrWhiteSpace(options.Archive))
        {
            args.AddRange(new[] { "--download-archive", options.Archive });
        }
        if (!string.IsNullOrWhiteSpace(options.Cookies))
        {
            args.AddRange(new[] { "--cookies", options.Cookies });
        }
        if (!string.IsNullOrWhiteSpace(options.Proxy))
        {
            args.AddRange(new[] { "--proxy", options.Proxy });
        }
        if (!string.IsNullOrWhiteSpace(options.LimitRate))
        {
            args.AddRange(new[] { "--limit-rate", options.LimitRate });
        }
        if (options.DryRun)
        {
            args.Add("--simulate");
        }

        args.AddRange(urls);
        return args;
    }

    private static List<SearchEntry> ParseSearchEntries(string json)
    {
        using var document = JsonDocument.Parse(json);
        var root = document.RootElement;
        var entries = new List<SearchEntry>();

        if (!root.TryGetProperty("entries", out var array) || array.ValueKind != JsonValueKind.Array)
        {
            return entries;
        }

        foreach (var element in array.EnumerateArray())
        {
            var url = GetString(element, "webpage_url") ?? GetString(element, "url");
            if (string.IsNullOrWhiteSpace(url))
            {
                continue;
            }

            if (!url.StartsWith("http", StringComparison.OrdinalIgnoreCase))
            {
                url = "https://www.youtube.com/watch?v=" + url;
            }

            entries.Add(new SearchEntry(
                entries.Count + 1,
                GetString(element, "title") ?? "(untitled)",
                GetString(element, "uploader") ?? GetString(element, "channel"),
                GetDuration(element),
                url));
        }

        return entries;
    }

    public static List<int> ParseIndices(string value)
    {
        var result = new List<int>();
        foreach (var rawChunk in value.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            if (rawChunk.Contains('-'))
            {
                var parts = rawChunk.Split('-', 2);
                if (!int.TryParse(parts[0], out var start) ||
                    !int.TryParse(parts[1], out var end) ||
                    start < 1 || end < start)
                {
                    throw new OptionException($"invalid range: {rawChunk}");
                }
                for (var i = start; i <= end; i++)
                {
                    result.Add(i);
                }
            }
            else
            {
                if (!int.TryParse(rawChunk, out var index) || index < 1)
                {
                    throw new OptionException($"invalid index: {rawChunk}");
                }
                result.Add(index);
            }
        }

        if (result.Count == 0)
        {
            throw new OptionException("no indices given");
        }
        return result.Distinct().OrderBy(index => index).ToList();
    }

    private static void PrintSearchTable(string query, IReadOnlyList<SearchEntry> entries)
    {
        Console.WriteLine($"Results for: {query}\n");
        Console.WriteLine($"{"#",3}  {"Title",-58} {"Duration",8}  Uploader");
        Console.WriteLine(new string('-', 100));

        foreach (var entry in entries)
        {
            var title = Shorten(entry.Title, 58);
            var duration = HumanDuration(entry.Duration);
            var uploader = Shorten(entry.Uploader ?? string.Empty, 28);
            Console.WriteLine($"{entry.Index,3}  {title,-58} {duration,8}  {uploader}");
        }
        Console.WriteLine();
    }

    private static void PrintField(string label, string? value)
    {
        if (!string.IsNullOrWhiteSpace(value))
        {
            Console.WriteLine($"{label,10}: {value}");
        }
    }

    private static string? GetString(JsonElement element, string name)
    {
        return element.TryGetProperty(name, out var value) && value.ValueKind == JsonValueKind.String
            ? value.GetString()
            : null;
    }

    private static double? GetDuration(JsonElement element)
    {
        return element.TryGetProperty("duration", out var value) &&
               value.ValueKind == JsonValueKind.Number &&
               value.TryGetDouble(out var seconds)
            ? seconds
            : null;
    }

    private static string HumanDuration(double? seconds)
    {
        if (seconds is null or <= 0)
        {
            return "?";
        }

        var total = (int)Math.Round(seconds.Value);
        var hours = total / 3600;
        var minutes = total % 3600 / 60;
        var secs = total % 60;
        return hours > 0
            ? string.Create(CultureInfo.InvariantCulture, $"{hours}:{minutes:00}:{secs:00}")
            : string.Create(CultureInfo.InvariantCulture, $"{minutes}:{secs:00}");
    }

    private static string Shorten(string text, int width)
    {
        var clean = Regex.Replace(text, @"\s+", " ").Trim();
        return clean.Length <= width ? clean : clean[..Math.Max(0, width - 1)] + "…";
    }

    private static string Quote(string value) => value.Contains(' ') ? $"\"{value}\"" : value;
}
