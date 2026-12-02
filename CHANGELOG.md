# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-02

### Added

- Python command line client with `download`, `search`, `info` and `doctor`
  commands.
- .NET 10 Windows console client with the same commands and a self-contained
  single-file publish profile.
- `doctor --install-ytdlp` to download the latest official yt-dlp binary.
- Search with selectable results (`--download 1,3-5` and `--all`).
- Quality limits, audio-only extraction, metadata embedding, download archives,
  cookies, proxies and rate limiting.
- README and didactic guides in English, Spanish and Asturian (Bable).
- Unit tests for the Python client and a functional smoke test covering both
  implementations.
- Bidirectional GitHub/GitLab mirror script with a local test.
- GitHub Actions CI and GitHub → GitLab mirror workflow.
- GitLab CI tests and a scheduled mirror pipeline.
- Release builder that produces source, Python and Windows ZIP files plus
  SHA-256 checksums.
