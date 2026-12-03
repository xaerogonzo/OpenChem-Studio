"""User fragment sidecar: isolated data root, not library.json."""

from __future__ import annotations

from pathlib import Path

import pytest

from openchem.domain.fragment_store import FragmentStore
from openchem.domain.structure_template import (
    MY_FRAGMENTS_ID,
    TemplateEntry,
    TemplateError,
    TemplateKind,
)
from openchem.domain.structure_template_store import StructureTemplateStore

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ketcher" / "methyl_fragment.mol"


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENCHEM_DATA_ROOT", str(tmp_path))
    return tmp_path


def test_missing_file_means_no_fragments(root):
    store = FragmentStore(root)
    assert store.entries() == ()
    assert not (root / "structure_templates" / "fragments.json").exists()


def test_a_fragment_round_trips_and_stays_out_of_library_json(root):
    molblock = FIXTURE.read_text(encoding="utf-8")
    store = FragmentStore(root)
    store.add_entry(
        TemplateEntry(
            id=f"{MY_FRAGMENTS_ID}:methyl",
            name="Methyl",
            category_id=MY_FRAGMENTS_ID,
            molblock=molblock,
            kind=TemplateKind.FRAGMENT,
        )
    )
    again = FragmentStore(root)
    [entry] = again.entries()
    assert entry.name == "Methyl"
    assert entry.kind is TemplateKind.FRAGMENT
    library = StructureTemplateStore(root)
    assert library.entries() == ()
    text = (root / "structure_templates" / "fragments.json").read_text(encoding="utf-8")
    assert '"fragment"' in text
    library_path = root / "structure_templates" / "library.json"
    if library_path.is_file():
        assert "fragment" not in library_path.read_text(encoding="utf-8")


def test_complete_molecules_cannot_go_in_the_fragment_store(root):
    store = FragmentStore(root)
    with pytest.raises(TemplateError, match="only fragment"):
        store.add_entry(
            TemplateEntry(
                id=f"{MY_FRAGMENTS_ID}:benzene",
                name="Benzene",
                category_id=MY_FRAGMENTS_ID,
                smiles="c1ccccc1",
                kind=TemplateKind.COMPLETE_MOLECULE,
            )
        )


def test_library_json_refuses_a_fragment_entry(root):
    library = StructureTemplateStore(root)
    with pytest.raises(TemplateError, match="fragment store"):
        library.add_entry(
            TemplateEntry(
                id="user:my_templates:methyl",
                name="Methyl",
                category_id="user:my_templates",
                molblock=FIXTURE.read_text(encoding="utf-8"),
                kind=TemplateKind.FRAGMENT,
            )
        )
