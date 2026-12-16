"""Probe: do connected coordination drawings survive Ketcher addFragment and getMolfile?

PubChem stores ferrocene, cobaltocene, nickelocene, and cisplatin as
disconnected ions; these fixtures are connected drawings (cis- and
trans-PtCl2(NH3)2 with dative N->Pt; carboplatin and oxaliplatin with
dative N/O->Pt; cis-PtCl2(en); haptic sandwiches as M bound to both Cp
rings). Template insert uses ``addFragment``; load uses ``setMolecule``.
The first run filled ``FINDING_ADD_FRAGMENT`` and ``FINDING_LOAD``;
2026-12-01 added ``FINDING_COMBINED_LOAD`` for occupied-canvas insert;
2026-12-02 added Co/Ni fixture-keyed sandwich rows. The assertions hold
that measurement so a Ketcher upgrade cannot silently change it.
"""

from __future__ import annotations

import math
from pathlib import Path

from rdkit import Chem

from openchem.chem.engine import ChemistryEngine
from openchem.chem.structure_templates import combine_to_the_right, molblock_for
from openchem.domain.structure_template import TemplateEntry

from tests.test_ketcher_editor_backend import (
    _get_molblock_sync,
    _ready_backend,
    _run_js,
    _wait_until,
)
from tests.test_template_insert import _wait_callback

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ketcher"

METALS = frozenset({"Fe", "Co", "Ni", "Pt", "Ru"})
SANDWICH_METALS = frozenset({"Fe", "Co", "Ni", "Ru"})

# (n_fragments, metal_symbols, bonds_to_metal, dative_bonds_to_metal, cl_pt_cl)
# cl_pt_cl is "cis" | "trans" | "unknown" | None (not cisplatin).
Fact = tuple[int, tuple[str, ...], int, int, str | None]

FIXTURE_FACTS: dict[str, Fact] = {
    "cisplatin_cis.mol": (1, ("Pt",), 4, 2, "cis"),
    "transplatin.mol": (1, ("Pt",), 4, 2, "trans"),
    "carboplatin.mol": (1, ("Pt",), 4, 4, None),
    "oxaliplatin.mol": (1, ("Pt",), 4, 4, None),
    "cis_ptcl2_en.mol": (1, ("Pt",), 4, 2, "cis"),
    "ferrocene.mol": (1, ("Fe",), 10, 0, None),
    "cobaltocene.mol": (1, ("Co",), 10, 0, None),
    "nickelocene.mol": (1, ("Ni",), 10, 0, None),
    "ruthenocene.mol": (1, ("Ru",), 10, 0, None),
    "ferrocenecarboxylic_acid.mol": (1, ("Fe",), 10, 0, None),
}

# Measured 2026-11-15 (cisplatin, transplatin, ferrocene) and 2026-11-21
# (carboplatin, oxaliplatin, cis-PtCl2(en)) on the vendored Ketcher bundle
# (Indigo writer). addFragment keeps the five square-planar Pt drawings
# and returns an empty molfile for ferrocene, with no error.
# setMolecule keeps all six drawings, including ferrocene's ten Fe-C bonds.
FINDING_ADD_FRAGMENT: dict[str, Fact | tuple[str, ...] | None] = {
    "cisplatin_cis.mol": (1, ("Pt",), 4, 2, "cis"),
    "transplatin.mol": (1, ("Pt",), 4, 2, "trans"),
    "carboplatin.mol": (1, ("Pt",), 4, 4, None),
    "oxaliplatin.mol": (1, ("Pt",), 4, 4, None),
    "cis_ptcl2_en.mol": (1, ("Pt",), 4, 2, "cis"),
    "ferrocene.mol": (0, (), 0, 0, None),
    "cobaltocene.mol": (0, (), 0, 0, None),
    "nickelocene.mol": (0, (), 0, 0, None),
    "ruthenocene.mol": (0, (), 0, 0, None),
    "ferrocenecarboxylic_acid.mol": (0, (), 0, 0, None),
}
FINDING_LOAD: dict[str, Fact | tuple[str, ...] | None] = {
    "cisplatin_cis.mol": (1, ("Pt",), 4, 2, "cis"),
    "transplatin.mol": (1, ("Pt",), 4, 2, "trans"),
    "carboplatin.mol": (1, ("Pt",), 4, 4, None),
    "oxaliplatin.mol": (1, ("Pt",), 4, 4, None),
    "cis_ptcl2_en.mol": (1, ("Pt",), 4, 2, "cis"),
    "ferrocene.mol": (1, ("Fe",), 10, 0, None),
    "cobaltocene.mol": (1, ("Co",), 10, 0, None),
    "nickelocene.mol": (1, ("Ni",), 10, 0, None),
    "ruthenocene.mol": (1, ("Ru",), 10, 0, None),
    "ferrocenecarboxylic_acid.mol": (1, ("Fe",), 10, 0, None),
}

