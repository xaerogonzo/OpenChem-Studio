"""Series analysis: the decomposition, its edge cases, the saved document, the window and the tree.

The fixtures are worked by hand. A phenol with an ortho, meta or para group is a core of `Oc1ccccc1`, whose four free
ring positions the toolkit numbers R1 to R4 around the ring, starting beside the oxygen.
"""

from __future__ import annotations

import csv
import io
import json

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog

from openchem.app.main_window import MainWindow
from openchem.app.session import SessionManager
from openchem.app.settings import Settings
from openchem.bootstrap import build_service_container
from openchem.chem import series_analysis as sa
from openchem.chem.engine import ChemistryEngine
from openchem.commands.series_commands import DeleteSeriesCommand, SaveSeriesCommand
from openchem.domain import series as sd
from openchem.domain.molecule import MoleculeModel
from openchem.domain.project import ProjectModel
from openchem.events.base import EventBus
from openchem.events.events import MoleculeSelected, SeriesSelected
from openchem.services.table_export_service import rows_to_csv_typed
from openchem.ui.dialogs.series_dialog import SeriesDialog

PHENOL = "Oc1ccccc1"


@pytest.fixture(scope="module")
def engine() -> ChemistryEngine:
    return ChemistryEngine()


def molecule(engine: ChemistryEngine, name: str, smiles: str) -> MoleculeModel:
    model = MoleculeModel(display_name=name)
    engine.set_structure_from_smiles(model, smiles)
    return model


def held(name: str, smiles: str) -> MoleculeModel:
    """A molecule the application keeps but the toolkit's strict reader refuses (a hypervalent centre)."""
    from rdkit import Chem

    model = MoleculeModel(display_name=name)
    model.molblock = Chem.MolToMolBlock(Chem.MolFromSmiles(smiles, sanitize=False), kekulize=False)
    return model


def members(engine: ChemistryEngine, *named: tuple[str, str]) -> list[sd.SeriesMember]:
    out = []
    for name, smiles in named:
        model = held(name, smiles) if name == "hypervalent" else molecule(engine, name, smiles)
        out.append(sa.prepare_member(engine, model))
    return out


def table(analysis: sd.SeriesAnalysis) -> list[list[str]]:
    """Each row as the text of its groups at positions 1..n ('' for a row with none)."""
    return [
        [row.at(p).text if row.at(p) is not None else "" for p in analysis.positions] for row in analysis.rows
    ]


# --- the decomposition, by hand ---------------------------------------------------------------------------------


def test_a_phenol_series_has_the_groups_worked_out_by_hand(engine):
    found = members(
        engine, ("phenol", PHENOL), ("4-chloro", "Oc1ccc(Cl)cc1"), ("3-methyl", "Oc1cccc(C)c1"), ("2,6-dichloro", "Oc1c(Cl)cccc1Cl")
    )
    analysis = sa.analyse(found, PHENOL)
    assert analysis.positions == (1, 2, 3, 4)
    assert [row.status for row in analysis.rows] == [sd.DECOMPOSED] * 4
    assert table(analysis) == [
        ["H", "H", "H", "H"],
        ["H", "*Cl", "H", "H"],
        ["H", "H", "*C", "H"],
        ["*Cl", "H", "H", "*Cl"],
    ]


def test_a_position_nobody_uses_is_not_a_position_of_the_series(engine):
    found = members(engine, ("2-chloro", "Oc1ccccc1Cl"), ("2-methyl", "Oc1ccccc1C"))
    analysis = sa.analyse(found, PHENOL)
    assert analysis.positions == (1,)
    assert table(analysis) == [["*Cl"], ["*C"]]


def test_a_position_marked_on_the_core_stays_even_when_every_member_is_bare_there(engine):
    # The toolkit's default deletes it, taking the column (and every pair made from it) with it.
    found = members(engine, ("2-chloro", "Oc1ccccc1Cl"), ("2-methyl", "Oc1ccccc1C"))
    analysis = sa.analyse(found, "Oc1c([*:1])cccc1[*:2]")
    assert analysis.positions == (1, 2)
    assert table(analysis) == [["*Cl", "H"], ["*C", "H"]]
    assert [row.at(2).empty for row in analysis.rows] == [True, True]


