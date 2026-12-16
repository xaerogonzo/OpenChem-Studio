"""Fuse a one-dummy fragment onto a selected canvas atom.

Ketcher ``addFragment`` does not consume ``*``. This operation translates
the dummy onto the selected atom, removes the dummy, and bonds the dummy's
neighbour to that atom. Complete-molecule insert stays a separate path.
"""

from __future__ import annotations

from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Geometry import Point3D

from openchem.chem.engine import ChemistryEngine
from openchem.domain.structure_template import TemplateEntry, TemplateError, TemplateKind

SUPPORTED_ATTACHMENT_BONDS = frozenset(
    {Chem.BondType.SINGLE, Chem.BondType.DOUBLE, Chem.BondType.TRIPLE}
)
LINKER_ATTACHMENT_BONDS = frozenset({Chem.BondType.SINGLE})


class FragmentAttachError(TemplateError):
    """The fragment could not be fused, with a named reason."""


def fragment_molblock_for(molblock: str) -> str:
    """Validate a one-dummy fragment and return a 2D molblock."""
    mol, dummy, neighbour, bond = _parse_fragment(molblock)
    if mol.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(mol)
    del dummy, neighbour, bond
    return Chem.MolToMolBlock(mol)


def fragment_molblock_from_entry(
    entry: TemplateEntry,
    engine: ChemistryEngine | None = None,
) -> str:
    """Drawable one-dummy molblock for a fragment template. Dummy is kept."""
    if entry.kind is not TemplateKind.FRAGMENT:
        raise FragmentAttachError(f"{entry.id}: only fragment templates can be fused")
    smiles = (entry.smiles or "").strip()
    molblock = entry.molblock or ""
    if bool(smiles) == bool(molblock.strip()):
        raise FragmentAttachError(f"{entry.id}: a fragment needs exactly one of smiles or molblock")
    if smiles:
        engine = engine or ChemistryEngine()
        try:
            mol = engine.mol_from_smiles(smiles)
        except Exception as exc:
            raise FragmentAttachError(f"{entry.id}: the fragment SMILES could not be read") from exc
        if mol.GetNumConformers() == 0:
            rdDepictor.Compute2DCoords(mol)
        molblock = Chem.MolToMolBlock(mol)
    return fragment_molblock_for(molblock)


def _source_molblock(
    *,
    smiles: str | None = None,
    molblock: str | None = None,
    engine: ChemistryEngine | None = None,
) -> str:
    has_smiles = bool(smiles and smiles.strip())
    has_molblock = bool(molblock and molblock.strip())
    if has_smiles == has_molblock:
        raise FragmentAttachError("a fragment needs exactly one of smiles or molblock")
    if has_smiles:
        engine = engine or ChemistryEngine()
        try:
            parsed = engine.mol_from_smiles(smiles.strip())
        except Exception as exc:
            raise FragmentAttachError("the fragment SMILES could not be read") from exc
        if parsed.GetNumConformers() == 0:
            rdDepictor.Compute2DCoords(parsed)
        return Chem.MolToMolBlock(parsed)
    return molblock or ""


def dummy_canonical_smiles(
    *,
    smiles: str | None = None,
    molblock: str | None = None,
    engine: ChemistryEngine | None = None,
) -> str:
    """Canonical isomeric SMILES of the dummy-containing fragment. Uniqueness identity."""
    source = _source_molblock(smiles=smiles, molblock=molblock, engine=engine)
    fragment, dummy_idx, _neighbour, _bond = _parse_fragment(source)
    work = Chem.Mol(fragment)
    dummy = work.GetAtomWithIdx(dummy_idx)
    dummy.SetAtomMapNum(0)
    dummy.SetIsotope(0)
    try:
        Chem.SanitizeMol(work, catchErrors=True)
    except Exception:
        work.UpdatePropertyCache(strict=False)
    key = Chem.MolToSmiles(work, canonical=True, isomericSmiles=True)
    if not key:
        raise FragmentAttachError("the fragment has no canonical SMILES")
    return key


