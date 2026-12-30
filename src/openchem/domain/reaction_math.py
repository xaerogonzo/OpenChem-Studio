"""The arithmetic of a reaction table. No RDKit and no Qt.

`evaluate` takes the typed rows and what `chem/reaction_components.py` read
from each structure. Every quantity it cannot work out is `None` with a reason
in `reasons` under the same name: **nothing missing is ever taken as zero**,
and the limiting reagent is not named while any consumed row is unknown.

Atom economy is the masses of the desired products over the masses of
everything consumed, each times its coefficient, as the equation is written.
The E-factor is (mass charged - desired product isolated) / desired product
isolated: an estimate from the LISTED inputs, taking all else as waste, so it
knows nothing of work-up materials or recovered solvent.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from openchem.domain.reaction import CONSUMED, PRODUCT, REACTANT, ROLES, SOLVENT, ReactionModel, ReactionRow
from openchem.domain.units import AMOUNT, MASS, VOLUME

#: What a balance check can say.
BALANCED = "balanced"
#: The elements or the charge differ between the two sides.
UNBALANCED = "unbalanced"
#: A participant could not be read, so nothing is claimed.
NOT_ASSESSED = "not assessed"

#: Two extents this close are a tie: float noise, not experimental error.
_TIE = 1e-9
#: Coefficients may be fractions, so element totals are compared with slack.
_BALANCE_SLACK = 1e-9


@dataclass(frozen=True)
class RowProperties:
    """What a row's structure says, or in `problem` why it says nothing."""

    formula: str = ""
    molar_mass: float | None = None
    elements: Mapping[str, int] = field(default_factory=dict)
    charge: int = 0
    problem: str = ""


@dataclass
class RowResult:
    formula: str = ""
    molar_mass: float | None = None
    molar_mass_typed: bool = False
    moles: float | None = None
    equivalents: float | None = None
    #: g to weigh, impurity included; for a solution, the whole solution.
    mass: float | None = None
    #: g of the substance itself.
    solute_mass: float | None = None
    #: L to measure.
    volume: float | None = None
    #: L to make the mixture up TO (not a volume of solvent to add).
    final_volume: float | None = None
    theoretical_moles: float | None = None
    theoretical_mass: float | None = None
    yield_percent: float | None = None
    reasons: dict[str, str] = field(default_factory=dict)
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Balance:
    status: str
    #: products minus reactants, only the entries that differ.
    differences: Mapping[str, float] = field(default_factory=dict)
    reason: str = ""


@dataclass(frozen=True)
class Metric:
    value: float | None = None
    reason: str = ""
    #: A qualification that must be shown with the value.
    label: str = ""


@dataclass(frozen=True)
class ReactionResult:
    rows: tuple[RowResult, ...]
    #: Indices of the limiting rows; empty when `limiting_reason` says why.
    limiting: tuple[int, ...]
    limiting_reason: str
    balance: Balance
    atom_economy: Metric
    e_factor_with_solvent: Metric
    e_factor_without_solvent: Metric

    def reasons_for(self, index: int, quantity: str) -> str:
        return self.rows[index].reasons.get(quantity, "")


def evaluate(reaction: ReactionModel, properties: Sequence[RowProperties | None]) -> ReactionResult:
    """`properties[i]` belongs to `reaction.rows[i]`; `None` for no structure."""
    rows = reaction.rows
    if len(rows) != len(properties):
        raise ValueError("one set of properties per row is needed")
    results = [_identity(row, found) for row, found in zip(rows, properties)]
    problems = [_problem(row) for row in rows]

    basis = _basis_index(rows)
    basis_moles = None
    if basis is not None:
        _quantities(rows[basis], results[basis], problems[basis], None)
        basis_moles = results[basis].moles
    for index, row in enumerate(rows):
        if index != basis and row.role != PRODUCT:
            _quantities(row, results[index], problems[index], basis_moles)
    if basis_moles:
        for result in results:
            if result.moles is not None:
                result.equivalents = result.moles / basis_moles

    limiting, extent, limiting_reason = _limiting(rows, results, problems)
    for index, row in enumerate(rows):
        if row.role == PRODUCT:
            _product(row, results[index], problems[index], extent, limiting_reason)

    balance = _balance(rows, properties, problems)
    return ReactionResult(
        rows=tuple(results),
        limiting=limiting,
        limiting_reason=limiting_reason,
        balance=balance,
        atom_economy=_atom_economy(rows, results, problems, balance),
        e_factor_with_solvent=_e_factor(rows, results, problems, with_solvent=True),
        e_factor_without_solvent=_e_factor(rows, results, problems, with_solvent=False),
    )


