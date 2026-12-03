"""Pinned shipped-category IDs for the Qt template toolbar.

Pins are UI preferences, not chemistry content. They live beside the user
template library and never in shipped JSON.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from openchem.domain.structure_template import (
    MY_TEMPLATES_ID,
    SHIPPED_CATEGORY_GROUPS,
    USER_ID_PREFIX,
)
from openchem.domain.structure_template_store import LIBRARY_DIRNAME
from openchem.paths import data_root

PIN_FILENAME = "pinned_categories.json"
PIN_VERSION = 1


def shipped_category_ids() -> frozenset[str]:
    ids: set[str] = set()
    for _title, group in SHIPPED_CATEGORY_GROUPS:
        ids.update(group)
    return frozenset(ids)


def pin_path(root: Path | None = None) -> Path:
    return (root if root is not None else data_root()) / LIBRARY_DIRNAME / PIN_FILENAME


class PinnedCategoryStore:
    """Ordered list of shipped category IDs. Missing file means no pins."""

    def __init__(self, root: Path | None = None, *, allowed: frozenset[str] | None = None) -> None:
        self._root = root
        self._allowed = allowed if allowed is not None else shipped_category_ids()
        self._ids: list[str] = []
        self.load()

    @property
    def path(self) -> Path:
        return pin_path(self._root)

    def ids(self) -> tuple[str, ...]:
        return tuple(self._ids)

    def is_pinned(self, category_id: str) -> bool:
        return category_id in self._ids

    def can_pin(self, category_id: str | None) -> bool:
        if not category_id:
            return False
        if category_id.startswith(USER_ID_PREFIX) or category_id == MY_TEMPLATES_ID:
            return False
        return category_id in self._allowed

    def load(self) -> None:
        path = self.path
        self._ids = []
        if not path.is_file():
            return
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        if not isinstance(raw, dict):
            return
        listed = raw.get("ids")
        if not isinstance(listed, list):
            return
        seen: set[str] = set()
        kept: list[str] = []
        for item in listed:
            if not isinstance(item, str) or item in seen or item not in self._allowed:
                continue
            seen.add(item)
            kept.append(item)
        self._ids = kept

    def pin(self, category_id: str) -> bool:
        """Add a shipped category. Already-pinned is a no-op. Unknown IDs are refused."""
        if not self.can_pin(category_id):
            return False
        if category_id in self._ids:
            return True
        self._ids.append(category_id)
        self.save()
        return True

    def unpin(self, category_id: str) -> None:
        if category_id not in self._ids:
            return
        self._ids = [item for item in self._ids if item != category_id]
        self.save()

    def save(self) -> None:
        path = self.path
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": PIN_VERSION, "ids": list(self._ids)}
        text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        fd, tmp = tempfile.mkstemp(prefix="pinned.", suffix=".json", dir=str(path.parent))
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
