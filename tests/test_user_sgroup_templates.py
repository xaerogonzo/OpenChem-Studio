"""User complete-molecule templates may store S-groups with explicit permission."""

from __future__ import annotations

from pathlib import Path

from rdkit import Chem

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import (
    combine_to_the_right,
    import_mol_file,
    molblock_for,
    molblock_has_s_groups,
)
from openchem.domain.structure_template import MY_TEMPLATES_ID, TemplateEntry, TemplateError
from openchem.domain.structure_template_store import StructureTemplateStore

FIXTURE = Path("tests/fixtures/ketcher/propane_sru.mol")


def _sru_text() -> str:
    return FIXTURE.read_text(encoding="utf-8")


def _sgroup_snapshot(molblock: str) -> tuple[tuple[str, ...], tuple[tuple[int, ...], ...], tuple[str, ...]]:
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    assert mol is not None
    Chem.SanitizeMol(mol)
    types: list[str] = []
    members: list[tuple[int, ...]] = []
    labels: list[str] = []
    for sg in Chem.GetMolSubstanceGroups(mol):
        types.append(sg.GetProp("TYPE") if sg.HasProp("TYPE") else "")
        members.append(tuple(int(i) for i in sg.GetAtoms()))
        labels.append(sg.GetProp("LABEL") if sg.HasProp("LABEL") else "")
    return tuple(types), tuple(members), tuple(labels)


def test_sanitize_round_trip_keeps_sru_type_members_and_label():
    text = _sru_text()
    before = _sgroup_snapshot(text)
    mol = Chem.MolFromMolBlock(text, sanitize=False, removeHs=False)
    assert mol is not None
    Chem.SanitizeMol(mol)
    after = Chem.MolToMolBlock(mol)
    assert molblock_has_s_groups(after)
    assert _sgroup_snapshot(after) == before
    assert "M  SAL" in after
    assert "M  STY" in after


def test_molblock_for_refuses_s_groups_without_permission():
    entry = TemplateEntry(id="x", name="x", category_id="x", molblock=_sru_text())
    try:
        molblock_for(entry)
    except TemplateError as exc:
        assert "S-groups" in str(exc)
    else:
        raise AssertionError("expected TemplateError")


def test_user_my_templates_keeps_s_groups_through_save_reload_and_insert(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENCHEM_DATA_ROOT", str(tmp_path))
    engine = ChemistryEngine()
    store = StructureTemplateStore(tmp_path)
    entry = TemplateEntry(
        id=f"{MY_TEMPLATES_ID}:sru",
        name="Propane SRU",
        category_id=MY_TEMPLATES_ID,
        molblock=_sru_text(),
    )
    kept = molblock_for(entry, engine, allow_sgroups=True)
    assert molblock_has_s_groups(kept)
    assert _sgroup_snapshot(kept)[0] == ("SRU",)
    store.add_entry(
        TemplateEntry(
            id=entry.id,
            name=entry.name,
            category_id=entry.category_id,
            molblock=kept,
        )
    )
    again = StructureTemplateStore(tmp_path)
    [loaded] = again.entries()
    reloaded = molblock_for(loaded, engine, allow_sgroups=True)
    assert _sgroup_snapshot(reloaded) == _sgroup_snapshot(kept)
    benzene = molblock_for(
        TemplateEntry(id="b", name="b", category_id="x", smiles="c1ccccc1"), engine
    )
    combined = combine_to_the_right(benzene, reloaded)
    assert molblock_has_s_groups(combined)
    types, members, _labels = _sgroup_snapshot(combined)
    assert types == ("SRU",)
    benzene_n = Chem.MolFromMolBlock(benzene, sanitize=False).GetNumAtoms()
    assert members[0][0] >= benzene_n


def test_import_mol_of_propane_sru_keeps_the_group():
    engine = ChemistryEngine()
    added, skipped = import_mol_file(FIXTURE, "user:extra", engine)
    assert not skipped, skipped
    assert len(added) == 1
    prepared = molblock_for(added[0], engine, allow_sgroups=True)
    assert _sgroup_snapshot(prepared)[0] == ("SRU",)
