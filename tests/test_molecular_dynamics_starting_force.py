"""Molecular dynamics refuses a structure whose force field gives absurd forces, instead of running into NaN (PIDA, PhICl2).

Measured 2026-12-02 through the application's own conformer (`search_conformers`, the VSEPR template): UFF gave the three-coordinate iodine of PIDA an energy of 5 x 10^9 kcal/mol and PhICl2 3 x 10^9, all of it on
the iodine and its ligand atoms, so the run died with "unstable at 2 fs" whatever the timestep. Every control below has a largest starting force under 100 kcal/mol/A and must still run.
"""

from __future__ import annotations

import pytest
from rdkit import RDLogger

from openchem.chem import molecular_dynamics as md
from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
from openchem.chem.engine import ChemistryEngine
from openchem.domain.calculator import ELEMENT_OUTSIDE_PARAMETER_SET
from openchem.domain.molecule import MoleculeModel

RDLogger.DisableLog("rdApp.*")


def _conformer(smiles: str):
    engine = ChemistryEngine()
    model = MoleculeModel()
    engine.set_structure_from_smiles(model, smiles)
    mol = engine.mol_from_model(model, allow_hypervalent=True)
    return search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]


@pytest.mark.parametrize("smiles", ["CC(=O)OI(c1ccccc1)OC(C)=O", "ClI(Cl)c1ccccc1"])
def test_three_coordinate_iodine_is_refused_before_any_step(smiles):
    result = md.compute_molecular_dynamics(_conformer(smiles), "u", {"steps": 20, "step_fs": 0.5})
    assert result.inapplicable
    assert result.provenance.parameters["refusal"] == ELEMENT_OUTSIDE_PARAMETER_SET
    assert "I atom" in result.error and "no timestep can integrate" in result.error
    assert not result.frames


@pytest.mark.parametrize("smiles", ["FI(F)(F)(F)F", "ClP(Cl)(Cl)(Cl)Cl", "FP(F)(F)(F)F", "CS(C)(=O)=O", "OC(=O)c1ccccc1I"])
def test_structures_with_sane_forces_still_run(smiles):
    result = md.compute_molecular_dynamics(_conformer(smiles), "u", {"steps": 20, "step_fs": 0.5})
    assert not result.inapplicable and result.frames
