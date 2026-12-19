from pathlib import Path
import tempfile
import unittest

from cratecheck.parser import parse_collection


FIXTURE = '''<?xml version="1.0" encoding="UTF-8"?>
<NML><COLLECTION ENTRIES="2">
  <ENTRY TITLE="Night Drive" ARTIST="DJ Example" ALBUM="After Hours" GENRE="House" LABEL="Open Label" KEY="8A">
    <LOCATION DIR="/:Music/House" FILE="night-drive.mp3" />
    <TEMPO BPM="124.5" />
  </ENTRY>
  <ENTRY TITLE="Untitled" ARTIST="" KEY="">
    <LOCATION DIR="/Music/Other" FILE="track.wav" />
    <TEMPO BPM="bad" />
  </ENTRY>
</COLLECTION></NML>'''


class ParseCollectionTests(unittest.TestCase):
    def test_reads_entries_tags_tempo_and_traktor_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / "collection.nml"
            file.write_text(FIXTURE, encoding="utf-8")
            tracks = parse_collection(file)

        self.assertEqual(len(tracks), 2)
        self.assertEqual(tracks[0].title, "Night Drive")
        self.assertEqual(tracks[0].artist, "DJ Example")
        self.assertEqual(tracks[0].path, "/Music/House/night-drive.mp3")
        self.assertEqual(tracks[0].bpm, 124.5)
        self.assertIsNone(tracks[1].bpm)
        self.assertEqual(tracks[1].path, "/Music/Other/track.wav")

    def test_empty_collection_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / "collection.nml"
            file.write_text("<NML><COLLECTION ENTRIES=\"0\" /></NML>", encoding="utf-8")
            self.assertEqual(parse_collection(file), [])


if __name__ == "__main__":
    unittest.main()
