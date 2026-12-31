"""The solution calculator: make a solution, or dilute a stock. Save keeps it in the project.

Knows no chemistry: `describe` is handed in and turns SMILES into a molar mass.
The quantity being solved for is chosen explicitly; its box shows the answer.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from openchem.domain.reaction_math import RowProperties
from openchem.domain.solution import DILUTE, MAKE, SolutionModel
from openchem.domain.solution_math import solve_dilution, solve_solution
from openchem.domain.units import CONCENTRATION, MASS, VOLUME
from openchem.ui.widgets.help_tooltip import HelpTooltip, apply_help_tooltip

#: quantity -> (label, its units, the one shown first), for the two tabs.
_SOLUTION_FIELDS = {
    "mass": ("Mass", MASS, "g"),
    "concentration": ("Concentration", CONCENTRATION, "mol/L"),
    "volume": ("Final volume", VOLUME, "mL"),
}
#: The same for a dilution.
_DILUTION_FIELDS = {
    "c1": ("Stock concentration (C1)", CONCENTRATION, "mol/L"),
    "v1": ("Stock volume (V1)", VOLUME, "mL"),
    "c2": ("Final concentration (C2)", CONCENTRATION, "mol/L"),
    "v2": ("Final volume (V2)", VOLUME, "mL"),
}


def _help(key: str, text: str) -> HelpTooltip:
    return HelpTooltip(text=text, tier=2, help_id=f"solution.{key}")


#: Help for every control.
_HELP = {
    "tabs": _help("tabs", "Weigh a solid into a volume, or dilute a solution you already have."),
    "molecule": _help("molecule", "Takes the structure of a molecule in the project."),
    "smiles": _help(
        "smiles",
        "Gives the molar mass. The whole structure is weighed, so include a hydrate's water or a salt's "
        "counter-ion.",
    ),
    "molar_mass": _help("molar_mass", "g/mol, typed. Used only when there is no structure."),
    "solve_for": _help("solve_for", "Which quantity to work out from the others."),
    "value": _help("value", "A known quantity. The box being solved for shows the answer."),
    "unit": _help("unit", "The unit of the number beside it; the answer is given in it too."),
    "name": _help("name", "What this is called in the project list. Save keeps it there."),
    "notes": _help("notes", "Anything to keep with it: what dissolved, the temperature, the batch."),
}


class _Solver(QWidget):
    """One equation: a solve-for choice and a value with its unit per quantity."""

    def __init__(self, fields: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._fields = fields
        self.form = QFormLayout(self)
        self.solve_for = QComboBox(self)
        for key, (label, _units, _default) in fields.items():
            self.solve_for.addItem(label, key)
        apply_help_tooltip(self.solve_for, _HELP["solve_for"])
        self.form.addRow("Solve for:", self.solve_for)
        self.edits: dict[str, QLineEdit] = {}
        self.units: dict[str, QComboBox] = {}
        for key, (label, units, default) in fields.items():
            edit = QLineEdit(self)
            apply_help_tooltip(edit, _HELP["value"])
            unit = QComboBox(self)
            unit.addItems(list(units))
            unit.setCurrentText(default)
            apply_help_tooltip(unit, _HELP["unit"])
            row = QHBoxLayout()
            row.addWidget(edit, 1)
            row.addWidget(unit)
            self.form.addRow(f"{label}:", row)
            self.edits[key], self.units[key] = edit, unit
        self.answer = QLabel(self)
        self.answer.setWordWrap(True)
        self.answer.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.form.addRow(self.answer)
        # Connected here so it runs before the window recalculates: an old
        # answer must be gone before anything reads it as a known quantity.
        self.solve_for.currentIndexChanged.connect(self._on_solve_for_changed)
        self._mark_solved()

    def _on_solve_for_changed(self, _index: int) -> None:
        for edit in self.edits.values():
            if edit.isReadOnly():
                edit.clear()
        self._mark_solved()

    def _mark_solved(self) -> None:
        for key, edit in self.edits.items():
            edit.setReadOnly(key == self.solved())

    def load(self, solve_for: str, values: dict, units: dict) -> None:
        """Show stored numbers. A quantity or unit this build does not know is left alone."""
        self.solve_for.setCurrentIndex(max(0, self.solve_for.findData(solve_for)))
        for key, edit in self.edits.items():
            if key in units:
                self.units[key].setCurrentText(units[key])
            if key in values:
                edit.setText(format(values[key], ".15g"))

    def record(self) -> tuple[dict, dict]:
        """The typed numbers in their own units, and the units. Unreadable ones are left out."""
        values = {}
        for key, edit in self.edits.items():
            if key == self.solved():
                continue
            try:
                values[key] = float(edit.text())
            except ValueError:
                pass
        return values, {key: combo.currentText() for key, combo in self.units.items()}

    def solved(self) -> str:
        return str(self.solve_for.currentData())

    def values(self) -> dict[str, float | None]:
        """The known quantities in mol/L and L and g. Raises ValueError naming an unreadable one."""
        values = {}
        for key, (label, units, _default) in self._fields.items():
            text = self.edits[key].text().strip()
            if key == self.solved() or not text:
                continue
            try:
                number = float(text)
            except ValueError:
                raise ValueError(f"cannot read the {label.lower()} '{text}'") from None
            values[key] = number * units[self.units[key].currentText()]
        return values

    def show_answer(self, value: float | None, reason: str) -> None:
        """Put the answer in the solved box, or say why there is none."""
        key = self.solved()
        label, units, _default = self._fields[key]
        if value is None:
            self.edits[key].clear()
            self.answer.setText(reason)
            return
        unit = self.units[key].currentText()
        shown = f"{value / units[unit]:.4g}"
        self.edits[key].setText(shown)
        self.answer.setText(f"{label}: {shown} {unit}")


class SolutionDialog(QDialog):
    """Tools > Solution Calculator."""

    def __init__(
        self,
        record: SolutionModel | None = None,
        *,
        describe: Callable[[str], RowProperties],
        molecules: tuple[tuple[str, str], ...] = (),
        can_save: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Solution Calculator")
        self.resize(520, 480)
        self._describe = describe
        self._uuid = record.uuid if record is not None else str(uuid.uuid4())

        self.solution = _Solver(_SOLUTION_FIELDS)
        self.dilution = _Solver(_DILUTION_FIELDS)

        self.molecule = QComboBox(self.solution)
        self.molecule.addItem("From project...", None)
        for name, smiles in molecules:
            self.molecule.addItem(name, smiles)
        self.molecule.setEnabled(bool(molecules))
        apply_help_tooltip(self.molecule, _HELP["molecule"])
        self.smiles = QLineEdit(self.solution)
        self.smiles.setPlaceholderText("SMILES")
        apply_help_tooltip(self.smiles, _HELP["smiles"])
        self.molar_mass = QLineEdit(self.solution)
        self.molar_mass.setPlaceholderText("g/mol")
        apply_help_tooltip(self.molar_mass, _HELP["molar_mass"])
        self.molar_mass_note = QLabel(self.solution)
        self.molar_mass_note.setWordWrap(True)
        structure = QHBoxLayout()
        structure.addWidget(self.smiles, 1)
        structure.addWidget(self.molecule)
        self.solution.form.insertRow(0, "Structure:", structure)
        self.solution.form.insertRow(1, "Molar mass:", self.molar_mass)
        self.solution.form.insertRow(2, "", self.molar_mass_note)

        self.tabs = QTabWidget(self)
        self.tabs.addTab(self.solution, "Make a solution")
        self.tabs.addTab(self.dilution, "Dilute a stock")
        apply_help_tooltip(self.tabs.tabBar(), _HELP["tabs"])

        self.name = QLineEdit(self)
        self.name.setPlaceholderText("Name it to find it again")
        apply_help_tooltip(self.name, _HELP["name"])
        self.notes = QPlainTextEdit(self)
        self.notes.setFixedHeight(70)
        self.notes.setTabChangesFocus(True)
        apply_help_tooltip(self.notes, _HELP["notes"])
        kept = QFormLayout()
        kept.addRow("Name:", self.name)
        kept.addRow("Notes:", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Close
        )
        buttons.accepted.connect(self.accept)
        # With no project there is nowhere to keep it, so Save is not offered.
        buttons.button(QDialogButtonBox.StandardButton.Save).setVisible(can_save)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs)
        layout.addLayout(kept)
        layout.addWidget(buttons)

        self.molecule.activated.connect(self._on_molecule_picked)
        for solver in (self.solution, self.dilution):
            for edit in solver.edits.values():
                edit.textEdited.connect(self._recalculate)
            for combo in (solver.solve_for, *solver.units.values()):
                combo.currentIndexChanged.connect(self._recalculate)
        self.smiles.textChanged.connect(self._recalculate)
        self.molar_mass.textChanged.connect(self._recalculate)
        if record is not None:
            self._load(record)
        self._recalculate()

    def _load(self, record: SolutionModel) -> None:
        self.name.setText(record.display_name)
        self.notes.setPlainText(record.notes)
        solver = self.dilution if record.kind == DILUTE else self.solution
        self.tabs.setCurrentWidget(solver)
        solver.load(record.solve_for, record.values, record.units)
        self.smiles.setText(record.smiles)
        if record.molar_mass is not None:
            self.molar_mass.setText(format(record.molar_mass, ".15g"))

    def solution_record(self) -> SolutionModel:
        """What the shown tab holds: typed input only, never the answer."""
        solver = self.tabs.currentWidget()
        values, units = solver.record()
        make = solver is self.solution
        smiles = self.smiles.text().strip() if make else ""
        molar_mass = None
        if make and not smiles:
            try:
                molar_mass = float(self.molar_mass.text())
            except ValueError:
                pass
        return SolutionModel(
            uuid=self._uuid,
            display_name=self.name.text().strip() or "Untitled solution",
            kind=MAKE if make else DILUTE,
            solve_for=solver.solved(),
            values=values,
            units=units,
            smiles=smiles,
            molar_mass=molar_mass,
            notes=self.notes.toPlainText(),
        )

    def _unreadable(self) -> list[str]:
        """Typed numbers on the shown tab that Save would otherwise drop."""
        solver = self.tabs.currentWidget()
        problems = []
        try:
            solver.values()
        except ValueError as error:
            problems.append(str(error))
        if solver is self.solution and not self.smiles.text().strip() and self.molar_mass.text().strip():
            try:
                float(self.molar_mass.text())
            except ValueError:
                problems.append(f"cannot read the molar mass '{self.molar_mass.text().strip()}'")
        return problems

    def accept(self) -> None:
        problems = self._unreadable()
        if problems:
            QMessageBox.warning(self, "Solution Calculator", "Not saved: " + "; ".join(problems) + ".")
            return
        super().accept()

    def _on_molecule_picked(self, index: int) -> None:
        smiles = self.molecule.itemData(index)
        if smiles:
            self.smiles.setText(str(smiles))

    def _molar_mass(self) -> tuple[float | None, str]:
        """The molar mass to use, and what to say about where it came from."""
        smiles = self.smiles.text().strip()
        self.molar_mass.setEnabled(not smiles)
        if smiles:
            properties = self._describe(smiles)
            if properties.molar_mass is None:
                return None, properties.problem
            return properties.molar_mass, f"{properties.formula}, {properties.molar_mass:.3f} g/mol"
        text = self.molar_mass.text().strip()
        if not text:
            return None, ""
        try:
            return float(text), "typed"
        except ValueError:
            return None, f"cannot read the molar mass '{text}'"

    def _recalculate(self, *_args) -> None:
        molar_mass, note = self._molar_mass()
        self.molar_mass_note.setText(note)
        for solver in (self.solution, self.dilution):
            try:
                values = solver.values()
                if solver is self.solution:
                    values["molar_mass"] = molar_mass
                    value = solve_solution(solver.solved(), values)
                else:
                    value = solve_dilution(solver.solved(), values)
            except ValueError as error:
                solver.show_answer(None, f"Not worked out: {error}.")
            else:
                solver.show_answer(value, "")
