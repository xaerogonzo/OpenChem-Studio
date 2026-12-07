from __future__ import annotations

import math

from rdkit import Chem
from rdkit.Chem import Crippen

# An ionizable centre is treated as acidic or basic by what it is, since
# Henderson-Hasselbalch takes a different form for each. Verified SMARTS,
# deliberately narrow -- an unmatched centre is skipped rather than
# guessed at, which loses a term instead of inventing one.
_ACID_SMARTS = Chem.MolFromSmarts("[$([CX3](=O)[OX2H1]),$([OX2H1][cX3]),$([SX4](=O)(=O)[OX2H1]),$([PX4](=O)[OX2H1])]")
#: **THE ONE DEFINITION OF "A BASIC AMINE".** Verified across 9 reference
#: molecules in Phase 20 (matches verapamil/amitriptyline/di- and
#: triethylamine; excludes amides, sulfonamides, aromatic N, and anilines).
#:
#: It was written out three times -- here, in the hERG risk-factor checklist
#: and in the common-pattern search list -- and the last two now import this
#: string, so a correction cannot reach one of them and miss the others.
#:
#: **A NITROXIDE NITROGEN IS EXCLUDED** (`N[OX1;+0]`: an N bonded to a neutral oxygen with one connection, which can only
#: be an N-oxyl radical). Its lone pair is engaged in the three-electron N-O pi bond and protonation happens on the
#: OXYGEN, with a measured pKa of the protonated radical of -5.5 +/- 1 and -5.8 +/- 0.3 for TEMPO and -6.2 for 4-hydroxy-TEMPO
#: (concentrated sulfuric acid; `malatesta1973`, `sen2008`, `konopko2022`, `voinov2024`). Counting it as an amine put 1.42 log
#: units between TEMPO's LogD (0.96) and its LogP (2.38) for a centre that is about 13 orders of magnitude from ionising at pH 7.4.
#: An N-hydroxy amine (N-OH, two connections on the oxygen) is NOT excluded: TEMPOH is a base of about pKa 7 to 8.
#:
#: **N-NITRO AND N-NITROSO ARE EXCLUDED, AND THAT IS WHAT THIS LINE WAS
#: MISSING.** A nitramine's ring nitrogen has no S=O, no C=O and no aromatic
#: neighbour, so it passed every exclusion above and was counted as a base:
#: 1,3-dinitro-1,3-diazetidine read as two basic centres, the pKa predictor
#: was asked for values it could not give, and solubility, logD and every
#: pH curve reported a failure for a molecule with nothing to ionise (found
#: in the live session that also crashed the feature detector on the same
#: group). The lone pair is delocalised into N=O exactly as an amide's is
#: into C=O, so the same reasoning that excludes an amide excludes both.
#:
#: **SO IS THE AMINO NITROGEN OF A NITROGUANIDINE.** Its NH2 sits on a
#: guanidine carbon whose other nitrogen carries the nitro group, so its lone
#: pair is delocalised through C=N into N=O (a nitroimine) and the compound is
#: essentially non-basic -- the conjugate acid's pKa is about -0.9, against 13+
#: for guanidine itself. The carbon must be sp2 (`CX3`): an aminal's CH2 between
#: an amine and a nitramine is not conjugated and that amine is still basic.
#: An ordinary guanidine, with no nitro on it, is deliberately left alone.
BASIC_AMINE_SMARTS = (
    "[NX3;H2,H1,H0;!$(NC=[O,S]);!$(N=*);!$(NS(=O)=O);!$(Nc);!a;!$(N[OX1;+0])"
    ";!$(N[N+](=O)[O-]);!$(NN=O);!$(N[CX3](~[#7])~[#7]~[N+](~[O-])~O)]"
)
_BASE_SMARTS = Chem.MolFromSmarts(BASIC_AMINE_SMARTS)
#: **THE SAME CENTRES, DRAWN IONISED.** A carboxylate is the acid's conjugate
#: base and an ammonium the amine's conjugate acid: one ionizable centre each,
#: whichever form is on the page. Matching only the neutral forms read glycine
#: drawn as its zwitterion as having NO ionizable centre, so its pH curves and
#: isoelectric point were refused (round 5 multicomponent sweep, S1).
_IONISED_ACID_SMARTS = Chem.MolFromSmarts(
    "[OX1-;$([O-][CX3]=O),$([O-]c),$([O-][SX4](=O)=O),$([O-][PX4]=O)]"
)
#: The ammonium half: it needs an N-H, since a quaternary N has no proton to
#: give and is not ionizable, and it keeps the neutral pattern's exclusions.
_IONISED_BASE_SMARTS = Chem.MolFromSmarts(
    "[NX4+;H3,H2,H1;!$(NC=[O,S]);!$(NS(=O)=O);!$(Nc);!a]"
)


