"""The Hueckel analysis says so when a ring heteroatom's lone pair is not counted.

Measured on the shipped solver: pyrrole and furan are given 5 pi electrons on 5 centres, where the aromatic sextet is 6. The older caveat only said
heteroatom densities were 'indicative only', which understated it: the occupation itself is one electron short.
"""

import pytest
from rdkit import Chem

from openchem.chem.huckel import compute_huckel_analysis, lone_pair_donors, pi_system_atoms, solve_huckel

DONOR_NOTE = "counted with one pi electron like every other centre, not two"


def mol(smiles):
    return Chem.MolFromSmiles(smiles)


def text(smiles, **parameters):
    return " ".join(compute_huckel_analysis(mol(smiles), "u", parameters).matched)


@pytest.mark.parametrize("smiles", ["c1cc[nH]c1", "c1ccoc1", "c1ccsc1", "c1c[nH]cn1"])
def test_a_pyrrole_type_heteroatom_is_named_as_one_electron_short(smiles):
    assert DONOR_NOTE in text(smiles)


@pytest.mark.parametrize("smiles", ["c1ccccc1", "c1ccncc1", "C=CC=C", "[cH-]1cccc1", "Nc1ccccc1"])
def test_systems_whose_electron_count_is_right_get_no_donor_note(smiles):
    assert DONOR_NOTE not in text(smiles)


def test_the_note_is_backed_by_the_count_it_describes():
    for smiles in ("c1cc[nH]c1", "c1ccoc1"):
        result = solve_huckel(mol(smiles))
        assert len(result.atom_indices) == 5 and sum(result.occupations) == 5
    assert solve_huckel(mol("c1cc[nH]c1"), pi_electrons=6).total_pi_energy == pytest.approx(
        solve_huckel(mol("[cH-]1cccc1")).total_pi_energy
    )


def test_a_person_who_set_the_electron_count_is_not_told_it_is_short():
    assert DONOR_NOTE not in text("c1cc[nH]c1", pi_electrons=6)


def test_donors_are_found_only_inside_the_pi_system():
    pyrrole = mol("c1cc[nH]c1")
    assert lone_pair_donors(pyrrole, pi_system_atoms(pyrrole)) == [3]
    aniline = mol("Nc1ccccc1")  # the amino nitrogen is not a pi centre here, so it is not found either
    assert lone_pair_donors(aniline, pi_system_atoms(aniline)) == []
