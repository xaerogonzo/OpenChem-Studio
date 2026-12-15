"""insert_template_by_id routes complete molecules and fragments separately."""

from __future__ import annotations

from openchem.chem.engine import ChemistryEngine
from openchem.chem.fragment_fuse import fragment_molblock_from_entry
from openchem.chem.structure_templates import molblock_for
from openchem.domain.structure_template import (
    TemplateCategory,
    TemplateEntry,
    TemplateKind,
    TemplateOrigin,
)
from openchem.ui.template_insert import insert_template_by_id


class _Editor:
    def __init__(self) -> None:
        self.placed: list[str] = []
        self.attached: list[str] = []

    def insert_template_molblock(self, molblock: str, callback) -> None:
        self.placed.append(molblock)
        callback(None)

    def attach_fragment_molblock(self, molblock: str, callback) -> None:
        self.attached.append(molblock)
        callback(None)


def _categories() -> tuple[TemplateCategory, ...]:
    benzene = TemplateEntry(
        id="rings.benzene",
        name="Benzene",
        category_id="rings",
        smiles="c1ccccc1",
        kind=TemplateKind.COMPLETE_MOLECULE,
    )
    methyl = TemplateEntry(
        id="functional_group_fragments.methyl",
        name="Methyl",
        category_id="functional_group_fragments",
        smiles="*C",
        kind=TemplateKind.FRAGMENT,
    )
    return (
        TemplateCategory(
            id="rings",
            title="Rings",
            origin=TemplateOrigin.SHIPPED,
            entries=(benzene,),
        ),
        TemplateCategory(
            id="functional_group_fragments",
            title="Functional group fragments",
            origin=TemplateOrigin.SHIPPED,
            entries=(methyl,),
        ),
    )


def test_complete_molecule_uses_insert_template_molblock():
    editor = _Editor()
    engine = ChemistryEngine()
    errors: list[str | None] = []
    insert_template_by_id(editor, engine, "rings.benzene", errors.append, _categories())
    assert errors == [None]
    assert editor.placed and not editor.attached
    expected = molblock_for(
        TemplateEntry(id="rings.benzene", name="Benzene", category_id="rings", smiles="c1ccccc1"),
        engine,
    )
    assert "C" in editor.placed[0]
    assert editor.placed[0].count("V2000") == expected.count("V2000")


def test_fragment_uses_attach_fragment_molblock_and_keeps_the_dummy():
    editor = _Editor()
    engine = ChemistryEngine()
    errors: list[str | None] = []
    insert_template_by_id(
        editor, engine, "functional_group_fragments.methyl", errors.append, _categories()
    )
    assert errors == [None]
    assert editor.attached and not editor.placed
    drawn = fragment_molblock_from_entry(
        TemplateEntry(
            id="functional_group_fragments.methyl",
            name="Methyl",
            category_id="functional_group_fragments",
            smiles="*C",
            kind=TemplateKind.FRAGMENT,
        ),
        engine,
    )
    assert " * " in editor.attached[0] or "R" in editor.attached[0]
    assert editor.attached[0] == drawn


def test_missing_id_keeps_the_existing_callback():
    editor = _Editor()
    errors: list[str | None] = []
    insert_template_by_id(editor, ChemistryEngine(), "no.such", errors.append, _categories())
    assert errors == ["No template no.such"]
    assert not editor.placed and not editor.attached


def test_invalid_fragment_reports_through_the_callback():
    bad = TemplateCategory(
        id="functional_group_fragments",
        title="Functional group fragments",
        origin=TemplateOrigin.SHIPPED,
        entries=(
            TemplateEntry(
                id="functional_group_fragments.ethane",
                name="Ethane",
                category_id="functional_group_fragments",
                smiles="CC",
                kind=TemplateKind.FRAGMENT,
            ),
        ),
    )
    editor = _Editor()
    errors: list[str | None] = []
    insert_template_by_id(
        editor, ChemistryEngine(), "functional_group_fragments.ethane", errors.append, (bad,)
    )
    assert errors and errors[0] and "dummy" in errors[0]
    assert not editor.attached
