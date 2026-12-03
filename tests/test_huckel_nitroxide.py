"""OS6: simple Hueckel on a nitroxide R2N-O. with Streitwieser's Table 3 parameters, and the radicals it still refuses.

The closed form of the two-centre case is the oracle: H = [[h_N, k], [k, h_O]] with h_N = 1.5, h_O = 1.0, k = 0.7, three electrons, so the lower orbital holds two and the upper one the
unpaired electron. The spin density of the singly occupied orbital is the square of its coefficients (the same quantity the textbook gives for allyl, 0.5 / 0 / 0.5, and for the benzyl CH2 carbon, 4/7).
The comparison with ORCA is `benchmarks/open_shell/huckel_nitroxide.py` (`benchmarks/open_shell/huckel_nitroxide_result.json`); a test here holds the committed verdict to the rule.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from rdkit import Chem

from openchem.chem import huckel
from openchem.chem.huckel import (
    compute_huckel_analysis,
    compute_pi_electron_density,
    nitroxide_groups,
    nitroxide_pair_only,
    open_shell_refusal,
    solve_huckel,
)

TEMPO = "CC1(C)CCCC(C)(C)N1[O]"
DIMETHYL = "CN(C)[O]"


def mol(smiles: str) -> Chem.Mol:
    return Chem.MolFromSmiles(smiles)


def two_centre_spin() -> tuple[float, float]:
    """(N, O) spin density from the 2x2 problem solved by hand: the eigenvector of the smaller root."""
    h_n, h_o, k = huckel.NITROXIDE_H_N, huckel.NITROXIDE_H_O, huckel.NITROXIDE_K_NO
    # E = (h_n + h_o)/2 -/+ sqrt(((h_n - h_o)/2)^2 + k^2); the SOMO is the lower-x (upper in energy) root
    centre, half = (h_n + h_o) / 2, math.sqrt(((h_n - h_o) / 2) ** 2 + k**2)
    x = centre - half
    # (h_n - x) c_n + k c_o = 0  ->  c_o / c_n = -(h_n - x) / k
    ratio = -(h_n - x) / k
    c_n2 = 1 / (1 + ratio**2)
    return c_n2, 1 - c_n2


def test_the_parameters_are_the_printed_table_3_values():
    assert (huckel.NITROXIDE_H_N, huckel.NITROXIDE_H_O, huckel.NITROXIDE_K_CN, huckel.NITROXIDE_K_NO) == (1.5, 1.0, 0.8, 0.7)


@pytest.mark.parametrize("smiles", [DIMETHYL, TEMPO, "CC(C)(C)N([O])C(C)(C)C"])
def test_a_dialkyl_nitroxide_is_the_two_centre_problem(smiles):
    result = solve_huckel(mol(smiles))
    n, o = two_centre_spin()
    (nitrogen, oxygen), = nitroxide_groups(mol(smiles))
    assert len(result.atom_indices) == 2
    assert result.occupations == [2, 1]
    assert result.spin_density[nitrogen] == pytest.approx(n)
    assert result.spin_density[oxygen] == pytest.approx(o)
    assert sum(result.spin_density.values()) == pytest.approx(1.0)
    assert sum(result.electron_density.values()) == pytest.approx(3.0)  # the nitrogen gives two electrons, the oxygen one


def test_the_oxygen_carries_more_of_the_unpaired_electron_than_the_nitrogen():
    result = solve_huckel(mol(DIMETHYL))
    (nitrogen, oxygen), = nitroxide_groups(mol(DIMETHYL))
    assert result.spin_density[oxygen] > result.spin_density[nitrogen]


@pytest.mark.parametrize("smiles", ["CC(C)(C)N([O])c1ccccc1", "[O]N(c1ccccc1)c1ccccc1", "CN([O])C=C", "CN([O])C(C)=O"])
def test_a_nitroxide_whose_nitrogen_is_conjugated_is_refused(smiles):
    """Measured against ORCA: diphenylnitroxide's oxygen was 0.214 off, simple Hueckel putting 0.387 of the unpaired electron on the rings against ORCA's 0.158."""
    assert nitroxide_groups(mol(smiles))
    assert not nitroxide_pair_only(mol(smiles))
    assert open_shell_refusal(mol(smiles))
    assert compute_huckel_analysis(mol(smiles), "u").provenance.parameters["refusal"] == "OPEN_SHELL"


def test_the_textbook_carbon_radicals_have_the_textbook_spin_density():
    allyl = solve_huckel(mol("C=C[CH2]")).spin_density
    assert sorted(allyl.values()) == pytest.approx([0.0, 0.5, 0.5], abs=1e-9)
    benzyl = solve_huckel(mol("[CH2]c1ccccc1")).spin_density
    assert benzyl[0] == pytest.approx(4 / 7)  # the CH2 carbon of benzyl, 0.571
    assert sum(benzyl.values()) == pytest.approx(1.0)


def test_a_closed_shell_molecule_has_no_spin_density():
    assert solve_huckel(mol("c1ccccc1")).spin_density is None
    assert solve_huckel(mol("C=CC=C")).spin_density is None


def test_the_detector_is_exact():
    assert nitroxide_groups(mol(DIMETHYL)) == [(1, 3)]
    assert nitroxide_groups(mol("CN(C)O")) == []  # the hydroxylamine, no unpaired electron
    assert nitroxide_groups(mol("[O][O]")) == []
    assert nitroxide_groups(mol("[N]=O")) == []
    assert nitroxide_groups(mol("C[N+](C)([O-])C")) == []  # an N-oxide, charged and closed-shell
    assert nitroxide_groups(mol("[O]c1ccccc1")) == []  # phenoxyl: oxygen on carbon


@pytest.mark.parametrize("smiles", ["[N]=O", "[O][O]", "[CH2]", "[O]c1ccccc1", "CN(C)[O].C[CH2]", "[O]N([O])C"])
def test_every_other_heteroatom_radical_and_a_nitroxide_beside_a_second_radical_is_still_refused(smiles):
    assert open_shell_refusal(mol(smiles))
    report = compute_huckel_analysis(mol(smiles), "u")
    assert report.provenance.parameters["refusal"] == "OPEN_SHELL"
    dataset = compute_pi_electron_density(mol(smiles), "u")
    assert dataset.provenance.parameters["refusal"] == "OPEN_SHELL"
    assert dataset.values == {}


def test_the_calculator_reports_the_spin_density_and_says_what_it_is():
    report = compute_huckel_analysis(mol(TEMPO), "u")
    text = " ".join(report.matched)
    assert "Spin density of the singly occupied orbital" in text
    assert "pi-only simple-Huckel figure, not a computed spin population" in text
    assert "heteroatoms, whose real alpha/beta parameters differ" not in text  # N and O here HAVE parameters
    dataset = compute_pi_electron_density(mol(TEMPO), "u")
    assert not dataset.error
    assert sum(dataset.values.values()) == pytest.approx(3.0)


def test_another_heteroatom_in_the_same_pi_system_keeps_the_caveat():
    smiles = "CC1(C)CC(=O)CC(C)(C)N1[O]"  # 4-oxo-TEMPO: its carbonyl oxygen is a pi centre with no parameter here (and no connection to the N-O pair)
    report = compute_huckel_analysis(mol(smiles), "u")
    text = " ".join(report.matched)
    assert "heteroatoms, whose real alpha/beta parameters differ" in text


def test_the_closed_shell_controls_do_not_move():
    assert solve_huckel(mol("c1ccccc1")).total_pi_energy == pytest.approx(8.0)
    assert solve_huckel(mol("CN(C)O")) is None  # the hydroxylamine has no pi system
    pyridine = solve_huckel(mol("c1ccncc1"))
    assert pyridine.total_pi_energy == pytest.approx(8.0)  # still the carbon-only matrix, with its stated caveat


BENCH = Path(__file__).resolve().parents[1] / "benchmarks" / "open_shell"


def test_arm_1_failed_and_arm_2_passed_their_preregistered_rules():
    """Arm 1 (dialkyl and aryl nitroxides) FAILED on diphenylnitroxide's oxygen; arm 2 (fresh dialkyl nitroxides, the narrowed scope) PASSED. Both files are the runner's own output."""
    arm1 = json.loads((BENCH / "huckel_nitroxide_arm1_result.json").read_text())
    arm2 = json.loads((BENCH / "huckel_nitroxide_arm2_result.json").read_text())
    assert arm1["verdict"]["verdict"] == "FAIL" and arm1["verdict"]["worst"] > 0.15
    assert arm2["verdict"]["verdict"] == "PASS" and arm2["verdict"]["answered"] >= 3
    for row in arm2["rows"]:
        assert row["answered"] and row["d_n"] <= 0.15 and row["d_o"] <= 0.15 and not row["orca"]["problems"]
    # the scope shipped is what arm 2 measured: every arm 2 molecule is pair-only, every arm 1 molecule that failed is not
    for row in arm2["rows"]:
        assert nitroxide_pair_only(Chem.MolFromSmiles(row["smiles"]))
    failing = [r for r in arm1["rows"] if max(r["d_n"], r["d_o"]) > 0.15]
    assert failing and all(not nitroxide_pair_only(Chem.MolFromSmiles(r["smiles"])) for r in failing)
