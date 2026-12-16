"""Draft-template checker: stereo names, dummy atoms, parse."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "template_draft_check", ROOT / "tools" / "template_draft_check.py"
)
draft = importlib.util.module_from_spec(_spec)
sys.modules["template_draft_check"] = draft
assert _spec.loader is not None
_spec.loader.exec_module(draft)


def test_a_cis_name_without_slash_bonds_needs_stereo():
    assert draft.name_implies_stereo("cis-Decalin")
    assert draft.name_implies_stereo("(1R,4R)-Camphor")
    assert draft.name_implies_stereo("(S)-Ibuprofen")
    assert draft.name_implies_stereo("L-Alanine")
    assert not draft.name_implies_stereo("Benzene")
    assert not draft.name_implies_stereo(
        "1-Ethyl-3-(3-dimethylaminopropyl)carbodiimide"
    )
    assert not draft.name_implies_stereo(
        "1,1,1-Trichloro-2,2-bis(4-chlorophenyl)ethane"
    )
    assert draft.smiles_has_stereo(r"C/C=C/C")
    assert draft.smiles_has_stereo("C[C@H](O)C")
    assert not draft.smiles_has_stereo("C1CCCCC1")


def test_benzene_draft_is_a_shipped_duplicate(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "id": "benzene",
                        "name": "Benzene",
                        "smiles": "c1ccccc1",
                        "category_id": "rings",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["rows"][0]["status"] == "duplicate_shipped"


def test_a_dummy_atom_is_refused(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "id": "phenyl",
                        "name": "Phenyl",
                        "smiles": "*c1ccccc1",
                        "category_id": "functional_groups",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["rows"][0]["status"] == "refused"
    assert any("dummy" in r for r in report["rows"][0]["reasons"])


def test_a_fragment_dummy_is_ok_on_the_designated_category(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "kind": "fragment",
                "entries": [
                    {
                        "id": "pentyl_draft_probe",
                        "name": "Pentyl draft probe",
                        "smiles": "*CCCCC",
                        "category_id": "functional_group_fragments",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["counts"].get("ok") == 1
    assert report["rows"][0]["inchikey"]


def test_two_dummy_fragment_is_refused(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "id": "linker",
                        "name": "Methylene linker",
                        "smiles": "*C*",
                        "category_id": "functional_group_fragments",
                        "kind": "fragment",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["rows"][0]["status"] == "refused"
    assert any("topology" in r or "dummy" in r for r in report["rows"][0]["reasons"])


def test_a_new_named_molecule_with_stereo_is_ok(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "id": "s_2_bromobutane",
                        "name": "(S)-2-Bromobutane",
                        "smiles": "CC[C@H](C)Br",
                        "category_id": "functional_groups",
                        "stereo_in_name": True,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["counts"].get("ok") == 1
    assert report["rows"][0]["inchikey"]


def test_propyl_and_isopropyl_are_not_duplicate_drafts(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "kind": "fragment",
                "entries": [
                    {
                        "id": "pentyl_isomer_a",
                        "name": "Pentyl isomer A",
                        "smiles": "*CCCCC",
                        "category_id": "functional_group_fragments",
                    },
                    {
                        "id": "pentyl_isomer_b",
                        "name": "Pentyl isomer B",
                        "smiles": "*C(C)CCC",
                        "category_id": "functional_group_fragments",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["counts"].get("ok") == 2
    assert report["rows"][0]["inchikey"] == report["rows"][1]["inchikey"]
    assert report["rows"][0]["dummy_smiles"] != report["rows"][1]["dummy_smiles"]
    assert report["rows"][1].get("hcap_collides")


def test_identical_dummy_traversal_is_duplicate_draft(tmp_path: Path):
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "kind": "fragment",
                "entries": [
                    {
                        "id": "hexyl_a",
                        "name": "Hexyl A",
                        "smiles": "*CCCCCC",
                        "category_id": "functional_group_fragments",
                    },
                    {
                        "id": "hexyl_b",
                        "name": "Hexyl B",
                        "smiles": "CCCCCC*",
                        "category_id": "functional_group_fragments",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    assert report["rows"][1]["status"] == "duplicate_draft"
    assert any("dummy identity" in r for r in report["rows"][1]["reasons"])


def test_pubchem_uses_methyl_cap_when_hcap_collides(tmp_path: Path, monkeypatch):
    queried: list[str] = []

    def fake_lookup(inchikey: str) -> dict:
        queried.append(inchikey)
        return {"found": True, "inchikey": inchikey, "title": "Butane"}

    monkeypatch.setattr(draft, "_pubchem_by_inchikey", fake_lookup)
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "kind": "fragment",
                "entries": [
                    {
                        "id": "heptyl_live",
                        "name": "Heptyl live",
                        "smiles": "*CCCCCCC",
                        "category_id": "functional_group_fragments",
                    },
                    {
                        "id": "isoheptyl_live",
                        "name": "Isoheptyl live",
                        "smiles": "*C(C)CCCCC",
                        "category_id": "functional_group_fragments",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    draft.attach_pubchem(report)
    assert report["rows"][1]["pubchem"]["representation"] == "methyl_cap"
    assert queried[-1] == report["rows"][1]["methyl_inchikey"]
    assert report["rows"][1]["pubchem"]["queried_inchikey"] != report["rows"][1]["inchikey"]


def test_pubchem_network_error_is_not_a_404_fallback(tmp_path: Path, monkeypatch):
    def boom(_inchikey: str) -> dict:
        raise TimeoutError("timed out")

    monkeypatch.setattr(draft, "_pubchem_by_inchikey", boom)
    path = tmp_path / "draft.json"
    path.write_text(
        json.dumps(
            {
                "kind": "fragment",
                "entries": [
                    {
                        "id": "hexyl_live",
                        "name": "Hexyl live",
                        "smiles": "*CCCCCC",
                        "category_id": "functional_group_fragments",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    report = draft.check_drafts(path)
    draft.attach_pubchem(report)
    assert report["rows"][0]["status"] == "pubchem_network"
    assert report["rows"][0]["pubchem"]["outcome"] == "network"