def _label(rows: Sequence[ReactionRow], index: int) -> str:
    name = rows[index].name or rows[index].smiles
    return f"row {index + 1} ({name})" if name else f"row {index + 1}"


def _identity(row: ReactionRow, found: RowProperties | None) -> RowResult:
    result = RowResult()
    if found is not None:
        # A structure that could not be read does NOT fall back to a typed
        # mass: the two disagreeing silently is worse than an unknown.
        if found.problem:
            result.reasons["molar_mass"] = found.problem
        else:
            result.formula, result.molar_mass = found.formula, found.molar_mass
    elif row.molar_mass is not None and _positive(row.molar_mass):
        result.molar_mass, result.molar_mass_typed = row.molar_mass, True
    else:
        result.reasons["molar_mass"] = "no structure and no molar mass given"
    return result


def _positive(value: float) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(value) and value > 0


def _problem(row: ReactionRow) -> str:
    """Why nothing typed in this row can be used, or ""."""
    if row.role not in ROLES:
        return f"unknown role {row.role!r}"
    for name in ("coefficient", "amount", "equivalents", "purity", "density", "concentration",
                 "target_concentration"):
        value = getattr(row, name)
        if value is not None and not _positive(value):
            return f"{name.replace('_', ' ')} must be a number above zero"
    if row.coefficient is None:
        return "no coefficient given"
    if row.purity is not None and row.purity > 100:
        return "purity cannot be above 100 %"
    actual = row.actual_mass
    if actual is not None and not (actual == 0 or _positive(actual)):
        return "actual mass cannot be negative"
    if row.unit not in MASS and row.unit not in AMOUNT and row.unit not in VOLUME:
        return f"unknown unit {row.unit!r}"
    if row.actual_mass_unit not in MASS:
        return f"unknown mass unit {row.actual_mass_unit!r}"
    stated = [v for v in (row.amount, row.equivalents, row.target_concentration) if v is not None]
    if len(stated) > 1:
        return "give an amount, equivalents or a target concentration, not both of any two"
    if row.target_concentration is not None and row.role != SOLVENT:
        return "a target concentration belongs to a solvent row"
    return ""


def _basis_index(rows: Sequence[ReactionRow]) -> int | None:
    marked = [index for index, row in enumerate(rows) if row.is_basis]
    if len(marked) != 1:
        return None
    row = rows[marked[0]]
    return marked[0] if row.role == REACTANT and row.amount is not None else None


#: Shown wherever equivalents cannot be turned into moles.
_NO_BASIS = "equivalents need one reactant marked as the basis, with a known amount"


