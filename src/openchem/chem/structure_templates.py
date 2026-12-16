"""Shipped structure templates, 2D molblocks, and placement.

The UI never imports RDKit: it asks this module for a molblock.
"""

from __future__ import annotations

import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Geometry import Point3D

from openchem.chem.element_reference import facts_for
from openchem.chem.engine import ChemistryEngine, InvalidStructureError
from openchem.chem.fragment_fuse import (
    dummy_canonical_smiles,
    fragment_molblock_from_entry,
    hydrogen_capped_inchikey,
)
from openchem.domain.structure_template import (
    SHIPPED_FRAGMENT_CATEGORY_IDS,
    USER_ID_PREFIX,
    TemplateCategory,
    TemplateEntry,
    TemplateError,
    TemplateKind,
    TemplateOrigin,
    parse_kind,
)

#: Directory of the committed shipped JSON catalogs.
SHIPPED_DIR = Path(__file__).resolve().parent / "data" / "structure_templates"

#: Gap between the existing drawing's right edge and the inserted fragment, Å.
PLACEMENT_GAP_ANGSTROM = 2.0

#: Polymer catalog ids may carry S-groups; Insert uses a whole-canvas load.
_POLYMER_PREFIX = "polymers."

#: Centres whose carbon-neighbour count can mark a haptic sandwich.
#: Same structural idea as oxidation-state back-bonding; not that private set.
_HAPTIC_CENTRE_CATEGORIES = frozenset({"transition", "lanthanide", "actinide"})

#: Distinct carbon neighbours on one centre. Ferrocene's fixture is 10.
_HAPTIC_CARBON_NEIGHBOURS = 8

#: Shipped catalog files, in the order the dialog lists them.
_SHIPPED_FILES = (
    "rings.json",
    "amino_acids.json",
    "nucleobases.json",
    "sugars.json",
    "cycloalkanes.json",
    "heterocycles.json",
    "solvents_reagents.json",
    "coordination_complexes.json",
    "polymers.json",
    "alkaloids.json",
    "flavonoids.json",
    "vitamins.json",
    "functional_groups.json",
    "functional_group_fragments.json",
    "polycycles.json",
    "peptide_building_blocks.json",
    "allotropes.json",
    "reactive_species.json",
    "cofactors.json",
    "terpenoids_steroids.json",
)


def load_shipped(engine: ChemistryEngine | None = None) -> tuple[TemplateCategory, ...]:
    """Every shipped category, each entry validated to a 2D molblock."""
    engine = engine or ChemistryEngine()
    categories = []
    seen_ids: set[str] = set()
    for name in _SHIPPED_FILES:
        path = SHIPPED_DIR / name
        category = _load_shipped_file(path, engine, seen_ids)
        categories.append(category)
    return tuple(categories)


def molblock_for(
    entry: TemplateEntry,
    engine: ChemistryEngine | None = None,
    *,
    allow_sgroups: bool = False,
) -> str:
    """A usable 2D molblock for insertion or preview.

    ``allow_sgroups`` is an explicit permission for user complete-molecule
    drawings. Shipped polymers still keep S-groups by catalog id prefix.
    """
    engine = engine or ChemistryEngine()
    if entry.kind is not TemplateKind.COMPLETE_MOLECULE:
        raise TemplateError(f"{entry.id}: only complete molecules can be inserted")
    permit = allow_sgroups or entry.id.startswith(_POLYMER_PREFIX)
    if entry.molblock and entry.molblock.strip():
        if permit:
            mol = Chem.MolFromMolBlock(entry.molblock, sanitize=False, removeHs=False)
            if mol is None:
                raise TemplateError(f"{entry.id}: could not parse the molblock")
            try:
                Chem.SanitizeMol(mol)
            except Exception as exc:
                raise TemplateError(f"{entry.id}: could not sanitise the structure: {exc}") from exc
        else:
            mol = engine.mol_from_molblock(entry.molblock)
        _refuse_unsupported(mol, entry.id, allow_sgroups=permit)
        return _ensure_2d(mol, entry.id)
    if entry.smiles and entry.smiles.strip():
        mol = engine.mol_from_smiles(entry.smiles)
        _refuse_unsupported(mol, entry.id, allow_sgroups=permit)
        rdDepictor.Compute2DCoords(mol)
        return _molblock_with_up_down_bonds(mol)
    raise TemplateError(f"{entry.id}: a template needs exactly one of smiles or molblock")


