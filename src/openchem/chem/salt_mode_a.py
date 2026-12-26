"""Mode A: two parent molecules and two product ions, no pKa.

Does not invent a microspecies. Metal hydroxide is workflow 3, not workflow 1.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from rdkit import Chem

from openchem.chem.salt_components import (
    IdentityRefusal,
    fragment_formal_charge,
    fragment_key,
)
from openchem.domain.salt_stoichiometry import (
    KIND_ION,
    KIND_METAL_HYDROXIDE,
    KIND_MOLECULAR_NEUTRAL,
    ModeAComposition,
    ModeARefusal,
    ModeASpecies,
    compose_hydroxide_neutralization,
    compose_mode_a,
    compose_supplied_ions,
)

#: Atomic number > 1 and not in this set may be a metal for hydroxide parse.
NONMETALS = frozenset(
    {
        "H",
        "He",
        "B",
        "C",
        "N",
        "O",
        "F",
        "Ne",
        "Si",
        "P",
        "S",
        "Cl",
        "Ar",
        "Ge",
        "As",
        "Se",
        "Br",
        "Kr",
        "Sb",
        "Te",
        "I",
        "Xe",
        "At",
        "Rn",
    }
)

#: Connected M–O may be an ordinary single bond or RDKit's dative depiction.
_METAL_OXYGEN_BONDS = frozenset({Chem.BondType.SINGLE, Chem.BondType.DATIVE})


@dataclass(frozen=True)
class MetalHydroxideParse:
    metal: str
    n: int
    hydroxide: ModeASpecies
    cation: ModeASpecies


def _counts(mol: Chem.Mol) -> tuple[tuple[str, int], ...]:
    """Heavy-atom symbols plus GetTotalNumHs; explicit H atoms are not counted twice."""
    tallies: Counter[str] = Counter()
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 1:
            continue
        tallies[atom.GetSymbol()] += 1
        tallies["H"] += _attached_hydrogen_count(atom)
    return tuple(sorted((el, n) for el, n in tallies.items() if n))


def _is_metal(atom: Chem.Atom) -> bool:
    return atom.GetAtomicNum() > 1 and atom.GetSymbol() not in NONMETALS


def _unsupported(reason: str) -> ModeARefusal:
    return ModeARefusal(code="unsupported_hydroxide", reason=reason)


def _only_metal_oxygen_hydrogen(mol: Chem.Mol) -> bool:
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0:
            return False
        symbol = atom.GetSymbol()
        if symbol in {"O", "H"} or _is_metal(atom):
            continue
        return False
    return True


def _attached_hydrogen_count(atom: Chem.Atom) -> int:
    # AddHs makes hydrogens real atoms and can leave GetTotalNumHs() at 0;
    # [OH-] can leave GetNumImplicitHs() at 0 with GetTotalNumHs() == 1.
    explicit = sum(1 for nbr in atom.GetNeighbors() if nbr.GetAtomicNum() == 1)
    return max(explicit + atom.GetNumImplicitHs(), atom.GetTotalNumHs())


def _is_hydroxide_fragment(frag: Chem.Mol) -> bool:
    if frag.GetNumHeavyAtoms() != 1:
        return False
    heavy = next(a for a in frag.GetAtoms() if a.GetAtomicNum() != 1)
    if heavy.GetSymbol() != "O":
        return False
    if fragment_formal_charge(frag) != -1:
        return False
    return _attached_hydrogen_count(heavy) == 1


def _metal_only_fragment(frag: Chem.Mol) -> Chem.Atom | None:
    metals = [a for a in frag.GetAtoms() if _is_metal(a)]
    others = [
        a
        for a in frag.GetAtoms()
        if a.GetAtomicNum() != 1 and not _is_metal(a)
    ]
    if len(metals) != 1 or others:
        return None
    if fragment_formal_charge(frag) <= 0:
        return None
    return metals[0]


def _cation_species(metal: str, charge: int) -> ModeASpecies | IdentityRefusal:
    smiles = f"[{metal}+]" if charge == 1 else f"[{metal}+{charge}]"
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return IdentityRefusal(
            code="unsanitizable",
            reason="The spectator metal cation could not be built.",
        )
    key = fragment_key(mol)
    if isinstance(key, IdentityRefusal):
        return key
    return ModeASpecies(key, charge, KIND_ION, _counts(mol))


def _hydroxide_species(mol: Chem.Mol) -> ModeASpecies | IdentityRefusal:
    key = fragment_key(mol)
    if isinstance(key, IdentityRefusal):
        return key
    return ModeASpecies(key, 0, KIND_METAL_HYDROXIDE, _counts(mol))


def _finish_parse(
    mol: Chem.Mol, metal: str, n: int
) -> MetalHydroxideParse | IdentityRefusal | ModeARefusal:
    hydroxide = _hydroxide_species(mol)
    if isinstance(hydroxide, IdentityRefusal):
        return hydroxide
    cation = _cation_species(metal, n)
    if isinstance(cation, IdentityRefusal):
        return _unsupported(cation.reason)
    return MetalHydroxideParse(metal=metal, n=n, hydroxide=hydroxide, cation=cation)


def _parse_connected(mol: Chem.Mol) -> MetalHydroxideParse | ModeARefusal | IdentityRefusal | None:
    metals = [a for a in mol.GetAtoms() if _is_metal(a)]
    if len(metals) != 1:
        if _only_metal_oxygen_hydrogen(mol) and metals:
            return _unsupported("A metal hydroxide must contain exactly one metal atom.")
        return None
    if not _only_metal_oxygen_hydrogen(mol):
        return None
    metal_atom = metals[0]
    oxygens = [a for a in mol.GetAtoms() if a.GetSymbol() == "O"]
    if not oxygens:
        return None
    if fragment_formal_charge(mol) != 0:
        return _unsupported(
            "A connected metal hydroxide must be drawn with net charge 0."
        )
    for oxygen in oxygens:
        bond = mol.GetBondBetweenAtoms(metal_atom.GetIdx(), oxygen.GetIdx())
        if bond is None or bond.GetBondType() not in _METAL_OXYGEN_BONDS:
            return _unsupported("Each hydroxide oxygen must be bonded to the metal.")
        if _attached_hydrogen_count(oxygen) != 1:
            return _unsupported("Each oxygen must be an OH group, not an oxo.")
        for neighbor in oxygen.GetNeighbors():
            if neighbor.GetIdx() == metal_atom.GetIdx():
                continue
            if neighbor.GetAtomicNum() != 1:
                return _unsupported("A hydroxide oxygen may not carry another ligand.")
    n = len(oxygens)
    return _finish_parse(mol, metal_atom.GetSymbol(), n)


def _parse_disconnected(
    mol: Chem.Mol, frags: tuple[Chem.Mol, ...]
) -> MetalHydroxideParse | ModeARefusal | IdentityRefusal | None:
    metal_frag = None
    hydroxides: list[Chem.Mol] = []
    leftover = False
    for frag in frags:
        metal_atom = _metal_only_fragment(frag)
        if metal_atom is not None:
            if metal_frag is not None:
                return _unsupported("A metal hydroxide must contain exactly one metal atom.")
            metal_frag = frag
            continue
        if _is_hydroxide_fragment(frag):
            hydroxides.append(frag)
            continue
        leftover = True
    if metal_frag is None:
        return None
    metal_atom = next(a for a in metal_frag.GetAtoms() if _is_metal(a))
    n = len(hydroxides)
    z = fragment_formal_charge(metal_frag)
    if leftover:
        if _only_metal_oxygen_hydrogen(mol):
            return _unsupported("Disconnected hydroxide may contain only the metal and OH fragments.")
        return None
    if n < 1:
        return None
    if z != n:
        return _unsupported("The metal charge must equal the number of hydroxide fragments.")
    return _finish_parse(mol, metal_atom.GetSymbol(), n)


def parse_metal_hydroxide(
    mol: Chem.Mol,
) -> MetalHydroxideParse | ModeARefusal | IdentityRefusal | None:
    """Tri-state: parsed hydroxide, unsupported hydroxide-like, or not a hydroxide."""
    if any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms()):
        if any(_is_metal(atom) or atom.GetSymbol() == "O" for atom in mol.GetAtoms()):
            return _unsupported("A dummy atom is not a metal in a hydroxide.")
        return None
    metals = [atom for atom in mol.GetAtoms() if _is_metal(atom)]
    if not metals:
        return None
    frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=False)
    if len(frags) == 1:
        return _parse_connected(mol)
    return _parse_disconnected(mol, frags)


def _kind(mol: Chem.Mol, charge: int) -> str:
    if charge != 0:
        return KIND_ION
    return KIND_MOLECULAR_NEUTRAL


def species_from_mol(
    mol: Chem.Mol,
) -> ModeASpecies | IdentityRefusal | ModeARefusal:
    parsed = parse_metal_hydroxide(mol)
    if isinstance(parsed, ModeARefusal):
        return parsed
    if isinstance(parsed, IdentityRefusal):
        return parsed
    if isinstance(parsed, MetalHydroxideParse):
        return parsed.hydroxide
    key = fragment_key(mol)
    if isinstance(key, IdentityRefusal):
        return key
    charge = fragment_formal_charge(mol)
    return ModeASpecies(key, charge, _kind(mol, charge), _counts(mol))


def compose_from_mols(
    base: Chem.Mol,
    acid: Chem.Mol,
    cation: Chem.Mol,
    anion: Chem.Mol,
) -> ModeAComposition | ModeARefusal | IdentityRefusal:
    parts = [species_from_mol(base), species_from_mol(acid), species_from_mol(cation), species_from_mol(anion)]
    for part in parts:
        if isinstance(part, (IdentityRefusal, ModeARefusal)):
            return part
    return compose_mode_a(parts[0], parts[1], parts[2], parts[3])


def compose_from_hydroxide_mols(
    hydroxide: Chem.Mol,
    acid: Chem.Mol,
    anion: Chem.Mol,
) -> ModeAComposition | ModeARefusal | IdentityRefusal:
    parsed = parse_metal_hydroxide(hydroxide)
    if parsed is None:
        return ModeARefusal(
            code="unsupported_parents",
            reason="The first structure is not a recognized metal hydroxide.",
        )
    if isinstance(parsed, (ModeARefusal, IdentityRefusal)):
        return parsed
    acid_species = species_from_mol(acid)
    anion_species = species_from_mol(anion)
    if isinstance(acid_species, (IdentityRefusal, ModeARefusal)):
        return acid_species
    if isinstance(anion_species, (IdentityRefusal, ModeARefusal)):
        return anion_species
    return compose_hydroxide_neutralization(
        parsed.hydroxide, acid_species, parsed.cation, anion_species
    )


def compose_from_ion_mols(
    cation: Chem.Mol,
    anion: Chem.Mol,
) -> ModeAComposition | ModeARefusal | IdentityRefusal:
    parts = [species_from_mol(cation), species_from_mol(anion)]
    for part in parts:
        if isinstance(part, (IdentityRefusal, ModeARefusal)):
            return part
    return compose_supplied_ions(parts[0], parts[1])
