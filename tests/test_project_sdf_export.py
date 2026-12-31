"""Every molecule in a project to one SD file, and back."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QFileDialog, QMessageBox
from rdkit import Chem

from openchem.app.main_window import MainWindow
from openchem.app.session import SessionManager
from openchem.app.settings import Settings
from openchem.bootstrap import build_service_container
from openchem.chem.engine import ChemistryEngine
from openchem.domain.molecule import MoleculeModel
from openchem.domain.project import ProjectModel
from openchem.services.export_service import ExportService
from openchem.services.import_service import ImportService


def _molecules(engine):
    made = []
    for name, smiles in (("β-alanine", "NCCC(=O)O"), ("two\nlines", "CCO")):
        model = MoleculeModel(display_name=name)
        engine.set_structure_from_smiles(model, smiles)
        made.append(model)
    return made


def test_every_molecule_and_its_name_survive_a_round_trip(tmp_path):
    engine = ChemistryEngine()
    target = tmp_path / "all.sdf"
    written, skipped = ExportService(engine).export_project_sdf(_molecules(engine), target)
    assert (written, skipped) == (2, [])
    back = ImportService(engine).import_file(target)
    assert [m.display_name for m in back] == ["β-alanine", "two lines"]
    assert [m.canonical_smiles for m in back] == ["NCCC(=O)O", "CCO"]


def test_a_molecule_with_no_structure_is_named_and_the_rest_are_written(tmp_path):
    engine = ChemistryEngine()
    target = tmp_path / "some.sdf"
    molecules = [MoleculeModel(display_name="blank"), *_molecules(engine)]
    written, skipped = ExportService(engine).export_project_sdf(molecules, target)
    assert written == 2 and skipped == [("blank", "it has no structure")]
    assert len(list(Chem.SDMolSupplier(str(target)))) == 2


def test_a_molecule_the_toolkit_cannot_write_does_not_stop_the_others(tmp_path):
    engine = ChemistryEngine()
    held = MoleculeModel(display_name="ClF3")
    held.molblock = Chem.MolToMolBlock(Chem.MolFromSmiles("FCl(F)F", sanitize=False), kekulize=False)
    target = tmp_path / "rest.sdf"
    written, skipped = ExportService(engine).export_project_sdf([held, *_molecules(engine)], target)
    assert written == 2 and [name for name, _why in skipped] == ["ClF3"]


def test_with_nothing_to_write_an_existing_file_is_left_alone(tmp_path):
    target = tmp_path / "keep.sdf"
    target.write_text("as it was", encoding="utf-8")
    written, skipped = ExportService(ChemistryEngine()).export_project_sdf([MoleculeModel(display_name="x")], target)
    assert written == 0 and len(skipped) == 1
    assert target.read_text(encoding="utf-8") == "as it was"


def test_an_unnamed_record_takes_the_file_name(tmp_path):
    target = tmp_path / "vendor.sdf"
    writer = Chem.SDWriter(str(target))
    writer.write(Chem.MolFromSmiles("CC"))
    writer.close()
    (model,) = ImportService(ChemistryEngine()).import_file(target)
    assert model.display_name == "vendor"


@pytest.fixture
def window(qapp, tmp_path):
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    built = MainWindow(services, settings, SessionManager())
    yield built
    built._undo_stack.setClean()
    built.close()


def test_the_menu_command_writes_the_file_and_says_what_it_left_out(window, tmp_path, monkeypatch):
    engine = window._services.chemistry_engine
    project = ProjectModel(name="lib")
    project.molecules.extend([*_molecules(engine), MoleculeModel(display_name="blank")])
    window._set_project(project)
    said = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: (str(tmp_path / "lib"), ""))
    monkeypatch.setattr(QMessageBox, "information", lambda _p, _t, text: said.append(text))
    window._export_project_sdf()
    assert len(list(Chem.SDMolSupplier(str(tmp_path / "lib.sdf")))) == 2
    assert "Wrote 2 of 3" in said[0] and "blank: it has no structure" in said[0]
