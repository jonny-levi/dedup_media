#!/usr/bin/env python3
"""
Media Deduplicator — finds and removes duplicate MP4/JPEG files by content hash.
Files with different names but identical content are detected.

Usage:
    python3 dedup_media.py /path/to/folder              # Dry run (show duplicates)
    python3 dedup_media.py /path/to/folder --delete      # Actually delete duplicates
    python3 dedup_media.py /path/to/folder --move-to /path/to/trash  # Move dupes to folder
"""

import os
import sys
import hashlib
import argparse
import shutil
from collections import defaultdict
from pathlib import Path

MEDIA_EXTENSIONS = {'.mp4', '.jpg', '.jpeg', '.png', '.mov', '.avi', '.mkv', '.heic', '.webp', '.gif', '.mp3', '.wav'}

def file_hash(filepath, chunk_size=8192):
    """SHA-256 hash of file content."""
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()

def find_media_files(root_dir):
    """Recursively find all media files."""
    files = []
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            if Path(fname).suffix.lower() in MEDIA_EXTENSIONS:
                files.append(os.path.join(dirpath, fname))
    return files

def find_duplicates(files):
    """Group files by hash, return groups with >1 file."""
    hash_map = defaultdict(list)
    total = len(files)
    
    for i, fpath in enumerate(files, 1):
        try:
            h = file_hash(fpath)
            hash_map[h].append(fpath)
            if i % 100 == 0 or i == total:
                print(f"\r  Hashing: {i}/{total} files...", end='', flush=True)
        except (OSError, PermissionError) as e:
            print(f"\n  ⚠ Skipped: {fpath} ({e})")
    
    print()
    return {h: paths for h, paths in hash_map.items() if len(paths) > 1}

def human_size(nbytes):
    for unit in ('B', 'KB', 'MB', 'GB'):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} TB"

def main():
    parser = argparse.ArgumentParser(description='Find and remove duplicate media files')
    parser.add_argument('directory', help='Directory to scan')
    parser.add_argument('--delete', action='store_true', help='Delete duplicates (keeps oldest file)')
    parser.add_argument('--move-to', metavar='DIR', help='Move duplicates to this directory instead of deleting')
    parser.add_argument('--keep', choices=['oldest', 'newest', 'shortest-name'], default='oldest',
                        help='Which duplicate to keep (default: oldest)')
    args = parser.parse_args()

    root = os.path.abspath(args.directory)
    if not os.path.isdir(root):
        print(f"❌ Not a directory: {root}")
        sys.exit(1)

    print(f"🔍 Scanning: {root}")
    files = find_media_files(root)
    print(f"  Found {len(files)} media files\n")

    if not files:
        print("Nothing to check.")
        return

    print("🔐 Computing hashes...")
    duplicates = find_duplicates(files)

    if not duplicates:
        print("\n✅ No duplicates found!")
        return

    # Stats
    total_dupes = sum(len(paths) - 1 for paths in duplicates.values())
    total_saved = sum(
        sum(os.path.getsize(p) for p in sorted(paths, key=os.path.getmtime)[1:])
        for paths in duplicates.values()
    )

    print(f"\n📋 Found {len(duplicates)} duplicate groups ({total_dupes} files to remove, {human_size(total_saved)} recoverable)\n")

    # Process each group
    removed = 0
    for h, paths in duplicates.items():
        # Sort to pick which to keep
        if args.keep == 'oldest':
            paths.sort(key=os.path.getmtime)
        elif args.keep == 'newest':
            paths.sort(key=os.path.getmtime, reverse=True)
        elif args.keep == 'shortest-name':
            paths.sort(key=lambda p: len(os.path.basename(p)))

        keep = paths[0]
        dupes = paths[1:]

        print(f"  ✅ Keep:   {keep}")
        for d in dupes:
            size = human_size(os.path.getsize(d))
            if args.delete:
                os.remove(d)
                print(f"  🗑  Deleted: {d} ({size})")
                removed += 1
            elif args.move_to:
                os.makedirs(args.move_to, exist_ok=True)
                dest = os.path.join(args.move_to, os.path.basename(d))
                # Handle name collision in trash
                if os.path.exists(dest):
                    base, ext = os.path.splitext(dest)
                    dest = f"{base}_{h[:8]}{ext}"
                shutil.move(d, dest)
                print(f"  📦 Moved:   {d} → {dest} ({size})")
                removed += 1
            else:
                print(f"  ❌ Dupe:   {d} ({size})")
        print()

    if not args.delete and not args.move_to:
        print(f"💡 Dry run complete. Run with --delete or --move-to <dir> to remove {total_dupes} duplicates.")
    else:
        print(f"✅ Done! Removed {removed} duplicates, freed {human_size(total_saved)}.")

if __name__ == '__main__':
    main()