def molblock_has_s_groups(molblock: str) -> bool:
    """True when the molfile text names an S-group (V2000 STY or V3000 SGROUP)."""
    for line in molblock.splitlines():
        stripped = line.strip()
        if stripped.startswith("M  STY") or "BEGIN SGROUP" in stripped:
            return True
    return False


def molblock_has_haptic_metal(molblock: str) -> bool:
    """True when one transition/f-block centre has at least eight carbon neighbours.

    Parsed without sanitisation. Unreadable text is False, never a special class.
    The count is per atom: two metals with four carbons each do not pass.
    """
    if not molblock.strip():
        return False
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    if mol is None:
        return False
    mol.UpdatePropertyCache(strict=False)
    for atom in mol.GetAtoms():
        facts = facts_for(atom.GetSymbol())
        if facts is None or facts.category not in _HAPTIC_CENTRE_CATEGORIES:
            continue
        carbons = {nbr.GetIdx() for nbr in atom.GetNeighbors() if nbr.GetSymbol() == "C"}
        if len(carbons) >= _HAPTIC_CARBON_NEIGHBOURS:
            return True
    return False


def molblock_needs_document_insert(molblock: str) -> bool:
    """True when ``addFragment`` would drop S-groups or empty a haptic sandwich."""
    return molblock_has_s_groups(molblock) or molblock_has_haptic_metal(molblock)


def place_to_the_right(canvas_molblock: str, template_molblock: str) -> str:
    """Translate `template_molblock` so it sits to the right of the canvas drawing."""
    if not canvas_molblock.strip():
        return template_molblock
    return Chem.MolToMolBlock(_placed_fragment(canvas_molblock, template_molblock))


def combine_to_the_right(canvas_molblock: str, template_molblock: str) -> str:
    """One molblock: the canvas plus the template placed 2.0 Å to its right.

    Measured 2026-11-30: RDKit ``CombineMols`` keeps SRU/SUP ``M  STY`` lines
    (including the SAL atom remap). Ketcher ``addFragment`` drops them.
    Measured 2026-12-01: the same combined document keeps ferrocene's ten
    Fe–C bonds; ``addFragment`` returns an empty molfile. Measured 2026-12-02:
    cobaltocene and nickelocene take the same path.
    ``setMolecule`` of this combined document is the insert that keeps them.
    """
    if not canvas_molblock.strip():
        return template_molblock
    canvas = Chem.MolFromMolBlock(canvas_molblock, sanitize=False, removeHs=False)
    if canvas is None:
        raise InvalidStructureError("Could not parse the canvas molblock")
    fragment = _placed_fragment(canvas_molblock, template_molblock)
    return Chem.MolToMolBlock(Chem.CombineMols(canvas, fragment))


def bounds_2d(molblock: str) -> tuple[float, float, float, float] | None:
    """(min_x, max_x, min_y, max_y), or None when there are no 2D points."""
    mol = Chem.MolFromMolBlock(molblock, removeHs=False)
    if mol is None:
        return None
    return _bounds(mol)


def import_mol_file(path: Path, category_id: str, engine: ChemistryEngine | None = None) -> tuple[list[TemplateEntry], list[tuple[str, str]]]:
    """Read one .mol or .sdf into entries. Bad records are skipped with a reason."""
    engine = engine or ChemistryEngine()
    added: list[TemplateEntry] = []
    skipped: list[tuple[str, str]] = []
    suffix = path.suffix.lower()
    if suffix == ".sdf":
        supplier = Chem.SDMolSupplier(str(path), removeHs=False, sanitize=False)
        for index, mol in enumerate(supplier, start=1):
            label = f"{path.name}#{index}"
            try:
                added.append(
                    _entry_from_mol(
                        mol, category_id, label, path, engine, index, allow_sgroups=True
                    )
                )
            except (TemplateError, InvalidStructureError) as exc:
                skipped.append((label, str(exc)))
        return added, skipped
    if suffix in {".mol", ".mdl"}:
        try:
            text = path.read_text(encoding="utf-8")
            mol = Chem.MolFromMolBlock(text, sanitize=False, removeHs=False)
            if mol is None:
                mol = engine.mol_from_molblock(text)
            added.append(
                _entry_from_mol(
                    mol, category_id, path.stem, path, engine, 1, allow_sgroups=True
                )
            )
        except (TemplateError, InvalidStructureError, OSError) as exc:
            skipped.append((path.name, str(exc)))
        return added, skipped
    skipped.append((path.name, "not a .mol or .sdf file"))
    return added, skipped


