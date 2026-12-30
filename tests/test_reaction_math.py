"""The arithmetic of a reaction table (`domain/reaction_math.py`).

The first fixture's numbers were worked out before the code was written and
recalculated with RDKit's average molar masses on 2026-12-30: salicylic acid
138.122, acetic anhydride 102.089, aspirin 180.159, acetic acid 60.052.
"""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from openchem.domain.reaction import (
    CATALYST,
    PRODUCT,
    REACTANT,
    REAGENT,
    SOLVENT,
    ReactionModel,
    ReactionRow,
)
from openchem.domain.reaction_math import (
    BALANCED,
    NOT_ASSESSED,
    UNBALANCED,
    RowProperties,
    evaluate,
)

SALICYLIC = RowProperties("C7H6O3", 138.122, {"C": 7, "H": 6, "O": 3}, 0)
ANHYDRIDE = RowProperties("C4H6O3", 102.089, {"C": 4, "H": 6, "O": 3}, 0)
ASPIRIN = RowProperties("C9H8O4", 180.159, {"C": 9, "H": 8, "O": 4}, 0)
ACETIC = RowProperties("C2H4O2", 60.052, {"C": 2, "H": 4, "O": 2}, 0)
TOLUENE = RowProperties("C7H8", 92.141, {"C": 7, "H": 8}, 0)


def salicylic(**changes):
    return replace(ReactionRow(REACTANT, "S", "salicylic acid", amount=2.00, unit="g", is_basis=True), **changes)


def anhydride(**changes):
    return replace(ReactionRow(REAGENT, "A", "acetic anhydride", amount=5.0, unit="mL", density=1.08), **changes)


def aspirin(**changes):
    return replace(ReactionRow(PRODUCT, "P", "aspirin", desired=True), **changes)


def acetic(**changes):
    return replace(ReactionRow(PRODUCT, "B", "acetic acid"), **changes)


def run(*pairs):
    rows = tuple(row for row, _ in pairs)
    return evaluate(ReactionModel(rows=rows), [properties for _, properties in pairs])


def full(**changes):
    return run(
        (changes.get("sa", salicylic()), SALICYLIC),
        (changes.get("ac", anhydride()), ANHYDRIDE),
        (changes.get("asp", aspirin()), ASPIRIN),
        (changes.get("aca", acetic()), ACETIC),
    )


# --- the fixture -----------------------------------------------------------------------------------------------


def test_the_aspirin_reaction():
    result = full()
    sa, ac, asp, aca = result.rows
    assert sa.moles == pytest.approx(0.01448, abs=5e-6)
    assert ac.moles == pytest.approx(0.05290, abs=5e-6)
    assert ac.mass == pytest.approx(5.40)
    assert ac.equivalents == pytest.approx(3.653, abs=5e-4)
    assert result.limiting == (0,)
    assert asp.theoretical_mass == pytest.approx(2.6087, abs=5e-5)
    assert aca.theoretical_moles == pytest.approx(sa.moles)
    assert result.balance.status == BALANCED
    assert result.atom_economy.value == pytest.approx(75.0, abs=1e-3)
    assert result.atom_economy.label == ""


def test_the_same_without_the_coproduct_is_warned_not_refused():
    result = run((salicylic(), SALICYLIC), (anhydride(), ANHYDRIDE), (aspirin(), ASPIRIN))
    assert result.balance.status == UNBALANCED
    assert result.balance.differences == {"C": -2, "H": -4, "O": -2}
    assert result.rows[2].theoretical_mass == pytest.approx(2.6087, abs=5e-5)
    assert result.atom_economy.value == pytest.approx(75.0, abs=1e-3)
    assert result.atom_economy.label == "as written; equation unbalanced"


def test_yield_and_both_e_factors_with_a_solvent():
    solvent = ReactionRow(SOLVENT, "T", "toluene", amount=10.0, unit="mL", density=0.87)
    result = run(
        (salicylic(), SALICYLIC),
        (anhydride(), ANHYDRIDE),
        (solvent, TOLUENE),
        (aspirin(actual_mass=2.10), ASPIRIN),
        (acetic(), ACETIC),
    )
    assert result.rows[3].yield_percent == pytest.approx(80.50, abs=0.01)
    assert result.e_factor_without_solvent.value == pytest.approx((7.40 - 2.10) / 2.10)
    assert result.e_factor_with_solvent.value == pytest.approx((16.10 - 2.10) / 2.10)