def test_every_member_has_a_row_and_a_failure_never_stops_the_others(engine):
    found = members(
        engine,
        ("phenol", PHENOL),
        ("ethanol", "CCO"),
        ("hypervalent", "FCl(F)F"),
        ("4-chloro", "Oc1ccc(Cl)cc1"),
    )
    analysis = sa.analyse(found, PHENOL)
    assert [row.member_index for row in analysis.rows] == [0, 1, 2, 3]
    statuses = [row.status for row in analysis.rows]
    assert statuses[0] == sd.DECOMPOSED and statuses[3] == sd.DECOMPOSED
    assert statuses[1] == sd.NO_CORE
    # Whatever the toolkit does with ClF3, it is that member's status and its row exists.
    assert statuses[2] in (sd.UNREPRESENTABLE, sd.UNPARSEABLE) and analysis.rows[2].message
    # An unmatched molecule in the middle did not shift the rows after it.
    assert table(analysis)[0] == ["H"] and table(analysis)[3] == ["*Cl"]


def test_a_non_decomposed_row_has_no_groups_and_is_never_shown_as_bare(engine):
    analysis = sa.analyse(members(engine, ("ethanol", "CCO"), ("phenol", PHENOL)), PHENOL)
    assert analysis.rows[0].assignments == ()
    assert analysis.rows[0].message


def test_a_group_joining_the_core_twice_is_one_assignment(engine):
    analysis = sa.analyse(members(engine, ("indanol", "Oc1ccc2c(c1)CCC2")), PHENOL)
    (row,) = analysis.rows
    linked = [a for a in row.assignments if a.linked]
    assert len(linked) == 1 and len(linked[0].anchors) == 2
    first, second = linked[0].anchors
    assert row.at(first) is row.at(second)


def test_a_salt_is_decomposed_on_its_organic_species_and_keeps_its_full_structure(engine):
    (member,) = members(engine, ("sodium phenolate", "[Na+].[O-]c1ccccc1"))
    assert "Na" in member.structure_smiles
    assert member.decomposition_smiles == "Oc1ccccc1"
    assert "parent compound" in member.component_note
    (row,) = sa.analyse([member], PHENOL).rows
    assert row.status == sd.DECOMPOSED and all(a.empty for a in row.assignments)


def test_members_with_identical_groups_are_flagged_not_merged(engine):
    found = members(engine, ("L-alanine", "N[C@@H](C)C(=O)O"), ("D-alanine", "N[C@H](C)C(=O)O"))
    analysis = sa.analyse(found, "NCC(=O)O")
    assert [row.same_groups_as for row in analysis.rows] == [(1,), (0,)]


def test_a_symmetric_core_gives_the_same_table_whatever_the_order(engine):
    named = [("a", "Clc1ccc(C)cc1"), ("b", "Cc1ccc(Cl)cc1"), ("c", "Clc1cccc(C)c1"), ("d", PHENOL)]
    forward = table(sa.analyse(members(engine, *named), "c1ccccc1"))
    backward = table(sa.analyse(members(engine, *reversed(named)), "c1ccccc1"))
    assert forward == list(reversed(backward))


def test_the_decomposition_settings_are_the_ones_named(engine):
    params = sa._parameters()
    assert params.removeAllHydrogenRGroups is False
    assert params.removeAllHydrogenRGroupsAndLabels is False
    assert params.doTautomers is False and params.doEnumeration is False
    assert sa.DECOMPOSITION_PROFILE_ID == "rgd-1"


def test_an_unreadable_core_is_refused(engine):
    with pytest.raises(ValueError):
        sa.analyse(members(engine, ("phenol", PHENOL)), "not a structure")


def test_a_member_that_cannot_be_read_keeps_a_row_with_the_reason(engine):
    broken = sd.SeriesMember("u", "broken", structure_smiles="x", decomposition_smiles="not smiles ((")
    (row,) = sa.analyse([broken], PHENOL).rows
    assert row.status == sd.UNPARSEABLE


