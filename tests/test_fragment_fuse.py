"""RDKit fuse of a one-dummy fragment onto a selected canvas atom."""

from __future__ import annotations

from pathlib import Path

import pytest
from rdkit import Chem
from rdkit.Chem import rdDepictor

from openchem.chem.engine import ChemistryEngine
from openchem.chem.fragment_fuse import (
    FragmentAttachError,
    dummy_canonical_smiles,
    fragment_molblock_from_entry,
    fuse_fragment,
    fuse_linker,
    hydrogen_capped_inchikey,
    hydrogen_capped_mol,
    linker_molblock_for,
    methyl_capped_inchikey,
)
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


def test_double_and_triple_attachment_bonds_fuse():
    methane = _molblock("C")
    oxo = _molblock("*=O")
    fused = fuse_fragment(methane, 0, oxo)
    product = Chem.MolFromMolBlock(fused)
    assert Chem.MolToSmiles(product) == "C=O"
    nitride = _molblock("*#N")
    fused_n = fuse_fragment(methane, 0, nitride)
    product_n = Chem.MolFromMolBlock(fused_n)
    assert Chem.MolToSmiles(product_n) == "C#N"


_AROMATIC_ATTACH = (
    "\n     RDKit          2D\n\n  2  1  0  0  0  0  0  0  0  0999 V2000\n"
    "    0.0000    0.0000    0.0000 R   0  0  0  0  0  0  0  0  0  0  0  0\n"
    "    1.5000    0.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0\n"
    "  1  2  4  0\nM  END\n"
)


def test_aromatic_attachment_bond_is_refused():
    with pytest.raises(FragmentAttachError, match="attachment bond type"):
        fuse_fragment(_benzene(), 0, _AROMATIC_ATTACH)


def test_fuse_linker_connects_two_carbons():
    ethane = _molblock("CC")
    methylene = _molblock("*C*")
    fused = fuse_linker(ethane, 0, 1, linker_molblock_for(methylene))
    product = Chem.MolFromMolBlock(fused)
    assert Chem.MolToSmiles(product) == "C1CC1"
    ethylene = _molblock("*CC*")
    fused_e = fuse_linker(ethane, 0, 1, linker_molblock_for(ethylene))
    product_e = Chem.MolFromMolBlock(fused_e)
    assert Chem.MolToSmiles(product_e) == "C1CCC1"


def test_fuse_linker_refusals():
    ethane = _molblock("CC")
    methylene = linker_molblock_for(_molblock("*C*"))
    with pytest.raises(FragmentAttachError, match="two different canvas atoms"):
        fuse_linker(ethane, 0, 0, methylene)
    with pytest.raises(FragmentAttachError, match="exactly two dummy"):
        fuse_linker(ethane, 0, 1, FIXTURE.read_text(encoding="utf-8"))
    three = Chem.RWMol()
    c = three.AddAtom(Chem.Atom(6))
    for _ in range(3):
        d = three.AddAtom(Chem.Atom(0))
        three.AddBond(c, d, Chem.BondType.SINGLE)
    mol = three.GetMol()
    rdDepictor.Compute2DCoords(mol)
    with pytest.raises(FragmentAttachError, match="more than two dummy"):
        fuse_linker(ethane, 0, 1, Chem.MolToMolBlock(mol))
    mixed = Chem.RWMol()
    d1 = mixed.AddAtom(Chem.Atom(0))
    carbon = mixed.AddAtom(Chem.Atom(6))
    d2 = mixed.AddAtom(Chem.Atom(0))
    mixed.AddBond(d1, carbon, Chem.BondType.SINGLE)
    mixed.AddBond(carbon, d2, Chem.BondType.DOUBLE)
    mixed_mol = mixed.GetMol()
    rdDepictor.Compute2DCoords(mixed_mol)
    with pytest.raises(FragmentAttachError, match="both be single"):
        fuse_linker(ethane, 0, 1, Chem.MolToMolBlock(mixed_mol))
    with pytest.raises(FragmentAttachError, match="more than one dummy"):
        fuse_fragment(ethane, 0, methylene)


def test_valence_invalid_fuse_is_refused():
    neopentane = _molblock("CC(C)(C)C")
    with pytest.raises(FragmentAttachError, match="valence-invalid"):
        fuse_fragment(neopentane, 1, FIXTURE.read_text(encoding="utf-8"))


def test_parse_kind_missing_is_complete_and_fragment_is_explicit():
    assert parse_kind(None) is TemplateKind.COMPLETE_MOLECULE
    assert parse_kind("") is TemplateKind.COMPLETE_MOLECULE
    assert parse_kind("complete_molecule") is TemplateKind.COMPLETE_MOLECULE
    assert parse_kind("fragment") is TemplateKind.FRAGMENT


METHANE_INCHIKEY = "VNWKTOKETHGBQD-UHFFFAOYSA-N"
BENZENE_INCHIKEY = "UHOVQNZJYSORNB-UHFFFAOYSA-N"


def _fragment_entry(**kwargs) -> TemplateEntry:
    payload = {
        "id": "functional_group_fragments.methyl",
        "name": "Methyl",
        "category_id": "functional_group_fragments",
        "smiles": "*C",
        "kind": TemplateKind.FRAGMENT,
    }
    payload.update(kwargs)
    return TemplateEntry(**payload)