# --- amounts ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "amount, unit",
    [(2000.0, "mg"), (2.0 / 138.122, "mol"), (2000.0 / 138.122, "mmol")],
)
def test_the_basis_can_be_stated_in_other_units(amount, unit):
    result = full(sa=salicylic(amount=amount, unit=unit))
    assert result.rows[0].moles == pytest.approx(2.0 / 138.122)
    assert result.rows[0].mass == pytest.approx(2.0)


def test_purity_scales_a_weighed_mass_both_ways():
    assert full(sa=salicylic(purity=50.0)).rows[0].moles == pytest.approx(1.0 / 138.122)
    by_moles = full(sa=salicylic(amount=10.0, unit="mmol", purity=80.0)).rows[0]
    assert by_moles.mass == pytest.approx(0.010 * 138.122 / 0.8)


def test_no_purity_is_said_rather_than_assumed():
    assert "no purity correction" in full().rows[0].notes


def test_a_solution_is_concentration_times_volume_and_purity_is_not_applied_twice():
    row = ReactionRow(REAGENT, "A", "HCl", amount=25.0, unit="mL", concentration=2.0, purity=37.0)
    result = full(ac=row).rows[1]
    assert result.moles == pytest.approx(0.050)
    assert result.mass is None and "solution density" in result.reasons["mass"]


def test_equivalents_are_a_plain_molar_ratio_whatever_the_coefficient():
    row = anhydride(amount=None, equivalents=2.0, coefficient=2.0)
    result = full(ac=row)
    assert result.rows[1].moles == pytest.approx(2.0 * result.rows[0].moles)
    assert result.rows[1].volume == pytest.approx(result.rows[1].mass / 1.08 / 1000)


def test_equivalents_give_moles_even_without_a_density():
    result = full(ac=anhydride(amount=None, equivalents=1.5, density=None))
    assert result.rows[1].moles is not None
    assert result.rows[1].volume is None and "density" in result.reasons_for(1, "volume")
    assert result.limiting == (0,)


def test_equivalents_need_a_basis():
    result = full(sa=salicylic(is_basis=False), ac=anhydride(amount=None, equivalents=2.0))
    assert result.rows[1].moles is None and "basis" in result.rows[1].reasons["moles"]
    assert result.limiting == () and "acetic anhydride" in result.limiting_reason


@pytest.mark.parametrize(
    "changes",
    [{"sa": salicylic(is_basis=False), "ac": anhydride(is_basis=True, amount=None, equivalents=1.0)},
     {"ac": anhydride(is_basis=True)}],
    ids=["a reagent as basis", "two bases"],
)
def test_only_one_reactant_may_be_the_basis(changes):
    result = full(**changes)
    assert all(row.equivalents is None for row in result.rows)


def test_a_missing_density_stops_the_limiting_reagent_from_being_guessed():
    result = full(ac=anhydride(density=None))
    assert result.rows[1].moles is None
    assert result.limiting == ()
    assert "acetic anhydride" in result.limiting_reason and "density" in result.limiting_reason
    assert result.rows[2].theoretical_moles is None and result.rows[2].theoretical_mass is None


def test_a_coefficient_divides_the_moles_for_the_limiting_reagent():
    # 14.48 mmol at coefficient 1 against 20 mmol at coefficient 2 (extent 10).
    result = full(ac=anhydride(amount=20.0, unit="mmol", coefficient=2.0))
    assert result.limiting == (1,)
    assert result.rows[2].theoretical_moles == pytest.approx(0.010)


def test_tied_reagents_are_both_reported():
    result = full(ac=anhydride(amount=None, equivalents=1.0))
    assert result.limiting == (0, 1)


def test_catalyst_and_solvent_never_limit():
    catalyst = ReactionRow(CATALYST, "C", "acid", amount=0.001, unit="mmol")
    result = run((salicylic(), SALICYLIC), (anhydride(), ANHYDRIDE), (catalyst, ACETIC), (aspirin(), ASPIRIN))
    assert result.limiting == (0,)
    assert result.atom_economy.value == pytest.approx(75.0, abs=1e-3)


@pytest.mark.parametrize(
    "changes, word",
    [
        ({"amount": -1.0}, "amount"),
        ({"amount": 0.0}, "amount"),
        ({"amount": math.nan}, "amount"),
        ({"amount": math.inf}, "amount"),
        ({"purity": 120.0}, "purity"),
        ({"coefficient": 0.0}, "coefficient"),
        ({"unit": "cups"}, "unit"),
        ({"equivalents": 2.0}, "not both"),
    ],
)
def test_a_bad_value_leaves_the_row_unknown_and_says_why(changes, word):
    result = full(sa=salicylic(**changes))
    assert result.rows[0].moles is None
    assert word in result.rows[0].reasons["moles"]


