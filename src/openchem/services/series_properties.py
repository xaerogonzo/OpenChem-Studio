"""The numbers a series can be read by: only those that still describe the molecule the series was made from.

A member is a snapshot. A stored value is used for it only when the molecule in the project still has the structure
and the species the snapshot recorded; a molecule that was edited or deleted since is reported as that, never given a
number from its new structure. Nothing is calculated here.

Only single, finished, finite numbers qualify (a boolean is not one). What must not be pooled is kept apart in the
column key: the same descriptor computed on the drawing and on a 3D conformer are two columns.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence

from openchem.domain.common import CacheState
from openchem.domain.descriptor import DescriptorValue
from openchem.domain.result_store import GEOMETRY
from openchem.domain.series import SeriesMember
from openchem.domain.series_pairs import (
    REMOVED,
    SPECIES_CHANGED,
    STRUCTURE_CHANGED,
    VALUE,
    MemberReading,
    PropertyColumn,
)


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def read_series_properties(
    members: Sequence[SeriesMember],
    *,
    find_molecule: Callable[[str], object | None],
    species_of: Callable[[object], tuple[str, str]],
    fresh_results: Callable[[object], Sequence[object]],
) -> tuple[tuple[PropertyColumn, ...], dict[int, dict[str, MemberReading]]]:
    """The properties on offer, and each member's reading of each.

    `species_of(molecule)` is the molecule's current (whole structure, species used) as the series records them;
    `fresh_results(molecule)` the stored results that still describe it.
    """
    columns: dict[str, PropertyColumn] = {}
    readings: dict[int, dict[str, MemberReading]] = {}
    unusable: dict[int, str] = {}
    for index, member in enumerate(members):
        molecule = find_molecule(member.molecule_uuid)
        if molecule is None:
            unusable[index] = REMOVED
            continue
        structure, species = species_of(molecule)
        if member.structure_smiles and structure != member.structure_smiles:
            unusable[index] = STRUCTURE_CHANGED
            continue
        if member.decomposition_smiles and species != member.decomposition_smiles:
            unusable[index] = SPECIES_CHANGED
            continue
        found: dict[str, MemberReading] = {}
        for stored in fresh_results(molecule):
            result = stored.result
            if not isinstance(result, DescriptorValue) or result.cache_state is not CacheState.COMPLETED:
                continue
            if result.error is not None or not _is_number(result.value):
                continue
            basis = stored.identity.calculation_input
            key = f"{result.provider}|{result.descriptor_id}|{result.units}|{basis}"
            label = result.name + (f" ({result.units})" if result.units else "") + (" on the 3D conformer" if basis == GEOMETRY else "")
            columns.setdefault(key, PropertyColumn(key, label, result.units))
            found[key] = MemberReading(VALUE, float(result.value))
        readings[index] = found
    # A member that cannot be read has every column marked with why, so the table never shows it as merely empty.
    for index, state in unusable.items():
        readings[index] = {key: MemberReading(state) for key in columns}
    ordered = tuple(sorted(columns.values(), key=lambda column: column.label))
    return ordered, readings
