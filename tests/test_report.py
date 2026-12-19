from pathlib import Path
import tempfile
import unittest

from cratecheck.parser import Track
from cratecheck.report import build_report, render_text, write_csv, write_json


class ReportTests(unittest.TestCase):
    def test_summary_counts_missing_metadata_and_duplicate_tags(self):
        tracks = [
            Track(title="Night Drive", artist="DJ Example", bpm=124, key="8A"),
            Track(title=" night  drive ", artist="dj example", bpm=126, key="8A"),
            Track(title="", artist="", bpm=None),
        ]
        report = build_report(tracks)
        self.assertEqual(report["track_count"], 3)
        self.assertEqual(report["metadata_missing"]["title"], 1)
        self.assertEqual(report["bpm"]["minimum"], 124)
        self.assertEqual(report["bpm"]["maximum"], 126)
        self.assertEqual(report["duplicate_artist_title_groups"][0]["count"], 2)
        self.assertIn("Likely duplicate artist/title groups: 1", render_text(report))

    def test_json_and_csv_exports(self):
        tracks = [Track(title="Test", artist="Artist")]
        report = build_report(tracks)
        with tempfile.TemporaryDirectory() as temporary:
            json_file = Path(temporary) / "report.json"
            csv_file = Path(temporary) / "tracks.csv"
            write_json(report, json_file)
            write_csv(tracks, csv_file)
            self.assertIn('"track_count": 1', json_file.read_text(encoding="utf-8"))
            self.assertIn("title,artist,album", csv_file.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
