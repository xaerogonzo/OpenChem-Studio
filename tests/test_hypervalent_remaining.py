"""The last five calculators the hypervalent survey left open, each held to an answer that does not come from the calculator.

`benchmarks/hypervalent/REFUSED_SURVEY.md` named them: `hbond_sites`, `locants`, `substructure_search`, `iupac_name` and
`lewis_sites`. The molecules are ClF3, BrF3, ClF5, BrF5 and IF7 (a centre with terminal fluorines only).

What each oracle is, and what it does NOT establish:

* `hbond_sites`: the module's stated definition (donors and acceptors are N, O, S and aromatic n/o/s) gives no site on a
  molecule without those elements, and RDKit's own `CalcNumHBD`/`CalcNumHBA` agree. Says nothing about whether fluorine
  on a hypervalent centre could accept a hydrogen bond in the world; the definition is a convention.
* `locants`: no atom is numbered. This verifies that no numbering is invented, not the wording of its explanation.
* `substructure_search`: counts worked out from the formula (n fluorines, one heavy centre, no F-F bond).
* `iupac_name`: PubChem answers recorded in `tests/fixtures/pubchem_held_hypervalent.json` (the test never touches the
  network). Each recorded answer is held to the molecular formula PubChem returned with it and to the IUPAC lambda-
  convention name worked out here from the bonding number. It verifies the lookup key and that the name is the right
  compound's; it does not verify the local naming engine, which cannot name these.
* `lewis_sites`: the lone-pair arithmetic against a hand VSEPR table, and the signs of its roles against ORCA's
  Hirshfeld charges (`benchmarks/hypervalent/held_charges_result.json`: central atom positive, every fluorine
  negative). Strength, which pair donates, and the size of a sigma hole are NOT verified; the report says so itself.
"""

from __future__ import annotations

import json
import urllib.parse
from pathlib import Path

import pytest
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

from openchem.chem import naming_providers
from openchem.chem.calculation_input import HYPERVALENT_VERIFIED_CALCULATORS
from openchem.chem.lewis import analyse, lone_pairs
from openchem.domain.lewis import LewisRole
from tests.test_hypervalent_calculators import _compute, _facts, rig  # noqa: F401  (rig is a fixture)
from tests.test_hypervalent_structural import MOLECULES, NAMES, _mol

ROOT = Path(__file__).resolve().parents[1]
PUBCHEM = json.loads((ROOT / "tests/fixtures/pubchem_held_hypervalent.json").read_text(encoding="utf-8"))
ORCA = json.loads((ROOT / "benchmarks/hypervalent/held_charges_result.json").read_text(encoding="utf-8"))["orca"]

VERIFIED_HERE = ("hbond_sites", "locants", "substructure_search", "iupac_name", "lewis_sites")
#: Valence electrons of the centre and of fluorine, typed here (periodic table group numbers).
OUTER = {"Cl": 7, "Br": 7, "I": 7, "F": 7}
#: Lone pairs on the centre by VSEPR: AX3E2 (T-shape) has two, AX5E (square pyramid) one, AX7 (pentagonal bipyramid) none.
CENTRE_LONE_PAIRS = {"ClF3": 2, "BrF3": 2, "ClF5": 1, "BrF5": 1, "IF7": 0}
#: The IUPAC lambda convention: multiplying prefix for the ligand count, and the element's "-ane" root.
PREFIX = {3: "tri", 5: "penta", 7: "hepta"}
ROOT_OF = {"Cl": "chlor", "Br": "brom", "I": "iod"}


def test_every_verified_calculator_is_on_the_allowlist():
    assert set(VERIFIED_HERE) <= HYPERVALENT_VERIFIED_CALCULATORS


# --- hbond_sites ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", NAMES)
def test_no_hydrogen_bond_site_without_n_o_or_s(rig, name):  # noqa: F811
    mol = _mol(rig, name)
    assert not {atom.GetSymbol() for atom in mol.GetAtoms()} & {"N", "O", "S"}
    facts = _facts(_compute(rig, "hbond_sites", mol))
    assert facts["Donors"] == ["0"] and facts["Acceptors"] == ["0"]
    assert (rdMolDescriptors.CalcNumHBD(mol), rdMolDescriptors.CalcNumHBA(mol)) == (0, 0)


# --- locants ----------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", NAMES)
def test_no_locant_is_invented(rig, name):  # noqa: F811
    result = _compute(rig, "locants", _mol(rig, name))
    assert result.values == {}
    assert result.provenance.parameters["coverage"] == 0.0
    assert result.provenance.parameters["summary"].startswith(f"No IUPAC numbering available")


# --- substructure_search ----------------------------------------------------------------------------------------------


def _matches(rig, mol, smarts):  # noqa: F811
    result = _compute_with(rig, "substructure_search", mol, {"smarts": smarts})
    return result.provenance.parameters["match_count"], {i for i, v in result.values.items() if v}


def _compute_with(rig, calculator_id, mol, params):  # noqa: F811
    registry = rig.descriptor_service._calculator_registry
    definition = registry.get(calculator_id)
    merged = {p.name: p.default for p in definition.parameters} | params
    return registry.compute(calculator_id, mol, "u", merged)


