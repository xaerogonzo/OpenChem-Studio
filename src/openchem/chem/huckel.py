"""Hückel molecular orbital analysis of a pi system.

Simple Hückel theory: build the adjacency matrix of the conjugated pi
system and diagonalize it. Orbital energies come out as E = alpha + x*beta,
so the eigenvalues ARE the x coefficients and everything is reported in
units of beta (beta is negative, so a larger x means a lower-energy, more
stable orbital).

Verified live against the closed-form answers before any of this was
written:

    benzene    orbital energies exactly [2, 1, 1, -1, -1, -2] beta
               pi electron density exactly 1.000 on every carbon
               total pi energy exactly 8.0 beta (textbook 6a + 8b)
               HOMO-LUMO gap exactly 2.0 beta
    butadiene  orbital energies exactly [1.618, 0.618, -0.618, -1.618]

One `numpy.linalg.eigh` gives eigenvalues AND eigenvectors, so orbitals,
densities, HOMO/LUMO and localization energies all fall out of the same
call -- switching from `eigvalsh` to `eigh` is the entire extra cost.

Field names are generic (orbital energies, coefficients, occupations)
rather than `huckel_*`, so Extended Hückel, PPP, CNDO or INDO could reuse
the shape. Deliberately NOT introducing a `HamiltonianResult` base class:
that is a hierarchy with exactly one implementation, which this project
has declined three times before.

WHAT THIS IS NOT: simple Hückel treats all pi centres as identical carbons
and all pi bonds as identical. Heteroatoms genuinely need adjusted alpha
and beta parameters, which this does not apply -- so a pyridine is
computed as if it were benzene. That is stated in the result rather than
left for someone to discover from a wrong nitrogen density.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from rdkit import Chem

from openchem.chem.calculator_options import apply_microspecies, decimals, microspecies_note
from openchem.domain.common import (
    ATOM_BASIS,
    PI_SYSTEM,
    TOTAL,
    CacheState,
    Provenance,
    declare_total,
)
from openchem.domain.report import ReportResult
from openchem.chem.report_adapter import report_from_fields
from openchem.domain.scientific_result import PerAtomDataset

#: Two electrons per filled orbital.
_ELECTRONS_PER_ORBITAL = 2


@dataclass(frozen=True)
class HuckelResult:
    """Generic molecular-orbital output, named so a different Hamiltonian
    could produce the same shape."""

    atom_indices: list[int]  # pi-system atoms, in matrix order
    orbital_energies: list[float]  # x in E = alpha + x*beta, descending
    orbital_coefficients: list[list[float]]  # per orbital, per atom
    occupations: list[int]
    electron_density: dict[int, float]  # molecule atom index -> pi density
    total_pi_energy: float  # in beta
    homo: float | None
    lumo: float | None
    #: Molecule atom index -> |c|^2 of the singly occupied orbital, for an odd pi-electron count (a radical); None for an even one.
    spin_density: dict[int, float] | None = None

    @property
    def homo_lumo_gap(self) -> float | None:
        if self.homo is None or self.lumo is None:
            return None
        return self.homo - self.lumo


def pi_system_atoms(mol: Chem.Mol) -> list[int]:
    """Atoms contributing a p orbital to a conjugated system: aromatic
    atoms, plus any atom in a double or triple bond, plus a carbon radical
    centre (one unpaired electron, so one p orbital and one pi electron: the
    benzyl and allyl CH2, which the double-bond rule alone left out)."""
    indices = set(_conjugated_atoms(mol))
    for nitrogen, oxygen in nitroxide_groups(mol):  # the N-O. pi pair: neither is in a double bond
        indices.update((nitrogen, oxygen))
    return sorted(indices)


def _conjugated_atoms(mol: Chem.Mol) -> set[int]:
    """The pi centres that need no parameters of their own: aromatic and multiple-bonded atoms and a carbon radical centre."""
    indices: set[int] = set()
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 6 and atom.GetNumRadicalElectrons() == 1:
            indices.add(atom.GetIdx())
    for atom in mol.GetAtoms():
        if atom.GetIsAromatic():
            indices.add(atom.GetIdx())
    for bond in mol.GetBonds():
        if bond.GetBondType() in (Chem.BondType.DOUBLE, Chem.BondType.TRIPLE, Chem.BondType.AROMATIC):
            indices.add(bond.GetBeginAtomIdx())
            indices.add(bond.GetEndAtomIdx())
    return indices


#: Streitwieser, Molecular Orbital Theory for Organic Chemists (1961), Table 3 (p. 135), for the nitroxide group R2N-O. only: the amine-type
#: (two-electron) nitrogen h = 1.5 with k(C-N) = 0.8, the one-electron oxygen h = 1.0, and k(N-O) = 0.7. Taken as printed and fixed in
#: `benchmarks/open_shell/huckel_nitroxide.py` BEFORE the comparison with ORCA was run; no value was adjusted afterwards. alpha_X = alpha + h*beta,
#: beta_CX = k*beta, in the same sign convention as the carbon-only matrix (a larger x is a more stable orbital).
NITROXIDE_H_N = 1.5
#: The one-electron nitroxide oxygen's alpha offset, h(O), in units of beta.
NITROXIDE_H_O = 1.0
#: The C-N resonance integral of the nitroxide, k(C-N), in units of beta.
NITROXIDE_K_CN = 0.8
#: The N-O resonance integral of the nitroxide, k(N-O), in units of beta.
NITROXIDE_K_NO = 0.7


def nitroxide_groups(mol: Chem.Mol) -> list[tuple[int, int]]:
    """(nitrogen, oxygen) atom indices of every nitroxide R2N-O. in the structure: a neutral oxygen with one radical electron and one single bond,
    to a neutral three-coordinate non-aromatic nitrogen that carries no radical electron."""
    groups: list[tuple[int, int]] = []
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() != 8 or atom.GetNumRadicalElectrons() != 1 or atom.GetFormalCharge() != 0 or atom.GetTotalDegree() != 1:
            continue
        neighbour = atom.GetNeighbors()[0]
        bond = mol.GetBondBetweenAtoms(atom.GetIdx(), neighbour.GetIdx())
        if (
            neighbour.GetAtomicNum() == 7
            and neighbour.GetFormalCharge() == 0
            and not neighbour.GetIsAromatic()
            and neighbour.GetNumRadicalElectrons() == 0
            and neighbour.GetTotalDegree() == 3
            and bond.GetBondType() == Chem.BondType.SINGLE
        ):
            groups.append((neighbour.GetIdx(), atom.GetIdx()))
    return groups


def solve_huckel(mol: Chem.Mol, pi_electrons: int | None = None) -> HuckelResult | None:
    """Diagonalize the pi-system adjacency matrix.

    `pi_electrons` defaults to one per pi centre, which is right for a
    neutral hydrocarbon pi system (benzene: 6 atoms, 6 electrons).
    """
    indices = pi_system_atoms(mol)
    if len(indices) < 2:
        return None
    position = {atom_index: slot for slot, atom_index in enumerate(indices)}

    size = len(indices)
    hamiltonian = np.zeros((size, size))
    nitroxides = nitroxide_groups(mol)
    nitroxide_n = {n for n, _ in nitroxides}
    nitroxide_o = {o for _, o in nitroxides}
    for index in nitroxide_n:
        hamiltonian[position[index]][position[index]] = NITROXIDE_H_N
    for index in nitroxide_o:
        hamiltonian[position[index]][position[index]] = NITROXIDE_H_O
    for bond in mol.GetBonds():
        begin, end = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if begin in position and end in position:
            # Off-diagonal = beta for bonded pi centres, 0 otherwise; the
            # diagonal (alpha) is taken as the zero of energy, except on the
            # nitroxide's own N and O (Streitwieser's h and k above).
            if {begin, end} & nitroxide_o:
                weight = NITROXIDE_K_NO
            elif {begin, end} & nitroxide_n:
                weight = NITROXIDE_K_CN
            else:
                weight = 1.0
            hamiltonian[position[begin]][position[end]] = weight
            hamiltonian[position[end]][position[begin]] = weight

    eigenvalues, eigenvectors = np.linalg.eigh(hamiltonian)
    order = np.argsort(eigenvalues)[::-1]  # most stable (largest x) first
    eigenvalues = eigenvalues[order]
    eigenvectors = eigenvectors[:, order]

    # Pi electrons = one per pi centre, MINUS the formal charge. Without
    # the charge term the two textbook aromatic ions come out wrong:
    # cyclopentadienyl anion got 5 electrons instead of 6 and tropylium
    # cation got 7 instead of 6, so neither showed the closed 6-electron
    # shell that makes them aromatic -- on exactly the species someone
    # would use to check a Huckel implementation.
    # A nitroxide's amine-type nitrogen gives its lone pair to the pi system: two electrons, not one.
    electrons = (size + len(nitroxide_n) - Chem.GetFormalCharge(mol)) if pi_electrons is None else pi_electrons
    electrons = max(0, min(electrons, 2 * size))
    occupations: list[int] = []
    remaining = electrons
    for _ in range(size):
        filled = min(_ELECTRONS_PER_ORBITAL, max(remaining, 0))
        occupations.append(filled)
        remaining -= filled

    density = {
        indices[atom_slot]: float(
            sum(
                occupation * eigenvectors[atom_slot, orbital] ** 2
                for orbital, occupation in enumerate(occupations)
            )
        )
        for atom_slot in range(size)
    }
    total_energy = float(
        sum(occupation * eigenvalues[orbital] for orbital, occupation in enumerate(occupations))
    )

    occupied = [i for i, occupation in enumerate(occupations) if occupation > 0]
    empty = [i for i, occupation in enumerate(occupations) if occupation == 0]
    homo = float(eigenvalues[occupied[-1]]) if occupied else None
    lumo = float(eigenvalues[empty[0]]) if empty else None
    singly = [i for i, occupation in enumerate(occupations) if occupation == 1]
    spin = {indices[slot]: float(eigenvectors[slot, singly[0]] ** 2) for slot in range(size)} if len(singly) == 1 else None

    return HuckelResult(
        atom_indices=indices,
        orbital_energies=[float(value) for value in eigenvalues],
        orbital_coefficients=[[float(v) for v in eigenvectors[:, i]] for i in range(size)],
        occupations=occupations,
        electron_density=density,
        total_pi_energy=total_energy,
        homo=homo,
        lumo=lumo,
        spin_density=spin,
    )


def _heteroatoms_present(mol: Chem.Mol, indices: list[int]) -> bool:
    """Whether the pi system holds a non-carbon atom that is NOT a nitroxide's own N or O (those carry real parameters)."""
    parametrised = {atom for pair in nitroxide_groups(mol) for atom in pair}
    return any(mol.GetAtomWithIdx(index).GetSymbol() != "C" and index not in parametrised for index in indices)


