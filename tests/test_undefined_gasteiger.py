"""An undefined Gasteiger charge is not a zero charge (`benchmarks/hypervalent/ACCEPTED_RESULT.md`, findings 1 to 3).

Measured 2026-11-30 through the application's own path: RDKit's PEOE gives NaN for every atom of IF5, PF5, XeF4, XeF2 and PCl5. The dipole code read NaN as zero, so IF5 showed 0.00 D where ORCA (B3LYP/def2-SVP, the same
geometry, `fixtures/orca/if5_dipole_excerpt.out`) gives 2.94 D, and the ASA+/ASA- split read it as two zeros. Now an atom with no charge makes the dipole, the potential and the split NOT COMPUTED, with the reason.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from rdkit import Chem
from rdkit.Chem import AllChem

from openchem.chem import charge_evaluation as cev
from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
from openchem.chem.dipole import compute_dipole_moment, dipole_from_charges
from openchem.chem.orca_engine import parse_dipole
from openchem.chem.scalar_field import electrostatic_potential_for_conformer
from openchem.chem.surface_analysis import surface_areas

IF5 = "FI(F)(F)(F)F"
UNDEFINED = {"IF5": IF5, "PF5": "FP(F)(F)(F)F", "XeF4": "F[Xe](F)(F)F", "XeF2": "F[Xe]F", "PCl5": "ClP(Cl)(Cl)(Cl)Cl"}
DEFINED = {"SF6": "FS(F)(F)(F)(F)F", "SF4": "FS(F)(F)F", "ethanol": "CCO", "water": "O"}


def _conformer(smiles: str) -> Chem.Mol:
    return search_conformers(RDKitConformerProvider(random_seed=1), Chem.MolFromSmiles(smiles), True, GenerationOptions()).pool[0][0]


def test_the_reference_says_iodine_pentafluoride_has_a_dipole_the_old_zero_denied():
    orca = parse_dipole((Path(__file__).parent / "fixtures" / "orca" / "if5_dipole_excerpt.out").read_text())
    assert orca is not None and orca[1] > 2.5


@pytest.mark.parametrize("name", list(UNDEFINED))
def test_the_dipole_is_refused_when_the_charges_are_undefined_never_shown_as_zero(name):
    report = compute_dipole_moment(_conformer(UNDEFINED[name]), "u", {})
    assert report.inapplicable and not report.matched, "not a 0.00 D line"
    assert "an undefined charge is not a zero charge" in report.error


@pytest.mark.parametrize("name", list(DEFINED))
def test_a_dipole_with_defined_charges_is_unchanged(name):
    report = compute_dipole_moment(_conformer(DEFINED[name]), "u", {})
    assert not report.inapplicable and report.matched[0].startswith("Dipole:")
    if name == "SF6":
        assert report.matched[0] == "Dipole: 0.00 Debye", "the octahedron's zero, from defined charges"


def test_the_evaluation_names_the_elements_and_uses_the_existing_limit_code():
    evaluation = cev.evaluate_charges(_conformer(IF5), cev.GASTEIGER)
    assert evaluation.charges is None and evaluation.refusal == "ELEMENT_OUTSIDE_PARAMETER_SET"
    assert cev.gasteiger_undefined_elements(_conformer(IF5)) == ["F", "I"]
    assert cev.gasteiger_undefined_elements(_conformer("CCO")) == [] and cev.gasteiger_undefined_message(_conformer("CCO")) == ""


@pytest.mark.parametrize("name", list(UNDEFINED))
def test_the_asa_split_is_not_computed_when_charges_are_undefined_and_the_areas_that_need_no_charge_stay(name):
    areas = surface_areas(_conformer(UNDEFINED[name]))
    assert areas["asa_positive"] is None and areas["asa_negative"] is None
    assert areas["asa_split_unavailable"].startswith("Gasteiger has no charge for") and areas["asa"] > 0 and areas["vdw_area"] > 0


@pytest.mark.parametrize("name", list(DEFINED))
def test_the_asa_split_with_defined_charges_is_unchanged(name):
    areas = surface_areas(_conformer(DEFINED[name]))
    assert areas["asa_split_unavailable"] == "" and areas["asa_positive"] is not None and areas["asa_negative"] is not None


def test_the_surface_report_says_not_computed_in_words():
    from openchem.chem.surface_analysis import compute_surface_analysis

    report = compute_surface_analysis(_conformer(IF5), "u", {})
    text = " | ".join(report.matched)
    assert "ASA+ / ASA-: not computed (Gasteiger has no charge for F, I)" in text and "ASA+ (positively charged atoms)" not in text


def test_the_shared_arithmetic_refuses_a_non_finite_charge_whoever_calls_it():
    mol = _conformer("CCO")
    charges = {i: 0.0 for i in range(mol.GetNumAtoms())}
    charges[1] = float("nan")
    with pytest.raises(ValueError, match="not a finite number"):
        dipole_from_charges(mol, charges)
    with pytest.raises(ValueError, match="not a finite number"):
        electrostatic_potential_for_conformer(mol, charges)


# --- the two panes that compute Gasteiger directly -----------------------------------------------------------------------------------------------


def test_the_esp_pane_declines_gasteiger_where_a_charge_is_undefined(qapp):
    from test_qm_surfaces import FakeBackend, _FakeSurfaceService

    from openchem.chem.engine import ChemistryEngine
    from openchem.ui.widgets.esp_compare_widget import EspCompareWidget

    engine = ChemistryEngine()
    left = FakeBackend()
    widget = EspCompareWidget(engine, _FakeSurfaceService(), point_charge_backend=left, qm_backend=FakeBackend())
    try:
        widget.set_molecule("m", engine.mol_to_molblock(_conformer(IF5)))
        assert left.surfaces[-1] is None and "an undefined charge is not a zero charge" in widget._point_charge_caption.text()
    finally:
        widget.deleteLater()


def test_the_inspector_dialog_declines_the_recomputed_potential_where_a_charge_is_undefined(qapp):
    from PySide6.QtWidgets import QComboBox, QWidget
    from test_calculator_inspector_dialog import _colouring_combo, _dataset

    from openchem.chem.engine import ChemistryEngine
    from openchem.domain.molecule import MoleculeModel
    from openchem.ui.dialogs.calculator_inspector_dialog import CalculatorInspectorDialog

    engine = ChemistryEngine()
    molecule = MoleculeModel(display_name="IF5")
    engine.set_structure_from_smiles(molecule, IF5)
    dialog = CalculatorInspectorDialog(engine, molecule, _dataset({0: -0.4, 1: 0.2}, units="e"), conformer_molblock=engine.mol_to_molblock(_conformer(IF5)))
    target = next(w for w in dialog.findChildren(QWidget) if hasattr(w, "_viewer3d"))
    applied = []
    target._viewer3d.apply_surface = applied.append
    _colouring_combo(dialog).setCurrentIndex(1)  # Electrostatic potential
    dialog.findChildren(QComboBox)[0].setCurrentIndex(1)  # vdW
    assert applied[-1] is None and "an undefined charge is not a zero charge" in target._legend_label.text()


def test_the_old_reading_is_gone_from_the_charges_a_consumer_can_still_get():
    """With every atom defined the charges are the PEOE values exactly (`test_charge_consumers` holds salicylic acid to them)."""
    evaluation = cev.evaluate_charges(_conformer("CCO"), cev.GASTEIGER)
    assert evaluation.charges is not None and all(np.isfinite(v) for v in evaluation.charges.values())


# --- QEq on a hypervalent P or S centre: a warning, not a refusal (finding 4) -----------------------------------------------------------------------


@pytest.mark.parametrize("smiles", ["FP(F)(F)(F)F", "ClP(Cl)(Cl)(Cl)Cl", "FS(F)(F)(F)(F)F", "FS(F)(F)F"])
def test_qeq_on_a_hypervalent_phosphorus_or_sulfur_centre_returns_charges_with_the_measured_warning(smiles):
    evaluation = cev.evaluate_charges(_conformer(smiles), cev.QEQ)
    assert evaluation.charges is not None and not evaluation.refusal
    assert any("overestimates the charge on a hypervalent" in n and "0.95 e" in n for n in evaluation.notes)


@pytest.mark.parametrize("smiles", ["CCO", "CS(C)=O", "CCS", "[O-]S(=O)(=O)[O-]", "FI(F)(F)(F)F"])
def test_qeq_on_ordinary_molecules_and_other_centres_carries_no_such_warning(smiles):
    evaluation = cev.evaluate_charges(_conformer(smiles), cev.QEQ)
    assert not any("hypervalent" in n for n in evaluation.notes)
