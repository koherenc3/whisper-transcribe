# CLAUDE.md

## Project
`whisper-transcribe` — a small command-line tool that transcribes video (and audio)
files to text using OpenAI's Whisper. Outputs a `.txt` transcript next to the source
file by default; `md` and `srt` formats also supported. macOS/local use only.

## Environment & tooling
- **Package/Python manager: `uv`.** Do NOT use bare `pip`, `python3`, or `venv` commands.
  - Run code with `uv run python ...` or `uv run whisper-transcribe ...`.
  - Add deps with `uv add <pkg>` (never edit dependencies in pyproject.toml by hand
    without running `uv lock`/`uv sync` after).
  - Sync the env with `uv sync`.
- **Python is pinned to 3.12** via `.python-version` because PyTorch (a Whisper
  dependency) has no wheels for the system's Python 3.14. Do not bump this without
  confirming torch wheels exist for the new version.
- **`ffmpeg` is a required system dependency** (installed via Homebrew, not uv).
  Whisper shells out to it to decode media. If transcription fails with a file-read
  error, check `ffmpeg` is on PATH first.

## Layout
- `transcribe.py` — single-module CLI (argparse). Entry point `whisper-transcribe`
  is defined in `pyproject.toml` under `[project.scripts]`.
- `pyproject.toml` — project metadata, deps, and script entry point.
- `.venv/` — uv-managed virtualenv (gitignored).

## Conventions
- Keep it a single-file CLI; do not introduce a package/framework unless asked.
- Default model is `base` (good speed/quality tradeoff). Models download to
  `~/.cache/whisper` on first use — expect a delay the first run.
- Whisper transcribes audio AND video (ffmpeg extracts the audio), so accept video
  files directly; don't pre-extract audio.
- Output: default to `.txt` written next to the source file. Never overwrite an
  existing output file without `--force`.
- Keep dependencies minimal: `openai-whisper` only (it pulls torch transitively).

## Commands
- Run: `uv run whisper-transcribe path/to/video.mp4`
- Dev run from source: `uv run python transcribe.py path/to/video.mp4`
- Add a dependency: `uv add <pkg>`

## Out of scope (unless asked)
- No GUI, no web server, no real-time/streaming transcription.
- No cloud APIs — this runs Whisper locally.
