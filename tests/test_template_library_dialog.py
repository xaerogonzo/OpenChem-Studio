"""Template Library dialog: search, insert, live-canvas save, user-only remove."""

from __future__ import annotations

from PySide6.QtCore import Qt

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import molblock_for
from openchem.domain.molecule import MoleculeModel
from openchem.chem.fragment_fuse import fragment_molblock_from_entry
from openchem.domain.fragment_store import FragmentStore
from openchem.domain.structure_template import (
    MY_FRAGMENTS_ID,
    MY_TEMPLATES_ID,
    TemplateCategory,
    TemplateEntry,
    TemplateKind,
    TemplateOrigin,
)
from openchem.domain.structure_template_store import StructureTemplateStore
from openchem.ui.dialogs.template_library_dialog import TemplateLibraryDialog


class _RecordingEditor:
    def __init__(self, molblock: str = "") -> None:
        self._molecule = MoleculeModel(display_name="Benzene")
        self._molblock = molblock
        self.inserted: list[str] = []
        self.attached: list[str] = []
        self.insert_error: str | None = None

    def get_molblock(self, callback) -> None:
        callback(self._molblock)

    def insert_template_molblock(self, molblock: str, callback) -> None:
        self.inserted.append(molblock)
        callback(self.insert_error)

    def attach_fragment_molblock(self, molblock: str, callback) -> None:
        self.attached.append(molblock)
        callback(self.insert_error)


def _dialog(tmp_path, editor=None, molblock: str = "\n  Ketcher canvas\n"):
    engine = ChemistryEngine()
    store = StructureTemplateStore(tmp_path)
    host = editor or _RecordingEditor(molblock)
    dialog = TemplateLibraryDialog(host, engine, store=store)
    return dialog, host, store, engine


def _tree_labels(dialog) -> list[str]:
    labels: list[str] = []

    def walk(item) -> None:
        labels.append(item.text(0))
        for index in range(item.childCount()):
            walk(item.child(index))

    for index in range(dialog._categories.topLevelItemCount()):
        walk(dialog._categories.topLevelItem(index))
    return labels


def _select_category(dialog, category_id: str) -> None:
    def walk(item) -> bool:
        if item.data(0, Qt.ItemDataRole.UserRole) == category_id:
            dialog._categories.setCurrentItem(item)
            return True
        return any(walk(item.child(index)) for index in range(item.childCount()))

    found = any(
        walk(dialog._categories.topLevelItem(index))
        for index in range(dialog._categories.topLevelItemCount())
    )
    assert found, category_id


def test_shipped_categories_are_listed(qapp, tmp_path):
    dialog, _host, _store, _engine = _dialog(tmp_path)
    titles = _tree_labels(dialog)
    assert "Scaffolds" in titles
    assert "Building blocks" in titles
    assert "Natural products" in titles
    assert "Mine" in titles
    assert any(text.startswith("Rings") for text in titles)
    assert any("Amino" in text for text in titles)
    assert any(text.startswith("Cycloalkanes") for text in titles)
    assert any(text.startswith("Heterocycles") for text in titles)
    assert any("Solvent" in text for text in titles)
    assert any("Coordination" in text for text in titles)
    assert "Laboratory" in titles
    assert any("Nucleic" in text or text.startswith("Nucleobases") for text in titles)
    assert any(text.startswith("Alkaloids") for text in titles)
    assert any("Cofactor" in text for text in titles)
    assert any(text.startswith("Allotropes") for text in titles)
    assert any("Reactive" in text for text in titles)
    assert any("My Templates" in text for text in titles)
    assert any("Fragments" in text for text in titles)
    rings = dialog._categories.topLevelItem(0).child(0)
    assert rings is not None and rings.text(0).startswith("Rings")
    assert rings.parent().text(0) == "Scaffolds"


def test_selecting_a_group_lists_every_child_category(qapp, tmp_path):
    dialog, _host, _store, _engine = _dialog(tmp_path)
    scaffolds = dialog._categories.topLevelItem(0)
    dialog._categories.setCurrentItem(scaffolds)
    names = [dialog._templates.item(i).text() for i in range(dialog._templates.count())]
    assert "Benzene" in names
    assert "Adamantane" in names
    _select_category(dialog, "rings")
    names = [dialog._templates.item(i).text() for i in range(dialog._templates.count())]
    assert "Benzene" in names
    assert "Adamantane" not in names