def classify_ionizable_centres(mol: Chem.Mol) -> tuple[int, int]:
    """Returns (acidic_count, basic_count) for the molecule -- how many
    Henderson-Hasselbalch terms of each kind apply, in either drawn form."""

    def count(*patterns) -> int:
        return sum(len(mol.GetSubstructMatches(p)) for p in patterns if p is not None)

    return count(_ACID_SMARTS, _IONISED_ACID_SMARTS), count(_BASE_SMARTS, _IONISED_BASE_SMARTS)


#: A pKa outside this range is not a measurement, it is a typo or a
#: predictor that has come apart. Deliberately wider than water's own
#: 0-14 window, because a superacid or a very weak carbon acid really
#: does sit outside it and refusing those would be the wrong error.
_PKA_RANGE = (-20.0, 40.0)


def ionization_log_factor(ph: float, pkas: list[float], is_acid: list[bool]) -> float:
    """log10 of how far ionization moves a property from its neutral value.

        acid  HA <-> A- + H+   ->  term = 10^(pH - pKa)
        base  B + H+ <-> BH+   ->  term = 10^(pKa - pH)

    Sites COMPOSE MULTIPLICATIVELY, so this is `sum(log10(1 + term))` and
    not `log10(1 + sum(term))`.

    **THAT DISTINCTION WAS A REAL BUG, AND THIS FILE HAD IT.** The summed
    form is exact for one site and wrong for more than one: it never
    reaches the doubly-ionized scaling, because reaching that state
    requires BOTH protons to leave and the sum has no term for it.
    Measured on a pKa 3.0/4.5 diacid at pH 8, the sum understates the
    adjustment by **3.49 log units**.

    Avdeef 2007 (Adv Drug Deliv Rev 59:568-590, doi
    10.1016/j.addr.2007.05.008) Table 1 gives the sequential form for a
    diprotic acid as

        log S = log S0 + log{10^(2pH-pKa1-pKa2) + 10^(pH-pKa1) + 1}

    **NEARLY the expanded product, and deliberately not identical to it.**
    The product carries an extra `10^(pH-pKa2)` term, worth 4.3e-6 log at
    pH 8 on a 3.0/4.5 diacid. The two are not meant to coincide: Avdeef's
    constants are MACROSCOPIC, where the singly-ionized species already
    lumps both microstates, while these are per-SITE. `ph_curves` records
    that pkasolver "predicts per-site values, which are closer to
    microscopic constants", so the product is the form that matches the
    inputs this function is given.

    What matters is that both reach the doubly-ionized 10^(2pH) scaling
    and a SUM never does.

    **THE CORRECT MATH WAS ALREADY IN THIS CODEBASE, one module away.**
    `ph_curves.microspecies_fractions` builds the same beta-product from
    successive dissociation constants and has since it was written. Two
    implementations of one piece of chemistry, one right, coexisting --
    which is the argument for this function existing at all.

    Computed in log space rather than as a product, so a molecule with
    many sites cannot overflow a float on the way to a modest answer.

    **`pkas[i]` and `is_acid[i]` are ONE MATCHED SITE.** Order matters
    only through that pairing, and a length mismatch RAISES rather than
    letting `zip` silently drop the tail -- a dropped site is a term
    missing from a sum that still looks perfectly reasonable.

    **THIS IS NOT A GENERAL IONIZATION ENGINE.** It is the independent-site
    HH factor and nothing more. An ampholyte's real speciation is not this
    (see `chem/solubility.py`, which weights each macroscopic species by its
    own predicted S0 rather than calling this and believing the product),
    and neither is a cooperative system's.

    Shared deliberately by logD and solubility, which apply it with
    OPPOSITE SIGN -- ionization removes partitioning and adds solubility:

        logD(pH) = logP     - ionization_log_factor(...)
        logS(pH) = baseline + ionization_log_factor(...)

    One implementation means the two can never drift apart, and a mutation
    to the clamp below is caught by both suites.
    """
    if len(pkas) != len(is_acid):
        raise ValueError(
            f"{len(pkas)} pKa values against {len(is_acid)} acid/base flags -- "
            "each pKa needs exactly one flag saying which it is."
        )
    total = 0.0
    for pka, acidic in zip(pkas, is_acid):
        if not math.isfinite(pka):
            raise ValueError(f"pKa {pka!r} is not a finite number.")
        if not _PKA_RANGE[0] <= pka <= _PKA_RANGE[1]:
            raise ValueError(f"pKa {pka} is outside the plausible range {_PKA_RANGE}.")
        exponent = (ph - pka) if acidic else (pka - ph)
        # Clamped: a centre ionized far past its pKa contributes a term so
        # large it overflows float, and the physical answer there is just
        # "essentially fully ionized" -- 10^12 already saturates log10 to
        # within rounding of any larger value.
        #
        # The log goes INSIDE the sum. That one placement is the whole
        # correction: sites multiply, so their logs add.
        total += math.log10(1.0 + 10.0 ** min(exponent, 12.0))
    return total