def hydrogen_capped_mol(
    *,
    smiles: str | None = None,
    molblock: str | None = None,
    engine: ChemistryEngine | None = None,
) -> Chem.Mol:
    """Copy of a valid fragment with the dummy replaced by hydrogen. For identity only."""
    source = _source_molblock(smiles=smiles, molblock=molblock, engine=engine)
    fragment, dummy_idx, _neighbour, _bond = _parse_fragment(source)
    capped = Chem.Mol(fragment)
    capped.GetAtomWithIdx(dummy_idx).SetAtomicNum(1)
    try:
        Chem.SanitizeMol(capped)
    except Exception as exc:
        raise FragmentAttachError("the hydrogen-capped fragment is valence-invalid") from exc
    if any(atom.GetAtomicNum() == 0 for atom in capped.GetAtoms()):
        raise FragmentAttachError("a dummy atom remained after hydrogen capping")
    return capped


def hydrogen_capped_inchikey(
    *,
    smiles: str | None = None,
    molblock: str | None = None,
    engine: ChemistryEngine | None = None,
) -> str:
    """InChIKey of the hydrogen-capped fragment. Hard-fails if identity cannot be formed."""
    from rdkit.Chem.inchi import MolToInchiKey

    capped = hydrogen_capped_mol(smiles=smiles, molblock=molblock, engine=engine)
    key = MolToInchiKey(capped)
    if not key:
        raise FragmentAttachError("the hydrogen-capped fragment has no InChIKey")
    return key


def methyl_capped_mol(
    *,
    smiles: str | None = None,
    molblock: str | None = None,
    engine: ChemistryEngine | None = None,
) -> Chem.Mol:
    """Copy of a valid fragment with the dummy replaced by carbon. PubChem analog only."""
    source = _source_molblock(smiles=smiles, molblock=molblock, engine=engine)
    fragment, dummy_idx, _neighbour, _bond = _parse_fragment(source)
    capped = Chem.Mol(fragment)
    carbon = capped.GetAtomWithIdx(dummy_idx)
    carbon.SetAtomicNum(6)
    carbon.SetAtomMapNum(0)
    carbon.SetIsotope(0)
    carbon.SetNumExplicitHs(0)
    carbon.SetNoImplicit(False)
    try:
        Chem.SanitizeMol(capped)
    except Exception as exc:
        raise FragmentAttachError("the methyl-capped fragment is valence-invalid") from exc
    if any(atom.GetAtomicNum() == 0 for atom in capped.GetAtoms()):
        raise FragmentAttachError("a dummy atom remained after methyl capping")
    return capped


def methyl_capped_inchikey(
    *,
    smiles: str | None = None,
    molblock: str | None = None,
    engine: ChemistryEngine | None = None,
) -> str:
    """InChIKey of the methyl-capped fragment. Hard-fails if identity cannot be formed."""
    from rdkit.Chem.inchi import MolToInchiKey

    capped = methyl_capped_mol(smiles=smiles, molblock=molblock, engine=engine)
    key = MolToInchiKey(capped)
    if not key:
        raise FragmentAttachError("the methyl-capped fragment has no InChIKey")
    return key


def fuse_fragment(
    canvas_molblock: str,
    selected_index: int,
    fragment_molblock: str,
) -> str:
    """Canvas + fragment with the dummy consumed at ``selected_index``."""
    if not canvas_molblock or not canvas_molblock.strip():
        raise FragmentAttachError("the canvas is empty")
    canvas = Chem.MolFromMolBlock(canvas_molblock, sanitize=False, removeHs=False)
    if canvas is None:
        raise FragmentAttachError("the canvas molblock could not be read")
    canvas.UpdatePropertyCache(strict=False)
    if selected_index < 0 or selected_index >= canvas.GetNumAtoms():
        raise FragmentAttachError("the selected atom is no longer on the canvas")
    fragment, dummy_idx, neighbour_idx, bond_type = _parse_fragment(fragment_molblock)
    if canvas.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(canvas)
    if fragment.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(fragment)
    target = canvas.GetConformer().GetAtomPosition(selected_index)
    _translate_atom_to(fragment, dummy_idx, target)
    n_canvas = canvas.GetNumAtoms()
    combined = Chem.CombineMols(canvas, fragment)
    dummy_combined = dummy_idx + n_canvas
    neighbour_combined = neighbour_idx + n_canvas
    editable = Chem.RWMol(combined)
    editable.RemoveAtom(dummy_combined)
    if neighbour_combined > dummy_combined:
        neighbour_combined -= 1
    editable.AddBond(selected_index, neighbour_combined, bond_type)
    fused = editable.GetMol()
    if any(atom.GetAtomicNum() == 0 for atom in fused.GetAtoms()):
        raise FragmentAttachError("a dummy atom remained after the fuse")
    try:
        Chem.SanitizeMol(fused)
    except Exception as exc:
        raise FragmentAttachError("the fused molecule is valence-invalid") from exc
    return Chem.MolToMolBlock(fused)


