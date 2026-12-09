"""Stein-Brown SMARTS -- the paper names groups; this is the reading of those names."""

from __future__ import annotations

import pytest
from rdkit import Chem

from openchem.chem import joback as J
from openchem.chem import stein_brown as SB

BENZENE = "c1ccccc1"
PDCB = "Clc1ccc(Cl)cc1"
N_METHYLPIPERIDINE = "CN1CCCCC1"
DMSO = "CS(C)=O"
RDX = "O=[N+]([O-])N1CN(CN(C1)[N+](=O)[O-])[N+](=O)[O-]"


def _fragment(smiles: str) -> SB.Fragmentation:
    mol = Chem.MolFromSmiles(smiles)
    assert mol is not None, smiles
    return SB.fragment(mol)


def test_every_table_group_has_a_pattern():
    named = {gid for gid, _p, _w in SB._SPEC}
    assert named == set(SB.groups())


def test_no_pattern_claims_an_atom_outside_its_own_group():
    for group_id, patt, _why in SB._patterns():
        assert patt.GetNumAtoms() == SB.GROUP_ATOM_COUNT.get(group_id, 1), group_id


def test_benzene_is_six_aromatic_ch():
    f = _fragment(BENZENE)
    assert f.applicable
    assert f.counts == {"aaCH": 6}


def test_pdcb_uses_aromatic_chlorine_not_aliphatic():
    f = _fragment(PDCB)
    assert f.applicable
    assert f.counts == {"aaCH": 4, "aaC-": 2, "phi-Cl": 2}


def test_n_methylpiperidine_uses_ring_tertiary_nitrogen():
    f = _fragment(N_METHYLPIPERIDINE)
    assert f.applicable
    assert f.counts == {">Nr-": 1, "-CH3": 1, ">CrH2": 5}


def test_joback_still_refuses_n_methylpiperidine():
    mol = Chem.MolFromSmiles(N_METHYLPIPERIDINE)
    jf = J.fragment(mol)
    assert not jf.applicable
    assert jf.refusal is J.JobackRefusal.UNCOVERED_ATOM


def test_dmso_is_sulfoxide_not_thioether():
    f = _fragment(DMSO)
    assert f.applicable
    assert f.counts == {"-CH3": 2, ">SO": 1}


def test_joback_still_refuses_dmso():
    mol = Chem.MolFromSmiles(DMSO)
    jf = J.fragment(mol)
    assert not jf.applicable


def test_rdx_is_ring_tertiary_nitrogen_plus_nitro():
    f = _fragment(RDX)
    assert f.applicable
    assert f.counts == {">Nr-": 3, "-NO2": 3, ">CrH2": 3}


def test_hmx_is_the_same_groups_as_rdx_with_one_more_of_each():
    f = _fragment("O=[N+]([O-])N1CN(CN(CN(C1)[N+](=O)[O-])[N+](=O)[O-])[N+](=O)[O-]")
    assert f.applicable
    assert f.counts == {">Nr-": 4, "-NO2": 4, ">CrH2": 4}


@pytest.mark.parametrize(
    "smiles, counts",
    [
        ("CO", {"-CH3": 1, "1-OH": 1}),
        ("CC(C)O", {"-CH3": 2, ">CH-": 1, "2-OH": 1}),
        ("CC(C)(C)O", {"-CH3": 3, ">C<": 1, "3-OH": 1}),
        ("Oc1ccccc1", {"phi-OH": 1, "aaC-": 1, "aaCH": 5}),
        ("Nc1ccccc1", {"phi-NH2": 1, "aaC-": 1, "aaCH": 5}),
        ("N#Cc1ccccc1", {"phi-CN": 1, "aaC-": 1, "aaCH": 5}),
        ("c1ccncc1", {"aaCH": 5, "aaN": 1}),
        ("C1CCNCC1", {">CrH2": 5, ">NrH": 1}),
        ("CC(=O)C", {">CO": 1, "-CH3": 2}),
        ("O=C1CCCCC1", {">CrO": 1, ">CrH2": 5}),
        ("CC(=O)O", {"-C(O)OH": 1, "-CH3": 1}),
        ("c1ccc2ccccc2c1", {"aaCH": 8, "aaaC": 2}),
        ("CS(C)(=O)=O", {"-CH3": 2, ">SO2": 1}),
        ("CCl", {"-CH3": 1, "1-Cl": 1}),
    ],
)
def test_common_decompositions(smiles, counts):
    f = _fragment(smiles)
    assert f.applicable, f"{smiles}: {f.refusal} {f.detail}"
    assert f.counts == counts


def test_corrected_boiling_point_of_benzene_from_smiles():
    f = _fragment(BENZENE)
    assert SB.uncorrected_boiling_point(f) == pytest.approx(369.38)
    assert SB.boiling_point(f) == pytest.approx(375.41, abs=0.01)


def test_a_salt_is_refused():
    f = _fragment("[Na+].[Cl-]")
    assert f.refusal is SB.SteinBrownRefusal.NOT_A_PURE_COMPONENT or (
        f.refusal is SB.SteinBrownRefusal.CHARGED
    )


def test_a_charged_ion_is_refused():
    f = _fragment("C[N+](C)(C)C")
    assert f.refusal is SB.SteinBrownRefusal.CHARGED


def test_compute_names_the_method_and_not_joback():
    result = SB.compute_stein_brown(Chem.MolFromSmiles(N_METHYLPIPERIDINE), "u", {})
    assert result.report_id == "stein_brown_tb"
    assert "Joback" not in result.name
    assert result.facts
    assert result.provenance.method == "stein_brown_1994"