def test_two_hundred_members_decompose(engine):
    substituents = ["F", "Cl", "Br", "C", "CC", "CCC", "OC", "N", "C#N", "C(F)(F)F"]
    smiles = [f"Oc1ccc({a})cc1" for a in substituents] * 20
    found = [sa.prepare_member(engine, molecule(engine, f"m{i}", s)) for i, s in enumerate(smiles)]
    assert len(found) == sd.MAX_MEMBERS
    analysis = sa.analyse(found, PHENOL)
    assert analysis.decomposed == 200


# --- suggesting a core --------------------------------------------------------------------------------------------


def test_a_shared_core_is_suggested_as_a_structure_not_a_query():
    suggestion = sa.suggest_core(["Oc1ccccc1", "Oc1ccc(Cl)cc1", "Oc1cccc(C)c1"])
    assert suggestion.state == sd.CORE_COMPLETE
    assert suggestion.core_smiles == "Oc1ccccc1"
    assert suggestion.query.startswith("[#8")  # the pattern is kept for the record, never as the core


def test_nothing_in_common_is_not_a_timeout():
    suggestion = sa.suggest_core(["CCO", "c1ccccc1"])
    assert suggestion.state == sd.CORE_NONE_COMMON


def test_a_search_that_ran_out_of_time_says_so(monkeypatch):
    real = sa.rdFMCS.FindMCS

    def cancelled(mols, **kwargs):
        result = real(mols, **kwargs)
        return type("R", (), {"numAtoms": result.numAtoms, "smartsString": result.smartsString, "canceled": True})()

    monkeypatch.setattr(sa.rdFMCS, "FindMCS", cancelled)
    assert sa.suggest_core(["Oc1ccccc1", "Oc1ccc(Cl)cc1"]).state == sd.CORE_BEST_SO_FAR

    def nothing(mols, **kwargs):
        return type("R", (), {"numAtoms": 0, "smartsString": "", "canceled": True})()

    monkeypatch.setattr(sa.rdFMCS, "FindMCS", nothing)
    assert sa.suggest_core(["Oc1ccccc1", "Oc1ccc(Cl)cc1"]).state == sd.CORE_NO_RESULT


def test_a_chain_does_not_stand_in_for_a_ring():
    suggestion = sa.suggest_core(["c1ccccc1CCC", "CCCCCCCC"])
    assert "c" not in suggestion.core_smiles


def test_the_search_settings_are_the_ones_named():
    assert sa.MCS_SETTINGS["ringMatchesRingOnly"] and sa.MCS_SETTINGS["completeRingsOnly"] and sa.MCS_SETTINGS["matchValences"]


# --- the saved document -------------------------------------------------------------------------------------------


def test_a_series_round_trips_and_a_project_without_one_is_unchanged(engine):
    project = ProjectModel(name="p")
    before = json.dumps(project.to_dict(), sort_keys=True)
    assert "series" not in project.to_dict()
    found = members(engine, ("phenol", PHENOL), ("salt", "[Na+].[O-]c1ccccc1"))
    record = sd.SeriesModel(display_name="phenols", core_smiles=PHENOL, members=tuple(found), notes="n", method_toolkit="t", method_profile="rgd-1")
    project.series.append(record)
    loaded = ProjectModel.from_dict(json.loads(json.dumps(project.to_dict())))
    assert loaded.series == [record]
    project.series.clear()
    assert json.dumps(project.to_dict(), sort_keys=True) == before


def test_nothing_computed_is_stored(engine):
    record = sd.SeriesModel(core_smiles=PHENOL, members=tuple(members(engine, ("p", PHENOL))))
    stored = json.dumps(record.to_dict())
    assert "assignments" not in stored and "positions" not in stored and "R1" not in stored


