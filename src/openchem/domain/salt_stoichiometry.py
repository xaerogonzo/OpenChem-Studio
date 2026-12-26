"""Charge-neutral integer compositions for ions.

No chemistry toolkit. Identity is opaque: the solver uses charges only.
Drawn multiplicities are a later layer's problem.

    n_C = |z-| / gcd(|z+|, |z-|)
    n_A = |z+| / gcd(|z+|, |z-|)

``balance_two`` is the only binary path. ``balance_many`` enumerates primitive
all-species vectors for three or more identities (bounded; not ranked).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import reduce
from math import gcd

#: Uncharged molecular acid or base in Mode A (B or HA), not a drawn ion.
KIND_MOLECULAR_NEUTRAL = "molecular_neutral"
#: A supplied ion. Mixed with a molecular neutral this is a missing proton source, not a salt.
KIND_ION = "ion"
#: Metal hydroxide. Workflow 3 neutralization; compose_mode_a still refuses it.
KIND_METAL_HYDROXIDE = "metal_hydroxide"

#: Neutralization water on the product side of workflow 3. Not a hydrate field.
WATER_COUNTS: tuple[tuple[str, int], ...] = (("H", 2), ("O", 1))


@dataclass(frozen=True)
class ModeASpecies:
    identity: str
    charge: int
    kind: str
    element_counts: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class ModeAComposition:
    cation_count: int
    anion_count: int
    charge_valid: bool
    water_count: int = 0


@dataclass(frozen=True)
class ModeARefusal:
    code: str
    reason: str


def compose_mode_a(
    base: ModeASpecies,
    acid: ModeASpecies,
    cation: ModeASpecies,
    anion: ModeASpecies,
) -> ModeAComposition | ModeARefusal:
    if base.kind == KIND_METAL_HYDROXIDE or acid.kind == KIND_METAL_HYDROXIDE:
        return ModeARefusal(
            code="hydroxide_neutralization",
            reason=(
                "Metal-hydroxide neutralization is not two-neutral proton "
                "transfer; call compose_hydroxide_neutralization."
            ),
        )
    kinds = {base.kind, acid.kind}
    if KIND_MOLECULAR_NEUTRAL in kinds and KIND_ION in kinds:
        return ModeARefusal(
            code="missing_proton_source",
            reason=(
                "A molecular neutral plus a supplied ion does not provide "
                "the protons for the product ions."
            ),
        )
    if base.kind != KIND_MOLECULAR_NEUTRAL or acid.kind != KIND_MOLECULAR_NEUTRAL:
        return ModeARefusal(
            code="unsupported_parents",
            reason="Mode A workflow 1 needs two molecular neutrals.",
        )
    if base.charge != 0 or acid.charge != 0:
        return ModeARefusal(
            code="unsupported_parents",
            reason="Mode A workflow 1 parents must be uncharged.",
        )
    balanced = balance_two(
        ChargedSpecies(cation.identity, cation.charge),
        ChargedSpecies(anion.identity, anion.charge),
    )
    if isinstance(balanced, BalanceRefusal):
        return ModeARefusal(code=balanced.code, reason=balanced.reason)
    left = [
        (dict(base.element_counts), balanced.cation_count),
        (dict(acid.element_counts), balanced.anion_count),
    ]
    right = [
        (dict(cation.element_counts), balanced.cation_count),
        (dict(anion.element_counts), balanced.anion_count),
    ]
    if not formula_unit_conserved(left, right):
        return ModeARefusal(
            code="conservation_failed",
            reason=(
                "Element counts of the parents at the balanced multiplicities "
                "do not match the product ions."
            ),
        )
    return ModeAComposition(
        cation_count=balanced.cation_count,
        anion_count=balanced.anion_count,
        charge_valid=True,
    )


def _count(species: ModeASpecies, element: str) -> int:
    return dict(species.element_counts).get(element, 0)


def _metal_in_hydroxide(hydroxide: ModeASpecies) -> str | ModeARefusal:
    metals = [
        (el, n)
        for el, n in hydroxide.element_counts
        if el not in {"H", "O"}
    ]
    if len(metals) != 1 or metals[0][1] != 1:
        return ModeARefusal(
            code="metal_identity_mismatch",
            reason="A metal hydroxide must contain exactly one metal atom.",
        )
    return metals[0][0]


def compose_hydroxide_neutralization(
    hydroxide: ModeASpecies,
    acid: ModeASpecies,
    metal_ion: ModeASpecies,
    conjugate_anion: ModeASpecies,
) -> ModeAComposition | ModeARefusal:
    """M(OH)n + n_acid HA → M^{n+} + n_A A^{z-} + n H2O, then balance_two.

    Water is WATER_COUNTS on the product side, not a hydrate field.
    """
    if (
        hydroxide.kind != KIND_METAL_HYDROXIDE
        or hydroxide.charge != 0
        or acid.kind != KIND_MOLECULAR_NEUTRAL
        or acid.charge != 0
        or metal_ion.kind != KIND_ION
        or metal_ion.charge <= 0
        or conjugate_anion.kind != KIND_ION
        or conjugate_anion.charge >= 0
    ):
        return ModeARefusal(
            code="unsupported_parents",
            reason=(
                "Hydroxide neutralization needs an uncharged metal hydroxide, "
                "an uncharged molecular acid, a metal cation, and an anion."
            ),
        )
    n = _count(hydroxide, "O")
    if n < 1:
        return ModeARefusal(
            code="hydroxide_count",
            reason="A metal hydroxide needs at least one oxygen as an OH group.",
        )
    metal = _metal_in_hydroxide(hydroxide)
    if isinstance(metal, ModeARefusal):
        return metal
    cation_metals = [
        (el, count)
        for el, count in metal_ion.element_counts
        if el not in {"H", "O"}
    ]
    if cation_metals != [(metal, 1)] or _count(metal_ion, "O") or _count(metal_ion, "H"):
        return ModeARefusal(
            code="metal_identity_mismatch",
            reason="The spectator cation must be that metal atom alone.",
        )
    if metal_ion.charge != n:
        return ModeARefusal(
            code="metal_charge_mismatch",
            reason="The metal cation charge must equal the hydroxide count.",
        )
    delta_h = _count(acid, "H") - _count(conjugate_anion, "H")
    if delta_h <= 0:
        return ModeARefusal(
            code="no_removable_hydrogen",
            reason="The acid must donate hydrogen relative to the conjugate anion.",
        )
    if n % delta_h:
        return ModeARefusal(
            code="nonintegral_acid_multiplicity",
            reason="Hydroxide count is not an integer number of acid proton steps.",
        )
    n_acid = n // delta_h
    balanced = balance_two(
        ChargedSpecies(metal_ion.identity, metal_ion.charge),
        ChargedSpecies(conjugate_anion.identity, conjugate_anion.charge),
    )
    if isinstance(balanced, BalanceRefusal):
        return ModeARefusal(code=balanced.code, reason=balanced.reason)
    left = [
        (dict(hydroxide.element_counts), 1),
        (dict(acid.element_counts), n_acid),
    ]
    right = [
        (dict(metal_ion.element_counts), balanced.cation_count),
        (dict(conjugate_anion.element_counts), balanced.anion_count),
        (dict(WATER_COUNTS), n),
    ]
    if not formula_unit_conserved(left, right):
        return ModeARefusal(
            code="conservation_failed",
            reason=(
                "Element counts of the hydroxide and acid do not match the "
                "product ions plus neutralization water."
            ),
        )
    return ModeAComposition(
        cation_count=balanced.cation_count,
        anion_count=balanced.anion_count,
        charge_valid=True,
        water_count=n,
    )


def compose_supplied_ions(
    cation: ModeASpecies,
    anion: ModeASpecies,
) -> ModeAComposition | ModeARefusal:
    if cation.kind != KIND_ION or anion.kind != KIND_ION:
        return ModeARefusal(
            code="missing_proton_source",
            reason=(
                "A molecular neutral plus a supplied ion does not provide "
                "the protons for a transfer; supply both ions as given."
            ),
        )
    balanced = balance_two(
        ChargedSpecies(cation.identity, cation.charge),
        ChargedSpecies(anion.identity, anion.charge),
    )
    if isinstance(balanced, BalanceRefusal):
        return ModeARefusal(code=balanced.code, reason=balanced.reason)
    return ModeAComposition(
        cation_count=balanced.cation_count,
        anion_count=balanced.anion_count,
        charge_valid=True,
    )


@dataclass(frozen=True)
class ChargedSpecies:
    """One ion, as the stoichiometry layer is allowed to see it."""

    identity: str
    charge: int


@dataclass(frozen=True)
class TwoIonBalance:
    cation_count: int
    anion_count: int


@dataclass(frozen=True)
class BalanceRefusal:
    code: str
    reason: str


@dataclass(frozen=True)
class IonizationRefusal:
    code: str
    reason: str


#: Distinct ionic identities ``balance_many`` will search. Independent of Mode C.
MANY_ION_SPECIES_CAP = 8
#: Inclusive upper bound on each primitive count. Independent of Mode C.
MANY_ION_COUNT_CAP = 8
#: Hits returned after lexicographic truncation. Independent of MODE_C_LIMIT.
MANY_ION_RETURN_LIMIT = 50


@dataclass(frozen=True)
class ManyIonHit:
    """One primitive all-species count vector, identities sorted."""

    components: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class ManyIonBalance:
    hits: tuple[ManyIonHit, ...]
    generated: int
    returned: int
    omitted: int
    pairing_undetermined: bool


@dataclass(frozen=True)
class BalanceManyRefusal:
    code: str
    reason: str


def balance_many(
    species: Sequence[ChargedSpecies],
) -> ManyIonBalance | BalanceManyRefusal:
    """Enumerate primitive n with sum n_i z_i = 0, 1 <= n_i <= 8, gcd(n)=1.

    Requires at least three distinct identities. Empty bounded search is a
    successful result with zero hits, not a refusal.
    """
    if not species:
        return BalanceManyRefusal(
            code="empty",
            reason="balance_many needs at least three distinct ionic identities.",
        )
    seen: set[str] = set()
    for item in species:
        if item.identity in seen:
            return BalanceManyRefusal(
                code="duplicate_identity",
                reason=f"Duplicate identity {item.identity!r} is not grouped here.",
            )
        seen.add(item.identity)
        if item.charge == 0:
            return BalanceManyRefusal(
                code="zero_charge",
                reason=f"{item.identity!r} has charge 0; extras are not ions.",
            )
    if len(species) < 3:
        return BalanceManyRefusal(
            code="too_few_identities",
            reason="balance_many needs at least three distinct identities; use balance_two.",
        )
    if len(species) > MANY_ION_SPECIES_CAP:
        return BalanceManyRefusal(
            code="too_many_identities",
            reason=(
                f"At most {MANY_ION_SPECIES_CAP} distinct ionic identities "
                "are searched."
            ),
        )
    positives = [item for item in species if item.charge > 0]
    negatives = [item for item in species if item.charge < 0]
    if not negatives:
        return BalanceManyRefusal(
            code="all_positive",
            reason="All supplied charges are positive.",
        )
    if not positives:
        return BalanceManyRefusal(
            code="all_negative",
            reason="All supplied charges are negative.",
        )
    ordered = sorted(species, key=lambda item: item.identity)
    identities = [item.identity for item in ordered]
    charges = [item.charge for item in ordered]
    n = len(ordered)
    cap = MANY_ION_COUNT_CAP
    min_suffix = [0] * (n + 1)
    max_suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        z = charges[i]
        if z >= 0:
            min_suffix[i] = min_suffix[i + 1] + z
            max_suffix[i] = max_suffix[i + 1] + z * cap
        else:
            min_suffix[i] = min_suffix[i + 1] + z * cap
            max_suffix[i] = max_suffix[i + 1] + z
    hits: list[ManyIonHit] = []
    generated = 0
    counts = [0] * n

    def search(index: int, partial: int) -> None:
        nonlocal generated
        lo = partial + min_suffix[index]
        hi = partial + max_suffix[index]
        if hi < 0 or lo > 0:
            return
        if index == n:
            if partial == 0 and reduce(gcd, counts) == 1:
                generated += 1
                if len(hits) < MANY_ION_RETURN_LIMIT:
                    hits.append(
                        ManyIonHit(
                            tuple(
                                (identities[j], counts[j]) for j in range(n)
                            )
                        )
                    )
            return
        z = charges[index]
        for count in range(1, cap + 1):
            counts[index] = count
            search(index + 1, partial + count * z)

    search(0, 0)
    returned = len(hits)
    return ManyIonBalance(
        hits=tuple(hits),
        generated=generated,
        returned=returned,
        omitted=generated - returned,
        pairing_undetermined=len(positives) >= 2 and len(negatives) >= 2,
    )


def balance_two(
    cation: ChargedSpecies, anion: ChargedSpecies
) -> TwoIonBalance | BalanceRefusal:
    if cation.charge <= 0 or anion.charge >= 0:
        return BalanceRefusal(
            code="not_opposite_signs",
            reason=(
                "A binary salt needs one positive charge and one negative "
                f"charge; got {cation.charge:+d} and {anion.charge:+d}."
            ),
        )
    common = gcd(cation.charge, -anion.charge)
    return TwoIonBalance(
        cation_count=(-anion.charge) // common,
        anion_count=cation.charge // common,
    )


def formula_unit_conserved(
    left: Sequence[tuple[Mapping[str, int], int]],
    right: Sequence[tuple[Mapping[str, int], int]],
) -> bool:
    def _total(parts: Sequence[tuple[Mapping[str, int], int]]) -> dict[str, int]:
        out: dict[str, int] = {}
        for counts, n in parts:
            if n <= 0:
                return {"__invalid__": 1}
            for element, count in counts.items():
                out[element] = out.get(element, 0) + n * count
        return out

    return _total(left) == _total(right)


#: Pick among fully specified ionic structures. An empty list is a net-charge
#: request with no structure; several distinct graphs at one charge are not ranked.
def choose_ionization(candidates: Sequence[str]) -> str | IonizationRefusal:
    unique = list(dict.fromkeys(candidates))
    if not unique:
        return IonizationRefusal(
            code="net_charge_only",
            reason="A net charge is not an ionization state; name a structure.",
        )
    if len(unique) > 1:
        return IonizationRefusal(
            code="ambiguous_microspecies",
            reason="Several structures share this charge; v1 does not pick one.",
        )
    return unique[0]


#: Fully specified structures the caller named.
ORIGIN_USER = "user"
#: Sequential ladder species, in the ladder's own index order.
ORIGIN_LADDER = "ladder"

#: Unique compositions Mode C returns. Generated may be larger; omitted is the rest.
MODE_C_LIMIT = 50


@dataclass(frozen=True)
class ModeCCandidate:
    identity: str
    charge: int
    origin: str
    ladder_index: int | None = None


@dataclass(frozen=True)
class ModeCHit:
    cation_identity: str
    anion_identity: str
    cation_count: int
    anion_count: int
    charge_valid: bool


@dataclass(frozen=True)
class ModeCResult:
    hits: tuple[ModeCHit, ...]
    generated: int
    returned: int
    omitted: int
    notes: tuple[str, ...]


def _mode_c_order(candidate: ModeCCandidate) -> tuple[int, int, str]:
    if candidate.origin == ORIGIN_USER:
        rank = 0
    elif candidate.origin == ORIGIN_LADDER:
        rank = 1
    else:
        rank = 2
    index = candidate.ladder_index if candidate.ladder_index is not None else 0
    return (rank, index, candidate.identity)


def enumerate_mode_c(
    cations: Sequence[ModeCCandidate],
    anions: Sequence[ModeCCandidate],
    notes: Sequence[str] = (),
) -> ModeCResult:
    """Cartesian product of one cation list and one anion list, then ``balance_two``.

    Deduplicates identical species+ratio, keeps the first occurrence, and
    truncates to ``MODE_C_LIMIT``. pKa is not consulted.
    """
    ordered_cations = sorted(cations, key=_mode_c_order)
    ordered_anions = sorted(anions, key=_mode_c_order)
    unique: list[ModeCHit] = []
    seen: set[tuple[str, str, int, int]] = set()
    for cation in ordered_cations:
        for anion in ordered_anions:
            balanced = balance_two(
                ChargedSpecies(cation.identity, cation.charge),
                ChargedSpecies(anion.identity, anion.charge),
            )
            if isinstance(balanced, BalanceRefusal):
                continue
            key = (
                cation.identity,
                anion.identity,
                balanced.cation_count,
                balanced.anion_count,
            )
            if key in seen:
                continue
            seen.add(key)
            unique.append(
                ModeCHit(
                    cation_identity=cation.identity,
                    anion_identity=anion.identity,
                    cation_count=balanced.cation_count,
                    anion_count=balanced.anion_count,
                    charge_valid=True,
                )
            )
    generated = len(unique)
    hits = tuple(unique[:MODE_C_LIMIT])
    return ModeCResult(
        hits=hits,
        generated=generated,
        returned=len(hits),
        omitted=generated - len(hits),
        notes=tuple(notes),
    )
