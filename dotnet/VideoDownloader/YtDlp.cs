using System.Diagnostics;
using System.Text;

namespace VideoDownloader;

public sealed record RunResult(int ExitCode, string StdOut, string StdErr);

/// <summary>Locates and runs the yt-dlp executable.</summary>
public static class YtDlp
{
    /// <summary>
    /// Find yt-dlp using, in order: the YTDLP_PATH environment variable, the
    /// executable next to this app, and the PATH.
    /// </summary>
    public static string? Find()
    {
        var fromEnvironment = Environment.GetEnvironmentVariable("YTDLP_PATH");
        if (!string.IsNullOrWhiteSpace(fromEnvironment) && File.Exists(fromEnvironment))
        {
            return fromEnvironment;
        }

        foreach (var name in new[] { "yt-dlp.exe", "yt-dlp" })
        {
            var local = Path.Combine(AppContext.BaseDirectory, name);
            if (File.Exists(local))
            {
                return local;
            }
        }

        foreach (var name in new[] { "yt-dlp.exe", "yt-dlp" })
        {
            var onPath = FindOnPath(name);
            if (onPath is not null)
            {
                return onPath;
            }
        }

        return null;
    }

    public static string? FindOnPath(string fileName)
    {
        var path = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;
        foreach (var directory in path.Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
        {
            try
            {
                var candidate = Path.Combine(directory.Trim('"'), fileName);
                if (File.Exists(candidate))
                {
                    return candidate;
                }
            }
            catch
            {
                // Ignore malformed PATH entries.
            }
        }

        return null;
    }

    public static string Version(string executable)
    {
        try
        {
            var result = Run(executable, new[] { "--version" }, capture: true);
            return result.StdOut.Trim() is { Length: > 0 } version ? version : "unknown";
        }
        catch
        {
            return "unknown";
        }
    }

    public static RunResult Run(string executable, IEnumerable<string> args, bool capture)
    {
        var startInfo = new ProcessStartInfo(executable)
        {
            UseShellExecute = false,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8,
            CreateNoWindow = true,
        };
        foreach (var arg in args)
        {
            startInfo.ArgumentList.Add(arg);
        }

        using var process = new Process { StartInfo = startInfo };
        var stdout = new StringBuilder();
        var stderr = new StringBuilder();

        process.OutputDataReceived += (_, e) =>
        {
            if (e.Data is null) return;
            if (capture) stdout.AppendLine(e.Data);
            else Console.Out.WriteLine(e.Data);
        };
        process.ErrorDataReceived += (_, e) =>
        {
            if (e.Data is null) return;
            if (capture) stderr.AppendLine(e.Data);
            else Console.Error.WriteLine(e.Data);
        };

        try
        {
            process.Start();
        }
        catch (Exception ex)
        {
            return new RunResult(127, string.Empty, ex.Message);
        }

        process.BeginOutputReadLine();
        process.BeginErrorReadLine();
        process.WaitForExit();
        return new RunResult(process.ExitCode, stdout.ToString(), stderr.ToString());
    }

    /// <summary>
    /// Download the latest official yt-dlp binary into the application folder.
    /// Returns the path to the downloaded executable.
    /// </summary>
    public static async Task<string> InstallAsync()
    {
        var isWindows = OperatingSystem.IsWindows();
        var asset = isWindows ? "yt-dlp.exe" : "yt-dlp";
        var target = Path.Combine(AppContext.BaseDirectory, asset);

        using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(5) };
        http.DefaultRequestHeaders.UserAgent.ParseAdd("video-downloader/1.0");
        var bytes = await http.GetByteArrayAsync(
            $"https://github.com/yt-dlp/yt-dlp/releases/latest/download/{asset}");
        await File.WriteAllBytesAsync(target, bytes);

        if (!isWindows)
        {
            File.SetUnixFileMode(
                target,
                UnixFileMode.UserRead | UnixFileMode.UserWrite | UnixFileMode.UserExecute |
                UnixFileMode.GroupRead | UnixFileMode.GroupExecute |
                UnixFileMode.OtherRead | UnixFileMode.OtherExecute);
        }

        return target;
    }
}