def linker_molblock_for(molblock: str) -> str:
    """Validate a two-dummy linker and return a 2D molblock."""
    mol, _ends = _parse_linker(molblock)
    if mol.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(mol)
    return Chem.MolToMolBlock(mol)


def fuse_linker(
    canvas_molblock: str,
    atom_a: int,
    atom_b: int,
    linker_molblock: str,
) -> str:
    """Canvas + two-dummy linker with both dummies consumed at ``atom_a`` and ``atom_b``."""
    if not canvas_molblock or not canvas_molblock.strip():
        raise FragmentAttachError("the canvas is empty")
    if atom_a == atom_b:
        raise FragmentAttachError("the linker needs two different canvas atoms")
    canvas = Chem.MolFromMolBlock(canvas_molblock, sanitize=False, removeHs=False)
    if canvas is None:
        raise FragmentAttachError("the canvas molblock could not be read")
    canvas.UpdatePropertyCache(strict=False)
    n_canvas = canvas.GetNumAtoms()
    if atom_a < 0 or atom_a >= n_canvas or atom_b < 0 or atom_b >= n_canvas:
        raise FragmentAttachError("the selected atom is no longer on the canvas")
    fragment, ends = _parse_linker(linker_molblock)
    if canvas.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(canvas)
    if fragment.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(fragment)
    dummy0, neighbour0, _bond0 = ends[0]
    target = canvas.GetConformer().GetAtomPosition(atom_a)
    _translate_atom_to(fragment, dummy0, target)
    combined = Chem.CombineMols(canvas, fragment)
    dummy_idx = [dummy0 + n_canvas, ends[1][0] + n_canvas]
    neighbour_idx = [neighbour0 + n_canvas, ends[1][1] + n_canvas]
    destinations = [atom_a, atom_b]
    order = sorted(range(2), key=lambda i: dummy_idx[i], reverse=True)
    editable = Chem.RWMol(combined)
    removed: list[int] = []
    for i in order:
        current_dummy = dummy_idx[i] - sum(1 for r in removed if r < dummy_idx[i])
        editable.RemoveAtom(current_dummy)
        removed.append(dummy_idx[i])
    fused_partial = editable.GetMol()
    editable = Chem.RWMol(fused_partial)
    for i in range(2):
        nbr = neighbour_idx[i] - sum(1 for r in removed if r < neighbour_idx[i])
        editable.AddBond(destinations[i], nbr, Chem.BondType.SINGLE)
    fused = editable.GetMol()
    if any(atom.GetAtomicNum() == 0 for atom in fused.GetAtoms()):
        raise FragmentAttachError("a dummy atom remained after the fuse")
    try:
        Chem.SanitizeMol(fused)
    except Exception as exc:
        raise FragmentAttachError("the fused molecule is valence-invalid") from exc
    return Chem.MolToMolBlock(fused)


