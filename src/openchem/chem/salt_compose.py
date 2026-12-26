"""Build a salt-composition preview from molecules. RDKit stays here.

The window never imports this module's toolkit; it is handed a ``SaltPreview``.
pKa is recorded as evidence and is never used to rank or to pick a ratio.
"""

from __future__ import annotations

from rdkit import Chem

from openchem.chem.salt_components import (
    IdentityRefusal,
    ModeBResult,
    SaltComponent,
    analyze_drawing,
    fragment_formal_charge,
    fragment_key,
    is_ordinary_water,
)
from openchem.chem.salt_hydrates import load_salt_hydrates
from openchem.chem.salt_ionization import select_by_net_charge, structures_at_net_charge
from openchem.chem.salt_mode_a import (
    MetalHydroxideParse,
    compose_from_hydroxide_mols,
    compose_from_ion_mols,
    compose_from_mols,
    parse_metal_hydroxide,
    species_from_mol,
)
from openchem.chem.salt_mode_c import enumerate_pair
from openchem.domain.salt_evidence import assess_pka_compatible
from openchem.domain.salt_hydrate_evidence import (
    VERDICT_DRAWN_MATCHES_LISTED,
    VERDICT_DRAWN_NOT_LISTED,
    VERDICT_LISTED_NOT_DRAWN,
    VERDICT_MISSING,
    assess_drawn_hydrate,
    lookup_listed_hydrates,
)
from openchem.domain.salt_preview import (
    MODE_ANALYZE,
    MODE_ENUMERATE,
    MODE_IONS,
    MODE_NEUTRALS,
    SaltPreview,
    make_preview,
)
from openchem.domain.salt_stoichiometry import (
    KIND_MOLECULAR_NEUTRAL,
    MANY_ION_COUNT_CAP,
    MANY_ION_RETURN_LIMIT,
    BalanceManyRefusal,
    IonizationRefusal,
    ManyIonBalance,
    ModeAComposition,
    ModeARefusal,
)


def _binary_pair(ions: tuple[SaltComponent, ...]) -> tuple[str, str] | None:
    cations = {c.identity for c in ions if c.charge > 0}
    anions = {c.identity for c in ions if c.charge < 0}
    if len(cations) == 1 and len(anions) == 1:
        return next(iter(cations)), next(iter(anions))
    return None


def _listed_hydrates_sentence(listed, *, ions_mode: bool) -> str:
    numbers = ", ".join(str(n) for n in sorted({row.listed_n for row in listed}))
    names = ", ".join(dict.fromkeys(row.name for row in listed))
    line = f"Listed hydrates: n = {numbers} ({names})"
    if ions_mode:
        return line + " (catalog reference; no combined hydrate drawing supplied)."
    return line + "."


def _hydrate_reason(verdict: str) -> str:
    if verdict == VERDICT_MISSING:
        return "this pair is not in the shipped catalog"
    if verdict == VERDICT_LISTED_NOT_DRAWN:
        return "listed n is catalog evidence; no ordinary water is drawn"
    if verdict == VERDICT_DRAWN_MATCHES_LISTED:
        return "drawn water count matches a listed n; not a crystal formula"
    if verdict == VERDICT_DRAWN_NOT_LISTED:
        return "drawn water count is not among the listed n values"
    return verdict


def _analyze_hydrate_lines(result: ModeBResult) -> list[str]:
    lines: list[str] = []
    if result.drawn_water_count:
        lines.append(
            f"Drawn water: {result.drawn_water_count} "
            "(count as drawn, not a crystal formula)."
        )
    extras = sum(c.drawn_count for c in result.extras if not is_ordinary_water(c))
    if extras:
        lines.append(
            f"{extras} unclassified extra occurrence(s) set aside; "
            "they are not a hydrate field."
        )
    pair = _binary_pair(result.ions)
    if pair is None:
        return lines
    listed = lookup_listed_hydrates(pair[0], pair[1], load_salt_hydrates())
    assessment = assess_drawn_hydrate(result.drawn_water_count, listed)
    if listed:
        lines.append(_listed_hydrates_sentence(listed, ions_mode=False))
    lines.append(
        f"Hydrate evidence: {assessment.verdict} — {_hydrate_reason(assessment.verdict)}."
    )
    return lines


def _ions_hydrate_lines(cation: Chem.Mol, anion: Chem.Mol) -> list[str]:
    cat_key = fragment_key(cation)
    an_key = fragment_key(anion)
    if isinstance(cat_key, IdentityRefusal) or isinstance(an_key, IdentityRefusal):
        return []
    listed = lookup_listed_hydrates(cat_key, an_key, load_salt_hydrates())
    if not listed:
        return []
    return [_listed_hydrates_sentence(listed, ions_mode=True)]