def test_global_search_is_not_limited_to_the_selected_category(qapp, tmp_path):
    dialog, _host, _store, _engine = _dialog(tmp_path)
    dialog._search.setText("adenine")
    names = [dialog._templates.item(i).text().casefold() for i in range(dialog._templates.count())]
    assert names and any("adenine" in name for name in names)


def test_insert_tooltip_names_both_kinds(qapp, tmp_path):
    dialog, _host, _store, _engine = _dialog(tmp_path)
    tip = dialog._insert.toolTip()
    assert "right" in tip.casefold()
    assert "selected atom" in tip.casefold()


def test_insert_hands_the_molblock_to_the_editor(qapp, tmp_path):
    dialog, host, _store, _engine = _dialog(tmp_path)
    dialog._search.setText("pyridine")
    assert dialog._templates.count() >= 1
    dialog._insert.click()
    assert host.inserted and "N" in host.inserted[0]
    assert dialog._status.text() == "Inserted."


def test_add_current_drawing_uses_the_live_molblock(qapp, tmp_path):
    live = _molblock("CCO")
    dialog, host, store, _engine = _dialog(tmp_path, molblock=live)
    dialog._name_for_save = "Ethanol from canvas"
    dialog._save.click()
    names = [entry.name for entry in store.entries()]
    assert names == ["Ethanol from canvas"]
    saved = store.entries()[0]
    assert saved.category_id == MY_TEMPLATES_ID
    assert saved.molblock
    assert saved.smiles is None
    assert host._molblock == live


def test_remove_is_disabled_for_shipped_entries(qapp, tmp_path):
    dialog, _host, _store, _engine = _dialog(tmp_path)
    dialog._search.setText("benzene")
    dialog._templates.setCurrentRow(0)
    assert not dialog._remove.isEnabled()


def test_a_user_template_can_be_removed(qapp, tmp_path):
    dialog, _host, store, _engine = _dialog(tmp_path)
    store.add_entry(
        TemplateEntry(
            id=f"{MY_TEMPLATES_ID}:keep",
            name="Keep me",
            category_id=MY_TEMPLATES_ID,
            molblock=_molblock("c1ccccc1"),
            kind=TemplateKind.COMPLETE_MOLECULE,
        )
    )
    dialog.refresh()
    dialog._search.setText("Keep me")
    assert dialog._remove.isEnabled()
    dialog._remove.click()
    assert store.entries() == ()


def test_smiles_fragment_preview_and_insert_use_attach(qapp, tmp_path):
    dialog, host, _store, engine = _dialog(tmp_path)
    entry = TemplateEntry(
        id="functional_group_fragments.methyl",
        name="Methyl fragment",
        category_id="functional_group_fragments",
        smiles="*C",
        kind=TemplateKind.FRAGMENT,
    )
    dialog._shipped = (
        *dialog._shipped,
        TemplateCategory(
            id="functional_group_fragments",
            title="Functional group fragments",
            origin=TemplateOrigin.SHIPPED,
            entries=(entry,),
        ),
    )
    dialog._search.setText("Methyl fragment")
    assert dialog._templates.count() == 1
    assert dialog._preview_view.renderer() is not None
    dialog._insert.click()
    assert host.attached and not host.inserted
    assert host.attached[0] == fragment_molblock_from_entry(entry, engine)
    assert dialog._status.text() == "Inserted."


def test_user_fragment_insert_still_attaches(qapp, tmp_path):
    engine = ChemistryEngine()
    drawn = fragment_molblock_from_entry(
        TemplateEntry(
            id="x",
            name="x",
            category_id="functional_group_fragments",
            smiles="*C",
            kind=TemplateKind.FRAGMENT,
        ),
        engine,
    )
    store = StructureTemplateStore(tmp_path)
    fragments = FragmentStore(tmp_path)
    fragments.add_entry(
        TemplateEntry(
            id=f"{MY_FRAGMENTS_ID}:methyl",
            name="My methyl",
            category_id=MY_FRAGMENTS_ID,
            molblock=drawn,
            kind=TemplateKind.FRAGMENT,
        )
    )
    host = _RecordingEditor()
    dialog = TemplateLibraryDialog(host, engine, store=store, fragments=fragments)
    _select_category(dialog, MY_FRAGMENTS_ID)
    dialog._search.setText("My methyl")
    dialog._insert.click()
    assert host.attached and not host.inserted


def _molblock(smiles: str) -> str:
    return molblock_for(TemplateEntry(id="x", name="x", category_id="x", smiles=smiles), ChemistryEngine())
