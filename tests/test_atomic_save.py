"""Save replaces the project file whole, or not at all (F2 of docs/SAVE_SAFETY_DESIGN.md)."""

from __future__ import annotations

import io
import os
import stat

import pytest

from openchem.domain.project import ProjectModel
from openchem.events.base import EventBus
from openchem.services.project_service import ProjectService


@pytest.fixture
def service() -> ProjectService:
    return ProjectService(EventBus())


@pytest.fixture
def saved(service, tmp_path):
    """A folder holding one saved project: (path, its bytes)."""
    path = tmp_path / "work.ocsproj"
    service.save(ProjectModel(name="before"), path)
    return path, path.read_bytes()


def _names(folder):
    return sorted(entry.name for entry in folder.iterdir())


def test_the_file_holds_what_serialise_returns(service, tmp_path):
    project = ProjectModel(name="whole")
    path = tmp_path / "whole.ocsproj"
    service.save(project, path)
    assert path.read_text(encoding="utf-8") == service.serialise(project)
    assert _names(tmp_path) == ["whole.ocsproj"]


def test_a_write_that_stops_half_way_leaves_the_old_file(service, saved, monkeypatch):
    path, before = saved
    real_open = io.open

    def open_that_fills_the_disk(*args, **kwargs):
        stream = real_open(*args, **kwargs)
        mode = args[1] if len(args) > 1 else kwargs.get("mode", "r")
        if "w" in mode:
            real_write = stream.write

            def half(text):
                real_write(text[: len(text) // 2])
                stream.flush()
                raise OSError(28, "No space left on device")

            stream.write = half
        return stream

    monkeypatch.setattr(io, "open", open_that_fills_the_disk)
    with pytest.raises(OSError, match="No space left"):
        service.save(ProjectModel(name="after"), path)
    monkeypatch.undo()

    assert path.read_bytes() == before
    assert _names(path.parent) == [path.name]


def test_a_replace_that_fails_leaves_the_old_file(service, saved, monkeypatch):
    path, before = saved

    def refuse(source, destination):
        raise OSError("replace failed")

    monkeypatch.setattr(os, "replace", refuse)
    with pytest.raises(OSError, match="replace failed"):
        service.save(ProjectModel(name="after"), path)

    assert path.read_bytes() == before
    assert _names(path.parent) == [path.name]


def test_a_file_held_for_a_moment_is_saved_on_a_later_try(service, saved, monkeypatch):
    path, _before = saved
    real_replace = os.replace
    attempts = []

    def held_twice(source, destination):
        attempts.append(1)
        if len(attempts) < 3:
            raise PermissionError(13, "held by another program")
        real_replace(source, destination)

    monkeypatch.setattr(os, "replace", held_twice)
    service.save(ProjectModel(name="after"), path)

    assert len(attempts) == 3
    assert service.load(path).name == "after"


def test_a_file_held_for_good_is_reported(service, saved, monkeypatch):
    path, before = saved
    attempts = []

    def held(source, destination):
        attempts.append(1)
        raise PermissionError(13, "held by another program")

    monkeypatch.setattr(os, "replace", held)
    with pytest.raises(PermissionError):
        service.save(ProjectModel(name="after"), path)

    assert 1 < len(attempts) < 10
    assert path.read_bytes() == before
    assert _names(path.parent) == [path.name]


def test_a_read_only_file_is_not_replaced(service, saved):
    path, before = saved
    path.chmod(stat.S_IREAD)
    try:
        if os.access(path, os.W_OK):
            pytest.skip("this account can write a read-only file")
        with pytest.raises(PermissionError):
            service.save(ProjectModel(name="after"), path)
        assert path.read_bytes() == before
        assert _names(path.parent) == [path.name]
    finally:
        path.chmod(stat.S_IREAD | stat.S_IWRITE)


def test_a_link_is_followed_not_replaced(service, saved):
    target, _before = saved
    link = target.parent / "link.ocsproj"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("this account cannot make a symbolic link")

    service.save(ProjectModel(name="through the link"), link)

    assert link.is_symlink()
    assert service.load(target).name == "through the link"


@pytest.mark.skipif(os.name == "nt", reason="POSIX permission bits")
def test_the_permissions_are_kept(service, saved, tmp_path):
    path, _before = saved
    path.chmod(0o640)
    service.save(ProjectModel(name="after"), path)
    assert stat.S_IMODE(path.stat().st_mode) == 0o640


@pytest.mark.skipif(os.name == "nt", reason="POSIX permission bits")
def test_a_new_file_is_not_private_to_its_owner(service, tmp_path):
    previous = os.umask(0o022)
    try:
        path = tmp_path / "new.ocsproj"
        service.save(ProjectModel(name="new"), path)
    finally:
        os.umask(previous)
    assert stat.S_IMODE(path.stat().st_mode) == 0o644