def _many_ion_lines(result: ModeBResult) -> list[str]:
    many = result.theoretical_many
    if many is None:
        return []
    if isinstance(many, BalanceManyRefusal):
        return [f"Many-ion search refused ({many.code}): {many.reason}"]
    if not isinstance(many, ManyIonBalance):
        return []
    if not many.hits:
        return [
            "No primitive all-species composition found within "
            f"1–{MANY_ION_COUNT_CAP} copies per identity."
        ]
    lines = ["Theoretical compositions (not a pairing, not a crystal):"]
    for hit in many.hits:
        lines.append(
            "  " + "; ".join(f"{identity} × {count}" for identity, count in hit.components)
        )
    if many.omitted:
        lines.append(
            f"Primitive compositions: generated {many.generated}; "
            f"returned {MANY_ION_RETURN_LIMIT}; omitted {many.omitted}."
        )
        lines.append("Displayed in deterministic lexicographic order; not ranked.")
    return lines


def _pka_line(*, already_charged: bool) -> str:
    claim = assess_pka_compatible(
        already_charged=already_charged,
        proposed_acid_step_id="",
        proposed_conjugate_acid_step_id="",
        acid=None,
        conjugate_acid=None,
    )
    if claim.delta is None:
        return f"pKa evidence: {claim.verdict} — {claim.reason}"
    return f"pKa evidence: {claim.verdict} (ΔpKa {claim.delta})"


def _refusal_preview(mode: str, code: str, reason: str) -> SaltPreview:
    return make_preview(mode, reason, (f"Refused ({code}).",), charge_valid=False)


def _from_identity(mode: str, refused: IdentityRefusal) -> SaltPreview:
    return _refusal_preview(mode, refused.code, refused.reason)


def _from_mode_a(
    mode: str,
    result: ModeAComposition | ModeARefusal | IdentityRefusal,
    *,
    already_charged: bool,
) -> SaltPreview:
    if isinstance(result, IdentityRefusal):
        return _from_identity(mode, result)
    if isinstance(result, ModeARefusal):
        return _refusal_preview(mode, result.code, result.reason)
    lines = [
        f"charge_valid: {result.charge_valid}",
        _pka_line(already_charged=already_charged),
    ]
    if result.water_count:
        lines.append(
            f"Neutralization water: {result.water_count} "
            "(product, not a hydrate field)."
        )
    return make_preview(
        mode,
        f"Formula unit {result.cation_count} : {result.anion_count} (cation : anion).",
        tuple(lines),
        charge_valid=result.charge_valid,
    )


def _from_mode_b(result: ModeBResult) -> SaltPreview:
    lines = [
        f"code: {result.code}",
        f"drawn total charge: {result.drawn_total_charge:+d}",
        f"charge_valid: {result.charge_valid}",
    ]
    if result.theoretical is not None:
        lines.append(
            "theoretical ratio (not a correction of the drawing): "
            f"{result.theoretical.cation_count} : {result.theoretical.anion_count}"
        )
    lines.extend(_many_ion_lines(result))
    lines.extend(_analyze_hydrate_lines(result))
    lines.append(_pka_line(already_charged=True))
    return make_preview(
        MODE_ANALYZE,
        result.reason,
        tuple(lines),
        charge_valid=result.charge_valid,
    )


def _ion_from_key(key: str) -> Chem.Mol | IdentityRefusal:
    mol = Chem.MolFromSmiles(key)
    if mol is None:
        return IdentityRefusal(
            code="unsanitizable",
            reason="The ionized structure could not be read back from its identity key.",
        )
    return mol


def _unique_ion(mol: Chem.Mol, target_charge: int) -> Chem.Mol | IonizationRefusal | IdentityRefusal:
    chosen = select_by_net_charge(mol, target_charge)
    if isinstance(chosen, (IonizationRefusal, IdentityRefusal)):
        return chosen
    return _ion_from_key(chosen)


def _states(mol: Chem.Mol, want_positive: bool) -> list[Chem.Mol]:
    """User ion if already the right sign, plus N/O/P/S states at ±1 and ±2."""
    mols: list[Chem.Mol] = []
    charge = fragment_formal_charge(mol)
    if (want_positive and charge > 0) or ((not want_positive) and charge < 0):
        mols.append(mol)
    for step in (1, 2):
        target = step if want_positive else -step
        for key in structures_at_net_charge(mol, target):
            built = _ion_from_key(key)
            if isinstance(built, IdentityRefusal):
                continue
            mols.append(built)
    return mols


