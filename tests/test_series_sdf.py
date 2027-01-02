"""The SD file of a saved series: drawn from the saved snapshots, with namespaced fields and only fresh values.

The phenol series and core are the ones `test_series_pairs_dialog.py` works out by hand: core `Oc1ccc([*:1])cc1[*:2]`,
R1 para and R2 ortho; a made-up number stands in for a stored property.
"""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from rdkit import Chem

from openchem.chem import series_analysis as sa
from openchem.chem.engine import ChemistryEngine
from openchem.domain import series_pairs as sp
from openchem.domain.molecule import MoleculeModel
from openchem.domain.series import SeriesMember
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


def records(text: str) -> list[Chem.Mol]:
    supplier = Chem.SDMolSupplier()
    supplier.SetData(text)
    return [mol for mol in supplier if mol is not None]


def props(mol: Chem.Mol) -> dict[str, str]:
    return {name: mol.GetProp(name) for name in mol.GetPropNames()}


def members_of(engine, rows=SET):
    out = []
    for name, smiles, _value in rows:
        model = MoleculeModel(display_name=name)
        engine.set_structure_from_smiles(model, smiles)
        out.append(sa.prepare_member(engine, model))
    return out


def test_every_member_is_a_record_with_its_groups_under_namespaced_fields(engine):
    members = members_of(engine)
    text, written, skipped = sa.sdf_text("Phenols", CORE, members, sa.analyse(members, CORE))
    assert (written, skipped) == (5, [])
    by_name = {mol.GetProp("_Name"): props(mol) for mol in records(text)}
    assert set(by_name) == {name for name, _s, _v in SET}
    chloro = by_name["4-chloro"]
    assert chloro["SERIES_NAME"] == "Phenols" and chloro["SERIES_CORE"] == CORE
    assert chloro["SERIES_STATUS"] == "decomposed"
    # Para chlorine, and a hydrogen at the ortho position: H is a real value, not a missing one.
    assert chloro["R_GROUP_R1"] == "*Cl" and chloro["R_GROUP_R2"] == "H"
    assert by_name["2,4-dichloro"]["R_GROUP_R1"] == by_name["2,4-dichloro"]["R_GROUP_R2"] == "*Cl"


def test_a_member_that_is_not_split_keeps_its_record_and_has_no_group_fields(engine):
    members = members_of(engine, [("phenol", "Oc1ccccc1", 0), ("benzene", "c1ccccc1", 0)])
    text, written, skipped = sa.sdf_text("Mixed", CORE, members, sa.analyse(members, CORE))
    assert written == 2 and skipped == []
    benzene = next(props(m) for m in records(text) if m.GetProp("_Name") == "benzene")
    assert benzene["SERIES_STATUS"] == "does_not_contain_core"
    # Not "all positions bare": nothing is claimed about its groups.
    assert not [name for name in benzene if name.startswith("R_GROUP_R")]


def test_a_member_without_a_saved_structure_is_named_with_its_reason_and_the_rest_still_go(engine):
    members = members_of(engine, [("phenol", "Oc1ccccc1", 0)])
    members.append(SeriesMember(molecule_uuid="x", name="broken", problem_status="unparseable", problem="The structure could not be read."))
    text, written, skipped = sa.sdf_text("S", CORE, members, sa.analyse(members, CORE))
    assert written == 1 and skipped == [("broken", "The structure could not be read.")]
    assert [m.GetProp("_Name") for m in records(text)] == ["phenol"]


def test_a_group_joining_the_core_at_two_points_is_written_once(engine):
    core = "c1ccc([*:1])c([*:2])c1"
    members = members_of(engine, [("indane", "c1ccc2CCCc2c1", 0), ("toluene", "Cc1ccccc1", 0)])
    analysis = sa.analyse(members, core)
    indane = next(r for r in analysis.rows if r.member_index == 0)
    assert any(a.linked for a in indane.assignments), "the fixture must contain a linked group"
    text, _written, _skipped = sa.sdf_text("Rings", core, members, analysis)
    record = next(props(m) for m in records(text) if m.GetProp("_Name") == "indane")
    assert record["SERIES_LINKED_GROUPS"].count("=") == 1 and record["SERIES_LINKED_GROUPS"].startswith("R1+R2=")
    assert "R_GROUP_R1" not in record and "R_GROUP_R2" not in record


def test_a_name_with_a_line_break_cannot_end_a_field(engine):
    members = members_of(engine, [("phenol", "Oc1ccccc1", 0)])
    text, written, _ = sa.sdf_text("one\n\ntwo", CORE, members, sa.analyse(members, CORE))
    assert written == 1 and props(records(text)[0])["SERIES_NAME"] == "one two"