# n_atoms, n_bonds, M-C, C-C, components, carbon 5-rings, dative M-C
SandwichGraph = tuple[int, int, int, int, int, int, int]
STANDALONE_SANDWICH: SandwichGraph = (11, 20, 10, 10, 1, 2, 0)
COMBINED_SANDWICH: SandwichGraph = (11, 20, 10, 10, 1, 2, 0)
FCCOOH_SANDWICH: SandwichGraph = (14, 23, 10, 11, 1, 2, 0)

# Measured 2026-12-01 (Fe) and 2026-12-02 (Co, Ni): setMolecule of
# canvas+sandwich (RDKit CombineMols) keeps the sandwich graph.
FINDING_COMBINED_LOAD: dict[str, SandwichGraph] = {
    "ferrocene.mol": COMBINED_SANDWICH,
    "cobaltocene.mol": COMBINED_SANDWICH,
    "nickelocene.mol": COMBINED_SANDWICH,
    "ruthenocene.mol": COMBINED_SANDWICH,
    "ferrocenecarboxylic_acid.mol": FCCOOH_SANDWICH,
}

# Connected haptic identity: not the PubChem ion-pair InChIKey.
# Formal charge 0 and zero explicit radical electrons as drawn (the molfile
# does not encode cobaltocene's 19-electron radical).
SandwichIdentity = tuple[str, str, int, int, str]
SANDWICH_IDENTITY: dict[str, SandwichIdentity] = {
    "ferrocene.mol": ("Fe", "C10H10Fe", 0, 0, "DFRHTHSZMBROSH-UHFFFAOYSA-N"),
    "cobaltocene.mol": ("Co", "C10H10Co", 0, 0, "PXFGMRZPRDJDEK-UHFFFAOYSA-N"),
    "nickelocene.mol": ("Ni", "C10H10Ni", 0, 0, "FOOKRXHSBKEWSE-UHFFFAOYSA-N"),
    "ruthenocene.mol": ("Ru", "C10H10Ru", 0, 0, "BKEJVRMLCVMJLG-UHFFFAOYSA-N"),
    "ferrocenecarboxylic_acid.mol": ("Fe", "C11H10FeO2", 0, 0, "VUJLGCHOGQEAED-UHFFFAOYSA-N"),
}
PUBCHEM_ION_PAIR_INCHIKEY = {
    "cobaltocene.mol": "ILZSSCVGGYJLOG-UHFFFAOYSA-N",
    "nickelocene.mol": "KZPXREABEBSAQM-UHFFFAOYSA-N",
}
CHEBI_CONNECTED_INCHIKEY = {
    "cobaltocene.mol": "PXFGMRZPRDJDEK-UHFFFAOYSA-N",
    "nickelocene.mol": "FOOKRXHSBKEWSE-UHFFFAOYSA-N",
    "ruthenocene.mol": "BKEJVRMLCVMJLG-UHFFFAOYSA-N",
}


def _angle_deg(mol: Chem.Mol, centre: int, a: int, b: int) -> float | None:
    if mol.GetNumConformers() == 0:
        return None
    conf = mol.GetConformer()
    c = conf.GetAtomPosition(centre)
    pa = conf.GetAtomPosition(a)
    pb = conf.GetAtomPosition(b)
    va = (pa.x - c.x, pa.y - c.y)
    vb = (pb.x - c.x, pb.y - c.y)
    na = math.hypot(*va)
    nb = math.hypot(*vb)
    if na < 1e-6 or nb < 1e-6:
        return None
    cosine = max(-1.0, min(1.0, (va[0] * vb[0] + va[1] * vb[1]) / (na * nb)))
    return math.degrees(math.acos(cosine))