def test_save_replace_delete_and_undo_by_uuid(engine):
    project, bus = ProjectModel(), EventBus()
    seen = []
    from openchem.events.events import SeriesChanged

    bus.subscribe(SeriesChanged, lambda e: seen.append(e.series_uuid))
    first = sd.SeriesModel(display_name="same")
    twin = sd.SeriesModel(display_name="same")  # equal content, different uuid
    assert first != twin
    SaveSeriesCommand(project, first, bus).redo()
    save_twin = SaveSeriesCommand(project, twin, bus)
    save_twin.redo()
    edited = sd.SeriesModel(uuid=first.uuid, display_name="renamed")
    edit = SaveSeriesCommand(project, edited, bus)
    edit.redo()
    assert [s.display_name for s in project.series] == ["renamed", "same"]
    edit.undo()
    assert project.series[0] == first
    delete = DeleteSeriesCommand(project, first, bus)
    delete.redo()
    assert project.series == [twin]
    delete.undo()
    assert project.series == [first, twin]
    assert seen


# --- the window and the tree ---------------------------------------------------------------------------------------


def make_dialog(engine, project_molecules, series=None, **kwargs):
    by_uuid = {m.uuid: m for m in project_molecules}
    return SeriesDialog(
        series,
        molecules=tuple((m.uuid, m.display_name) for m in project_molecules),
        prepare=lambda uuid: sa.prepare_member(engine, by_uuid[uuid]),
        suggest_core=sa.suggest_core,
        analyse=sa.analyse,
        group_svg=sa.group_svg,
        current_structure=lambda uuid: sa.prepare_member(engine, by_uuid[uuid]).structure_smiles if uuid in by_uuid else None,
        background=False,
        **kwargs,
    )


def tick(dialog, *names):
    for index in range(dialog._list.count()):
        item = dialog._list.item(index)
        if any(item.text().startswith(name) for name in names):
            item.setCheckState(Qt.CheckState.Checked)


def test_ticking_suggesting_and_saving_a_series(qapp, engine):
    mols = [molecule(engine, n, s) for n, s in [("phenol", PHENOL), ("4-Cl", "Oc1ccc(Cl)cc1"), ("ethanol", "CCO")]]
    dialog = make_dialog(engine, mols)
    dialog._name_edit.setText("phenols")
    tick(dialog, "phenol", "4-Cl")
    dialog._on_suggest()
    assert dialog._core_edit.text() == PHENOL
    headers = [dialog._table.horizontalHeaderItem(c).text() for c in range(dialog._table.columnCount())]
    assert headers[:3] == ["#", "Name", "Status"] and headers[3:] == ["R1", "Notes"]
    assert dialog._table.item(1, 2).text() == "Decomposed"
    saved = dialog.series()
    assert saved.display_name == "phenols" and saved.core_smiles == PHENOL
    assert [m.name for m in saved.members] == ["phenol", "4-Cl"]
    assert saved.method_profile == "rgd-1"


def test_a_member_that_is_not_in_the_core_is_listed_with_its_reason(qapp, engine):
    mols = [molecule(engine, n, s) for n, s in [("phenol", PHENOL), ("ethanol", "CCO")]]
    dialog = make_dialog(engine, mols)
    tick(dialog, "phenol", "ethanol")
    dialog._core_edit.setText(PHENOL)
    dialog._on_update()
    assert dialog._table.item(1, 2).text() == "Does not contain the core"
    assert "does not contain the core" in dialog._table.item(1, dialog._table.columnCount() - 1).text()


def test_a_saved_series_opens_with_its_snapshots_after_the_molecule_is_gone_or_edited(qapp, engine):
    mols = [molecule(engine, "phenol", PHENOL), molecule(engine, "chlorophenol", "Oc1ccc(Cl)cc1")]
    first = make_dialog(engine, mols)
    tick(first, "phenol", "chlorophenol")
    first._core_edit.setText(PHENOL)
    first._on_update()
    saved = first.series()
    engine.set_structure_from_smiles(mols[0], "Oc1ccc(C)cc1")  # edited since it was added
    reopened = make_dialog(engine, mols[:1], saved)  # the other was deleted
    notes = [reopened._table.item(r, reopened._table.columnCount() - 1).text() for r in range(2)]
    assert "Edited since" in notes[0] and "no longer in the project" in notes[1]
    assert [m.structure_smiles for m in reopened.series().members] == [m.structure_smiles for m in saved.members]
    assert reopened._table.item(1, 2).text() == "Decomposed"


