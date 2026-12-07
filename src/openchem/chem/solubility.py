"""Aqueous solubility, and how it varies with pH.

The vendor's Solubility Predictor is the shape being matched: an intrinsic
solubility, a value at a chosen pH, a Low/Moderate/High category, and a
pH-solubility curve.

**THREE QUANTITIES, THREE NAMES, NEVER INTERCHANGED.** The whole module
depends on keeping these apart, because the second is a modelling
assumption laid on top of the first and the UI will otherwise present it
as a measurement:

    model_logS0            raw ESOL / AqSolDB output
    baseline_logS          that output USED AS the neutral-baseline input
                           to Henderson-Hasselbalch
    predicted_logS_at_pH   baseline_logS + ionization adjustment

ESOL predicts the aqueous solubility of the compound as supplied. Reading
it as the neutral species' solubility is an ADDED assumption, not
something ESOL claims, so no name here implies it has become a
thermodynamic intrinsic-solubility model.

MEASURED BEFORE ANY OF THIS WAS BUILT, against literature values:

    aspirin      ESOL -2.09   AqSolDB -1.62   the reference editor -1.81   "exp" -2.19
    ibuprofen    ESOL -3.54                                        -3.62
    propranolol  ESOL -3.57                                        -3.62
    caffeine     ESOL -0.53                                        -0.80

**AND THE ASPIRIN ROW WAS LATER OVERTURNED, so it is left here with its
correction rather than quietly edited.** That -2.19 came from the
ESOL-era literature. The Solubility Challenge 2 interlaboratory mean is
**-1.67**, SD 0.15 over 16 sources -- much better evidence. Against it,
The reference editor (0.14 off) and AqSolDB (0.05) both beat ESOL (0.42), which is the
opposite of the "ESOL beats the reference editor on the reference editor's own documentation
molecule" this file used to claim. Four molecules rank nothing; that is
what `benchmarks/solubility/` is for.

IT HAS SINCE BEEN RUN, on two independent sets, in both cases with
Delaney's own fitting set subtracted by InChIKey:

    Solubility Challenge 1        SC-2 tight set (interlab SD 0.17)
    all   n=61  MAE 0.74          all   n=73  MAE 0.90  RMSE 1.26
    acid  n=18        0.55                              bias +0.40
    base  n=27        0.84  bias -0.59    base n=17     bias -0.42

**THE BASE BIAS REPLICATES ACROSS BOTH SETS**, at -0.59 and -0.42. One
set makes it a curiosity; two independent ones make it a property of the
model. ESOL [source:delaney2004] has no ionization term at all -- Delaney's paper never
mentions ionization, amines or salts -- so it cannot tell a base from a
neutral of the same size and lipophilicity.

**AND THE NUMBER ONLY MEANS ANYTHING NEXT TO A BASELINE.** On the same 73
compounds the General Solubility Equation scores RMSE 1.18 against ESOL's
1.26 -- and the GSE needs a measured melting point this app does not
have. The endpoint is hard; our figure is ordinary for it.

**UNCAPPED HENDERSON-HASSELBALCH IS UNUSABLE, and that is measured.**
Aspirin reaches 4.7e10 mg/mL at pH 14 -- correct arithmetic, meaningless
answer, the same failure this project already records at 40619 kcal/mol.
Two bounds stop it, and they say different things: Avdeef's cited
salt-precipitation rule (`SALT_LIMIT_LOG_UNITS_ACID`/`_BASE`) and a
pure-compound ceiling that is arithmetic declining to be absurd. Whichever
binds is named on the fact.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from enum import Enum

from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, Lipinski

from openchem.chem.gutmann import donicity_for
from openchem.chem.open_shell import is_open_shell
from openchem.chem.calculator_options import DEFAULT_PH, ph_grid_from
from openchem.chem.logd import assign_site_polarity, classify_ionizable_centres, ionization_log_factor
from openchem.chem.ph_curves import microspecies_fractions
from openchem.chem.pka_providers import PKaResolution, PKaStatus
from openchem.domain.calculator import MULTICOMPONENT_UNSUPPORTED, SIDECAR_NOT_CONFIGURED
from openchem.domain.refusal_kinds import (
    INPUT_REQUIRED,
    NO_PKA_PREDICTION,
    InputProblem,
    MissingInput,
    RefusalKind,
    refusal_parameters,
)
from openchem.domain.common import CacheState, Provenance
from openchem.domain.report import Detail, Fact, FactCategory, Rendering, ReportResult
from openchem.domain.scientific_result import PhCurveResult
from openchem.domain.structure_issue import Basis

# --- where the profile stops rising ------------------------------------
#
# TWO SEPARATE BOUNDS, AND THEY SAY DIFFERENT THINGS. One is chemistry
# with a citation; the other is arithmetic refusing to be nonsense. A
# value that hits either says which.

#: Avdeef's **"sdiff 3-4" approximation** (Adv Drug Deliv Rev 59:568-590,
#: doi 10.1016/j.addr.2007.05.008, [source:avdeef2007], section 2.2): in
#: 0.15 M NaCl, once
#: solubility exceeds its intrinsic value by about FOUR orders of
#: magnitude for a weak ACID and THREE for a weak BASE, the sodium and
#: chloride salts respectively begin to precipitate and the profile
#: levels off.
#:
#: This replaced a symmetric +2.0 that was inferred from one the vendor
#: screenshot and had no source. It is asymmetric because the two salts
#: are not equally soluble, and it is cited.
#:
#: **VERIFIED AGAINST THE PAPER'S OWN WORKED EXAMPLE.** Avdeef gives
#: amiodarone intrinsic 7.9e-9 M and an estimated Ksp of 1.2e-6 M^2
#: "using the sdiff 3-4 approximation". A base takes 3: 7.9e-9 x 10^3 =
#: 7.9e-6 M, times the 0.15 M counter-ion = 1.19e-6. That reproduces
#: their figure, which is what says this reading of the rule is right.
#:
#: **IT ASSUMES A SPARINGLY-SOLUBLE COMPOUND** -- the paper's own title.
#: For a drug whose intrinsic solubility is already appreciable, four
#: more orders of magnitude is not reachable, which is why the ceiling
#: below exists.
SALT_LIMIT_LOG_UNITS_ACID = 4.0
SALT_LIMIT_LOG_UNITS_BASE = 3.0

#: The condition Avdeef states the rule for. Recorded because the salt
#: plateau depends on it -- Si = Ksp / [counter-ion] -- so the rule is not
#: transferable to a different ionic strength without re-deriving it.
SALT_LIMIT_COUNTER_ION_MOLAR = 0.15

#: A solute cannot outweigh the solution it is dissolved in. At roughly
#: 1 g/mL this is 1000 mg/mL, and past it the number is arithmetic rather
#: than chemistry.
#:
#: **NOT A PREDICTED SOLUBILITY, and it is the second bound for a
#: measured reason.** Applying sdiff alone puts aspirin at 11,925 mg/mL at
#: pH 7.4 -- twelve kilograms per litre -- because its uncapped rise of
#: 3.91 never reaches the acid's 4.0 and its intrinsic solubility is
#: already 1.5 mg/mL. sdiff is right for the sparingly-soluble drugs it
#: was stated for and silent about everything else; this catches the rest.
MISCIBILITY_CEILING_MG_PER_ML = 1000.0

# --- solvents ----------------------------------------------------------


@dataclass(frozen=True)
class Solvent:
    """A solvent the predictor can answer for.

    Water is the model's home: the baseline model predicts aqueous
    solubility and the whole pH apparatus is defined on it. Every other
    solvent is reached by Abraham's solvation equation from that aqueous
    value -- see `chem/abraham.py` -- which is a LOOKUP on both sides and
    therefore covers a fixed set of compounds rather than any structure.
    """

    key: str
    label: str

    @property
    def is_water(self) -> bool:
        return self.key == "water"


WATER = Solvent(key="water", label="Water")


def _build_solvents() -> dict[str, Solvent]:
    """Water plus every solvent with MEASURED Abraham coefficients.

    Built from the shipped table rather than hand-listed, so the offered
    set and the answerable set cannot drift apart -- the failure
    `inapplicable_calculators` already suffered once in this codebase.
    """
    from openchem.chem.abraham import solvent_names

    solvents = {WATER.key: WATER}
    for name in solvent_names():
        key = name.strip().lower()
        if key != "water":
            solvents[key] = Solvent(key=key, label=name)
    return solvents


SOLVENTS: dict[str, Solvent] = _build_solvents()

#: McGowan's atomic volumes, cm^3/mol. From the characteristic-volume
#: definition used throughout Abraham's solvation work.
_MCGOWAN_ATOMIC_VOLUME = {
    1: 8.71, 5: 18.32, 6: 16.35, 7: 14.39, 8: 12.43, 9: 10.48,
    14: 26.83, 15: 24.87, 16: 22.91, 17: 20.95, 35: 26.21, 53: 34.53,
}
_MCGOWAN_BOND_DECREMENT = 6.56


def mcgowan_volume(mol: Chem.Mol) -> float:
    """McGowan characteristic volume Vx, in cm^3/mol / 100.

    Atomic volumes summed over every atom INCLUDING hydrogens, minus 6.56
    per bond. Purely constitutional -- no geometry, no fitting, no
    parameters anybody chose.

    **THIS IS THE ONE ABRAHAM SOLUTE DESCRIPTOR THAT IS EXACTLY
    COMPUTABLE.** Validated against published values to four decimals on
    eight compounds, benzene 0.7164 and water 0.1673 among them; see
    `test_the_mcgowan_volume_matches_published_values`.

    **IT IS NO LONGER WHAT THE NON-AQUEOUS ROUTE RUNS ON**, and this
    docstring said otherwise for a while. `chem/abraham.py` looks up all
    five descriptors including V, because a measured value beats a computed
    one even when the computation is exact -- mixing one computed
    descriptor into four measured ones would put the two on different
    footings inside a single sum. This stays as its own descriptor row,
    where being exactly computable is the whole point.
    """
    with_hydrogens = Chem.AddHs(mol)
    try:
        total = sum(
            _MCGOWAN_ATOMIC_VOLUME[atom.GetAtomicNum()] for atom in with_hydrogens.GetAtoms()
        )
    except KeyError as exc:
        # Named by SYMBOL as well: this is the sentence a user reads when a
        # salt's McGowan volume is refused, and "element 11" is not sodium to
        # anyone looking at a structure.
        number = exc.args[0]
        symbol = Chem.GetPeriodicTable().GetElementSymbol(number)
        raise ValueError(
            f"No McGowan atomic volume for {symbol} (element {number}). The published set "
            "covers H, B, C, N, O, F, Si, P, S, Cl, Br and I."
        ) from exc
    return (total - _MCGOWAN_BOND_DECREMENT * with_hydrogens.GetNumBonds()) / 100.0


#: Illustrative only, for the refusal message. Always filtered against the
#: real table before being shown -- this must never become a second source
#: of truth about what is supported.
_FAMILIAR_SOLVENTS = ("water", "ethanol", "methanol", "acetone", "toluene", "hexane")


def solvent_choices() -> list[str]:
    """The offered solvents, WATER FIRST and the rest alphabetical.

    Not `sorted(SOLVENTS)`: water sorts **last of 91** -- measured, not
    estimated -- so a plain alphabetical list buries the default at the
    very bottom. And the aqueous path is not merely the default: it is the
    one the pH curve, the BCS screen and the whole benchmark are about.
    """
    return [WATER.key] + sorted(key for key in SOLVENTS if key != WATER.key)


def resolve_solvent(key: str | None) -> Solvent:
    """The named solvent, or `KeyError` naming what is supported.

    Refuses rather than silently falling back to water: a user who asked
    for ethanol and got water's answer under ethanol's label has been given
    a wrong number, not a degraded one.

    The message names a HANDFUL and a count rather than all 91. A refusal
    nobody reads to the end is a refusal that failed to say anything, and
    the full list is one combo box away.

    The handful is FILTERED against the table rather than hardcoded, so a
    name that ever leaves the source simply stops being offered as an
    example instead of advertising a solvent that would then be refused.
    Taking the first six alphabetically instead gives `1,9-decadiene` and
    `1-chlorobutane`, which answer "is my solvent here?" for nobody.
    """
    chosen = (key or WATER.key).strip().lower()
    if chosen not in SOLVENTS:
        # **THE SPECIFIC REASON HAS TO LIVE HERE, NOT ONLY IN
        # `solvent_shift`.** This function refuses first, so a
        # predicted-only solvent never reaches that one -- the better
        # message was written for acetic acid and was unreachable for
        # acetic acid, which is the one case it exists for.
        from openchem.chem.abraham import predicted_only_reason

        reason = predicted_only_reason(chosen)
        if reason:
            raise KeyError(reason)
        examples = [name for name in _FAMILIAR_SOLVENTS if name in SOLVENTS]
        raise KeyError(
            f"No solubility model for solvent {chosen!r}. "
            f"{len(SOLVENTS)} solvents are supported, including {', '.join(examples)}."
        )
    return SOLVENTS[chosen]


# --- categories --------------------------------------------------------

#: The vendor's documented thresholds, in mg/mL. Their page states these
#: classify INTRINSIC solubility, and their own aspirin example confirms
#: it: -1.81 logS is 2.79 mg/mL, which is the "High" they report.
LOW_MODERATE_BOUNDARY_MG_PER_ML = 0.01
MODERATE_HIGH_BOUNDARY_MG_PER_ML = 0.06


class SolubilityCategory(Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"


def intrinsic_category(mg_per_ml: float) -> SolubilityCategory:
    """Category of the BASELINE solubility, following the vendor's thresholds.

    **THE INPUT IS THE BASELINE, NEVER THE pH-ADJUSTED VALUE.** Feeding it
    the pH-adjusted number produces a category that changes when the user
    moves a pH control, which is not what the classification means and
    which would look entirely reasonable on screen.
    `test_the_category_reads_the_baseline_not_the_ph_adjusted_value` is the
    guard, because this is a one-word edit away at any time.

    Boundaries are inclusive on the MODERATE band, so the two published
    numbers each belong to exactly one category.
    """
    if mg_per_ml < LOW_MODERATE_BOUNDARY_MG_PER_ML:
        return SolubilityCategory.LOW
    if mg_per_ml <= MODERATE_HIGH_BOUNDARY_MG_PER_ML:
        return SolubilityCategory.MODERATE
    return SolubilityCategory.HIGH


# --- units -------------------------------------------------------------


def logs_to_mol_per_l(logs: float) -> float:
    return 10.0**logs


def logs_to_mg_per_ml(logs: float, molecular_weight: float) -> float:
    """logS (log mol/L) to mg/mL.

    **NO FACTOR OF 1000, and that is the trap.** 10^logS is mol/L; times
    g/mol gives g/L; and g/L IS mg/mL, because the two thousands cancel
    (1 g/L = 1000 mg per 1000 mL). One mol/L of a 180.16 g/mol compound is
    180.16 mg/mL.

    A review of this module's plan proposed dividing by 1000 here, in the
    point it titled "the most dangerous conversion bug". It would have put
    every category one or two bands too low -- aspirin, which the vendor
    publishes as High, would have come out Low.
    `test_a_mole_per_litre_of_aspirin_is_180_mg_per_ml` pins it against a
    number anybody can check by hand.
    """
    if molecular_weight <= 0:
        raise ValueError(f"Molecular weight must be positive, got {molecular_weight}.")
    return 10.0**logs * molecular_weight


def mg_per_ml_to_logs(mg_per_ml: float, molecular_weight: float) -> float:
    if mg_per_ml <= 0:
        raise ValueError(f"Solubility must be positive to take its log, got {mg_per_ml}.")
    if molecular_weight <= 0:
        raise ValueError(f"Molecular weight must be positive, got {molecular_weight}.")
    return math.log10(mg_per_ml / molecular_weight)


# --- the baseline models ----------------------------------------------


def esol_logs(mol: Chem.Mol) -> float:
    """ESOL (Delaney 2004, refit coefficients) -- log mol/L.

    Confirmed live against the reference implementation
    (PatWalters/solubility) and sanity-checked against known experimental
    values (aspirin: -2.09 predicted vs -2.19 experimental; caffeine: -0.53
    vs -0.8, both within ESOL's documented accuracy).

    `mol.GetNumAtoms()` (not the heavy-atom count) to match the verified
    reference implementation and those live-checked values -- equal to the
    heavy-atom count when the molblock has no explicit Hs (the common
    case), and different only if it does.

    `Lipinski.NumRotatableBonds` rather than
    `rdMolDescriptors.CalcNumRotatableBonds` because that is the call the
    descriptor made before this was extracted. The two agreed on every
    molecule tried, but "agreed on six" is not "are the same function", and
    this file already records RDKit's strict rotatable-bond definition
    being impossible to reconstruct.
    """
    aromatic_atom_count = sum(1 for atom in mol.GetAtoms() if atom.GetIsAromatic())
    total_atoms = mol.GetNumAtoms()
    aromatic_proportion = aromatic_atom_count / total_atoms if total_atoms else 0.0
    return (
        0.2612
        - 0.7417 * Crippen.MolLogP(mol)
        - 0.0066 * Descriptors.MolWt(mol)
        + 0.0035 * Lipinski.NumRotatableBonds(mol)
        - 0.4262 * aromatic_proportion
    )


class ModelStatus(Enum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"  # sidecar not configured
    FAILED = "failed"  # configured, but the run errored


ESOL = "esol"
AQSOLDB = "aqsoldb"
BASELINE_MODELS = (ESOL, AQSOLDB)

MODEL_LABELS = {ESOL: "ESOL (Delaney 2004)", AQSOLDB: "AqSolDB (trained model)"}


@dataclass(frozen=True)
class ModelEstimate:
    """One baseline model's answer, with enough provenance to reproduce it.

    `version` and `artifact_sha256` matter because the ML sidecar can be
    updated underneath a saved project. Without them a stored result
    silently changes meaning when the model behind it changes -- this
    project already treats the RDKit version, force fields and generation
    parameters as scientific provenance for exactly that reason.
    """

    model: str
    status: ModelStatus
    logs0: float | None = None
    version: str = ""
    artifact_sha256: str = ""
    reason: str = ""

    @property
    def label(self) -> str:
        return MODEL_LABELS.get(self.model, self.model)


def model_logs0(mol: Chem.Mol, model: str, interpreter_path: str | None = None) -> ModelEstimate:
    """The chosen model's raw logS0, or why it could not be had.

    ESOL needs nothing and cannot be unavailable. AqSolDB runs in the ADMET
    sidecar: measured 2026-10-05 at ~14 s per call once warm and ~64 s for the
    first (a fresh process loads the model each call), so ESOL is the default
    baseline. This said "roughly 300 s" before; that was never measured.
    """
    if model == ESOL:
        return ModelEstimate(model=ESOL, status=ModelStatus.AVAILABLE, logs0=esol_logs(mol))
    if model != AQSOLDB:
        raise ValueError(f"Unknown solubility model {model!r}. Known: {', '.join(BASELINE_MODELS)}.")

    from openchem.chem.admet_providers import ADVANCED, admet_available, compute_admet

    if not admet_available(interpreter_path):
        return ModelEstimate(
            model=AQSOLDB,
            status=ModelStatus.UNAVAILABLE,
            reason=(
                "The AqSolDB model runs in the ADMET environment, which is not configured. "
                "Set it up under Tools > External Tools, or choose ESOL."
            ),
        )
    try:
        endpoints = compute_admet(mol, interpreter_path, ADVANCED) or {}
    except Exception as exc:  # noqa: BLE001 - a broken sidecar is a reportable fault
        return ModelEstimate(model=AQSOLDB, status=ModelStatus.FAILED, reason=str(exc))

    value = endpoints.get("Solubility_AqSolDB")
    if value is None:
        return ModelEstimate(
            model=AQSOLDB,
            status=ModelStatus.FAILED,
            reason="The ADMET environment ran but reported no aqueous-solubility endpoint.",
        )
    return ModelEstimate(
        model=AQSOLDB,
        status=ModelStatus.AVAILABLE,
        logs0=float(value),
        version=str(endpoints.get("_model_version", "")),
        artifact_sha256=str(endpoints.get("_model_sha256", "")),
    )


# --- ionization --------------------------------------------------------


class IonizationClass(Enum):
    NEUTRAL = "neutral"
    ACID = "acid"
    BASE = "base"
    AMPHOLYTE = "ampholyte"
    UNSUPPORTED = "unsupported"


def is_single_component(mol: Chem.Mol) -> bool:
    return len(Chem.GetMolFrags(mol)) == 1


def classify_ionization(mol: Chem.Mol, resolution: PKaResolution) -> IonizationClass:
    """Which ionization regime this molecule is in, for THIS model.

    **NEUTRAL IS NEVER INFERRED FROM AN EMPTY pKa LIST.** An empty list can
    mean "nothing to ionize" or "the predictor fell over", and treating the
    second as the first would draw a confident flat line for a molecule
    whose real curve was simply never computed. Only an explicit
    `NO_IONIZABLE_CENTRES` gets NEUTRAL.

    **AN AMPHOLYTE IS NOT THE INDEPENDENT-SITE PRODUCT.** That product
    treats the uncharged tautomer as the undissolved form; a zwitterion's
    net-neutral form *is* the zwitterion, so the product puts the minimum
    in the wrong place. The pH profile uses `species_weighted_logs` instead
    (each macroscopic species' own predicted S0, weighted by `microspecies_fractions`).
    Classification still names the molecule an ampholyte so the report can
    say so, and so a missing pKa still withholds the curve rather than
    drawing a flat line.

    **A MIXTURE IS REFUSED BEFORE ANYTHING ELSE IS ASKED.** `[Na+].[drug-]`
    is already the salt whose formation the pH correction is supposed to be
    modelling; running HH over it answers a question nobody asked, and the
    result looks entirely normal.
    """
    if not is_single_component(mol):
        return IonizationClass.UNSUPPORTED

    # **THE CHEMISTRY IS READ FIRST, AND FROM THE STRUCTURE.** Which
    # regime a molecule is in does not depend on whether a predictor was
    # installed: glycine is an ampholyte on a machine with no pkasolver,
    # and caffeine has nothing to ionize on a machine with one. Asking
    # about pKa availability first got this wrong -- glycine came back as
    # "no pKa values available" and the ampholyte refusal, which is the
    # more informative answer and the correct one, was never reached.
    acids, bases = classify_ionizable_centres(mol)
    if acids and bases:
        return IonizationClass.AMPHOLYTE
    if acids == 0 and bases == 0:
        # NEUTRAL from a STRUCTURAL fact -- no centre exists -- and never
        # from an empty pKa list, which can equally mean the predictor
        # fell over. That distinction is the whole point of `PKaStatus`.
        return IonizationClass.NEUTRAL

    if resolution.status is not PKaStatus.FOUND:
        # A single-polarity molecule whose VALUES are missing. That is a
        # missing input, not an ionization regime; the caller reports
        # `resolution.reason` rather than drawing a flat line.
        return IonizationClass.UNSUPPORTED
    return IonizationClass.ACID if acids else IonizationClass.BASE


def parse_manual_pkas(text: str) -> list[float]:
    """User-typed pKa values, e.g. `"3.49, 9.4"`.

    Raises on anything unparseable rather than skipping it -- a typo that
    silently drops a site gives a curve with one fewer inflection and no
    indication anything was ignored.
    """
    values: list[float] = []
    for chunk in text.replace(";", ",").split(","):
        piece = chunk.strip()
        if not piece:
            continue
        try:
            values.append(float(piece))
        except ValueError as exc:
            raise ValueError(f"{piece!r} is not a number. Give pKa values like '3.49, 9.4'.") from exc
    return values


def resolve_pkas(
    mol: Chem.Mol, manual_text: str = "", interpreter_path: str | None = None
) -> PKaResolution:
    """pKa values for `mol`: user-supplied first, then predicted.

    Precedence is **manual > predicted > refusal**. A chemist who knows the
    real pKa should be able to beat the predictor, which is a genuine
    advantage over the tool this feature is modelled on.

    Returns a `PKaResolution` and takes no decision about what its status
    means -- see that type's docstring for why the policy lives in callers.
    """
    manual_text = (manual_text or "").strip()
    if manual_text:
        values = parse_manual_pkas(manual_text)
        if values:
            return PKaResolution(
                status=PKaStatus.FOUND,
                values=tuple(sorted(values)),
                source="manual",
                method="user-supplied",
                input_text=manual_text,
            )

    acids, bases = classify_ionizable_centres(mol)
    if acids == 0 and bases == 0:
        return PKaResolution(
            status=PKaStatus.NO_IONIZABLE_CENTRES,
            reason="No ionizable centre, so solubility does not vary with pH.",
        )

    from openchem.chem.pka_providers import compute_pka, pka_predictor_available

    if not pka_predictor_available(interpreter_path):
        return PKaResolution(
            status=PKaStatus.UNAVAILABLE,
            reason=(
                "A pH-solubility curve needs numeric pKa values. pkasolver runs out of process "
                "from its own environment -- set it up under Tools > External Tools, or type the "
                "pKa values in yourself."
            ),
        )
    try:
        predictions = compute_pka(mol, interpreter_path) or []
    except Exception as exc:  # noqa: BLE001 - report, never crash a panel
        return PKaResolution(status=PKaStatus.FAILED, reason=str(exc))
    if not predictions:
        # RAN AND RETURNED NOTHING, which is not a crash: the predictor is
        # installed and working, and has no value for THIS structure.
        return PKaResolution(
            status=PKaStatus.NO_PREDICTION,
            reason=(
                "The pKa predictor ran but has no prediction for this structure. Type the pKa "
                "values in yourself, or use a solvent other than water."
            ),
        )
    return PKaResolution(
        status=PKaStatus.FOUND,
        values=tuple(sorted(p.value for p in predictions)),
        source="predicted",
        method="pkasolver",
    )


# --- the pH profile ----------------------------------------------------


class LimitKind(Enum):
    """Which bound stopped the profile rising, because they mean different
    things and a fact derived from one must not read like the other."""

    NONE = "none"
    SALT_PRECIPITATION = "salt precipitation"
    PLAUSIBILITY_CEILING = "physical plausibility"


@dataclass(frozen=True)
class AdjustmentLimit:
    """The ceiling on the ionization adjustment, in log units, and why."""

    log_units: float
    kind: LimitKind
    #: What the salt rule alone would have allowed, kept so a fact can say
    #: which of the two bit.
    salt_log_units: float


def adjustment_limit(
    ionization: IonizationClass, baseline_logs: float, molecular_weight: float
) -> AdjustmentLimit:
    """How far ionization may raise this molecule's solubility.

    The tighter of two unrelated bounds: Avdeef's salt-precipitation rule,
    which is chemistry, and the pure-compound ceiling, which is arithmetic
    declining to be absurd. Whichever binds is named, because "the salt
    precipitates here" and "past here the number is meaningless" are not
    the same statement and must not render as one.
    """
    if ionization is IonizationClass.ACID:
        salt = SALT_LIMIT_LOG_UNITS_ACID
    elif ionization is IonizationClass.BASE:
        salt = SALT_LIMIT_LOG_UNITS_BASE
    else:
        # Nothing ionizes, so nothing rises; the ceiling still applies to
        # keep the contract uniform, and never bites.
        salt = 0.0

    ceiling = mg_per_ml_to_logs(MISCIBILITY_CEILING_MG_PER_ML, molecular_weight) - baseline_logs
    if ceiling < salt:
        return AdjustmentLimit(
            log_units=max(ceiling, 0.0),
            kind=LimitKind.PLAUSIBILITY_CEILING,
            salt_log_units=salt,
        )
    kind = LimitKind.NONE if salt == 0.0 else LimitKind.SALT_PRECIPITATION
    return AdjustmentLimit(log_units=salt, kind=kind, salt_log_units=salt)


@dataclass(frozen=True)
class PhAdjustment:
    """How much ionization added to the baseline at one pH, and whether a
    bound stopped it."""

    applied: float
    uncapped: float
    limited: bool


def ph_adjustment(
    ph: float,
    pkas: list[float],
    is_acid: list[bool],
    limit: float | None = None,
) -> PhAdjustment:
    """The ionization log factor, clamped to `limit`.

    Note the sign relative to logD: the SAME `ionization_log_factor` is
    subtracted there and added here, because ionization removes octanol
    partitioning and adds water solubility. Sharing that function is what
    makes the relationship structural instead of coincidental -- and it is
    why the multi-site correction landed in both at once.
    """
    uncapped = ionization_log_factor(ph, pkas, is_acid)
    if limit is None or uncapped <= limit:
        return PhAdjustment(applied=uncapped, uncapped=uncapped, limited=False)
    return PhAdjustment(applied=limit, uncapped=uncapped, limited=True)


def logs_at_ph(
    baseline_logs: float,
    ph: float,
    pkas: list[float],
    is_acid: list[bool],
    limit: float | None = None,
) -> float:
    return baseline_logs + ph_adjustment(ph, pkas, is_acid, limit).applied


def profile(
    baseline_logs: float,
    ph_values: list[float],
    pkas: list[float],
    is_acid: list[bool],
    limit: float | None = None,
) -> list[float]:
    return [logs_at_ph(baseline_logs, ph, pkas, is_acid, limit) for ph in ph_values]


#: How far from the extreme pKa a representative pH sits when picking Dimorphite-DL's
#: structure for the fully protonated or fully deprotonated species.
SPECIES_PH_MARGIN = 3.0


def species_representative_ph(pkas: list[float]) -> list[float]:
    """One pH per macroscopic species, where that species is the majority.

    Species 0 is fully protonated (below the lowest pKa); species `j` has
    lost `j` protons. Midpoints between consecutive sorted pKa values, and
    `SPECIES_PH_MARGIN` beyond the ends, then clamped to 0-14 because that
    is Dimorphite-DL's range. Length is `len(pkas) + 1`.
    """
    if not pkas:
        return [DEFAULT_PH]
    ordered = sorted(pkas)
    points = [ordered[0] - SPECIES_PH_MARGIN]
    points.extend(0.5 * (low + high) for low, high in zip(ordered, ordered[1:]))
    points.append(ordered[-1] + SPECIES_PH_MARGIN)
    return [min(14.0, max(0.0, ph)) for ph in points]


def species_weighted_logs(species_logs: list[float] | tuple[float, ...], fractions: list[float]) -> float:
    """log10 of Σ α_j · 10^{logS0_j}.

    Linear in solubility, not in logS: averaging logS would invent a
    geometric mean that is not the dissolved concentration of anything.
    `fractions` is `microspecies_fractions` (sums to 1). A length mismatch
    RAISES rather than dropping a species, for the same reason
    `ionization_log_factor` refuses a pKa without a polarity flag.
    """
    if len(species_logs) != len(fractions):
        raise ValueError(
            f"{len(species_logs)} species logS0 values against {len(fractions)} fractions -- "
            "each macroscopic species needs its own predicted S0."
        )
    total = 0.0
    for logs, fraction in zip(species_logs, fractions):
        if fraction <= 0.0:
            continue
        total += fraction * (10.0 ** min(float(logs), 12.0))
    if total <= 0.0:
        return min(float(logs) for logs in species_logs)
    return math.log10(total)


def ampholyte_logs_at_ph(
    species_logs: list[float] | tuple[float, ...],
    pkas: list[float],
    ph: float,
    *,
    molecular_weight: float | None = None,
) -> float:
    """Species-weighted logS at `ph`, capped at the pure-compound ceiling."""
    value = species_weighted_logs(species_logs, microspecies_fractions(ph, pkas))
    if molecular_weight is None or molecular_weight <= 0:
        return value
    ceiling = mg_per_ml_to_logs(MISCIBILITY_CEILING_MG_PER_ML, molecular_weight)
    return min(value, ceiling)


def ampholyte_species_logs(
    mol: Chem.Mol,
    pkas: list[float],
    model: str,
    interpreter_path: str | None,
) -> tuple[float, ...] | None:
    """Predicted logS0 of each macroscopic species, or None if any structure fails.

    Structures come from Dimorphite-DL at `species_representative_ph`; the
    baseline model is whatever the report is already using. One failed
    species withholds the whole profile rather than mixing a missing S0
    with fractions that still sum to 1.
    """
    from openchem.chem.pka_providers import protonate_at_ph

    logs: list[float] = []
    try:
        for ph in species_representative_ph(pkas):
            species = protonate_at_ph(mol, ph)
            estimate = model_logs0(species, model, interpreter_path)
            if estimate.status is not ModelStatus.AVAILABLE or estimate.logs0 is None:
                return None
            logs.append(float(estimate.logs0))
    except Exception:  # noqa: BLE001 - a missing ladder is a withheld profile, not a crash
        return None
    if len(logs) != len(pkas) + 1:
        return None
    return tuple(logs)


# --- the ICH M9 screening window --------------------------------------

#: ICH M9's window [source:ich_m9] for the high-solubility criterion. **A MODULE CONSTANT,
#: DELIBERATELY NOT `ph_range_parameters()`** -- the chart's range is the
#: user's to choose, and letting it reach this would mean widening a graph
#: silently redefined a regulatory criterion.
BCS_PH_LOW = 1.2
BCS_PH_HIGH = 6.8

#: ICH M9's reference volume, in mL.
BCS_VOLUME_ML = 250.0

#: Step used to scan the ICH window for an ampholyte. Acids and bases are monotone, so
#: they still evaluate only the two endpoints; an ampholyte's minimum can sit between them.
BCS_AMPHOLYTE_STEP = 0.1


@dataclass(frozen=True)
class WindowEvaluation:
    """The model's solubility across the ICH window.

    **THE MINIMUM IS AT AN ENDPOINT FOR AN ACID OR A BASE.** Their
    adjustment is monotone in pH, so the extremum over a closed interval
    is at one end and this evaluates two points. An ampholyte is not
    monotone: the species-weighted curve can sit lowest between the
    endpoints, so that branch scans the ICH window at `BCS_AMPHOLYTE_STEP`.
    """

    ph_low: float
    ph_high: float
    logs_low: float
    logs_high: float
    minimum_logs: float
    minimum_ph: float
    #: The safeguard bound at BOTH ends, so the DISPLAYED curve carries no
    #: pH information across the window. Reported as a fact; it no longer
    #: decides the BCS screen, which is bounded rather than capped.
    fully_limited: bool
    #: The model's raw output, which is a LOWER bound on solubility:
    #: ionization only ever adds dissolved species to the neutral ones, so
    #: `S(pH) >= S0` at every pH. (True while the solid is the free form,
    #: which is the model's scope -- salts are refused upstream.)
    baseline_logs: float
    #: The same window with NO adjustment limit, which is an UPPER bound:
    #: uncapped Henderson-Hasselbalch assumes the counter-ion salt never
    #: precipitates, so it can only overestimate.
    uncapped_minimum_logs: float


def evaluate_solubility_window(
    baseline_logs: float,
    pkas: list[float],
    is_acid: list[bool],
    ionization: IonizationClass,
    limit: float | None = None,
    species_logs: tuple[float, ...] | None = None,
    molecular_weight: float | None = None,
) -> WindowEvaluation:
    if ionization is IonizationClass.AMPHOLYTE:
        if not species_logs:
            raise ValueError(
                "An ampholyte's profile is not monotone, so its window minimum is not at an "
                "endpoint. Pass species_logs to scan the ICH window, or withhold the screen."
            )
        count = int(round((BCS_PH_HIGH - BCS_PH_LOW) / BCS_AMPHOLYTE_STEP)) + 1
        grid = [BCS_PH_LOW + i * BCS_AMPHOLYTE_STEP for i in range(count)]
        values = [
            ampholyte_logs_at_ph(species_logs, pkas, ph, molecular_weight=molecular_weight)
            for ph in grid
        ]
        uncapped = [species_weighted_logs(species_logs, microspecies_fractions(ph, pkas)) for ph in grid]
        minimum_logs, minimum_ph = min(zip(values, grid))
        floor = min(species_logs)
        return WindowEvaluation(
            ph_low=BCS_PH_LOW,
            ph_high=BCS_PH_HIGH,
            logs_low=values[0],
            logs_high=values[-1],
            minimum_logs=minimum_logs,
            minimum_ph=minimum_ph,
            fully_limited=False,
            baseline_logs=floor,
            uncapped_minimum_logs=min(uncapped),
        )
    low = ph_adjustment(BCS_PH_LOW, pkas, is_acid, limit)
    high = ph_adjustment(BCS_PH_HIGH, pkas, is_acid, limit)
    logs_low = baseline_logs + low.applied
    logs_high = baseline_logs + high.applied
    minimum_logs, minimum_ph = min((logs_low, BCS_PH_LOW), (logs_high, BCS_PH_HIGH))
    return WindowEvaluation(
        ph_low=BCS_PH_LOW,
        ph_high=BCS_PH_HIGH,
        logs_low=logs_low,
        logs_high=logs_high,
        minimum_logs=minimum_logs,
        minimum_ph=minimum_ph,
        fully_limited=low.limited and high.limited,
        baseline_logs=baseline_logs,
        uncapped_minimum_logs=baseline_logs + min(low.uncapped, high.uncapped),
    )


def dose_number(dose_mg: float, mg_per_ml: float, volume_ml: float = BCS_VOLUME_ML) -> float | None:
    """Do = dose / (solubility x 250 mL).

    `None` for a non-positive dose or solubility rather than dividing by
    zero or returning a negative volume, both of which would render as a
    perfectly ordinary-looking number.
    """
    if dose_mg <= 0 or mg_per_ml <= 0 or volume_ml <= 0:
        return None
    return dose_mg / (mg_per_ml * volume_ml)


class BcsOutcome(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNDETERMINED = "UNDETERMINED"


class BcsReason(Enum):
    COMPUTABLE = "computable"
    MISSING_DOSE = "no therapeutic dose given"
    MODEL_UNAVAILABLE = "the baseline model is unavailable"
    PKAS_UNAVAILABLE = "no pKa values are available"
    UNSUPPORTED_SPECIES = "this species is outside the model"
    BOUNDS_STRADDLE = "the solubility bounds straddle the criterion"
    # Its OWN reason, and not UNSUPPORTED_SPECIES, which is what it borrowed
    # at first. That one says the MOLECULE is outside the model, which is
    # false and actively misleading here -- aspirin in ethanol is perfectly
    # well supported; ICH M9 is simply a criterion about aqueous media. A
    # refusal that names the wrong cause sends the reader to fix the wrong
    # thing.
    NON_AQUEOUS_SOLVENT = "ICH M9 is defined on aqueous media"
    #: Used when the molecule is an ampholyte but the species-weighted profile could not be built (no pKa, or a protonation structure failed).
    AMPHOLYTE = "an ampholyte's pH profile could not be modelled"
    #: The baseline model is known to overpredict for this molecule (`esol_domain_warning`), and the screen is
    #: built on it.
    BASELINE_OUT_OF_DOMAIN = "the baseline model is known to overpredict for this molecule"
    #: The structure has unpaired electrons: ESOL ran low on every stable radical it was checked on and AqSolDB was not checked (`open_shell_warning`).
    OPEN_SHELL = "the structure has unpaired electrons and the baseline is not reliable for a radical"


@dataclass(frozen=True)
class BcsScreen:
    outcome: BcsOutcome
    reason: BcsReason
    dose_number: float | None = None
    minimum_mg_per_ml: float | None = None
    minimum_ph: float | None = None
    #: The sandwich the verdict rests on. `dose_number_high` uses the
    #: solubility FLOOR and so is the largest Do the compound can have;
    #: `dose_number_low` uses the ceiling and is the smallest.
    dose_number_high: float | None = None
    dose_number_low: float | None = None

    @property
    def display(self) -> str:
        if self.outcome is BcsOutcome.UNDETERMINED:
            return f"UNDETERMINED — {self.reason.value}"
        return self.outcome.value

    @classmethod
    def undetermined(cls, reason: BcsReason) -> BcsScreen:
        return cls(outcome=BcsOutcome.UNDETERMINED, reason=reason)


def bcs_high_solubility_screen(
    window: WindowEvaluation, dose_mg: float | None, molecular_weight: float
) -> BcsScreen:
    """ICH M9's high-solubility criterion, ESTIMATED from a model.

    **THIS IS A SCREENING ESTIMATE AND NEVER A CLASSIFICATION.** ICH M9
    requires the solubility to be established EXPERIMENTALLY over pH
    1.2-6.8 at 37 +/- 1 C, using the lowest measured value. Everything here
    is predicted at no defined temperature, so it can indicate where an
    experiment is worth doing and can never substitute for one. `Do < 1`
    also addresses only the high-solubility half of the BCS test; the
    permeability half is a separate measurement entirely.

    **THE SAFEGUARD DOES NOT DECIDE THIS, AND THAT IS THE WHOLE POINT.**
    An earlier version returned UNDETERMINED whenever the +2 adjustment
    limit bound across the window, which is the ORDINARY case for a basic
    drug -- propranolol (pKa 9.4) wants +8.20 at pH 1.2 and +2.60 at pH
    6.8, so every point saturates and the displayed spread is 0.000. That
    made the answer depend on an arbitrary constant, so a whole compound
    class got a blank.

    It is bounded instead, and both bounds are real:

        S(pH) >= S0                  ionization only ADDS dissolved
                                     species to the neutral ones
        S(pH) <= uncapped HH         which assumes the counter-ion salt
                                     never precipitates

    So the dose number is sandwiched, and each side licenses one verdict:

        Do from the FLOOR   <= 1  ->  PASS is sound (even the most
                                      pessimistic solubility clears it)
        Do from the CEILING  > 1  ->  FAIL is sound (even the most
                                      optimistic solubility misses it)
        otherwise                 ->  genuinely UNDETERMINED

    Measured across five compounds, four get a sound verdict: caffeine
    PASS (Do <= 0.007 either way), aspirin FAIL (1.36), ibuprofen FAIL
    (26.7), ketoconazole FAIL (3497). Propranolol is the honest
    UNDETERMINED -- 2.27 against 0.005 -- and now says so because its
    bounds straddle 1 rather than because our safeguard fired.

    **THE FLOOR ASSUMES THE SOLID IS THE FREE FORM.** That is the model's
    scope: salts and mixtures are refused upstream. A compound dosed as a
    salt can dissolve below its free-form solubility through the common-ion
    effect, and nothing here models that.
    """
    if dose_mg is None or dose_mg <= 0:
        return BcsScreen.undetermined(BcsReason.MISSING_DOSE)

    floor_mg_per_ml = logs_to_mg_per_ml(window.baseline_logs, molecular_weight)
    ceiling_mg_per_ml = logs_to_mg_per_ml(window.uncapped_minimum_logs, molecular_weight)
    highest = dose_number(dose_mg, floor_mg_per_ml)
    lowest = dose_number(dose_mg, ceiling_mg_per_ml)
    if highest is None or lowest is None:
        return BcsScreen.undetermined(BcsReason.MISSING_DOSE)

    minimum_mg_per_ml = logs_to_mg_per_ml(window.minimum_logs, molecular_weight)
    common = {
        "dose_number": dose_number(dose_mg, minimum_mg_per_ml),
        "minimum_mg_per_ml": minimum_mg_per_ml,
        "minimum_ph": window.minimum_ph,
        "dose_number_high": highest,
        "dose_number_low": lowest,
    }
    if highest <= 1.0:
        return BcsScreen(outcome=BcsOutcome.PASS, reason=BcsReason.COMPUTABLE, **common)
    if lowest > 1.0:
        return BcsScreen(outcome=BcsOutcome.FAIL, reason=BcsReason.COMPUTABLE, **common)
    return BcsScreen(
        outcome=BcsOutcome.UNDETERMINED, reason=BcsReason.BOUNDS_STRADDLE, **common
    )


# --- display units -----------------------------------------------------

LOG_S = "logS (log mol/L)"
MG_PER_ML = "mg/mL"
MOL_PER_L = "mol/L"
DISPLAY_UNITS = (LOG_S, MG_PER_ML, MOL_PER_L)

#: The STABLE key each display unit is tagged with on a fact and a chart --
#: what a reader remembers. Never the English above, which is what the
#: "choice stored its label" lesson warns about.
UNIT_KEYS = {LOG_S: "log_mol_per_l", MG_PER_ML: "mg_per_ml", MOL_PER_L: "mol_per_l"}


def in_unit(logs: float, unit: str, molecular_weight: float) -> float:
    if unit == MG_PER_ML:
        return logs_to_mg_per_ml(logs, molecular_weight)
    if unit == MOL_PER_L:
        return logs_to_mol_per_l(logs)
    return logs


def format_in_unit(logs: float, unit: str, molecular_weight: float) -> str:
    """One precision per unit, everywhere.

    A logarithm gets two decimals and a concentration gets four
    significant figures. Without a single formatter the same quantity
    appeared as `-0.53` in one row and `-0.531` in the next -- this
    project has already had one dataset render at four different
    precisions on one screen.
    """
    value = in_unit(logs, unit, molecular_weight)
    return f"{value:.2f}" if unit == LOG_S else f"{value:.4g}"


def unit_symbol(unit: str) -> str:
    """ASCII only, deliberately.

    Result lines reach Windows console streams, where a non-cp1252
    character RAISES -- this project has hit that three times in one
    session with a tick mark. "mg/mL" rather than any prettier form.
    """
    return {LOG_S: "log mol/L", MG_PER_ML: "mg/mL", MOL_PER_L: "mol/L"}.get(unit, "")


#: The renderings the Solubility report declares, in `DISPLAY_UNITS` order --
#: the first is what a reader opens on.
SOLUBILITY_RENDERINGS = tuple(
    Rendering(key=UNIT_KEYS[unit], label=unit_symbol(unit)) for unit in DISPLAY_UNITS
)


# --- the calculators ---------------------------------------------------

_SALT_LIMIT_NOTES = {
    LimitKind.SALT_PRECIPITATION: (
        "The rise is limited to +{limit:.1f} logS, where the counter-ion salt is expected to "
        "start precipitating -- Avdeef's 'sdiff 3-4' approximation (4 for an acid, 3 for a "
        "base) in 0.15 M NaCl. It is an approximation for sparingly-soluble drugs, not this "
        "compound's measured solubility product."
    ),
    LimitKind.PLAUSIBILITY_CEILING: (
        "The rise is limited to +{limit:.1f} logS by a pure-compound ceiling of "
        "{ceiling:.0f} mg/mL -- a solute cannot outweigh the solution holding it. This is "
        "arithmetic refusing to be nonsense, not a predicted saturation point, and it means "
        "the salt rule never bound for this molecule."
    ),
}

_BCS_NOTE = (
    "A model-based screening estimate, not an experimental BCS classification. ICH M9 "
    "requires solubility measured over pH 1.2-6.8 at 37 +/- 1 C, using the lowest measured "
    "value. Dose number addresses only the high-solubility half of the BCS test; "
    "permeability is a separate measurement."
)

#: On the result WHEN the species-weighted pH profile is shown. The independent-site product is the thing this replaces.
AMPHOLYTE_NOTE = (
    "AN AMPHOLYTE: this molecule has both acidic and basic centres. The pH profile is S(pH) = sum of "
    "each macroscopic species' predicted S0 weighted by its Henderson-Hasselbalch fraction, not the "
    "independent-site product that would treat the uncharged tautomer as the undissolved form. "
    "ESOL and AqSolDB were fitted mostly on neutrals, so an ion's S0 is an extrapolation "
    "(Crippen logP of a formal charge): the curve's shape is offered and its magnitude on charged "
    "species is not a measured accuracy. Fractions come from the pKa values on this result; "
    "structures come from Dimorphite-DL; the two models can disagree. Avdeef's salt-precipitation "
    "cap is not applied -- each ion's predicted S0 already bounds that side."
)

#: Intrinsic estimate only: no numeric pKa, so there are no fractions to weight.
AMPHOLYTE_NEEDS_PKA_NOTE = (
    "AN AMPHOLYTE: this molecule has both acidic and basic centres. The intrinsic solubility is the "
    "model's estimate for the structure as drawn. The pH profile, the value at a chosen pH and the "
    "BCS screen need numeric pKa values -- type them, or set up pkasolver under Tools > External Tools."
)

#: pKa in hand, but Dimorphite-DL (or the baseline model) could not score every macroscopic species.
AMPHOLYTE_NO_SPECIES_NOTE = (
    "AN AMPHOLYTE: this molecule has both acidic and basic centres. The intrinsic solubility is the "
    "model's estimate for the structure as drawn. The pH profile is withheld because a protonation "
    "structure for each macroscopic species could not be built from this drawing."
)


def _ampholyte_limitation(analysis: SolubilityAnalysis) -> str:
    if analysis.ionization is not IonizationClass.AMPHOLYTE:
        return ""
    if analysis.varies_with_ph:
        return AMPHOLYTE_NOTE
    if not analysis.pkas:
        return AMPHOLYTE_NEEDS_PKA_NOTE
    return AMPHOLYTE_NO_SPECIES_NOTE


def _fact(
    label: str,
    value: object,
    display: str,
    *,
    units: str = "",
    category: FactCategory = FactCategory.STRUCTURE,
    basis: Basis = Basis.HEURISTIC,
    detail: Detail = Detail.STANDARD,
    evidence: tuple[str, ...] = (),
    limitations: tuple[str, ...] = (),
    rendering: str = "",
) -> Fact:
    return Fact(
        category=category,
        label=label,
        value=value,
        display_value=display,
        source="solubility",
        basis=basis,
        units=units,
        detail=detail,
        evidence=evidence,
        limitations=limitations,
        rendering=rendering,
    )


def _method_chain(
    estimate: ModelEstimate,
    resolution: PKaResolution,
    solvent: Solvent,
    ionization: IonizationClass,
    molecular_weight: float = 1.0,
) -> tuple[str, ...]:
    """Every layer that produced the number, so it is auditable without
    opening provenance. A chart makes a rough prediction look
    authoritative; the chain is what says how rough."""
    if resolution.source == "manual":
        ionisation = f"user-supplied pKa {list(resolution.values)}"
    elif resolution.status is PKaStatus.FOUND:
        ionisation = f"{resolution.method} predicted pKa {[round(v, 2) for v in resolution.values]}"
    elif ionization is IonizationClass.NEUTRAL:
        ionisation = "none -- no ionizable centre"
    else:
        ionisation = "unavailable"
    chain = [
        f"Model baseline: {estimate.label}",
        f"Ionization: {ionisation}",
        f"Solvent: {solvent.label}",
    ]
    if ionization in (IonizationClass.ACID, IonizationClass.BASE):
        chain.insert(2, "Adjustment: independent-site Henderson-Hasselbalch")
        limit = adjustment_limit(ionization, estimate.logs0 or 0.0, molecular_weight or 1.0)
        chain.insert(3, f"Adjustment limit: +{limit.log_units:.1f} logS ({limit.kind.value})")
    if estimate.version:
        chain.append(f"Model version: {estimate.version}")
    return tuple(chain)


@dataclass(frozen=True)
class SolubilityAnalysis:
    """Everything both calculators need, computed once."""

    solvent: Solvent
    estimate: ModelEstimate
    resolution: PKaResolution
    ionization: IonizationClass
    molecular_weight: float
    pkas: list[float]
    is_acid: list[bool]
    #: Set when the analysis cannot proceed; the calculators turn it into
    #: a FAILED result carrying this text.
    refusal: str = ""
    #: The DECLARED code of `refusal`, set by the branch that refused -- never
    #: read back out of the sentence (round 5, branch S2).
    refusal_code: str = ""
    #: `log Ss - log Sw` for a non-aqueous solvent, or None for water.
    shift: object = None
    #: Why the baseline should not be trusted for this molecule, when it should not (`esol_domain_warning`).
    #: The analysis proceeds; every number that follows from the baseline is reported WITH this.
    domain_warning: str = ""
    #: Why the baseline means less for a structure with unpaired electrons (`open_shell_warning`), or "". Its own field: the domain warning above says ESOL runs HIGH, and on radicals it was measured to run LOW.
    open_shell_note: str = ""
    #: Predicted logS0 of each macroscopic species for an ampholyte profile, fully protonated first.
    #: Empty when the molecule is not an ampholyte, or when the profile is withheld.
    species_logs: tuple[float, ...] = ()

    @property
    def baseline_logs(self) -> float | None:
        """The baseline in the REQUESTED solvent.

        For water this is the model's own output. For anything else it is
        that value moved by Abraham's solvation equation -- which is why
        the category and every derived number below follow the solvent
        rather than silently describing water.
        """
        if self.estimate.logs0 is None:
            return None
        if self.shift is None:
            return self.estimate.logs0
        return self.estimate.logs0 + self.shift.log_shift

    @property
    def varies_with_ph(self) -> bool:
        """**pH IS AN AQUEOUS CONCEPT.** Henderson-Hasselbalch, the pKa
        values behind it and the ICH window are all defined on water, so a
        non-aqueous solvent gets an intrinsic solubility and no pH story
        at all rather than a curve that would look authoritative and mean
        nothing."""
        if not self.solvent.is_water:
            return False
        if self.ionization in (IonizationClass.ACID, IonizationClass.BASE):
            return True
        return (
            self.ionization is IonizationClass.AMPHOLYTE
            and bool(self.pkas)
            and bool(self.species_logs)
        )

    @property
    def limit(self) -> AdjustmentLimit:
        """The bound for THIS molecule -- class-dependent, so it cannot be
        a module constant the way the old symmetric cap was."""
        return adjustment_limit(
            self.ionization, self.baseline_logs or 0.0, self.molecular_weight or 1.0
        )


#: **ESOL IS NOT DEFINED FOR AN N-NITRO OR NITRATE-ESTER GROUP, AND THAT WAS MEASURED.** ESOL is built on
#: Crippen logP, and Crippen gives these groups a logP that is far too low (RDX -1.65, PETN -1.19), so
#: ESOL reads a sparingly soluble explosive as freely soluble. Against the CRC Handbook's aqueous
#: solubilities [source:crc_handbook] (97th ed., Table 5-153, mass% at the stated temperature, taken
#: as g/kg ~ g/L), ESOL's logS minus the tabulated one:
#:
#:     RDX 25 C            +3.60      nitroglycerin 25 C        +1.79
#:     PETN 20 C           +4.30      isosorbide dinitrate 25 C +2.14
#:     nitroguanidine 25 C +1.51      tetryl 20 C               +1.07
#:
#: against -0.97 to +0.61 for the three aromatic C-nitro controls from the same table (TNT, picric
#: acid, 1,3,5-trinitrobenzene). `tests/test_solubility.py` re-derives the table. SIX compounds in two
#: families, every one overpredicted by more than a log unit and five by 1.5 or more; so the statement
#: is "ESOL is outside its domain here", NOT a fitted correction or a threshold.
#:
#: A nitro group on CARBON is not in this set (nitromethane, TNT and picric acid are fine).
_ESOL_OUTSIDE_DOMAIN = (
    ("an N-nitro group (a nitramine or nitroguanidine)", Chem.MolFromSmarts("[#7;!a]-[N+](=O)[O-]")),
    ("a nitrate ester", Chem.MolFromSmarts("[#6]-[OX2]-[N+](=O)[O-]")),
)

#: The provenance code the warning is recorded under. It is a WARNING, not a refusal: ESOL's number is still
#: returned, because it overpredicts consistently (always in the same direction, on every compound checked) and a
#: warned number is more use than none -- and it was a coded refusal until the maintainer chose otherwise.
ESOL_DOMAIN_WARNING = "ESOL_OUTSIDE_DOMAIN"


def esol_domain_warning(mol: Chem.Mol) -> str:
    """What to tell the reader about ESOL for `mol`, or "" when nothing here is known to defeat it.

    Empty means "no known problem", never "validated": ESOL has no applicability domain beyond
    the groups someone has checked and found it wrong on.
    """
    groups = [label for label, pattern in _ESOL_OUTSIDE_DOMAIN if mol.HasSubstructMatch(pattern)]
    if not groups:
        return ""
    return (
        "ESOL is not reliable for " + " or ".join(groups) + ": it is built on Crippen logP, which reads "
        "these groups as far more polar than they are, so it reports an explosive such as RDX as "
        "freely soluble when the CRC Handbook gives about 0.06 g/L. On the ten compounds with these groups "
        "checked against measured values it overpredicts the solubility on every one, by 0.4 to 5.4 log "
        "units (more than 1.0 on seven; the smallest errors are two glycerol dinitrates and ethyl tetryl), "
        "so expect this number to be too high. The AqSolDB model (Tools > External Tools sets it up) is "
        "closer on the cyclic nitramines -- within about 0.1 on CL-20, which is not in its training data -- "
        "but not on nitrate esters: 1.2 log units too low on glycerol 1,2-dinitrate, also outside its "
        "training data, and 1.7 too high on PETN. A separate set of nine aliphatic nitrate esters and "
        "nitramines from the EPA OPERA water-solubility data, none of them in AqSolDB, agrees: ESOL is too "
        "high on all nine (by 0.5 to 2.6), while the AqSolDB model is within 0.3 on eight of them. Those "
        "values are curated but their sources are not traced, so they are kept apart from the ten. "
        "Use a measured value where you have one."
    )


#: The provenance code the open-shell note is recorded under.
OPEN_SHELL_RECORD_CODE = "OPEN_SHELL_ESOL_LOW"
#: The measurement behind the note (`benchmarks/open_shell/solubility_rule.py`, rule committed before the run; `tests/test_open_shell_solubility.py` recomputes every number here): ESOL minus the measured logS of
#: five stable TEMPO radicals in pure water, Zhou et al. 2020 [source:zhou2020] (Table 1, doi:10.1039/d0ra03424j), was -2.20, -2.10, -2.61, -0.93 and -0.63 (4-hydroxy, 4-oxo, 4-amino, 4-cyano, 4-carboxy), mean -1.69.
OPEN_SHELL_ESOL_NOTE = (
    "This structure has unpaired electrons. ESOL is a closed-shell formula with no spin term, and on the five stable nitroxide radicals with a measured aqueous solubility (4-substituted TEMPO, Zhou et al. 2020) "
    "it came out too LOW on every one, by 0.6 to 2.6 log units (mean 1.7), and by more than its usual error of 1.26 on three of the five. Those are the only radicals it was checked on, from one laboratory at 'room "
    "temperature', and no closed-shell comparison was measured, so the error cannot be assigned to the unpaired electron; treat the number as an underestimate for a polar radical. The ICH M9 screen that rests on it "
    "is not offered, and the pH profile carries the same uncertainty. Most small radicals cannot be dissolved as such at all."
)
#: The note for a baseline model nobody checked on a radical (the AqSolDB model).
OPEN_SHELL_UNCHECKED_NOTE = (
    "This structure has unpaired electrons. The baseline model was not checked on any radical, so its number is a closed-shell model's, not a measured property of the radical. The ICH M9 screen that rests on it is not "
    "offered, and the pH profile carries the same uncertainty. Most small radicals cannot be dissolved as such at all."
)


def open_shell_warning(mol: Chem.Mol, model: str = ESOL) -> str:
    """The note for a structure with unpaired electrons (`open_shell.is_open_shell`: O2 drawn `O=O` included), or "". A WARNING, not a refusal, like `esol_domain_warning`."""
    if not is_open_shell(mol):
        return ""
    return OPEN_SHELL_ESOL_NOTE if model == ESOL else OPEN_SHELL_UNCHECKED_NOTE


def analyse_solubility(
    mol: Chem.Mol,
    parameters: dict | None = None,
    interpreter_path: str | None = None,
    admet_interpreter_path: str | None = None,
) -> SolubilityAnalysis:
    """The shared front half of both calculators: solvent, baseline model,
    pKa, and which ionization regime applies.

    Refusals are returned rather than raised, because a refusal is an
    answer -- "this drawing is a salt" is information, where a traceback
    is not.
    """
    parameters = parameters or {}
    empty = ModelEstimate(model=ESOL, status=ModelStatus.UNAVAILABLE)
    try:
        solvent = resolve_solvent(parameters.get("solvent"))
    except KeyError as exc:
        return SolubilityAnalysis(
            solvent=WATER, estimate=empty,
            resolution=PKaResolution(status=PKaStatus.UNAVAILABLE),
            ionization=IonizationClass.UNSUPPORTED, molecular_weight=0.0,
            pkas=[], is_acid=[], refusal=str(exc).strip("'"),
        )

    model = str(parameters.get("model", ESOL))
    interpreter = admet_interpreter_path if model == AQSOLDB else interpreter_path
    estimate = model_logs0(mol, model, interpreter)
    # A wrong logS0 also moves the pH profile and the ICH M9 estimate, which are both applied to this
    # baseline, so the warning travels with the analysis and the report withholds what depends on it.
    warning = esol_domain_warning(mol) if model == ESOL else ""
    radical_note = open_shell_warning(mol, model)

    try:
        resolution = resolve_pkas(mol, str(parameters.get("pka_values", "")), interpreter_path)
    except ValueError as exc:
        # The only ValueError `resolve_pkas` raises is a typed value that is not
        # a number. That is the person's input to fix, not a broken predictor.
        resolution = PKaResolution(
            status=PKaStatus.INVALID_INPUT, reason=str(exc), source="manual",
            input_text=str(parameters.get("pka_values", "")).strip(),
        )

    ionization = classify_ionization(mol, resolution)
    pkas, is_acid = ([], [])
    species_logs: tuple[float, ...] = ()
    if ionization in (IonizationClass.ACID, IonizationClass.BASE):
        pkas, is_acid = assign_site_polarity(mol, list(resolution.values))
    elif ionization is IonizationClass.AMPHOLYTE and resolution.status is PKaStatus.FOUND:
        pkas, is_acid = assign_site_polarity(mol, list(resolution.values))
        built = ampholyte_species_logs(mol, pkas, model, interpreter)
        species_logs = built or ()

    # A non-aqueous solvent is reached by lookup on BOTH sides, so it can
    # fail in ways water never does -- an unmeasured compound, or two
    # literature sources that disagree too much to average.
    shift = None
    if not solvent.is_water:
        from openchem.chem.abraham import solvent_shift

        outcome = solvent_shift(mol, solvent.label)
        if isinstance(outcome, str):
            return SolubilityAnalysis(
                solvent=solvent, estimate=estimate, resolution=resolution,
                ionization=ionization, molecular_weight=Descriptors.MolWt(mol),
                pkas=[], is_acid=[], refusal=outcome, refusal_code="SOLVENT_NOT_COVERED",
                domain_warning=warning, open_shell_note=radical_note,
            )
        shift = outcome

    refusal = ""
    refusal_code = ""
    if not solvent.is_water:
        # Nothing downstream applies Henderson-Hasselbalch here, so a
        # missing pKa and an ampholyte are both irrelevant. Requiring them
        # anyway refused aspirin in ethanol for want of a number the
        # calculation never uses.
        if estimate.status is not ModelStatus.AVAILABLE:
            refusal = estimate.reason
            refusal_code = _model_refusal_code(estimate.status)
        return SolubilityAnalysis(
            solvent=solvent, estimate=estimate, resolution=resolution,
            ionization=ionization, molecular_weight=Descriptors.MolWt(mol),
            pkas=[], is_acid=[], refusal=refusal, refusal_code=refusal_code, shift=shift,
            domain_warning=warning, open_shell_note=radical_note,
        )
    if ionization is IonizationClass.AMPHOLYTE and estimate.status is ModelStatus.AVAILABLE:
        # Intrinsic always; the pH profile is added in `compute_solubility` when `species_logs` is filled.
        pass
    elif ionization is IonizationClass.UNSUPPORTED:
        if not is_single_component(mol):
            refusal = (
                "This structure has more than one component. A salt or mixture is already the "
                "species the pH correction models forming, so applying it again would answer a "
                "different question. Draw the single parent compound instead."
            )
            refusal_code = MULTICOMPONENT_UNSUPPORTED
        else:
            refusal = resolution.reason or "No pKa values are available for this structure."
            # Three different reasons, three different words in the launcher:
            # nothing configured (needs setup), a working predictor with no
            # answer (a limit of the model), and a predictor that errored (a
            # fault, and the only one of the three that should read as one).
            refusal_code = {
                PKaStatus.UNAVAILABLE: SIDECAR_NOT_CONFIGURED,
                PKaStatus.NO_PREDICTION: NO_PKA_PREDICTION,
                PKaStatus.INVALID_INPUT: INPUT_REQUIRED,
            }.get(resolution.status, "PKA_FAILED")
    elif estimate.status is not ModelStatus.AVAILABLE:
        refusal = estimate.reason
        refusal_code = _model_refusal_code(estimate.status)

    return SolubilityAnalysis(
        solvent=solvent, estimate=estimate, resolution=resolution, ionization=ionization,
        molecular_weight=Descriptors.MolWt(mol), pkas=pkas, is_acid=is_acid, refusal=refusal,
        refusal_code=refusal_code, shift=shift, domain_warning=warning, open_shell_note=radical_note,
        species_logs=species_logs,
    )


#: Refusals that are a limit of the method rather than a fault.
_INAPPLICABLE_REFUSALS = frozenset(
    {"AMPHOLYTE", MULTICOMPONENT_UNSUPPORTED, "SOLVENT_NOT_COVERED", NO_PKA_PREDICTION}
)


def _refusal_record(analysis: SolubilityAnalysis) -> dict:
    """What a refusal writes into provenance. Only a typed-pKa refusal names an
    input, so the launcher can open the settings on the field that is wrong."""
    if analysis.refusal_code == INPUT_REQUIRED:
        return refusal_parameters(
            INPUT_REQUIRED, RefusalKind.NEEDS_INPUT,
            (MissingInput("pka_values", problem=InputProblem.INVALID),),
        )
    return {"refusal": analysis.refusal_code}


def _model_refusal_code(status: "ModelStatus") -> str:
    return SIDECAR_NOT_CONFIGURED if status is ModelStatus.UNAVAILABLE else "MODEL_FAILED"


def _provenance(analysis: SolubilityAnalysis, parameters: dict) -> Provenance:
    """Enough to reproduce the number, including which model artifact made
    it -- a sidecar update would otherwise change a stored result silently."""
    return Provenance(
        created_by="core",
        method=analysis.estimate.label,
        parameters={
            "model": analysis.estimate.model,
            "model_status": analysis.estimate.status.value,
            "model_version": analysis.estimate.version,
            "model_artifact_sha256": analysis.estimate.artifact_sha256,
            "pka_source": analysis.resolution.source,
            "pka_status": analysis.resolution.status.value,
            "pka_values": list(analysis.resolution.values),
            "pka_method": analysis.resolution.method,
            "pka_input_text": analysis.resolution.input_text,
            "ionization_class": analysis.ionization.value,
            "species_logs": list(analysis.species_logs),
            "solvent": analysis.solvent.key,
            "domain_warning": ESOL_DOMAIN_WARNING if analysis.domain_warning else "",
            "open_shell_note": OPEN_SHELL_RECORD_CODE if analysis.open_shell_note else "",
            "adjustment_limit_log_units": analysis.limit.log_units,
            "adjustment_limit_kind": analysis.limit.kind.value,
            "ph": float(parameters.get("pH", DEFAULT_PH)),
            "dose_mg": parameters.get("dose_mg"),
            # NO "unit". It used to be recorded here and in the cache key,
            # while every unit was already computed: a display choice
            # passing itself off as a calculation parameter.
        },
    )


#: **MEASURED, AND DELIBERATELY NOT CORRECTED.** ESOL under-predicts bases
#: on both validation corpora -- bias -0.59 logS on the Solubility Challenge
#: (n=27) and -0.42 on SC-2 (n=17). `benchmarks/solubility/base_bias.py` put
#: an adjustment for it through a pre-registered cross-corpus held-out test
#: and the verdict was SURFACE_ONLY: the offsets agree (+0.59 / +0.42) and
#: base RMSE improves in both directions, but the bootstrap 95% CI on the
#: held-out improvement INCLUDES ZERO in both, so the effect is not
#: distinguishable from sampling noise at n=10 and n=20. Removing the 7
#: bases the two corpora share -- which is what makes "held out" true -- is
#: what leaves the test underpowered.
#:
#: So the bias is reported to the user rather than subtracted. A number the
#: reader can allow for beats a fitted constant nothing has validated.
_BASE_BIAS_NOTE = (
    "ESOL under-predicts BASES by roughly half a log unit -- measured bias -0.59 logS on the "
    "Solubility Challenge (n=27) and -0.42 on the independent SC-2 set (n=17), so this value "
    "is likely LOW. No adjustment is applied: a pre-registered held-out test could not "
    "distinguish the improvement from sampling noise. See benchmarks/solubility/."
)

#: The non-aqueous accuracy statement, kept as three DISTINCT quantities so
#: the composite figure cannot be read as the shift's validated accuracy --
#: it is not validated and cannot be, since Abraham's coefficients were
#: fitted to this endpoint.
_NON_AQUEOUS_ACCURACY_LIMITATIONS = (
    "Measured on 968 de-leaked cases: this composite prediction scores MAE 0.68 log, against "
    "the aqueous ESOL baseline's own MAE 0.61 on the same compounds. The error is dominated by "
    "the aqueous prediction, not by the solvent shift.",
    "The solvent shift itself is NOT independently validated and cannot be: Abraham's "
    "coefficients were fitted to measured solubilities, which is the endpoint any benchmark "
    "would score them on. That is a property of the method, not a gap someone left.",
)


def _base_bias_limitation(analysis: SolubilityAnalysis) -> tuple[str, ...]:
    """The base-bias note, for BASES ONLY.

    Keyed on the same public `IonizationClass` the benchmark stratified on.
    A base-bias warning on an acid is noise, and on a neutral it is wrong.
    """
    return (_BASE_BIAS_NOTE,) if analysis.ionization is IonizationClass.BASE else ()


def _domain_limitation(analysis: SolubilityAnalysis) -> tuple[str, ...]:
    """The ESOL domain warning as a limitation, or nothing."""
    return tuple(note for note in (analysis.domain_warning, analysis.open_shell_note) if note)


def _baseline_facts(analysis: SolubilityAnalysis) -> list[Fact]:
    """The value in every display unit, each tagged with its rendering, plus
    the category.

    **ALL THREE, ALWAYS, AND THE READER CHOOSES.** The unit used to be a
    calculation parameter that ordered these and demoted two to "advanced";
    changing it meant running the calculator again for numbers it had
    already computed. Now each is a fact tagged with its unit's key and the
    report declares the three renderings, so switching is a display choice
    with nothing recomputed -- and provably cannot move the model or the
    category, which carry no tag.
    """
    baseline = analysis.baseline_logs
    assert baseline is not None
    mw = analysis.molecular_weight
    mg_per_ml = logs_to_mg_per_ml(baseline, mw)
    aqueous = analysis.solvent.is_water

    # **THE ROW MUST NAME THE SOLVENT WHEN IT IS NOT WATER.** `baseline_logs`
    # already carries the Abraham shift, so an unqualified "intrinsic
    # solubility" row was reporting an ETHANOL number in an aqueous
    # calculation's wording. Found by rendering the panel; every test passed.
    if aqueous:
        heading = "Predicted intrinsic solubility"
        evidence = (
            "The model's own output, read as the neutral species' solubility. That reading "
            "is an added assumption, not something the model claims.",
        )
        limitations = _base_bias_limitation(analysis) + _domain_limitation(analysis)
    else:
        heading = f"Predicted solubility in {analysis.solvent.label}"
        evidence = (
            f"Aqueous baseline {analysis.estimate.logs0:.2f} logS moved by "
            f"{analysis.shift.log_shift:+.2f} via Abraham's solvation equation.",
            "Both the solvent coefficients and the solute descriptors are measured values; "
            "the AQUEOUS baseline is still a prediction, so its error carries through.",
        )
        limitations = _NON_AQUEOUS_ACCURACY_LIMITATIONS + _domain_limitation(analysis)
    facts = [
        _fact(
            f"{heading} ({unit_symbol(name)})",
            in_unit(baseline, name, mw), format_in_unit(baseline, name, mw),
            units=unit_symbol(name),
            evidence=evidence,
            limitations=limitations,
            rendering=UNIT_KEYS[name],
        )
        for name in DISPLAY_UNITS
    ]

    if not aqueous:
        # **THE THRESHOLDS ARE AQUEOUS AND SAYING SO IS THE WHOLE POINT.**
        # The vendor states Low/Moderate/High for INTRINSIC (aqueous)
        # solubility; they encode expectations about dissolution in the gut,
        # not about a compound's behaviour in ethanol. Classifying 52.81
        # mg/mL in ethanol as "High" would borrow an aqueous verdict's
        # authority for a different question -- the same mistake the BCS
        # screen is scoped against one function below, missed here until the
        # panel was rendered.
        #
        # Emitted as an explicit refusal rather than omitted: a MISSING row
        # reads as "not computed yet", where the point is that it does not
        # apply.
        return facts + [
            _fact(
                "Solubility category", "n/a", "Not applicable outside water",
                evidence=(
                    "The vendor's Low/Moderate/High thresholds are defined on INTRINSIC AQUEOUS "
                    "solubility. There is no published equivalent for other solvents, and "
                    "reusing the aqueous numbers would be inventing one.",
                ),
            )
        ]

    category = intrinsic_category(mg_per_ml)
    facts.append(
        _fact(
            "Solubility category", category.value, category.value,
            evidence=(
                f"the vendor's thresholds on INTRINSIC solubility: below "
                f"{LOW_MODERATE_BOUNDARY_MG_PER_ML} mg/mL Low, up to "
                f"{MODERATE_HIGH_BOUNDARY_MG_PER_ML} mg/mL Moderate, above it High.",
                f"Classified from {mg_per_ml:.4g} mg/mL.",
            ),
            limitations=_domain_limitation(analysis),
        )
    )
    return facts


def _ph_facts(analysis: SolubilityAnalysis, ph: float) -> list[Fact]:
    baseline = analysis.baseline_logs
    assert baseline is not None
    mw = analysis.molecular_weight
    if not analysis.solvent.is_water:
        # No pH LABEL at all, rather than a pH-labelled row carrying an
        # aqueous number's clothes.
        #
        # And NO ROW AT ALL, because `_baseline_facts` now names the solvent
        # itself. This used to emit a fourth row carrying the same number as
        # the three unit rows above it -- outside water there is no pH
        # adjustment, so "baseline" and "at pH" coincide exactly and the
        # panel repeated one value four times. Visible the moment it was
        # rendered; invisible to every test, which read labels rather than
        # asking whether two rows said the same thing.
        return []
    if not analysis.varies_with_ph:
        return [
            _fact(
                f"Predicted solubility at pH {ph:g}",
                in_unit(baseline, unit, mw), format_in_unit(baseline, unit, mw),
                units=unit_symbol(unit),
                evidence=("No ionizable centre, so solubility does not vary with pH.",),
                rendering=UNIT_KEYS[unit],
            )
            for unit in DISPLAY_UNITS
        ]
    if analysis.species_logs:
        value = ampholyte_logs_at_ph(
            analysis.species_logs, analysis.pkas, ph, molecular_weight=mw,
        )
        species = ", ".join(f"{logs:.2f}" for logs in analysis.species_logs)
        return [
            _fact(
                f"Predicted solubility at pH {ph:g}",
                in_unit(value, unit, mw), format_in_unit(value, unit, mw),
                units=unit_symbol(unit),
                rendering=UNIT_KEYS[unit],
                evidence=(
                    f"Species-weighted S = Σ α_j S0_j at pH {ph:g}: {value:.2f} logS. "
                    f"Species logS0 (fully protonated first): {species}.",
                    AMPHOLYTE_NOTE,
                ),
                limitations=(AMPHOLYTE_NOTE,),
            )
            for unit in DISPLAY_UNITS
        ]
    limit = analysis.limit
    adjustment = ph_adjustment(ph, analysis.pkas, analysis.is_acid, limit.log_units)
    value = baseline + adjustment.applied
    limitations = ()
    if adjustment.limited:
        limitations = (
            _SALT_LIMIT_NOTES[limit.kind].format(
                limit=limit.log_units, ceiling=MISCIBILITY_CEILING_MG_PER_ML
            )
            + f" Unlimited, Henderson-Hasselbalch asks for +{adjustment.uncapped:.2f}.",
        )
    return [
        _fact(
            f"Predicted solubility at pH {ph:g}",
            in_unit(value, unit, mw), format_in_unit(value, unit, mw),
            units=unit_symbol(unit),
            rendering=UNIT_KEYS[unit],
            evidence=(
                f"Baseline {baseline:.2f} logS raised by {adjustment.applied:.2f} for ionization "
                f"at pH {ph:g}.",
            ),
            limitations=limitations,
        )
        for unit in DISPLAY_UNITS
    ]


def _model_facts(
    analysis: SolubilityAnalysis,
    mol: Chem.Mol,
    admet_interpreter_path: str | None,
    compare: bool = True,
) -> list[Fact]:
    """The method chain, and the two models' disagreement when BOTH really
    produced a number.

    **NEVER A MANUFACTURED DELTA.** An unavailable sidecar is not a
    disagreement, and rendering it as one would invent a discrepancy
    between a number and nothing.
    """
    chain = _method_chain(
        analysis.estimate, analysis.resolution, analysis.solvent, analysis.ionization,
        analysis.molecular_weight,
    )
    facts = [
        _fact(
            "Method", list(chain), chain[0].split(": ", 1)[-1],
            category=FactCategory.IDENTITY, evidence=chain,
        )
    ]
    if not compare:
        return facts
    other = AQSOLDB if analysis.estimate.model == ESOL else ESOL
    path = admet_interpreter_path if other == AQSOLDB else None
    comparison = model_logs0(mol, other, path)
    if comparison.status is ModelStatus.AVAILABLE and comparison.logs0 is not None:
        delta = abs(comparison.logs0 - (analysis.baseline_logs or 0.0))
        facts.append(
            _fact(
                "Model disagreement", delta, f"{delta:.2f}", units="logS",
                detail=Detail.ADVANCED,
                evidence=(
                    f"{analysis.estimate.label}: {analysis.baseline_logs:.2f} logS",
                    f"{comparison.label}: {comparison.logs0:.2f} logS",
                    "Two models, neither selected as correct. A gap is a reason to measure.",
                ),
            )
        )
    return facts


def _gutmann_facts(solvent_key: str) -> list[Fact]:
    """Gutmann's donor and acceptor numbers for the chosen solvent.

    **THESE ARE FACTS ABOUT THE SOLVENT, NOT INPUTS TO THE CALCULATION.**
    Nothing here feeds the Abraham shift and nothing may: Abraham's
    coefficients are a fitted five-descriptor model, and folding a donor
    number into it would be inventing a relationship that no source here
    establishes. They are reported because "how strongly does this solvent
    donate?" is the question a reader has next, and this application
    already holds the answer.

    **DN AND AN ARE TWO SCALES AND ARE NEVER ONE ROW.** `chem/gutmann.py`
    records why at length: a solvent can be high in both (water 18.0/54.8)
    or high in one and nearly zero in the other (HMPA 38.8/10.6), so
    "the Gutmann number" is not a well-formed question. Two labelled facts,
    always -- a later tidy-up into a single "Gutmann" field would erase
    that distinction without breaking any numeric test, which is what
    `tests/test_gutmann_bridge.py` asserts against.
    """
    record = donicity_for(solvent_key)
    if record is None:
        return []

    facts: list[Fact] = []
    if record.donor_number is not None:
        facts.append(
            _fact(
                "Gutmann donor number (DN)",
                record.donor_number,
                f"{record.donor_number:.1f}",
                units="kcal/mol",
                basis=Basis.DETERMINISTIC,
                detail=Detail.ADVANCED,
                evidence=(
                    "-dH for the solvent's adduct with SbCl5, measured DILUTE in "
                    "1,2-dichloroethane (Gutmann 1976).",
                ),
                limitations=(
                    "A donor number says how strongly the solvent donates an electron "
                    "pair. It is not an input to the solubility model above.",
                ),
            )
        )
    if record.bulk_donicity is not None:
        facts.append(
            _fact(
                "Gutmann bulk donicity",
                record.bulk_donicity,
                f"{record.bulk_donicity:.1f}",
                units="kcal/mol",
                basis=Basis.DETERMINISTIC,
                detail=Detail.ADVANCED,
                evidence=(
                    'Measured "in the associated liquid" rather than dilute -- the '
                    "paper's own footnote a.",
                ),
                limitations=(
                    "A THIRD quantity, not a second reading of the donor number. Water "
                    "is 18.0 dilute and 33.0 bulk, a gap wider than the whole range "
                    "from benzene to acetonitrile.",
                ),
            )
        )
    if record.acceptor_number is not None:
        facts.append(
            _fact(
                "Gutmann acceptor number (AN)",
                record.acceptor_number,
                f"{record.acceptor_number:.1f}",
                basis=Basis.DETERMINISTIC,
                detail=Detail.ADVANCED,
                evidence=(
                    "From the 31P shift of Et3P=O on a two-point scale: hexane = 0, "
                    "SbCl5 in dichloroethane = 100. Dimensionless by construction.",
                ),
                limitations=(
                    "A separate scale from the donor number, not the other end of one. "
                    "HMPA is 38.8 DN against 10.6 AN.",
                ),
            )
        )
    return facts


def compute_solubility(
    mol: Chem.Mol,
    molecule_uuid: str,
    parameters: dict | None = None,
    interpreter_path: str | None = None,
    admet_interpreter_path: str | None = None,
) -> ReportResult:
    """Intrinsic solubility, the value at a chosen pH, the category, and an
    ICH M9 high-solubility screening estimate."""
    parameters = parameters or {}
    analysis = analyse_solubility(mol, parameters, interpreter_path, admet_interpreter_path)
    provenance = _provenance(analysis, parameters)
    if analysis.refusal or analysis.baseline_logs is None:
        return ReportResult(
            report_id="solubility",
            name="Solubility",
            category="solubility",
            molecule_uuid=molecule_uuid,
            cache_state=CacheState.FAILED,
            error=analysis.refusal or "No solubility model could be applied.",
            inapplicable=analysis.refusal_code in _INAPPLICABLE_REFUSALS,
            provenance=replace(
                provenance, parameters={**provenance.parameters, **_refusal_record(analysis)}
            ) if analysis.refusal_code else provenance,
        )

    ph = float(parameters.get("pH", DEFAULT_PH))
    ampholyte = analysis.ionization is IonizationClass.AMPHOLYTE
    ampholyte_note = _ampholyte_limitation(analysis)

    facts = _baseline_facts(analysis)
    if ampholyte and not analysis.varies_with_ph:
        # A ROW, FIRST, for the reason the ESOL warning below is one: a report-level limitation alone is easy to miss.
        facts.insert(0, _fact(
            "pH profile", "not computed (an ampholyte)",
            "Not computed: numeric pKa values and a protonation structure for each species are required",
            evidence=(ampholyte_note,) if ampholyte_note else (),
            detail=Detail.STANDARD,
        ))
    if analysis.domain_warning:
        # A ROW, FIRST, BECAUSE NOTHING ELSE IS READ. The warning is in the report's limitations, which the merged
        # reader pools with every other report's under one status line (the Substance report's note came first and
        # cut it off), and in tooltips, which nobody hovers. A row in the section the number is read from is the
        # one place it cannot be missed. Found by photographing the panel with every test green.
        facts.insert(0, _fact(
            "Baseline reliability", "ESOL runs high",
            "ESOL overpredicts for this molecule: too high on all ten compounds with these groups checked "
            "(by 0.4 to 5.4 log units)",
            evidence=(analysis.domain_warning,),
            detail=Detail.STANDARD,
        ))
    if analysis.open_shell_note:
        # A ROW, FIRST, for the reason the domain warning is one: the limitation sits under a status line and in tooltips, which are not read.
        low = analysis.open_shell_note == OPEN_SHELL_ESOL_NOTE
        facts.insert(0, _fact(
            "Baseline reliability", "ESOL runs low on radicals" if low else "not checked on radicals",
            "unpaired electrons: ESOL was 0.6 to 2.6 log units too low on the five stable nitroxides it was checked on"
            if low else "unpaired electrons: the baseline model was not checked on any radical",
            evidence=(analysis.open_shell_note,),
            detail=Detail.STANDARD,
        ))
    facts += _gutmann_facts(analysis.solvent.key)
    if not ampholyte or analysis.varies_with_ph:
        facts += _ph_facts(analysis, ph)
    facts += _model_facts(
        analysis, mol, admet_interpreter_path,
        compare=bool(parameters.get("compare_models", False)),
    )
    # **THE CURVE'S OWN FACT, NOW THAT THIS CALCULATOR DRAWS THE CURVE.**
    # `solubility_curve` was a second registration reporting the same nine
    # facts and the same points -- measured, identical -- and this was the
    # one thing it said that this did not. Empty outside water and empty
    # when nothing reached the cap, so a molecule that never saturates
    # gains no row.
    if analysis.baseline_logs is not None and analysis.solvent.is_water and analysis.varies_with_ph and not analysis.species_logs:
        facts += limit_facts(analysis, solubility_profile(analysis, parameters)[0])

    # **A FACT-LEVEL LIMITATION IS A TOOLTIP, AND A TOOLTIP IS NOT TELLING
    # ANYBODY.** `FactView._add_row` puts `fact.limitations` into the row's
    # tooltip; only `report.limitations` reaches the status line under the
    # panel. Both notes below started life fact-level, rendered correctly,
    # and were invisible on screen -- found by grabbing the panel, with
    # every test green. They are carried in BOTH places: on the fact for
    # the tooltip and the export, and here so they are actually read.
    limitations = [*((ampholyte_note,) if ampholyte_note else ()), *_domain_limitation(analysis), _BCS_NOTE]
    limitations.extend(_base_bias_limitation(analysis))
    if not analysis.solvent.is_water and analysis.shift is not None:
        limitations.extend(_NON_AQUEOUS_ACCURACY_LIMITATIONS)
    dose_mg = parameters.get("dose_mg")
    dose = float(dose_mg) if dose_mg not in (None, "") else None
    if ampholyte and not analysis.varies_with_ph:
        screen = BcsScreen.undetermined(
            BcsReason.PKAS_UNAVAILABLE if not analysis.pkas else BcsReason.AMPHOLYTE
        )
        window = None
    elif analysis.domain_warning:
        # A regulatory-shaped PASS built on a baseline known to run high is the one output here that could do
        # harm, so it is withheld; the number and its warning above are what is offered instead.
        screen = BcsScreen.undetermined(BcsReason.BASELINE_OUT_OF_DOMAIN)
        window = None
    elif analysis.open_shell_note:
        screen = BcsScreen.undetermined(BcsReason.OPEN_SHELL)
        window = None
    elif not analysis.solvent.is_water:
        # ICH M9 is a criterion about aqueous media. Reporting it for a
        # solubility in hexane would be a regulatory-shaped answer to a
        # question the regulation does not ask.
        screen = BcsScreen.undetermined(BcsReason.NON_AQUEOUS_SOLVENT)
        window = None
    else:
        window = evaluate_solubility_window(
            analysis.baseline_logs, analysis.pkas, analysis.is_acid, analysis.ionization,
            # The DISPLAYED minimum honours the bound; the verdict does not
            # read it at all (see `bcs_high_solubility_screen`).
            limit=analysis.limit.log_units,
            species_logs=analysis.species_logs or None,
            molecular_weight=analysis.molecular_weight,
        )
        screen = bcs_high_solubility_screen(window, dose, analysis.molecular_weight)

    evidence = [
        f"ICH M9 window pH {BCS_PH_LOW}-{BCS_PH_HIGH}, {BCS_VOLUME_ML:g} mL.",
        "Status: model-based, not experimental.",
    ]
    if screen.minimum_mg_per_ml is not None:
        evidence.append(
            f"Lowest predicted solubility in the window: {screen.minimum_mg_per_ml:.4g} mg/mL "
            f"at pH {screen.minimum_ph:g}."
        )
    if screen.dose_number is not None:
        evidence.append(f"Dose number Do = {screen.dose_number:.3g} (high solubility needs Do <= 1).")
    if screen.dose_number_high is not None and screen.dose_number_low is not None:
        # The sandwich the verdict rests on, shown rather than implied --
        # a reader who sees only "PASS" cannot tell a comfortable margin
        # from one that turned on the adjustment safeguard.
        evidence.append(
            f"Bounded: Do is between {screen.dose_number_low:.3g} (solubility ceiling, "
            f"uncapped ionization) and {screen.dose_number_high:.3g} (floor, the neutral "
            f"species alone). The verdict uses whichever side settles it."
        )
    facts.append(
        _fact(
            "BCS high-solubility screening estimate",
            screen.outcome.value, screen.display,
            category=FactCategory.REGULATORY,
            evidence=tuple(evidence),
            limitations=(_BCS_NOTE,),
        )
    )

    # THE REPORT DECLARES THE CURVE, so every surface that renders a
    # report draws it -- the Properties panel, the merged-results window,
    # a batch detail. The `solubility_curve` calculator is a DIFFERENT
    # registration with its own dialog, so this duplicates nothing.
    chart = solubility_chart(analysis, parameters)
    return ReportResult(
        report_id="solubility",
        name="Solubility",
        category="solubility",
        molecule_uuid=molecule_uuid,
        facts=tuple(facts),
        charts=() if chart is None else (chart,),
        renderings=SOLUBILITY_RENDERINGS,
        assumptions=_method_chain(
            analysis.estimate, analysis.resolution, analysis.solvent, analysis.ionization,
            analysis.molecular_weight,
        ),
        limitations=tuple(limitations),
        provenance=replace(
            provenance, parameters={**provenance.parameters, "caveat": ampholyte_note}
        ) if ampholyte_note else provenance,
    )


def solubility_profile(
    analysis, parameters: dict | None = None, unit: str = LOG_S
) -> tuple[list[float], dict[str, list[float]]]:
    """The pH grid and the solubility series on it, in ONE place.

    Two things draw this curve now -- the `solubility_curve` calculator's
    own `PhCurveResult` and the `solubility` report's declared chart --
    and two builders would be two chances for the picture in one surface
    to disagree with the picture in the other.

    **THE CURVE HONOURS THE SAME BOUND THE FACTS DESCRIBE**, which is the
    reason `limit.log_units` is threaded in rather than defaulted. Caught
    by rendering it: the facts said "limited at +3.0 logS" while the
    chart climbed to 1.8e8 mg/mL, because one call site had not been
    given the resolved limit. A fact and a picture disagreeing is worse
    than either being wrong alone.
    """
    parameters = parameters or {}
    # THE UNIT IS AN ARGUMENT, never read out of `parameters` any more: it
    # stopped being a calculation parameter when every unit started being
    # declared. A stored request still carrying "unit" is ignored here.
    if unit not in DISPLAY_UNITS:
        unit = LOG_S
    grid = ph_grid_from(parameters)
    if analysis.species_logs:
        values = [
            ampholyte_logs_at_ph(
                analysis.species_logs, analysis.pkas, ph,
                molecular_weight=analysis.molecular_weight,
            )
            for ph in grid
        ]
    else:
        values = profile(
            analysis.baseline_logs,
            grid,
            analysis.pkas,
            analysis.is_acid,
            analysis.limit.log_units,
        )
    label = f"Solubility ({unit_symbol(unit)})"
    return grid, {label: [in_unit(v, unit, analysis.molecular_weight) for v in values]}


def limit_facts(analysis, grid) -> list:
    """Whether the pH adjustment hit its cap, and at how many points.

    **IT IS A FACT ABOUT THE GRID, WHICH IS WHY IT LIVES BESIDE THE
    CHART.** "reached at 12 of 57 sampled pH values" is only meaningful
    against the range that was sampled, so it belongs with whatever drew
    the curve rather than with the intrinsic scalar.

    Shared rather than duplicated: `Solubility` and the curve it now draws
    itself both report it, and two copies of this block would be two
    chances for the wording and the cap to drift -- which is the merge's
    whole point.
    """
    if not grid:
        return []
    limit = analysis.limit
    limited = [
        v
        for v in (
            ph_adjustment(p, analysis.pkas, analysis.is_acid, limit.log_units) for p in grid
        )
        if v.limited
    ]
    if not limited:
        return []
    notes = (
        _SALT_LIMIT_NOTES[limit.kind].format(
            limit=limit.log_units, ceiling=MISCIBILITY_CEILING_MG_PER_ML
        ),
    )
    # TWO FACTS, because they are two quantities with two units. One fact
    # read "+0.9 logS, reached at 10 of 57 sampled pH values" in its value
    # and "logS" in its units, and `value_with_units` put the unit after the
    # sentence: "... sampled pH values logS".
    return [
        _fact(
            f"Adjustment limit ({limit.kind.value})",
            limit.log_units,
            f"+{limit.log_units:.1f}",
            units="logS",
            limitations=notes,
        ),
        _fact(
            "Adjustment limit reached",
            len(limited),
            f"at {len(limited)} of {len(grid)} sampled pH values",
            limitations=notes,
        ),
    ]


def solubility_chart(analysis, parameters: dict | None = None):
    """The solubility profile as a declared chart, or None.

    **NONE OUTSIDE WATER, AND NONE WITHOUT A BASELINE.** pH is an aqueous
    concept, so there is no curve to draw in ethanol -- the report says so
    in words and must not also draw a picture contradicting it. A refused
    analysis has no numbers at all.

    `x_descending=False`: pH increases left to right. NMR's descending
    convention is specific to chemical shift and would be actively wrong
    for a titration curve.
    """
    from openchem.domain.report import LineChartAnnotation, LineRendering, LineSeries

    if analysis.refusal or analysis.baseline_logs is None or not analysis.solvent.is_water:
        return None
    if analysis.ionization is IonizationClass.AMPHOLYTE and not analysis.species_logs:
        return None
    renderings = []
    for unit in DISPLAY_UNITS:
        grid, series = solubility_profile(analysis, parameters, unit)
        if not grid or not series:
            return None
        # ONE SERIES NAME FOR EVERY UNIT: the name is what a rendering must
        # keep, and "Solubility (mg/mL)" in one and "Solubility (log mol/L)"
        # in another would read to `rendering_state` as a different curve.
        # The unit lives in the axis label, where it belongs.
        renderings.append(
            LineRendering(
                key=UNIT_KEYS[unit],
                series=tuple(
                    LineSeries(points=tuple(zip(grid, values)), name="Solubility")
                    for values in series.values()
                ),
                y_label=next(iter(series)),
            )
        )
    default = renderings[0]
    return LineChartAnnotation(
        series=default.series,
        x_label="pH",
        y_label=default.y_label,
        renderings=tuple(renderings),
        x_descending=False,
        # **THE NEUTRAL CASE IS SAID, NOT LEFT TO THE FLAT LINE.** A
        # molecule with no ionizable centre genuinely does not vary with
        # pH, and a flat line alone reads as a broken calculation. The
        # retired `solubility_curve` carried this in its result NAME; the
        # chart title is where it lives now, because a report's name is the
        # calculator's and cannot vary per molecule.
        title=(
            "Solubility vs pH - no ionizable centre, so it does not vary"
            if analysis.ionization is IonizationClass.NEUTRAL
            else "Solubility vs pH"
        ),
        caption=(
            "Calculated from the intrinsic value and the pKa set, bounded by the "
            "salt limit the facts describe. The report's limitations carry the model "
            "and its caveats in full."
        ),
    )


# `compute_solubility_curve` was here, and was retired into
# `compute_solubility` in stage 3.
#
# **THE TWO REPORTED THE SAME THING.** Measured on aspirin: nine of ten
# facts identical, the curve points identical, and the scalar already
# honoured `ph_min`/`ph_max`/`ph_step` -- passing them moved its chart to
# exactly what this returned for the same range. The one fact it added is
# `limit_facts`, which both called by the end.
#
# Deleted rather than kept, because nothing in the application reached it
# once the registration went: a function only its own tests can call is the
# "shipped is not reachable" shape this repository has recorded four times.
# `solubility_profile` and `solubility_chart` are the curve engine and are
# reached from `compute_solubility`.


