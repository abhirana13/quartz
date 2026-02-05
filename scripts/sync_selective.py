#!/usr/bin/env python3
"""
Sync Selective Script
Copies ONLY files with #publish tags from a Source Vault to the Target Vault.
Destructively cleans the Target Vault of files that do not match the criteria.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Optional, Set, Tuple

import yaml

PUBLISH_TAG = "publish"

# --- Helper Functions (Ported from publish_notes.py for standalone usage) ---

def _load_frontmatter(text: str) -> Tuple[Optional[dict], str]:
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    # find closing line
    closing = text.find("\n", end + 4)
    if closing == -1:
        closing = len(text)
    fm_text = text[4:end]
    rest = text[closing + 1 :]
    try:
        data = yaml.safe_load(fm_text) or {}
    except yaml.YAMLError:
        data = {}
    return data, rest


def _tags_from_frontmatter(fm: Optional[dict]) -> Set[str]:
    if not fm or "tags" not in fm:
        return set()
    tags = fm.get("tags")
    found: Set[str] = set()
    if isinstance(tags, str):
        found.add(tags)
    elif isinstance(tags, list):
        for item in tags:
            if isinstance(item, str):
                found.add(item)
    return {t.lower() for t in found}


def _strip_code(text: str) -> str:
    # Remove fenced code blocks and inline code to avoid false tag matches.
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    return text


def _has_inline_publish_tag(body: str) -> bool:
    cleaned = _strip_code(body)
    return re.search(r"(?<!\w)#publish(?!\w)", cleaned, re.IGNORECASE) is not None


def _is_publishable(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return False
            
    fm, body = _load_frontmatter(text)
    tags = _tags_from_frontmatter(fm)
    if PUBLISH_TAG in tags:
        return True
    return _has_inline_publish_tag(body)

# --- Sync Logic ---

def sync_selective(source_dir: Path, target_dir: Path, dry_run: bool = False) -> None:
    if not source_dir.exists():
        print(f"Error: Source directory {source_dir} does not exist.")
        sys.exit(1)

    print(f"Scanning source: {source_dir}")
    print(f"Target: {target_dir}")

    # 1. Identify valid source files
    valid_files: Set[Path] = set()
    
    for path in sorted(source_dir.rglob("*.md")):
        if path.is_file() and _is_publishable(path):
            valid_files.add(path)

    print(f"Found {len(valid_files)} publishable notes.")

    # 2. Sync valid files to target
    copied_count = 0
    for src_path in valid_files:
        rel_path = src_path.relative_to(source_dir)
        dest_path = target_dir / rel_path
        
        # Check if update is needed (size or mtime) - basic check
        # For simplicity, we just overwrite if content differs or if missing
        should_copy = False
        if not dest_path.exists():
            should_copy = True
        else:
            # Quick content check if size/mtime check isn't enough?
            # Let's just read bytes to be sure for text files, or rely on mtime
            # For robustness, let's just copy. It's fast for text files.
            should_copy = True
        
        if should_copy:
            if not dry_run:
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_path, dest_path)
            copied_count += 1
            
    print(f"Synced {copied_count} files.")

    # 3. Clean up target (remove files not in valid_files)
    # We scan target for ALL files, and if they aren't in valid_files (mapped to dest), delete them.
    removed_count = 0
    
    if target_dir.exists():
        # Get set of valid relative paths
        valid_rels = {p.relative_to(source_dir) for p in valid_files}
        
        for path in sorted(target_dir.rglob("*")):
            if path.is_file():
                # Check if this file is permitted
                try:
                    rel = path.relative_to(target_dir)
                    if rel not in valid_rels:
                        # Also keep .gitkeep if it exists
                        if path.name == ".gitkeep":
                            continue
                            
                        # If it's not a known valid file, delete it
                        if not dry_run:
                            path.unlink()
                        removed_count += 1
                except ValueError:
                    continue
        
        # Cleanup empty directories
        for path in sorted(target_dir.rglob("*"), reverse=True):
            if path.is_dir():
                if not any(path.iterdir()):
                    if not dry_run:
                        path.rmdir()

    print(f"Removed {removed_count} stale remote files.")


def main():
    parser = argparse.ArgumentParser(description="Selectively sync Obsidian vault.")
    parser.add_argument("source", help="Source vault directory")
    parser.add_argument("target", help="Target directory (repo vault/)")
    parser.add_argument("--dry-run", action="store_true", help="Don't make changes")
    
    args = parser.parse_args()
    
    source = Path(args.source).resolve()
    target = Path(args.target).resolve()
    
    sync_selective(source, target, args.dry_run)

if __name__ == "__main__":
    main()