#: Refusal text for a molecule with fewer than two pi atoms.
_NO_PI_SYSTEM = (
    "This molecule has no conjugated pi system (needs at least two atoms in "
    "double, triple or aromatic bonds)."
)

#: Refusal text for an unpaired electron the one-electron-per-centre rule cannot place (measured scope: carbon radicals and dialkyl nitroxides only).
_OPEN_SHELL = (
    "Simple Huckel gives one pi electron to each pi centre, which is right for a carbon radical centre (benzyl, "
    "allyl) and, with Streitwieser's parameters, for a dialkyl nitroxide R2N-O. (its pi system the N-O pair alone), but not for a radical on any other heteroatom "
    "(NO, O2) or a carbene, whose pi electrons are not one per centre. An aryl or vinyl nitroxide is refused too (measured: simple "
    "Huckel puts about two and a half times too much of the unpaired electron on the ring). A structure with such an atom, or a nitroxide "
    "beside a second radical, is refused rather than given a pi system without it."
)


def nitroxide_pair_only(mol: Chem.Mol) -> bool:
    """Whether every nitroxide's nitrogen has no neighbour in the rest of the pi system, so its pi system is the N-O pair alone.

    The measured scope: dialkyl nitroxides agreed with ORCA (D <= 0.09 on N and O) and aryl ones did not (diphenylnitroxide's oxygen 0.214 off, because simple
    Hueckel puts about 2.5 times too much of the unpaired electron on the rings; `benchmarks/open_shell/huckel_nitroxide.py`).
    """
    conjugated = _conjugated_atoms(mol)
    return all(
        not any(neighbour.GetIdx() in conjugated for neighbour in mol.GetAtomWithIdx(nitrogen).GetNeighbors() if neighbour.GetIdx() != oxygen)
        for nitrogen, oxygen in nitroxide_groups(mol)
    )


