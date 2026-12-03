"""User fragment templates: a versioned sidecar next to library.json.

Complete molecules stay in library.json at LIBRARY_VERSION 1. Fragments are
never written there. Older builds keep reading My Templates.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from openchem.domain.structure_template import (
    FRAGMENTS_VERSION,
    MY_FRAGMENTS_ID,
    MY_FRAGMENTS_TITLE,
    TemplateCategory,
    TemplateEntry,
    TemplateError,
    TemplateKind,
    TemplateOrigin,
    parse_kind,
)
from openchem.domain.structure_template_store import LIBRARY_DIRNAME
from openchem.paths import data_root

FRAGMENTS_FILENAME = "fragments.json"


def fragments_path(root: Path | None = None) -> Path:
    return (root if root is not None else data_root()) / LIBRARY_DIRNAME / FRAGMENTS_FILENAME


class FragmentStore:
    """One-dummy fragment entries. Missing file means none."""

    def __init__(self, root: Path | None = None) -> None:
        self._root = root
        self._entries: list[TemplateEntry] = []
        self.load()

    @property
    def path(self) -> Path:
        return fragments_path(self._root)

    def category(self) -> TemplateCategory:
        return TemplateCategory(
            id=MY_FRAGMENTS_ID,
            title=MY_FRAGMENTS_TITLE,
            origin=TemplateOrigin.USER,
            description="One-dummy fragments attached at a selected atom.",
            entries=tuple(self._entries),
        )

    def entries(self) -> tuple[TemplateEntry, ...]:
        return tuple(self._entries)

    def load(self) -> None:
        path = self.path
        self._entries = []
        if not path.is_file():
            return
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise TemplateError(f"the fragment library could not be read: {exc}") from exc
        if not isinstance(raw, dict):
            raise TemplateError("the fragment library is not an object")
        version = raw.get("version")
        if version != FRAGMENTS_VERSION:
            raise TemplateError(
                f"the fragment library is version {version!r}, not {FRAGMENTS_VERSION}"
            )
        listed = raw.get("entries")
        if not isinstance(listed, list):
            raise TemplateError("the fragment library has no entries list")
        seen: set[str] = set()
        kept: list[TemplateEntry] = []
        for item in listed:
            entry = _entry_from_json(item)
            if entry.id in seen:
                raise TemplateError(f"duplicate fragment id {entry.id!r}")
            seen.add(entry.id)
            kept.append(entry)
        self._entries = kept

    def save(self) -> None:
        path = self.path
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": FRAGMENTS_VERSION,
            "entries": [_entry_to_json(entry) for entry in self._entries],
        }
        text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        fd, tmp = tempfile.mkstemp(prefix="fragments.", suffix=".json", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp, path)
        except Exception:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    def add_entry(self, entry: TemplateEntry) -> None:
        if entry.kind is not TemplateKind.FRAGMENT:
            raise TemplateError("only fragment templates can be stored here")
        if entry.category_id != MY_FRAGMENTS_ID:
            raise TemplateError("fragments belong in the Fragments category")
        if not entry.molblock or not entry.molblock.strip():
            raise TemplateError("a fragment needs a molblock")
        if any(existing.id == entry.id for existing in self._entries):
            raise TemplateError(f"duplicate fragment id {entry.id!r}")
        self._entries.append(entry)
        self.save()

    def remove_entry(self, entry_id: str) -> None:
        kept = [entry for entry in self._entries if entry.id != entry_id]
        if len(kept) == len(self._entries):
            raise TemplateError(f"no fragment {entry_id!r}")
        self._entries = kept
        self.save()


def _entry_from_json(raw: object) -> TemplateEntry:
    if not isinstance(raw, dict):
        raise TemplateError("a fragment is not an object")
    kind = parse_kind(raw.get("kind"))
    if kind is not TemplateKind.FRAGMENT:
        raise TemplateError(f"{raw.get('id')}: the fragment store holds only fragments")
    molblock = raw.get("molblock")
    if not isinstance(molblock, str) or not molblock.strip():
        raise TemplateError("a fragment needs a molblock")
    return TemplateEntry(
        id=str(raw.get("id") or ""),
        name=str(raw.get("name") or ""),
        category_id=MY_FRAGMENTS_ID,
        molblock=molblock,
        description=raw.get("description") if isinstance(raw.get("description"), str) else "",
        tags=tuple(raw.get("tags") or ()) if isinstance(raw.get("tags"), list) else (),
        source=raw.get("source") if isinstance(raw.get("source"), str) else "",
        kind=TemplateKind.FRAGMENT,
    )


def _entry_to_json(entry: TemplateEntry) -> dict:
    payload: dict = {
        "id": entry.id,
        "name": entry.name,
        "kind": TemplateKind.FRAGMENT.value,
        "molblock": entry.molblock,
    }
    if entry.description:
        payload["description"] = entry.description
    if entry.tags:
        payload["tags"] = list(entry.tags)
    if entry.source:
        payload["source"] = entry.source
    return payload
