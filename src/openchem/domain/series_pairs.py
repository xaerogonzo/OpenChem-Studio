"""Matched pairs and a two-position grid over a decomposed series. Arithmetic only.

Knows no chemistry and no Qt: it is handed the rows of `chem/series_analysis.analyse` (one per member, the groups at
each position) and the values read for each member, and it counts. Three rules run through it:

- **A pair is a change at ONE independent position.** Members with identical groups are not a pair (they differ in
  something the groups do not show, such as stereochemistry), two changes are not a pair, and a change to a group that
  joins the core at several points is a different kind of change, listed apart, never split into several one-position
  changes.
- **Nothing is made up.** A member with no usable value stays in every count as a member without one; a mean over no
  values is blank, never zero; two molecules in one grid cell are both shown, never averaged.
- **The direction is fixed.** The two groups of a pair are ordered by their text, the change is `to - from`, and that
  is what every figure here means.

The pairs share members (one molecule can be in several), so the figures are descriptive. They are not a test.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from openchem.domain.series import DECOMPOSED, RGroupAssignment, SeriesRow

#: A number the table can use.
VALUE = "value"
#: Nothing stored for this molecule and property.
NOT_COMPUTED = "not_computed"
#: The molecule in the project was edited after it was added, so its stored numbers describe another structure.
STRUCTURE_CHANGED = "structure_changed"
#: The molecule is no longer in the project.
REMOVED = "removed"
#: The species the table was made from is not the one the molecule now gives (its component choice changed).
SPECIES_CHANGED = "species_changed"

#: How each unusable state reads.
STATE_LABELS = {
    NOT_COMPUTED: "not computed",
    STRUCTURE_CHANGED: "structure changed since it was added",
    REMOVED: "no longer in the project",
    SPECIES_CHANGED: "the component used has changed since it was added",
}

#: What a bare position is called in a grid label and a background. It is never a group's SMILES.
EMPTY_LABEL = "H"

#: A grid cell with no member.
CELL_EMPTY = "no_molecule"
#: A grid cell whose members have no usable value.
CELL_NO_VALUES = "no_values"
#: A grid cell whose members all have one.
CELL_VALUES = "values"
#: A grid cell where some do and some do not.
CELL_MIXED = "mixed"


@dataclass(frozen=True)
class PropertyColumn:
    """One property a series can be read by. `key` separates what must never be pooled (provider, id, units, input)."""

    key: str
    label: str
    units: str = ""


@dataclass(frozen=True)
class MemberReading:
    state: str
    value: float | None = None

    @property
    def usable(self) -> bool:
        return (
            self.state == VALUE
            and isinstance(self.value, (int, float))
            and not isinstance(self.value, bool)
            and math.isfinite(self.value)
        )


@dataclass(frozen=True)
class PairChange:
    """One pair of members, in the fixed direction (from the first group to the second)."""

    from_member: int
    to_member: int
    #: `to - from`, or None with the reason in `missing`.
    delta: float | None
    missing: str = ""


@dataclass(frozen=True)
class Transformation:
    """Every pair that changes the same group for the same other at the same position."""

    anchors: tuple[int, ...]
    from_group: RGroupAssignment
    to_group: RGroupAssignment
    pairs: tuple[PairChange, ...]

    @property
    def total(self) -> int:
        return len(self.pairs)

    @property
    def with_values(self) -> int:
        return sum(1 for p in self.pairs if p.delta is not None)

    @property
    def missing(self) -> int:
        return self.total - self.with_values

    @property
    def mean(self) -> float | None:
        deltas = [p.delta for p in self.pairs if p.delta is not None]
        return sum(deltas) / len(deltas) if deltas else None

    @property
    def lowest(self) -> float | None:
        deltas = [p.delta for p in self.pairs if p.delta is not None]
        return min(deltas) if deltas else None

    @property
    def highest(self) -> float | None:
        deltas = [p.delta for p in self.pairs if p.delta is not None]
        return max(deltas) if deltas else None


@dataclass(frozen=True)
class PairReport:
    #: One-position changes, ordered by position, then by the two groups.
    transformations: tuple[Transformation, ...]
    #: Changes to a group that joins the core at several points, listed apart and never counted as one-position pairs.
    linked_changes: tuple[Transformation, ...]
    #: Pairs of members whose groups are identical: left out, since nothing at any position separates them.
    same_groups: int
    #: Members that took part (decomposed ones).
    considered: int


def _groups(row: SeriesRow) -> dict[tuple[int, ...], RGroupAssignment]:
    return {a.anchors: a for a in row.assignments}


def identity(group: RGroupAssignment) -> str:
    """What distinguishes one group from another: its SMILES, or `EMPTY_LABEL` for a bare position."""
    return EMPTY_LABEL if group.empty else group.smiles


def _order(group: RGroupAssignment) -> tuple[bool, str]:
    """The fixed order of two groups: the bare position first, then by text. It decides the direction of a change."""
    return (not group.empty, identity(group))


def _delta(first: MemberReading, second: MemberReading) -> tuple[float | None, str]:
    for reading in (first, second):
        if not reading.usable:
            return None, STATE_LABELS.get(reading.state, "no usable value")
    return second.value - first.value, ""  # type: ignore[operator]


def matched_pairs(rows: Sequence[SeriesRow], readings: Mapping[int, MemberReading]) -> PairReport:
    """Every pair of decomposed members that differ at exactly one independent assignment."""
    decomposed = [row for row in rows if row.status == DECOMPOSED]
    found: dict[tuple, list[PairChange]] = {}
    shapes: dict[tuple, tuple[tuple[int, ...], RGroupAssignment, RGroupAssignment]] = {}
    same = 0
    for first_index, first in enumerate(decomposed):
        first_groups = _groups(first)
        for second in decomposed[first_index + 1:]:
            second_groups = _groups(second)
            if first_groups.keys() != second_groups.keys():
                continue
            differing = [k for k in first_groups if identity(first_groups[k]) != identity(second_groups[k])]
            if not differing:
                same += 1
                continue
            if len(differing) != 1:
                continue
            anchors = differing[0]
            a, b = first_groups[anchors], second_groups[anchors]
            # The same direction whatever order the members were listed in.
            if _order(b) < _order(a):
                a, b = b, a
                first_member, second_member = second.member_index, first.member_index
            else:
                first_member, second_member = first.member_index, second.member_index
            key = (len(anchors) > 1, anchors, _order(a), _order(b))
            delta, why = _delta(
                readings.get(first_member, MemberReading(NOT_COMPUTED)), readings.get(second_member, MemberReading(NOT_COMPUTED))
            )
            found.setdefault(key, []).append(PairChange(first_member, second_member, delta, why))
            shapes[key] = (anchors, a, b)
    ordered = sorted(found, key=lambda k: (k[1], k[2], k[3]))
    single = tuple(Transformation(*shapes[k], tuple(found[k])) for k in ordered if not k[0])
    linked = tuple(Transformation(*shapes[k], tuple(found[k])) for k in ordered if k[0])
    return PairReport(single, linked, same, len(decomposed))


# --- the grid -----------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class GridMember:
    member_index: int
    reading: MemberReading


@dataclass(frozen=True)
class GridCell:
    members: tuple[GridMember, ...] = ()

    @property
    def state(self) -> str:
        if not self.members:
            return CELL_EMPTY
        usable = [m for m in self.members if m.reading.usable]
        if not usable:
            return CELL_NO_VALUES
        return CELL_VALUES if len(usable) == len(self.members) else CELL_MIXED


@dataclass(frozen=True)
class Background:
    """What every position other than the two axes holds, as a hashable key."""

    key: tuple[tuple[tuple[int, ...], str], ...]
    count: int

    def text(self) -> str:
        if not self.key:
            return "(no other positions)"
        return ", ".join(f"R{'/'.join(str(n) for n in anchors)} = {label}" for anchors, label in self.key)


@dataclass(frozen=True)
class Grid:
    row_position: int
    column_position: int
    row_labels: tuple[str, ...]
    column_labels: tuple[str, ...]
    cells: Mapping[tuple[str, str], GridCell]
    #: Decomposed members the chosen axes cannot place (a group straddling an axis and another position), with why.
    not_representable: tuple[tuple[int, str], ...]
    #: Decomposed members with a different background, not shown.
    elsewhere: int

    def cell(self, row_label: str, column_label: str) -> GridCell:
        return self.cells.get((row_label, column_label), GridCell())


def _placement(row: SeriesRow, row_position: int, column_position: int) -> tuple[str, str, tuple] | str:
    """The axis labels and background key of a row, or the reason it cannot be placed."""
    axes = frozenset((row_position, column_position))
    background = []
    labels: dict[int, str] = {}
    for assignment in row.assignments:
        touched = axes.intersection(assignment.anchors)
        if not touched:
            background.append((assignment.anchors, identity(assignment)))
        elif set(assignment.anchors) <= axes:
            for anchor in assignment.anchors:
                labels[anchor] = identity(assignment)
        else:
            outside = sorted(set(assignment.anchors) - axes)
            return (
                f"a group joins the core at R{'/R'.join(str(a) for a in assignment.anchors)}, across an axis and "
                f"R{'/R'.join(str(a) for a in outside)}; choose all of its positions as axes, or none"
            )
    if len(labels) != len(axes):
        return "a chosen position is not a position of this member"
    return labels[row_position], labels[column_position], tuple(sorted(background))


def backgrounds(rows: Sequence[SeriesRow], row_position: int, column_position: int) -> tuple[Background, ...]:
    """Every combination the other positions take among placeable members, most common first."""
    counts: dict[tuple, int] = {}
    for row in rows:
        if row.status != DECOMPOSED:
            continue
        placed = _placement(row, row_position, column_position)
        if isinstance(placed, str):
            continue
        counts[placed[2]] = counts.get(placed[2], 0) + 1
    ordered = sorted(counts, key=lambda k: (-counts[k], k))
    return tuple(Background(k, counts[k]) for k in ordered)


def _label_order(labels: set[str]) -> tuple[str, ...]:
    return tuple(sorted(labels, key=lambda text: (text != EMPTY_LABEL, text)))


def build_grid(
    rows: Sequence[SeriesRow],
    readings: Mapping[int, MemberReading],
    row_position: int,
    column_position: int,
    background: Background | None = None,
) -> Grid:
    """The members whose other positions equal `background` (default: the most common), in a row-by-column grid."""
    if row_position == column_position:
        raise ValueError("Choose two different positions.")
    offered = backgrounds(rows, row_position, column_position)
    chosen = background.key if background is not None else (offered[0].key if offered else ())
    cells: dict[tuple[str, str], list[GridMember]] = {}
    row_labels: set[str] = set()
    column_labels: set[str] = set()
    stuck: list[tuple[int, str]] = []
    elsewhere = 0
    for row in rows:
        if row.status != DECOMPOSED:
            continue
        placed = _placement(row, row_position, column_position)
        if isinstance(placed, str):
            stuck.append((row.member_index, placed))
            continue
        row_label, column_label, key = placed
        if key != chosen:
            elsewhere += 1
            continue
        row_labels.add(row_label)
        column_labels.add(column_label)
        cells.setdefault((row_label, column_label), []).append(
            GridMember(row.member_index, readings.get(row.member_index, MemberReading(NOT_COMPUTED)))
        )
    return Grid(
        row_position, column_position, _label_order(row_labels), _label_order(column_labels),
        {k: GridCell(tuple(v)) for k, v in cells.items()}, tuple(stuck), elsewhere,
    )


def sdf_property_fields(columns: Sequence[PropertyColumn], readings: dict[int, dict[str, MemberReading]]) -> dict[int, dict[str, str]]:
    """Data items for a series SD file: for each member, label -> number, only where the number is usable.

    A member whose structure changed, whose molecule was removed or that was never calculated gets no field for
    that property, so a file never carries a number that no longer describes its record.
    """
    labels: dict[str, str] = {}
    for column in columns:
        label = " ".join(column.label.replace("<", "(").replace(">", ")").split())
        if label in labels.values():
            label = f"{label} [{column.key.split('|')[0]}]"
        labels[column.key] = label
    out: dict[int, dict[str, str]] = {}
    for index, found in readings.items():
        fields = {labels[key]: format(reading.value, ".10g") for key, reading in found.items() if key in labels and reading.usable}
        if fields:
            out[index] = fields
    return out
