# whisper-transcribe

A small command-line tool that transcribes video and audio files to text using
[OpenAI's Whisper](https://github.com/openai/whisper), running locally on your machine.

Point it at one or more media files and it writes a transcript next to each one —
`.txt` by default, with `.md` (timestamped) and `.srt` (subtitles) also supported.

## Requirements

- [`uv`](https://docs.astral.sh/uv/) — manages Python and dependencies
- `ffmpeg` — used by Whisper to decode media (`brew install ffmpeg` on macOS)

Python itself is handled by uv; the project is pinned to Python 3.12 (PyTorch, a
Whisper dependency, does not yet ship wheels for newer Python releases).

## Setup

```bash
git clone https://github.com/koherenc3/whisper-transcribe.git
cd whisper-transcribe
uv sync           # creates the venv and installs dependencies
```

> The first transcription downloads the chosen Whisper model into `~/.cache/whisper`,
> so expect a one-time delay.

## Usage

```bash
# Basic — writes interview.txt next to the video
uv run whisper-transcribe interview.mp4

# Choose a larger, more accurate model
uv run whisper-transcribe interview.mp4 --model small

# Markdown with timestamps
uv run whisper-transcribe lecture.mov --format md

# Subtitles
uv run whisper-transcribe clip.mkv --format srt

# Multiple files at once, into a chosen directory
uv run whisper-transcribe *.mp4 --output-dir ./transcripts

# Specify language and a custom output path (single file only)
uv run whisper-transcribe talk.mp4 --language en --output talk-notes.txt
```

### Options

| Flag | Description |
| --- | --- |
| `-m, --model` | `tiny`, `base` (default), `small`, `medium`, `large`, `turbo` |
| `-f, --format` | `txt` (default), `md`, `srt` |
| `-o, --output` | Output file path (single input only) |
| `-d, --output-dir` | Directory to write transcripts into |
| `-l, --language` | Language code (e.g. `en`); default auto-detect |
| `--force` | Overwrite existing output files |
| `-q, --quiet` | Suppress progress output |

## How it works

Whisper accepts video directly — it uses `ffmpeg` under the hood to extract the audio,
so there's no need to convert files first.

## License

MIT — see [LICENSE](LICENSE).
