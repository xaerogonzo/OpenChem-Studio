"""Shipped fragment catalogs: one kind per file, designated category, fuse-valid."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import _load_shipped_file, molblock_for
from openchem.domain.structure_template import (
    SHIPPED_FRAGMENT_CATEGORY_IDS,
    TemplateError,
    TemplateKind,
)


def _write(path: Path, payload: dict) -> Path:
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_designated_fragment_category_is_the_functional_group_pack():
    assert SHIPPED_FRAGMENT_CATEGORY_IDS == frozenset({"functional_group_fragments"})


def test_a_designated_fragment_file_loads_smiles_entries(tmp_path: Path):
    path = _write(
        tmp_path / "functional_group_fragments.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [
                {
                    "id": "functional_group_fragments.methyl",
                    "name": "Methyl",
                    "smiles": "*C",
                    "tags": ["alkyl"],
                }
            ],
        },
    )
    category = _load_shipped_file(path, ChemistryEngine(), set())
    assert category.id == "functional_group_fragments"
    (entry,) = category.entries
    assert entry.kind is TemplateKind.FRAGMENT
    assert entry.smiles == "*C"
    with pytest.raises(TemplateError, match="only complete molecules"):
        molblock_for(entry)


def test_fragment_kind_on_an_undesignated_category_is_refused(tmp_path: Path):
    path = _write(
        tmp_path / "rings.json",
        {
            "id": "rings",
            "title": "Rings",
            "kind": "fragment",
            "entries": [{"id": "rings.methyl", "name": "Methyl", "smiles": "*C"}],
        },
    )
    with pytest.raises(TemplateError, match="not a designated fragment catalog"):
        _load_shipped_file(path, ChemistryEngine(), set())


def test_designated_category_without_fragment_kind_is_refused(tmp_path: Path):
    path = _write(
        tmp_path / "functional_group_fragments.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "entries": [{"id": "functional_group_fragments.methane", "name": "Methane", "smiles": "C"}],
        },
    )
    with pytest.raises(TemplateError, match="must declare kind fragment"):
        _load_shipped_file(path, ChemistryEngine(), set())


def test_empty_fragment_catalog_is_refused(tmp_path: Path):
    path = _write(
        tmp_path / "functional_group_fragments.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [],
        },
    )
    with pytest.raises(TemplateError, match="cannot be empty"):
        _load_shipped_file(path, ChemistryEngine(), set())


def test_entry_kind_override_is_refused(tmp_path: Path):
    path = _write(
        tmp_path / "functional_group_fragments.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [
                {
                    "id": "functional_group_fragments.methane",
                    "name": "Methane",
                    "smiles": "C",
                    "kind": "complete_molecule",
                }
            ],
        },
    )
    with pytest.raises(TemplateError, match="does not match file kind"):
        _load_shipped_file(path, ChemistryEngine(), set())


def test_case_folded_duplicate_names_and_dummy_identities_are_refused(tmp_path: Path):
    engine = ChemistryEngine()
    names = _write(
        tmp_path / "names.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [
                {"id": "functional_group_fragments.phenyl", "name": "Phenyl", "smiles": "*c1ccccc1"},
                {"id": "functional_group_fragments.phenyl2", "name": "phenyl", "smiles": "*Cc1ccccc1"},
            ],
        },
    )
    with pytest.raises(TemplateError, match="duplicate fragment name"):
        _load_shipped_file(names, engine, set())
    keys = _write(
        tmp_path / "keys.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [
                {"id": "functional_group_fragments.methyl", "name": "Methyl", "smiles": "*C"},
                {"id": "functional_group_fragments.methyl_again", "name": "Me", "smiles": "*C"},
            ],
        },
    )
    with pytest.raises(TemplateError, match="same dummy identity"):
        _load_shipped_file(keys, engine, set())
    traversal = _write(
        tmp_path / "traversal.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [
                {"id": "functional_group_fragments.propyl", "name": "Propyl", "smiles": "*CCC"},
                {"id": "functional_group_fragments.propyl_rev", "name": "n-Propyl", "smiles": "CCC*"},
            ],
        },
    )
    with pytest.raises(TemplateError, match="same dummy identity"):
        _load_shipped_file(traversal, engine, set())


def test_shared_hcap_isomers_load_when_dummy_identities_differ(tmp_path: Path):
    path = _write(
        tmp_path / "isomers.json",
        {
            "id": "functional_group_fragments",
            "title": "Functional group fragments",
            "kind": "fragment",
            "entries": [
                {"id": "functional_group_fragments.propyl", "name": "Propyl", "smiles": "*CCC"},
                {"id": "functional_group_fragments.isopropyl", "name": "Isopropyl", "smiles": "*C(C)C"},
            ],
        },
    )
    category = _load_shipped_file(path, ChemistryEngine(), set())
    assert [e.name for e in category.entries] == ["Propyl", "Isopropyl"]
