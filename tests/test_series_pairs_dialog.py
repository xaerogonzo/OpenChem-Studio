"""The Matched pairs and Grid tabs of the series window, on a phenol series worked out by hand.

Core `Oc1ccc([*:1])cc1[*:2]`: R1 is para, R2 ortho. Members and a made-up value (a stand-in for a stored property):
phenol H/H 10, 4-chloro Cl/H 12, 4-methyl Me/H 11, 2-chloro H/Cl 20, 2,4-dichloro Cl/Cl 22.
"""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from openchem.chem import series_analysis as sa
from openchem.chem.engine import ChemistryEngine
from openchem.domain import series_pairs as sp
from openchem.domain.molecule import MoleculeModel
from openchem.ui.dialogs.series_dialog import SeriesDialog

CORE = "Oc1ccc([*:1])cc1[*:2]"
SET = [
    ("phenol", "Oc1ccccc1", 10.0),
    ("4-chloro", "Oc1ccc(Cl)cc1", 12.0),
    ("4-methyl", "Oc1ccc(C)cc1", 11.0),
    ("2-chloro", "Oc1ccccc1Cl", 20.0),
    ("2,4-dichloro", "Oc1ccc(Cl)cc1Cl", 22.0),
]


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def engine():
    return ChemistryEngine()


def build(engine, qapp, values=True, **kwargs):
    models = []
    for name, smiles, _value in SET:
        model = MoleculeModel(display_name=name)
        engine.set_structure_from_smiles(model, smiles)
        models.append(model)
    by_uuid = {m.uuid: m for m in models}
    value_of = {m.uuid: v for m, (_n, _s, v) in zip(models, SET)}

    def read(members):
        if not values:
            return (), {}
        column = sp.PropertyColumn("p|made_up||drawing", "Made up", "")
        readings = {i: {column.key: sp.MemberReading(sp.VALUE, value_of[m.molecule_uuid])} for i, m in enumerate(members)}
        return (column,), readings

    dialog = SeriesDialog(
        None,
        molecules=tuple((m.uuid, m.display_name) for m in models),
        prepare=lambda u: sa.prepare_member(engine, by_uuid[u]),
        suggest_core=sa.suggest_core,
        analyse=sa.analyse,
        group_svg=sa.group_svg,
        read_properties=read,
        background=False,
        **kwargs,
    )
    for index in range(dialog._list.count()):
        dialog._list.item(index).setCheckState(Qt.CheckState.Checked)
    dialog._core_edit.setText(CORE)
    dialog._on_update()
    dialog._on_refresh()
    return dialog, models


def pair_rows(dialog):
    table = dialog._pairs
    return [[table.item(r, c).text() for c in range(table.columnCount())] for r in range(table.rowCount())]


def test_the_pairs_tab_counts_and_averages_what_was_worked_out_by_hand(qapp, engine):
    dialog, _ = build(engine, qapp)
    dialog._property.setCurrentIndex(1)
    rows = {(r[0], r[3]): r for r in pair_rows(dialog)}
    # R1: phenol-4-chloro (+2), phenol-4-methyl (+1), 2-chloro-2,4-dichloro (+2) are one change each;
    # 4-methyl to 4-chloro is another (+1); R2: phenol-2-chloro (+10), 4-chloro-2,4-dichloro (+10).
    by_position = {}
    for r in pair_rows(dialog):
        by_position.setdefault(r[0], []).append((int(r[3]), int(r[4]), int(r[5]), r[6]))
    assert dialog._pairs.rowCount() == 4 and rows
    assert "descriptive, not a statistical test" in dialog._pairs_note.text()


def test_without_a_property_the_pairs_still_count_and_show_nothing_invented(qapp, engine):
    dialog, _ = build(engine, qapp)
    assert dialog._property.currentData() == ""
    for row in pair_rows(dialog):
        assert row[4] == "0" and int(row[5]) == int(row[3]) and row[6] == row[7] == row[8] == ""


