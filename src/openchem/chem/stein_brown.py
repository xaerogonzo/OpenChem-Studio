"""Normal boiling point by Stein and Brown 1994 group contribution.

`[source:stein1994]` -- *J. Chem. Inf. Comput. Sci.* 1994, **34**, 581-587.

    Tb        = 198.2 + sum(ni * gi)                         Eq. 1
    Tb(corr)  = Tb - 94.84 + 0.5577 Tb - 0.0007705 Tb^2     Eq. 2, Tb <= 700 K
              = Tb + 282.7 - 0.5209 Tb                      Eq. 2, Tb >  700 K

The table is `data/stein_brown_groups.json`: 85 groups, the Delta Tb column
of Table 1, transcribed from a 300 dpi render of `stein1994.pdf` (the OCR
layer garbles the table). Table 1 also prints Delta theta and Delta Pc; those
are not shipped. This is a boiling-point method, not a second Joback table.

**NOT A 42ND JOBACK ROW.** Joback and Reid 1987 stays 41 groups and eleven
properties, including its refusal of a ring tertiary amine. Stein-Brown has
`>Nr-` (32.77 K) next to `>N-` (25.78 K). Mapping the ring atom onto Joback's
non-ring row remains forbidden there.

The paper has no molecule walked through the equations. Benzene is 6 x aaCH
from Table 1, which is an identity of the table plus eq 1/2, not a printed
example.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Any

from rdkit import Chem

from openchem.chem.group_contribution import (
    build_patterns,
    claim_groups,
    describe_uncovered,
)
from openchem.chem.open_shell import OPEN_SHELL_GROUP_NOTE, has_unpaired_electrons
from openchem.domain.common import TOTAL, CacheState, Provenance, decline_total
from openchem.domain.report import Fact, FactCategory, ReportResult
from openchem.domain.structure_issue import Basis

#: DECLARED USER-FACING. `tests/test_calculator_reachability.py` fails if
#: nothing a user can press reaches this module.
USER_FACING_PROVIDER = (
    "Stein and Brown group contributions, through the "
    "'Boiling Point (Stein-Brown)' calculator"
)

#: Transcribed Table 1, Delta Tb only.
_DATA = Path(__file__).parent / "data" / "stein_brown_groups.json"

#: Eq. 1 intercept, p582.
TB_INTERCEPT = 198.2
#: Eq. 2 switches at 700 K (the uncorrected Tb).
CORR_SWITCH_K = 700.0
#: Eq. 2, Tb <= 700 K: additive offset.
CORR_LOW_OFFSET = -94.84
#: Eq. 2, Tb <= 700 K: linear coefficient on Tb.
CORR_LOW_LINEAR = 0.5577
#: Eq. 2, Tb <= 700 K: quadratic coefficient on Tb^2.
CORR_LOW_QUAD = 0.0007705
#: Eq. 2, Tb > 700 K: additive offset.
CORR_HIGH_OFFSET = 282.7
#: Eq. 2, Tb > 700 K: coefficient subtracted as 0.5209 Tb.
CORR_HIGH_LINEAR = 0.5209

#: Table 2: mean absolute error on the Aldrich fitting set, kelvin.
PAPER_MAE_ALDRICH_K = 15.5
#: Table 2: mean absolute error on the HODOC holdout, kelvin.
PAPER_MAE_HODOC_K = 20.4


class SteinBrownRefusal(Enum):
    """Why Stein-Brown does not apply to this structure."""

    NOT_A_STRUCTURE = "the structure could not be read"
    NOT_A_PURE_COMPONENT = "more than one disconnected fragment"
    CHARGED = "the structure carries a net formal charge"
    OPEN_SHELL = "the structure carries unpaired electrons"
    NO_HEAVY_ATOMS = "the structure has no heavy atoms"
    UNCOVERED_ATOM = "an atom belongs to no Stein-Brown group"


# ---------------------------------------------------------------------------
# The patterns
# ---------------------------------------------------------------------------
#
# `[#6]`/`[#7]` rather than `C`/`N`: SMARTS uppercase organic symbols match
# aliphatic atoms only. `x` is the aromatic-bond count, which is how aaCH
# (x2, H1), aaC- (x2, H0) and aaaC (x3, H0) are told apart.
#
# Order is specificity: combined groups before the atoms they contain, then
# aromatic / 1-2-3 / ring before the leftover aliphatic form.

#: SMARTS in priority order: (group id, pattern, why). Several patterns may
#: share an id (nitro in both drawings).
_SPEC: tuple[tuple[str, str, str], ...] = (
    ("-NO2", "[NX3](=[OX1])=[OX1]", "nitro, hypervalent form"),
    ("-NO2", "[NX3+](=[OX1])[OX1-]", "nitro, charge-separated form"),
    (">SO2", "[#16X4](=[OX1])(=[OX1])", "sulfone: S and both oxygens"),
    (">SO", "[#16X3]=[OX1]", "sulfoxide: S and its =O"),
    (">PO-", "[#15X4]=[OX1]", "phosphine oxide: P and its =O"),
    (">CrS", "[#6X3;R]=[SX1]", "ring thioketone: C and =S"),
    (">CS", "[#6X3]=[SX1]", "thioketone: C and =S"),
    (">NNO", "[#7X3][#7X2]=[OX1]", "nitrosamine: N, N and =O"),
    (">NOH", "[#7X3][OX2H1]", "hydroxylamine: N and OH"),
    ("-OOH", "[OX2H0][OX2H1]", "hydroperoxide: both oxygens"),
    ("-C(O)OH", "[CX3](=[OX1])[OX2H1]", "carboxylic acid: C, =O and OH"),
    ("-C(O)NH2", "[CX3](=[OX1])[NX3H2]", "primary amide"),
    ("-Cr(O)NrH-", "[CX3;R](=[OX1])[NX3H1;R]", "lactam NH: ring C and ring N, plus =O"),
    ("-C(O)NH-", "[CX3](=[OX1])[NX3H1]", "secondary amide"),
    ("-Cr(O)Nr<", "[CX3;R](=[OX1])[NX3H0;R]", "lactam tertiary: ring C and ring N, plus =O"),
    ("-C(O)N<", "[CX3](=[OX1])[NX3H0]", "tertiary amide"),
    ("-Cr(O)Or-", "[CX3;R](=[OX1])[OX2H0;R]", "lactone: ring C and ring O, plus =O"),
    ("-C(O)O-", "[CX3](=[OX1])[OX2H0]", "ester: C, =O and bridging O"),
    ("-CHO", "[#6X3H1]=[OX1]", "aldehyde: C and =O"),
    (">CrO", "[#6X3H0;R]=[OX1]", "ring ketone: C and =O"),
    (">CO", "[#6X3H0;!R]=[OX1]", "ketone: C and =O"),
    ("phi-CN", "[#6X2;$([#6]c)]#[NX1]", "nitrile on an aromatic carbon"),
    ("-CN", "[#6X2]#[NX1]", "nitrile"),
    ("-Nr=CrRNrH-", "[#7aX2H0][#6aX3][#7aX3H1]", "imidazole-like Nr=C-NrH"),
    ("=NrNrH-", "[#7aX2H0][#7aX3H1]", "pyrazole-like ring N=NH"),
    ("-N=NNH-", "[#7X2H0]=[#7X2H0][#7X3H1]", "triazene: three nitrogens"),
    ("-N=N-", "[#7X2H0]=[#7X2H0]", "azo: both nitrogens"),
    ("-NO", "[#7X2]=[OX1]", "nitroso: N and =O"),
    ("phi-OH", "[OX2H1;$([OX2H1]c)]", "hydroxyl on an aromatic carbon"),
    ("3-OH", "[OX2H1;$([OX2H1][#6X4H0])]", "hydroxyl on a tertiary carbon"),
    ("2-OH", "[OX2H1;$([OX2H1][#6X4H1])]", "hydroxyl on a secondary carbon"),
    ("1-OH", "[OX2H1;$([OX2H1][#6X4H2]),$([OX2H1][#6X4H3])]", "hydroxyl on a primary carbon"),
    ("-OH", "[OX2H1]", "hydroxyl on a non-carbon"),
    ("-Or-", "[OX2H0;R]", "ether oxygen in a ring"),
    ("-O-", "[OX2H0;!R]", "ether oxygen"),
    ("phi-NH2", "[#7X3H2;$([#7]c)]", "aniline nitrogen"),
    ("-NH2", "[#7X3H2]", "primary amine"),
    (">NrH", "[#7X3H1;R]", "secondary amine in a ring, pyrrole included"),
    (">NH", "[#7X3H1;!R]", "secondary amine"),
    (">Nr-", "[#7X3H0;R]", "tertiary amine in a ring"),
    (">N-", "[#7X3H0;!R]", "tertiary amine"),
    ("aaN", "[#7aX2H0]", "pyridine-like aromatic nitrogen"),
    ("=NH", "[#7X2H1]", "imine NH"),
    ("=Nr-", "[#7X2H0;R]", "ring imine nitrogen"),
    ("=N-", "[#7X2H0;!R]", "imine nitrogen"),
    ("phi-SH", "[#16X2H1;$([#16]c)]", "thiol on an aromatic carbon"),
    ("-SH", "[#16X2H1]", "thiol"),
    ("-Sr-", "[#16X2H0;R]", "thioether in a ring, thiophene included"),
    ("-S-", "[#16X2H0;!R]", "thioether"),
    ("phi-F", "[F;$([F]c)]", "fluorine on an aromatic carbon"),
    ("-F", "[F]", "fluorine"),
    ("phi-Cl", "[Cl;$([Cl]c)]", "chlorine on an aromatic carbon"),
    ("3-Cl", "[Cl;$([Cl][#6X4H0])]", "chlorine on a tertiary carbon"),
    ("2-Cl", "[Cl;$([Cl][#6X4H1])]", "chlorine on a secondary carbon"),
    ("1-Cl", "[Cl;$([Cl][#6X4H2]),$([Cl][#6X4H3])]", "chlorine on a primary carbon"),
    ("-Cl", "[Cl]", "chlorine on a non-carbon"),
    ("phi-Br", "[Br;$([Br]c)]", "bromine on an aromatic carbon"),
    ("-Br", "[Br]", "bromine"),
    ("phi-I", "[I;$([I]c)]", "iodine on an aromatic carbon"),
    ("-I", "[I]", "iodine"),
    ("-PH2", "[#15X3H2]", "primary phosphine"),
    (">PH", "[#15X3H1]", "secondary phosphine"),
    (">P-", "[#15X3H0]", "tertiary phosphine"),
    (">SiH-", "[#14X3H1]", "silane SiH"),
    (">Sir<", "[#14X4H0;R]", "quaternary silicon in a ring"),
    (">Si<", "[#14X4H0;!R]", "quaternary silicon"),
    (">B-", "[#5X3]", "trigonal boron"),
    ("-Se-", "[#34X2]", "divalent selenium"),
    (">Sn<", "[#50X4]", "quaternary tin"),
    ("-CH3", "[#6X4H3]", "methyl"),
    (">CrH2", "[#6X4H2;R]", "sp3 CH2 in a ring"),
    (">CH2", "[#6X4H2;!R]", "sp3 CH2"),
    (">CrH-", "[#6X4H1;R]", "sp3 CH in a ring"),
    (">CH-", "[#6X4H1;!R]", "sp3 CH"),
    (">Cr<", "[#6X4H0;R]", "sp3 quaternary carbon in a ring"),
    (">C<", "[#6X4H0;!R]", "sp3 quaternary carbon"),
    ("=CH2", "[#6X3H2]", "terminal alkene CH2"),
    ("aaCH", "[#6a;x2;H1]", "aromatic CH"),
    ("aaaC", "[#6a;x3;H0]", "fused aromatic carbon (three aromatic bonds)"),
    ("aaC-", "[#6a;x2;H0]", "substituted aromatic carbon"),
    ("=CrH-", "[#6X3H1;R;!a]", "sp2 CH in a non-aromatic ring"),
    ("=CH-", "[#6X3H1;!R]", "sp2 CH"),
    ("=Cr<", "[#6X3H0;R;!a]", "sp2 substituted carbon in a non-aromatic ring"),
    ("=C<", "[#6X3H0;!R]", "sp2 substituted carbon"),
    ("#CH", "[#6X2H1;$([#6X2]#*)]", "terminal alkyne CH"),
    ("#C-", "[#6X2H0;$([#6X2]#*)]", "internal alkyne carbon"),
)

#: How many heavy atoms each multi-atom group IS. Default for the rest is 1.
GROUP_ATOM_COUNT = {
    "-NO2": 3,
    ">SO2": 3,
    ">SO": 2,
    ">PO-": 2,
    ">CrS": 2,
    ">CS": 2,
    ">NNO": 3,
    ">NOH": 2,
    "-OOH": 2,
    "-C(O)OH": 3,
    "-C(O)NH2": 3,
    "-Cr(O)NrH-": 3,
    "-C(O)NH-": 3,
    "-Cr(O)Nr<": 3,
    "-C(O)N<": 3,
    "-Cr(O)Or-": 3,
    "-C(O)O-": 3,
    "-CHO": 2,
    ">CrO": 2,
    ">CO": 2,
    "phi-CN": 2,
    "-CN": 2,
    "-Nr=CrRNrH-": 3,
    "=NrNrH-": 2,
    "-N=NNH-": 3,
    "-N=N-": 2,
    "-NO": 2,
}


@lru_cache(maxsize=1)
def _table() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def groups() -> dict[str, dict]:
    return {g["id"]: g for g in _table()["groups"]}


@lru_cache(maxsize=1)
def _patterns() -> tuple[tuple[str, Chem.Mol, str], ...]:
    return build_patterns(_SPEC, set(groups()), GROUP_ATOM_COUNT, "Stein-Brown")


@dataclass(frozen=True)
class Fragmentation:
    """One molecule decomposed into Stein-Brown groups, or why it could not be."""

    counts: dict[str, int] = field(default_factory=dict)
    refusal: SteinBrownRefusal | None = None
    detail: str = ""

    @property
    def applicable(self) -> bool:
        return self.refusal is None

    def total_tb(self) -> float:
        table = groups()
        return sum(n * table[group_id]["tb"] for group_id, n in self.counts.items())


def fragment(mol: Chem.Mol | None) -> Fragmentation:
    """Decompose a structure into Stein-Brown groups. Refuses rather than approximating."""
    if mol is None or mol.GetNumAtoms() == 0:
        return Fragmentation(refusal=SteinBrownRefusal.NOT_A_STRUCTURE)

    try:
        working = Chem.RemoveHs(Chem.Mol(mol))
    except Exception:
        return Fragmentation(refusal=SteinBrownRefusal.NOT_A_STRUCTURE)

    if working.GetNumHeavyAtoms() == 0:
        return Fragmentation(refusal=SteinBrownRefusal.NO_HEAVY_ATOMS)

    if len(Chem.GetMolFrags(working)) > 1:
        return Fragmentation(refusal=SteinBrownRefusal.NOT_A_PURE_COMPONENT)

    if Chem.GetFormalCharge(working) != 0:
        return Fragmentation(refusal=SteinBrownRefusal.CHARGED)

    if has_unpaired_electrons(working):
        return Fragmentation(refusal=SteinBrownRefusal.OPEN_SHELL)

    walk = claim_groups(working, _patterns())
    if not walk.complete:
        return Fragmentation(
            refusal=SteinBrownRefusal.UNCOVERED_ATOM,
            detail=describe_uncovered(working, walk.uncovered),
        )
    return Fragmentation(counts=walk.counts)


def uncorrected_boiling_point(f: Fragmentation) -> float | None:
    """Eq. 1. None when the structure was refused."""
    if not f.applicable:
        return None
    return TB_INTERCEPT + f.total_tb()


def correct_boiling_point(tb: float) -> float:
    """Eq. 2, the nonlinear correction on the Eq. 1 sum."""
    if tb <= CORR_SWITCH_K:
        return tb + CORR_LOW_OFFSET + CORR_LOW_LINEAR * tb - CORR_LOW_QUAD * tb * tb
    return tb + CORR_HIGH_OFFSET - CORR_HIGH_LINEAR * tb


def boiling_point(f: Fragmentation) -> float | None:
    """Eq. 1 then eq. 2. The number the calculator reports."""
    raw = uncorrected_boiling_point(f)
    if raw is None:
        return None
    return correct_boiling_point(raw)


def refusal_text(f: Fragmentation) -> str:
    if f.refusal is None:
        return ""
    text = f.refusal.value
    if f.refusal is SteinBrownRefusal.OPEN_SHELL:
        text += ". " + OPEN_SHELL_GROUP_NOTE.format(method="Stein and Brown's")
    if f.detail:
        text += f" -- {f.detail}"
    if f.refusal is SteinBrownRefusal.UNCOVERED_ATOM:
        text += (
            ". Stein and Brown tabulate 85 groups for boiling point; an atom in none of "
            "them has no increment, so there is no sum rather than a partial one."
        )
    return text


def _display(value: float, places: int) -> str:
    return f"{value:.{places}f}"


def compute_stein_brown(
    mol: Chem.Mol, molecule_uuid: str, parameters: dict[str, Any] | None = None
) -> ReportResult:
    """Corrected normal boiling point, or a named refusal."""
    parameters = parameters or {}
    places = int(parameters.get("decimal_places", 1))

    f = fragment(mol)
    provenance = Provenance(
        created_by="core",
        method="stein_brown_1994",
        parameters={
            "decimal_places": places,
            "groups": dict(sorted(f.counts.items())) if f.applicable else None,
            "refusal": f.refusal.name if f.refusal else None,
            "uncorrected_tb_k": uncorrected_boiling_point(f),
            TOTAL: decline_total(
                "One boiling point. Nothing here sums to anything else."
            ),
        },
    )

    if not f.applicable:
        return ReportResult(
            report_id="stein_brown_tb",
            name="Boiling Point (Stein-Brown)",
            category="thermophysical",
            molecule_uuid=molecule_uuid,
            cache_state=CacheState.FAILED,
            error=refusal_text(f),
            inapplicable=True,
            provenance=provenance,
        )

    raw = uncorrected_boiling_point(f)
    corr = boiling_point(f)
    assert raw is not None and corr is not None
    decomposition = ", ".join(f"{n}x {g}" for g, n in sorted(f.counts.items()))
    branch = (
        f"Eq. 2, uncorrected Tb {raw:.2f} K is at most {CORR_SWITCH_K:.0f} K."
        if raw <= CORR_SWITCH_K
        else f"Eq. 2, uncorrected Tb {raw:.2f} K is above {CORR_SWITCH_K:.0f} K."
    )
    facts = (
        Fact(
            category=FactCategory.STRUCTURE,
            label="Boiling point (normal, Stein-Brown)",
            value=corr,
            display_value=_display(corr, places),
            units="K",
            source="stein_brown_tb",
            basis=Basis.HEURISTIC,
            evidence=(
                "Eq. 1 then eq. 2 of Stein and Brown 1994.",
                branch,
            ),
            limitations=(
                f"The paper's own mean absolute error is {PAPER_MAE_ALDRICH_K} K "
                f"on its Aldrich fitting set and {PAPER_MAE_HODOC_K} K on the "
                "HODOC holdout. That is a mean, not a bound: the error tail is long.",
            ),
        ),
        Fact(
            category=FactCategory.STRUCTURE,
            label="Uncorrected group sum (eq. 1)",
            value=raw,
            display_value=_display(raw, places),
            units="K",
            source="stein_brown_tb",
            basis=Basis.HEURISTIC,
            evidence=("198.2 K plus the Table 1 Delta Tb increments.",),
        ),
        Fact(
            category=FactCategory.STRUCTURE,
            label="Group decomposition",
            value=decomposition,
            display_value=decomposition,
            source="stein_brown_tb",
            basis=Basis.DETERMINISTIC,
        ),
    )
    return ReportResult(
        report_id="stein_brown_tb",
        name="Boiling Point (Stein-Brown)",
        category="thermophysical",
        molecule_uuid=molecule_uuid,
        facts=facts,
        limitations=(
            "Group contribution, not measurement. Stein-Brown estimates the "
            "normal boiling point only; it is not Joback, and it does not fill "
            "Joback's other ten properties.",
            "The paper notes larger errors on perfluorinated compounds and a "
            "long outlier tail. Two structures with the same group count get "
            "the same answer.",
        ),
        provenance=provenance,
    )
