"""whisper-transcribe — transcribe video/audio files to text using OpenAI's Whisper.

A small command-line tool. Point it at one or more media files and it writes a
transcript next to each one (``.txt`` by default; ``.md`` and ``.srt`` also
supported). Whisper runs locally; ffmpeg must be installed for media decoding.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MODELS = ["tiny", "base", "small", "medium", "large", "turbo"]
FORMATS = ["txt", "md", "srt"]


def _format_timestamp(seconds: float) -> str:
    """Format a number of seconds as ``HH:MM:SS,mmm`` (SRT style)."""
    millis = round(seconds * 1000.0)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1_000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _render_txt(result: dict) -> str:
    return result["text"].strip() + "\n"


def _render_md(result: dict, source_name: str) -> str:
    lines = [f"# Transcript: {source_name}", ""]
    segments = result.get("segments") or []
    if segments:
        for seg in segments:
            start = _format_timestamp(seg["start"]).replace(",", ".")
            text = seg["text"].strip()
            lines.append(f"**[{start}]** {text}")
            lines.append("")
    else:
        lines.append(result["text"].strip())
        lines.append("")
    return "\n".join(lines)


def _render_srt(result: dict) -> str:
    blocks = []
    for i, seg in enumerate(result.get("segments") or [], start=1):
        start = _format_timestamp(seg["start"])
        end = _format_timestamp(seg["end"])
        text = seg["text"].strip()
        blocks.append(f"{i}\n{start} --> {end}\n{text}\n")
    return "\n".join(blocks)


def _render(result: dict, fmt: str, source_name: str) -> str:
    if fmt == "txt":
        return _render_txt(result)
    if fmt == "md":
        return _render_md(result, source_name)
    if fmt == "srt":
        return _render_srt(result)
    raise ValueError(f"unknown format: {fmt}")


def _output_path(source: Path, fmt: str, out_arg: str | None, out_dir: str | None) -> Path:
    if out_arg:
        return Path(out_arg).expanduser()
    target_dir = Path(out_dir).expanduser() if out_dir else source.parent
    return target_dir / f"{source.stem}.{fmt}"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="whisper-transcribe",
        description="Transcribe video/audio files to text using OpenAI's Whisper.",
    )
    parser.add_argument("inputs", nargs="+", metavar="FILE", help="Video/audio file(s) to transcribe.")
    parser.add_argument(
        "-m", "--model", default="base", choices=MODELS,
        help="Whisper model size (default: base). Larger = more accurate but slower.",
    )
    parser.add_argument(
        "-f", "--format", default="txt", choices=FORMATS, dest="fmt",
        help="Output format (default: txt).",
    )
    parser.add_argument(
        "-o", "--output", default=None,
        help="Output file path. Only valid with a single input file. "
             "Defaults to the source filename with the format's extension.",
    )
    parser.add_argument(
        "-d", "--output-dir", default=None,
        help="Directory to write transcripts into (default: alongside each source file).",
    )
    parser.add_argument(
        "-l", "--language", default=None,
        help="Language code (e.g. 'en'). Default: auto-detect.",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Overwrite output files if they already exist.",
    )
    parser.add_argument(
        "-q", "--quiet", action="store_true",
        help="Suppress Whisper's progress output.",
    )
    args = parser.parse_args(argv)
    if args.output and len(args.inputs) > 1:
        parser.error("--output can only be used with a single input file.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    sources = [Path(p).expanduser() for p in args.inputs]
    missing = [str(p) for p in sources if not p.is_file()]
    if missing:
        print("error: file(s) not found:\n  " + "\n  ".join(missing), file=sys.stderr)
        return 1

    # Imported here so --help stays fast and works without the heavy deps installed.
    try:
        import whisper
    except ImportError:
        print("error: the 'openai-whisper' package is not installed. Run: uv add openai-whisper",
              file=sys.stderr)
        return 1

    print(f"Loading Whisper model '{args.model}' (first run downloads it)...", file=sys.stderr)
    model = whisper.load_model(args.model)

    exit_code = 0
    for source in sources:
        out_path = _output_path(source, args.fmt, args.output, args.output_dir)
        if out_path.exists() and not args.force:
            print(f"skip: {out_path} already exists (use --force to overwrite)", file=sys.stderr)
            exit_code = 1
            continue

        print(f"Transcribing {source.name} ...", file=sys.stderr)
        try:
            result = model.transcribe(
                str(source),
                language=args.language,
                verbose=False if args.quiet else None,
            )
        except Exception as exc:  # noqa: BLE001 - surface any decode/runtime error cleanly
            print(f"error: failed to transcribe {source.name}: {exc}", file=sys.stderr)
            exit_code = 1
            continue

        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(_render(result, args.fmt, source.name), encoding="utf-8")
        print(f"wrote {out_path}", file=sys.stderr)

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