def logd_henderson_hasselbalch(logp: float, ph: float, pkas: list[float], is_acid: list[bool]) -> float:
    """logD = logP - the ionization log factor.

    Only the NEUTRAL species partitions into octanol, so the measured
    distribution coefficient is the partition coefficient reduced by
    however much of the compound is ionized at this pH. The reduction is
    `ionization_log_factor` above, which carries the derivation.

    **MONOPROTIC ANSWERS ARE UNCHANGED to the last bit** by the multi-site
    correction -- one site is exactly the case where a sum and a product
    agree. Only molecules with more than one ionizable centre moved, and
    they moved because they were wrong.
    """
    return logp - ionization_log_factor(ph, pkas, is_acid)


def assign_site_polarity(mol: Chem.Mol, pka_values: list[float]) -> tuple[list[float], list[bool]]:
    """Pair each predicted pKa with an acidic or basic centre.

    pkasolver returns pKa values but its reaction-centre indices do not map
    onto our atom numbering (documented in `compute_pka`), so acid/base
    character is assigned from the molecule's OWN matched groups instead:
    lowest pKa values to acidic centres, highest to basic ones, which is
    the correct pairing for the overwhelmingly common case of a molecule
    whose acidic groups are more acidic than its basic groups are.

    Returns `(sorted_pkas, is_acid)`, always the same length, so the pair
    can go straight into `ionization_factor` without tripping its
    length check.

    Extracted so logD and solubility share ONE convention. Two copies of a
    heuristic pairing is two chances for them to disagree about what a
    molecule's second pKa means.
    """
    acids, _bases = classify_ionizable_centres(mol)
    ordered = sorted(pka_values)
    is_acid = [True] * min(acids, len(ordered)) + [False] * max(0, len(ordered) - acids)
    return ordered, is_acid[: len(ordered)]


def logd_from_pkas(mol: Chem.Mol, ph: float, pka_values: list[float]) -> float | None:
    """Real Henderson-Hasselbalch logD, when numeric pKa values are
    available (pkasolver, out of process -- see `chem/pka_providers.py`).

    Each predicted pKa is assigned to an acidic or basic centre by
    matching the molecule's own ionizable groups. Returns `None` when the
    molecule has no recognizable ionizable centre at all, since then
    logD == logP and the caller should say so rather than present an
    identical number as if it were a distinct calculation.
    """
    acids, bases = classify_ionizable_centres(mol)
    if acids == 0 and bases == 0:
        return None

    ordered, is_acid = assign_site_polarity(mol, pka_values)
    return logd_henderson_hasselbalch(Crippen.MolLogP(mol), ph, ordered, is_acid)


def logd_from_microspecies(mol: Chem.Mol, ph: float) -> float:
    """Fallback when no numeric pKa is available: Crippen LogP recomputed
    on the dominant microspecies at `ph` (Dimorphite-DL).

    This is a real pH-dependent number, but it is NOT true
    Henderson-Hasselbalch logD -- it is the LogP of whichever single
    protonation state dominates, with no ensemble weighting, so it steps
    between states rather than varying smoothly through a pKa. Named and
    reported accordingly wherever it is surfaced.
    """
    from openchem.chem.pka_providers import protonate_at_ph

    return Crippen.MolLogP(protonate_at_ph(mol, ph))
