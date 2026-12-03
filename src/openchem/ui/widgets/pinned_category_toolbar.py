"""Qt toolbar of pinned shipped template categories. Not a Ketcher patch."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from functools import partial

from PySide6.QtWidgets import QMenu, QToolBar, QToolButton, QWidget

from openchem.ui.widgets.help_tooltip import HelpTooltip, apply_help_tooltip

from openchem.ui.template_insert import insert_template_by_id
from openchem.chem.engine import ChemistryEngine
from openchem.domain.pinned_category_store import PinnedCategoryStore
from openchem.domain.structure_template import TemplateCategory

OBJECT_NAME = "Pinned_Template_Categories"


class PinnedCategoryToolbar(QToolBar):
    """One menu button per pinned shipped category; insert uses the library path."""

    def __init__(
        self,
        parent: QWidget,
        pins: PinnedCategoryStore,
        editor,
        engine: ChemistryEngine,
        categories: Sequence[TemplateCategory] | None = None,
        *,
        on_status: Callable[[str | None], None] | None = None,
    ) -> None:
        super().__init__("Pinned templates", parent)
        self.setObjectName(OBJECT_NAME)
        self.setMovable(False)
        self.setFloatable(False)
        _toolbar_help = HelpTooltip(
            text="Pinned shipped template categories. Each button opens that catalog; choosing an entry inserts it like the Template Library.",
            tier=2,
            help_id="templates.pinned_toolbar",
            topic="templates",
            help_anchor="template-library",
        )
        apply_help_tooltip(self, _toolbar_help)
        apply_help_tooltip(self.toggleViewAction(), _toolbar_help)
        self.toggleViewAction().setVisible(False)
        self._pins = pins
        self._editor = editor
        self._engine = engine
        self._categories = None if categories is None else tuple(categories)
        self._on_status = on_status
        self._menus: list[QMenu] = []
        self._buttons: list[QToolButton] = []
        self.rebuild()

    def set_categories(self, categories: Sequence[TemplateCategory] | None) -> None:
        self._categories = None if categories is None else tuple(categories)
        self.rebuild()

    def rebuild(self) -> None:
        from openchem.chem.structure_templates import load_shipped

        self.clear()
        self._menus.clear()
        self._buttons.clear()
        catalog = self._categories if self._categories is not None else load_shipped(self._engine)
        by_id = {category.id: category for category in catalog}
        for category_id in self._pins.ids():
            category = by_id.get(category_id)
            if category is None:
                continue
            menu = QMenu(category.title, self)
            self._menus.append(menu)
            for entry in category.entries:
                action = menu.addAction(entry.name)
                action.setObjectName(f"pinned_template:{entry.id}")
                action.triggered.connect(partial(self._on_entry_triggered, entry.id))
            button = QToolButton(self)
            button.setObjectName(f"pinned_category:{category.id}")
            button.setText(category.title)
            button.setMenu(menu)
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            self._buttons.append(button)
            self.addWidget(button)

    def has_buttons(self) -> bool:
        return bool(self._buttons)

    def _on_entry_triggered(self, entry_id: str, _checked: bool = False) -> None:
        self._insert(entry_id)

    def _insert(self, entry_id: str) -> None:
        def _done(error: str | None) -> None:
            if self._on_status is not None:
                self._on_status(error)

        insert_template_by_id(
            self._editor,
            self._engine,
            entry_id,
            _done,
            categories=self._categories,
        )