def open_shell_refusal(mol: Chem.Mol) -> bool:
    """Does the structure carry unpaired electrons the one-electron-per-centre rule cannot place?

    A carbon with exactly one radical electron is a pi centre (see `pi_system_atoms`), and so is the oxygen of a nitroxide (it has real parameters,
    `nitroxide_groups`); any other radical atom is not. A nitroxide together with a second radical centre (a second nitroxide included) is refused too: the occupation rule
    fills an even electron count as a closed shell, which would be wrong for two unpaired electrons.
    """
    nitroxide_oxygens = {oxygen for _, oxygen in nitroxide_groups(mol)}
    if nitroxide_oxygens and not nitroxide_pair_only(mol):
        return True
    radical_atoms = [atom for atom in mol.GetAtoms() if atom.GetNumRadicalElectrons()]
    if nitroxide_oxygens and len(radical_atoms) > 1:  # two unpaired electrons: a biradical the occupation rule would fill as a closed shell
        return True
    return any(
        atom.GetIdx() not in nitroxide_oxygens and not (atom.GetAtomicNum() == 6 and atom.GetNumRadicalElectrons() == 1)
        for atom in radical_atoms
    )


#: Appended to a report that contains a nitroxide group, naming where its parameters come from and what its spin density is.
_NITROXIDE_NOTE = (
    "Note: the nitroxide N and O use Streitwieser's Table 3 values (h 1.5 and 1.0, k 0.8 and 0.7), taken as printed; the spin density is the "
    "singly occupied orbital's square, a pi-only simple-Huckel figure, not a computed spin population."
)