def test_fragment_molblock_from_entry_smiles_keeps_one_dummy_and_does_not_mutate():
    entry = _fragment_entry()
    original = entry.smiles
    drawn = fragment_molblock_from_entry(entry)
    mol = Chem.MolFromMolBlock(drawn, sanitize=False, removeHs=False)
    assert mol is not None
    dummies = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() == 0]
    assert dummies == [0] or len(dummies) == 1
    assert mol.GetNumConformers() == 1
    assert entry.smiles == original
    assert entry.molblock is None


def test_fragment_molblock_from_entry_molblock_keeps_one_dummy():
    drawn = fragment_molblock_from_entry(
        _fragment_entry(smiles=None, molblock=FIXTURE.read_text(encoding="utf-8"))
    )
    mol = Chem.MolFromMolBlock(drawn, sanitize=False, removeHs=False)
    assert sum(1 for a in mol.GetAtoms() if a.GetAtomicNum() == 0) == 1


def test_fragment_molblock_from_entry_refusals():
    with pytest.raises(FragmentAttachError, match="only fragment"):
        fragment_molblock_from_entry(
            TemplateEntry(id="x", name="x", category_id="x", smiles="C", kind=TemplateKind.COMPLETE_MOLECULE)
        )
    with pytest.raises(FragmentAttachError, match="no dummy"):
        fragment_molblock_from_entry(_fragment_entry(smiles="CC"))
    two = "*C*"
    with pytest.raises(FragmentAttachError, match="more than one dummy"):
        fragment_molblock_from_entry(_fragment_entry(smiles=two))
    with pytest.raises(FragmentAttachError, match="could not be read"):
        fragment_molblock_from_entry(_fragment_entry(smiles="not-a-smiles"))
    with pytest.raises(FragmentAttachError, match="could not be read"):
        fragment_molblock_from_entry(_fragment_entry(smiles=None, molblock="not a molblock"))


def test_aromatic_attachment_from_entry_is_refused_double_is_kept():
    drawn = fragment_molblock_from_entry(
        _fragment_entry(smiles=None, molblock=_double_attach_molblock())
    )
    mol = Chem.MolFromMolBlock(drawn, sanitize=False, removeHs=False)
    dummy = next(a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() == 0)
    neighbour = mol.GetAtomWithIdx(dummy).GetNeighbors()[0].GetIdx()
    assert mol.GetBondBetweenAtoms(dummy, neighbour).GetBondType() == Chem.BondType.DOUBLE
    with pytest.raises(FragmentAttachError, match="attachment bond type"):
        fragment_molblock_from_entry(_fragment_entry(smiles=None, molblock=_AROMATIC_ATTACH))


def _double_attach_molblock() -> str:
    em = Chem.RWMol()
    dummy = em.AddAtom(Chem.Atom(0))
    carbon = em.AddAtom(Chem.Atom(6))
    em.AddBond(dummy, carbon, Chem.BondType.DOUBLE)
    mol = em.GetMol()
    rdDepictor.Compute2DCoords(mol)
    return Chem.MolToMolBlock(mol)


def test_dummy_canonical_smiles_ignores_traversal_and_dummy_maps():
    assert dummy_canonical_smiles(smiles="*CCC") == dummy_canonical_smiles(smiles="CCC*")
    assert dummy_canonical_smiles(smiles="*CCC") != dummy_canonical_smiles(smiles="*C(C)C")
    mapped = dummy_canonical_smiles(smiles="[*:1]CCC")
    assert mapped == dummy_canonical_smiles(smiles="*CCC")
    assert dummy_canonical_smiles(smiles="*c1ncccc1") != dummy_canonical_smiles(smiles="*c1ccncc1")
    assert dummy_canonical_smiles(smiles="*C[C@H](C)O") != dummy_canonical_smiles(
        smiles="*C[C@@H](C)O"
    )


def test_methyl_capped_mesyl_is_dimethyl_sulfone():
    from rdkit.Chem.inchi import MolToInchiKey

    analog = Chem.MolFromSmiles("CS(=O)(=O)C")
    assert methyl_capped_inchikey(smiles="*S(=O)(=O)C") == MolToInchiKey(analog)


def test_hydrogen_capped_mol_copies_and_pins_inchikey():
    methyl = "*C"
    mol = Chem.MolFromSmiles(methyl)
    before = Chem.MolToSmiles(mol)
    capped = hydrogen_capped_mol(smiles=methyl)
    assert Chem.MolToSmiles(mol) == before
    assert not any(atom.GetAtomicNum() == 0 for atom in capped.GetAtoms())
    assert hydrogen_capped_inchikey(smiles=methyl) == METHANE_INCHIKEY
    assert hydrogen_capped_inchikey(smiles="*c1ccccc1") == BENZENE_INCHIKEY
    with pytest.raises(FragmentAttachError, match="more than one dummy"):
        hydrogen_capped_mol(smiles="*C*")
    with pytest.raises(FragmentAttachError, match="no dummy"):
        hydrogen_capped_mol(smiles="CC")
    with pytest.raises(FragmentAttachError, match="valence-invalid"):
        hydrogen_capped_mol(smiles="*=O")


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
