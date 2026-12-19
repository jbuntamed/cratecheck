"""Library summaries and portable report formats."""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from typing import Iterable

from .parser import Track


def _norm(value: str) -> str:
    return " ".join(value.casefold().split())


def build_report(tracks: Iterable[Track], check_files: bool = False) -> dict[str, object]:
    items = list(tracks)
    missing_fields = {
        field: sum(not getattr(track, field) for track in items)
        for field in ("title", "artist", "album", "genre", "label", "key")
    }
    bpms = [track.bpm for track in items if track.bpm is not None]
    keys = Counter(track.key for track in items if track.key)
    grouped: dict[tuple[str, str], list[int]] = defaultdict(list)
    for index, track in enumerate(items):
        if track.artist.strip() and track.title.strip():
            grouped[(_norm(track.artist), _norm(track.title))].append(index)
    duplicates = [
        {"artist": items[indexes[0]].artist, "title": items[indexes[0]].title, "count": len(indexes), "track_indexes": indexes}
        for indexes in grouped.values()
        if len(indexes) > 1
    ]
    missing_files = [
        {"track_index": index, "artist": track.artist, "title": track.title, "path": track.path}
        for index, track in enumerate(items)
        if track.path and not Path(track.path).is_file()
    ] if check_files else []
    return {
        "track_count": len(items),
        "metadata_missing": missing_fields,
        "bpm": {
            "tagged_count": len(bpms),
            "minimum": min(bpms) if bpms else None,
            "maximum": max(bpms) if bpms else None,
        },
        "keys": dict(sorted(keys.items())),
        "duplicate_artist_title_groups": sorted(duplicates, key=lambda item: (str(item["artist"]).casefold(), str(item["title"]).casefold())),
        "missing_files": missing_files,
        "tracks": [track.as_dict() for track in items],
    }


def write_json(report: dict[str, object], destination: str | Path) -> None:
    Path(destination).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(tracks: Iterable[Track], destination: str | Path) -> None:
    fields = ("title", "artist", "album", "genre", "label", "key", "bpm", "path")
    with Path(destination).open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(track.as_dict() for track in tracks)


def render_text(report: dict[str, object], limit: int = 10) -> str:
    bpm = report["bpm"]
    assert isinstance(bpm, dict)
    lines = [
        "cratecheck — Traktor library report",
        f"Tracks: {report['track_count']}",
        f"Tracks with BPM: {bpm['tagged_count']}",
        f"BPM range: {bpm['minimum'] if bpm['minimum'] is not None else 'n/a'}–{bpm['maximum'] if bpm['maximum'] is not None else 'n/a'}",
        "Missing metadata:",
    ]
    missing = report["metadata_missing"]
    assert isinstance(missing, dict)
    lines.extend(f"  {field}: {count}" for field, count in missing.items())
    keys = report["keys"]
    assert isinstance(keys, dict)
    key_summary = ", ".join(f"{key}: {count}" for key, count in keys.items()) or "none tagged"
    lines.append(f"Keys: {key_summary}")
    duplicates = report["duplicate_artist_title_groups"]
    assert isinstance(duplicates, list)
    lines.append(f"Likely duplicate artist/title groups: {len(duplicates)}")
    for item in duplicates[:limit]:
        lines.append(f"  {item['artist']} — {item['title']} ({item['count']} entries)")
    missing_files = report["missing_files"]
    assert isinstance(missing_files, list)
    if missing_files:
        lines.append(f"Recorded paths not found: {len(missing_files)}")
        for item in missing_files[:limit]:
            lines.append(f"  {item['artist']} — {item['title']}: {item['path']}")
    if len(duplicates) > limit or len(missing_files) > limit:
        lines.append(f"Examples limited to {limit}; use JSON for the complete report.")
    return "\n".join(lines)