def test_a_series_holds_at_most_two_hundred(qapp, engine):
    mols = [molecule(engine, f"m{i}", "CC") for i in range(sd.MAX_MEMBERS + 1)]
    dialog = make_dialog(engine, mols)
    for index in range(dialog._list.count()):
        dialog._list.item(index).setCheckState(Qt.CheckState.Checked)
    assert len(dialog.series().members) == sd.MAX_MEMBERS
    assert "at most" in dialog.summary_text()


def test_the_table_exports_with_numbers_as_numbers_and_text_made_safe(qapp, engine):
    mols = [molecule(engine, "=SUM(1)", PHENOL), molecule(engine, "-dash", "Oc1ccc(Cl)cc1")]
    dialog = make_dialog(engine, mols)
    tick(dialog, "=SUM", "-dash")
    dialog._core_edit.setText(PHENOL)
    dialog._on_update()
    headers, rows = dialog.export_rows()
    assert rows[0][0] == 1 and rows[1][0] == 2
    parsed = list(csv.reader(io.StringIO(rows_to_csv_typed(headers, rows))))
    assert parsed[1][0] == "1"
    assert parsed[1][1] == "'=SUM(1)" and parsed[2][1] == "'-dash"
    assert parsed[1][3] == "H" and parsed[2][3] == "*Cl"


def test_typed_csv_keeps_negative_numbers_numeric_and_empty_is_not_zero():
    text = rows_to_csv_typed(["a", "b", "c", "d", "é"], [[-1.25, None, float("nan"), True, "-1"], [0, "=1+1", "é", 3, ""]])
    rows = list(csv.reader(io.StringIO(text)))
    assert rows[1] == ["-1.25", "", "", "True", "'-1"]
    assert rows[2] == ["0", "'=1+1", "é", "3", ""]


def test_the_groups_are_drawn(qapp, engine):
    assert "<svg" in sa.group_svg("*Cl")
    assert sa.group_svg("not smiles ((") == ""


def window_with_project(tmp_path):
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    return services, MainWindow(services, settings, SessionManager())


def test_a_series_is_listed_opened_deleted_and_undone_from_the_tree(qapp, tmp_path, monkeypatch):
    services, window = window_with_project(tmp_path)
    try:
        project = ProjectModel()
        engine = services.chemistry_engine
        for name, smiles in (("phenol", PHENOL), ("chlorophenol", "Oc1ccc(Cl)cc1")):
            project.molecules.append(molecule(engine, name, smiles))
        window._set_project(project)

        def fill_and_save(dialog):
            dialog._name_edit.setText("phenols")
            tick(dialog, "phenol", "chlorophenol")
            dialog._core_edit.setText(PHENOL)
            return QDialog.DialogCode.Accepted

        monkeypatch.setattr(SeriesDialog, "exec", fill_and_save)
        window._edit_series(None)
        (record,) = project.series
        assert [m.name for m in record.members] == ["phenol", "chlorophenol"]
        molecules, selected, opened = [], [], []
        services.event_bus.subscribe(MoleculeSelected, lambda e: molecules.append(e.molecule_uuid))
        services.event_bus.subscribe(SeriesSelected, lambda e: selected.append(e.series_uuid))
        explorer = window._project_explorer
        monkeypatch.setattr(explorer, "_on_edit_series", opened.append)
        (item,) = explorer._list.findItems("phenols  [series]", Qt.MatchFlag.MatchExactly)
        explorer._list.setCurrentItem(item)
        assert selected == [record.uuid] and molecules == []
        explorer._list.itemActivated.emit(item)
        assert opened == [record]
        explorer._delete_selected()
        assert project.series == []
        window._undo_stack.undo()
        assert project.series == [record]
        window._undo_stack.undo()
        assert project.series == []
    finally:
        window._undo_stack.setClean()
        window.close()