@pytest.mark.parametrize("name", NAMES)
def test_substructure_counts_follow_the_formula(rig, name):  # noqa: F811
    centre, _ligand, count = MOLECULES[name]
    mol = _mol(rig, name)
    centre_index = next(a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol() == centre)
    assert _matches(rig, mol, "[F]")[0] == count
    assert _matches(rig, mol, f"[{centre}]") == (1, {centre_index})
    assert _matches(rig, mol, f"[{centre}]([F])[F]")[0] >= 1
    assert _matches(rig, mol, "[F]~[F]")[0] == 0, "no fluorine is bonded to another fluorine"
    assert _matches(rig, mol, "[#6]")[0] == 0
    assert _matches(rig, mol, "")[0] == 0, "the default pattern is a carboxylic acid"


# --- iupac_name -------------------------------------------------------------------------------------------------------


def _rule_name(name: str) -> str:
    centre, ligand, count = MOLECULES[name]
    assert ligand == "F"
    return f"{PREFIX[count]}fluoro-lambda{count}-{ROOT_OF[centre]}ane"


@pytest.mark.parametrize("name", NAMES)
def test_the_recorded_pubchem_name_is_this_compounds_by_the_lambda_rule(name):
    record = PUBCHEM[name]
    centre, ligand, count = MOLECULES[name]
    assert record["iupac_name"] == _rule_name(name)
    assert record["formula"] == f"{ligand}{count}{centre}" or record["formula"] == f"{centre}{ligand}{count}"
    # the formula in Hill order: C and H first, otherwise alphabetical (Cl F3 -> ClF3, F7 I -> F7I)
    hill = sorted([(centre, 1), (ligand, count)], key=lambda item: item[0])
    assert record["formula"] == "".join(sym + (str(n) if n > 1 else "") for sym, n in hill)


@pytest.mark.parametrize("name", NAMES)
def test_the_name_lookup_sends_the_right_structure_and_reports_pubchems_answer(rig, monkeypatch, name):  # noqa: F811
    record = PUBCHEM[name]
    mol = _mol(rig, name)
    seen: list[str] = []

    def fake(path: str) -> dict:
        seen.append(path)
        return {"PropertyTable": {"Properties": [{"CID": record["cid"], "IUPACName": record["iupac_name"]}]}}

    monkeypatch.setattr(naming_providers, "_pubchem", fake)
    result = _compute_with(rig, "iupac_name", mol, {"use_pubchem": True})
    assert seen == [f"compound/smiles/{urllib.parse.quote(record['smiles_sent'], safe='')}/property/IUPACName/JSON"]
    lines = " | ".join(v for values in _facts(result).values() for v in values)
    assert f"{_rule_name(name)}  [PubChem, exact]" in lines
    # The local engine cannot name a held structure; it must say so and must not offer a contradicting name.
    assert "Nomenclature engine:" in lines


@pytest.mark.parametrize("name", NAMES)
def test_a_structure_that_cannot_be_looked_up_sends_nothing_when_pubchem_is_off(rig, monkeypatch, name):  # noqa: F811
    def forbidden(path: str) -> dict:
        raise AssertionError("PubChem was called although use_pubchem is False")

    monkeypatch.setattr(naming_providers, "_pubchem", forbidden)
    _compute_with(rig, "iupac_name", _mol(rig, name), {"use_pubchem": False})


# --- lewis_sites ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", NAMES)
def test_lone_pair_arithmetic_matches_vsepr_by_hand(rig, name):  # noqa: F811
    centre, _ligand, _count = MOLECULES[name]
    mol = _mol(rig, name)
    by_symbol = {a.GetIdx(): (a.GetSymbol(), lone_pairs(a)) for a in mol.GetAtoms()}
    for index, (symbol, pairs) in by_symbol.items():
        assert pairs == (CENTRE_LONE_PAIRS[name] if symbol == centre else 3), (index, symbol, pairs)
    # and the hand count agrees with electron counting: outer electrons less bonding electrons, halved
    assert CENTRE_LONE_PAIRS[name] == (OUTER[centre] - MOLECULES[name][2]) // 2


@pytest.mark.parametrize("name", NAMES)
def test_lewis_roles_agree_in_sign_with_orca_hirshfeld_charges(rig, name):  # noqa: F811
    centre = MOLECULES[name][0]
    mol = _mol(rig, name)
    analysis = analyse(mol, "u")
    assert not getattr(analysis, "refused", None)
    charges = ORCA[name]["hirshfeld"]
    assert len(charges) == mol.GetNumAtoms() and not ORCA[name]["problems"]
    roles = {site.atom_index: site for site in analysis.sites}
    for atom in mol.GetAtoms():
        site = roles.get(atom.GetIdx())
        assert site is not None, "every atom of these molecules is a donor or an acceptor by the module's own rules"
        if atom.GetSymbol() == "F":
            assert site.role is LewisRole.DONOR, "a terminal fluorine is a lone-pair donor and never an acceptor"
            assert charges[atom.GetIdx()] < 0
        else:
            assert atom.GetSymbol() == centre
            # the centre is the electrophilic atom: ORCA charge positive, and the module marks it an acceptor
            assert charges[atom.GetIdx()] > 0.3
            assert site.role in (LewisRole.ACCEPTOR, LewisRole.AMBIPHILIC)
            assert (site.role is LewisRole.AMBIPHILIC) == (CENTRE_LONE_PAIRS[name] > 0), (
                "the centre is a donor as well exactly when it has a lone pair"
            )
