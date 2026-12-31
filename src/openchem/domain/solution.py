"""A saved solution or dilution: what was typed, never the answer.

The answer is worked out again on opening, so a stored record cannot disagree
with the arithmetic. `smiles` is a copy taken when it was entered.
"""

from __future__ import annotations

import uuid as uuid_module
from dataclasses import asdict, dataclass, field, fields

#: A weighed solid made up to a volume.
MAKE = "solution"
#: A stock diluted.
DILUTE = "dilution"


@dataclass(frozen=True)
class SolutionModel:
    uuid: str = field(default_factory=lambda: str(uuid_module.uuid4()))
    display_name: str = "Untitled solution"
    #: `MAKE` or `DILUTE`.
    kind: str = MAKE
    solve_for: str = "mass"
    #: quantity -> the known number, in the unit `units` gives for it.
    values: dict = field(default_factory=dict)
    units: dict = field(default_factory=dict)
    smiles: str = ""
    #: g/mol as typed, only when there is no structure.
    molar_mass: float | None = None
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "SolutionModel":
        known = {f.name for f in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})