def _quantities(row: ReactionRow, out: RowResult, problem: str, basis_moles: float | None) -> None:
    """Moles, mass and volume of one input row."""
    if problem:
        for name in ("moles", "mass", "volume"):
            out.reasons[name] = problem
        return
    molar_mass = out.molar_mass
    no_molar_mass = out.reasons.get("molar_mass", "")
    purity = None if row.purity is None else row.purity / 100
    solution = row.concentration is not None

    if row.target_concentration is not None:
        if basis_moles is None:
            out.reasons["final_volume"] = _NO_BASIS
        else:
            out.final_volume = basis_moles / row.target_concentration
        out.reasons["mass"] = "made up to a volume, so the solvent's mass is not known"
        return

    moles = gross = volume = None
    if row.equivalents is not None:
        if basis_moles is None:
            out.reasons["moles"] = out.reasons["mass"] = out.reasons["volume"] = _NO_BASIS
            return
        moles = row.equivalents * basis_moles
    elif row.amount is None:
        for name in ("moles", "mass", "volume"):
            out.reasons[name] = "no amount or equivalents given"
        return
    elif row.unit in AMOUNT:
        moles = row.amount * AMOUNT[row.unit]
    elif row.unit in VOLUME:
        volume = row.amount * VOLUME[row.unit]
        if solution:
            moles = row.concentration * volume
        elif row.density is not None:
            gross = volume * 1000 * row.density
        else:
            out.reasons["moles"] = out.reasons["mass"] = "density not given"
    else:
        if solution:
            for name in ("moles", "mass", "volume"):
                out.reasons[name] = "a solution is measured by volume or by moles, not by mass"
            return
        gross = row.amount * MASS[row.unit]

    if solution:
        if volume is None:
            volume = moles / row.concentration
        if row.density is not None:
            gross = volume * 1000 * row.density
        else:
            out.reasons["mass"] = "solution density not given"
    else:
        if moles is None and gross is not None:
            if molar_mass:
                moles = gross * (purity or 1.0) / molar_mass
            else:
                out.reasons["moles"] = no_molar_mass
        elif moles is not None and gross is None:
            if molar_mass:
                gross = moles * molar_mass / (purity or 1.0)
            else:
                out.reasons["mass"] = no_molar_mass
        if volume is None:
            if row.density is None:
                out.reasons["volume"] = "density not given"
            elif gross is not None:
                volume = gross / row.density / 1000
            else:
                out.reasons["volume"] = out.reasons.get("mass", "")
        if purity is None and row.role in CONSUMED:
            out.notes += ("no purity correction",)

    out.moles, out.mass, out.volume = moles, gross, volume
    if moles is not None and molar_mass:
        out.solute_mass = moles * molar_mass
    else:
        out.reasons["solute_mass"] = out.reasons.get("moles") or no_molar_mass


def _limiting(rows, results, problems) -> tuple[tuple[int, ...], float | None, str]:
    consumed = [i for i, row in enumerate(rows) if row.role in CONSUMED]
    if not consumed:
        return (), None, "no reactant or reagent rows"
    for i in consumed:
        if problems[i] or results[i].moles is None:
            why = problems[i] or results[i].reasons.get("moles", "")
            return (), None, f"not determined: {_label(rows, i)}: {why}"
    extents = {i: results[i].moles / rows[i].coefficient for i in consumed}
    lowest = min(extents.values())
    return tuple(i for i in consumed if math.isclose(extents[i], lowest, rel_tol=_TIE)), lowest, ""


def _product(row, out: RowResult, problem: str, extent: float | None, limiting_reason: str) -> None:
    if problem:
        out.reasons["theoretical_moles"] = out.reasons["theoretical_mass"] = problem
        out.reasons["yield_percent"] = problem
        return
    if extent is None:
        out.reasons["theoretical_moles"] = out.reasons["theoretical_mass"] = limiting_reason
        out.reasons["yield_percent"] = limiting_reason
        return
    out.theoretical_moles = extent * row.coefficient
    if out.molar_mass:
        out.theoretical_mass = out.theoretical_moles * out.molar_mass
    else:
        out.reasons["theoretical_mass"] = out.reasons.get("molar_mass", "")
    if row.actual_mass is None:
        out.reasons["yield_percent"] = "no actual mass entered"
    elif not out.theoretical_mass:
        out.reasons["yield_percent"] = out.reasons["theoretical_mass"]
    else:
        out.yield_percent = 100 * _isolated(row) / out.theoretical_mass
        if row.purity is None:
            out.notes += ("no purity correction",)