def _parse_fragment(molblock: str) -> tuple[Chem.Mol, int, int, Chem.BondType]:
    if not molblock or not molblock.strip():
        raise FragmentAttachError("the fragment molblock is empty")
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    if mol is None:
        raise FragmentAttachError("the fragment molblock could not be read")
    mol.UpdatePropertyCache(strict=False)
    try:
        groups = Chem.GetMolSubstanceGroups(mol)
    except (AttributeError, RuntimeError):
        groups = ()
    if groups:
        raise FragmentAttachError("S-groups cannot be fused as fragments")
    dummies = [atom.GetIdx() for atom in mol.GetAtoms() if atom.GetAtomicNum() == 0]
    if not dummies:
        raise FragmentAttachError("the fragment has no dummy atom")
    if len(dummies) > 1:
        raise FragmentAttachError("the fragment has more than one dummy atom")
    dummy = dummies[0]
    dummy_atom = mol.GetAtomWithIdx(dummy)
    if dummy_atom.HasQuery() and dummy_atom.GetAtomicNum() != 0:
        raise FragmentAttachError("the fragment has a query atom")
    if any(atom.HasQuery() and atom.GetIdx() != dummy for atom in mol.GetAtoms()):
        raise FragmentAttachError("the fragment has a query atom")
    neighbours = list(dummy_atom.GetNeighbors())
    if not neighbours:
        raise FragmentAttachError("the dummy atom is detached")
    if len(neighbours) > 1:
        raise FragmentAttachError("the dummy atom has more than one neighbour")
    neighbour = neighbours[0].GetIdx()
    bond = mol.GetBondBetweenAtoms(dummy, neighbour)
    if bond is None:
        raise FragmentAttachError("the dummy atom is detached")
    bond_type = bond.GetBondType()
    if bond_type not in SUPPORTED_ATTACHMENT_BONDS:
        raise FragmentAttachError("the attachment bond type is not supported")
    return mol, dummy, neighbour, bond_type


def _parse_linker(
    molblock: str,
) -> tuple[Chem.Mol, tuple[tuple[int, int, Chem.BondType], tuple[int, int, Chem.BondType]]]:
    if not molblock or not molblock.strip():
        raise FragmentAttachError("the fragment molblock is empty")
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    if mol is None:
        raise FragmentAttachError("the fragment molblock could not be read")
    mol.UpdatePropertyCache(strict=False)
    try:
        groups = Chem.GetMolSubstanceGroups(mol)
    except (AttributeError, RuntimeError):
        groups = ()
    if groups:
        raise FragmentAttachError("S-groups cannot be fused as fragments")
    dummies = [atom.GetIdx() for atom in mol.GetAtoms() if atom.GetAtomicNum() == 0]
    if len(dummies) != 2:
        if len(dummies) > 2:
            raise FragmentAttachError("the linker has more than two dummy atoms")
        raise FragmentAttachError("the linker needs exactly two dummy atoms")
    if any(atom.HasQuery() and atom.GetAtomicNum() != 0 for atom in mol.GetAtoms()):
        raise FragmentAttachError("the fragment has a query atom")
    ends: list[tuple[int, int, Chem.BondType]] = []
    for dummy in dummies:
        dummy_atom = mol.GetAtomWithIdx(dummy)
        neighbours = list(dummy_atom.GetNeighbors())
        if not neighbours:
            raise FragmentAttachError("the dummy atom is detached")
        if len(neighbours) > 1:
            raise FragmentAttachError("the dummy atom has more than one neighbour")
        neighbour = neighbours[0].GetIdx()
        bond = mol.GetBondBetweenAtoms(dummy, neighbour)
        if bond is None:
            raise FragmentAttachError("the dummy atom is detached")
        bond_type = bond.GetBondType()
        if bond_type not in LINKER_ATTACHMENT_BONDS:
            raise FragmentAttachError("the linker attachment bonds must both be single")
        ends.append((dummy, neighbour, bond_type))
    return mol, (ends[0], ends[1])


def _translate_atom_to(mol: Chem.Mol, atom_idx: int, target: Point3D) -> None:
    conf = mol.GetConformer()
    origin = conf.GetAtomPosition(atom_idx)
    dx = target.x - origin.x
    dy = target.y - origin.y
    dz = target.z - origin.z
    for index in range(mol.GetNumAtoms()):
        point = conf.GetAtomPosition(index)
        conf.SetAtomPosition(index, Point3D(point.x + dx, point.y + dy, point.z + dz))
