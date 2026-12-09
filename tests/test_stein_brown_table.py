"""Stein and Brown Table 1, the Delta Tb column, guarded against its source.

The paper does not walk a molecule. What this file can check is the table
itself: 85 groups, the printed identities, and eq. 1/2 applied to a known
count (benzene is 6 x aaCH from the carbon block).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from openchem.chem import stein_brown as SB

DATA = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "openchem"
    / "chem"
    / "data"
    / "stein_brown_groups.json"
)
PAYLOAD = json.loads(DATA.read_text(encoding="utf-8"))
GROUPS = {g["id"]: g for g in PAYLOAD["groups"]}


def test_the_table_has_the_papers_85_groups():
    assert len(PAYLOAD["groups"]) == 85


def test_every_group_has_a_tb_increment():
    for gid, g in GROUPS.items():
        assert isinstance(g["tb"], float), gid


def test_every_group_keeps_the_symbol_the_paper_printed():
    for gid, g in GROUPS.items():
        assert g.get("printed"), gid
        assert g.get("block"), gid


def test_ring_tertiary_nitrogen_is_not_jobacks_nonring_row():
    """The hole Joback leaves. Stein-Brown's >Nr- is 32.77 K; Joback's
    non-ring >N- is 11.74 K (printed as a parenthetical on Stein's >N- row).
    Shipping 11.74 for a piperidine would be the invention the Joback module
    forbids."""
    assert GROUPS[">Nr-"]["tb"] == pytest.approx(32.77)
    assert GROUPS[">N-"]["tb"] == pytest.approx(25.78)
    assert GROUPS[">N-"]["joback_sic"] == pytest.approx(11.74)
    assert GROUPS[">Nr-"]["tb"] != GROUPS[">N-"]["joback_sic"]


def test_methyl_is_not_copied_from_joback():
    assert GROUPS["-CH3"]["tb"] == pytest.approx(21.98)
    assert GROUPS["-CH3"]["joback_sic"] == pytest.approx(23.58)


def test_eq1_on_benzene_is_six_aromatic_ch():
    raw = SB.TB_INTERCEPT + 6 * GROUPS["aaCH"]["tb"]
    assert raw == pytest.approx(369.38)


def test_eq2_below_700_on_benzene():
    """Eq. 2 for Tb <= 700 K, from the page-2 render: Tb - 94.84 + 0.5577 Tb
    - 0.0007705 Tb^2. No molecule is printed; this is the identity of those
    coefficients on the benzene group sum."""
    raw = 369.38
    corr = SB.correct_boiling_point(raw)
    expected = raw - 94.84 + 0.5577 * raw - 0.0007705 * raw * raw
    assert corr == pytest.approx(expected)
    assert corr == pytest.approx(375.41, abs=0.01)


def test_eq2_switches_at_700():
    low = SB.correct_boiling_point(700.0)
    high = SB.correct_boiling_point(700.0001)
    assert low == pytest.approx(700.0 - 94.84 + 0.5577 * 700.0 - 0.0007705 * 700.0 ** 2)
    assert high == pytest.approx(700.0001 + 282.7 - 0.5209 * 700.0001)