def _load_shipped_file(path: Path, engine: ChemistryEngine, seen_ids: set[str]) -> TemplateCategory:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise TemplateError(f"{path.name}: not an object")
    category_id = raw.get("id")
    title = raw.get("title")
    if not isinstance(category_id, str) or not isinstance(title, str):
        raise TemplateError(f"{path.name}: needs id and title")
    description = raw.get("description") if isinstance(raw.get("description"), str) else ""
    entries_raw = raw.get("entries")
    if not isinstance(entries_raw, list):
        raise TemplateError(f"{path.name}: entries must be a list")
    file_kind = parse_kind(raw.get("kind"))
    if file_kind is TemplateKind.FRAGMENT:
        if category_id not in SHIPPED_FRAGMENT_CATEGORY_IDS:
            raise TemplateError(
                f"{path.name}: {category_id} is not a designated fragment catalog"
            )
        if not entries_raw:
            raise TemplateError(f"{path.name}: a fragment catalog cannot be empty")
    elif category_id in SHIPPED_FRAGMENT_CATEGORY_IDS:
        raise TemplateError(
            f"{path.name}: {category_id} must declare kind fragment"
        )
    entries = []
    names_folded: set[str] = set()
    dummy_keys: dict[str, str] = {}
    for item in entries_raw:
        entry = _shipped_entry(item, category_id, file_kind)
        if entry.id in seen_ids:
            raise TemplateError(f"duplicate template id {entry.id!r}")
        seen_ids.add(entry.id)
        if file_kind is TemplateKind.FRAGMENT:
            folded = entry.name.casefold()
            if folded in names_folded:
                raise TemplateError(f"{entry.id}: duplicate fragment name {entry.name!r}")
            names_folded.add(folded)
            fragment_molblock_from_entry(entry, engine)
            dummy_key = dummy_canonical_smiles(
                smiles=entry.smiles, molblock=entry.molblock, engine=engine
            )
            if dummy_key in dummy_keys:
                raise TemplateError(
                    f"{entry.id}: same dummy identity as {dummy_keys[dummy_key]}"
                )
            dummy_keys[dummy_key] = entry.id
            hydrogen_capped_inchikey(smiles=entry.smiles, molblock=entry.molblock, engine=engine)
        else:
            molblock_for(entry, engine)
        entries.append(entry)
    return TemplateCategory(
        id=category_id,
        title=title,
        origin=TemplateOrigin.SHIPPED,
        description=description,
        entries=tuple(entries),
    )


def _shipped_entry(raw: object, category_id: str, file_kind: TemplateKind) -> TemplateEntry:
    if not isinstance(raw, dict):
        raise TemplateError("a shipped template is not an object")
    tags_raw = raw.get("tags") or []
    if not isinstance(tags_raw, list) or not all(isinstance(t, str) for t in tags_raw):
        raise TemplateError("tags must be a list of strings")
    if "kind" in raw and raw.get("kind") not in (None, ""):
        declared = parse_kind(raw.get("kind"))
        if declared is not file_kind:
            raise TemplateError(
                f"{raw.get('id')}: entry kind {declared.value} does not match file kind {file_kind.value}"
            )
    return TemplateEntry(
        id=str(raw.get("id") or ""),
        name=str(raw.get("name") or ""),
        category_id=category_id,
        smiles=raw.get("smiles") if isinstance(raw.get("smiles"), str) else None,
        molblock=raw.get("molblock") if isinstance(raw.get("molblock"), str) else None,
        description=raw.get("description") if isinstance(raw.get("description"), str) else "",
        tags=tuple(tags_raw),
        source=raw.get("source") if isinstance(raw.get("source"), str) else "",
        kind=file_kind,
    )


