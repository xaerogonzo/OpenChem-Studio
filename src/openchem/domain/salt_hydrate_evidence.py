"""Listed-hydrate evidence: identities and integers only. No RDKit, no JSON."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

#: No catalog row for this ion pair. Not a claim that the hydrate is unknown.
VERDICT_MISSING = "missing"
#: Catalog has listed n; the analyzed drawing has no ordinary water.
VERDICT_LISTED_NOT_DRAWN = "listed_not_drawn"
#: Drawn ordinary water count is one of the listed n values.
VERDICT_DRAWN_MATCHES_LISTED = "drawn_matches_listed"
#: Drawn ordinary water count is positive and matches no listed n.
VERDICT_DRAWN_NOT_LISTED = "drawn_not_listed"


@dataclass(frozen=True)
class ListedHydrate:
    cation_identity: str
    anion_identity: str
    listed_n: int
    name: str
    source_key: str


@dataclass(frozen=True)
class HydrateAssessment:
    verdict: str
    listed_n: tuple[int, ...]
    names: tuple[str, ...]


def lookup_listed_hydrates(
    cation_identity: str,
    anion_identity: str,
    catalog: Sequence[ListedHydrate],
) -> tuple[ListedHydrate, ...]:
    hits = [
        row
        for row in catalog
        if row.cation_identity == cation_identity and row.anion_identity == anion_identity
    ]
    hits.sort(key=lambda row: (row.listed_n, row.name, row.source_key))
    return tuple(hits)


def assess_drawn_hydrate(
    drawn_water_count: int,
    listed: Sequence[ListedHydrate],
) -> HydrateAssessment:
    numbers = tuple(sorted({row.listed_n for row in listed}))
    names = tuple(dict.fromkeys(row.name for row in listed))
    if not listed:
        return HydrateAssessment(VERDICT_MISSING, numbers, names)
    if drawn_water_count == 0:
        return HydrateAssessment(VERDICT_LISTED_NOT_DRAWN, numbers, names)
    if drawn_water_count in numbers:
        return HydrateAssessment(VERDICT_DRAWN_MATCHES_LISTED, numbers, names)
    return HydrateAssessment(VERDICT_DRAWN_NOT_LISTED, numbers, names)
