"""The reaction table window: type the equation, read the quantities.

Knows no chemistry (`tests/test_layering.py`): `calculate` is handed in and
turns a `ReactionModel` into a `ReactionResult`, and project molecules arrive
as `(name, smiles)` pairs, copied into the row so the table does not depend on
the drawing afterwards.

The text a person typed is kept per row and parsed on every change. A number
that cannot be read is named and blocks Save; it is never read as zero.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from openchem.domain.reaction import (
    CATALYST,
    PRODUCT,
    REACTANT,
    REAGENT,
    SOLVENT,
    ReactionModel,
    ReactionRow,
)
from openchem.domain.reaction_math import NOT_ASSESSED, UNBALANCED, Metric, ReactionResult
from openchem.domain.units import AMOUNT, MASS, VOLUME
from openchem.services.table_export_service import rows_to_csv_text, write_rows_csv
from openchem.ui.widgets.help_tooltip import HelpTooltip, apply_help_tooltip

#: Columns of the typed table.
_ROLE, _NAME, _SMILES, _COEFFICIENT, _QUANTITY, _UNIT, _BASIS, _DESIRED = range(8)

#: The two units that are not a mass, amount or volume.
EQUIVALENTS = "equiv"
#: A solvent row: the concentration the basis should end up at.
MAKE_UP_TO = "mol/L final"

#: Every unit the Unit column offers.
_UNITS = (*MASS, *AMOUNT, *VOLUME, EQUIVALENTS, MAKE_UP_TO)

#: What the Role column calls each stored role.
_ROLE_LABELS = {
    REACTANT: "Reactant",
    REAGENT: "Reagent",
    CATALYST: "Catalyst or additive",
    SOLVENT: "Solvent",
    PRODUCT: "Product",
}

#: The typed fields a row keeps as text, with the name used when one is unreadable.
_NUMBERS = {
    "coefficient": "coefficient",
    "quantity": "quantity",
    "purity": "purity",
    "density": "density",
    "concentration": "solution concentration",
    "molar_mass": "molar mass",
    "actual_mass": "actual mass",
}

#: Headers of the computed table and of the exported one.
_RESULT_HEADERS = (
    "Row", "Formula", "Molar mass (g/mol)", "mmol", "Equivalents", "To measure", "Theoretical (g)", "Yield (%)",
    "Notes",
)

#: Columns of the copied and saved table.
_EXPORT_HEADERS = (
    "Role", "Name", "SMILES", "Coefficient", "Quantity", "Unit", "Formula", "Molar mass (g/mol)", "mmol",
    "Equivalents", "Mass (g)", "Volume (mL)", "Make up to (mL)", "Theoretical (g)", "Yield (%)", "Notes",
)


def _help(key: str, text: str) -> HelpTooltip:
    return HelpTooltip(text=text, tier=2, help_id=f"reaction.{key}")


#: Help for every control and column header.
_HELP = {
    "name": _help("name", "What to call this reaction table in the project. A label only."),
    "role": _help(
        "role",
        "Reactant and Reagent are consumed by the equation and can be the limiting reagent. Catalyst or "
        "additive is anything else charged but not written in the equation. Solvent and catalyst take no "
        "part in the balance or atom economy.",
    ),
    "row_name": _help("row_name", "What to call this substance. A label only."),
    "smiles": _help(
        "smiles",
        "The structure, as SMILES. It gives the formula and molar mass, and the whole of it is weighed: a "
        "salt or hydrate counts all its pieces. A copy is stored, so editing a drawing changes nothing here.",
    ),
    "coefficient": _help(
        "coefficient",
        "The number in front of this substance in the equation. The table uses the equation as you write it "
        "and never balances it for you.",
    ),
    "quantity": _help(
        "quantity",
        "How much is used, in the unit beside it. 'equiv' is a molar ratio to the basis row. 'mol/L final' "
        "is for a solvent: make the mixture up to the volume that gives the basis this concentration.",
    ),
    "unit": _help("unit", "Mass, amount or volume; or equivalents, or a solvent's final concentration."),
    "basis": _help("basis", "The one reactant that equivalents and a final concentration are measured against."),
    "desired": _help("desired", "A product you want. Atom economy and the E-factor count only these."),
    "purity": _help(
        "purity", "Weight percent. A weighed amount is corrected by it. Not applied to a solution."
    ),
    "density": _help(
        "density",
        "g/mL of what you measure: the neat liquid, or the SOLUTION if a solution concentration is given. "
        "Never the pure solvent's density for a solution.",
    ),
    "concentration": _help("concentration", "mol/L, when this substance is added as a solution."),
    "molar_mass": _help("molar_mass", "g/mol, only for a row with no structure. Marked as typed."),
    "actual_mass": _help("actual_mass", "What was isolated, for a product. Gives the percent yield."),
    "actual_unit": _help("actual_unit", "The unit of the actual mass."),
    "add": _help("add", "Adds an empty row."),
    "remove": _help("remove", "Removes the selected row."),
    "pick": _help("pick", "Adds a row from a molecule in the project, copying its structure."),
    "computed_row": _help("computed_row", "The row's name, marked when it is the limiting reagent."),
    "formula": _help("formula", "The molecular formula of the whole structure as written."),
    "computed_molar_mass": _help("computed_molar_mass", "Average molar mass, from the structure or as typed."),
    "mmol": _help("mmol", "Millimoles used; for a product, the theoretical amount."),
    "equivalents": _help("equivalents", "Molar ratio to the basis row, not divided by coefficients."),
    "measure": _help("measure", "What to weigh or measure, or the final volume to make the mixture up to."),
    "theoretical": _help("theoretical", "Product mass if the limiting reagent is all converted."),
    "yield": _help("yield", "Actual mass isolated, corrected for purity if given, over the theoretical mass."),
    "notes": _help("notes", "Why a value is blank, and what was not corrected for."),
    "copy": _help("copy", "Copies the table, typed and computed values with their units, as CSV text."),
    "csv": _help("csv", "Saves the same table to a CSV file."),
}


def _number(text: str) -> float | None:
    """The typed number, `None` for a blank. Raises ValueError otherwise."""
    text = text.strip()
    return float(text) if text else None


def _shown(value: float | None) -> str:
    return "" if value is None else format(value, ".15g")


def _blank_row() -> dict:
    return {
        "role": REACTANT, "name": "", "smiles": "", "coefficient": "1", "quantity": "", "unit": "g",
        "basis": False, "desired": False, "purity": "", "density": "", "concentration": "", "molar_mass": "",
        "actual_mass": "", "actual_unit": "g",
    }


def _state_of(row: ReactionRow) -> dict:
    """The fields of a stored row as the text a person would see."""
    if row.equivalents is not None:
        quantity, unit = row.equivalents, EQUIVALENTS
    elif row.target_concentration is not None:
        quantity, unit = row.target_concentration, MAKE_UP_TO
    else:
        quantity, unit = row.amount, row.unit
    return {
        "role": row.role, "name": row.name, "smiles": row.smiles, "coefficient": _shown(row.coefficient),
        "quantity": _shown(quantity), "unit": unit, "basis": row.is_basis, "desired": row.desired,
        "purity": _shown(row.purity), "density": _shown(row.density),
        "concentration": _shown(row.concentration), "molar_mass": _shown(row.molar_mass),
        "actual_mass": _shown(row.actual_mass), "actual_unit": row.actual_mass_unit,
    }


def _row_of(state: dict) -> tuple[ReactionRow, list[str]]:
    """The row to store, and the names of the numbers that could not be read."""
    values, unreadable = {}, []
    for key, label in _NUMBERS.items():
        try:
            values[key] = _number(state[key])
        except ValueError:
            values[key] = None
            unreadable.append(f"{label} '{state[key].strip()}'")
    quantity, unit = values.pop("quantity"), state["unit"]
    amount = equivalents = target = None
    if unit == EQUIVALENTS:
        equivalents, unit = quantity, "g"
    elif unit == MAKE_UP_TO:
        target, unit = quantity, "g"
    else:
        amount = quantity
    row = ReactionRow(
        role=state["role"], smiles=state["smiles"].strip(), name=state["name"].strip(), amount=amount,
        unit=unit, equivalents=equivalents, target_concentration=target, actual_mass_unit=state["actual_unit"],
        is_basis=state["basis"], desired=state["desired"], **values,
    )
    return row, unreadable


class ReactionDialog(QDialog):
    """A new reaction table, or one already in the project."""

    def __init__(
        self,
        reaction: ReactionModel | None = None,
        *,
        calculate: Callable[[ReactionModel], ReactionResult],
        molecules: tuple[tuple[str, str], ...] = (),
        ask_csv_path: Callable[[str], str] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Reaction Table")
        self.resize(1100, 780)
        self._calculate = calculate
        self._ask_csv_path = ask_csv_path
        self._uuid = reaction.uuid if reaction is not None else str(uuid.uuid4())
        self._notes = reaction.notes if reaction is not None else ""
        self._rows: list[dict] = []
        self._unreadable: list[str] = []
        self._result: ReactionResult | None = None
        self._filling = False

        self._name_edit = QLineEdit(self)
        self._name_edit.setPlaceholderText("Aspirin, step 2, ...")
        apply_help_tooltip(self._name_edit, _HELP["name"])

        self._table = QTableWidget(0, 8, self)
        self._table.setHorizontalHeaderLabels(
            ["Role", "Name", "SMILES", "Coefficient", "Quantity", "Unit", "Basis", "Desired"]
        )
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.horizontalHeader().setSectionResizeMode(_SMILES, QHeaderView.ResizeMode.Stretch)
        self._table.setColumnWidth(_UNIT, 130)
        for column, key in enumerate(
            ("role", "row_name", "smiles", "coefficient", "quantity", "unit", "basis", "desired")
        ):
            apply_help_tooltip(self._table.horizontalHeaderItem(column), _HELP[key])
        self._table.itemChanged.connect(self._on_item_changed)
        self._table.currentCellChanged.connect(self._on_current_cell_changed)

        self._add_button = self._button("Add row", "add", self._add_blank_row)
        self._remove_button = self._button("Remove", "remove", self._remove_selected_row)
        self._pick_combo = QComboBox(self)
        self._pick_combo.addItem("Add from project...", None)
        for display_name, smiles in molecules:
            self._pick_combo.addItem(display_name, smiles)
        self._pick_combo.setEnabled(bool(molecules))
        apply_help_tooltip(self._pick_combo, _HELP["pick"])
        self._pick_combo.activated.connect(self._on_molecule_picked)

        self._details = QGroupBox("Selected row", self)
        details = QFormLayout()
        self._detail_edits: dict[str, QLineEdit] = {}
        for key, label in (
            ("purity", "Purity (%):"),
            ("density", "Density (g/mL):"),
            ("concentration", "Solution concentration (mol/L):"),
            ("molar_mass", "Molar mass, if no structure (g/mol):"),
            ("actual_mass", "Actual mass isolated:"),
        ):
            edit = QLineEdit(self._details)
            apply_help_tooltip(edit, _HELP[key])
            edit.textEdited.connect(self._on_detail_edited)
            self._detail_edits[key] = edit
            details.addRow(label, edit)
        self._actual_unit = QComboBox(self._details)
        self._actual_unit.addItems(list(MASS))
        apply_help_tooltip(self._actual_unit, _HELP["actual_unit"])
        self._actual_unit.activated.connect(self._on_detail_edited)
        details.addRow("Actual mass unit:", self._actual_unit)
        self._details.setLayout(details)

        self._results = QTableWidget(0, len(_RESULT_HEADERS), self)
        self._results.setHorizontalHeaderLabels(list(_RESULT_HEADERS))
        for column, key in enumerate(
            ("computed_row", "formula", "computed_molar_mass", "mmol", "equivalents", "measure", "theoretical",
             "yield", "notes")
        ):
            apply_help_tooltip(self._results.horizontalHeaderItem(column), _HELP[key])
        self._results.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._results.horizontalHeader().setSectionResizeMode(
            len(_RESULT_HEADERS) - 1, QHeaderView.ResizeMode.Stretch
        )

        self._summary = QLabel(self)
        self._summary.setWordWrap(True)
        self._summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self._copy_button = self._button("Copy", "copy", self._copy)
        self._csv_button = self._button("Save CSV...", "csv", self._save_csv)
        self._csv_button.setVisible(ask_csv_path is not None)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        top = QFormLayout()
        top.addRow("Name:", self._name_edit)
        actions = QHBoxLayout()
        actions.addWidget(self._add_button)
        actions.addWidget(self._remove_button)
        actions.addWidget(self._pick_combo)
        actions.addStretch(1)
        actions.addWidget(self._copy_button)
        actions.addWidget(self._csv_button)
        lower = QHBoxLayout()
        lower.addWidget(self._details)
        lower.addWidget(self._summary, 1, Qt.AlignmentFlag.AlignTop)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(QLabel("What you enter", self))
        layout.addWidget(self._table, 1)
        layout.addLayout(actions)
        layout.addWidget(QLabel("What follows from it", self))
        layout.addWidget(self._results, 1)
        layout.addLayout(lower)
        layout.addWidget(buttons)

        if reaction is not None:
            self._name_edit.setText(reaction.display_name)
            for row in reaction.rows:
                self._append_row(_state_of(row))
        if self._rows:
            self._table.setCurrentCell(0, _NAME)
        self._show_details()
        self._recalculate()

    def _button(self, label: str, key: str, slot) -> QPushButton:
        button = QPushButton(label, self)
        button.setAutoDefault(False)
        apply_help_tooltip(button, _HELP[key])
        button.clicked.connect(slot)
        return button

    # --- the typed table ---------------------------------------------------

    def _append_row(self, state: dict) -> None:
        row = len(self._rows)
        self._rows.append(state)
        self._filling = True
        self._table.insertRow(row)
        for column, key in ((_NAME, "name"), (_SMILES, "smiles"), (_COEFFICIENT, "coefficient"),
                            (_QUANTITY, "quantity")):
            self._table.setItem(row, column, QTableWidgetItem(state[key]))
        role = QComboBox(self._table)
        for value, label in _ROLE_LABELS.items():
            role.addItem(label, value)
        if state["role"] not in _ROLE_LABELS:
            role.addItem(state["role"], state["role"])
        role.setCurrentIndex(role.findData(state["role"]))
        unit = QComboBox(self._table)
        unit.addItems(list(_UNITS))
        if state["unit"] not in _UNITS:
            unit.addItem(state["unit"])
        unit.setCurrentText(state["unit"])
        for column, widget, key in ((_ROLE, role, "role"), (_UNIT, unit, "unit")):
            apply_help_tooltip(widget, _HELP[key])
            widget.currentIndexChanged.connect(self._on_choice_changed)
            self._table.setCellWidget(row, column, widget)
        for column, key in ((_BASIS, "basis"), (_DESIRED, "desired")):
            box = QCheckBox(self._table)
            box.setChecked(state[key])
            apply_help_tooltip(box, _HELP[key])
            box.toggled.connect(self._on_choice_changed)
            self._table.setCellWidget(row, column, box)
        self._filling = False

    def _add_blank_row(self) -> None:
        self._append_row(_blank_row())
        self._table.setCurrentCell(len(self._rows) - 1, _NAME)
        self._recalculate()

    def _remove_selected_row(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            return
        del self._rows[row]
        self._filling = True
        self._table.removeRow(row)
        self._filling = False
        self._show_details()
        self._recalculate()

    def _on_molecule_picked(self, index: int) -> None:
        smiles = self._pick_combo.itemData(index)
        if not smiles:
            return
        self._append_row({**_blank_row(), "name": self._pick_combo.itemText(index), "smiles": str(smiles)})
        self._pick_combo.setCurrentIndex(0)
        self._table.setCurrentCell(len(self._rows) - 1, _NAME)
        self._recalculate()

    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        if self._filling:
            return
        key = {_NAME: "name", _SMILES: "smiles", _COEFFICIENT: "coefficient", _QUANTITY: "quantity"}[item.column()]
        self._rows[item.row()][key] = item.text()
        self._recalculate()

    def _on_choice_changed(self, _value=None) -> None:
        if self._filling:
            return
        for row, state in enumerate(self._rows):
            state["role"] = self._table.cellWidget(row, _ROLE).currentData()
            state["unit"] = self._table.cellWidget(row, _UNIT).currentText()
            basis = self._table.cellWidget(row, _BASIS)
            state["desired"] = self._table.cellWidget(row, _DESIRED).isChecked()
            if basis.isChecked() and not state["basis"]:
                self._take_basis(row)
            state["basis"] = basis.isChecked()
        self._recalculate()

    def _take_basis(self, chosen: int) -> None:
        """There is one basis: ticking a row unticks the others."""
        self._filling = True
        for row, state in enumerate(self._rows):
            if row != chosen:
                state["basis"] = False
                self._table.cellWidget(row, _BASIS).setChecked(False)
        self._filling = False

    # --- the selected row's details ----------------------------------------

    def _on_current_cell_changed(self, row: int, _column: int, previous: int, _previous_column: int) -> None:
        if row != previous and not self._filling:
            self._show_details()

    def _show_details(self) -> None:
        row = self._table.currentRow()
        known = 0 <= row < len(self._rows)
        self._details.setEnabled(known)
        for key, edit in self._detail_edits.items():
            edit.setText(self._rows[row][key] if known else "")
        self._actual_unit.setCurrentText(self._rows[row]["actual_unit"] if known else "g")

    def _on_detail_edited(self, _value=None) -> None:
        row = self._table.currentRow()
        if not 0 <= row < len(self._rows):
            return
        for key, edit in self._detail_edits.items():
            self._rows[row][key] = edit.text()
        self._rows[row]["actual_unit"] = self._actual_unit.currentText()
        self._recalculate()

    # --- what follows ------------------------------------------------------

    def _recalculate(self) -> None:
        self._unreadable = []
        rows = []
        for index, state in enumerate(self._rows):
            row, unreadable = _row_of(state)
            rows.append(row)
            self._unreadable += [f"row {index + 1}: {what}" for what in unreadable]
        self._result = self._calculate(ReactionModel(uuid=self._uuid, rows=tuple(rows)))
        self._results.setRowCount(len(rows))
        for index, cells in enumerate(self._result_cells()):
            for column, text in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setToolTip(text)
                self._results.setItem(index, column, item)
        self._results.resizeColumnsToContents()
        self._results.resizeRowsToContents()
        self._summary.setText("\n".join(self._summary_lines()))

    def _result_cells(self) -> list[list[str]]:
        cells = []
        for index, row in enumerate(self._result.rows):
            state = self._rows[index]
            mass = "" if row.molar_mass is None else f"{row.molar_mass:.3f}" + (" (typed)" if row.molar_mass_typed else "")
            if row.final_volume is not None:
                measure = f"make up to a final volume of {row.final_volume * 1000:.4g} mL"
            else:
                parts = []
                if row.mass is not None:
                    parts.append(f"{row.mass:.4g} g")
                if row.volume is not None:
                    parts.append(f"{row.volume * 1000:.4g} mL")
                measure = " / ".join(parts)
            theoretical = "" if row.theoretical_mass is None else f"{row.theoretical_mass:.4g}"
            label = state["name"].strip() or f"row {index + 1}"
            if index in self._result.limiting:
                label += " (limiting)"
            cells.append([
                label, row.formula, mass,
                "" if (moles := row.moles if row.moles is not None else row.theoretical_moles) is None
                else f"{moles * 1000:.4g}",
                "" if row.equivalents is None else f"{row.equivalents:.3g}",
                measure, theoretical,
                "" if row.yield_percent is None else f"{row.yield_percent:.1f}",
                self._why(index),
            ])
        return cells

    def _why(self, index: int) -> str:
        """The distinct reasons behind this row's blanks, and its notes."""
        row = self._result.rows[index]
        if self._rows[index]["role"] == PRODUCT:
            keys = ("molar_mass", "theoretical_moles", "theoretical_mass")
            if self._rows[index]["actual_mass"].strip():
                keys += ("yield_percent",)
        else:
            keys = ("molar_mass", "moles", "mass", "final_volume")
            # A missing density only matters when there is no mass to weigh.
            if row.mass is None:
                keys += ("volume",)
        reasons = [row.reasons[key] for key in keys if row.reasons.get(key)]
        return "; ".join(dict.fromkeys([*reasons, *row.notes]))

    def _summary_lines(self) -> list[str]:
        result = self._result
        lines = [f"Cannot read {what}." for what in self._unreadable]
        if not self._rows:
            return lines + ["No rows yet."]
        if result.limiting:
            names = [self._rows[i]["name"].strip() or f"row {i + 1}" for i in result.limiting]
            lines.append("Limiting reagent: " + ", ".join(names))
        else:
            lines.append(f"Limiting reagent: {result.limiting_reason}")
        balance = result.balance
        if balance.status == UNBALANCED:
            off = ", ".join(f"{key} {value:+g}" for key, value in balance.differences.items())
            lines.append(f"WARNING: the equation is unbalanced (products minus reactants: {off}).")
        elif balance.status == NOT_ASSESSED:
            lines.append(f"Balance not assessed: {balance.reason}")
        else:
            lines.append("Equation balanced.")
        lines.append("Atom economy: " + _metric(result.atom_economy, "{:.1f} %"))
        lines.append("E-factor with solvent: " + _metric(result.e_factor_with_solvent, "{:.2f}"))
        lines.append("E-factor without solvent: " + _metric(result.e_factor_without_solvent, "{:.2f}"))
        lines.append(
            "E-factor assumes everything listed except the desired product is waste. Work-up materials and "
            "recovered solvent are not included."
        )
        return lines

    # --- export ------------------------------------------------------------

    def export_rows(self) -> list[list[str]]:
        """Typed and computed values, one row each, then the summary."""
        rows = []
        for index, computed in enumerate(self._result.rows):
            state = self._rows[index]
            moles = computed.moles if computed.moles is not None else computed.theoretical_moles
            rows.append([
                _ROLE_LABELS.get(state["role"], state["role"]), state["name"], state["smiles"],
                state["coefficient"], state["quantity"], state["unit"], computed.formula,
                _shown(computed.molar_mass), _shown(None if moles is None else moles * 1000),
                _shown(computed.equivalents), _shown(computed.mass),
                _shown(None if computed.volume is None else computed.volume * 1000),
                _shown(None if computed.final_volume is None else computed.final_volume * 1000),
                _shown(computed.theoretical_mass), _shown(computed.yield_percent), self._why(index),
            ])
        blank = [""] * len(_EXPORT_HEADERS)
        rows.append(list(blank))
        rows += [[line, *blank[1:]] for line in self._summary_lines()]
        return rows

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(rows_to_csv_text(list(_EXPORT_HEADERS), self.export_rows()))

    def _save_csv(self) -> None:
        chosen = self._ask_csv_path(self._name_edit.text().strip() or "reaction")
        if not chosen:
            return
        try:
            write_rows_csv(Path(chosen), list(_EXPORT_HEADERS), self.export_rows())
        except OSError as error:
            QMessageBox.critical(self, "CSV not saved", f"The file could not be written.\n\n{error}")

    # --- the result --------------------------------------------------------

    def accept(self) -> None:
        if self._unreadable:
            QMessageBox.warning(self, "Reaction Table", "Cannot read:\n\n" + "\n".join(self._unreadable))
            return
        super().accept()

    def summary_text(self) -> str:
        return self._summary.text()

    def reaction(self) -> ReactionModel:
        return ReactionModel(
            uuid=self._uuid,
            display_name=self._name_edit.text().strip() or "Untitled reaction",
            rows=tuple(_row_of(state)[0] for state in self._rows),
            notes=self._notes,
        )


def _metric(metric: Metric, form: str) -> str:
    if metric.value is None:
        return metric.reason
    return form.format(metric.value) + (f" ({metric.label})" if metric.label else "")
