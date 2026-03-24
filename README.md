# 🧹 Media Deduplicator

Find and remove duplicate media files (MP4, JPEG, PNG, etc.) by content hash — even when filenames are different.

## How It Works

Computes SHA-256 hash of each file's content, groups identical files, and lets you choose what to do with duplicates.

## Supported Formats

`.mp4` `.jpg` `.jpeg` `.png` `.mov` `.avi` `.mkv` `.heic` `.webp` `.gif` `.mp3` `.wav`

## Usage

```bash
# Dry run — just show duplicates (deletes nothing)
python3 dedup_media.py /path/to/folder

# Delete duplicates (keeps the oldest file)
python3 dedup_media.py /path/to/folder --delete

# Move duplicates to a trash folder instead of deleting
python3 dedup_media.py /path/to/folder --move-to /path/to/trash
```

## Options

| Flag | Description |
|------|-------------|
| `--delete` | Delete duplicate files |
| `--move-to DIR` | Move duplicates to a folder (safer than delete) |
| `--keep oldest` | Keep the oldest copy (default) |
| `--keep newest` | Keep the newest copy |
| `--keep shortest-name` | Keep the file with the shortest filename |

## Example Output

```
🔍 Scanning: /home/user/photos
  Found 1847 media files

🔐 Computing hashes...
  Hashing: 1847/1847 files...

📋 Found 23 duplicate groups (31 files to remove, 2.4 GB recoverable)

  ✅ Keep:   /photos/vacation/IMG_001.jpg
  ❌ Dupe:   /photos/backup/photo_2024_copy.jpg (4.2 MB)

💡 Dry run complete. Run with --delete or --move-to <dir> to remove 31 duplicates.
```

## Requirements

- Python 3.8+
- No external dependencies (stdlib only)

## License

MIT
