"""Probe: does Ketcher addFragment consume a dummy ``*`` on a selected atom?

True fragment attach uses RDKit fuse when this measurement says the dummy
remains. The assertions hold the measured molfile, so a Ketcher upgrade
cannot silently change the product path.
"""

from __future__ import annotations

from pathlib import Path

from rdkit import Chem

from openchem.chem.engine import ChemistryEngine
from openchem.chem.fragment_fuse import fuse_fragment
from openchem.chem.structure_templates import molblock_for
from openchem.domain.structure_template import TemplateEntry

from tests.test_ketcher_editor_backend import _get_molblock_sync, _ready_backend, _wait_until
from tests.test_template_insert import _wait_callback

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ketcher" / "methyl_fragment.mol"

# Measured on the vendored Ketcher bundle: addFragment of *C onto selected
# benzene carbon leaves the dummy in the molfile (two components).
FINDING_ADD_FRAGMENT = {
    "dummy_remaining": True,
    "components": 2,
}


def _benzene() -> str:
    engine = ChemistryEngine()
    return molblock_for(TemplateEntry(id="a", name="a", category_id="x", smiles="c1ccccc1"), engine)


def _graph_facts(molblock: str) -> dict[str, object]:
    if not molblock.strip():
        return {"dummy_remaining": None, "components": None}
    mol = Chem.MolFromMolBlock(molblock, sanitize=False, removeHs=False)
    if mol is None:
        return {"dummy_remaining": None, "components": None}
    dummy = any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms())
    return {
        "dummy_remaining": dummy,
        "components": len(Chem.GetMolFrags(mol)),
    }


def test_add_fragment_of_a_star_carbon_leaves_the_dummy_as_measured(qapp):
    backend = _ready_backend(qapp)
    benzene = _benzene()
    backend.load_molblock(benzene)
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    backend.select_atoms([0])
    _wait_until(qapp, lambda: False, timeout_seconds=0.5)
    methyl = FIXTURE.read_text(encoding="utf-8")
    error = _wait_callback(qapp, lambda cb: backend.add_fragment(methyl, cb))
    assert error is None, error
    returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    measured = _graph_facts(returned)
    assert measured == FINDING_ADD_FRAGMENT, (
        "Ketcher addFragment *C round-trip changed. Re-run this file on the "
        f"vendored bundle and update FINDING_ADD_FRAGMENT. got={measured!r}"
    )


def test_add_fragment_after_a_canvas_edit_still_leaves_the_dummy(qapp):
    backend = _ready_backend(qapp)
    backend.load_molblock(_benzene())
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    engine = ChemistryEngine()
    trimmed = molblock_for(
        TemplateEntry(id="t", name="t", category_id="x", smiles="CCCCC"), engine
    )
    backend.load_molblock(trimmed)
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    backend.select_atoms([0])
    _wait_until(qapp, lambda: False, timeout_seconds=0.5)
    error = _wait_callback(
        qapp, lambda cb: backend.add_fragment(FIXTURE.read_text(encoding="utf-8"), cb)
    )
    assert error is None, error
    returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    measured = _graph_facts(returned)
    assert measured["dummy_remaining"] is True


def test_rdkit_fuse_consumes_the_dummy_ketcher_left(qapp):
    benzene = _benzene()
    fused = fuse_fragment(benzene, 0, FIXTURE.read_text(encoding="utf-8"))
    facts = _graph_facts(fused)
    assert facts == {"dummy_remaining": False, "components": 1}


def test_attach_fragment_molblock_consumes_the_dummy_and_undo_restores_benzene(qapp):
    from PySide6.QtGui import QUndoStack

    from openchem.domain.molecule import MoleculeModel
    from openchem.events.base import EventBus
    from openchem.ui.widgets.molecule_editor_widget import MoleculeEditorWidget

    engine = ChemistryEngine()
    backend = _ready_backend(qapp)
    undo = QUndoStack()
    widget = MoleculeEditorWidget(engine, EventBus(), undo, backend=backend)
    molecule = MoleculeModel(display_name="benzene")
    engine.set_structure_from_smiles(molecule, "c1ccccc1")
    widget.set_molecule(molecule)
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    before = undo.count()
    widget._on_atom_selected_for_attach(0)
    error = _wait_callback(
        qapp,
        lambda cb: widget.attach_fragment_molblock(FIXTURE.read_text(encoding="utf-8"), cb),
    )
    assert error is None, error
    _wait_until(qapp, lambda: undo.count() - before == 1, timeout_seconds=10)
    returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    assert _graph_facts(returned) == {"dummy_remaining": False, "components": 1}
    fused = Chem.MolFromMolBlock(returned, sanitize=True)
    assert fused is not None
    assert fused.GetNumAtoms() == 7
    undo.undo()
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    after_undo = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    undo_mol = Chem.MolFromMolBlock(after_undo, sanitize=False, removeHs=False)
    assert undo_mol is not None
    assert undo_mol.GetNumAtoms() == 6
    assert not any(atom.GetAtomicNum() == 0 for atom in undo_mol.GetAtoms())
    undo.redo()
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    after_redo = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    assert _graph_facts(after_redo) == {"dummy_remaining": False, "components": 1}
