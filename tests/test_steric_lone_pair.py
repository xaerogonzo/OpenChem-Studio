"""A five- or six-coordinate centre with no lone pair is not a ligand donor (PF5, SF6, AsF5).

Measured 2026-12-02: `steric.find_donor` returned the phosphorus of PF5 and a 206 degree cone angle followed, for an atom whose five valence electrons are all in P-F bonds and
which therefore has nothing to give a metal. SF5- keeps a lone pair and stays a donor, and the controls below (phosphines, a phosphine oxide, a phosphate, a thioether) must not move.
"""

from __future__ import annotations

import pytest
from rdkit import Chem, RDLogger

from openchem.chem.steric import NoDonorError, find_donor

RDLogger.DisableLog("rdApp.*")


def _hs(smiles: str) -> Chem.Mol:
    return Chem.AddHs(Chem.MolFromSmiles(smiles))


@pytest.mark.parametrize("smiles", ["FP(F)(F)(F)F", "FS(F)(F)(F)(F)F", "F[As](F)(F)(F)F", "ClP(Cl)(Cl)(Cl)Cl"])
def test_a_centre_with_all_its_electrons_in_bonds_is_not_a_donor(smiles):
    with pytest.raises(NoDonorError):
        find_donor(_hs(smiles))


@pytest.mark.parametrize(
    "smiles, element",
    [("CP(C)C", "P"), ("c1ccccc1P(c1ccccc1)c1ccccc1", "P"), ("CP(C)(C)=O", "P"), ("CSC", "S"), ("F[S-](F)(F)(F)F", "S"), ("FS(F)F", "S"), ("CN(C)C", "N")],
)
def test_the_donors_below_five_coordination_and_the_pentafluorosulfanide_are_unchanged(smiles, element):
    mol = _hs(smiles)
    assert mol.GetAtomWithIdx(find_donor(mol)).GetSymbol() == element
