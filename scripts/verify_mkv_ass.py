"""Check a bilingual ASS track (dialogue plus optional Note style) against an MKV."""
import argparse
from bisect import bisect_left
import json
import re
import subprocess
import sys
from itertools import zip_longest
from pathlib import Path

TIMESTAMP = re.compile(r"(\d+):([0-5]\d):([0-5]\d)\.(\d{2})")
OVERRIDE = re.compile(r"\{[^}]*\}")


def centiseconds(stamp):
    match = TIMESTAMP.fullmatch(stamp.strip())
    if match is None:
        raise ValueError(f"Invalid ASS timestamp: {stamp!r}")
    hours, minutes, seconds, fraction = map(int, match.groups())
    return ((hours * 60 + minutes) * 60 + seconds) * 100 + fraction


OVERLAY_STYLES = {"note", "title"}   # translator notes and song-title cards: own timeline


def events(data):
    """Yield (start, end, style, text) in file order."""
    for line in data.splitlines():
        if line.startswith("Dialogue:"):
            fields = line.split(",", 9)
            if len(fields) != 10:
                raise ValueError("Malformed ASS dialogue")
            yield centiseconds(fields[1]), centiseconds(fields[2]), fields[3].strip(), fields[9]


def verify(expected, actual):
    """Compare the reviewed ASS with the track extracted from the MKV.

    Matroska stores subtitle packets in start-time order, so a Note event that overlaps
    dialogue may come back in a different position: both sides are compared after a
    stable sort by time. Dialogue, Note and Title each form their own timeline."""
    errors = []
    previous_end = {}
    if not expected:
        errors.append("Reviewed ASS has no events")
    expected = sorted(expected)            # (start, end, style, text): total order, ties included
    actual = sorted(actual)
    for index, (reference, embedded) in enumerate(zip_longest(expected, actual), 1):
        if reference is None or embedded is None:
            errors.append(f"Cue {index}: event missing from one track")
            continue
        start, end, style, text = reference
        lane = style.lower() if style.lower() in OVERLAY_STYLES else "dialogue"
        lines = re.split(r"\\[Nn]", OVERRIDE.sub("", text))
        if lane == "dialogue" and sum(bool(line.strip()) for line in lines) < 2:
            errors.append(f"Cue {index}: expected at least two non-empty lines")
        if not previous_end.get(lane, 0) <= start < end:
            errors.append(f"Cue {index}: invalid sequence or overlapping time ({lane})")
        previous_end[lane] = end
        if reference != embedded:
            errors.append(f"Cue {index}: embedded time, style or text differs")
    return errors



def verify_interleave(mkv, subtitle_index, max_gap):
    stream_metadata = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=index,codec_type",
        "-of", "json", str(mkv),
    ])
    streams = json.loads(stream_metadata)["streams"]
    subtitle = [s["index"] for s in streams if s["codec_type"] == "subtitle"][subtitle_index]
    media = next(s["index"] for kind in ("audio", "video")
                 for s in streams if s["codec_type"] == kind)
    references, captions = [], []
    with subprocess.Popen([
        "ffprobe", "-v", "error", "-show_entries", "packet=stream_index,pts_time,pos",
        "-of", "compact=p=0", str(mkv),
    ], stdout=subprocess.PIPE, text=True) as probe:
        for line in probe.stdout:
            packet = dict(field.split("=", 1) for field in line.strip().split("|") if "=" in field)
            stream = packet.get("stream_index")
            if stream not in (str(subtitle), str(media)):
                continue
            target = captions if stream == str(subtitle) else references
            try:
                target.append((int(packet["pos"]), float(packet["pts_time"])))
            except (KeyError, ValueError):
                if target is captions:
                    raise ValueError("Subtitle packet has no usable byte offset or PTS") from None
        if probe.wait():
            raise RuntimeError("Could not finish scanning MKV packet positions")
    if not captions or not references:
        raise ValueError("No physical subtitle packets or no audio/video reference packets")
    references.sort()
    positions = [offset for offset, _ in references]
    failures = []
    worst_gap = 0.0
    for offset, timestamp in captions:
        index = bisect_left(positions, offset)
        neighbors = references[max(0, index - 1):min(len(references), index + 1)]
        distance = min(abs(timestamp - time) for _, time in neighbors)
        worst_gap = max(worst_gap, distance)
        if distance > max_gap:
            failures.append({
                "subtitle_seconds": timestamp,
                "position_bytes": offset,
                "nearest_media_gap_seconds": round(distance, 3),
            })
    return {
        "subtitle_packets": len(captions),
        "first_position_bytes": captions[0][0],
        "last_position_bytes": captions[-1][0],
        "max_nearest_media_gap_seconds": round(worst_gap, 3),
        "limit_seconds": max_gap,
        "misplaced_packets": len(failures),
        "examples": failures[:8],
    }


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ass", type=Path)
    parser.add_argument("mkv", type=Path)
    parser.add_argument("--stream", type=int, default=0, help="Zero-based subtitle stream")
    parser.add_argument("--max-media-gap", type=float, default=5,
                        help="Maximum distance in seconds to physically adjacent media")
    args = parser.parse_args()
    if not 0 < args.max_media_gap < float("inf"):
        parser.error("--max-media-gap must be positive and finite")
    if args.stream < 0:
        parser.error("--stream must be non-negative")
    expected = list(events(args.ass.read_text(encoding="utf-8-sig")))
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(args.mkv),
        "-map", f"0:s:{args.stream}", "-c:s", "copy", "-f", "ass", "pipe:1",
    ])
    actual = list(events(raw.decode("utf-8-sig")))
    errors = verify(expected, actual)
    interleave = verify_interleave(args.mkv, args.stream, args.max_media_gap)
    if interleave["subtitle_packets"] != len(expected):
        errors.append("Physical subtitle packet count differs from reviewed event count")
    print(json.dumps({
        "reviewed_events": len(expected),
        "embedded_events": len(actual),
        "physical_interleave": interleave,
        "errors": errors,
    }, ensure_ascii=False))
    return int(bool(errors or interleave["misplaced_packets"]))


if __name__ == "__main__":
    raise SystemExit(main())