#: Appended whenever the pi system holds a heteroatom that has no parameters of its own here (every one but a nitroxide's N and O).
_HETEROATOM_CAVEAT = (
    "Note: simple Huckel treats every pi centre as an identical carbon. This molecule "
    "contains heteroatoms, whose real alpha/beta parameters differ -- densities on those "
    "atoms are indicative only."
)


#: Added when a ring heteroatom donates its lone pair to the pi system. Measured on the shipped solver: pyrrole and furan get 5 electrons on 5 centres
#: (total pi energy 5.854 beta, gap 2.236 beta), where the aromatic sextet is 6; setting the count to 6 gives 6.472 beta, the cyclopentadienyl anion's value.
_DONOR_CAVEAT = (
    "Note: a ring heteroatom that donates a lone pair to the pi system (the NH of pyrrole, the O of furan, the S of thiophene) is counted "
    "with one pi electron like every other centre, not two, so the electron count, the total pi energy, the HOMO-LUMO gap and every "
    "density are for a ring one electron short of its aromatic sextet. Set the 'Pi electrons' option to override the count."
)


def lone_pair_donors(mol: Chem.Mol, indices: list[int]) -> list[int]:
    """Pi-system atoms that are pyrrole-type: an aromatic N with three connections (hydrogen included), or an aromatic O or S with two.

    Each gives two electrons to the ring, which the one-electron-per-centre rule does not count. A pyridine-type nitrogen (two connections) gives one and
    is not listed. A donor OUTSIDE the pi system (the nitrogen of aniline, an ether oxygen) is not in `indices` at all and is not found here.
    """
    donors: list[int] = []
    for index in indices:
        atom = mol.GetAtomWithIdx(index)
        if not atom.GetIsAromatic():
            continue
        symbol, degree = atom.GetSymbol(), atom.GetTotalDegree()
        if (symbol == "N" and degree == 3) or (symbol in ("O", "S") and degree == 2):
            donors.append(index)
    return donors


