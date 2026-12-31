"""The solution calculator: its arithmetic and its window."""

from __future__ import annotations

import json
from functools import partial

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QMessageBox

from openchem.app.main_window import MainWindow
from openchem.app.session import SessionManager
from openchem.app.settings import Settings
from openchem.bootstrap import build_service_container
from openchem.chem.engine import ChemistryEngine
from openchem.chem.reaction_components import describe
from openchem.domain.project import ProjectModel
from openchem.domain.solution import DILUTE, SolutionModel
from openchem.domain.solution_math import solve_dilution, solve_solution
from openchem.events.events import MoleculeSelected, SolutionSelected
from openchem.ui.dialogs.solution_dialog import SolutionDialog

#: 250 mL of 0.1 mol/L sodium chloride (58.443 g/mol) takes 1.461075 g.
NACL = {"mass": 1.461075, "concentration": 0.1, "volume": 0.25, "molar_mass": 58.443}
#: 100 mL of 0.1 mol/L from a 1 mol/L stock takes 10 mL of it.
DILUTION = {"c1": 1.0, "v1": 0.01, "c2": 0.1, "v2": 0.1}


@pytest.mark.parametrize("quantity", ["mass", "concentration", "volume"])
def test_each_quantity_of_a_solution_follows_from_the_others(quantity):
    known = {key: value for key, value in NACL.items() if key != quantity}
    assert solve_solution(quantity, known) == pytest.approx(NACL[quantity])


@pytest.mark.parametrize("quantity", ["c1", "v1", "c2", "v2"])
def test_each_quantity_of_a_dilution_follows_from_the_others(quantity):
    known = {key: value for key, value in DILUTION.items() if key != quantity}
    assert solve_dilution(quantity, known) == pytest.approx(DILUTION[quantity])


@pytest.mark.parametrize(
    "change, said",
    [({"volume": None}, "volume is needed"), ({"volume": 0.0}, "above zero"), ({"volume": -1.0}, "above zero"),
     ({"molar_mass": float("nan")}, "above zero")],
)
def test_a_missing_or_impossible_value_is_refused(change, said):
    with pytest.raises(ValueError, match=said):
        solve_solution("mass", {**NACL, **change})


def test_concentrating_is_not_a_dilution():
    with pytest.raises(ValueError, match="not a dilution"):
        solve_dilution("v1", {"c1": 0.1, "c2": 1.0, "v2": 0.1})
    # The same strength is allowed: nothing is added.
    assert solve_dilution("v1", {"c1": 0.1, "c2": 0.1, "v2": 0.1}) == pytest.approx(0.1)


def _dialog(**kwargs):
    return SolutionDialog(describe=partial(describe, ChemistryEngine()), **kwargs)


def _type(solver, key, text):
    solver.edits[key].setText(text)
    solver.edits[key].textEdited.emit(text)


def test_the_window_solves_for_a_mass_from_a_project_molecule(qapp):
    dialog = _dialog(molecules=(("salt", "[Na+].[Cl-]"),))
    dialog.molecule.setCurrentIndex(1)
    dialog.molecule.activated.emit(1)
    _type(dialog.solution, "concentration", "0.1")
    _type(dialog.solution, "volume", "250")
    assert dialog.solution.edits["mass"].text() == "1.461"
    assert dialog.solution.edits["mass"].isReadOnly()
    assert not dialog.molar_mass.isEnabled()
    assert "ClNa" in dialog.molar_mass_note.text()
    dialog.solution.units["mass"].setCurrentText("mg")
    assert dialog.solution.answer.text() == "Mass: 1461 mg"


def test_changing_what_is_solved_for_clears_the_old_answer(qapp):
    dialog = _dialog()
    dialog.molar_mass.setText("58.443")
    _type(dialog.solution, "concentration", "0.1")
    _type(dialog.solution, "volume", "250")
    dialog.solution.solve_for.setCurrentIndex(2)
    assert dialog.solution.edits["mass"].text() == ""
    assert "mass is needed" in dialog.solution.answer.text()


