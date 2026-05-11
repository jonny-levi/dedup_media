# Media Deduplicator

## Overview

Media Deduplicator is a safe command-line utility for finding duplicate media files by content hash. It scans a directory recursively, groups files with identical SHA-256 hashes, and can either report duplicates, delete them, or move them to a review folder.

## Features

- Recursive scan for common image, video, and audio formats.
- SHA-256 content hashing, so duplicates are detected even when filenames differ.
- Dry-run mode by default.
- Optional duplicate removal with `--delete`.
- Optional safer cleanup by moving duplicates with `--move-to`.
- Keep policy selection: oldest, newest, or shortest filename.
- Human-readable size and reclaimable-space summary.

## Architecture / Structure

```text
dedup_media.py   CLI scanner and duplicate cleanup tool
README.md        Project documentation
.gitignore       Git ignore rules
```

Key functions:

- `find_media_files()` walks the target directory and selects supported media extensions.
- `file_hash()` computes a SHA-256 hash for each file.
- `find_duplicates()` groups identical files by hash.
- `main()` handles CLI arguments, reporting, and optional cleanup.

## Prerequisites

- Python 3.8+.
- Read access to the directory being scanned.
- Write/delete permissions only if using `--delete` or `--move-to`.

No external Python packages are required.

## Getting Started

Dry-run scan:

```bash
python3 dedup_media.py /path/to/media
```

Move duplicates to a review folder:

```bash
python3 dedup_media.py /path/to/media --move-to /path/to/duplicate-review
```

Delete duplicates after reviewing dry-run output:

```bash
python3 dedup_media.py /path/to/media --delete
```

Choose which copy to keep:

```bash
python3 dedup_media.py /path/to/media --keep newest
python3 dedup_media.py /path/to/media --keep shortest-name
```

## Configuration

The supported media extensions are defined in `MEDIA_EXTENSIONS` inside `dedup_media.py`:

```python
{'.mp4', '.jpg', '.jpeg', '.png', '.mov', '.avi', '.mkv', '.heic', '.webp', '.gif', '.mp3', '.wav'}
```

Edit that set if you need additional file types.

## Deployment / Operations

This is a standalone local utility. A recommended cleanup workflow is:

1. Run a dry scan and review duplicate groups.
2. Re-run with `--move-to` rather than deleting immediately.
3. Confirm media still opens correctly from the kept paths.
4. Empty the review/trash folder manually when satisfied.

## Security Notes

- Default mode is non-destructive.
- `--delete` permanently removes files with `os.remove`; prefer `--move-to` when possible.
- Hashing reads file contents. Run only on directories you are allowed to inspect.
- Large media libraries can take time; avoid interrupting cleanup commands mid-run.

## Author

Jonny Levi — [jonny-levi](https://github.com/jonny-levi)