def compose(mode: str, first: Chem.Mol | None, second: Chem.Mol | None) -> SaltPreview:
    """One preview for the four window modes. Never ranks by pKa."""
    if first is None:
        return make_preview(mode, "Pick a molecule in the project.")
    if mode == MODE_ANALYZE:
        return _from_mode_b(analyze_drawing(first))
    if second is None:
        return make_preview(mode, "A pair needs two molecules.")
    if mode == MODE_NEUTRALS:
        parsed_first = parse_metal_hydroxide(first)
        parsed_second = parse_metal_hydroxide(second)
        for parsed in (parsed_first, parsed_second):
            if isinstance(parsed, IdentityRefusal):
                return _from_identity(mode, parsed)
            if isinstance(parsed, ModeARefusal):
                return _refusal_preview(mode, parsed.code, parsed.reason)
        hyd_first = isinstance(parsed_first, MetalHydroxideParse)
        hyd_second = isinstance(parsed_second, MetalHydroxideParse)
        if hyd_first and hyd_second:
            return _refusal_preview(
                mode,
                "two_hydroxides",
                "Two metal hydroxides are not an acid and a hydroxide.",
            )
        if hyd_first or hyd_second:
            hydroxide_mol = first if hyd_first else second
            acid_mol = second if hyd_first else first
            acid_species = species_from_mol(acid_mol)
            if isinstance(acid_species, IdentityRefusal):
                return _from_identity(mode, acid_species)
            if isinstance(acid_species, ModeARefusal):
                return _refusal_preview(mode, acid_species.code, acid_species.reason)
            if acid_species.kind != KIND_MOLECULAR_NEUTRAL or acid_species.charge != 0:
                return _refusal_preview(
                    mode,
                    "unsupported_parents",
                    "Hydroxide neutralization needs one uncharged molecular acid.",
                )
            anion = _unique_ion(acid_mol, -1)
            if isinstance(anion, IdentityRefusal):
                return _from_identity(mode, anion)
            if isinstance(anion, IonizationRefusal):
                return _refusal_preview(mode, anion.code, anion.reason)
            return _from_mode_a(
                mode,
                compose_from_hydroxide_mols(hydroxide_mol, acid_mol, anion),
                already_charged=False,
            )
        cation = _unique_ion(first, 1)
        if isinstance(cation, IdentityRefusal):
            return _from_identity(mode, cation)
        if isinstance(cation, IonizationRefusal):
            return _refusal_preview(mode, cation.code, cation.reason)
        anion = _unique_ion(second, -1)
        if isinstance(anion, IdentityRefusal):
            return _from_identity(mode, anion)
        if isinstance(anion, IonizationRefusal):
            return _refusal_preview(mode, anion.code, anion.reason)
        return _from_mode_a(
            mode,
            compose_from_mols(first, second, cation, anion),
            already_charged=False,
        )
    if mode == MODE_IONS:
        result = compose_from_ion_mols(first, second)
        preview = _from_mode_a(mode, result, already_charged=True)
        extra = _ions_hydrate_lines(first, second)
        if extra and isinstance(result, ModeAComposition):
            return make_preview(
                preview.mode,
                preview.headline,
                tuple(preview.body.split("\n")[1:] + extra),
                charge_valid=preview.charge_valid,
                notes=preview.notes,
            )
        return preview
    if mode == MODE_ENUMERATE:
        cations = _states(first, True)
        anions = _states(second, False)
        if not cations or not anions:
            return make_preview(
                mode,
                "Enumeration needs a cation state of the first molecule and an anion state of the second.",
            )
        result = enumerate_pair(cations, anions)
        if isinstance(result, IdentityRefusal):
            return _from_identity(mode, result)
        if not result.hits:
            return make_preview(
                mode,
                "No charge-balanced pair in that set.",
                (f"generated {result.generated}, returned {result.returned}, omitted {result.omitted}.",)
                + result.notes,
                notes=result.notes,
            )
        first_hit = result.hits[0]
        lines = [
            f"{hit.cation_count} : {hit.anion_count}  {hit.cation_identity} / {hit.anion_identity}"
            f"{'  (charge_valid)' if hit.charge_valid else ''}"
            for hit in result.hits
        ]
        lines.append(
            f"generated {result.generated}, returned {result.returned}, omitted {result.omitted}."
        )
        lines.append(_pka_line(already_charged=True))
        lines.extend(result.notes)
        return make_preview(
            mode,
            f"{result.returned} composition(s). First: {first_hit.cation_count} : {first_hit.anion_count}.",
            tuple(lines),
            charge_valid=first_hit.charge_valid,
            notes=result.notes,
        )
    return make_preview(mode, f"Unknown mode {mode!r}.")
