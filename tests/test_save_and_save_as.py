"""Save writes to the project's own file; Save As always asks (`MainWindow._save_project` / `_save_project_as`)."""

from __future__ import annotations

from pathlib import Path

import pytest
from PySide6.QtWidgets import QFileDialog, QMessageBox

from openchem.app.main_window import MainWindow
from openchem.app.session import SessionManager
from openchem.app.settings import Settings
from openchem.bootstrap import build_service_container
from openchem.domain.molecule import MoleculeModel
from openchem.services.recovery_service import RecoveryService


@pytest.fixture
def window(qapp, tmp_path):
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    built = MainWindow(services, settings, SessionManager())
    yield built
    built.close()


def _answer_dialog_with(monkeypatch, answer: str):
    """Replace the save dialog; the returned list records every time it was shown (and its start path)."""
    shown: list[str] = []

    def fake(parent=None, caption="", dir="", *a, **k):
        shown.append(dir)
        return (answer, "")

    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(fake))
    return shown


def test_first_save_asks_then_later_saves_do_not(window, tmp_path, monkeypatch):
    target = tmp_path / "first.ocsproj"
    shown = _answer_dialog_with(monkeypatch, str(target))

    assert window._save_project() is True
    assert len(shown) == 1 and target.is_file()

    target.unlink()
    assert window._save_project() is True
    assert len(shown) == 1, "a project that has a file was asked for one again"
    assert target.is_file(), "Save did not write to the project's own file"


def test_save_as_always_asks_and_the_next_save_goes_to_the_new_file(window, tmp_path, monkeypatch):
    first, second = tmp_path / "a.ocsproj", tmp_path / "b.ocsproj"
    shown = _answer_dialog_with(monkeypatch, str(first))
    window._save_project()
    shown = _answer_dialog_with(monkeypatch, str(second))

    assert window._save_project_as() is True
    assert len(shown) == 1 and Path(shown[0]) == first, "Save As did not offer the current file's name and folder"
    first.unlink()
    window._save_project()
    assert second.is_file() and not first.exists(), "Save kept writing to the old file after Save As"


def test_cancelled_save_as_changes_nothing(window, tmp_path, monkeypatch):
    _answer_dialog_with(monkeypatch, "")
    assert window._save_project_as() is False
    assert getattr(window, "_project_path", "") == ""


def test_a_new_project_does_not_inherit_the_last_file(window, tmp_path, monkeypatch):
    target = tmp_path / "old.ocsproj"
    shown = _answer_dialog_with(monkeypatch, str(target))
    window._save_project()
    window._new_project()
    window._save_project()
    assert len(shown) == 2, "Save on a new project wrote over the previous project's file"


def test_an_opened_project_saves_back_to_where_it_came_from(window, tmp_path, monkeypatch):
    target = tmp_path / "opened.ocsproj"
    _answer_dialog_with(monkeypatch, str(target))
    window._save_project()
    window._new_project()
    window.open_project_file(target)
    target.unlink()
    shown = _answer_dialog_with(monkeypatch, "")
    assert window._save_project() is True
    assert shown == [] and target.is_file()


def test_a_vanished_folder_falls_back_to_asking(window, tmp_path, monkeypatch):
    folder = tmp_path / "gone"
    folder.mkdir()
    _answer_dialog_with(monkeypatch, str(folder / "p.ocsproj"))
    window._save_project()
    (folder / "p.ocsproj").unlink()
    folder.rmdir()
    shown = _answer_dialog_with(monkeypatch, "")
    assert window._save_project() is False
    assert len(shown) == 1


# --- a write or a read that fails --------------------------------------------------------------------------------
#
# Save used to go through a QUndoCommand. PySide prints an exception raised in `redo()` and carries on, so a
# failed write was followed by "mark clean, delete the recovery copy, the window may close".


def _unsaved_with_a_recovery_copy(window, tmp_path, qapp):
    service = RecoveryService(window._services.project_service, tmp_path / "recovery")
    window.enable_recovery(service, delay_ms=0)
    window._new_project()
    window.add_molecule(MoleculeModel(display_name="kept"))
    window._session.mark_dirty()
    window._schedule_recovery()
    for _ in range(30):
        qapp.processEvents()
    assert service.candidates(), "no recovery copy to lose"
    return service


def _break_saving(window, monkeypatch):
    def fail(*_args, **_kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(window._services.project_service, "save", fail)
    shown: list[str] = []
    monkeypatch.setattr(QMessageBox, "critical", staticmethod(lambda parent, title, text, *a: shown.append(text)))
    return shown


@pytest.mark.parametrize("save", ["_save_project", "_save_project_as"])
def test_a_failed_save_says_so_and_keeps_the_work(window, qapp, tmp_path, monkeypatch, save):
    service = _unsaved_with_a_recovery_copy(window, tmp_path, qapp)
    target = tmp_path / "never.ocsproj"
    _answer_dialog_with(monkeypatch, str(target))
    shown = _break_saving(window, monkeypatch)

    assert getattr(window, save)() is False
    assert window._session.is_dirty
    assert window._project_path == "", "a file that was never written became the project's file"
    assert service.candidates(), "the recovery copy was deleted although nothing was saved"
    assert len(shown) == 1 and "never.ocsproj" in shown[0] and "disk full" in shown[0]


def test_a_failed_save_to_the_projects_own_file_says_so(window, qapp, tmp_path, monkeypatch):
    _answer_dialog_with(monkeypatch, str(tmp_path / "own.ocsproj"))
    assert window._save_project() is True
    window._session.mark_dirty()
    shown = _break_saving(window, monkeypatch)

    assert window._save_project() is False
    assert window._session.is_dirty and len(shown) == 1


def test_choosing_save_on_close_does_not_close_over_a_failed_save(window, qapp, tmp_path, monkeypatch):
    service = _unsaved_with_a_recovery_copy(window, tmp_path, qapp)
    _answer_dialog_with(monkeypatch, str(tmp_path / "never.ocsproj"))
    _break_saving(window, monkeypatch)
    monkeypatch.setattr(QMessageBox, "warning", staticmethod(lambda *a, **k: QMessageBox.StandardButton.Save))
    project = window._session.project
    window.show()

    assert window.close() is False and window.isVisible()
    window._new_project()
    assert window._session.project is project, "New replaced a project that could not be saved"
    assert service.candidates()
    window._session.mark_clean()  # so the fixture's close asks nothing


def test_saving_leaves_redo_alone(window, tmp_path, monkeypatch):
    _answer_dialog_with(monkeypatch, str(tmp_path / "p.ocsproj"))
    window.add_molecule(MoleculeModel(display_name="undone"))
    window._undo_stack.undo()
    assert window._undo_stack.canRedo()

    assert window._save_project() is True
    assert window._undo_stack.canRedo(), "Save threw away the redo history"


def test_a_project_that_cannot_be_opened_says_so_and_changes_nothing(window, tmp_path, monkeypatch):
    broken = tmp_path / "broken.ocsproj"
    broken.write_text("{ not a project", encoding="utf-8")
    shown: list[str] = []
    monkeypatch.setattr(QMessageBox, "critical", staticmethod(lambda parent, title, text, *a: shown.append(text)))
    window._new_project()
    project = window._session.project

    window.open_project_file(broken)
    assert window._session.project is project
    assert len(shown) == 1 and "broken.ocsproj" in shown[0]
