#!/usr/bin/env python3
from __future__ import annotations

import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

import yaml

PUBLISH_TAG = "publish"


@dataclass(frozen=True)
class NoteInfo:
    source_path: Path
    rel_path: Path
    title: str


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


def _is_publishable(text: str) -> bool:
    fm, body = _load_frontmatter(text)
    tags = _tags_from_frontmatter(fm)
    if PUBLISH_TAG in tags:
        return True
    return _has_inline_publish_tag(body)


def _scan_notes(vault_dir: Path) -> List[NoteInfo]:
    notes: List[NoteInfo] = []
    for path in sorted(vault_dir.rglob("*.md")):
        if path.is_dir():
            continue
        rel = path.relative_to(vault_dir)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8", errors="ignore")
        if _is_publishable(text):
            notes.append(NoteInfo(source_path=path, rel_path=rel, title=path.stem))
    return notes


def _build_title_map(notes: Iterable[NoteInfo]) -> Dict[str, Path]:
    mapping: Dict[str, Path] = {}
    duplicates: Set[str] = set()
    for note in notes:
        key = note.title
        if key in mapping:
            duplicates.add(key)
        else:
            mapping[key] = note.rel_path
    for key in duplicates:
        mapping.pop(key, None)
    return mapping


def _rewrite_wikilinks(text: str, current_rel: Path, title_map: Dict[str, Path]) -> str:
    def repl(match: re.Match) -> str:
        inner = match.group(1)
        if "|" in inner:
            target, label = inner.split("|", 1)
        else:
            target, label = inner, inner
        target = target.strip()
        label = label.strip()
        # Ignore embeds and headings for now.
        if target.startswith("!") or "#" in target:
            return label
        rel = title_map.get(target)
        if not rel:
            return label
        # Compute relative link from current file to target.
        current_dir = current_rel.parent
        link_path = os.path.relpath(rel, start=current_dir)
        link_path = link_path.replace(os.sep, "/")
        if not link_path.endswith(".md"):
            link_path += ".md"
        return f"[{label}]({link_path})"

    return re.sub(r"\[\[([^\]]+)\]\]", repl, text)


def _copy_and_rewrite(notes: List[NoteInfo], vault_dir: Path, docs_dir: Path) -> None:
    if docs_dir.exists():
        shutil.rmtree(docs_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)

    title_map = _build_title_map(notes)

    for note in notes:
        out_path = docs_dir / note.rel_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = note.source_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = note.source_path.read_text(encoding="utf-8", errors="ignore")
        rewritten = _rewrite_wikilinks(text, note.rel_path, title_map)
        out_path.write_text(rewritten, encoding="utf-8")


def main() -> int:
    vault_dir = Path(os.getenv("VAULT_DIR", "vault")).resolve()
    docs_dir = Path(os.getenv("DOCS_DIR", "docs")).resolve()

    if not vault_dir.exists():
        print(f"Vault directory not found: {vault_dir}")
        return 1

    notes = _scan_notes(vault_dir)
    _copy_and_rewrite(notes, vault_dir, docs_dir)

    print(f"Published {len(notes)} notes to {docs_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
