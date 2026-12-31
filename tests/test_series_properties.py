"""Which stored numbers a series may use, and the states of the rest."""

from __future__ import annotations

from types import SimpleNamespace

from openchem.domain import series_pairs as sp
from openchem.domain.common import CacheState
from openchem.domain.descriptor import DescriptorValue
from openchem.domain.result_store import DRAWING, GEOMETRY
from openchem.domain.series import SeriesMember
from openchem.services.series_properties import read_series_properties


def stored(value, *, descriptor_id="logp", provider="p", units="", name="LogP", basis=DRAWING, state=CacheState.COMPLETED, error=None):
    result = DescriptorValue(
        descriptor_id=descriptor_id, name=name, units=units, category="c", provider=provider, molecule_uuid="m",
        value=value, cache_state=state, error=error,
    )
    return SimpleNamespace(result=result, identity=SimpleNamespace(calculation_input=basis))


def member(uuid, structure="CCO", species=None):
    return SeriesMember(uuid, uuid, structure_smiles=structure, decomposition_smiles=species or structure)


def read(members, project, results, species=None):
    return read_series_properties(
        members,
        find_molecule=project.get,
        species_of=lambda molecule: species(molecule) if species else (molecule["structure"], molecule["species"]),
        fresh_results=lambda molecule: results[molecule["uuid"]],
    )


def molecule(uuid, structure="CCO", species=None):
    return {"uuid": uuid, "structure": structure, "species": species or structure}


def test_only_single_finished_finite_numbers_are_offered():
    project = {"a": molecule("a")}
    results = {"a": [
        stored(1.5), stored(True, descriptor_id="flag"), stored("x", descriptor_id="text"), stored(float("nan"), descriptor_id="nan"),
        stored(2.0, descriptor_id="queued", state=CacheState.QUEUED), stored(3.0, descriptor_id="failed", error="no"),
        stored([1, 2], descriptor_id="listed"), stored(0, descriptor_id="zero", name="Rings"),
    ]}
    columns, readings = read([member("a")], project, results)
    assert sorted(c.label for c in columns) == ["LogP", "Rings"]
    assert readings[0]["p|logp||drawing"].value == 1.5 and readings[0]["p|zero||drawing"].value == 0.0


def test_what_must_not_be_pooled_is_kept_apart():
    project = {"a": molecule("a")}
    results = {"a": [
        stored(1.0), stored(2.0, provider="other"), stored(3.0, units="g/mol", descriptor_id="mw", name="Weight"),
        stored(4.0, basis=GEOMETRY),
    ]}
    columns, _ = read([member("a")], project, results)
    assert len(columns) == 4
    assert any(c.label.endswith("on the 3D conformer") for c in columns)
    assert any(c.label == "Weight (g/mol)" and c.units == "g/mol" for c in columns)


def test_an_edited_removed_or_resubstituted_member_gets_a_state_not_a_number():
    project = {"edited": molecule("edited", structure="CCCO"), "chosen": molecule("chosen", species="CC"), "ok": molecule("ok")}
    results = {u: [stored(1.0)] for u in project}
    members = [member("ok"), member("edited"), member("gone"), member("chosen")]
    columns, readings = read(members, project, results)
    (key,) = [c.key for c in columns]
    assert readings[0][key].usable
    assert readings[1][key].state == sp.STRUCTURE_CHANGED and not readings[1][key].usable
    assert readings[2][key].state == sp.REMOVED
    assert readings[3][key].state == sp.SPECIES_CHANGED


def test_a_member_with_nothing_stored_has_no_reading_and_no_columns_appear_from_nothing():
    columns, readings = read([member("a")], {"a": molecule("a")}, {"a": []})
    assert columns == () and readings == {0: {}}
