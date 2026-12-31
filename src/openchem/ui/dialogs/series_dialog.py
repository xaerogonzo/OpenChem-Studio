"""The series window: pick molecules, accept a core, read what differs between them.

Knows no chemistry (`tests/test_layering.py`). The toolkit's work is handed in as functions: preparing a member from
a project molecule, suggesting a core, splitting the members, and drawing a group. The slow ones run on a worker so
the window stays usable, and only the latest answer is shown.

Only what the person chose is saved (the accepted core and a snapshot of each member). The table is rebuilt from
those every time, so it cannot disagree with them.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable, Sequence
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QGuiApplication, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from openchem.domain.series import (
    CORE_BEST_SO_FAR,
    CORE_COMPLETE,
    DECOMPOSED,
    MAX_MEMBERS,
    STATUS_LABELS,
    CoreSuggestion,
    SeriesAnalysis,
    SeriesMember,
    SeriesModel,
)
from openchem.services.table_export_service import rows_to_csv_typed, write_rows_csv_typed
from openchem.ui.widgets.help_tooltip import HelpTooltip, apply_help_tooltip

#: Fixed columns before the R-group columns.
_NUMBER, _NAME, _STATUS = range(3)
#: Item data holding the group's drawing text, and whether the cell is a group at all.
_GROUP_ROLE = Qt.ItemDataRole.UserRole + 1
#: Height of a row that holds drawings.
_ROW_HEIGHT = 70


def _help(key: str, text: str) -> HelpTooltip:
    return HelpTooltip(text=text, tier=2, help_id=f"series.{key}")


#: Help for every control and column header.
_HELP = {
    "name": _help("name", "What to call this series in the project. A label only."),
    "members": _help(
        "members",
        "Tick the molecules to compare. Each is copied when you tick it, so editing or deleting the molecule later "
        "changes nothing here; untick and tick it again to take its current structure. Up to 200 per series.",
    ),
    "core": _help(
        "core",
        "The structure every member has in common, as SMILES. Type one or press Suggest. What is saved is this "
        "structure, never the search that found it. A member that does not contain it is listed and says so. Mark a "
        "position you always want a column for with [*:1], [*:2] ... in the core, for example Oc1ccccc1[*:1].",
    ),
    "suggest": _help(
        "suggest",
        "Looks for the largest structure the ticked molecules share (rings only match rings, whole rings only) and "
        "puts it in the core box to edit. If the search runs out of time it offers the best so far and says it may "
        "be smaller. It runs in the background.",
    ),
    "update": _help("update", "Splits every ticked molecule into the core and its groups again, with the core above."),
    "notes": _help("notes", "What you learned from this series. Saved with it."),
    "copy": _help("copy", "Copies the table as CSV text."),
    "csv": _help("csv", "Saves the table as a CSV file."),
    "number": _help("number", "The member's place in the series."),
    "row_name": _help("row_name", "The molecule's name when it was added."),
    "status": _help(
        "status",
        "Whether the molecule could be split around the core, and if not why: it does not contain the core, no "
        "single species could be taken from a salt or mixture, it could not be read, or the toolkit cannot "
        "represent it. Such a member keeps its row and is never shown as having no groups.",
    ),
    "position": _help(
        "position",
        "What sits at this attachment point of the core, drawn with the point marked. H means the core has a "
        "hydrogen there. A group that joins the core at two points spans both columns and is drawn once. When the "
        "core has equivalent positions, which one is called R1 and which R2 is the toolkit's choice.",
    ),
    "notes_column": _help(
        "notes_column",
        "Why a row is not decomposed, which species was used from a salt or mixture, whether the molecule has "
        "been edited or deleted since it was added, and members whose groups are identical to this one's although "
        "their structures differ.",
    ),
}

#: One-line wording for each suggestion state, shown beside the core box.
_SUGGESTION_TEXT = {
    CORE_COMPLETE: "Suggested from the ticked molecules.",
    CORE_BEST_SO_FAR: "Best found before the search stopped.",
}


class _Signals(QObject):
    done = Signal(int, object)


class _Job(QRunnable):
    def __init__(self, token: int, work: Callable[[], object], signals: _Signals) -> None:
        super().__init__()
        self._token, self._work, self._signals = token, work, signals

    def run(self) -> None:
        try:
            outcome: object = self._work()
        except Exception as exc:  # noqa: BLE001 - the window shows it; a worker must not die silently
            outcome = exc
        self._signals.done.emit(self._token, outcome)


class _GroupDelegate(QStyledItemDelegate):
    """Draws a group's picture in its cell, one renderer per distinct group."""

    def __init__(self, svg_of: Callable[[str], str], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._svg_of = svg_of
        self._renderers: dict[str, QSvgRenderer | None] = {}

    def _renderer(self, smiles: str) -> QSvgRenderer | None:
        if smiles not in self._renderers:
            svg = self._svg_of(smiles)
            renderer = QSvgRenderer(svg.encode("utf-8")) if svg else None
            self._renderers[smiles] = renderer if renderer is not None and renderer.isValid() else None
        return self._renderers[smiles]

    def paint(self, painter: QPainter, option, index) -> None:
        smiles = index.data(_GROUP_ROLE)
        if not smiles:
            super().paint(painter, option, index)
            return
        renderer = self._renderer(smiles)
        if renderer is None:
            super().paint(painter, option, index)
            return
        painter.save()
        rect = option.rect.adjusted(3, 3, -3, -3)
        size = renderer.defaultSize()
        scale = min(rect.width() / max(size.width(), 1), rect.height() / max(size.height(), 1), 1.0)
        width, height = size.width() * scale, size.height() * scale
        x = rect.x() + (rect.width() - width) / 2
        y = rect.y() + (rect.height() - height) / 2
        from PySide6.QtCore import QRectF

        renderer.render(painter, QRectF(x, y, width, height))
        painter.restore()


class SeriesDialog(QDialog):
    """A new series, or one already in the project."""

    def __init__(
        self,
        series: SeriesModel | None = None,
        *,
        molecules: tuple[tuple[str, str], ...] = (),
        prepare: Callable[[str], SeriesMember],
        suggest_core: Callable[[list[str]], CoreSuggestion],
        analyse: Callable[[Sequence[SeriesMember], str], SeriesAnalysis],
        group_svg: Callable[[str], str],
        current_structure: Callable[[str], str | None] = lambda _uuid: None,
        ask_csv_path: Callable[[str], str] | None = None,
        can_save: bool = True,
        background: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Series Analysis")
        self.resize(1150, 760)
        self._prepare = prepare
        self._suggest = suggest_core
        self._analyse = analyse
        self._current = current_structure
        self._ask_csv_path = ask_csv_path
        self._background = background
        self._uuid = series.uuid if series is not None else str(uuid.uuid4())
        self._members: dict[str, SeriesMember] = {m.molecule_uuid: m for m in (series.members if series else ())}
        self._analysis: SeriesAnalysis | None = None
        self._method = (series.method_toolkit, series.method_profile) if series else ("", "")
        self._token = 0
        self._signals = _Signals(self)
        self._signals.done.connect(self._on_done)
        self._pending: dict[int, Callable[[object], None]] = {}
        self._filling = False

        self._name_edit = QLineEdit(self)
        self._name_edit.setPlaceholderText("Phenol series, round 2, ...")
        apply_help_tooltip(self._name_edit, _HELP["name"])

        self._list = QListWidget(self)
        apply_help_tooltip(self._list, _HELP["members"])
        self._fill_members(molecules)
        self._list.itemChanged.connect(self._on_member_toggled)
        self._count = QLabel(self)

        self._core_edit = QLineEdit(series.core_smiles if series else "", self)
        self._core_edit.setPlaceholderText("c1ccccc1 ...")
        apply_help_tooltip(self._core_edit, _HELP["core"])
        self._suggest_button = self._button("Suggest", "suggest", self._on_suggest)
        self._update_button = self._button("Update table", "update", self._on_update)
        self._suggestion_label = QLabel(self)
        self._suggestion_label.setWordWrap(True)

        self._table = QTableWidget(0, 4, self)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.verticalHeader().setVisible(False)
        self._delegate = _GroupDelegate(group_svg, self._table)
        self._table.setItemDelegate(self._delegate)

        self._summary = QLabel(self)
        self._summary.setWordWrap(True)
        self._summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self._notes = QPlainTextEdit(series.notes if series else "", self)
        self._notes.setPlaceholderText("Notes on this series")
        self._notes.setMaximumHeight(70)
        apply_help_tooltip(self._notes, _HELP["notes"])

        self._copy_button = self._button("Copy", "copy", self._copy)
        self._csv_button = self._button("Save CSV...", "csv", self._save_csv)
        self._csv_button.setVisible(ask_csv_path is not None)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        save = buttons.button(QDialogButtonBox.StandardButton.Save)
        save.setEnabled(can_save)
        if not can_save:
            save.setToolTip("Open or create a project to save a series in it.")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        left = QVBoxLayout()
        left.addWidget(QLabel("Molecules", self))
        left.addWidget(self._list, 1)
        left.addWidget(self._count)
        core_row = QHBoxLayout()
        core_row.addWidget(self._core_edit, 1)
        core_row.addWidget(self._suggest_button)
        core_row.addWidget(self._update_button)
        top = QFormLayout()
        top.addRow("Name:", self._name_edit)
        top.addRow("Core:", core_row)
        actions = QHBoxLayout()
        actions.addWidget(self._suggestion_label, 1)
        actions.addWidget(self._copy_button)
        actions.addWidget(self._csv_button)
        right = QVBoxLayout()
        right.addLayout(top)
        right.addLayout(actions)
        right.addWidget(self._table, 1)
        right.addWidget(self._summary)
        right.addWidget(self._notes)
        body = QHBoxLayout()
        body.addLayout(left, 1)
        body.addLayout(right, 3)
        layout = QVBoxLayout(self)
        layout.addLayout(body, 1)
        layout.addWidget(buttons)

        if series is not None:
            self._name_edit.setText(series.display_name)
        self._show_count()
        self._rebuild_table()
        if series is not None and self._members and self._core_edit.text().strip():
            self._on_update()

    # --- building ----------------------------------------------------------

    def _button(self, label: str, key: str, slot) -> QPushButton:
        button = QPushButton(label, self)
        button.setAutoDefault(False)
        apply_help_tooltip(button, _HELP[key])
        button.clicked.connect(slot)
        return button

    def _fill_members(self, molecules: tuple[tuple[str, str], ...]) -> None:
        self._filling = True
        listed = set()
        for molecule_uuid, name in molecules:
            self._add_item(molecule_uuid, name, ticked=molecule_uuid in self._members)
            listed.add(molecule_uuid)
        for molecule_uuid, member in self._members.items():
            if molecule_uuid not in listed:
                self._add_item(molecule_uuid, f"{member.name} (no longer in the project)", ticked=True)
        self._filling = False

    def _add_item(self, molecule_uuid: str, text: str, *, ticked: bool) -> None:
        item = QListWidgetItem(text, self._list)
        item.setData(Qt.ItemDataRole.UserRole, molecule_uuid)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Checked if ticked else Qt.CheckState.Unchecked)

    def _show_count(self) -> None:
        self._count.setText(f"{len(self._members)} of up to {MAX_MEMBERS} chosen")

    # --- members and the core ----------------------------------------------

    def _on_member_toggled(self, item: QListWidgetItem) -> None:
        if self._filling:
            return
        molecule_uuid = item.data(Qt.ItemDataRole.UserRole)
        if item.checkState() == Qt.CheckState.Checked:
            if molecule_uuid in self._members:
                return
            if len(self._members) >= MAX_MEMBERS:
                self._filling = True
                item.setCheckState(Qt.CheckState.Unchecked)
                self._filling = False
                self._summary.setText(f"A series holds at most {MAX_MEMBERS} molecules.")
                return
            self._members[molecule_uuid] = self._prepare(molecule_uuid)
        else:
            self._members.pop(molecule_uuid, None)
        self._analysis = None
        self._show_count()
        self._rebuild_table()

    def _ordered_members(self) -> list[SeriesMember]:
        order = [self._list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self._list.count())]
        return [self._members[u] for u in order if u in self._members]

    def _start(self, work: Callable[[], object], done: Callable[[object], None]) -> None:
        self._token += 1
        token = self._token
        self._pending = {token: done}
        if self._background:
            QThreadPool.globalInstance().start(_Job(token, work, self._signals))
        else:
            try:
                outcome: object = work()
            except Exception as exc:  # noqa: BLE001
                outcome = exc
            self._on_done(token, outcome)

    def _on_done(self, token: int, outcome: object) -> None:
        handler = self._pending.pop(token, None)
        if handler is not None:
            handler(outcome)

    def _on_suggest(self) -> None:
        members = [m for m in self._ordered_members() if m.decomposition_smiles]
        if len(members) < 2:
            self._suggestion_label.setText("Tick at least two molecules that can be read.")
            return
        self._suggestion_label.setText("Searching for a shared core...")
        smiles = [m.decomposition_smiles for m in members]
        self._start(lambda: self._suggest(smiles), self._on_suggested)

    def _on_suggested(self, outcome: object) -> None:
        if isinstance(outcome, Exception):
            self._suggestion_label.setText(f"The search failed: {outcome}")
            return
        suggestion: CoreSuggestion = outcome  # type: ignore[assignment]
        if suggestion.core_smiles:
            self._core_edit.setText(suggestion.core_smiles)
            self._suggestion_label.setText(_SUGGESTION_TEXT.get(suggestion.state, "") + " " + suggestion.message)
            self._on_update()
        else:
            self._suggestion_label.setText(suggestion.message)

    def _on_update(self) -> None:
        core = self._core_edit.text().strip()
        members = self._ordered_members()
        if not core or not members:
            self._summary.setText("Choose molecules and a core first.")
            return
        self._summary.setText("Working...")
        self._start(lambda: self._analyse(members, core), self._on_analysed)

    def _on_analysed(self, outcome: object) -> None:
        if isinstance(outcome, Exception):
            self._analysis = None
            self._summary.setText(str(outcome))
            self._rebuild_table()
            return
        self._analysis = outcome  # type: ignore[assignment]
        self._method = (self._analysis.toolkit, self._analysis.profile)
        self._rebuild_table()

    # --- the table ---------------------------------------------------------

    def _headers(self) -> list[str]:
        positions = self._analysis.positions if self._analysis else ()
        return ["#", "Name", "Status", *[f"R{p}" for p in positions], "Notes"]

    def _members_for_rows(self) -> list[SeriesMember]:
        return self._ordered_members()

    def _rebuild_table(self) -> None:
        members = self._members_for_rows()
        positions = self._analysis.positions if self._analysis else ()
        headers = self._headers()
        table = self._table
        table.clear()
        table.setColumnCount(len(headers))
        table.setRowCount(len(members))
        table.setHorizontalHeaderLabels(headers)
        keys = ["number", "row_name", "status", *["position"] * len(positions), "notes_column"]
        for column, key in enumerate(keys):
            apply_help_tooltip(table.horizontalHeaderItem(column), _HELP[key])
        for column in (_NUMBER, _NAME, _STATUS):
            table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(len(headers) - 1, QHeaderView.ResizeMode.Stretch)
        for column in range(3, 3 + len(positions)):
            table.setColumnWidth(column, 130)
        rows = {row.member_index: row for row in self._analysis.rows} if self._analysis else {}
        for index, member in enumerate(members):
            table.setItem(index, _NUMBER, QTableWidgetItem(str(index + 1)))
            table.setItem(index, _NAME, QTableWidgetItem(member.name))
            row = rows.get(index)
            if row is None:
                status, drawn = "Not analysed yet", False
            else:
                status, drawn = STATUS_LABELS.get(row.status, row.status), row.status == DECOMPOSED
            table.setItem(index, _STATUS, QTableWidgetItem(status))
            for offset, position in enumerate(positions):
                cell = QTableWidgetItem()
                assignment = row.at(position) if row is not None else None
                if assignment is not None and assignment.empty:
                    cell.setText("H")
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                elif assignment is not None:
                    cell.setData(_GROUP_ROLE, assignment.smiles)
                    cell.setToolTip(assignment.smiles + (f" (joins R{', R'.join(str(a) for a in assignment.anchors)})" if assignment.linked else ""))
                table.setItem(index, 3 + offset, cell)
            table.setItem(index, len(headers) - 1, QTableWidgetItem(self._notes_for(index, member, row)))
            table.setRowHeight(index, _ROW_HEIGHT if drawn else 28)
        self._summary.setText(self._summary_text(members))

    def _notes_for(self, index: int, member: SeriesMember, row) -> str:
        parts: list[str] = []
        if row is not None and row.message:
            parts.append(row.message)
        elif member.problem:
            parts.append(member.problem)
        if member.component_note:
            parts.append(member.component_note)
        live = self._current(member.molecule_uuid)
        if live is None:
            parts.append("This molecule is no longer in the project.")
        elif member.structure_smiles and live != member.structure_smiles:
            parts.append("Edited since it was added; untick and tick it to use the current structure.")
        if row is not None and row.same_groups_as:
            names = ", ".join(self._ordered_members()[i].name for i in row.same_groups_as)
            parts.append(f"Same groups as {names}; the full structures differ.")
        return " ".join(parts)

    def _summary_text(self, members: list[SeriesMember]) -> str:
        if self._analysis is None:
            return "Choose molecules and a core, then Update table." if members else "No molecules chosen."
        lines = [
            f"{self._analysis.decomposed} of {len(members)} split around the core. "
            "The groups are the toolkit's decomposition; where the core has equivalent positions the numbering is its choice."
        ]
        if self._method[0] and self._method != (self._analysis.toolkit, self._analysis.profile):
            lines.append("The saved table was made with other settings, so the grouping may differ.")
        return " ".join(lines)

    # --- export ------------------------------------------------------------

    def export_rows(self) -> tuple[list[str], list[list[object]]]:
        """The table as it is shown: numbers stay numbers, groups are SMILES."""
        headers = self._headers()
        positions = self._analysis.positions if self._analysis else ()
        rows_by_member = {r.member_index: r for r in self._analysis.rows} if self._analysis else {}
        out: list[list[object]] = []
        for index, member in enumerate(self._members_for_rows()):
            row = rows_by_member.get(index)
            status = STATUS_LABELS.get(row.status, row.status) if row is not None else "Not analysed yet"
            cells: list[object] = [index + 1, member.name, status]
            for position in positions:
                assignment = row.at(position) if row is not None else None
                cells.append("" if assignment is None else assignment.text)
            cells.append(self._notes_for(index, member, row))
            out.append(cells)
        return headers, out

    def _copy(self) -> None:
        headers, rows = self.export_rows()
        QGuiApplication.clipboard().setText(rows_to_csv_typed(headers, rows))

    def _save_csv(self) -> None:
        chosen = self._ask_csv_path(self._name_edit.text().strip() or "series")
        if not chosen:
            return
        headers, rows = self.export_rows()
        try:
            write_rows_csv_typed(Path(chosen), headers, rows)
        except OSError as error:
            QMessageBox.critical(self, "CSV not saved", f"The file could not be written.\n\n{error}")

    # --- the result --------------------------------------------------------

    def summary_text(self) -> str:
        return self._summary.text()

    def series(self) -> SeriesModel:
        return SeriesModel(
            uuid=self._uuid,
            display_name=self._name_edit.text().strip() or "Untitled series",
            core_smiles=self._core_edit.text().strip(),
            members=tuple(self._ordered_members()),
            notes=self._notes.toPlainText(),
            method_toolkit=self._method[0],
            method_profile=self._method[1],
        )
