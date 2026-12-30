"""The reaction table window and the way into it from the project tree."""

from __future__ import annotations

import csv
import io
from functools import partial

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from openchem.app.main_window import MainWindow
from openchem.app.session import SessionManager
from openchem.app.settings import Settings
from openchem.bootstrap import build_service_container
from openchem.chem.engine import ChemistryEngine
from openchem.chem.reaction_components import evaluate_reaction
from openchem.domain.project import ProjectModel
from openchem.domain.reaction import PRODUCT, REACTANT, REAGENT, SOLVENT, ReactionModel, ReactionRow
from openchem.events.events import MoleculeSelected, ReactionSelected
from openchem.ui.dialogs import reaction_dialog as module
from openchem.ui.dialogs.reaction_dialog import EQUIVALENTS, MAKE_UP_TO, ReactionDialog

REACTION = ReactionModel(
    display_name="aspirin",
    rows=(
        ReactionRow(REACTANT, "OC(=O)c1ccccc1O", "salicylic acid", amount=2.0, is_basis=True),
        ReactionRow(REAGENT, "CC(=O)OC(C)=O", "acetic anhydride", equivalents=3.0, density=1.08),
        ReactionRow(SOLVENT, "Cc1ccccc1", "toluene", target_concentration=0.5),
        ReactionRow(PRODUCT, "CC(=O)Oc1ccccc1C(=O)O", "aspirin", desired=True, actual_mass=2100, actual_mass_unit="mg"),
        ReactionRow(PRODUCT, "CC(=O)O", "acetic acid"),
    ),
    notes="kept",
)


def _dialog(reaction=REACTION, **kwargs):
    return ReactionDialog(reaction, calculate=partial(evaluate_reaction, ChemistryEngine()), **kwargs)


def _type(dialog, row, column, text):
    dialog._table.item(row, column).setText(text)


def _result(dialog, row, header):
    return dialog._results.item(row, module._RESULT_HEADERS.index(header)).text()


def test_opening_and_saving_changes_nothing(qapp):
    assert _dialog().reaction() == REACTION


def test_the_quantities_are_shown(qapp):
    dialog = _dialog()
    assert _result(dialog, 0, "mmol") == "14.48"
    assert _result(dialog, 0, "Row") == "salicylic acid (limiting)"
    assert "make up to a final volume of 28.96 mL" in _result(dialog, 2, "To measure")
    assert _result(dialog, 3, "Theoretical (g)") == "2.609"
    assert _result(dialog, 3, "Yield (%)") == "80.5"
    text = dialog.summary_text()
    assert "Equation balanced." in text and "Atom economy: 75.0 %" in text
    assert "recovered solvent are not included" in text


def test_typing_recalculates(qapp):
    dialog = _dialog()
    _type(dialog, 0, module._QUANTITY, "4")
    assert _result(dialog, 0, "mmol") == "28.96"
    assert dialog.reaction().rows[0].amount == 4.0


def test_the_unit_decides_what_the_quantity_means(qapp):
    dialog = _dialog()
    dialog._table.cellWidget(1, module._UNIT).setCurrentText("mL")
    row = dialog.reaction().rows[1]
    assert (row.amount, row.unit, row.equivalents) == (3.0, "mL", None)
    dialog._table.cellWidget(1, module._UNIT).setCurrentText(EQUIVALENTS)
    assert dialog.reaction().rows[1].equivalents == 3.0
    assert dialog._table.cellWidget(2, module._UNIT).currentText() == MAKE_UP_TO


def test_there_is_only_one_basis(qapp):
    dialog = _dialog()
    dialog._table.cellWidget(1, module._BASIS).setChecked(True)
    assert [row.is_basis for row in dialog.reaction().rows] == [False, True, False, False, False]


