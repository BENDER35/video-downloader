using System.Text;

namespace VideoDownloader;

public static class Program
{
    public const string AppName = "video-downloader";
    public const string Version = "1.0.0";
    public const string DefaultFormat = "bv*+ba/b";
    public const string OutputTemplate = "%(title).200B [%(id)s].%(ext)s";
    public const string LegalNote =
        "Use this tool only for content you own or have permission to download. " +
        "Respect copyright and each site's terms of service.";

    public static int Main(string[] args)
    {
        Console.OutputEncoding = Encoding.UTF8;

        if (args.Length == 0)
        {
            PrintHelp();
            return 0;
        }

        var command = args[0];
        if (command is "-h" or "--help" or "help")
        {
            PrintHelp();
            return 0;
        }
        if (command is "-V" or "--version" or "version")
        {
            Console.WriteLine($"{AppName} {Version}");
            return 0;
        }

        var rest = args.Skip(1).ToArray();

        try
        {
            return command switch
            {
                "download" => Commands.Download(rest),
                "search" => Commands.Search(rest),
                "info" => Commands.Info(rest),
                "doctor" => Commands.Doctor(rest),
                _ => UnknownCommand(command),
            };
        }
        catch (HelpRequestedException)
        {
            PrintHelp();
            return 0;
        }
        catch (OptionException ex)
        {
            Console.Error.WriteLine($"error: {ex.Message}");
            return 2;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"error: {ex.Message}");
            return 1;
        }
    }

    private static int UnknownCommand(string command)
    {
        Console.Error.WriteLine($"error: unknown command '{command}'");
        Console.Error.WriteLine("Run 'VideoDownloader --help' for usage.");
        return 2;
    }

    private static void PrintHelp()
    {
        Console.WriteLine($"""
            {AppName} {Version}
            Search and download videos with a friendly yt-dlp wrapper.

            Usage:
              VideoDownloader <command> [options]

            Commands:
              download <url> [url...]   Download one or more videos or playlists
              search <query>            Search and optionally download results
              info <url>                Show metadata without downloading
              doctor                    Check dependencies and the output directory

            Common options:
              -o, --output <dir>        Output directory (default: downloads)
              -f, --format <selector>   yt-dlp format selector (default: {DefaultFormat})
              -q, --quality <height>    Maximum height: 720, 1080, or best
                  --audio-only          Extract audio as MP3
                  --playlist            Download the full playlist
                  --archive <file>      Download archive to skip known videos
                  --cookies <file>      Netscape cookies file
                  --proxy <url>         Proxy URL
                  --limit-rate <rate>   Speed limit, e.g. 2M
                  --dry-run             Simulate without writing media
                  --no-embed            Do not embed metadata
              -v, --verbose             Show the yt-dlp command
              -h, --help                Show this help

            Search options:
              -n, --limit <number>      Results to fetch (default 10, max 50)
                  --download <indices>  Download selected results, e.g. 1,3-5
                  --all                 Download all results
                  --json                Print raw JSON

            Doctor options:
                  --install-ytdlp       Download the latest yt-dlp into this folder

            Examples:
              VideoDownloader search "creative commons nature" -n 5
              VideoDownloader search "public domain film" --download 1
              VideoDownloader download "https://example.com/video" -q 1080 -o videos
              VideoDownloader download "URL" --audio-only
              VideoDownloader doctor --install-ytdlp

            {LegalNote}
            """);
    }
}
