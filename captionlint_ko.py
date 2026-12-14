"""Local subtitle checks for mixed Korean and English captions."""

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

import pysubs2
from wcwidth import wcswidth


def video_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path.resolve())],
        capture_output=True, check=False, timeout=30,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "ffprobe failed")
    return math.ceil(float(result.stdout) * 1000)


def inspect_cues(cues, columns, max_lines, duration=None):
    issues = []
    latest_end = 0
    previous_start = -1
    for number, cue in enumerate(cues, 1):
        def report(rule, message):
            issues.append(dict(cue=number, start_ms=cue.start, rule=rule, message=message))

        if cue.start < 0 or cue.end <= cue.start:
            report("timing", "Invalid start or end time")
        if cue.start < previous_start:
            report("order", "Starts before the previous cue")
        elif cue.start < latest_end:
            report("overlap", f"Earlier caption remains until {latest_end} ms")
        if duration is not None and cue.end > duration:
            report("past-end", f"Ends {cue.end - duration} ms after the video")
        previous_start = cue.start
        latest_end = max(latest_end, cue.end)

        lines = cue.plaintext.strip().splitlines()
        if not lines:
            report("empty", "No visible text")
        if len(lines) > max_lines:
            report("lines", f"{len(lines)} lines (limit {max_lines})")
        for index, line in enumerate(lines, 1):
            width = wcswidth(line.expandtabs(4))
            if width < 0:
                report("control", f"Control character on line {index}")
            elif width > columns:
                report("width", f"Line {index} uses {width} columns (limit {columns})")
    return issues


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subtitles", type=Path, help="UTF-8 SRT or WebVTT")
    parser.add_argument("--video", type=Path, help="Compare with media length using ffprobe")
    parser.add_argument("--columns", type=positive, default=36)
    parser.add_argument("--max-lines", type=positive, default=2)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        fmt = args.subtitles.suffix.lower().lstrip(".")
        if fmt not in ("srt", "vtt"):
            raise ValueError("Expected .srt or .vtt")
        cues = pysubs2.load(str(args.subtitles), encoding="utf-8-sig", format_=fmt)
        if not cues:
            raise ValueError("No readable cues")
        duration = video_duration(args.video) if args.video else None
        issues = inspect_cues(cues, args.columns, args.max_lines, duration)
    except (OSError, ValueError, OverflowError, subprocess.TimeoutExpired, pysubs2.exceptions.Pysubs2Error) as exc:
        print(f"captionlint-ko: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(dict(cues=len(cues), issues=issues)))
    else:
        for item in issues:
            print("#{cue} at {start_ms} ms [{rule}] {message}".format(**item))
        print(f"{len(cues)} cues, {len(issues)} issues")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())

