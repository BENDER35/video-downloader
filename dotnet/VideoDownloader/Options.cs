using System.Globalization;

namespace VideoDownloader;

/// <summary>Raised for invalid command line usage.</summary>
public sealed class OptionException : Exception
{
    public OptionException(string message) : base(message) { }
}

/// <summary>Raised when the user asks for help from a subcommand.</summary>
public sealed class HelpRequestedException : Exception { }

/// <summary>Options shared by the download, search, info and doctor commands.</summary>
public sealed class Options
{
    public string OutputDir { get; set; } = "downloads";
    public string Format { get; set; } = "bv*+ba/b";
    public int? Quality { get; set; }
    public bool AudioOnly { get; set; }
    public bool Playlist { get; set; }
    public bool DryRun { get; set; }
    public bool Verbose { get; set; }
    public bool NoEmbed { get; set; }
    public string? Archive { get; set; }
    public string? Cookies { get; set; }
    public string? Proxy { get; set; }
    public string? LimitRate { get; set; }

    // Search specific
    public int Limit { get; set; } = 10;
    public string? DownloadSelection { get; set; }
    public bool DownloadAll { get; set; }
    public bool Json { get; set; }

    // Doctor specific
    public bool InstallYtDlp { get; set; }

    public List<string> Positionals { get; } = new();

    public static Options Parse(IReadOnlyList<string> args)
    {
        var o = new Options();
        for (var i = 0; i < args.Count; i++)
        {
            var arg = args[i];

            string Next()
            {
                if (i + 1 >= args.Count)
                {
                    throw new OptionException($"option {arg} requires a value");
                }
                return args[++i];
            }

            switch (arg)
            {
                case "-o":
                case "--output":
                    o.OutputDir = Next();
                    break;
                case "-f":
                case "--format":
                    o.Format = Next();
                    break;
                case "-q":
                case "--quality":
                    o.Quality = ParseQuality(Next());
                    break;
                case "--audio-only":
                    o.AudioOnly = true;
                    break;
                case "--playlist":
                    o.Playlist = true;
                    break;
                case "--archive":
                    o.Archive = Next();
                    break;
                case "--cookies":
                    o.Cookies = Next();
                    break;
                case "--proxy":
                    o.Proxy = Next();
                    break;
                case "--limit-rate":
                    o.LimitRate = Next();
                    break;
                case "--dry-run":
                    o.DryRun = true;
                    break;
                case "--no-embed":
                    o.NoEmbed = true;
                    break;
                case "-v":
                case "--verbose":
                    o.Verbose = true;
                    break;
                case "-n":
                case "--limit":
                    o.Limit = ParseInt(Next(), arg);
                    break;
                case "--download":
                    o.DownloadSelection = Next();
                    break;
                case "--all":
                    o.DownloadAll = true;
                    break;
                case "--json":
                    o.Json = true;
                    break;
                case "--install-ytdlp":
                    o.InstallYtDlp = true;
                    break;
                case "-h":
                case "--help":
                    throw new HelpRequestedException();
                default:
                    if (arg.StartsWith('-'))
                    {
                        throw new OptionException($"unknown option: {arg}");
                    }
                    o.Positionals.Add(arg);
                    break;
            }
        }

        return o;
    }

    private static int? ParseQuality(string value)
    {
        var raw = value.Trim().ToLowerInvariant().TrimEnd('p');
        if (raw is "" or "best" or "max" or "source")
        {
            return null;
        }

        if (!int.TryParse(raw, NumberStyles.Integer, CultureInfo.InvariantCulture, out var height) ||
            height is < 144 or > 4320)
        {
            throw new OptionException(
                $"invalid quality '{value}': use a number such as 720 or 1080, or 'best'");
        }

        return height;
    }

    private static int ParseInt(string value, string option)
    {
        if (!int.TryParse(value, NumberStyles.Integer, CultureInfo.InvariantCulture, out var number))
        {
            throw new OptionException($"option {option} expects a number, got '{value}'");
        }
        return number;
    }
}
