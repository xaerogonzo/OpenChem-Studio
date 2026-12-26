"""Cited hydrate catalog: identities must be fragment_key forms."""

import json

import pytest
from rdkit import Chem

from openchem.chem import salt_hydrates
from openchem.chem.salt_components import fragment_formal_charge, fragment_key
from openchem.chem.salt_hydrates import load_salt_hydrates


def test_shipped_rows_are_canonical_ions_with_positive_n() -> None:
    rows = load_salt_hydrates()
    assert len(rows) >= 2
    for row in rows:
        cation = Chem.MolFromSmiles(row.cation_identity)
        anion = Chem.MolFromSmiles(row.anion_identity)
        assert cation is not None and anion is not None
        assert fragment_key(cation) == row.cation_identity
        assert fragment_key(anion) == row.anion_identity
        assert fragment_formal_charge(cation) > 0
        assert fragment_formal_charge(anion) < 0
        assert row.listed_n > 0
        assert row.source_key == "salt_hydrate_catalog"
    listed = {(row.cation_identity, row.anion_identity, row.listed_n) for row in rows}
    assert ("[Cu+2]", "O=S(=O)([O-])[O-]", 5) in listed
    assert ("[Ca+2]", "O=S(=O)([O-])[O-]", 2) in listed
    assert ("[Mg+2]", "O=S(=O)([O-])[O-]", 7) in listed
    names = {row.name for row in rows}
    assert "Copper sulfate pentahydrate" in names
    assert "Calcium sulfate dihydrate (gypsum)" in names


def test_load_is_deterministic() -> None:
    assert load_salt_hydrates() == load_salt_hydrates()


def _write_and_load(tmp_path, monkeypatch, payload) -> None:
    path = tmp_path / "salt_hydrates.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setattr(salt_hydrates, "_catalog_path", lambda: path)
    load_salt_hydrates()


def test_load_refuses_noncanonical_key(tmp_path, monkeypatch) -> None:
    payload = json.loads(salt_hydrates._catalog_path().read_text(encoding="utf-8"))
    payload["hydrates"][0]["cation_identity"] = "[Cu++]"
    with pytest.raises(ValueError, match="fragment_key"):
        _write_and_load(tmp_path, monkeypatch, payload)


def test_load_refuses_wrong_charge_sign(tmp_path, monkeypatch) -> None:
    payload = json.loads(salt_hydrates._catalog_path().read_text(encoding="utf-8"))
    payload["hydrates"][0]["cation_identity"] = "[Cl-]"
    with pytest.raises(ValueError, match="cation"):
        _write_and_load(tmp_path, monkeypatch, payload)


def test_load_refuses_nonpositive_listed_n(tmp_path, monkeypatch) -> None:
    payload = json.loads(salt_hydrates._catalog_path().read_text(encoding="utf-8"))
    payload["hydrates"][0]["listed_n"] = 0
    with pytest.raises(ValueError, match="listed_n"):
        _write_and_load(tmp_path, monkeypatch, payload)


def test_load_refuses_bool_listed_n(tmp_path, monkeypatch) -> None:
    payload = json.loads(salt_hydrates._catalog_path().read_text(encoding="utf-8"))
    payload["hydrates"][0]["listed_n"] = True
    with pytest.raises(ValueError, match="listed_n"):
        _write_and_load(tmp_path, monkeypatch, payload)


def test_load_refuses_missing_source_key(tmp_path, monkeypatch) -> None:
    payload = json.loads(salt_hydrates._catalog_path().read_text(encoding="utf-8"))
    payload["hydrates"][0]["source_key"] = ""
    with pytest.raises(ValueError, match="source_key"):
        _write_and_load(tmp_path, monkeypatch, payload)


def test_load_refuses_unreadable_smiles(tmp_path, monkeypatch) -> None:
    payload = json.loads(salt_hydrates._catalog_path().read_text(encoding="utf-8"))
    payload["hydrates"][0]["cation_identity"] = "not-smiles"
    with pytest.raises(ValueError, match="could not be read"):
        _write_and_load(tmp_path, monkeypatch, payload)