def _cl_pt_cl(mol: Chem.Mol) -> str | None:
    pts = [a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol() == "Pt"]
    cls = [a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol() == "Cl"]
    if len(pts) != 1 or len(cls) != 2:
        return None
    angle = _angle_deg(mol, pts[0], cls[0], cls[1])
    if angle is None:
        return "unknown"
    if 50.0 <= angle <= 130.0:
        return "cis"
    if angle >= 150.0:
        return "trans"
    return "unknown"


def _facts(molblock: str) -> Fact | tuple[str, ...] | None:
    if not molblock.strip():
        return None
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    if mol is None:
        return ("unparsed",)
    mol.UpdatePropertyCache(strict=False)
    fragments = Chem.GetMolFrags(mol)
    metals = tuple(a.GetSymbol() for a in mol.GetAtoms() if a.GetSymbol() in METALS)
    metal_bonds = 0
    dative = 0
    for bond in mol.GetBonds():
        begin, end = bond.GetBeginAtom(), bond.GetEndAtom()
        if begin.GetSymbol() not in METALS and end.GetSymbol() not in METALS:
            continue
        metal_bonds += 1
        if bond.GetBondType() == Chem.BondType.DATIVE:
            dative += 1
    return (len(fragments), metals, metal_bonds, dative, _cl_pt_cl(mol))


def test_fixture_molfiles_are_connected_coordination_drawings():
    for name, expected in FIXTURE_FACTS.items():
        text = (FIXTURES / name).read_text(encoding="utf-8")
        assert _facts(text) == expected, (name, _facts(text))


def test_molblock_for_accepts_the_coordination_fixtures():
    engine = ChemistryEngine()
    for name in FIXTURE_FACTS:
        molblock = (FIXTURES / name).read_text(encoding="utf-8")
        entry = TemplateEntry(id=name, name=name, category_id="x", molblock=molblock)
        prepared = molblock_for(entry, engine)
        assert "V2000" in prepared or "V3000" in prepared
        facts = _facts(prepared)
        assert isinstance(facts, tuple) and facts[0] == 1
        assert facts[1] == FIXTURE_FACTS[name][1]


def test_add_fragment_then_get_molfile_keeps_or_drops_coordination_as_measured(qapp):
    backend = _ready_backend(qapp)
    assert _run_js(qapp, backend, "typeof window.ketcher.addFragment") == "function"
    measured: dict[str, Fact | tuple[str, ...] | None] = {}
    for name in FINDING_ADD_FRAGMENT:
        molblock = (FIXTURES / name).read_text(encoding="utf-8")
        backend.load_molblock("")
        error = _wait_callback(qapp, lambda cb, mb=molblock: backend.add_fragment(mb, cb))
        assert error is None, (name, error)
        returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        assert "V2000" in returned or "V3000" in returned, (name, returned[:200])
        measured[name] = _facts(returned)
    assert measured == FINDING_ADD_FRAGMENT, (
        "Ketcher addFragment coordination round-trip changed. Re-run this file on the "
        f"vendored bundle and update FINDING_ADD_FRAGMENT. got={measured!r}"
    )


def test_load_molblock_then_get_molfile_keeps_or_drops_coordination_as_measured(qapp):
    backend = _ready_backend(qapp)
    measured: dict[str, Fact | tuple[str, ...] | None] = {}
    for name in FINDING_LOAD:
        molblock = (FIXTURES / name).read_text(encoding="utf-8")
        backend.load_molblock(molblock)
        _wait_until(qapp, lambda: False, timeout_seconds=1.0)
        returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        measured[name] = _facts(returned)
    assert measured == FINDING_LOAD, (
        "Ketcher setMolecule coordination round-trip changed. Re-run this file on the "
        f"vendored bundle and update FINDING_LOAD. got={measured!r}"
    )


