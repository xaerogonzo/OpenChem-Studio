"""H2 shipped as QEq alone: partial charges on a structure RDKit refuses (ClF3, BrF3, ClF5, BrF5, IF7).

The decision (owner, 2026-12-03) and its measurement are `benchmarks/hypervalent/held_charges.py`: Gasteiger is undefined, the Bultinck and Ionescu sets have no Cl, Br, I or F parameter, the two typed
models would type the centre as an ordinary halogen without refusing, and QEq is the one method with parameters for every atom. So `geometry_partial_charge` is on
`HYPERVALENT_VERIFIED_CALCULATORS` and refuses every method but QEq on a held structure itself. The oracle for QEq here is the committed ORCA Hirshfeld table from that run, not a number
worked out by this file; the bound is the measured 0.221 e with a margin.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PySide6.QtCore import QThreadPool
from rdkit import Chem

from openchem.bootstrap import build_service_container
from openchem.chem import geometry_charges as gc
from openchem.chem.calculation_input import HYPERVALENT_VERIFIED_CALCULATORS
from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
from openchem.domain.calculator import CalculationRequest
from openchem.domain.conformer import ConformerModel
from openchem.domain.molecule import MoleculeModel
from openchem.domain.refusal_kinds import RefusalKind, refusal_kind_of
from openchem.events.events import PerAtomDataComputed
from tests.test_chem_engine import _hypervalent_molblock

BENCH = Path(__file__).resolve().parents[1] / "benchmarks" / "hypervalent"
STARS = {"ClF3": ("Cl", "F", 3), "BrF3": ("Br", "F", 3), "ClF5": ("Cl", "F", 5), "BrF5": ("Br", "F", 5), "IF7": ("I", "F", 7)}
QEQ = gc.QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL
OTHERS = [m for m in gc.GEOMETRY_CHARGE_METHODS if m != QEQ]
#: The largest heavy-atom error measured against ORCA Hirshfeld (the centre of ClF5, 0.221 e), with a margin for a platform's last digits.
MEASURED_BOUND = 0.25


@pytest.fixture(scope="module")
def rig():
    return build_service_container()


def _held(rig, name):
    engine = rig.chemistry_engine
    model = MoleculeModel(display_name=name)
    engine.set_structure_from_molblock(model, _hypervalent_molblock(*STARS[name]), allow_hypervalent=True)
    mol = engine.mol_from_model(model, allow_hypervalent=True)
    mol3d = search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]
    return model, mol3d


@pytest.mark.parametrize("name", STARS)
def test_qeq_gives_charges_on_a_held_structure_within_the_measured_bound_of_orca_hirshfeld(rig, name):
    _, mol = _held(rig, name)
    reference = json.loads((BENCH / "held_charges_result.json").read_text())["orca"][name]["hirshfeld"]
    dataset = gc.compute_geometry_charges(mol, "u", {"method": QEQ})
    assert not dataset.error and dataset.values
    assert sum(dataset.values.values()) == pytest.approx(0.0, abs=1e-6)
    for index, atom in enumerate(mol.GetAtoms()):
        assert abs(dataset.values[index] - reference[index]) <= MEASURED_BOUND, (name, atom.GetSymbol(), index)
    # the result says what it is: an observation on five molecules, not a validation
    assert "not a validation" in dataset.provenance.parameters["summary"]
    assert dataset.provenance.parameters["held_hypervalent_note"] == gc.QEQ_HELD_HYPERVALENT_NOTE


@pytest.mark.parametrize("method", OTHERS)
@pytest.mark.parametrize("name", ["ClF3", "IF7"])
def test_every_other_method_refuses_a_held_structure_and_returns_no_number(rig, name, method):
    """The two typed models would otherwise TYPE the centre as an ordinary halogen and answer: measured on SF6 (accepted, so not held) they do."""
    _, mol = _held(rig, name)
    dataset = gc.compute_geometry_charges(mol, "u", {"method": method})
    assert dataset.values == {} and dataset.error
    assert dataset.provenance.parameters["refusal"] == gc.REFUSE_HELD_HYPERVALENT_METHOD
    assert refusal_kind_of(gc.REFUSE_HELD_HYPERVALENT_METHOD) is RefusalKind.LIMIT
    assert "QEq" in dataset.error


def test_a_ph_dependent_charge_on_a_held_structure_is_refused(rig):
    _, mol = _held(rig, "ClF3")
    dataset = gc.compute_geometry_charges(mol, "u", {"method": QEQ, "ph_dependent": True})
    assert dataset.values == {} and dataset.provenance.parameters["refusal"] == gc.REFUSE_HELD_HYPERVALENT_METHOD


def test_a_structure_rdkit_accepts_takes_the_ordinary_path_and_no_note(rig):
    """SF6 sanitises, so it is not held: its own measured warning stays, the held note is absent, and no method is refused as 'held'."""
    engine = rig.chemistry_engine
    model = MoleculeModel(display_name="SF6")
    engine.set_structure_from_molblock(model, _hypervalent_molblock("S", "F", 6), allow_hypervalent=True)
    mol = engine.mol_from_model(model, allow_hypervalent=True)
    mol3d = search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]
    for method in gc.GEOMETRY_CHARGE_METHODS:
        dataset = gc.compute_geometry_charges(mol3d, "u", {"method": method})
        assert dataset.provenance.parameters.get("refusal") != gc.REFUSE_HELD_HYPERVALENT_METHOD, method
    qeq = gc.compute_geometry_charges(mol3d, "u", {"method": QEQ})
    assert "hypervalent_note" in qeq.provenance.parameters and "held_hypervalent_note" not in qeq.provenance.parameters


def test_an_ordinary_molecule_is_untouched():
    mol = Chem.AddHs(Chem.MolFromSmiles("CCl"))
    from rdkit.Chem import AllChem

    AllChem.EmbedMolecule(mol, randomSeed=3)
    for method in gc.GEOMETRY_CHARGE_METHODS:
        dataset = gc.compute_geometry_charges(mol, "u", {"method": method})
        assert dataset.provenance.parameters.get("refusal") != gc.REFUSE_HELD_HYPERVALENT_METHOD, method
    assert "held_hypervalent_note" not in gc.compute_geometry_charges(mol, "u", {"method": QEQ}).provenance.parameters


def test_the_calculator_is_on_the_verified_list_and_the_list_is_still_narrow():
    assert "geometry_partial_charge" in HYPERVALENT_VERIFIED_CALCULATORS
    # the others measured wrong or unsafe stay out (the same list as `tests/test_hypervalent_calculators.py`)
    for calculator_id in ("surface_analysis", "polarizability", "regulatory_screen", "logd", "solubility", "dipole_moment"):
        assert calculator_id not in HYPERVALENT_VERIFIED_CALCULATORS


def _run(rig, qapp, model, method):
    events = []
    rig.event_bus.subscribe(PerAtomDataComputed, events.append)
    rig.descriptor_service.run_calculator(
        model, CalculationRequest(calculator_id="geometry_partial_charge", molecule_uuid=model.uuid, parameters={"method": method})
    )
    QThreadPool.globalInstance().waitForDone(8000)
    for _ in range(50):
        qapp.processEvents()
    return [e.dataset for e in events if e.dataset.property_id == "geometry_partial_charge" and e.dataset.molecule_uuid == model.uuid]


def test_through_the_service_qeq_runs_on_a_held_conformer_and_another_method_is_refused(rig, qapp):
    model, mol3d = _held(rig, "ClF3")
    model.conformers.append(ConformerModel(molblock=Chem.MolToMolBlock(mol3d), method="vsepr_template"))
    ran = _run(rig, qapp, model, QEQ)
    assert ran and ran[-1].values and not ran[-1].error
    refused = _run(rig, qapp, model, gc.EEM_NEEMP2016_CCD_GEN_NPA)
    assert refused and refused[-1].error and not refused[-1].values
    assert "hypervalent" in refused[-1].error.lower() or refused[-1].provenance.parameters.get("refusal") == gc.REFUSE_HELD_HYPERVALENT_METHOD