def _isolated(row: ReactionRow) -> float:
    """Grams of the product itself in what was isolated."""
    return row.actual_mass * MASS[row.actual_mass_unit] * (1.0 if row.purity is None else row.purity / 100)


def _balance(rows, properties, problems) -> Balance:
    sides = {i: (1 if row.role == PRODUCT else -1) for i, row in enumerate(rows)
             if row.role in CONSUMED or row.role == PRODUCT}
    if PRODUCT not in [rows[i].role for i in sides] or -1 not in sides.values():
        return Balance(NOT_ASSESSED, reason="the equation needs a reactant and a product")
    totals: dict[str, float] = {}
    for i, sign in sides.items():
        found = properties[i]
        if problems[i] or found is None or found.problem:
            return Balance(NOT_ASSESSED, reason=f"{_label(rows, i)} has no readable structure or coefficient")
        for element, count in found.elements.items():
            totals[element] = totals.get(element, 0.0) + sign * rows[i].coefficient * count
        totals["charge"] = totals.get("charge", 0.0) + sign * rows[i].coefficient * found.charge
    off = {key: value for key, value in totals.items() if abs(value) > _BALANCE_SLACK}
    return Balance(UNBALANCED, off) if off else Balance(BALANCED)


def _atom_economy(rows, results, problems, balance: Balance) -> Metric:
    desired = [i for i, row in enumerate(rows) if row.role == PRODUCT and row.desired]
    consumed = [i for i, row in enumerate(rows) if row.role in CONSUMED]
    if not desired:
        return Metric(reason="not assessed: no desired product selected")
    if not consumed:
        return Metric(reason="not assessed: no reactant or reagent rows")
    for i in desired + consumed:
        if problems[i] or not results[i].molar_mass:
            why = problems[i] or results[i].reasons.get("molar_mass", "")
            return Metric(reason=f"not assessed: {_label(rows, i)}: {why}")

    def total(indices):
        return sum(rows[i].coefficient * results[i].molar_mass for i in indices)

    value = 100 * total(desired) / total(consumed)
    if value > 100 * (1 + _TIE):
        return Metric(reason="the products outweigh what goes in, so a reactant is missing from the equation")
    label = {
        UNBALANCED: "as written; equation unbalanced",
        NOT_ASSESSED: "as written; balance not assessed",
    }.get(balance.status, "")
    return Metric(value=value, label=label)


def _e_factor(rows, results, problems, *, with_solvent: bool) -> Metric:
    desired = [i for i, row in enumerate(rows) if row.role == PRODUCT and row.desired]
    if not desired:
        return Metric(reason="not assessed: no desired product selected")
    product = 0.0
    for i in desired:
        if problems[i]:
            return Metric(reason=f"not assessed: {_label(rows, i)}: {problems[i]}")
        if rows[i].actual_mass is None:
            return Metric(reason=f"not assessed: {_label(rows, i)} has no actual mass")
        product += _isolated(rows[i])
    if product <= 0:
        return Metric(reason="undefined: the desired product mass is zero")

    charged = 0.0
    for i, row in enumerate(rows):
        if row.role == PRODUCT or (row.role == SOLVENT and not with_solvent):
            continue
        # A solution is solvent plus solute, so without solvent only the
        # solute counts. Anything else counts as weighed, impurities and all.
        solute_only = not with_solvent and row.concentration is not None
        mass = results[i].solute_mass if solute_only else results[i].mass
        if problems[i] or mass is None:
            why = problems[i] or results[i].reasons.get("solute_mass" if solute_only else "mass", "")
            return Metric(reason=f"not assessed: {_label(rows, i)}: {why}")
        charged += mass
    if charged < product:
        return Metric(reason="not assessed: the desired product mass exceeds the listed inputs, so one is missing")
    return Metric(value=(charged - product) / product, label="estimate from listed inputs")