def test_a_property_field_is_written_only_for_a_usable_reading():
    column = sp.PropertyColumn("prov|logp||drawing", "LogP <Crippen>", "")
    other = sp.PropertyColumn("prov|tpsa|A^2|drawing", "TPSA (A^2)", "A^2")
    readings = {
        0: {column.key: sp.MemberReading(sp.VALUE, 1.25), other.key: sp.MemberReading(sp.VALUE, 20.23)},
        1: {column.key: sp.MemberReading(sp.STRUCTURE_CHANGED), other.key: sp.MemberReading(sp.NOT_COMPUTED)},
    }
    fields = sp.sdf_property_fields((column, other), readings)
    assert fields == {0: {"LogP (Crippen)": "1.25", "TPSA (A^2)": "20.23"}}
    assert 1 not in fields  # nothing stale, and no zero in its place


def test_two_columns_with_one_label_stay_apart():
    a = sp.PropertyColumn("one|x||drawing", "Same", "")
    b = sp.PropertyColumn("two|x||drawing", "Same", "")
    readings = {0: {a.key: sp.MemberReading(sp.VALUE, 1.0), b.key: sp.MemberReading(sp.VALUE, 2.0)}}
    assert sp.sdf_property_fields((a, b), readings)[0] == {"Same": "1", "Same [two]": "2"}


def build(engine, tmp_path, values=True, state=sp.VALUE):
    models = []
    for name, smiles, _value in SET:
        model = MoleculeModel(display_name=name)
        engine.set_structure_from_smiles(model, smiles)
        models.append(model)
    by_uuid = {m.uuid: m for m in models}
    value_of = {m.uuid: v for m, (_n, _s, v) in zip(models, SET)}

    def read(members):
        column = sp.PropertyColumn("p|made_up||drawing", "Made up", "")
        if not values:
            return (), {}
        readings = {
            i: {column.key: sp.MemberReading(state, value_of[m.molecule_uuid] if state == sp.VALUE else None)} for i, m in enumerate(members)
        }
        return (column,), readings

    asked = []

    def ask(name):
        asked.append(name)
        return str(tmp_path / "series.sdf")

    dialog = SeriesDialog(
        None,
        molecules=tuple((m.uuid, m.display_name) for m in models),
        prepare=lambda u: sa.prepare_member(engine, by_uuid[u]),
        suggest_core=sa.suggest_core,
        analyse=sa.analyse,
        group_svg=sa.group_svg,
        read_properties=read,
        ask_sdf_path=ask,
        sdf_text=sa.sdf_text,
        background=False,
    )
    for index in range(dialog._list.count()):
        dialog._list.item(index).setCheckState(Qt.CheckState.Checked)
    dialog._name_edit.setText("Phenols")
    dialog._core_edit.setText(CORE)
    dialog._on_update()
    dialog._on_refresh()
    return dialog, models


def test_the_file_carries_the_stored_numbers_and_the_button_writes_it(qapp, engine, tmp_path):
    dialog, _ = build(engine, tmp_path)
    dialog._save_sdf()
    by_name = {m.GetProp("_Name"): props(m) for m in records((tmp_path / "series.sdf").read_text(encoding="utf-8"))}
    assert [by_name[name]["Made up"] for name, _s, _v in SET] == ["10", "12", "11", "20", "22"]


def test_a_value_that_no_longer_describes_the_structure_is_left_out(qapp, engine, tmp_path):
    dialog, _ = build(engine, tmp_path, state=sp.STRUCTURE_CHANGED)
    text, written, _ = dialog.sdf_records()
    assert written == 5 and all("Made up" not in props(m) for m in records(text))


def test_editing_the_molecule_afterwards_does_not_change_the_file(qapp, engine, tmp_path):
    dialog, models = build(engine, tmp_path)
    before = dialog.sdf_records()[0]
    engine.set_structure_from_smiles(models[0], "CCO")  # the live molecule is now ethanol
    assert dialog.sdf_records()[0] == before


def test_nothing_is_written_before_the_table_is_made(qapp, engine, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    shown = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: shown.append(a[2]))
    dialog, _ = build(engine, tmp_path)
    dialog._analysis = None
    dialog._save_sdf()
    assert not (tmp_path / "series.sdf").exists() and "Update the table first" in shown[0]


def test_the_button_is_hidden_when_the_window_is_not_given_the_means(qapp, engine):
    dialog = SeriesDialog(
        None, molecules=(), prepare=lambda u: None, suggest_core=sa.suggest_core, analyse=sa.analyse, group_svg=sa.group_svg, background=False
    )
    assert dialog._sdf_button.isHidden()
