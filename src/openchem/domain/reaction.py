"""A reaction table: the rows a person typed, as a project document.

`FormulationModel`'s rules, for its reasons. **Only what was typed is kept**;
molar masses, moles, limiting reagent, yields and metrics are worked out again
by `domain/reaction_math.py`, so a correction there reaches saved tables. And a
structure is a SMILES **copy** taken when the row was made, never a molecule
uuid: editing or deleting the drawing leaves the saved table as it was.

The equation is whatever the person wrote. Nothing here predicts a product,
balances a coefficient or proposes a route.
"""

from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field, fields

#: Row roles. Plain strings, so a table written by a newer build with another
#: role still opens; the arithmetic is what declines it.
#: Consumed by the equation, and may be marked as the basis.
REACTANT = "reactant"
#: Consumed by the equation.
REAGENT = "reagent"
#: A catalyst, or anything else charged but not written in the equation.
CATALYST = "catalyst"
#: In neither the equation nor the limiting reagent.
SOLVENT = "solvent"
#: What the equation makes.
PRODUCT = "product"

#: Consumed by the equation: these can be the limiting reagent.
CONSUMED = (REACTANT, REAGENT)
#: Every role the arithmetic knows.
ROLES = (REACTANT, REAGENT, CATALYST, SOLVENT, PRODUCT)


@dataclass(frozen=True)
class ReactionRow:
    """One line of the table. `None` means not stated, never zero."""

    role: str
    smiles: str = ""
    name: str = ""
    coefficient: float = 1.0
    #: A stated quantity in `unit` (mass, amount or volume) ...
    amount: float | None = None
    unit: str = "g"
    #: ... or a molar ratio to the basis row. Not both.
    equivalents: float | None = None
    #: Weight percent. Not applied to a solution, whose concentration already
    #: says how much solute there is.
    purity: float | None = None
    #: g/mL, of what is measured: the neat liquid, or the SOLUTION when
    #: `concentration` is given.
    density: float | None = None
    #: mol/L of this row, when it is added as a solution.
    concentration: float | None = None
    #: Solvent rows: mol/L the basis should end up at.
    target_concentration: float | None = None
    #: g/mol, for a row with no structure.
    molar_mass: float | None = None
    #: Product rows: what was isolated.
    actual_mass: float | None = None
    actual_mass_unit: str = "g"
    #: Product rows: counted by atom economy and the E-factor.
    desired: bool = False
    #: The reactant that equivalents are measured against.
    is_basis: bool = False

    @classmethod
    def from_dict(cls, data: dict) -> ReactionRow:
        known = {f.name for f in fields(cls)}
        return cls(**{"role": "", **{key: value for key, value in data.items() if key in known}})


@dataclass(frozen=True)
class ReactionModel:
    """A reaction table as a project document."""

    uuid: str = field(default_factory=lambda: str(uuid.uuid4()))
    display_name: str = "Untitled reaction"
    rows: tuple[ReactionRow, ...] = ()
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "uuid": self.uuid,
            "display_name": self.display_name,
            "rows": [asdict(row) for row in self.rows],
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ReactionModel:
        return cls(
            uuid=data.get("uuid") or str(uuid.uuid4()),
            display_name=data.get("display_name", "Untitled reaction"),
            rows=tuple(ReactionRow.from_dict(row) for row in data.get("rows", [])),
            notes=data.get("notes", ""),
        )
