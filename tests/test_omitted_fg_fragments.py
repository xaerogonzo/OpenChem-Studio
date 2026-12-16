"""Omitted substituent inventory: dummy identity, H-cap checksum, fuse at position."""

from __future__ import annotations

from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdDepictor

from openchem.chem.engine import ChemistryEngine
from openchem.chem.fragment_fuse import (
    dummy_canonical_smiles,
    fragment_molblock_from_entry,
    fuse_fragment,
    hydrogen_capped_inchikey,
    methyl_capped_inchikey,
)
from openchem.chem.structure_templates import load_shipped

OMITTED = (
    ("functional_group_fragments.isopropyl", "*C(C)C", "Cc1ccccc1".replace("C", "C", 1)),
    ("functional_group_fragments.isobutyl", "*CC(C)C", None),
    ("functional_group_fragments.sec_butyl", "*C(C)CC", None),
    ("functional_group_fragments.p_tolyl", "*c1ccc(C)cc1", None),
    ("functional_group_fragments.3_pyridyl", "*c1cccnc1", None),
    ("functional_group_fragments.4_pyridyl", "*c1ccncc1", None),
    ("functional_group_fragments.2_naphthyl", "*c1ccc2ccccc2c1", None),
    ("functional_group_fragments.mesyl", "*S(=O)(=O)C", None),
)

MESYL_HCAP = "KEIVLHIFSZBKGU-UHFFFAOYSA-N"
DIMETHYL_SULFONE_METHYL_CAP = "HHVIBTZHLRERCL-UHFFFAOYSA-N"


def test_omitted_substituents_are_shipped_with_dummy_identity_and_hcap():
    engine = ChemistryEngine()
    [category] = [c for c in load_shipped(engine) if c.id == "functional_group_fragments"]
    by_id = {e.id: e for e in category.entries}
    dummy_keys = [
        dummy_canonical_smiles(smiles=e.smiles, engine=engine) for e in category.entries
    ]
    assert len(dummy_keys) == len(set(dummy_keys))
    for entry_id, smiles, _product in OMITTED:
        entry = by_id[entry_id]
        assert entry.smiles == smiles
        assert dummy_canonical_smiles(smiles=smiles, engine=engine)
        hydrogen_capped_inchikey(smiles=smiles, engine=engine)


def test_isopropyl_fuses_on_benzene_at_the_selected_carbon():
    engine = ChemistryEngine()
    benzene = engine.mol_from_smiles("c1ccccc1")
    rdDepictor.Compute2DCoords(benzene)
    canvas = Chem.MolToMolBlock(benzene)
    isopropyl = next(
        e
        for c in load_shipped(engine)
        if c.id == "functional_group_fragments"
        for e in c.entries
        if e.id == "functional_group_fragments.isopropyl"
    )
    fused = fuse_fragment(canvas, 0, fragment_molblock_from_entry(isopropyl, engine))
    mol = Chem.MolFromMolBlock(fused)
    assert mol is not None
    smiles = Chem.MolToSmiles(mol, canonical=True)
    assert smiles in {"CC(C)c1ccccc1", "c1ccc(C(C)C)cc1"}


def test_mesyl_hcap_is_not_dimethyl_sulfone_and_methyl_cap_is():
    assert hydrogen_capped_inchikey(smiles="*S(=O)(=O)C") == MESYL_HCAP
    assert methyl_capped_inchikey(smiles="*S(=O)(=O)C") == DIMETHYL_SULFONE_METHYL_CAP
    assert MESYL_HCAP != DIMETHYL_SULFONE_METHYL_CAP


def test_hcap_fixture_pins_duplicate_keys():
    import json

    pinned = json.loads(
        Path("tests/fixtures/functional_group_fragment_hcap.json").read_text(encoding="utf-8")
    )
    assert pinned["functional_group_fragments.propyl"] == pinned["functional_group_fragments.isopropyl"]
    assert pinned["functional_group_fragments.mesyl"] == MESYL_HCAP
