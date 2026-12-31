"""Making a solution and diluting a stock. No RDKit, no Qt; g, L, mol/L, g/mol.

`m = C x V x M` and `C1 x V1 = C2 x V2`. The quantity to solve for is named by
the caller; a value that cannot be used raises with the reason, and nothing is
assumed for a missing one.
"""

from __future__ import annotations

import math

#: The three quantities of a weighed solution that can be solved for.
MASS_QUANTITIES = ("mass", "concentration", "volume")
#: Stock concentration and volume, then final concentration and volume.
DILUTION_QUANTITIES = ("c1", "v1", "c2", "v2")

#: What each quantity is called in a refusal.
_NAMES = {
    "mass": "mass", "concentration": "concentration", "volume": "volume", "molar_mass": "molar mass",
    "c1": "stock concentration", "v1": "stock volume", "c2": "final concentration", "v2": "final volume",
}


def _known(values: dict, *wanted: str) -> list[float]:
    """The named values, each finite and above zero."""
    for name in wanted:
        value = values.get(name)
        if value is None:
            raise ValueError(f"the {_NAMES[name]} is needed")
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"the {_NAMES[name]} must be above zero")
    return [values[name] for name in wanted]


def _finite(value: float) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ValueError("the result is out of range")
    return value


def solve_solution(solve_for: str, values: dict) -> float:
    """Mass (g), concentration (mol/L) or volume (L) from the other two and `molar_mass`."""
    if solve_for not in MASS_QUANTITIES:
        raise ValueError(f"cannot solve for '{solve_for}'")
    molar_mass, *others = _known(values, "molar_mass", *(q for q in MASS_QUANTITIES if q != solve_for))
    if solve_for == "mass":
        concentration, volume = others
        return _finite(concentration * volume * molar_mass)
    mass, other = others
    return _finite(mass / (molar_mass * other))


def solve_dilution(solve_for: str, values: dict) -> float:
    """Any one of C1, V1, C2, V2 from the other three.

    Refused when the answer would not be a dilution: a final solution stronger
    than its stock cannot be made by adding solvent.
    """
    if solve_for not in DILUTION_QUANTITIES:
        raise ValueError(f"cannot solve for '{solve_for}'")
    _known(values, *(q for q in DILUTION_QUANTITIES if q != solve_for))
    c1, v1, c2, v2 = (values.get(q) for q in DILUTION_QUANTITIES)
    if solve_for == "c1":
        c1 = _finite(c2 * v2 / v1)
    elif solve_for == "v1":
        v1 = _finite(c2 * v2 / c1)
    elif solve_for == "c2":
        c2 = _finite(c1 * v1 / v2)
    else:
        v2 = _finite(c1 * v1 / c2)
    # Relative slack for float noise when nothing is being diluted.
    if c2 > c1 * (1 + 1e-9):
        raise ValueError("the final concentration would be above the stock's, so this is not a dilution")
    return {"c1": c1, "v1": v1, "c2": c2, "v2": v2}[solve_for]
