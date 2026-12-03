"""RDKit fuse of a one-dummy fragment onto a selected canvas atom."""

from __future__ import annotations

from pathlib import Path

import pytest
from rdkit import Chem
from rdkit.Chem import rdDepictor

from openchem.chem.engine import ChemistryEngine
from openchem.chem.fragment_fuse import FragmentAttachError, fuse_fragment
from openchem.chem.structure_templates import molblock_for
from openchem.domain.structure_template import TemplateEntry, TemplateKind, parse_kind

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ketcher" / "methyl_fragment.mol"


def _benzene() -> str:
    engine = ChemistryEngine()
    return molblock_for(TemplateEntry(id="a", name="a", category_id="x", smiles="c1ccccc1"), engine)


def _molblock(smiles: str) -> str:
    engine = ChemistryEngine()
    mol = engine.mol_from_smiles(smiles)
    rdDepictor.Compute2DCoords(mol)
    return Chem.MolToMolBlock(mol)


def test_methyl_on_benzene_consumes_the_dummy_and_stays_one_molecule():
    fused = fuse_fragment(_benzene(), 0, FIXTURE.read_text(encoding="utf-8"))
    mol = Chem.MolFromMolBlock(fused, sanitize=False, removeHs=False)
    assert mol is not None
    assert not any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms())
    assert mol.GetNumAtoms() == 7
    assert len(Chem.GetMolFrags(mol)) == 1
    symbols = [atom.GetSymbol() for atom in mol.GetAtoms()]
    assert symbols.count("C") == 7


def test_refusals():
    benzene = _benzene()
    methyl = FIXTURE.read_text(encoding="utf-8")
    with pytest.raises(FragmentAttachError, match="empty"):
        fuse_fragment("", 0, methyl)
    with pytest.raises(FragmentAttachError, match="no longer on the canvas"):
        fuse_fragment(benzene, 99, methyl)
    with pytest.raises(FragmentAttachError, match="no dummy atom"):
        fuse_fragment(benzene, 0, benzene)
    two_em = Chem.RWMol()
    d1 = two_em.AddAtom(Chem.Atom(0))
    carbon = two_em.AddAtom(Chem.Atom(6))
    d2 = two_em.AddAtom(Chem.Atom(0))
    two_em.AddBond(d1, carbon, Chem.BondType.SINGLE)
    two_em.AddBond(carbon, d2, Chem.BondType.SINGLE)
    two = two_em.GetMol()
    rdDepictor.Compute2DCoords(two)
    with pytest.raises(FragmentAttachError, match="more than one dummy"):
        fuse_fragment(benzene, 0, Chem.MolToMolBlock(two))
    detached = (
        "\n     RDKit          2D\n\n  2  0  0  0  0  0  0  0  0  0999 V2000\n"
        "    0.0000    0.0000    0.0000 R   0  0  0  0  0  0  0  0  0  0  0  0\n"
        "    1.5000    0.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0\n"
        "M  END\n"
    )
    with pytest.raises(FragmentAttachError, match="detached"):
        fuse_fragment(benzene, 0, detached)


def test_dummy_with_two_neighbours_is_refused():
    em = Chem.RWMol()
    dummy = em.AddAtom(Chem.Atom(0))
    a = em.AddAtom(Chem.Atom(6))
    b = em.AddAtom(Chem.Atom(6))
    em.AddBond(dummy, a, Chem.BondType.SINGLE)
    em.AddBond(dummy, b, Chem.BondType.SINGLE)
    mol = em.GetMol()
    rdDepictor.Compute2DCoords(mol)
    with pytest.raises(FragmentAttachError, match="more than one neighbour"):
        fuse_fragment(_benzene(), 0, Chem.MolToMolBlock(mol))


def test_double_attachment_bond_is_refused():
    em = Chem.RWMol()
    dummy = em.AddAtom(Chem.Atom(0))
    carbon = em.AddAtom(Chem.Atom(6))
    em.AddBond(dummy, carbon, Chem.BondType.DOUBLE)
    mol = em.GetMol()
    rdDepictor.Compute2DCoords(mol)
    with pytest.raises(FragmentAttachError, match="attachment bond type"):
        fuse_fragment(_benzene(), 0, Chem.MolToMolBlock(mol))


def test_valence_invalid_fuse_is_refused():
    neopentane = _molblock("CC(C)(C)C")
    with pytest.raises(FragmentAttachError, match="valence-invalid"):
        fuse_fragment(neopentane, 1, FIXTURE.read_text(encoding="utf-8"))


def test_parse_kind_missing_is_complete_and_fragment_is_explicit():
    assert parse_kind(None) is TemplateKind.COMPLETE_MOLECULE
    assert parse_kind("") is TemplateKind.COMPLETE_MOLECULE
    assert parse_kind("complete_molecule") is TemplateKind.COMPLETE_MOLECULE
    assert parse_kind("fragment") is TemplateKind.FRAGMENT


def test_complete_molecule_path_still_refuses_dummy_atoms():
    with pytest.raises(Exception, match="dummy atoms"):
        molblock_for(
            TemplateEntry(
                id="x",
                name="x",
                category_id="x",
                molblock=FIXTURE.read_text(encoding="utf-8"),
                kind=TemplateKind.COMPLETE_MOLECULE,
            )
        )