def _carbon_five_rings(mol: Chem.Mol) -> int:
    em = Chem.EditableMol(Chem.Mol())
    mapping: dict[int, int] = {}
    for atom in mol.GetAtoms():
        if atom.GetSymbol() == "C":
            mapping[atom.GetIdx()] = em.AddAtom(Chem.Atom(6))
    for bond in mol.GetBonds():
        begin, end = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if begin in mapping and end in mapping:
            em.AddBond(mapping[begin], mapping[end], Chem.BondType.SINGLE)
    carbon = em.GetMol()
    if carbon.GetNumAtoms() == 0:
        return 0
    Chem.GetSSSR(carbon)
    return sum(1 for ring in carbon.GetRingInfo().AtomRings() if len(ring) == 5)


def _sandwich_graph(mol: Chem.Mol, metal: str) -> SandwichGraph:
    mol.UpdatePropertyCache(strict=False)
    metal_c = 0
    c_c = 0
    dative = 0
    for bond in mol.GetBonds():
        begin, end = bond.GetBeginAtom(), bond.GetEndAtom()
        symbols = {begin.GetSymbol(), end.GetSymbol()}
        if symbols == {metal, "C"}:
            metal_c += 1
            if bond.GetBondType() == Chem.BondType.DATIVE:
                dative += 1
        elif symbols == {"C"}:
            c_c += 1
    return (
        mol.GetNumAtoms(),
        mol.GetNumBonds(),
        metal_c,
        c_c,
        len(Chem.GetMolFrags(mol)),
        _carbon_five_rings(mol),
        dative,
    )


def _split_canvas_and_sandwich(molblock: str, metal: str) -> tuple[Chem.Mol, Chem.Mol]:
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    assert mol is not None
    mol.UpdatePropertyCache(strict=False)
    frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=False)
    sandwiches = [frag for frag in frags if any(a.GetSymbol() == metal for a in frag.GetAtoms())]
    canvases = [frag for frag in frags if not any(a.GetSymbol() == metal for a in frag.GetAtoms())]
    assert len(sandwiches) == 1, sandwiches
    assert len(canvases) == 1, canvases
    return canvases[0], sandwiches[0]


def _methane_molblock() -> str:
    engine = ChemistryEngine()
    mol = engine.mol_from_smiles("C")
    from rdkit.Chem import rdDepictor

    rdDepictor.Compute2DCoords(mol)
    return Chem.MolToMolBlock(mol)


def _canvas_identity(mol: Chem.Mol) -> tuple[int, int, tuple[str, ...]]:
    mol.UpdatePropertyCache(strict=False)
    return (
        mol.GetNumAtoms(),
        mol.GetNumBonds(),
        tuple(sorted(a.GetSymbol() for a in mol.GetAtoms())),
    )


def test_sandwich_fixtures_have_connected_identity_and_graph():
    from rdkit.Chem import rdMolDescriptors
    from rdkit.Chem.inchi import MolToInchiKey

    for name, (metal, formula, charge, radicals, inchikey) in SANDWICH_IDENTITY.items():
        text = (FIXTURES / name).read_text(encoding="utf-8")
        mol = Chem.MolFromMolBlock(text, sanitize=False, removeHs=False)
        assert mol is not None, name
        mol.UpdatePropertyCache(strict=False)
        expected_graph = (
            FCCOOH_SANDWICH if name == "ferrocenecarboxylic_acid.mol" else STANDALONE_SANDWICH
        )
        assert _sandwich_graph(mol, metal) == expected_graph, name
        assert rdMolDescriptors.CalcMolFormula(mol) == formula, name
        assert Chem.GetFormalCharge(mol) == charge, name
        assert sum(a.GetNumRadicalElectrons() for a in mol.GetAtoms()) == radicals, name
        assert MolToInchiKey(mol) == inchikey, name
        if name in PUBCHEM_ION_PAIR_INCHIKEY:
            assert inchikey != PUBCHEM_ION_PAIR_INCHIKEY[name], name
            assert inchikey == CHEBI_CONNECTED_INCHIKEY[name], name