def test_the_window_dilutes(qapp):
    dialog = _dialog()
    dialog.dilution.solve_for.setCurrentIndex(1)
    for key, text in (("c1", "1"), ("c2", "0.1"), ("v2", "100")):
        _type(dialog.dilution, key, text)
    assert dialog.dilution.answer.text() == "Stock volume (V1): 10 mL"


def test_an_unreadable_number_is_named(qapp):
    dialog = _dialog()
    dialog.molar_mass.setText("58,4")
    assert "58,4" in dialog.molar_mass_note.text()
    _type(dialog.solution, "volume", "2,5")
    assert "2,5" in dialog.solution.answer.text()
    assert dialog.solution.edits["mass"].text() == ""


def test_the_tools_menu_window_has_the_engine(qapp, tmp_path):
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    window = MainWindow(services, settings, SessionManager())
    try:
        dialog = window._solution_dialog(None)
        dialog.smiles.setText("CCO")
        assert "C2H6O" in dialog.molar_mass_note.text()
    finally:
        window.close()


SAVED = SolutionModel(
    display_name="brine", solve_for="mass", values={"concentration": 100.0, "volume": 250.0},
    units={"mass": "mg", "concentration": "mmol/L", "volume": "mL"}, smiles="[Na+].[Cl-]",
    notes="clear at 20 C\nsecond line",
)
STOCK = SolutionModel(
    display_name="buffer", kind=DILUTE, solve_for="v1", values={"c1": 1.0, "c2": 0.1, "v2": 100.0},
    units={"c1": "mol/L", "v1": "mL", "c2": "mol/L", "v2": "mL"},
)


@pytest.mark.parametrize("record", [SAVED, STOCK], ids=["solution", "dilution"])
def test_opening_and_saving_changes_nothing_and_the_answer_returns(qapp, record):
    dialog = _dialog(record=record)
    assert dialog.solution_record() == record
    solver = dialog.tabs.currentWidget()
    assert solver.answer.text() == {"brine": "Mass: 1461 mg", "buffer": "Stock volume (V1): 10 mL"}[record.display_name]


def test_an_unreadable_number_blocks_save(qapp, monkeypatch):
    said = []
    monkeypatch.setattr(QMessageBox, "warning", lambda _parent, _title, text: said.append(text))
    dialog = _dialog(record=SAVED)
    _type(dialog.solution, "volume", "2,5")
    dialog.accept()
    assert said and "2,5" in said[0]
    assert dialog.result() != QDialog.DialogCode.Accepted


def test_saved_solutions_are_in_the_project_file():
    project = ProjectModel(name="p")
    assert "solutions" not in project.to_dict()
    project.solutions += [SAVED, STOCK]
    loaded = ProjectModel.from_dict(json.loads(json.dumps(project.to_dict())))
    assert loaded.solutions == [SAVED, STOCK]


def test_saving_lists_it_in_the_tree_and_it_can_be_opened_deleted_and_undone(qapp, tmp_path, monkeypatch):
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    window = MainWindow(services, settings, SessionManager())
    try:
        project = ProjectModel()
        window._set_project(project)

        def fill_and_save(dialog):
            dialog.name.setText("brine")
            return QDialog.DialogCode.Accepted

        monkeypatch.setattr(SolutionDialog, "exec", fill_and_save)
        window._edit_solution(None)
        (record,) = project.solutions
        molecules, selected, opened = [], [], []
        services.event_bus.subscribe(MoleculeSelected, lambda e: molecules.append(e.molecule_uuid))
        services.event_bus.subscribe(SolutionSelected, lambda e: selected.append(e.solution_uuid))
        explorer = window._project_explorer
        monkeypatch.setattr(explorer, "_on_edit_solution", opened.append)
        (item,) = explorer._list.findItems("brine  [solution]", Qt.MatchFlag.MatchExactly)
        explorer._list.setCurrentItem(item)
        assert selected == [record.uuid] and molecules == []
        explorer._list.itemActivated.emit(item)
        assert opened == [record]
        explorer._delete_selected()
        assert project.solutions == []
        window._undo_stack.undo()
        assert project.solutions == [record]
        window._undo_stack.undo()
        assert project.solutions == []
    finally:
        window._undo_stack.setClean()
        window.close()
