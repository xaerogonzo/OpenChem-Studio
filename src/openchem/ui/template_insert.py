"""Insert a catalog template through the editor's one molblock path."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import load_shipped, molblock_for
from openchem.domain.structure_template import TemplateCategory, TemplateError, TemplateEntry


def entry_by_id(
    entry_id: str,
    categories: Sequence[TemplateCategory],
) -> TemplateEntry | None:
    for category in categories:
        for entry in category.entries:
            if entry.id == entry_id:
                return entry
    return None


def insert_template_by_id(
    editor,
    engine: ChemistryEngine,
    entry_id: str,
    callback: Callable[[str | None], None],
    categories: Sequence[TemplateCategory] | None = None,
) -> None:
    """Resolve ``entry_id``, build its molblock, and call ``insert_template_molblock``."""
    catalog = tuple(categories) if categories is not None else load_shipped(engine)
    entry = entry_by_id(entry_id, catalog)
    if entry is None:
        callback(f"No template {entry_id}")
        return
    try:
        molblock = molblock_for(entry, engine)
    except TemplateError as exc:
        callback(str(exc))
        return
    editor.insert_template_molblock(molblock, callback)