def test_combine_to_the_right_keeps_each_sandwich_on_an_occupied_canvas():
    methane = _methane_molblock()
    methane_mol = Chem.MolFromMolBlock(methane, sanitize=False, removeHs=False)
    assert methane_mol is not None
    for name, (metal, *_rest) in SANDWICH_IDENTITY.items():
        fixture = (FIXTURES / name).read_text(encoding="utf-8")
        combined = combine_to_the_right(methane, fixture)
        canvas, sandwich = _split_canvas_and_sandwich(combined, metal)
        assert _canvas_identity(canvas) == _canvas_identity(methane_mol), name
        assert _sandwich_graph(sandwich, metal) == FINDING_COMBINED_LOAD[name], name


def test_set_molecule_of_a_combined_canvas_keeps_each_sandwich_as_measured(qapp):
    backend = _ready_backend(qapp)
    methane = _methane_molblock()
    methane_mol = Chem.MolFromMolBlock(methane, sanitize=False, removeHs=False)
    assert methane_mol is not None
    for name, (metal, *_rest) in SANDWICH_IDENTITY.items():
        fixture = (FIXTURES / name).read_text(encoding="utf-8")
        combined = combine_to_the_right(methane, fixture)
        backend.load_molblock(combined)
        _wait_until(qapp, lambda: False, timeout_seconds=1.0)
        returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        canvas, sandwich = _split_canvas_and_sandwich(returned, metal)
        assert _canvas_identity(canvas) == _canvas_identity(methane_mol), name
        assert _sandwich_graph(sandwich, metal) == FINDING_COMBINED_LOAD[name], name


def test_insert_template_molblock_keeps_each_sandwich_on_an_occupied_canvas(qapp):
    from PySide6.QtGui import QUndoStack

    from openchem.domain.molecule import MoleculeModel
    from openchem.events.base import EventBus
    from openchem.ui.widgets.molecule_editor_widget import MoleculeEditorWidget

    engine = ChemistryEngine()
    backend = _ready_backend(qapp)
    for name, (metal, *_rest) in SANDWICH_IDENTITY.items():
        undo = QUndoStack()
        widget = MoleculeEditorWidget(engine, EventBus(), undo, backend=backend)
        molecule = MoleculeModel(display_name="methane")
        engine.set_structure_from_smiles(molecule, "C")
        widget.set_molecule(molecule)
        _wait_until(qapp, lambda: False, timeout_seconds=1.0)
        methane = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        methane_mol = Chem.MolFromMolBlock(methane, sanitize=False, removeHs=False)
        assert methane_mol is not None, name
        before = undo.count()
        fixture = (FIXTURES / name).read_text(encoding="utf-8")
        error = _wait_callback(qapp, lambda cb, mb=fixture: widget.insert_template_molblock(mb, cb))
        assert error is None, name
        _wait_until(qapp, lambda b=before: undo.count() - b == 1, timeout_seconds=10)
        assert undo.count() - before == 1, name
        returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        canvas, sandwich = _split_canvas_and_sandwich(returned, metal)
        assert _canvas_identity(canvas) == _canvas_identity(methane_mol), name
        assert _sandwich_graph(sandwich, metal) == FINDING_COMBINED_LOAD[name], name
        undo.undo()
        _wait_until(qapp, lambda: False, timeout_seconds=1.0)
        after_undo = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        undo_mol = Chem.MolFromMolBlock(after_undo, sanitize=False, removeHs=False)
        assert undo_mol is not None, name
        assert _canvas_identity(undo_mol) == _canvas_identity(methane_mol), name
        assert not any(a.GetSymbol() == metal for a in undo_mol.GetAtoms()), name
        undo.redo()
        _wait_until(qapp, lambda: False, timeout_seconds=1.0)
        after_redo = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
        redo_canvas, redo_sandwich = _split_canvas_and_sandwich(after_redo, metal)
        assert _canvas_identity(redo_canvas) == _canvas_identity(methane_mol), name
        assert _sandwich_graph(redo_sandwich, metal) == FINDING_COMBINED_LOAD[name], name
        undo.undo()
        _wait_until(qapp, lambda: False, timeout_seconds=1.0)