def _refuse_unsupported(mol: Chem.Mol, entry_id: str, *, allow_sgroups: bool = False) -> None:
    if any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms()):
        raise TemplateError(
            f"{entry_id}: dummy atoms are wildcards, not attachment points, and are not stored"
        )
    if any(atom.HasQuery() for atom in mol.GetAtoms()):
        raise TemplateError(f"{entry_id}: query atoms cannot be stored as templates")
    try:
        groups = Chem.GetMolSubstanceGroups(mol)
    except (AttributeError, RuntimeError):
        groups = ()
    permitted = allow_sgroups or entry_id.startswith(_POLYMER_PREFIX)
    if groups and not permitted:
        raise TemplateError(f"{entry_id}: S-groups cannot be stored as templates")


def _ensure_2d(mol: Chem.Mol, entry_id: str) -> str:
    del entry_id
    if mol.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(mol)
        return _molblock_with_up_down_bonds(mol)
    conf = mol.GetConformer()
    zs = [abs(conf.GetAtomPosition(i).z) for i in range(mol.GetNumAtoms())]
    if zs and max(zs) > 0.05:
        rdDepictor.Compute2DCoords(mol)
    return _molblock_with_up_down_bonds(mol)


def _molblock_with_up_down_bonds(mol: Chem.Mol) -> str:
    """Wedge/hash bonds for specified stereo so the 2D editor shows up/down by default."""
    if mol.GetNumConformers() == 0:
        rdDepictor.Compute2DCoords(mol)
    Chem.WedgeMolBonds(mol, mol.GetConformer())
    return Chem.MolToMolBlock(mol)


def _bounds(mol: Chem.Mol) -> tuple[float, float, float, float] | None:
    if mol.GetNumConformers() == 0 or mol.GetNumAtoms() == 0:
        return None
    conf = mol.GetConformer()
    xs, ys = [], []
    for i in range(mol.GetNumAtoms()):
        pos = conf.GetAtomPosition(i)
        xs.append(pos.x)
        ys.append(pos.y)
    return min(xs), max(xs), min(ys), max(ys)


def _placed_fragment(canvas_molblock: str, template_molblock: str) -> Chem.Mol:
    canvas = Chem.MolFromMolBlock(canvas_molblock, sanitize=False, removeHs=False)
    fragment = Chem.MolFromMolBlock(template_molblock, sanitize=False, removeHs=False)
    if canvas is None:
        raise InvalidStructureError("Could not parse the canvas molblock")
    if fragment is None:
        raise InvalidStructureError("Could not parse the template molblock")
    canvas_box = _bounds(canvas)
    fragment_box = _bounds(fragment)
    if canvas_box is None:
        return fragment
    if fragment_box is None:
        raise InvalidStructureError("the template has no 2D coordinates")
    dx = canvas_box[1] + PLACEMENT_GAP_ANGSTROM - fragment_box[0]
    _shift_conformer(fragment, dx, 0.0)
    return fragment


def _shift_conformer(mol: Chem.Mol, dx: float, dy: float) -> None:
    conf = mol.GetConformer()
    for i in range(mol.GetNumAtoms()):
        pos = conf.GetAtomPosition(i)
        conf.SetAtomPosition(i, Point3D(pos.x + dx, pos.y + dy, pos.z))


def _entry_from_mol(
    mol: Chem.Mol | None,
    category_id: str,
    label: str,
    path: Path,
    engine: ChemistryEngine,
    index: int,
    *,
    allow_sgroups: bool = False,
) -> TemplateEntry:
    if mol is None:
        raise TemplateError("could not parse the structure")
    try:
        Chem.SanitizeMol(mol)
    except Exception as exc:  # noqa: BLE001 - RDKit's own refusal
        raise TemplateError(f"could not sanitise the structure: {exc}") from exc
    permit = allow_sgroups or category_id.startswith(USER_ID_PREFIX)
    _refuse_unsupported(mol, label, allow_sgroups=permit)
    molblock = _ensure_2d(mol, label)
    name = mol.GetProp("_Name") if mol.HasProp("_Name") and mol.GetProp("_Name").strip() else ""
    if not name:
        name = f"Untitled {index}"
    entry_id = f"{category_id}:{path.stem}:{index}"
    return TemplateEntry(
        id=entry_id,
        name=name,
        category_id=category_id,
        molblock=molblock,
        kind=TemplateKind.COMPLETE_MOLECULE,
        provenance={"import_filename": path.name, "source_format": path.suffix.lower().lstrip(".")},
    )
