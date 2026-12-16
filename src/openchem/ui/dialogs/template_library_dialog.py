"""Browse shipped and user structure templates and insert them on the canvas."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from openchem.chem.engine import ChemistryEngine, InvalidStructureError
from openchem.chem.fragment_fuse import FragmentAttachError, fragment_molblock_for, fragment_molblock_from_entry
from openchem.chem.structure_templates import import_mol_file, load_shipped, molblock_for
from openchem.domain.fragment_store import FragmentStore
from openchem.domain.pinned_category_store import PinnedCategoryStore
from openchem.domain.structure_template import (
    MY_FRAGMENTS_ID,
    MY_TEMPLATES_ID,
    USER_ID_PREFIX,
    TemplateCategory,
    TemplateEntry,
    TemplateError,
    TemplateKind,
    TemplateOrigin,
    nested_category_groups,
)
from openchem.domain.structure_template_store import StructureTemplateStore
from openchem.ui.widgets.help_tooltip import HelpTooltip, apply_help_tooltip
from openchem.ui.theme import paper

_TOPIC = "templates"
_ANCHOR = "template-library"


def _help(help_id: str, text: str, tier: int = 1) -> HelpTooltip:
    return HelpTooltip(text=text, tier=tier, help_id=help_id, topic=_TOPIC, help_anchor=_ANCHOR)


class TemplateLibraryDialog(QDialog):
    """Modeless library: insert, save the current drawing, import a category."""

    def __init__(
        self,
        editor,
        engine: ChemistryEngine,
        parent: QWidget | None = None,
        store: StructureTemplateStore | None = None,
        pins: PinnedCategoryStore | None = None,
        fragments: FragmentStore | None = None,
        on_pins_changed: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Template Library")
        self.setObjectName("TemplateLibraryDialog")
        self.setModal(False)
        self.resize(720, 480)
        self._editor = editor
        self._engine = engine
        self._store = store if store is not None else StructureTemplateStore()
        self._pins = pins if pins is not None else PinnedCategoryStore(root=self._store._root)
        self._fragments = fragments if fragments is not None else FragmentStore(root=self._store._root)
        self._on_pins_changed = on_pins_changed
        self._shipped = load_shipped(engine)
        self._entries_by_id: dict[str, TemplateEntry] = {}
        self._name_for_save: str | None = None
        self._status = QLabel(self)
        self._status.setWordWrap(True)
        self._search = QLineEdit(self)
        self._search.setPlaceholderText("Search names, tags, descriptions")
        apply_help_tooltip(self._search, _help(
            "templates.search",
            "Filters every category at once by name, tag or description.",
        ))
        self._search.textChanged.connect(self._refill_templates)
        self._categories = QTreeWidget(self)
        self._categories.setObjectName("templateCategories")
        self._categories.setHeaderHidden(True)
        self._categories.setRootIsDecorated(True)
        apply_help_tooltip(self._categories, _help(
            "templates.categories",
            "Shipped catalogs nested under headings, then your own categories. Titles can match; ids do not.",
        ))
        self._categories.currentItemChanged.connect(self._refill_templates)
        self._templates = QListWidget(self)
        self._templates.setObjectName("templateEntries")
        apply_help_tooltip(self._templates, _help(
            "templates.entries",
            "Templates in the selected category, or every match when a search is typed.",
        ))
        self._templates.currentItemChanged.connect(self._preview)
        self._preview_view = QSvgWidget(self)
        paper(self._preview_view)
        self._preview_view.setMinimumHeight(160)
        self._target = QLabel(self)
        self._insert = QPushButton("Insert", self)
        apply_help_tooltip(self._insert, _help(
            "templates.insert",
            "Complete molecules go to the right of the drawing. Functional-group fragments attach at the selected atom. One undo step.",
            tier=2,
        ))
        self._insert.clicked.connect(self._on_insert)
        self._save = QPushButton("Add current drawing to My Templates", self)
        apply_help_tooltip(self._save, _help(
            "templates.save_drawing",
            "Stores the live 2D canvas, not the last saved molecule, as a user template.",
            tier=2,
        ))
        self._save.clicked.connect(self._on_save)
        self._remove = QPushButton("Remove", self)
        apply_help_tooltip(self._remove, _help(
            "templates.remove",
            "Deletes a user template. Shipped catalog entries cannot be removed.",
        ))
        self._remove.clicked.connect(self._on_remove)
        self._add_category = QPushButton("Add category…", self)
        apply_help_tooltip(self._add_category, _help(
            "templates.add_category",
            "Imports .mol, .sdf or a folder of those into a new user category in the application data folder.",
            tier=2,
        ))
        self._add_category.clicked.connect(self._on_add_category)
        self._pin = QPushButton("Pin category", self)
        self._pin.setObjectName("pinShippedCategory")
        apply_help_tooltip(self._pin, _help(
            "templates.pin_category",
            "Pins a shipped category to the 2D editor toolbar. Group headings and My Templates cannot be pinned.",
            tier=2,
        ))
        self._pin.clicked.connect(self._on_pin)
        lists = QHBoxLayout()
        lists.addWidget(self._categories, 1)
        lists.addWidget(self._templates, 2)
        lists.addWidget(self._preview_view, 2)
        buttons = QHBoxLayout()
        buttons.addWidget(self._insert)
        buttons.addWidget(self._save)
        buttons.addWidget(self._remove)
        buttons.addWidget(self._add_category)
        buttons.addWidget(self._pin)
        layout = QVBoxLayout(self)
        layout.addWidget(self._target)
        layout.addWidget(self._search)
        layout.addLayout(lists)
        layout.addLayout(buttons)
        layout.addWidget(self._status)
        self.refresh()

    def refresh(self) -> None:
        self._shipped = load_shipped(self._engine)
        self._store.load()
        self._fragments.load()
        self._categories.blockSignals(True)
        self._categories.clear()
        first_leaf: QTreeWidgetItem | None = None
        for heading, categories in nested_category_groups(self._all_categories()):
            parent = QTreeWidgetItem([heading])
            parent.setData(0, Qt.ItemDataRole.UserRole, None)
            self._categories.addTopLevelItem(parent)
            for category in categories:
                item = QTreeWidgetItem([f"{category.title} ({len(category.entries)})"])
                item.setData(0, Qt.ItemDataRole.UserRole, category.id)
                parent.addChild(item)
                if first_leaf is None:
                    first_leaf = item
            parent.setExpanded(True)
        self._categories.blockSignals(False)
        if first_leaf is not None and self._categories.currentItem() is None:
            self._categories.setCurrentItem(first_leaf)
        self._refill_templates()
        self._update_target()

    def _all_categories(self) -> tuple[TemplateCategory, ...]:
        return (*self._shipped, *self._store.categories(), self._fragments.category())

    def _visible_category_ids(self, item: QTreeWidgetItem | None) -> set[str]:
        if item is None:
            return set()
        category_id = item.data(0, Qt.ItemDataRole.UserRole)
        if category_id:
            return {category_id}
        ids: set[str] = set()
        for index in range(item.childCount()):
            ids.update(self._visible_category_ids(item.child(index)))
        return ids

    def _refill_templates(self) -> None:
        query = self._search.text()
        current = self._categories.currentItem()
        wanted_ids = self._visible_category_ids(current)
        self._templates.blockSignals(True)
        self._templates.clear()
        self._entries_by_id = {}
        for category in self._all_categories():
            if not query.strip() and category.id not in wanted_ids:
                continue
            for entry in category.entries:
                if not entry.matches(query):
                    continue
                self._entries_by_id[entry.id] = entry
                label = entry.name if not query.strip() else f"{entry.name} ({category.title})"
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, entry.id)
                self._templates.addItem(item)
        self._templates.blockSignals(False)
        if self._templates.count():
            self._templates.setCurrentRow(0)
        else:
            self._preview()
        self._sync_buttons()
        self._update_target()

    def _selected_entry(self) -> TemplateEntry | None:
        item = self._templates.currentItem()
        if item is None:
            return None
        return self._entries_by_id.get(item.data(Qt.ItemDataRole.UserRole))

    def _preview(self) -> None:
        entry = self._selected_entry()
        self._sync_buttons()
        if entry is None:
            self._preview_view.load(QByteArray())
            return
        try:
            molblock = (
                fragment_molblock_from_entry(entry, self._engine)
                if entry.kind is TemplateKind.FRAGMENT
                else molblock_for(
                    entry,
                    self._engine,
                    allow_sgroups=entry.category_id.startswith(USER_ID_PREFIX),
                )
            )
            svg = self._engine.render_2d_svg(molblock, {}, {})
        except (TemplateError, InvalidStructureError, FragmentAttachError) as exc:
            self._status.setText(str(exc))
            self._preview_view.load(QByteArray())
            return
        self._preview_view.load(QByteArray(svg.encode("utf-8")))
        self._status.clear()

    def _sync_buttons(self) -> None:
        entry = self._selected_entry()
        self._insert.setEnabled(entry is not None)
        user = entry is not None and entry.category_id.startswith("user:")
        self._remove.setEnabled(user)
        category_id = self._selected_shipped_category_id()
        self._pin.setEnabled(self._pins.can_pin(category_id))
        if category_id and self._pins.is_pinned(category_id):
            self._pin.setText("Unpin category")
        else:
            self._pin.setText("Pin category")

    def _selected_shipped_category_id(self) -> str | None:
        item = self._categories.currentItem()
        if item is None:
            return None
        category_id = item.data(0, Qt.ItemDataRole.UserRole)
        if not isinstance(category_id, str):
            return None
        if self._pins.can_pin(category_id):
            return category_id
        return None

    def _on_pin(self) -> None:
        category_id = self._selected_shipped_category_id()
        if category_id is None:
            return
        if self._pins.is_pinned(category_id):
            self._pins.unpin(category_id)
        else:
            self._pins.pin(category_id)
        self._sync_buttons()
        if self._on_pins_changed is not None:
            self._on_pins_changed()

    def _update_target(self) -> None:
        molecule = getattr(self._editor, "_molecule", None)
        name = molecule.display_name if molecule is not None else "(no molecule selected)"
        self._target.setText(f"Inserts into: {name}")

    def _on_insert(self) -> None:
        entry = self._selected_entry()
        if entry is None:
            return
        self._update_target()
        try:
            if entry.kind is TemplateKind.FRAGMENT:
                molblock = fragment_molblock_from_entry(entry, self._engine)
            else:
                molblock = molblock_for(
                    entry,
                    self._engine,
                    allow_sgroups=entry.category_id.startswith(USER_ID_PREFIX),
                )
        except (TemplateError, FragmentAttachError) as exc:
            self._status.setText(str(exc))
            return
        self._insert.setEnabled(False)
        if entry.kind is TemplateKind.FRAGMENT:
            self._editor.attach_fragment_molblock(molblock, self._insert_finished)
        else:
            self._editor.insert_template_molblock(molblock, self._insert_finished)

    def _insert_finished(self, error: str | None) -> None:
        self._insert.setEnabled(self._selected_entry() is not None)
        self._status.setText(error or "Inserted.")

    def _on_save(self) -> None:
        self._editor.get_molblock(self._save_molblock)

    def _save_molblock(self, molblock: str | None) -> None:
        if not molblock or not molblock.strip():
            self._status.setText("The canvas is empty.")
            return
        if self._name_for_save is not None:
            name = self._name_for_save
            self._name_for_save = None
            ok = bool(name.strip())
        else:
            name, ok = QInputDialog.getText(self, "My Templates", "Name:")
        if not ok or not name.strip():
            return
        entry = TemplateEntry(
            id=f"{MY_TEMPLATES_ID}:{uuid.uuid4().hex}",
            name=name.strip(),
            category_id=MY_TEMPLATES_ID,
            molblock=molblock,
            kind=TemplateKind.COMPLETE_MOLECULE,
        )
        try:
            molblock_for(entry, self._engine, allow_sgroups=True)
            self._store.add_entry(entry)
        except TemplateError as exc:
            self._status.setText(str(exc))
            return
        self.refresh()
        self._status.setText(f"Saved {entry.name}.")

    def _on_remove(self) -> None:
        entry = self._selected_entry()
        if entry is None or not entry.category_id.startswith("user:"):
            return
        try:
            if entry.kind is TemplateKind.FRAGMENT:
                self._fragments.remove_entry(entry.id)
            else:
                self._store.remove_entry(entry.category_id, entry.id)
        except TemplateError as exc:
            self._status.setText(str(exc))
            return
        self.refresh()

    def _on_add_category(self) -> None:
        path, _filter = QFileDialog.getOpenFileName(
            self, "Import templates", "", "Structure files (*.sdf *.mol *.mdl);;All files (*)"
        )
        if not path:
            folder = QFileDialog.getExistingDirectory(self, "Import a folder of templates")
            if not folder:
                return
            sources = list(Path(folder).glob("*.sdf")) + list(Path(folder).glob("*.mol"))
            title = Path(folder).name
        else:
            sources = [Path(path)]
            title = Path(path).stem
        name, ok = QInputDialog.getText(self, "New category", "Category name:", text=title)
        if not ok or not name.strip():
            return
        category_id = f"user:{uuid.uuid4().hex}"
        added: list[TemplateEntry] = []
        skipped: list[tuple[str, str]] = []
        fragment_added = 0
        for source in sources:
            more, bad = import_mol_file(source, category_id, self._engine)
            added.extend(more)
            for label, reason in bad:
                if source.suffix.lower() not in {".mol", ".mdl"}:
                    skipped.append((label, reason))
                    continue
                try:
                    molblock = fragment_molblock_for(source.read_text(encoding="utf-8"))
                    self._fragments.add_entry(
                        TemplateEntry(
                            id=f"{MY_FRAGMENTS_ID}:{uuid.uuid4().hex}",
                            name=source.stem,
                            category_id=MY_FRAGMENTS_ID,
                            molblock=molblock,
                            kind=TemplateKind.FRAGMENT,
                        )
                    )
                    fragment_added += 1
                except (TemplateError, FragmentAttachError, OSError):
                    skipped.append((label, reason))
        if not added and fragment_added == 0:
            self._status.setText("Nothing could be imported:\n" + "\n".join(f"{n}: {r}" for n, r in skipped))
            return
        if added:
            category = TemplateCategory(
                id=category_id,
                title=name.strip(),
                origin=TemplateOrigin.USER,
                description=f"Imported {len(added)} structure(s).",
                entries=tuple(added),
            )
            try:
                self._store.add_category(category)
            except TemplateError as exc:
                self._status.setText(str(exc))
                return
        self.refresh()
        summary = f"Imported {len(added)}."
        if fragment_added:
            summary += f" Fragments: {fragment_added}."
        if skipped:
            summary += " Skipped: " + "; ".join(f"{n}: {r}" for n, r in skipped)
        self._status.setText(summary)
        QMessageBox.information(self, "Import", summary)
