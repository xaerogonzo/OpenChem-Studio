"""Mode A from four molecules: two parents and two product ions.

Contract: docs/SALT_COMPOSITION_DESIGN.md.
"""

from rdkit import Chem

from openchem.chem.salt_mode_a import (
    NONMETALS,
    MetalHydroxideParse,
    compose_from_hydroxide_mols,
    compose_from_mols,
    parse_metal_hydroxide,
    species_from_mol,
)
from openchem.domain.salt_stoichiometry import (
    KIND_METAL_HYDROXIDE,
    KIND_MOLECULAR_NEUTRAL,
    ModeAComposition,
    ModeARefusal,
    ModeASpecies,
)


def _mol(smiles: str) -> Chem.Mol:
    mol = Chem.MolFromSmiles(smiles)
    assert mol is not None
    return mol


def test_ethylamine_and_acetic_acid_mols_are_one_to_one() -> None:
    result = compose_from_mols(
        _mol("CCN"),
        _mol("CC(=O)O"),
        _mol("CC[NH3+]"),
        _mol("CC(=O)[O-]"),
    )
    assert result == ModeAComposition(
        cation_count=1, anion_count=1, charge_valid=True
    )


def test_sodium_hydroxide_and_acetic_acid_mols_are_refused() -> None:
    result = compose_from_mols(
        _mol("[Na]O"),
        _mol("CC(=O)O"),
        _mol("[Na+]"),
        _mol("CC(=O)[O-]"),
    )
    assert isinstance(result, ModeARefusal)
    assert result.code == "hydroxide_neutralization"


def test_ethylamine_and_sulfate_mols_are_refused() -> None:
    result = compose_from_mols(
        _mol("CCN"),
        _mol("S(=O)(=O)([O-])[O-]"),
        _mol("CC[NH3+]"),
        _mol("S(=O)(=O)([O-])[O-]"),
    )
    assert isinstance(result, ModeARefusal)
    assert result.code == "missing_proton_source"


def test_nonmetals_set_is_the_documented_closed_list() -> None:
    assert NONMETALS == frozenset(
        {
            "H", "He", "B", "C", "N", "O", "F", "Ne", "Si", "P", "S", "Cl",
            "Ar", "Ge", "As", "Se", "Br", "Kr", "Sb", "Te", "I", "Xe", "At", "Rn",
        }
    )


def test_connected_and_disconnected_sodium_hydroxide_parse() -> None:
    connected = parse_metal_hydroxide(_mol("[Na]O"))
    disconnected = parse_metal_hydroxide(_mol("[Na+].[OH-]"))
    assert isinstance(connected, MetalHydroxideParse)
    assert isinstance(disconnected, MetalHydroxideParse)
    assert connected.metal == disconnected.metal == "Na"
    assert connected.n == disconnected.n == 1
    assert connected.cation.charge == 1
    assert connected.cation.kind == "ion"
    assert dict(connected.cation.element_counts) == {"Na": 1}
    assert connected.cation.identity == disconnected.cation.identity
    assert connected.hydroxide.kind == KIND_METAL_HYDROXIDE


def test_connected_and_disconnected_calcium_hydroxide_parse() -> None:
    connected = parse_metal_hydroxide(_mol("[Ca](O)O"))
    disconnected = parse_metal_hydroxide(_mol("[Ca+2].[OH-].[OH-]"))
    assert isinstance(connected, MetalHydroxideParse)
    assert isinstance(disconnected, MetalHydroxideParse)
    assert connected.n == disconnected.n == 2
    assert connected.cation.identity == disconnected.cation.identity
    assert connected.cation.charge == 2


def test_connected_and_disconnected_aluminium_hydroxide_parse() -> None:
    connected = parse_metal_hydroxide(_mol("[Al](O)(O)O"))
    disconnected = parse_metal_hydroxide(_mol("[Al+3].[OH-].[OH-].[OH-]"))
    assert isinstance(connected, MetalHydroxideParse)
    assert isinstance(disconnected, MetalHydroxideParse)
    assert connected.n == disconnected.n == 3
    assert connected.cation.charge == 3


def test_explicit_hydrogen_sodium_hydroxide_parses() -> None:
    mol = Chem.AddHs(_mol("[Na]O"))
    parsed = parse_metal_hydroxide(mol)
    assert isinstance(parsed, MetalHydroxideParse)
    assert parsed.n == 1


def test_boric_acid_is_not_a_metal_hydroxide() -> None:
    parsed = parse_metal_hydroxide(_mol("B(O)(O)O"))
    assert parsed is None
    species = species_from_mol(_mol("B(O)(O)O"))
    assert isinstance(species, ModeASpecies)
    assert species.kind == KIND_MOLECULAR_NEUTRAL


def test_iron_oxyhydroxide_is_unsupported_not_a_molecular_parent() -> None:
    mol = _mol("O=[Fe]O")
    parsed = parse_metal_hydroxide(mol)
    assert isinstance(parsed, ModeARefusal)
    assert parsed.code == "unsupported_hydroxide"
    species = species_from_mol(mol)
    assert isinstance(species, ModeARefusal)
    assert species.code == "unsupported_hydroxide"


def test_two_metals_are_unsupported_hydroxide() -> None:
    mol = _mol("[Na]O[Na]")
    parsed = parse_metal_hydroxide(mol)
    assert isinstance(parsed, ModeARefusal)
    assert parsed.code == "unsupported_hydroxide"


def test_charge_mismatch_disconnected_hydroxide_is_unsupported() -> None:
    parsed = parse_metal_hydroxide(_mol("[Ca+2].[OH-]"))
    assert isinstance(parsed, ModeARefusal)
    assert parsed.code == "unsupported_hydroxide"


def test_dummy_atom_is_not_a_metal() -> None:
    mol = Chem.MolFromSmiles("*O")
    assert mol is not None
    parsed = parse_metal_hydroxide(mol)
    assert parsed is None or (
        isinstance(parsed, ModeARefusal) and parsed.code == "unsupported_hydroxide"
    )
    species = species_from_mol(mol)
    assert not isinstance(species, ModeASpecies) or species.kind != KIND_METAL_HYDROXIDE


def test_compose_from_hydroxide_mols_naoh_acetic() -> None:
    result = compose_from_hydroxide_mols(
        _mol("[Na]O"),
        _mol("CC(=O)O"),
        _mol("CC(=O)[O-]"),
    )
    assert result == ModeAComposition(
        cation_count=1, anion_count=1, charge_valid=True, water_count=1
    )


def test_compose_from_hydroxide_mols_calcium_acetic() -> None:
    result = compose_from_hydroxide_mols(
        _mol("[Ca](O)O"),
        _mol("CC(=O)O"),
        _mol("CC(=O)[O-]"),
    )
    assert result == ModeAComposition(
        cation_count=1, anion_count=2, charge_valid=True, water_count=2
    )