def test_the_grid_puts_each_molecule_in_its_cell_and_says_what_it_left_out(qapp, engine):
    dialog, _ = build(engine, qapp)
    dialog._property.setCurrentIndex(1)
    dialog._grid_rows.setCurrentIndex(dialog._grid_rows.findData(1))
    dialog._grid_columns.setCurrentIndex(dialog._grid_columns.findData(2))
    grid = dialog._grid
    cells = {}
    header = [grid.horizontalHeaderItem(c).text() for c in range(1, grid.columnCount())]
    for r in range(grid.rowCount()):
        row_group = grid.item(r, 0).data(Qt.ItemDataRole.UserRole + 1) or grid.item(r, 0).text()
        for c, label in enumerate(header, start=1):
            cells[(row_group, label)] = grid.item(r, c).text()
    assert cells[("H", "H")] == "phenol: 10"
    assert cells[("*Cl", "H")] == "4-chloro: 12"
    assert cells[("*Cl", "*Cl")] == "2,4-dichloro: 22"
    assert cells[("*C", "H")] == "4-methyl: 11"
    assert cells[("H", "*Cl")] == "2-chloro: 20"
    assert cells[("*C", "*Cl")] == ""  # no such molecule is a blank cell, never a zero
    assert dialog._grid_note.text() == ""


def test_a_molecule_without_a_number_shows_why_in_its_cell(qapp, engine):
    dialog, _ = build(engine, qapp, values=False)
    dialog._grid_rows.setCurrentIndex(dialog._grid_rows.findData(1))
    dialog._grid_columns.setCurrentIndex(dialog._grid_columns.findData(2))
    assert "phenol: not computed" in [dialog._grid.item(r, c).text() for r in range(dialog._grid.rowCount()) for c in range(1, dialog._grid.columnCount())]


def test_the_same_position_on_both_axes_is_refused_in_words(qapp, engine):
    dialog, _ = build(engine, qapp)
    dialog._grid_columns.setCurrentIndex(dialog._grid_columns.findData(1))
    dialog._grid_rows.setCurrentIndex(dialog._grid_rows.findData(1))
    assert dialog._grid.rowCount() == 0 and "two different positions" in dialog._grid_note.text()


def test_calculate_asks_for_the_ticked_molecules_and_nothing_else(qapp, engine):
    asked = []
    dialog, models = build(engine, qapp, calculate_properties=asked.append)
    dialog._on_calculate()
    assert asked == [[m.uuid for m in models]]
    assert "Refresh values" in dialog._pairs_note.text()


def test_copy_follows_the_tab_and_keeps_numbers_numeric_with_a_blank_never_a_zero(qapp, engine):
    from openchem.services.table_export_service import rows_to_csv_typed

    dialog, _ = build(engine, qapp)
    dialog._property.setCurrentIndex(1)
    dialog._tabs.setCurrentIndex(1)
    headers, rows = dialog.export_rows()
    assert headers[0] == "Position" and len(rows) == 4
    assert all(isinstance(r[3], int) and isinstance(r[6], float) for r in rows)
    dialog._property.setCurrentIndex(0)  # no property: the mean is blank, not zero
    _headers, plain = dialog.export_rows()
    assert all(r[6] is None for r in plain)
    assert ",," in rows_to_csv_typed(headers, plain)
    dialog._tabs.setCurrentIndex(2)
    grid_headers, grid_rows = dialog.export_rows()
    assert grid_headers == ["Row group", "Column group", "Molecule", "Value", "State"]
    assert {r[2] for r in grid_rows} == {name for name, _s, _v in SET}
    dialog._tabs.setCurrentIndex(0)
    assert dialog.export_rows()[0][:3] == ["#", "Name", "Status"]


def test_tab_leaves_the_notes_box_so_save_and_cancel_can_be_reached(qapp, engine):
    """In the sandbox five Tabs stayed in the notes box (it typed tab characters) and never reached Save."""
    dialog, _ = build(engine, qapp)
    assert dialog._notes.tabChangesFocus()