# --- molar mass without a structure ----------------------------------------------------------------------------


def test_a_typed_molar_mass_is_used_and_marked():
    row = ReactionRow(REAGENT, "", "reagent X", amount=5.0, unit="g", molar_mass=100.0)
    result = run((salicylic(), SALICYLIC), (row, None), (aspirin(), ASPIRIN))
    assert result.rows[1].moles == pytest.approx(0.05)
    assert result.rows[1].molar_mass_typed and result.rows[1].formula == ""
    assert result.balance.status == NOT_ASSESSED
    assert result.atom_economy.label == "as written; balance not assessed"


def test_a_structure_that_cannot_be_read_does_not_fall_back_to_the_typed_mass():
    result = run(
        (salicylic(molar_mass=100.0), RowProperties(problem="Could not parse SMILES")),
        (aspirin(), ASPIRIN),
    )
    assert result.rows[0].molar_mass is None
    assert "Could not parse" in result.rows[0].reasons["moles"]


# --- balance, atom economy, E-factor ---------------------------------------------------------------------------


def test_charge_is_part_of_the_balance():
    left = RowProperties("H", 1.008, {"H": 1}, 1)
    right = RowProperties("H", 1.008, {"H": 1}, 0)
    result = run(
        (ReactionRow(REACTANT, "a", amount=1.0, unit="mol", is_basis=True), left),
        (ReactionRow(PRODUCT, "b"), right),
    )
    assert result.balance.status == UNBALANCED
    assert result.balance.differences == {"charge": -1}


def test_atom_economy_needs_a_desired_product():
    result = full(asp=aspirin(desired=False))
    assert result.atom_economy.value is None and "desired" in result.atom_economy.reason


def test_two_desired_products_are_summed():
    assert full(aca=acetic(desired=True)).atom_economy.value == pytest.approx(100.0, abs=1e-3)


def test_atom_economy_over_one_hundred_is_not_shown():
    result = run((salicylic(), SALICYLIC), (aspirin(), ASPIRIN))
    assert result.atom_economy.value is None and "reactant is missing" in result.atom_economy.reason


def test_a_solution_counts_its_solute_without_solvent_and_all_of_it_with():
    solution = anhydride(amount=20.0, unit="mL", density=1.05, concentration=2.0)
    result = full(ac=solution, asp=aspirin(actual_mass=2.0))
    solute = 0.040 * 102.089
    assert result.e_factor_without_solvent.value == pytest.approx((2.0 + solute - 2.0) / 2.0)
    assert result.e_factor_with_solvent.value == pytest.approx((2.0 + 21.0 - 2.0) / 2.0)


@pytest.mark.parametrize(
    "solvent",
    [
        ReactionRow(SOLVENT, "T", "toluene", amount=10.0, unit="mL"),
        ReactionRow(SOLVENT, "T", "toluene", target_concentration=0.5),
    ],
    ids=["no density", "made up to a volume"],
)
def test_an_unknown_solvent_mass_leaves_only_the_solvent_free_figure(solvent):
    result = run(
        (salicylic(), SALICYLIC), (anhydride(), ANHYDRIDE), (solvent, TOLUENE), (aspirin(actual_mass=2.1), ASPIRIN),
        (acetic(), ACETIC),
    )
    assert result.e_factor_with_solvent.value is None and "toluene" in result.e_factor_with_solvent.reason
    assert result.e_factor_without_solvent.value is not None


def test_a_target_concentration_gives_the_final_volume():
    solvent = ReactionRow(SOLVENT, "T", "toluene", target_concentration=0.5)
    result = run((salicylic(), SALICYLIC), (solvent, TOLUENE), (aspirin(), ASPIRIN))
    assert result.rows[1].final_volume == pytest.approx(result.rows[0].moles / 0.5)
    assert result.rows[1].volume is None


@pytest.mark.parametrize("actual, word", [(None, "actual mass"), (0.0, "zero"), (50.0, "exceeds")])
def test_an_e_factor_that_cannot_be_made_says_why(actual, word):
    result = full(asp=aspirin(actual_mass=actual))
    assert result.e_factor_without_solvent.value is None
    assert word in result.e_factor_without_solvent.reason


def test_percent_yield_is_purity_corrected():
    result = full(asp=aspirin(actual_mass=2.0, purity=90.0))
    assert result.rows[2].yield_percent == pytest.approx(100 * 1.8 / 2.6087, abs=0.01)


def test_no_actual_mass_is_no_yield_rather_than_zero():
    assert full().rows[2].yield_percent is None
