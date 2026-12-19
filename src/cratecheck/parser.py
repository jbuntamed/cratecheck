"""Read track metadata from a Traktor collection.nml file."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class Track:
    title: str = ""
    artist: str = ""
    album: str = ""
    genre: str = ""
    label: str = ""
    key: str = ""
    bpm: float | None = None
    path: str = ""

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def _track_path(location: ET.Element | None) -> str:
    if location is None:
        return ""
    directory = location.get("DIR", "")
    filename = location.get("FILE", "")
    # Traktor stores absolute paths with a `/:` prefix in NML files.
    if directory.startswith("/:"):
        directory = "/" + directory[2:]
    if not directory:
        return filename
    if not filename:
        return directory
    return str(Path(directory) / filename)


def _parse_bpm(entry: ET.Element) -> float | None:
    tempo = entry.find("TEMPO")
    value = tempo.get("BPM") if tempo is not None else None
    if value is None:
        return None
    try:
        bpm = float(value)
    except ValueError:
        return None
    return bpm if bpm > 0 else None


def parse_collection(path: str | Path) -> list[Track]:
    """Parse collection entries from a Traktor NML file.

    Raises ``ET.ParseError`` for malformed XML and ``OSError`` for file errors.
    Other NML sections, such as playlists, are ignored.
    """
    root = ET.parse(path).getroot()
    tracks: list[Track] = []
    for entry in root.findall(".//COLLECTION/ENTRY"):
        location = entry.find("LOCATION")
        tracks.append(
            Track(
                title=entry.get("TITLE", "").strip(),
                artist=entry.get("ARTIST", "").strip(),
                album=entry.get("ALBUM", "").strip(),
                genre=entry.get("GENRE", "").strip(),
                label=entry.get("LABEL", "").strip(),
                key=entry.get("KEY", "").strip(),
                bpm=_parse_bpm(entry),
                path=_track_path(location),
            )
        )
    return tracks