def test_an_unreadable_number_is_named_and_blocks_save(qapp, monkeypatch):
    dialog = _dialog()
    said = []
    monkeypatch.setattr(QMessageBox, "warning", lambda _parent, _title, text: said.append(text))
    _type(dialog, 0, module._QUANTITY, "2,5")
    assert "row 1: quantity '2,5'" in dialog.summary_text()
    assert dialog.reaction().rows[0].amount is None
    dialog.accept()
    assert said and "2,5" in said[0]
    assert dialog.result() != QDialog.DialogCode.Accepted


def test_the_details_belong_to_the_selected_row(qapp):
    dialog = _dialog()
    dialog._table.setCurrentCell(1, module._NAME)
    assert dialog._detail_edits["density"].text() == "1.08"
    dialog._detail_edits["purity"].setText("98")
    dialog._detail_edits["purity"].textEdited.emit("98")
    dialog._table.setCurrentCell(0, module._NAME)
    assert dialog._detail_edits["purity"].text() == ""
    assert [row.purity for row in dialog.reaction().rows[:2]] == [None, 98.0]


def test_a_project_molecule_is_copied_in(qapp):
    dialog = _dialog(None, molecules=(("ethanol", "CCO"),))
    dialog._on_molecule_picked(1)
    assert dialog.reaction().rows[0].smiles == "CCO"
    assert _result(dialog, 0, "Formula") == "C2H6O"


def test_removing_a_row(qapp):
    dialog = _dialog()
    dialog._table.setCurrentCell(1, module._NAME)
    dialog._remove_selected_row()
    assert [row.name for row in dialog.reaction().rows] == ["salicylic acid", "toluene", "aspirin", "acetic acid"]


def test_copy_and_csv_carry_units_and_defuse_a_formula_name(qapp, tmp_path):
    target = tmp_path / "t.csv"
    dialog = _dialog(ask_csv_path=lambda _name: str(target))
    _type(dialog, 0, module._NAME, "=HYPERLINK(1)")
    dialog._copy()
    dialog._save_csv()
    copied = list(csv.reader(io.StringIO(QApplication.clipboard().text())))
    saved = list(csv.reader(io.StringIO(target.read_text(encoding="utf-8-sig"))))
    assert saved == copied
    assert "Mass (g)" in saved[0]
    assert saved[1][1] == "'=HYPERLINK(1)"
    assert float(saved[4][saved[0].index("Yield (%)")]) == pytest.approx(80.5, abs=0.01)


@pytest.fixture
def window(qapp, tmp_path):
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    built = MainWindow(services, settings, SessionManager())
    yield built, services
    built._undo_stack.setClean()
    built.close()


def test_the_tree_lists_opens_and_deletes_a_reaction(window, monkeypatch):
    built, services = window
    project = ProjectModel()
    project.reactions.append(REACTION)
    built._set_project(project)
    molecules, reactions, opened = [], [], []
    services.event_bus.subscribe(MoleculeSelected, lambda e: molecules.append(e.molecule_uuid))
    services.event_bus.subscribe(ReactionSelected, lambda e: reactions.append(e.reaction_uuid))
    explorer = built._project_explorer
    monkeypatch.setattr(explorer, "_on_edit_reaction", opened.append)

    listing = explorer._list
    (item,) = listing.findItems("aspirin  [reaction]", Qt.MatchFlag.MatchExactly)
    listing.setCurrentItem(item)
    assert reactions == [REACTION.uuid] and molecules == []
    assert opened == []
    listing.itemActivated.emit(item)
    assert opened == [REACTION]

    explorer._delete_selected()
    assert project.reactions == []
    built._undo_stack.undo()
    assert project.reactions == [REACTION]


def test_saving_the_window_adds_to_the_project_and_can_be_undone(window, monkeypatch):
    built, _services = window
    project = ProjectModel()
    built._set_project(project)
    monkeypatch.setattr(ReactionDialog, "exec", lambda self: QDialog.DialogCode.Accepted)
    built._edit_reaction(None)
    assert len(project.reactions) == 1
    built._undo_stack.undo()
    assert project.reactions == []
