# cratecheck

Read-only health checks for Traktor DJ libraries.

`cratecheck` reads a Traktor `collection.nml` and reports track counts, missing tags, BPM and key summaries, likely duplicate tags, and—when requested—audio files that cannot be found at their recorded paths. It never edits the collection or audio files.

## Why

Large DJ libraries collect inconsistent tags, duplicate entries, and stale file references over time. `cratecheck` gives DJs a quick inventory they can review before making changes in their DJ software.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Use

Install from a checkout (editable installation):

```sh
python3 -m pip install -e .
cratecheck /path/to/collection.nml
```

Or run without installing by setting the source path:

```sh
PYTHONPATH=src python3 -m cratecheck /path/to/collection.nml
```

The text report includes track totals, missing metadata counts, BPM range, key counts, and repeated artist/title pairs. To check whether the paths stored in the collection resolve on this computer:

```sh
python3 -m cratecheck /path/to/collection.nml --check-files
```

Export a machine-readable report:

```sh
python3 -m cratecheck /path/to/collection.nml --json report.json
```

Export one row per track as CSV:

```sh
python3 -m cratecheck /path/to/collection.nml --csv tracks.csv
```

Use `--limit 20` to cap the number of missing-file and duplicate examples printed in the text report. JSON and CSV outputs contain track metadata and paths from the collection file; review them before sharing.

## Privacy and safety

- The collection file is opened for reading only.
- `--check-files` checks local file existence; it does not open, hash, move, or modify audio files.
- Reports can include private folder paths and track metadata. Keep exported files private unless you have reviewed their contents.
- `cratecheck` does not upload library data or make network requests.

## Development

Run the test suite with the Python standard library from the repository root:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The tests use small synthetic NML fixtures and do not access a personal music library.

## Limitations

- The first version reads track entries and tags from NML XML. It does not edit playlists, relocate files, or write changes back to Traktor.
- File existence checks use the paths recorded in the collection. A library moved to another computer or drive may report many missing files even when the audio exists elsewhere.
- Duplicate detection compares normalized artist and title tags; it does not compare audio content.
- Key names are reported as stored. Different notation systems are not converted.

## License

MIT. See [LICENSE](LICENSE).