def compute_huckel_analysis(
    mol: Chem.Mol, molecule_uuid: str, parameters: dict[str, Any] | None = None
) -> ReportResult:
    """The "quantum" category's Huckel calculator."""
    parameters = parameters or {}
    target = apply_microspecies(mol, parameters)
    override = parameters.get("pi_electrons", 0)
    if open_shell_refusal(target):
        return report_from_fields(
            alert_id="huckel_analysis",
            name="Huckel Analysis",
            molecule_uuid=molecule_uuid,
            matched=[],
            category="quantum",
            cache_state=CacheState.FAILED,
            error=_OPEN_SHELL,
            error_summary="Unpaired electrons",
            inapplicable=True,
            provenance=Provenance(created_by="core", method="huckel", parameters={"refusal": "OPEN_SHELL"}),
        )
    result = solve_huckel(target, pi_electrons=int(override) or None)
    if result is None:
        return report_from_fields(
            alert_id="huckel_analysis",
            name="Huckel Analysis",
            molecule_uuid=molecule_uuid,
            matched=[],
            category="quantum",
            cache_state=CacheState.FAILED,
            error=_NO_PI_SYSTEM,
            error_summary="No pi system",
            inapplicable=True,
            provenance=Provenance(created_by="core", method="huckel", parameters={"refusal": "NO_PI_SYSTEM"}),
        )

    places = decimals(parameters)
    lines = [
        f"Pi system: {len(result.atom_indices)} atoms, {sum(result.occupations)} pi electrons",
        f"Total pi energy: {result.total_pi_energy:.{places}f} beta",
    ]
    if result.homo is not None:
        lines.append(f"HOMO: {result.homo:+.{places}f} beta")
    if result.lumo is not None:
        lines.append(f"LUMO: {result.lumo:+.{places}f} beta")
    if result.homo_lumo_gap is not None:
        lines.append(f"HOMO-LUMO gap: {result.homo_lumo_gap:.{places}f} beta")
    lines.append(
        "Orbital energies (beta): "
        + ", ".join(f"{value:+.{places}f}" for value in result.orbital_energies)
    )
    if result.spin_density is not None:
        shown = ", ".join(
            f"{target.GetAtomWithIdx(index).GetSymbol()}{index + 1} {value:.{places}f}"
            for index, value in sorted(result.spin_density.items())
            if value >= 0.005
        )
        lines.append(f"Spin density of the singly occupied orbital (atom, |c|^2): {shown}")
    if nitroxide_groups(target):
        lines.append(_NITROXIDE_NOTE)
    lines.extend(microspecies_note(parameters))
    if _heteroatoms_present(target, result.atom_indices):
        lines.append(_HETEROATOM_CAVEAT)
    if not int(override) and lone_pair_donors(target, result.atom_indices):
        lines.append(_DONOR_CAVEAT)

    return report_from_fields(
        alert_id="huckel_analysis",
        name="Huckel Analysis",
        molecule_uuid=molecule_uuid,
        matched=lines,
        category="quantum",
        provenance=Provenance(
            created_by="core",
            method="huckel",
            parameters={
                "total_pi_energy_beta": result.total_pi_energy,
                "homo_beta": result.homo,
                "lumo_beta": result.lumo,
            },
        ),
    )


def compute_pi_electron_density(
    mol: Chem.Mol, molecule_uuid: str, parameters: dict[str, Any] | None = None
) -> PerAtomDataset:
    """Per-atom pi electron density, projected onto the 2D and 3D views."""
    _places = decimals(parameters)
    parameters = parameters or {}
    target = apply_microspecies(mol, parameters)
    override = parameters.get("pi_electrons", 0)
    if open_shell_refusal(target):
        return PerAtomDataset(
            property_id="huckel_pi_density",
            name="Pi Electron Density (Huckel)",
            units="e",
            method="huckel",
            molecule_uuid=molecule_uuid,
            values={},
            cache_state=CacheState.FAILED,
            error=_OPEN_SHELL,
            error_summary="Unpaired electrons",
            inapplicable=True,
            provenance=Provenance(
                created_by="core", method="huckel",
                parameters={"decimal_places": _places, "refusal": "OPEN_SHELL"},
            ),
        )
    result = solve_huckel(target, pi_electrons=int(override) or None)
    if result is None:
        return PerAtomDataset(
            property_id="huckel_pi_density",
            name="Pi Electron Density (Huckel)",
            units="e",
            method="huckel",
            molecule_uuid=molecule_uuid,
            values={},
            cache_state=CacheState.FAILED,
            error=_NO_PI_SYSTEM,
            error_summary="No pi system",
            inapplicable=True,
            provenance=Provenance(
                created_by="core", method="huckel",
                parameters={"decimal_places": _places, "refusal": "NO_PI_SYSTEM"},
            ),
        )
    return PerAtomDataset(
        property_id="huckel_pi_density",
        name="Pi Electron Density (Huckel)",
        units="e",
        method="huckel",
        molecule_uuid=molecule_uuid,
        values=result.electron_density,
        provenance=Provenance(
            created_by="core",
            method="huckel",
            parameters={
                "decimal_places": _places,
                # ONLY the conjugated atoms have a value here, which is why
                # this basis exists at all -- a consumer that assumed every
                # atom was covered would draw a molecule mostly blank and
                # call it missing data. Aspirin gives 10 of 13.
                ATOM_BASIS: PI_SYSTEM,
                # Huckel populates the pi levels with a known electron
                # count and the density is that count redistributed, so
                # the sum returns it exactly -- a closed accounting rather
                # than a coincidence.
                TOTAL: declare_total(
                    sum(result.electron_density.values()),
                    "Pi electrons",
                    units="e",
                    basis=PI_SYSTEM,
                ),
            },
        ),
    )
