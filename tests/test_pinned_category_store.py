"""Pinned shipped-category IDs persist next to the user template library."""

from __future__ import annotations

from openchem.domain.pinned_category_store import PinnedCategoryStore, pin_path
from openchem.domain.structure_template import MY_TEMPLATES_ID


def test_missing_file_means_no_pins(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENCHEM_DATA_ROOT", str(tmp_path))
    store = PinnedCategoryStore(tmp_path)
    assert store.ids() == ()
    assert not pin_path(tmp_path).exists()


def test_pin_is_idempotent_and_survives_a_new_store(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENCHEM_DATA_ROOT", str(tmp_path))
    store = PinnedCategoryStore(tmp_path)
    assert store.pin("rings")
    assert store.pin("rings")
    assert store.ids() == ("rings",)
    store.pin("heterocycles")
    assert store.ids() == ("rings", "heterocycles")
    again = PinnedCategoryStore(tmp_path)
    assert again.ids() == ("rings", "heterocycles")


def test_unknown_and_user_ids_are_refused_and_unpin_is_harmless(tmp_path):
    store = PinnedCategoryStore(tmp_path)
    assert not store.pin("not_a_category")
    assert not store.pin(MY_TEMPLATES_ID)
    assert not store.pin("user:extra")
    store.unpin("rings")
    store.pin("rings")
    store.unpin("gone")
    assert store.ids() == ("rings",)


def test_unknown_ids_in_the_file_do_not_become_buttons(tmp_path):
    path = pin_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text('{"version": 1, "ids": ["rings", "deleted_catalog", "user:x"]}\n', encoding="utf-8")
    store = PinnedCategoryStore(tmp_path)
    assert store.ids() == ("rings",)
