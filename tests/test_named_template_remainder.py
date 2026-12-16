"""Named-molecule remainder: shipped identity is molblock_for, not SMILES-only."""

from __future__ import annotations

import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem.inchi import MolToInchiKey

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import load_shipped, molblock_for
from openchem.domain.structure_template import TemplateKind

CANDIDATES = Path("docs/STRUCTURE_TEMPLATE_CANDIDATES.json")


def _walk_candidates(node, found: list[dict]) -> None:
    if isinstance(node, dict):
        if "inchikey" in node and "id" in node and "smiles" in node:
            found.append(node)
        for value in node.values():
            _walk_candidates(value, found)
    elif isinstance(node, list):
        for item in node:
            _walk_candidates(item, found)


def test_shipped_complete_molecule_identity_uses_molblock_for_not_smiles_only():
    engine = ChemistryEngine()
    keys: set[str] = set()
    molblock_only = 0
    for category in load_shipped(engine):
        for entry in category.entries:
            if entry.kind is not TemplateKind.COMPLETE_MOLECULE:
                continue
            if entry.molblock and not entry.smiles:
                molblock_only += 1
            prepared = molblock_for(entry, engine)
            mol = Chem.MolFromMolBlock(prepared, sanitize=False, removeHs=False)
            assert mol is not None, entry.id
            mol.UpdatePropertyCache(strict=False)
            key = MolToInchiKey(mol)
            if not key:
                # Dative coordination drawings have no InChIKey; they are still shipped.
                continue
            keys.add(key)
    assert molblock_only >= 8
    payload = json.loads(CANDIDATES.read_text(encoding="utf-8"))
    entries: list[dict] = []
    _walk_candidates(payload, entries)
    remaining = [
        row["id"]
        for row in entries
        if row.get("editor_eligible") and row.get("inchikey") not in keys
    ]
    # Crown ethers already ship in heterocycles. Inventory is against molblock
    # identity so coordination/polymer molblocks are not missing from the set.
    assert remaining == [], remaining


def test_smiles_only_index_misses_molblock_backed_shipped_entries():
    """The draft checker's old SMILES-only complete-molecule index is not the shipped set."""
    engine = ChemistryEngine()
    smiles_keys: set[str] = set()
    molblock_keys: set[str] = set()
    for category in load_shipped(engine):
        for entry in category.entries:
            if entry.kind is not TemplateKind.COMPLETE_MOLECULE:
                continue
            if entry.smiles:
                mol = engine.mol_from_smiles(entry.smiles)
                smiles_keys.add(MolToInchiKey(mol))
            prepared = molblock_for(entry, engine)
            mol = Chem.MolFromMolBlock(prepared, sanitize=False, removeHs=False)
            assert mol is not None
            mol.UpdatePropertyCache(strict=False)
            key = MolToInchiKey(mol)
            if key:
                molblock_keys.add(key)
    assert molblock_keys - smiles_keys, "polymer molblocks must enlarge the shipped set"
