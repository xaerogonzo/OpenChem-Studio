"""Qt pinned-category toolbar uses the existing template insert path."""

from __future__ import annotations

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import load_shipped
from openchem.domain.molecule import MoleculeModel
from openchem.domain.pinned_category_store import PinnedCategoryStore
from openchem.domain.structure_template import (
    TemplateCategory,
    TemplateEntry,
    TemplateKind,
    TemplateOrigin,
)
from openchem.ui.widgets.pinned_category_toolbar import OBJECT_NAME, PinnedCategoryToolbar
from tests.test_template_library_dialog import _dialog, _select_category


class _RecordingEditor:
    def __init__(self) -> None:
        self._molecule = MoleculeModel(display_name="Benzene")
        self.inserted: list[str] = []
        self.attached: list[str] = []

    def insert_template_molblock(self, molblock: str, callback) -> None:
        self.inserted.append(molblock)
        callback(None)

    def attach_fragment_molblock(self, molblock: str, callback) -> None:
        self.attached.append(molblock)
        callback(None)


def test_pin_and_unpin_a_shipped_leaf_and_refuse_headings(qapp, tmp_path):
    dialog, _host, _store, _engine = _dialog(tmp_path)
    _select_category(dialog, "rings")
    assert dialog._pin.isEnabled()
    dialog._pin.click()
    assert dialog._pins.ids() == ("rings",)
    assert dialog._pin.text() == "Unpin category"
    dialog._pin.click()
    assert dialog._pins.ids() == ()
    scaffolds = dialog._categories.topLevelItem(0)
    dialog._categories.setCurrentItem(scaffolds)
    assert not dialog._pin.isEnabled()
    _select_category(dialog, "user:my_templates")
    assert not dialog._pin.isEnabled()


def test_toolbar_hidden_without_pins_and_visible_with_one(qapp, tmp_path):
    pins = PinnedCategoryStore(tmp_path)
    editor = _RecordingEditor()
    engine = ChemistryEngine()
    toolbar = PinnedCategoryToolbar(None, pins, editor, engine, load_shipped(engine))
    assert toolbar.objectName() == OBJECT_NAME
    assert not toolbar.isMovable()
    assert not toolbar.isFloatable()
    assert not toolbar.has_buttons()
    pins.pin("rings")
    toolbar.rebuild()
    assert toolbar.has_buttons()
    assert [b.text() for b in toolbar._buttons] == ["Rings"]
    names = [action.text() for action in toolbar._menus[0].actions()]
    assert "Benzene" in names


def test_toolbar_menu_inserts_through_insert_template_molblock(qapp, tmp_path):
    pins = PinnedCategoryStore(tmp_path)
    pins.pin("rings")
    editor = _RecordingEditor()
    engine = ChemistryEngine()
    toolbar = PinnedCategoryToolbar(None, pins, editor, engine, load_shipped(engine))
    benzene = next(a for a in toolbar._menus[0].actions() if a.text() == "Benzene")
    benzene.trigger()
    assert editor.inserted and "C" in editor.inserted[0]


def test_main_window_hides_the_toolbar_off_the_2d_editor_tab(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("OPENCHEM_DATA_ROOT", str(tmp_path))
    from openchem.app.main_window import MainWindow
    from openchem.app.session import SessionManager
    from openchem.app.settings import Settings
    from openchem.bootstrap import build_service_container

    PinnedCategoryStore(tmp_path).pin("rings")
    services = build_service_container()
    window = MainWindow(services, Settings(services.event_bus), SessionManager())
    window.show()
    qapp.processEvents()
    try:
        bar = window._pinned_toolbar
        assert bar.objectName() == OBJECT_NAME
        assert bar.has_buttons()
        window._center_tabs.setCurrentIndex(0)
        window._sync_pinned_toolbar()
        assert bar.isVisible()
        window._center_tabs.setCurrentIndex(1)
        window._sync_pinned_toolbar()
        assert not bar.isVisible()
        window._center_tabs.setCurrentIndex(0)
        window._sync_pinned_toolbar()
        assert bar.isVisible()
    finally:
        window.close()


def test_toolbar_fragment_entry_attaches_not_places(qapp, tmp_path):
    pins = PinnedCategoryStore(tmp_path, allowed=frozenset({"functional_group_fragments"}))
    pins.pin("functional_group_fragments")
    editor = _RecordingEditor()
    engine = ChemistryEngine()
    methyl = TemplateEntry(
        id="functional_group_fragments.methyl",
        name="Methyl",
        category_id="functional_group_fragments",
        smiles="*C",
        kind=TemplateKind.FRAGMENT,
    )
    catalog = (
        TemplateCategory(
            id="functional_group_fragments",
            title="Functional group fragments",
            origin=TemplateOrigin.SHIPPED,
            entries=(methyl,),
        ),
    )
    toolbar = PinnedCategoryToolbar(None, pins, editor, engine, catalog)
    toolbar._menus[0].actions()[0].trigger()
    assert editor.attached and not editor.inserted
