"""Structural calculators on a HELD hypervalent structure, each against an answer worked out here by hand.

The five molecules are a central atom with only terminal fluorines: ClF3, BrF3, ClF5, BrF5 and IF7. So, without
asking any calculator: no ring, no framework, no rotatable bond (every bond joins the centre to a terminal atom), no
carbon so no organic functional group, no stereogenic centre (every ligand is the same terminal element), one
constitution (a tautomer or stereoisomer set holds the molecule itself and nothing else), and a polar surface of zero
(TPSA counts N, O, S and P only). `benchmarks/hypervalent/refused_survey.py` is what chose these.

What passing means: the answer equals the hand answer on all five. It does not mean the calculator is meaningful for
hypervalent chemistry in general; the oracle is "nothing to find", so a calculator that found something would fail.
"""

from __future__ import annotations

import re

import pytest
from rdkit import Chem

from openchem.chem.calculation_input import HYPERVALENT_VERIFIED_CALCULATORS
from openchem.chem.stereo_elements import MAX_STEREO_COORDINATION, unassessed_centres
from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
from openchem.domain.molecule import MoleculeModel
from tests.test_chem_engine import _hypervalent_molblock
from tests.test_hypervalent_calculators import _compute, _facts, rig  # noqa: F401  (rig is a fixture)

#: name -> (centre, ligand, count)
MOLECULES = {
    "ClF3": ("Cl", "F", 3),
    "BrF3": ("Br", "F", 3),
    "ClF5": ("Cl", "F", 5),
    "BrF5": ("Br", "F", 5),
    "IF7": ("I", "F", 7),
}
#: The calculators this file verifies; each must be on the allowlist, and nothing else is added by it.
VERIFIED_HERE = (
    "stereocenters", "stereo_descriptors", "stereoisomers", "ring_systems", "structural_frameworks", "functional_groups",
    "torsion_table", "tautomers", "resonance_forms", "polar_surface_area",
)
NAMES = list(MOLECULES)


def _mol(rig, name):
    """The held molecule with its VSEPR conformer (that file's `_held` knows only its own four molecules)."""
    engine = rig.chemistry_engine
    model = MoleculeModel(display_name=name)
    engine.set_structure_from_molblock(model, _hypervalent_molblock(*MOLECULES[name]), allow_hypervalent=True)
    mol = engine.mol_from_model(model, allow_hypervalent=True)
    return search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]


def _formula(mol) -> dict[str, int]:
    out: dict[str, int] = {}
    for atom in mol.GetAtoms():
        out[atom.GetSymbol()] = out.get(atom.GetSymbol(), 0) + 1
    return out


def _expected_formula(name) -> dict[str, int]:
    centre, ligand, count = MOLECULES[name]
    return {centre: 1, ligand: count}


def test_every_verified_calculator_is_on_the_allowlist():
    assert set(VERIFIED_HERE) <= HYPERVALENT_VERIFIED_CALCULATORS


@pytest.mark.parametrize("name", NAMES)
def test_no_stereogenic_centre_by_the_per_atom_calculator(rig, name):  # noqa: F811
    result = _compute(rig, "stereocenters", _mol(rig, name))
    assert result.values == {}, "all ligands are one terminal element: nothing here can be stereogenic"


@pytest.mark.parametrize("name", NAMES)
def test_stereo_descriptors_say_not_assessed_exactly_above_four_neighbours(rig, name):  # noqa: F811
    centre, _ligand, count = MOLECULES[name]
    mol = _mol(rig, name)
    facts = " | ".join(v for values in _facts(_compute(rig, "stereo_descriptors", mol)).values() for v in values)
    assert "No stereo elements" in facts
    noted = "not assessed" in facts
    # The hand rule: more than MAX_STEREO_COORDINATION neighbours is NOT assessed, whatever RDKit perceives.
    assert noted == (count > MAX_STEREO_COORDINATION), facts
    if noted:
        assert "1 centre(s)" in facts, facts


@pytest.mark.parametrize("name", NAMES)
def test_unassessed_centres_are_the_overcoordinated_atoms(rig, name):  # noqa: F811
    mol = _mol(rig, name)
    assert unassessed_centres(mol) == ([0] if MOLECULES[name][2] > MAX_STEREO_COORDINATION else [])


@pytest.mark.parametrize("calculator_id", ["stereoisomers", "tautomers"])
@pytest.mark.parametrize("name", NAMES)
def test_a_set_of_constitutions_holds_the_molecule_itself_and_nothing_else(rig, name, calculator_id):  # noqa: F811
    result = _compute(rig, calculator_id, _mol(rig, name))
    assert len(result.entries) == 1, f"{calculator_id}: {len(result.entries)} entries"
    entry_mol = Chem.MolFromMolBlock(result.entries[0].molblock, sanitize=False, removeHs=False)
    assert entry_mol is not None
    assert _formula(entry_mol) == _expected_formula(name)
    assert entry_mol.GetNumBonds() == MOLECULES[name][2]
    assert all(bond.GetBondTypeAsDouble() == 1.0 for bond in entry_mol.GetBonds())


@pytest.mark.parametrize("name", NAMES)
def test_no_resonance_forms_no_framework_no_rings(rig, name):  # noqa: F811
    mol = _mol(rig, name)
    assert _compute(rig, "resonance_forms", mol).entries == []
    frameworks = _compute(rig, "structural_frameworks", mol)
    assert frameworks.entries == [] and "acyclic" in frameworks.name
    rings = _compute(rig, "ring_systems", mol)
    assert rings.values == {}
    assert "acyclic" in str(rings.provenance.parameters.get("summary", ""))


@pytest.mark.parametrize("name", NAMES)
def test_no_functional_group_in_a_molecule_without_carbon(rig, name):  # noqa: F811
    assert _compute(rig, "functional_groups", _mol(rig, name)).values == {}


@pytest.mark.parametrize("name", NAMES)
def test_no_rotatable_bond_when_every_bond_ends_at_a_terminal_atom(rig, name):  # noqa: F811
    labels = _facts(_compute(rig, "torsion_table", _mol(rig, name)))
    assert labels["Rotatable bonds"] == ["0"]


@pytest.mark.parametrize("name", NAMES)
def test_polar_surface_area_is_zero_because_no_n_o_s_or_p(rig, name):  # noqa: F811
    labels = _facts(_compute(rig, "polar_surface_area", _mol(rig, name)))
    assert float(re.sub(r"[^0-9.\-]", "", labels["Polar surface area"][0])) == 0.0
    # The companion 2D row must not invent a number for a microspecies it could not build.
    two_d = " ".join(labels.get("Polar Surface Area (2D)", []))
    assert "Could not build" in two_d or two_d == "", two_d
