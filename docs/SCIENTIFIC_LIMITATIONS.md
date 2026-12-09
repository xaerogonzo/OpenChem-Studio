# Scientific limitations

What each prediction can and cannot tell you.

This page exists because a chemistry application that reports a number to two
decimal places invites more trust than the number has earned. Nothing here is
a disclaimer in the legal sense — each entry is a specific, known property of
a specific method, and most of them are already documented in the module that
implements it. This is the consolidated version.

The general rule: **a value with a confidence label is more useful than a
value without one**, and the app labels predictions `empirical` or
`ab_initio` wherever it has a basis to state which.

---

<!-- help:limits-nmr -->
## NMR shift prediction

Three predictors, three different failure modes.

**The HOSE-code lookup is empirical and environment-matched.** It answers
"what shift do atoms in environments like this one usually have", not "what
shift does this atom have". It is excellent where the environment is well
represented (measured 1.12 ppm MAE) and poor where it is not (10.00 ppm).
That is why every atom carries its band, and why the band is not cosmetic —
it is the number the hybrid selects on.

It is also **solvent-blind**. The underlying measurements were made in
various solvents and are pooled.

**The ORCA path is ab initio but conformer-dependent.** A shift is computed
for the geometry you give it. For a flexible molecule, one MMFF conformer is
a poor model of what a real sample is doing. This was tested directly on
quinine: Boltzmann averaging over conformers moved MAE only 4.30 → 4.27 ppm,
so conformer choice is *not* a general fix — but for individual atoms around
a flexible hinge it matters a great deal.

Computed shieldings are also systematically stretched relative to experiment
by an amount depending on functional, basis, geometry and solvent, which is
why calibration against reference compounds exists rather than a simple TMS
subtraction.

**The hybrid selects; it does not average.** For each atom it picks the
source with the lower expected error and records which one won and by how
much the two disagreed. It cannot make a good prediction out of two bad
ones, and a large `disagreement_ppm` is a flag to go and look, not a
resolved conflict.

**Multiplicities are first-order.** The n+1 rule over adjacent
non-equivalent protons. Real spectra show second-order patterns the rule
cannot produce, and where coupling is to more than one distinct group the
app reports `m` rather than inventing a letter.

**Diastereotopic protons are split structurally, not numerically.** The app
can determine that two geminal protons are inequivalent; it cannot supply
the two different shifts, because the predictor behind it does not
distinguish them. Both signals appear at the same shift. The inequivalence
is a fact; the two numbers would be an invention.

---

## Naming

**The deterministic engine is exact where it succeeds and silent where it
does not.** Every generated name is parsed back with OPSIN before display,
so a name that reaches you round-tripped. That is a strong check, and it is
not a completeness guarantee: structures the engine cannot name produce no
name rather than a wrong one.

**Tautomers are the known ambiguity.** Canonical SMILES does not normalise
tautomers; InChI does. A name can be correct while its round-trip lands on a
different tautomer of the same compound — metformin is the worked example.
The benchmark classes these separately and counts them as successes only
when both a canonical-tautomer match and an InChIKey match agree.
Explicit hydrogens on a stereo carbon (how the 2D editor writes a wedge to H)
are not a tautomer: the checker folds them away before comparing, so a
morphinan drawn that way is a match, not the tautomer note.

**PubChem lookups are exact but only for known compounds**, and require
network. They are never silently blended with a generated name: every name
carries its source and whether it is `exact`, `derived` or `parsed`.

---

<!-- help:limits-docking -->
## Docking

**Vina's score is not a binding free energy.** It is an empirical scoring
function tuned to rank poses. Treat the numbers as an ordering, not as
ΔG. Comparing scores between different receptors is especially unsafe.

**A score from a misplaced box looks exactly like a score from a good
one.** This is the failure mode most likely to produce a confidently wrong
answer, because nothing about the output indicates anything went wrong.
Measured on a real run: four tryptamines docked against 5-HT2A (6WGT) with
the search box left at the origin, **55.1 Å from where LSD actually
binds**. The box still clipped 139 receptor atoms, so it was not empty and
was not refused; all four returned nine poses with affinities of −5.5 to
−4.3 kcal/mol, and all four landed within 0.35 kcal/mol of each other —
because a non-specific patch of protein surface mostly measures ligand
size. The panel now places the box on the annotated site and reports the
distance before each run, but the general point stands: **check where the
box is before believing a score**, and treat a set of near-identical scores
across different ligands as a symptom rather than a result.

**The receptor is rigid.** No induced fit, no side-chain flexibility. A
ligand that would fit a real, breathing protein can be rejected by a frozen
one.

**Poses are not affinities**, and a redocking benchmark cannot show
otherwise. The measured 0.16–0.71 Å centroid displacements (plus one
2.5 Å outlier that is reported rather than hidden) say the search finds
the right *pocket* for ligands that came out of that pocket. They say
nothing about a novel ligand's real affinity.

**Good poses, weak ranking — and they are separate abilities.** This is the
single most useful thing to know about the tool, and it is measured rather
than asserted. CASF-2016 ([source:su2019]) evaluates scoring functions on
four *distinct* abilities and places Vina on opposite sides of two of them:
strong at **docking power** (finding the right pose — success rates "close
to 90%") and among the "not-so-good scoring functions in the scoring/ranking
power tests". A second study reaches the same split from another direction
([source:agboola2026]): across eleven targets, ranking barely degraded
between a site-directed and a whole-protein box (ROC-AUC 0.69 → 0.62) while
correct placement collapsed (96% → 48%), and the two were **uncorrelated**
(Pearson r = −0.03).

So: **trust the pose more than the ordering.** A set of close analogues
scoring within a few tenths of a kcal/mol is the expected behaviour of this
scoring function, not a finding about those molecules — and no amount of
extra search effort changes it, because it is the scoring function rather
than the sampling. Do not present such a spread to anyone as a ranking.

**Measured here, on 5C1M at exhaustiveness 25:** changing only the random
seed moves the reported affinity of *one* molecule by 0.06 kcal/mol
(−8.79 / −8.79 / −8.73, three seeds). Three *different* fentanyl analogues
reported to us spanned 0.13 kcal/mol. So the difference between those
molecules was roughly twice the search's own scatter on a single one — which
is not a margin any ordering should rest on.

**Pinning the seed is NOT enough, and this document said it was.** The
sentence here used to end "Pin the seed before comparing two ligands at all,
or the comparison includes the search wandering." That was the best advice
available when it was written and it is now incomplete in a way that matters:
a shared pinned seed makes a comparison *reproducible*, not *supported*. It is
still one paired draw from a distribution, and repeating it gives the same
answer rather than a better one. Left standing beside the replicate feature it
would tell a reader that pinning is sufficient.

**What the application does instead: it measures the spread and refuses to
order two ligands whose ranges overlap.** The Docking panel's *Replicates*
control runs N independent searches — seeds derived per ligand, so no two
ligands share one — and reports the range, the median and the count. Virtual
screening does the same and shows a *dominance rank*, where ligands whose
ranges overlap share a rank.

### The rescore column is a second opinion, not a better answer

The Docking panel's *Rescore with* control scores every pose a second time
with a different function after the search — Vinardo by default, because
[source:quiroga2016]'s authors report it outperforming Vina on THEIR
datasets. The pose is unchanged and so is the affinity beside it.

**THE TWO NUMBERS ARE NOT ON A COMMON SCALE AND MUST NEVER BE COMPARED,
SUBTRACTED OR AVERAGED.** Measured on one fentanyl pose in 5C1M, Vina reports
-8.79 and Vinardo -5.41 for the same atoms in the same place. That is not one
function saying the ligand binds worse: [source:quiroga2016]'s Table 4 shows
Vina's long-range Gaussian term alone supplying 58% of its binding energy and
Vinardo not having that term at all.

**EVEN RESCORING WITH VINA DOES NOT REPRODUCE THE AFFINITY, except for the
top pose.** A docking run computes one shared unbound reference for every
pose it reports; a rescore uses each pose's own. Measured across five poses
of one run, the difference reaches 0.41 kcal/mol and follows
`(U − intra_i)/D` to a worst residual of 0.005.

**NOTHING RE-RANKS ON IT**, and that is a statement about evidence rather
than caution. Whether Vinardo ranks better on any particular receptor is
unmeasured here, and the two functions genuinely disagree: driven on 5C1M,
Vina's best pose was the worst of the first three by Vinardo. The poses stay
ordered by the docking affinity, the replicate range is computed from the
docking affinity, and the dominance rank sees only the docking affinity.

**IT HAS NOW BEEN BENCHMARKED FOR POSE SELECTION, AND THE ANSWER IS NO
DIFFERENCE.** `benchmarks/docking/rescore_power.py` docks each of eight
catalogued receptors' own deposited ligand and asks which pose each function
ranks first, with the crystal pose as truth. Vina and Vinardo both put the
top-scored pose within 3 Å on 6 of 8, mean displacement 1.45 against 1.46 Å.
Eight targets cannot separate functions differing by less than about one
target, so read that as "no difference visible at this n" rather than as
equivalence.

The search found a pose within 3 Å on **8 of 8**, so both misses are scoring
failures rather than search failures — which is the distinction that makes
the result interpretable at all.

**RANKING POWER IS MEASURED, AND THE ANSWER IS A NULL.** 77 within-assay
ChEMBL series, 833 ligands, 4998 real Vina searches, 18.8 hours. The median
ρ(−score, pChEMBL) is **+0.046** with a 95% series bootstrap of
**[−0.027, +0.122]**; 43 of 77 series are positive, a two-sided sign test at
**p = 0.362**. Rescoring with Vinardo moves the median by exactly **+0.000**.
And **64 of 77 series are ordered at least as well by a trivial
physicochemical descriptor** — heavy-atom count, molecular weight, cLogP or
TPSA — as by docking. The full record is
[DOCKING_RANKING_BENCHMARK.md](DOCKING_RANKING_BENCHMARK.md).

**Stated as narrowly as the data allows: no ranking ability detectable across
within-assay congeneric series at this n, on twelve targets spanning six
structural classes, with Vina at exhaustiveness 25.** That is not "docking
cannot rank" — two series reach ρ = +0.79 and +0.75.

**THE CLASS SPREAD IS WHAT THAT SENTENCE BOUGHT, and it refuted the
hypothesis it was built to test.** The first endpoint was eight targets, five
of them aminergic GPCRs sharing an orthosteric site, so the null could have
been a property of shallow aminergic pockets rather than of docking. Four
distinct folds were added — flavoenzyme, nuclear receptor, serine hydrolase,
ER chaperone — and the answer went the other way: the aminergic GPCRs are
where the method does *relatively best* (32 series, median +0.205) and
everything else is flat (45 series, median −0.010), on groups matched for
median ligand count, potency span and random floor. **That split is post hoc
and is not a result of that run** — the pre-registered quantity was the
aggregate — but it does rule out pocket family as the explanation for the
null.

**THE REPEATABILITY COLUMN IS WHAT MAKES IT A FINDING RATHER THAN A SHRUG.**
Across independent replicate halves the search orders the same ligands with a
median ρ of **+1.000**, and only **77 of 4346 ligand pairs (1.8%)** swap. So
the disagreement with measured potency is **not sampling noise**, and no
amount of extra exhaustiveness addresses it. It is the scoring function.
Without that column the headline would be "docking did not correlate", which
is equally consistent with the search being too noisy to have tried.

**AND THE CEILING ON ρ HERE IS UNMEASURABLE, WHICH THE DOCKING'S IS NOT.**
ChEMBL carries no per-row uncertainty, so ρ is bounded above by a quantity
nobody can measure — while the docking's own repeatability *is* measured and
is essentially 1. Do not read a low ρ as attributing all of the gap to the
scoring function; read it as the gap not being sampling.

**THE PARAGRAPH BELOW IS SUPERSEDED AND IS KEPT.** Until 2026-09-05 this
section read *"RANKING POWER REMAINS UNMEASURED, and it is a data problem
rather than an unfinished one"*. That was true of every route it surveyed and
false of the one it did not: **ChEMBL's `assay_chembl_id`**, which confines a
series to a single assay and a single laboratory. The way it was wrong is the
durable part — it enumerated the closed doors carefully and read that as a
closed question.

> It needs measured affinities, and every route to a set carrying them is
> closed from this machine: the PDBbind hosts, the CASF-2016 tarball URL
> published evaluations use, Binding MOAD (whose domain now serves a
> commercial antibody catalogue), and Zenodo/figshare, which carry only
> preprocessed derivatives. RCSB's own affinity annotations are sparse and
> assay-heterogeneous — 104 records for 4EY7 spanning Kd 8 nM to IC50 7120 nM
> for one ligand. A 4000-fold spread across assays is not an oracle.

Every one of those remains closed. What changed is that none of them was
needed.

**THE TRAINING-OVERLAP QUESTION HAS A NUMBER NOW, AND IT IS STILL NOT AN
ANSWER.** Vinardo's parameters were selected on 122 of the 195 PDBbind Core
2013 structures and Vina was trained on PDBbind 2007, and neither code list is
obtainable here — so the overlap remains **unknown, not absent**.

What *is* measured is a bound from the other direction. Every PDBbind entry is
a co-crystallised complex, so a compound that is no PDB chemical component
cannot have been in either training set. Over the ranking corpus: **613 of 624
distinct compounds are ABSENT, 11 are PRESENT, none unresolved**, and the
median ρ over ABSENT-only subsets is **+0.073** against the full set's +0.082.

So the null does not depend on contaminated compounds — removing every one
that could conceivably have been in PDBbind makes the correlation slightly
*worse*. **Read that narrowly**: it is a sufficient exclusion under
exact-InChIKey identity, which protonation, tautomer, salt, stereo and
component splits all break, and it says nothing about *similarity* leakage in
either the ligand or the protein. PRESENT implies nothing at all, since a
compound can be in the PDB bound to a protein PDBbind never included.

**IT LICENSES EXACTLY ONE DIRECTION.** This is the whole of what a replicate
range supports:

    ranges OVERLAP        "indistinguishable by this method"      SUPPORTED
    ranges are DISJOINT   "A binds better than B"             NOT SUPPORTED

A separation says the *scoring function* told two ligands apart by more than
its own run-to-run scatter. It does not say the separation is real, and the
ceiling above is why: even the top-ranked functions reach only "around 0.6"
correlation ([source:su2019]), and an independent 800-complex evaluation puts
Vina at 0.498 ± 0.026 ([source:nguyen2020]). **A range reported as a two-sided
error bar would be strictly worse than the bare number it replaced**, because
a bare number at least claims no precision.

**The refusal is a permutation test, not a fitted constant.** "Every replicate
of A beats every replicate of B" is the extreme outcome (U = 0) of the
Mann–Whitney rank-sum test ([source:mann1947]). Under the null that both
ligands share a distribution, all n_a + n_b values are exchangeable, so each of
the `(n_a + n_b)! / n_a! n_b!` orderings is equally likely — the paper's own
p. 51 — and exactly one puts all of A below all of B, with one more the other
way. The procedure reports a separation in *either* direction, so the rate is
two-sided:

    n runs each   1-sided       what is shipped
    3             0.050         0.100    does NOT reach 0.05
    4             0.014         0.029    the smallest that does

**So the smallest useful replicate count is 4 each, not 3**, and nothing in
the application tabulates that: the gate is `2/comb(n_a+n_b, n_a)` computed per
pair, which behaves non-obviously at unequal counts (2 runs against 8 clears
0.05 at 0.044, while 2 against 5 does not at 0.095).

**A PER-PAIR RATE DOES NOT CONTROL A TABLE.** A shared rank in a virtual
screen is a statement about *that pair* at the stated level. It is not a claim
that the whole table is correctly ordered — a 50-ligand screen makes 1225
comparisons, and at 0.029 each you would expect roughly 35 falsely-ordered
pairs. No p-value is printed per row for exactly that reason; it justifies the
minimum count and belongs here rather than in a cell.

**A WIDTH GROWS WITH THE NUMBER OF RUNS**, in expectation, so a wider range is
not a noisier molecule and two widths measured over different counts are not
comparable. The count is displayed everywhere the range is.

**AND THE RANGE IS REPRODUCIBILITY, NOT ACCURACY.** It describes how far the
search wandered on this ligand, in this box, at these settings. It is not an
uncertainty on the binding affinity: a molecule whose ten runs agree exactly
has a width of zero and is no better predicted for it. The two quantities are
unrelated, and conflating them is the reading this whole feature exists to
prevent.

**The ligand is prepared at the declared pH, and that reaches the score.**
The Preparation pH governs the ligand as well as the receptor. It decides
which groups carry a hydrogen and therefore which can *donate* a hydrogen
bond, and a basic amine prepared as neutral reaches Vina typed as an
*acceptor* — the opposite of what it does in a pocket. This is not a
cosmetic distinction: [source:zhuang2022] shows fentanyl's piperidine amine
salt-bridging to the receptor's anchor aspartate, which is precisely the
interaction a neutral preparation cannot make. Ligand protonation, tautomer
and stereoisomer state are all known to move docking results
([source:tenbrink2009]).

One value is used for both because they are in the same solution. It is a
**declared preparation pH**, not a claim that a single number fixes every
protonation state — buried residues and histidine tautomers are beyond what
any one pH determines.

**Vina's search is stochastic, and the seed is now recorded.** Two runs of
the same receptor and ligand still differ — measured at about 0.03 Å of
centroid scatter on the redocking set — so do not read a difference smaller
than that as a difference. What changed is that the seed used is stored with
every result, so a run can be repeated *after the fact* rather than only
when someone thought to pin it in advance. That reproduces a run under the
same Vina version and settings; it is not a guarantee of identical output
across versions or machines, which is why the engine version is stored
beside it.

**Search effort is a documented choice, not an optimum.** The default
exhaustiveness is 25. Vina's own default is 8, and a study of 1/8/25/50/75/100
found 8 "performs well overall" with median pose error changing "little with
values higher than 25" ([source:agarwal2022]) — so 25 is that study's
resources-available recommendation rather than a value this project has
shown to be best for these receptors. Raising it does **not** rescue a
search box the ligand does not fit in: in [source:agboola2026], doubling
exhaustiveness left six of eight gross misplacements unresolved.

**Receptor preparation changes results, and it is not automatic.** Which
chains you keep, whether symmetry-generated copies are present, which
alternate locations are selected, and whether untyped atoms were dropped all
change what Vina actually sees. This was the source of a whole class of bug
here — the receptor handed to Vina and the receptor read back by the
interaction analysis have to be the *same* receptor — so the app now derives
both from shared predicates and shows you the structure's contents before
docking. Look at that dialog; the defaults are not always what you want.

**No solvent, no explicit waters, no metals modelled as such.**

---

<!-- help:limits-force-fields -->
## Force field energies

**A force field energy has no absolute meaning.** It is the strain of one
geometry measured against that force field's own idea of an unstrained one,
so the only valid comparison is the *same* force field on conformers of the
*same* molecule. The Geometry panel reports three — MMFF94, UFF and
Dreiding — and they are on **three different scales**. Comparing across them,
or across two different molecules, is meaningless in all three cases. Each
number carries that warning in its own tooltip.

**Dreiding is implemented here rather than imported**, because no Python
chemistry library has it: neither RDKit nor OpenBabel. It follows the
original paper (Mayo, Olafson & Goddard 1990) and reproduces **all eight of
the rotational barriers that paper computes with Dreiding**, worst deviation
0.008 kcal/mol. That is a stronger check than agreement with experiment
would be: those are the force field's own published values, so reproducing
them tests this implementation rather than the model.

**It omits charges and the explicit hydrogen-bond term.** That is the
configuration the paper reports its own results in, and it is what makes
those barriers reproducible — but it means a polar molecule's Dreiding
energy is missing an electrostatic contribution. Treat it as a
conformational strain number, not an interaction energy.

Dreiding covers 37 atom types and **refuses outside them** rather than
guessing a radius. A molecule containing an element it does not cover simply
gets no Dreiding row.

---

<!-- help:limits-esp -->
## Electrostatic potential surfaces

**Computed from point charges.** Each atom is a single charge at the nuclear
position. That representation has no lone-pair directionality and no sigma
holes, so the two features a chemist most often *wants* an ESP map for —
where a lone pair points, and the positive cap on a halogen — are exactly
what it cannot show.

It is a good picture of gross charge distribution and a bad picture of
directional non-covalent interaction. For the latter you need a real
wavefunction.

**The app has one, and shows both side by side.** The Quantum Chemistry
panel's Surfaces tab plots the ab initio potential with `orca_plot` from
the wavefunction a completed ORCA job leaves behind, beside the
point-charge map, each labelled with its method. They are shown together
rather than one replacing the other because they fail differently — on
bromobenzene the ab initio potential changes sign around the halogen and
the point-charge one cannot, since a single charge on a single atom has
no angular dependence at all. Everything above still applies to the
left-hand pane.

The charges are recomputed on the 3D conformer being displayed rather than
reused from a flat structure, and an incomplete charge map is refused rather
than defaulted to zero — a missing charge silently treated as zero gives a
neutral molecule a net charge it does not have.

---

## Molecular dynamics

**Vacuum molecular dynamics, and nothing more.** No thermostat, no barostat,
no constraints, no periodic boundaries, no implicit or explicit solvent.
Velocity-Verlet over MMFF94 or UFF gradients.

This is useful for looking at conformational motion and for animation. It is
not a simulation you should draw thermodynamic conclusions from.

The dynamics integrator uses **MMFF94 or UFF**, not Dreiding.

Dreiding *is* available for single-point energies — see below — but it is
not wired into the integrator, so a trajectory is on one of the other two.

---

<!-- help:limits-solubility -->
## Solubility

**The intrinsic value is a model output read as a baseline, and those are
two different things.** ESOL predicts the aqueous solubility of the
compound as supplied. Treating that as the *neutral species'* solubility,
so a pH correction can be laid on top, is an assumption this app makes —
not something ESOL claims. The panel says `model logS0` and *predicted
intrinsic* deliberately, and never simply "intrinsic solubility".

**The rise stops at one of two bounds, and they say different things.**
Uncapped, Henderson–Hasselbalch puts aspirin at 4.7×10¹⁰ mg/mL at pH 14 —
correct arithmetic, meaningless answer. Any value that hit a bound says
which one on the fact itself.

The first is chemistry with a citation: Avdeef's **"sdiff 3–4"
approximation** ([10.1016/j.addr.2007.05.008](https://doi.org/10.1016/j.addr.2007.05.008),
§2.2) — in 0.15 M NaCl, the counter-ion salt begins to precipitate once
solubility exceeds intrinsic by about **four orders of magnitude for a
weak acid and three for a weak base**. It is asymmetric because a sodium
and a chloride salt are not equally soluble. This replaced a symmetric
+2 that had been inferred from a single the vendor screenshot and had no
source; on propranolol at gastric pH it moves the prediction from 7 to
70 mg/mL, against a real hydrochloride solubility near 50.

The second is arithmetic declining to be absurd: a **pure-compound
ceiling** of 1000 mg/mL, since a solute cannot outweigh the solution
holding it. It exists because sdiff is stated for *sparingly*-soluble
drugs and is silent about the rest — aspirin's uncapped rise of 3.91
never reaches an acid's 4.0, so the salt rule alone would leave it at
twelve kilograms per litre. Neither bound is this compound's measured
solubility product.

**For a strong base the cap swallows the whole regulatory window — but it
no longer decides anything.** Measured on propranolol (pKa 9.4): the
adjustment wants +8.20 at pH 1.2 and +2.60 at pH 6.8, so every point in
ICH M9's pH 1.2–6.8 window hits the limit and the *displayed* spread
across it is exactly zero. That used to make the screen report
`UNDETERMINED`, which meant an arbitrary constant blanked a whole
compound class.

**The screen is bounded rather than capped now**, and both bounds are
real: solubility is at least the neutral species' alone (ionization only
adds dissolved species), and at most the uncapped Henderson–Hasselbalch
value (which assumes the counter-ion salt never precipitates). So the
dose number is sandwiched, and each side licenses one verdict — a pass
when even the pessimistic bound clears the criterion, a fail when even
the optimistic one misses it. Four of five measured compounds get a
sound answer that way; propranolol remains `UNDETERMINED`, now because
its bounds genuinely straddle 1 rather than because a safeguard fired.

The floor assumes the solid is the free form, which is this model's
scope — salts and mixtures are refused. A compound dosed as a salt can
dissolve below its free-form solubility through the common-ion effect,
and nothing here models that.

**Multi-site ionization was corrected in 2026-08.** Ionizable sites
compose multiplicatively, and the shared Henderson–Hasselbalch factor
summed them — which never reaches the doubly-ionized regime, because
getting there needs both protons off. Monoprotic answers are unchanged to
the last bit; molecules with two or more ionizable centres moved, by up to
several log units, and they moved because they were wrong. This affected
logD, the logD curve, CNS MPO and BBB descriptors as well as solubility.
The reference is Avdeef 2007 Table 1
([10.1016/j.addr.2007.05.008](https://doi.org/10.1016/j.addr.2007.05.008)).

**Ampholytes use a species-weighted pH profile, not the independent-site
Henderson–Hasselbalch product.** That product treats the uncharged tautomer
as the undissolved form. A zwitterion's net-neutral form *is* the
zwitterion, so the product puts the minimum in the wrong place. The profile
is S(pH) = Σ α_j(pH) · S0_j: each macroscopic species' predicted intrinsic
solubility (the same baseline model on Dimorphite-DL's structure at a pH
where that species peaks), weighted by the Henderson–Hasselbalch fractions
from the pKa values on the result. ESOL and AqSolDB were fitted mostly on
neutrals, so an ion's S0 is an extrapolation — the curve is shown and that
limit is named. Without numeric pKa values the intrinsic estimate is still
shown and the profile is withheld. A drawn salt or mixture is already the
species the pH correction models forming, so it is still refused.

**The BCS line is a screening estimate and never a classification.** ICH
M9 requires solubility established *experimentally* over pH 1.2–6.8 at
37 ± 1 °C, using the lowest measured value. Everything here is predicted,
at no defined temperature. Dose number addresses only the high-solubility
half of the BCS test; permeability is a separate measurement.

**Solvents other than water are a LOOKUP, and a narrow one.** 92 solvents
and 2193 compounds, both sides measured (Abraham's solvation equation; see
`docs/SOLVENT_SOLUBILITY_ASSESSMENT.md` for the sources). Four limits
follow directly:

- **ESOL under-predicts BASES by more than half a log unit** — measured
  bias −0.59 on the Solubility Challenge (n=27) and −0.42 on the
  independent SC-2 set (n=17). It is **reported, not corrected**: a
  cross-corpus held-out test found the offsets agree and base RMSE improves
  both ways, but the bootstrap CI on the held-out improvement includes zero
  in both directions, so the adjustment is not distinguishable from
  sampling noise. Any base carries that note on the panel. Two further
  independent corpora were extracted to raise the power and could not —
  one is 74% inside ESOL's own training set and yields no bases at all,
  the other is too small to be held out — so this is a limit of the
  available public data rather than a question left unasked.
- **A compound outside those 2193 is refused by name**, with no fallback to
  a predicted descriptor. Coverage is the price of not estimating.
- **The aqueous baseline's error carries through undiminished.** The shift
  is measured; what it moves is an ESOL prediction at RMSE ≈ 1.26 log. A
  non-aqueous answer is not more reliable than the aqueous one it came
  from, and is usually the same accuracy or slightly worse.
- **The non-aqueous benchmark cannot validate the shift, and does not
  claim to.** Abraham's coefficients were fitted to measured solubilities
  — the very endpoint — so that half is structurally leaked. Measured on
  968 de-leaked cases: the composite prediction scores MAE 0.68 against
  ESOL's own 0.61 on the same compounds, which confirms the point above
  (the baseline dominates) without resting on the shift being validated.
  The shift-only arm is reported as an *optimistic bound* and visibly
  flatters itself, improving to 0.21 MAE when leaked rows are kept in.
- **Where two literature sources disagree by more than a factor of ten in
  the answer, it refuses rather than averaging.** Aspirin in toluene is a
  real instance.

**Acetic acid IS available now, and the entry it replaces is worth
knowing about.** It used to be refused here because it appeared only in
the source's *predicted* coefficient set, which its own authors say should
not be taken "as gospel". A *measured* set was later read from a second
paper, so it ships — and the 117 solvents still listed predicted-only are
refused on exactly the original grounds, with the reason named rather
than the solvent silently missing.

**pH, the BCS screen and the pH curve are water-only, deliberately.**
Henderson–Hasselbalch, the pKa values behind it and the ICH window are all
defined on aqueous media, so a non-aqueous solvent gets an intrinsic
solubility and no pH story rather than an authoritative-looking curve that
means nothing.

**Gutmann donor and acceptor numbers are reported BESIDE the prediction and
never fed into it.** Where the chosen solvent is one Gutmann measured, the
report names its donor number and its acceptor number. Those are facts about
the solvent, looked up, not inputs to the solvation model — Abraham's
equation is a fitted five-descriptor model and folding a donicity into it
would be inventing a relationship no source here establishes.

**They are two scales, and "the Gutmann number" is not a well-formed
question.** DN is −ΔH for the solvent's adduct with SbCl₅ in kcal/mol,
measured dilute in 1,2-dichloroethane. AN is dimensionless, a ³¹P shift on a
two-point scale between hexane at 0 and SbCl₅ at 100. A solvent can be high
in both — water is 18.0 and 54.8 — or high in one and near the bottom in the
other, which is HMPA at 38.8 and 10.6.

**Bulk donicity is a THIRD quantity.** Seven solvents were measured "in the
associated liquid" rather than dilute, and water is reported both ways: 18.0
dilute against 33.0 bulk. That gap is wider than the whole range from benzene
to acetonitrile, so the two are never merged.

<!-- help:limits-narrow-applicability -->
## Numbers whose applicability is narrower than their output

Four calculators will produce a number for almost any structure and mean
something for a much smaller set. Each refuses where it can tell, and this
section is for the part it cannot.

### Griffin's HLB

**Defined for nonionic surfactants with polyoxyethylene as the sole
hydrophilic moiety**, which is a structural condition rather than an
editorial caveat — it comes from the opening sentence of Griffin's own
definition. An ionic surfactant, a sorbitan ester or an ordinary drug is
**refused with the reason named**, not given a number.

Sorbitan esters are the case most likely to be got wrong. Griffin's
*experiments* produced the published values for Span and Tween, but his
*formula* does not apply to them: sorbitan is a polyhydric alcohol, so
polyoxyethylene is not the sole hydrophile.

**It will not agree with the reference editor**, whose default is a proprietary consensus
method. That is documented rather than chased.

**"HLB" names two incompatible quantities.** Davies' scale shares the name
and differs substantially from Griffin's across the entire range of practical
applications, so the result says which scale it is on. Davies is not offered.

### The Cao–Liu topological steric effect index

**Topological, so it cannot see a conformation.** Two rotamers of one
molecule score identically. It estimates through-space bulk from the graph
alone, which is the whole point of it being instant — and the reason it is
not a substitute for the 3D steric measures in Geometry.

**"Steric index" names several mutually incompatible quantities** — Taft's
*E*s, Hancock's *E*sc, Charton's *ν* and this one — so it is reported as
Cao–Liu TSEI and never as a bare "steric index".

**Covers 28 elements, plus platinum with a warning, and refuses the rest by name.**
Those are the elements Lange's Handbook tabulates a single-bond covalent radius
for; the equation needs one and anything else is a number from a different
table. Platinum is the one exception: Lange has no value, so Cordero 2008's
1.36 Å is used and the result says it is on a slightly different scale.

**The equation is geometric and the validation is not.** There is no
per-element fitting, so any of those 28 computes — but Cao and Liu validated
against alkyl, halogen and ether substituents on biphenyls. A result on an
organometallic is an extrapolation the source does not support.

**The per-atom form is OpenChem's projection, not the paper's quantity.**
TSEI is defined for a *substituent measured toward a named reaction centre*;
running that expression at every atom in turn is a generalisation of it, and
the calculator is named "projection" for that reason.

**One published value does not reproduce**, and it is recorded rather than
tuned toward: the source's Table 6 gives isopropyl as 1.3752 where this gives
1.2801, which is what the same paper's text, Table 2 and Table 4 all imply.

### Miller polarizability

**Empirical, fitted to about 240 molecules**, so it says nothing dependable
about a structure unlike those.

**Isotropic — an average, not a tensor.** The companion paper that treats the
tensor is not implemented.

**`ahc` and `ahp` are different quantities, not settings of one.** The first
squares a sum over the whole molecule; the second is plain additivity. They
are offered side by side because the source offers both, and neither is a
default for the other. The additive atomic scheme is a third answer again, and
has no hybridization dependence.

**The additive scheme's table was refitted on 2026-11-05.** The numbers used before
were labelled Jensen et al. 2002 and had no recorded source (Jensen's paper is a
dipole-interaction model for H, B, C, N, O, F and Cl, and none of the numbers appear
in it, in Miller's papers or in any of the 912 papers held), so H, C, N, O, F, S, Cl,
Br and I were fitted here to the experimental polarizabilities of 425 solvents
(Bosque and Sales 2002), as fixed in `benchmarks/polarizability/PREREGISTRATION.md`.
Measured: 2.1% mean absolute error on the 85 held-out solvents (the old table: 7.8%),
4.3% on 88 compounds of a second, gas-phase set (the old table: 9.8%). **Where it is
weakest:** fused aromatics (anthracene and larger, 11 to 13% low) and any molecule whose
polarizability is not a sum over atoms. **A second refit the same day** (CRC Handbook
table of molecular polarizabilities, one constant added per molecule,
`benchmarks/polarizability/PREREGISTRATION_2.md`) was made because the first table was
16% low on average for molecules of six atoms or fewer; it cut that to 9% low (13% mean
absolute error) and water from 28% low to about 6% low, but the error on an independent
set of 83 held-out molecules is still 7.7% on average, with ozone, iodine chloride,
tetranitromethane, sulfur hexafluoride and dinitrobenzene 22 to 38% low. **Phosphorus and
silicon are now fitted, to eight and six molecules, so they are less certain. Boron and
selenium were not fitted** (two molecules and one): they keep the old numbers, which have
no source, and a result that includes one says so. No metal is covered; no published
additive value for a metal inside a molecule has been found.

**One published atom assignment disagrees.** Nitrobenzene's is `6CTR 1NPI2
2OTE 5H` in the source and differs here on the ipso carbon and on the nitro
oxygens — noted because that row is also among the worst in the source's own
table, at −6.8%.

### The pi component of orbital electronegativity

**It is a STARTING value, not a converged one**, and that is the whole of
the limitation. Marsili & Gasteiger's eq (7) is evaluated at the atom's
converged PEOE **sigma** charge — what the paper itself calls the starting
POE values — because the pi charge is zero at the beginning of a pi-level
computation. The iteration that would redistribute pi charge and feed it
back is not implemented, so nothing in this column reflects it.

**Three reconstructions of that iteration were measured and refused**, and
the numbers are in docs/VALIDATION.md: against the 15-molecule dipole
table of the source's own successor paper, the best scored 0.693 D where
the paper reports 0.164 D, and the printed equations came out at 0.834 D —
**worse than using no pi term at all**. The sources specify the weighting
and not the resonance-structure enumeration, so closing that gap means
tuning an unspecified enumeration until fifteen numbers agree.

**The ordering is the meaningful part, and it is NOT the sigma ordering.**
A sigma-negative atom is screened and comes out LOWER on this scale, which
is the effect these parameters exist to carry rather than a defect —
pyridine's nitrogen sits below its own carbons. Reading a pi value as
though it were a bare electronegativity inverts the conclusion.

**Conjugated atoms only.** An atom with no pi orbital is absent from the
result rather than reported as zero, and a molecule with no conjugated
system is refused with the reason named.

**Absolute values are parameter-set dependent** and will differ from any
other implementation, the same caveat the sigma component already carries.

<!-- help:limits-thermophysical -->
## Thermophysical properties (Joback)

**A group-contribution estimate, not a measurement.** Joback sums increments
over the 41 groups the 1987 paper tabulates. It has **no way to tell
structural isomers apart when they share a group count** — the paper says so
of cis and trans explicitly, so two geometric isomers receive one answer.

**A molecule containing a group Joback does not tabulate is refused by name**,
never given a partial sum. Every heavy atom has to be covered, and a group
the paper prints a dash for contributes nothing to *that property* rather
than contributing zero.

**The enthalpy of formation is the IDEAL-GAS value**, which is what the paper
predicts. It is not the solid. The gap between them is the enthalpy of
sublimation — tens of kJ/mol on exactly the compounds where it matters — and
that gap is why the detonation calculator below refuses rather than chaining
onto this one.

## Boiling point (Stein–Brown)

**A group-contribution estimate of the normal boiling point only**, not a
measurement and not Joback. Stein and Brown (1994) extend Joback’s boiling-point
equation to 85 groups, including a ring tertiary amine and sulfoxide/sulfone,
then apply a nonlinear correction. The other ten Joback properties are not
estimated this way.

**The paper’s own mean absolute error is 15.5 K** on its Aldrich fitting set
and **20.4 K** on the HODOC holdout. That is a mean, not a bound: the error
tail is long, and perfluorinated compounds are called out as worse.

**A molecule containing a group Stein–Brown does not tabulate is refused by
name**, never given a partial sum. Joback’s refusals are unchanged: a ring
tertiary amine still has no Joback answer.

---

## Hansen solubility parameters

**A group-contribution estimate.** Stefanis and Panayiotou report r² = 0.935
for δd over 344 data points, 0.925 for δp over 350, and 0.960 for δhb over
375. **Errors of one to three MPa^0.5 are ordinary**, and δt inherits them
from all three.

**Stated for organic compounds with three or more carbon atoms**, excluding
the characteristic group's own atom. That is the paper's own domain, not a
conservative reading of it.

**Below 3 MPa^0.5 a separate regression applies** — the paper's Eqs. 27 and
28 rather than 25 and 26 — and the result records which produced it. Without
those two equations n-hexane's δp comes out **negative**, which is not a
quantity that exists.

**Second-order corrections deliberately overlap the first-order groups.**
They exist to say "these groups, in this arrangement, behave differently", so
a compound with none is not a degraded answer — it is the method. The result
says which order produced it either way.

---

## Energetic properties

### Oxygen balance

**Two conventions, reported as two named facts.** Ω(CO₂) and Ω(CO) are
different quantities for the same molecule — TNT is −74.0% against −24.7% —
so a figure quoted as a bare "oxygen balance" is ambiguous between them. The
source subscripts them for that reason and so does this.

**Beyond CHNO, only where a source says what an element burns to.** The
closed form is stated for CₐH_bN_cO_d. Meyer's *Explosives* defines the
balance to "CO2, H2O, SO2, Al2O3, etc." and states chlorine to HCl; Conkling
& Mocella's *Chemistry of Pyrotechnics* (Table 2.5, the "pyro valences")
states a product for each element, and a US patent states boron to B2O3. So
sulfur, chlorine and fluorine (taken by a hydrogen as HCl/HF or by a metal as
its halide, which gives the same number either way), iodine (left as I₂, taking
no hydrogen), boron, silicon,
phosphorus (to P₂O₅, also Shimizu's *Fireworks*) and
twenty-one metals are accepted, each at the product a source states or the
oxide its printed balances use; mercury and silver are left unoxidised
because that is what Meyer does. Akhavan's *The Chemistry of
Explosives* states the same definition and agrees on silver and lead, but
burns mercury to HgO (mercury fulminate −16.86% against Meyer's −11.2%); the
result follows Meyer and prints the HgO figure beside it. 35 of its printed balances are
reproduced to its own printing, and so are Conkling's printed net valences,
Klapötke's two borate esters and the patent's boron igniter. **Chlorine is the one place the sources split.** Meyer, Conkling, Jain and
Klapötke's textbook take it to HCl; Klapötke's *Encyclopedia* leaves it as Cl₂
for guanidinium and hydrazinium perchlorates and trinitrochlorobenzene (−10.0%,
+18.1%, −45.24%, against −5.0%, +24.1%, −42.0%), as does Meyer's picryl chloride
entry. The result follows HCl and prints the Cl₂ figure beside it whenever a
hydrogen took a chlorine. A metal chloride gives the same number either way.
Iodine is the opposite case: He, Hooper & Shreeve's formula has no iodine term
and seven of their printed balances reproduce with iodine untouched.

**Iron and copper burn to the oxide of the charge they are drawn with**
(Fe(II) to FeO, Fe(III) to Fe₂O₃, Cu(I) to Cu₂O, Cu(II) to CuO). No source
states that as a rule: it is what Meyer's ferrocene and iron acetylacetonate
values, Conkling's two copper oxides and Shancita's iodates all follow. A
structure drawn with a different charge, or none (a neutral iron atom), is
refused, and the other oxide's figure is printed beside the answer.

Persson, Holmberg & Lee's *Rock Blasting and Explosives Engineering* (Eq. 4.43) states
the same accounting as one closed form for Al, B, C, Ca, Cl, F, H, K, N, Na and O, halogens
sparing half an oxygen each, and the tests run it beside the calculator. Its wording, "highest
degree of oxidation", read literally would burn iron to Fe₂O₃ and mercury to HgO whatever
the drawing; the calculator follows the printed values instead (Meyer's ferrocene is FeO)
and prints the other oxide's figure beside the answer, which is that reading.

**Bromine goes to HBr, as chlorine goes to HCl**, each sparing half an oxygen. The
NBS report by Tsang & Domalski (1974) states it in its oxygen-balance formula and
prints propargyl bromide at −94.1%, and Lease et al.'s (2023) three brominated PETN
derivatives (−21.6, −32.0, −41.4%) agree to 0.3 points where Br₂ left over would be off
by 2 to 6; Wang et al.'s (2024) bromo-trinitroanisoles (−35.3, −42.2) reproduce to the digit.
(The same group's patent for the bromofluoro compound prints −40.0%, the halogens ignored.) It took a long search: Meyer, Conkling & Mocella, Persson, Cooper, Akhavan,
Klapötke's textbook and Encyclopedia, a brominated-TNT preprint and all 68 Klapötke-group
LMU dissertations print no bromine balance. Neither source prints a metal bromide, so a
bromine a metal takes follows the chlorides and the result says so. Bromine beyond what
hydrogen and metals can take (CBr₄, bromoform) is refused. Every other uncovered element
is **refused rather than given a confident wrong number**: no source gives a product for
it, including Persson's. Silicon, zirconium, phosphorus and tungsten are accepted on
Conkling's statement and its grams-of-fuel-per-gram-of-oxygen column; no
printed balance uses them. A phosphorus, molybdenum or tungsten halide is
refused: no source says how many halogens it holds. Only the CO₂ basis is extended; the CO basis stays
C/H/N/O.

**Two of the book's own values disagree with it, and are recorded rather
than fitted:** picryl chloride is printed as if its chlorine became Cl₂, two
hydrates are printed for the anhydrous salt while two others include their
water. A hydrate is balanced as drawn and the result says so. (Its two iron
values, FeO for ferrocene and Fe₂O₃ for iron acetylacetonate, looked like a
third disagreement and are the iron(II)/iron(III) rule above.)

### Detonation (Kamlet–Jacobs)

**It needs a measured solid-phase enthalpy of formation and a measured
loading density, and refuses without either.** Neither is something this
application can obtain, and that refusal is the honest answer rather than a
missing feature.

**The obvious bridge does not exist, and that was measured rather than
assumed.** Joback supplies the ideal-gas ΔHf; Trouton's rule
(ΔH_sub = 188 × T_m) appears to close the gap to the solid. Its own cited
source states a domain three times — few or zero internal rotors, no crystal
symmetry permitting overall rotation, no strong hydrogen bonding — and **0 of
8 classic energetic materials fall inside it**, because the nitro groups
*are* the internal rotors the correlation excludes. The domain predicate
ships anyway, so the next attempt starts from the measurement.

**ρ₀ is the density the charge was actually loaded to**, not a crystal
density and not a predicted one. P goes as ρ₀², so substituting one for the
other is not a small error.

**The −6% correction where G > 0.93 is opt-in and says why.** The paper
introduces it to match RUBY output and states it is "not necessarily
applicable for the prediction of actual detonation parameters".

### Formulations (mixtures of several substances)

**Every limitation above still applies**, because a formulation goes
through the identical equations. What follows is what is additionally true
of a mixture.

**Applying the method to a mixture is the authors' own, not this
project's.** [source:kamlet1968_iii] evaluates the pressure equation
against Table I's "13 explosive compounds and **14 binary mixtures** of
three general types", with those mixtures' parameters "estimated from the
H₂O–CO₂ arbitrary according to Eqs. (13)–(15) of Ref. 1" — the same
arbitrary the single-substance path uses. [source:kamlet1968_iv] is the
matching evaluation for the velocity.

**The composite formula is MOLE-weighted from MASS fractions, and getting
that wrong is silent.** A recipe is stated the way it is mixed, by mass;
CₐH_bN_cO_d is a per-mole quantity. Treating the stated mass fractions as
mole fractions gives a composite wrong by a few percent per element — on
ANFO 94.5/5.5, C0.3195 H4.5857 N1.9468 O2.9201 correctly against
C0.6600 H5.2100 N1.8900 O2.8350 — and **both land inside the arbitrary's
window and both give an ordinary-looking pressure**. No domain check can
separate them, which is why the composite formula is printed on the face
of the report rather than kept as an internal: it is the one number a
reader can check the arithmetic against.

**ρ₀ is the measured bulk density of the charge and is never derived from
the recipe.** A mass-weighted average of the components' crystal densities
is arithmetically reasonable, produces a plausible number, and is wrong: a
packed charge is nowhere near its ingredients' crystal densities, and P
goes as ρ₀². There is no source-backed route from a recipe to this number,
so it is supplied or the estimate is refused.

**Every component's condensed-phase ΔHf is supplied, never estimated** —
for the same reason as the single-substance path, and it bites harder
here, since a formulation needs one per component.

**Stated fractions that do not sum to 1 are refused rather than
normalised.** 94.5 + 5.0 renormalises to a perfectly ordinary-looking
recipe that is not the one anybody typed, and hides the missing
half-percent permanently.

**A mixture can still fall outside the arbitrary**, and then it is refused
like any other structure — the refusal says the *mixture* is outside it, so
a reader does not go hunting for an offending component.

**What is NOT modelled at all.** This is an ideal-detonation estimate for
the composite CHNO composition. It knows nothing about particle size,
intimacy of mixing, charge diameter, confinement, non-ideal or
diameter-dependent behaviour, or any component outside C/H/N/O — a metal
fuel, an inert binder or a plasticiser is refused rather than ignored.
ANFO in particular is strongly non-ideal in practice and its real velocity
depends on things no composition-only method can see.

**It is a property calculation and not a safety assessment**, and — like
the single-substance path — describes what a stated mixture would do, never
how to prepare one.

---

## Geometric aromaticity (HOMA and Bird)

**Both read real bond lengths, so both refuse a 2D drawing.** A depiction's
coordinates are a layout in arbitrary units: every bond in one comes out
about the same length whatever its order, so an index computed from them
would be a number about the drawing.

**Both describe the conformer in front of them.** A different conformer, or a
geometry from a different method, gives a different number. Bird's published
indices come from experimental geometries and a force field's are not those.

**They answer different questions, and the panel labels them so.** HOMA
measures how far each bond sits from one optimal length; Bird converts every
bond to a bond order and measures how **uniform** those orders are. Measured
on a six-carbon ring with all six bonds equal:

    bond length      HOMA      Bird
    1.397 Å         0.979     100.0
    1.467 Å        −0.608     100.0
    1.537 Å        −4.721     100.0

**So a Bird index of 100 means "equal bond orders", not "benzene-like bond
lengths".** Six equal bonds score 100 at any length, because the index is a
coefficient of variation; HOMA collapses across the same range. Neither is
wrong and they are not interchangeable.

**A Bird index is not comparable across ring sizes.** That is the source's
own requirement rather than an editorial caveat — the Kekulé reference
differs, 35 for a five-membered ring against 33.3 for a six-membered one — so
the fact label carries the I₅ or I₆ subscript, in the paper's words, "to
discourage inappropriate comparisons". HOMA sits in the same panel section
and *does* share one scale across ring sizes, which is why the labelling
matters here more than it would alone.

**I₅,₆ is not computed.** It indexes a fused two-ring system; this walks
rings individually, and reporting a per-ring number under that label would be
a different quantity wearing the name.

**Bird's own stated sensitivity is ±2 to 3 index units** from substituent
effects. Nothing here is pinned tighter than the method.

**Neither says whether a ring sustains a ring current or is energetically
stabilised.** Those are different measures of aromaticity, and this pair is
geometric only.

---

## Drug-likeness and complexity scores

**None of these is a probability and none is a verdict.**

**QED** is a desirability *aggregate* over eight properties. It is not a
probability that a molecule is a drug.

**Synthetic accessibility** scores ease of synthesis on a 1–10 scale. It does
not say whether a synthetic route exists, and RDKit's implementation is the
author's own later revision rather than the published one — r² = 0.97 against
the original.

**NP-likeness is a Bayesian comparison against a corpus**, so the corpus is
part of what the number means, and RDKit's model is a 2015 re-fit on public
data rather than the Novartis corpus behind the paper. The one case a reader
must not get wrong: **caffeine scores −1.09**, i.e. synthetic-like, and is a
natural product by any account; morphine scores +2.59.

**A confidence of 0.000 means no fragment of the molecule appeared in the
training corpus at all.** Methane scores exactly 0.00 for that reason, which
is indistinguishable from a confident neutral result unless the confidence is
read — which is why it ships as its own value beside the score.

**BertzCT is an index, and two different molecules can share a value** —
methane and propane both score 0. RDKit's implementation **deliberately
departs from the 1981 paper on aromatic rings**, by its own documentation, so
a printed value from that paper is an oracle only for non-aromatic molecules.

**Fsp3 is the ratio of sp³ carbons to all carbons.** It says nothing about
which carbons they are, and nothing about any atom that is not carbon.

---

## Derived scores (formulas you write)

A derived score is a formula a person wrote over numbers the application computes. **It is not a prediction, and nothing has
checked it.** That is why it is labelled *user-defined, unvalidated* wherever it appears, and why its name may not be close to the
name of a calculator or of an output the application provides.

- **It can only be as good as what it reads.** A score over the polar surface area inherits that number's limits (see
  "Drug-likeness and complexity scores"); a score over a calculator's number inherits that calculator's section here.
- **The shape of the formula is yours.** `ramp(psa, 140, 60)` says a polar surface area of 140 Å² scores 0 and 60 Å² scores 1.
  Where those ends sit, and how scores are weighted and added, are choices nothing validates, and a weighted sum of desirabilities
  looks more rigorous than it is.
- **Two estimates of one quantity cannot be combined.** A consensus of predictors needs its own benchmark showing it adds
  information, and none has been run. The refusal comes from a reviewed tag on each readable number; a tag is a judgement and can be
  wrong.
- **It reads the drawing, not a conformer.** Today every readable number is a number of the structure as drawn, with its hydrogens
  implicit. A number that exists only for a 3D conformer is not offered until the rule for which conformer it reads is built; that
  rule is decided (the conformer every calculation already gets) and recorded in `docs/DERIVED_SCORES_DESIGN.md`.
- **A default is an assumption, not a result.** A number that used one says so everywhere it appears, and a score that would be
  worked out from defaults alone is refused.
- **A table is a snapshot.** A score column is as current as the run that filled the table; the Results page for one molecule is
  worked out against the structure as it is now.

<!-- help:limits-admet -->
## ADMET

**Predictions with real uncertainty, not measurements.** Every ADMET
calculator is labelled `empirical`, and the reported performance figures are
the model's own published test-set numbers, not something measured here.

**The size confound is real and was measured.** For hERG, the model's
apparent separation correlated with molecular size at **r = +0.98**. A
size-matched panel built specifically to break that still showed r = +0.82
against size. Treat a "high risk" flag on a large lipophilic molecule as
largely a restatement that the molecule is large and lipophilic.

This is why the **rule-based hERG risk-factor checklist ships alongside the
model and is labelled "not a prediction"**. It lists structural correlates —
high lipophilicity, a basic amine, aromatic rings — which is what the
evidence actually supports.

**BBB permeation and oral bioavailability are labelled approximations**
inspired by published heuristics, not reproductions of the Clark regression
or the Abbott bioavailability score. Both of those are more nuanced in their
primary sources than a threshold check.

---

<!-- help:limits-pka -->
## pKa and logD

**No solvent model.** Aqueous, room temperature, implicitly. There is no
temperature or ionic-strength parameter because the underlying model exposes
none.

**Reaction-centre indices do not map onto our atom numbering.** This was
confirmed directly: ibuprofen reports a centre on a carbon while the acidic
proton is on a carboxyl oxygen. So pKa values are reported as a **list**
rather than painted onto atoms — keying a 2D or 3D highlight off those
indices would have confidently coloured the wrong atoms.

**logD has two modes and says which one it used.** With a configured pKa
sidecar it is real Henderson–Hasselbalch. Without one it is the Crippen logP
of the dominant microspecies at that pH — a genuinely pH-dependent number,
but not the same quantity, and labelled as such rather than presented as
equivalent.

**The dominant microspecies comes from Dimorphite-DL, and one of its
answers is corrected rather than inherited.** Dimorphite treats a nitrogen
bonded to an aliphatic carbon as a basic amine with pKa 8.16, and its
amide rule only fires when that nitrogen carries a hydrogen. A *tertiary*
amide therefore matches neither and is protonated at pH 7.4, which is
wrong by about eight pKa units — an amide's conjugate acid sits near −0.5.
Measured over sixteen drug-like molecules with literature charge states,
five were affected and every one was that class: DMF, DEET,
N,N-dimethylacetamide, N-methylpyrrolidone and fentanyl. Acetanilide and
lidocaine are unaffected, because they have an N–H.

This application removes that one protonation and reports the atoms it
touched — it never *adds* one, and anything else Dimorphite does stands.
Where the correction fires, the Calculator Inspector says so. It is worth
knowing that this is us overriding a library on a specific, well-understood
class rather than a general re-derivation of protonation, and that the
correction is structural: it does not consult a pKa predictor, so it
behaves the same whether or not one is configured.

**Charges are computed on that species, not on the structure as drawn.** A
neutral molecule with a basic centre is charged as its cation at pH 7.4, so
the Properties panel's "Total charge" (the drawn structure) and the
inspector's "Net calculated charge" (the species) legitimately differ. The
inspector names the species when they do.

**The charge calculator and logD can disagree about which species that is.
Unresolved, and recorded as three facts rather than a verdict.** Measured on
the ring O1OCN1 (2026-09-13):

- pkasolver predicts a basic pKa of 3.20, so at pH 7.4 logD treats the
  molecule as neutral;
- Dimorphite-DL, which picks the species the charges are computed on,
  protonates that nitrogen at pH 7.4;
- so the pH-dependent charges and logD rest on different ionization states
  for the same molecule at the same pH.

Neither is known to be right here; both are empirical models, and the
difference is between two libraries rather than a defect in either one's
use. Fixing the atom ORDER of the species (below) says nothing about
whether its protonation state is correct.

**Since 2026-09-14 the results SAY so, site by site, and still change no
number.** With a pkasolver environment configured, the pH-dependent charges
and logD run an *ionization-model cross-check*: for each pkasolver site,
the state its prediction encodes at this pH (its own protonated or
deprotonated microstate, depending on which side of the pKa the pH falls) is
compared with Dimorphite-DL's species at the same atom. A disagreement is
named, with the pKa, its ensemble spread and the distance from the pH. What
this is and is not:

- a comparison of two models, not a verdict on the molecule. Neither is
  treated as right;
- per site. Nothing is added up into a net charge;
- with no margin, so a site 0.01 pH units from its pKa and one 4 units away
  are both reported. The distance is what tells them apart;
- silent about sites it could not compare (unmapped, exactly at the pKa, a
  runner too old to send microstates), which the provenance records with
  their reasons.

On O1OCN1 at pH 7.4 it reads: pkasolver predicts atom 4 (N) deprotonated
(pKa 3.20 ± 0.64, 4.20 from this pH); Dimorphite-DL selects it protonated.
Reconciling the two needs a pre-registered benchmark against measured pKa
values (ROADMAP, "Measure, then unify protonation").

**Charges are keyed to the drawn atoms.** The species comes back from the
library in its own atom order; it is renumbered into the drawing's before
anything is computed on it. Until 2026-09-13 it was not, and on that same
ring nitrogen's charge was shown on an oxygen.

**Two charge methods, and they are different models.** Gasteiger (PEOE)
equalizes orbital electronegativity along bonds; MMFF94 starts from formal
charges and adds a fixed increment per bonded pair of atom types. They give
different numbers for the same atom — methanol's oxygen is −0.40 by
Gasteiger and −0.68 by MMFF94 — and neither is "more correct" in general;
MMFF94's are the charges the MMFF94 force field was fitted with. A folded
("Increment of Hs") MMFF94 value is the atom's own charge plus its implicit
hydrogens', which is arithmetic this application does, not a quantity MMFF94
defines. A structure MMFF94 has no atom type for is refused, not guessed.

**The 3D charge calculator offers EEM (Bultinck's own parameters) and QEq
(Rappé–Goddard 1991), and both depend on the conformer.** *Partial Charge
(3D)* with EEM solves Bultinck et al.'s 2002 electronegativity equalization
(part I, eq 3) with that paper's Table 1, which covers H, C, N, O and F only;
any other element is refused. QEq is described in its own bullet below. What
they are, and are not:

- **Vacuum charges fitted to Mulliken populations.** Bultinck fitted the
  parameters to B3LYP/6-31G\* Mulliken charges on optimized geometries. They
  are not electrostatic-potential charges, and here they are computed on
  force-field conformers, not on the geometries the fit used. A different
  conformer gives different charges; the result names the conformer it used.
- **"As drawn" means the conformer's atoms, its explicit hydrogens and its net
  charge, nothing else.** The net charge is spread over the molecule, so a
  nitro group's N⁺ and O⁻ or a zwitterion's two centres come back as partial
  charges whose sum is the net charge; no atom keeps its formal charge. No
  protonation is applied. Hydrogens must be atoms with positions: a conformer
  without them is refused, and none are placed for it.
- **EEM has been checked against a study it was never fitted to.** Mathieu
  2007 used the same parameters and published correlations with B3LYP
  Mulliken charges. On his 194 equilibrium molecules all six per-element
  correlations reproduce. On his 55 reaction transition states, five of six
  do; fluorine misses, and that set has only five fluorine atoms. The record
  is `benchmarks/charges/models/TRIAGE.md`, checks 2.2 and 2.5.
- **Charges at a pH have no oracle, and the calculator claims none.** *Partial
  Charge (3D)* with *pH-dependent* ticked answers "what would these charges be on the
  dominant ionization state at this pH", and nothing published gives the right
  answer to that for a given conformer. What is guaranteed is narrower and is
  what the tests check: the state comes from Dimorphite-DL (ionization only,
  never tautomers — `ropp2019` says so itself), the atom correspondence is the
  provider's own rather than a fresh search, every heavy atom and every
  retained hydrogen keeps its coordinates to the bit, and only added hydrogens
  are placed. The pH does not make the charge model more accurate; it changes
  which molecule is being asked about.
  - **It refuses rather than choose.** When a proton leaves an atom carrying
    several hydrogens that are not equivalent — a CH₂ next to a stereocentre —
    which one goes is not determined by the structure, so no charges are
    returned. Equivalent hydrogens (an ammonium's three) are allowed, and the
    one the rule picked is recorded.
  - **Prochirality is the test, not canonical ranking.** RDKit's canonical
    ranking gives a prochiral CH₂'s two hydrogens the same rank, so a rank
    test would have picked one silently. Measured while building this.

- **Open Babel's "Bultinck" EEM file is a different parameter set.** Its
  carbon and oxygen values appear in no table of either Bultinck paper, and it
  gives unlisted elements hydrogen's parameters. It is used only to check that
  the arithmetic agrees when both are given Table 1.
- **QEq ships under a stated scope, not because its original gate passed.**
  The pre-registered gate (the paper's Tables III and IV) failed and stays on
  record. The scope it ships under (amendment A8), verbatim: "This calculator implements the Rappé–Goddard 1991 QEq formulation using the λ = ½ interpretation (eq 17′) and the experimental hydrogen parameter set. It reproduces the validated benchmark subset recorded in amendment A8. The published LiH value is not a self-consistent solution of the implemented equations, and such cases are refused. The published 1991 SiH₄ value is inconsistent with the later Rappé-group implementation and is treated as a source discrepancy, not as an oracle. Results whose final solution requires an active charge bound are refused pending the O9 study."
  - **Validated:** Table II's 20 halides to 0.0005 e; 36 of the 38
    experimental-column polyatomic cells of Tables III and IV; Ramachandran et
    al. 1996's water (0.3532 against 0.353) and its disiloxane O and Si.
  - **Refused, computationally:** molecules whose hydrogen iteration does not
    settle (LiH is one, and its printed charge is not a solution of the
    equations), and any molecule whose final solution holds a charge at its
    bound. That second domain is deliberately conservative. The paper's bound
    procedure misses the constrained optimum in synthetic cases, but on 174
    real molecules (amendment A9) it was the optimum wherever it converged.
    The one bound activation was a molecule whose energy has no minimum
    without the bounds, which is exactly what this refusal is for.
  - **A source discrepancy, not a refusal:** silicon. The result carries a
    note that it does not reproduce the 1991 SiH₄ row, whose sign the same
    group's 1996 calculations contradict.
  - **Not offered:** the paper's HF-fitted hydrogen set, which misses more
    cells and orders the two sets the opposite way to the paper.
  - **The shipped equations are not the 1991 program's (amendment A10).**
    Repeating the paper's own five-molecule hydrogen fit, with its stated
    weights, does not recover either published parameter pair. It fails under
    the shipped model and under eight other pre-registered readings. The
    shipped model's refit moves hydrogen's J by at least 0.37 eV
    (experimental, where it stops at the edge of the region in which LiH has
    one self-consistent charge) and by 1.1 eV (HF), against rounding
    envelopes near 0.02 eV. The validated scope
    above is what the shipped model reproduces; how the 1991 program treated
    hydrogen remains unknown.
    - Geometry is not the explanation (amendments A11 and A12). Cioslowski's
      HF value for LiH is reproduced exactly (Cartesian RHF/6-31++G\*\*,
      Li +0.6818 at a 1.6328 Å bond). Running the refit at that bond leaves
      LiH's charge within 1e-4 e. No small change of structure brings the
      HF-fitted methanol or formamide cells into tolerance.
  - The whole record is `benchmarks/charges/rappe_goddard/README.md`.
- **Ionescu's EEM ships two of its 24 models, validated on proteins only.**
  E-MPA/6-31G\*/gas and E-MPA/6-31G\*\*/gas, which Ionescu et al. 2013 fitted to
  HF Mulliken charges on protein fragments. What is established is an
  implementation reproduction: all 12 of the paper's E models give its own EEM
  charges on its training fragments, insulin and ubiquitin (36 of 36 rows, r in
  ångström; the bohr reading fails all 36). The EX models are not offered: they
  need bond orders the deposited PDB fragments do not carry.
  - **Everything else is an extrapolation, and it is labelled one.** Nothing
    here tests whether a molecule resembles a protein fragment, so every
    computed result says it is an extrapolation.
  - **It can be wrong without refusing.** Against RHF Mulliken charges on 94
    small molecules, an atom with the wrong sign (where |q| ≥ 0.10 e) or off by 0.5 e or more appeared in 16–18% of
    the nitrogen compounds and 5–8% of the CHO ones. Sulfur bonded to oxygen
    failed every time (0.84–1.75 e), so it is refused; other sulfur stayed
    within 0.31 e except thiourea (0.53).
  - **A charge beyond 2.051 e is refused.** That is the largest the 12 models
    reach on their own validation proteins, so it cannot refuse that
    population. It catches runaway solves and nothing else.
  - **The published energy is not convex.** Seventeen of the paper's 72 E-model
    hardness values are negative, sulfur's in both shipped models, and exactly
    the structures containing such an element have a saddle point where a
    minimum would be (checked on 1,644 solves). The charges are still unique;
    the result records which kind of point they are.
  - **These guards treat symptoms of one cause**, the negative hardnesses, and
    are recorded as such for a later rework in
    `benchmarks/charges/models/ionescu_src_preregistration.md` §10.
  - Not offered to the dipole or ESP views.
- **A result filed by a build is not re-run by a fix.** The method code in a
  result's identity names the scientific method and parameter set; which
  build computed it is the application version, and today that invalidates
  only the always-on results, not a hand-run charge calculation.

---

## Salts, hydrates and mixtures

Every calculator declares which components of a drawing it describes
(`CalculatorScope`, round 5). A **property of the compound** -- logP, polar
surface area, pKa, logD, the drug-likeness rules, QED, the CNS and BBB
scores, ADMET -- is computed on the **parent compound**, by ChEMBL's rule:
listed counter-ions and solvents removed, the rest re-neutralised. The
**formula, full molecular weight, exact mass and net charge** describe the
whole drawing, as ChEMBL's own FULL_MWT and FULL_MOLFORMULA do. Each result
records which components it used (`components_used`, and `parent_smiles`
when a parent was taken; `component_choice` and `components_left_out` when it
had to choose, below). What that leaves out, measured on the panel in
`tests/fixtures/multicomponent_panel.toml`:

- **A drawing with no single parent is computed on its largest component,
  and the result says so.** ChEMBL strips nothing when EVERY component is on
  its salt list, and nothing when NONE is, so its rule names no one species.
  Until 2026-10-25 those compound properties were refused. They are now
  computed on the component with the most heavy atoms, re-neutralised the way
  ChEMBL's own parent is (sodium phenolate's is phenol), so sodium acetate
  gets acetic acid's numbers. The result's first limitation, its `caveat` and
  its record name the drawn ion, the neutral form computed and everything left
  out; the formula and weight still describe the whole drawing. On the panel
  that is sodium acetate, potassium benzoate, lithium propanoate, calcium
  acetate, magnesium succinate, trisodium citrate, sodium benzenesulfonate and
  choline salicylate. **It is a guess at the species meant.** It is right for
  a metal cation beside an organic anion, and a coin toss when two organics are
  close in size (choline salicylate: 7 and 10 heavy atoms), which the label
  says in so many words whenever the runner-up has at least half the largest
  one's heavy atoms. It never combines the components. It is neutralised
  because the ion as drawn gave a wrong number: the citrate trianion's Crippen
  logP is -5.25, citric acid's -1.25. **Since 2026-10-30 the person can name the
  component** (Properties, "Compute on:", saved with the molecule as the
  component's SMILES): the choice replaces both ChEMBL's rule and this guess,
  the result's first limitation says "the component you chose" and its record
  has `component_choice = "chosen"`. A choice that no component matches (the
  drawing was edited) is ignored and the automatic pick applies.
- **Still refused without a choice: no larger component, and a transition-metal
  structure drawn as ions.** NaCl, calcium chloride (two one-atom species) and two unlisted
  organics of one size (naphthalene beside quinoline) have no larger
  component, and refuse with `MULTICOMPONENT_UNSUPPORTED` until a component is
  chosen. ChEMBL's exclusion
  flag (a transition metal, or more than seven borons) refuses with
  `METAL_CONTAINING_UNSUPPORTED`: ferrocene drawn as Fe2+ and two
  cyclopentadienides is the panel's case, and the ligand ions' numbers would
  describe a different compound from the complex that was drawn.
- **Solubility, Joback and Hansen refuse a salt or mixture, not a hydrate.**
  A salt is a different substance from its parent, with its own solubility
  and boiling point. Listed solvents (ChEMBL's solvent list: water of
  crystallisation, ethanol, DMSO, ...) are stripped first, so caffeine hydrate
  is computed on caffeine and the result says so. A salt hydrate is still a
  salt once the water is gone. "Compute on:" still names a component of a salt
  when the person picks one.
- **Per-atom contributions and the molecular value describe different
  structures on a salt.** Crippen's and the additive polarizability per-atom increments are
  atom-local table look-ups, so they are given for every atom drawn, the
  counter-ion included; the logP and polarizability beside them are the
  parent's. On a salt the contributions therefore do not sum to the value.
- **The parent is neutralised as ChEMBL neutralises it,** which can be a
  different tautomer from the one you would draw: metformin pamoate's parent
  logP is -1.03, metformin drawn as the usual neutral tautomer -1.24.
- **A single charged species is never "parented".** GetParent is applied
  only to more than one component (Bento et al. apply it only to
  multicomponent or isotopic compounds), so a zwitterion or an ion drawn
  alone is computed exactly as drawn.

---

<!-- help:limits-structure -->
## Structure handling

**The biological assembly is read from the deposit, not inferred.** Where a
file records one, the app can build it. Where it does not, what you get is
the asymmetric unit — which for many entries is not the biologically
meaningful molecule.

**Symmetry-generated copies are detected and can be dropped**, because Open
Babel will expand a unit cell on some space groups whether or not you wanted
that, and a duplicated receptor silently doubles your binding site.

**No missing-residue repair.** This was spiked with PDBFixer and rejected:
the rebuilt geometry is not trustworthy near a binding site, which is
exactly where docking would rely on it. A gap in a chain stays a gap, and
the contents dialog shows you it is there.

**The file format you load a structure from can still change the
answer — slightly.** The same deposit is available from the PDB as
fixed-column `.pdb` and as `.cif`/`.bcif` (mmCIF), and the app reads both
through the same chemistry toolkit. That toolkit does not perceive them
identically.

Most of the gap is closed. Measured across the 48 curated docking targets
the catalogue held at the time (it holds 49 now — the figures below are a
measurement of that moment, not a claim about today's catalogue),
preparing each from both formats and comparing the atom types Vina is
handed: **0 of 48 matched before this was chased, 38 of 48 match now.**
Three causes were found and fixed — two-letter element symbols (Zn, Cl,
Fe, Se, Na) were silently *dropped* from mmCIF because the element lookup
is case-sensitive and the archive writes them uppercase; which copy of a
repeated ligand defined the search box depended on chain labels that mean
different things in the two formats; and no hydrogens at all were added to
an mmCIF receptor.

**What remains, and it is not fixed:** 10 of the 48 still differ in polar
hydrogens and nitrogen typing. No *heavy* atom differs anywhere any more,
so the structures agree — the protonation does not. **Which of the two is
right has not been established**, and the more plausible of the two is not
always the one you would guess. So:

- a docking score from an mmCIF-loaded receptor is not guaranteed
  bit-identical to one from the same entry loaded as PDB;
- if you are comparing runs, keep the source format constant;
- if a result is load-bearing, say which format it came from.

This is the honest state rather than a claim of parity. The app's own
receptor library downloads `.pdb` and falls back to mmCIF only for entries
too large for that format, so the common path is consistent by default.

---

## Hypervalent molecules

Molecules such as ClF3, BrF3, ClF5, SF4, SF6, PF5, XeF2, XeF4 and the iodine(III) reagents have a central atom with more
bonds than the octet rule allows. RDKit, the engine under most of the calculators, was built and parameterised for organic
chemistry, so this is where the application's coverage is narrowest. What is true today:

**Drawing and 3D.** Every structure the valence checker accepts can be drawn and held, including the ones RDKit itself
refuses (chlorine or bromine at three, five or seven bonds). The 3D geometry is built from a VSEPR template with published
bond lengths and angles, each row labelled `measured`, `model`, `calculated` or `estimated` in the conformer's note. It is a
starting geometry: no force-field relaxation, no energy, and a molecule without a table row (or with two hypervalent centres,
or a hypervalent centre inside a ring) keeps the ordinary embedding or is declined.

**Calculators on a structure RDKit refuses.** Only the calculators that were checked against an independent answer run:
elemental analysis, mass spectrum, substance analysis, oxidation states, per-atom surface area and the three topology
calculators. Every other calculator declines with a stated reason instead of returning a number, because the wrong answers
were measured: Gasteiger charges came back as NaN, and Crippen logP and TPSA returned plausible numbers with no meaning for
the molecule. ORCA quantum runs work on these structures.

**Calculators on a structure RDKit accepts** (SF6, PF5, XeF4, SF4 and similar). These take the ordinary path, so most
calculators run, but some are known to be weaker there. The additive polarizability of SF6 is about 21% low (SeF6 23%, PF5 8%
against the data; a result with such a centre carries a warning). Two defects were measured and then fixed: Dreiding
energies of 163 to 1053 kcal/mol for SF6, PF5, SF4 and IF5 (such a centre is now declined) and one chiral centre reported for
SF6 (a five- or six-coordinate centre is now "not assessed"). Others may remain unmeasured: a number is not evidence that the
method covers the molecule.

**What would lift this** is per-calculator work, not one switch: coordinate-only calculators need an independent check each;
the ones built on RDKit's valence model (partial charges, logP, TPSA, fingerprints, force fields) need parameters that do not
exist for hypervalent centres, so for those a quantum calculation is the honest route. The measured list and the reasoning are
in [HYPERVALENT_COVERAGE_DESIGN.md](HYPERVALENT_COVERAGE_DESIGN.md).

---

<!-- help:limits-conformers -->
## Conformer generation

**These are MMFF94 (or UFF) geometries, not QM ones.** They are good enough
to start a calculation from and to compare shapes with; they are not the
answer to "what is this molecule's geometry". An ORCA optimisation started
from one will move it, sometimes a lot.

**No count of conformers is a count of the molecule's conformers.** The
search is random and a single run finds a slice of what is discoverable,
measured rather than presumed: on the hardest benchmark case
(ethylmorphine, a fused polycyclic) one run at the default settings finds
about 60% of the set five independent runs find together — and that
pooled set itself grew from 17 to 25 when the embedder's small-ring
torsion sampling was turned on, so "what is discoverable" is a property
of the sampling, not a property the application can exhaust. More
embeddings find more; the "distinct conformers to keep" limit then caps
what is returned, and its default is observed headroom over typical runs,
not a claim of sufficiency. When the cap removes conformers that were
found, the run's Details dialog says so; when it doesn't, the number you
got is still a lower bound of the run, never an inventory of the
molecule.

**"Distinct" is a heuristic judgement, not a physical fact, and this is
the part of conformer generation that is least solved.** Two embeddings
are treated as the same conformer when their heavy atoms and polar
hydrogens fall within 0.5 Å, compared symmetry-aware — *unless* their
force-field energies differ by more than 1 kcal/mol, which keeps them
apart.

**Why the energy term is there.** The geometric comparison has a measured
blind spot. On a fused polycyclic — a morphine derivative was the case
that exposed it — a ring can pucker through more than 100° while the
heavy atoms barely move, because the cage constrains them and the
displacement lands on the hydrogens. Across 138 such pairs, 128 had a
torsion moving more than 60° while every one sat under the 0.5 Å cut-off
(the figures were re-measured after the torsion diagnostic itself was
found symmetry-blind — it once reported a 180° change between two
*identical* structures — and the conclusion survived the corrected
instrument to the digit). The standard torsion fingerprint (TFD) misses
them too, reading 0.008 to 0.072 against a literature cut of 0.2, because
one torsion out of ~30 gets averaged away. Without the energy term the
molecule reported 2 to 4 conformers where at least 12 were found;
cyclohexane lost its twist-boat and was reported as rigid.

**The energy term is a veto, not a definition.** It declines to merge two
structures on insufficient evidence; it never claims that two structures
with different energies *are* different conformers. A difference below
the window does not establish that two shapes are the same conformer, and
one above it does not establish that they are different. Below 0.15 Å the
energy is not consulted at all — structures that close are the same shape,
and an energy gap there is a force-field artefact rather than a
conformational difference. That floor exists because without it about 2%
of 2H-azirine embeddings, a rigid three-membered ring, converged to a
distorted minimum 10.7 kcal/mol up with a stretched C=N and were reported
as a second conformer.

**A conformer can make stereochemistry ASSIGNABLE. That is not the same
as the molecule being stereochemically specified.** Once atoms have real
positions, RDKit's perception will label centres a flat drawing left
open — a bicyclo[2.2.2] cage's bridgeheads are the case that exposed
this. The label is a consequence of the geometry that happened to be
generated, not evidence that the drawn structure specified it, and
interconverting conformations, symmetric environments, pseudoasymmetric
centres and stereogenic axes or planes all sit outside what a single
embedded conformer can settle. The application therefore *reports* when
a geometry has done this rather than treating the perception as
authoritative, and *refuses* outright when a geometry would change or
erase stereochemistry that was already specified.

A consequence worth knowing: a derived IUPAC name may then be less
specific than the structure. The name is shown with a note saying so,
rather than withheld — the nomenclature engine is not wrong, it simply
cannot express what the geometry added.

**The generation controls emulate the reference editor's, not its algorithms.** The
diversity threshold, optimisation level, time limit and refinement pass
are modelled on the vendor's conformer-generation options because those are the knobs
people expect; none of them reproduces the vendor's implementation, and
The vendor publishes no default values for any of them, so the defaults here
are this application's own. In particular **"enhanced refinement" is not
"hyperfine"** — that runs short molecular dynamics before a strict
optimisation, and repeated minimisation is not an approximation of
trajectory sampling. It is recorded in a conformer's provenance as
`enhanced_optimization`, never as `hyperfine`.

**What the 3D viewer shows is superimposed for display, and that is a
viewing aid rather than a result.** Conformers come out of the embedder in
unrelated coordinate frames, so they are rigidly rotated onto the
lowest-energy one before being drawn — otherwise stepping between them
changes the orientation as much as the shape. The rotation changes no
chemistry (every bond length, angle, torsion and energy is identical), it
is recomputed rather than stored, and the coordinates that get saved,
exported or handed to a calculation are the ones the generator produced.
If you compare an exported conformer against what was on screen, expect
the same molecule in a different frame.

**A conformer brought into the 2D editor is a projection, not a
depiction.** "Use in 2D Editor" keeps the geometry and turns it to face
the camera, so bonds cross and atoms can sit close together — that is what
a 3D shape looks like drawn flat, and it is the point rather than a fault.
Some angles are genuinely unreadable: seen down its bridgehead axis a
bicyclo[2.2.2] cage superimposes its two bridges exactly. The application
says so and leaves the choice of angle to you.

**A CIP label on the canvas is a snapshot, not a live readout.** Ketcher
computes `(R)`/`(S)`/`(E)`/`(Z)` when asked and does not recompute them
when the structure changes — measured: deleting the atom that made a
centre stereogenic left the `(S)` label in place. Run the calculation
again after an edit. Unspecified centres are correctly left unlabelled,
so the failure mode is a stale label rather than an invented one.

**A lone-pair count is the LEWIS ANALYSIS MODEL's answer, and it
inherits that model's assumptions.** It is not measured electron density,
and it is not merely counting from the picture either: `outer electrons −
bonds − formal charge`, halved, guarded by everything `chem/lewis.py`
knows about when that arithmetic does not apply. Right for 21 of 21
textbook main-group cases checked (amine, ammonium, amide, nitro,
nitrile, carbonyl, ether, hydroxyl, alkoxide, water, thioether,
sulfoxide, sulfone, phosphine, phosphine oxide, pyridine, pyrrole, furan,
organofluorine, chloride, borane).

It declines three things. It has **no answer for a metal**, whose valence
is undefined and whose non-bonding electrons are frequently unpaired
rather than paired — reported as "cannot say", never as zero. It refuses
any structure with an **unpaired electron on a main-group atom**, since a
singlet carbene has a donor pair where the triplet has two lone electrons
and a drawing does not distinguish them. And it says nothing about
**where** a pair points, so it cannot rank two donors.

**Drawing those counts as dots on the canvas changes none of that**, and
makes it easier to forget — a picture reads as an observation in a way a
number does not. The dots are a visualisation of the analysis, and where
each one sits is a drawing convention chosen to avoid bonds and labels,
not a statement about orbital direction.

**A delocalised bond is split into what is localised and what is not.**
Where a full Lewis structure is drawn, a bond's *localised* electron pairs
are its minimum order across every resonance structure, and the remainder
is reported as one delocalised system with its own electron count.
Benzene is six localised σ pairs plus six π electrons — never three double
bonds and three single ones, which would assert a Kekulé structure the
molecule does not. Acetate, nitro, nitrate, carbonate and guanidinium each
come out as one delocalised pair over their equivalent bonds, which is why
none of them is drawn with one long bond and one short.

**Three things that method cannot do**, each measured rather than assumed:

- **An aromatic ring whose sextet is completed by a lone pair gets no
  number.** Pyrrole, furan and thiophene have a single Kekulé structure,
  so no bond order varies and the arithmetic finds nothing delocalised —
  when the answer is six, four from the two C=C and two from a heteroatom
  lone pair sitting in the ring. RDKit's resonance enumeration does not
  produce the contributors that move it there. The ring is still reported
  as delocalised; its electron count is reported as **not determined**,
  which is a different statement from zero.
- **An expanded octet is declined.** Sulfate, phosphate, SF₆, sulfite,
  dimethyl sulfoxide and phosphine oxide all present as cleanly localised,
  and whether they are drawn with expanded octets or as charge-separated
  is genuinely contested. This application has no position, so those bonds
  abstain with that reason. (A perchlorate written charge-separated obeys
  the octet exactly and needs no abstention — the contested thing is the
  drawing, not the species.)
- **Amide is treated as its neutral form.** Its charge-separated
  contributor is real chemistry, but a Lewis structure draws the neutral
  one, and the resonance settings that would include it also fail to fix
  the pyrrole case above.

**A region's electron count is a COUNTING statement.** "6 electrons" says
how many electrons the analysis could not assign to any single bond. It
is not a claim about orbital extent, not a Hückel aromaticity verdict,
and not a statement about how the contributing resonance structures are
weighted. The circle drawn around a ring is a convention for "these
electrons belong to the system rather than to one bond" and its radius
means nothing.

**And that is not always the π-electron count.** Measured against Hückel
on every aromatic shape the analysis can reach:

| ring | π electrons | region says |
| --- | --- | --- |
| benzene, aniline, tropylium | 6 | 6 |
| naphthalene | 10 | 10 |
| pyridine | 6 | 6 |
| pyrrole, furan, thiophene, imidazole | 6 | not determined |
| **cyclopentadienide** | **6** | **4** |

Cyclopentadienide's remaining two are drawn as a *lone pair on the
carbanion*, so all six are on the page and the electron budget closes —
they are simply apportioned as "four the analysis could not assign, plus
one pair it could" rather than as a π sextet. **Read the number as what
it is defined to be, not as an aromaticity count.**

The split between that `4` and pyrrole's `not determined` is mechanical
rather than principled: pyrrole has a single resonance contributor so
nothing varies and the model can tell it is blind, while
cyclopentadienide's bond orders do vary and the arithmetic completes on
the part it can see. Telling an **in-plane** lone pair (pyridine, which
correctly reports 6) from one **donated into the ring** is perception
this application does not have, so the gap is stated here rather than
guessed at.

**A truncated enumeration fails closed.** The resonance search stops at
256 contributors, and a bond whose minimum order was not established over
a complete set is never asserted as localised — it abstains, and says so.
An answer withheld is preferred to one derived from a partial search.

**Legibility is not a chemistry limit.** A large molecule whose analysis
is fine gets its diagram plus "may be hard to read at this size", never
"analysis unsupported". The two are separate statuses precisely so that
"I cannot represent this chemistry" and "I know the answer and could not
place a dot clear of a label" cannot be mistaken for each other.

**The diagram is a snapshot.** It shows the structure it was opened for
and does not follow later edits; it carries the molblock hash and the
structure revision so a stale window is diagnosable rather than merely
wrong. It cannot change the molecule.

**Rotating in the 2D editor is a rigid motion, and it is checked rather
than trusted.** Turning the structure changes coordinates and nothing
else — no bond length, no angle, no stereocentre. The app verifies both
halves of that before committing a turn, because each is invisible to the
other: a *reflection* preserves every distance (only the stereochemistry
sees one), and a *shear* preserves every stereocentre and the atom
ordering (only the distances see one). Either is refused with a message
rather than committed.

**The editor's coordinates are not Ångström until they are put back.**
Ketcher normalises bond lengths to its own unit — measured, a C–C at
1.5301 Å is handed back as 1.0702, a uniform ×0.699 — which never
mattered while the canvas only ever held a *layout*. Now that it can hold
a *geometry*, the scale is restored on the way in. Nothing you compute is
affected; this is recorded because a 30% error in every bond length is
invisible to atom order, to R/S labels and to a molecule's formula, and
would have looked entirely plausible.

**None of this makes the count correct in general.** It is the
best-performing heuristic on an eleven-molecule validation set
(`benchmarks/conformers/`), where half the references are textbook counts
and half are computational lower bounds — "at least this many minima were
found", not "this many exist". Every purely geometric criterion tested
failed that set, and there may be no single scalar
conformer-difference metric that works across arbitrary chemistry.

**Carbon-bound hydrogens are ignored in that comparison and polar ones are
not.** An O–H orientation is a real conformational degree of freedom,
because it changes hydrogen bonding and the energy of anything computed
afterwards. Heavy-atom-only comparison was tried first and was measurably
worse: ethanol's heavy atoms are C–C–O, three points and therefore rigid by
construction, so it reported one conformer for a molecule whose O–H
rotamers are exactly what a conformer search is for.

Carbon-bound hydrogens were originally dropped on the grounds that a
rotated methyl is not a different conformer. That reasoning turned out to
be unnecessary — the comparison is symmetry-aware, so it already scores a
pure methyl rotation at 0.0095 Å — but dropping them is kept because
including them measurably reads worse across the set. The cost is the
ring-pucker blindness described above.

**Mirror-image conformers are counted separately.** The comparison does
not reflect, so pentane reports 5 where the textbook says 4 unique
conformers: G+G+ and G−G− are enantiomeric and cannot be superimposed by
a rotation.

**A conformer that would not minimise is discarded, not shown.** Roughly
1 in 10 embeddings of a drug-like molecule failed to converge at the
library's default iteration limit and sat several kcal/mol above its own
minimum while being presented as part of an energy ranking.

**The search is random, not exhaustive.** ETKDG embeds from random starting
points, so the set you get is a sample. A molecule can have a conformer the
search did not find, and asking for more embeddings is the only lever —
there is no guarantee attached to any count.

That is why the dialog asks for two numbers. **Embeddings to try** is how
many random attempts to make; **conformers to keep** is how many distinct
shapes to return from them. They are not the same quantity and the gap
between them is large: measured across five independent seeds of 50
embeddings, the morphine derivative returned 10, 14, 14, 12 and 14 distinct
conformers — so the count varies by 4 between runs of the *same* request,
and 10 embeddings could not find its minima at any threshold.

**A 3D-dependent calculation uses one conformer, and says which.**
Geometry, surface area, SASA, the dipole and the steric parameters are
computed on the geometry of the newest quantum-chemistry optimization if
there is one (2026-10-12: before this, an ORCA-optimized conformer was
never chosen while any force-field conformer had an energy, so a job run
after an optimization did not run on the optimized geometry), and
otherwise on the lowest-MMFF94-energy conformer *among those this sampling
run retained* — not "the lowest-energy conformer", which would be a claim
about the molecule rather than about one random search under one force
field. Each result records the conformer's id, so a number can be traced
back to the geometry it came from even after the list is re-sorted. A
molecule with no conformers is unchanged: those calculators say they need
one, as they always did.

**The dipole and the ESP comparison can use EEM or QEq charges, and none of
the three is accurate for magnitudes.**
- Against 15 experimental dipoles on this application's own conformers, the
  mean absolute error is 0.79 D for Gasteiger, 1.79 D for EEM (14 molecules;
  chlorine has no parameters) and 1.69 D for QEq. The two 3D models
  overestimate polar molecules. Each dipole result states its model's figure
  (docs/VALIDATION.md).
- A model that declines a molecule is reported as declining, and no other
  model's charges stand in.
- EEM and QEq were fitted to Mulliken charges, which is why a better dipole
  is not what they offer.

**A 3D per-atom value is placed on its atom, or not shown.** A 3D result is
computed on a conformer's atoms, and the drawing's atom order can change
while the conformer is kept (an atom erased and redrawn). Values are placed
through:
- the correspondence recorded when the conformer was made, while the drawing
  is unchanged;
- otherwise the structures' own correspondence.

When symmetry-equivalent atoms carry values that print differently and the
drawing has changed, which is which cannot be known, and the atom says "not
shown" with that reason.

**And the 3D viewer's shape overlay answers a DIFFERENT question, so its
number can differ from the panel's.** Ticking "Show shapes" recomputes a
shape-valued result — the dipole vector, a ligand cone, the principal
axes — for the conformer *currently displayed*, while the Properties
panel keeps reporting the conformer the calculator originally ran on. A
flexible molecule genuinely has a different dipole in each conformer:
measured on ethylmorphine, 5.53 D on the lowest-energy one and 4.71 D
three conformers along. Neither is wrong and they are not a
disagreement — the overlay labels its value with the conformer it
belongs to precisely so the difference reads as information. While a
conformer's shapes are being computed nothing is drawn, rather than the
previous conformer's geometry being left on screen.

A Quantum job's dipole overlay is a third question: that run's stored
vector on **that run's** submitted or optimized geometry, opened from
Results history. It is not Show shapes and not the Properties Dipole
Moment calculator. For a charged job the arrow is drawn only after the
vector is referenced to that geometry's centre of mass; Compare's
**Dipole (COM)** row uses the same magnitude. The stored
`{provider}.dipole_moment` stays the engine's printed Debye.

In the gallery every cell is recomputed for its own conformer, so a page
of six shows six values that are all correct and all different. **None of
them is "the" dipole of the molecule**: each belongs to one geometry, and
a real sample is an ensemble. Comparing them tells you how much the
property depends on conformation, which is a different and usually more
useful thing than any single number — but it is not a population average,
for the same reason the energies below rank without quantifying.

**Energies rank; they do not quantify populations.** Conformers are sorted
by force-field energy so conformer 1 is the lowest found, but MMFF energies
are not free energies and the differences between them do not convert into
a Boltzmann population you should trust for anything quantitative.

---

<!-- help:limits-led -->
## Interaction energy decomposition (LED)

**Only the total energy is an observable; the decomposition is, to some
extent, arbitrary.** That is ORCA's own wording, and it is carried on every
result rather than paraphrased here. There is no unique way to divide an
interaction into "electrostatics" and "charge transfer" — the split depends
on the scheme. Compare terms *between* similar systems, where the scheme is
held constant; do not read a single term in isolation as a measured
quantity.

**No counterpoise correction.** Each fragment is computed in its own basis,
so basis-set superposition error inflates the binding. Measured on BH₃·CO in
cc-pVDZ: −36.6 kcal/mol against an experimental bond enthalpy near −25. The
error is in a known direction (too negative) but is not corrected for.

**A vertical interaction energy, not a bond dissociation energy.** The
fragments are held at the geometry they have in the complex and never
relaxed, so the number does not include the energy either partner recovers
by relaxing once separated.

**The decomposition is complete only to within a stated residual.** The
terms are reported alongside how far they miss the total — a few hundredths
of a kcal/mol in the reference case, arising from how DLPNO splits the
triples correction. If that residual is large the result says so.

**Not usable on anything drug-sized.** DLPNO-CCSD(T) cost rises steeply —
roughly with the cube of the basis-set size. Measured: 15 seconds for a
water dimer, 21 minutes for a pentane dimer, 44 minutes and 6 GB of scratch
for a benzene dimer. The estimate shown before launching is fitted on six
measured jobs and is a guide to the order of the cost, not a prediction; it
is accurate to about a factor of 1.6, against run-to-run variation on the
same job of about 1.2.

**Aromatic rings cost about three times what their size suggests**, and the
estimate accounts for it. This is not a size effect: a methanol dimer and a
benzene molecule have almost the same number of correlated electrons (28 and
30), and benzene takes twelve times as long. Delocalised π systems defeat
the locality approximations DLPNO depends on. Conjugated and aromatic
partners are therefore the expensive case, which is unfortunate, because
they are also the interesting one for π-stacking.

**The result is only as good as the geometry you give it.** Two fragments
placed on top of each other produce a large, confident and meaningless
number; the app refuses those rather than reporting them, but it cannot
tell a merely poor geometry from a good one.

---

<!-- help:limits-regulatory -->
## Regulatory screening

**This is not legal advice, and it is not a compliance determination.** The
feature reports which of the loaded rulesets matched a structure. That is a
statement about the rulesets, not about the law, and the wording is
deliberate throughout: the result says *"no matches in the N rulesets
consulted"* and never "not controlled" or "compliant".

**Coverage is partial by construction.** What ships is what could be
verified against primary text and lawfully redistributed. Several obvious
sources cannot be shipped in a GPL application at all — CAS Registry
Numbers as a database, DrugBank's non-commercial data, ACGIH TLVs, the IATA
DGR — so their domains are either absent or represented only by a public
equivalent. Registered-but-empty domains appear in the coverage report
rather than being hidden, because an absent domain is invisible and an
empty one is honest.

**A structural family match is a reading of prose.** Regulations contain
language that structure alone cannot carry — *"except…"*, *"other than…"*,
*"when intended for…"*, *"and its salts, isomers, and salts of isomers"*.
Every one of those became an implementation decision. That is why each rule
keeps the verbatim legal quote beside the pattern and carries a separate
confidence, and why `requires_review` exists as an outcome rather than
being resolved silently.

**An `analogue` match is a similarity number, not a probability.** It is
reported as the fingerprint similarity it is, against a named listed
substance. It is not a claim that anything is controlled, and it does not
convert into one.

**Salt and isomer handling is a stated policy.** Matching strips salts and
compares on a normalised parent, with stereo-insensitive hits reported
separately from exact ones. Getting this wrong in either direction is a
real error: too strict misses a hydrochloride salt, too loose flags an
unrelated stereoisomer.

**Metabolites are not predicted.** Some parent compounds are unscheduled
while their metabolites are not. The engine carries the match type so a
curated list could populate it, and predicts nothing.

**A dated screen is a question about the rulesets, not about legal
history.** *Screen as of* answers exactly one thing: *would this rule be
considered applicable under the effective-date metadata encoded in this
ruleset?* It does **not** establish complete historical coverage for that
date, repeal or expiry, jurisdictional validity beyond the ruleset,
amendments not represented in it, or how anything was interpreted or
enforced at the time. It is not a legal-history engine and must not be read
as one.

Two concrete consequences, both visible in the screen's own output:

- **Nothing here records repeal or expiry**, only when a rule started
  applying. A substance since removed from a schedule is still reported at
  any later date, and no ruleset carries the field that would say otherwise.
- **A ruleset with no dates is not constrained by the date at all.** The US
  DEA listed-chemicals ruleset records none — 47 of the 91 shipped rules —
  because 21 CFR 1310.02 has been amended repeatedly and no single date
  describes the list. Those rules are reported whatever date is asked for,
  and the coverage note says so rather than letting it pass as confirmation
  that they applied then. The alternative, treating an absent date as "never
  applicable", would silently empty half the screen.

A date the application cannot read is **refused**: the screen does not run,
and says so. Falling back to a current-rules answer with a warning attached
would answer a different question from the one asked and present it as the
one asked.

**A LISTING IS NOT A PROHIBITION, and most of what ships is ordinary
chemistry.** All three CWC schedules are loaded, and Schedules 2 and 3 are
largely industrial: phosgene, hydrogen cyanide, thionyl chloride,
triethanolamine, thiodiglycol. They are listed so that production above
certain quantities is declared and can be verified. The Convention's
obligations turn on quantity and concentration, which a structure carries
neither of — so this screen can say a chemical is listed and can never say
whether an obligation applies to anybody.

**Three entries are not encoded, and are counted rather than hidden.**
Saxitoxin and ricin, where a structural rule for a protein toxin is
meaningless; and Schedule 3's diethyl phosphite, where PubChem's record for
the CAS the entry prints is a cation and OPSIN returns an anion, so neither
resolver reaches the neutral substance listed. Coverage reports 16 of 17
for that ruleset and names the gap.

**Two rules over-report, by construction, and say so on the finding.**
Schedule 2's entry B.4 opens "except for those listed in Schedule 1" and no
rule can exclude another ruleset's members, so a Schedule 1 organophosphorus
agent matches both. And Schedule 3's entries carry no "and corresponding
salts" wording, unlike several in Schedules 1 and 2, while the engine strips
counter-ions before comparing — so a salt of a Schedule 3 chemical is
reported. Both are declared limitations rather than silent behaviour.

**Where a generic entry gives a size limit, it is usually not applied.**
Clauses like "H or ≤C10, including cycloalkyl" restrict a *substituent*,
and this engine can only count a molecule's total carbons. Applying the
total-carbon reading to entries A.3 and B.10 would exclude VX and QL, which
are those entries' own examples and have eleven carbons each — so those
rules carry no carbon limit at all. Where a limit is applied it may
over-report and will not under-report.

**THE DRUG-PRECURSOR RULESET IS ANCHORED MORE WEAKLY THAN THE CWC ONES,
and it says so.** The CWC Annex prints a CAS number beside every named
chemical, so those identities are traceable to the statute's own
identifier. 21 CFR 1310.02 prints DEA chemical codes instead, the EU
precursor annex prints CN codes, and the UN 1988 Tables print names only —
so no drug-precursor identity here could be anchored that way. Each rests
on two independent structure derivations agreeing, which is evidence and
not the statute's word. Every rule records which route produced it.

**A listed chemical is not a controlled substance.** The DEA list exists
because these chemicals can be diverted, not because possessing them is an
offence. Most are ordinary commerce and several are licensed medicines.

**Allotropes cannot be told apart by structure.** Red and white phosphorus
are separate entries with separate DEA codes and the same element; neither
is encoded.

**"Optical isomers" is matched more broadly than it is written.** The
engine compares stereo-insensitively as a fallback, which reaches
diastereomers as well as enantiomers. The DEA list carries three
diastereomer pairs, so each member matches its partner's entry too — as an
isomer, saying so, and every one of the six is itself listed.

**An exemption is matched as a skeleton plus a carbon count, not as an
identity.** Three entries exempt named chemicals; each exemption covers the
chemical and its salts, and does not excuse a mixture containing it.
Mixtures are outside what this screen considers in any case.

---

## Substance classification and coordination

`chem/substance.py` says what kind of thing a structure represents. It is
graph perception, and the honest boundaries are these.

**It describes the structure as drawn, and never alters it.** An ionic
association is reported without adding a bond; a dative reading of a
metal-ligand bond is offered as a quick fix rather than applied.

**A geometry is never inferred from a count.** Six things attached to a
metal does not make something octahedral — that is a claim about angles,
and a flat drawing has none. A coordination environment perceived from a
2D structure reports its ligands, their hapticity and both counts, and
says "not determined" for geometry. The same rule the bond report already
applies to 2D bond lengths.

### Coordination geometry, when there ARE coordinates

With a real 3D conformer the polyhedron is named from every
donor–metal–donor angle, as the RMS deviation from a reference geometry
with the same donor count. Seven references are known: linear, trigonal
planar, tetrahedral, square planar, trigonal bipyramidal, square
pyramidal, octahedral.

**The match threshold is 10° RMSD, and both of its bounds were
measured.** A tris-chelate octahedron with ethylenediamine or bipyridine
bite angles (78°) scores 7.58, so anything stricter would refuse the
textbook octahedral complexes. Trigonal bipyramidal and square pyramidal
— the closest pair of references anywhere — are only 23.24° apart, so
anything at or above 11.62° could match both and the answer would depend
on the order the references happen to be listed in. 10° is the middle of
a genuinely narrow window.

**"Irregular" is a result, not a failure.** A complex outside tolerance
is reported as irregular together with the nearest reference and the
deviation, so a squashed octahedron reads as a squashed octahedron
rather than being rounded to "octahedral" or shrugged at. A tris-acetate
complex, biting at 60–65°, lands here at 18.9° and 15.8° respectively.

**The count alone never decides, and that is a real trap rather than a
theoretical one.** A pentagonal pyramid has six donors and five angles
within 5° of 90°; a rule keyed on "six donors, some right angles" would
call it octahedral. It scores 27.5° and is reported irregular.

**Nothing is reported for donor counts outside the table.** A
seven-coordinate uranyl centre or a nine-coordinate cluster gets "no
reference polyhedron at this donor count", which is a different
statement from "irregular" — the latter would imply a comparison that
never happened.

**Two donors closer than 30° are treated as one position modelled
twice.** This is disorder, not coordination: the lithium site of COD
1511792 has two modelled nitrogen positions 14° apart, and without the
guard it scores as a five-coordinate complex and earns a polyhedron name
it should not have.

**A perfectly planar complex from the 2D editor is indistinguishable
from a drawing, and is treated as one.** Square planar is flat by
definition, so coordinates alone cannot separate it from a flat sketch;
the check is RDKit's `Conformer.Is3D()`, which follows the molblock's
declared dimensionality. A square-planar complex from a genuine 3D
source is classified normally.

**Two counts, and neither is "the coordination number".** Ferrocene's
ligand coordination is 2 and its donor-atom count is 10. A single figure
of 10 invites the reader to supply the wrong convention, so the two are
reported separately and never merged.

**A disconnected structure with charged components may be refused.**
`[Na+].[Cl-]` is a confident 1:1 salt. `[Na+].[Cl-].[K+].[Br-]` is not
classified at all — it could be NaCl + KBr, or NaBr + KCl, or a mixture of
four ions, and nothing in the graph decides. The refusal carries that
reason, which is the useful half of it.

**"Ambiguous" and "mixture" are different statements.** A disconnected
graph is not one substance merely because its charges happen to cancel.

### Oxidation states of sandwich complexes

A metallocene's metal is now assigned, from the ionic ligand convention:
each eta-5 cyclopentadienide counts as -1 and the metal takes whatever
balances the total charge. Ferrocene gives Fe(+2), ferrocenium Fe(+3),
cobaltocene Co(+2).

**The ring carbons are deliberately left unassigned.** The negative charge
is spread over all five, and a per-atom state there depends on which atom
the charge happened to be typed on — the delocalisation limitation this
file and `chem/oxidation_states.py` already record.

**A sigma-bonded drawing now works too.** The vendored perception still
recognises only the ionic form, so a sandwich drawn the ordinary way —
bonds from the metal to both rings — is *converted* to that form before
being handed over. The metal–ring bonds are removed, the rings made
aromatic anions and the metal given the balancing charge; the vendored
code is not modified, because a change inside 5,000 lines of vendored
perception has to be re-applied every time the vendor moves. Ferrocene,
ruthenocene, cobaltocene and methylferrocene are all assigned from a
bonded drawing, and the atom indices reported still address the molecule
you passed in.

**Pentamethylferrocene is still refused, and that is an upstream limit
rather than this one.** The conversion produces a correct ionic form for
it; the vendored perception declines that form as well. A test asserts
both halves so the two are never confused — if the vendor learns the
structure, the test fails and this paragraph comes off.

Metal carbonyls remain refused. Cr(CO)6 comes out at Cr(+6) where the
answer is 0, and nothing here can see the back-donation that makes it so.

### Bond polarity

Reported as an **electronegativity difference (Δχ)** and a direction, never
as a percentage of ionic character. The Pauling transform
`1 − exp(−(Δχ)²/4)` would turn Δχ = 0.89 into "18.3% ionic", and that is two
decimal places on a quantity nobody measured. The formula is named in the
fact's limitations so a reader knows exactly what is withheld.

Δχ is a difference of **tabulated atomic values**, not a measurement on the
bond. The real charge separation depends on everything else attached.

The wording — "essentially non-polar", "polar covalent", "usually described
as ionic" — is a convention with its thresholds stated (0.4 and 1.7).
Textbooks put the ionic boundary at 1.7 or at 2.0, so a bond near it is
described differently by different sources.

### Lattice energy for salts with complex ions

Kapustinskii refuses every polyatomic ion, because a nitrate or a
carbonate has a *thermochemical* radius — a different measurement from a
different source, absent from the shipped table. A second route answers
those: the volume-based correlation [source:jenkins1999] of Jenkins, Roobottom, Passmore &
Glasser (*Inorg. Chem.* 1999, 38, 3609), `U = 2I(α/V^⅓ + β)`, which
needs only the formula-unit volume and does not care how many atoms an
ion contains.

**Validated on 26 salts, mean deviation 3.3%, worst 7.7%** — against
Kapustinskii's 7.3% worst over 36 monatomic salts, so the same accuracy
class on the harder problem. Fourteen of the 26 carry a complex ion and
twelve of those land within 4.5%. The worst case is Ca(NO₃)₂, the one
markedly non-spherical anion in the set. The targets are CRC Handbook
Born–Haber values and the inputs are crystallographic volumes, so
neither side of that comparison is the source paper's own estimate.
Both were read from Jenkins' own Tables 2 and 3 — the CRC column is that
paper's reference 40 — rather than from the Handbook directly, which is
what [source:crc_handbook] records and why it is `reference_only`.

What it will not do:

- **Mixed valence is refused, not averaged.** Magnetite has Fe(II) and
  Fe(III); the correlation was fitted to one cation charge and one anion
  charge, and a mean would be a number the fit says nothing about.
- **Only MX, MX₂ and M₂X were fitted.** A 3:2 salt is refused rather
  than extrapolated — running a two-parameter empirical correlation past
  its data is how a plausible wrong number ships.
- **An imported crystal gets it only when the file states its ion
  charges.** The equation needs them, and a CIF supplies them only if the
  depositor wrote them into `_atom_site_type_symbol` — halite's own
  carries bare `Na` and `Cl`, and most depositions are the same. A
  structure silent about its charges gets **no lattice-energy line at
  all**: not a zero, not a default, absent. "The file did not say" and
  "the atoms are neutral" are different claims, and guessing between them
  would produce exactly the confident wrong number this file exists to
  prevent.

### Lattice energy

A **Kapustinskii estimate from Shannon six-coordinate ionic radii**, and it
ships because it cleared a gate set before it was built.

Validated against 36 experimental Born–Haber values
([source:kaya2022] — Kaya, Robles-Navarro, Mejía, Gómez & Cardenas,
*J. Phys. Chem. A* 2022, **126**, 4507, Table 3; 35 of the 36 were located
in the paper and all 35 match what ships):

| set | deviation |
| --- | --- |
| 20 alkali halides (1:1) | −4% to −7%, every one LOW |
| 7 oxides and sulfides (2:2) | within 2% |
| all 36 | worst 7.3%, mean −3.7% |

**The error is systematic, not random**, which is what makes a 5% estimate
usable — a reader who knows the answer runs low can correct for it. The
reported fact states which regime the salt is in rather than giving one
averaged caveat.

It runs low because it omits the dispersion and zero-point terms, and it
assumes fully ionic bonding: any covalent character makes it worse in a
direction it cannot report. It knows nothing about the actual crystal
structure — Kapustinskii works without one precisely because the Madelung
constant per ion barely varies between the common structure types.

**It refuses rather than approximating.** A salt of polyatomic ions
(sodium acetate, ammonium nitrate) needs *thermochemical* radii, which are
a different measurement from a different source, so no estimate is given at
all. Ions outside the shipped table are refused by name.

The implementation is also checked against Born–Landé built on a Madelung
constant this suite computes by Evjen lattice summation (1.74757 against
the accepted 1.74756) — two independent routes agreeing to 0.6%, which
catches a wrong prefactor or a unit slip that an experimental comparison
could hide.

## Nuclear data and decay chains

The nuclide table is **NUBASE2020**, shipped as a committed snapshot
([source:nubase2020]). It is a *reference table*, not a model: nothing
here computes a half-life or predicts a decay. What follows is what the
table cannot tell you and where this application has had to choose.

**NUBASE names no daughter STATE, so drawing a chain at all means
choosing one.** Read off the raw rows, the whole of what the decay field
carries is the mode and its branching — `B-=100`, `IT~100;B-=0.0037`.
Which state of Ru-99 a Tc-99m beta decay populates is simply not in the
source. This application draws the daughter's **ground state** and
**marks every edge where it did**: an assumed edge is dashed and the
legend says so. The one exception is an isomeric transition from the
first metastable state, where only the ground state lies below it, so
nothing is being chosen and the line is solid.

That assumption is older than the isomer data — a ground-states-only
table made it invisible rather than absent. Treat a dashed edge as "this
decay happens; which level of the daughter it lands on is not stated".

**One decay in the whole table is refused rather than drawn.** Pd-126p
records `B=72 8` — a beta decay with no sign — and the sign is exactly
what decides whether Z goes up or down. Its own ground state is `B-=100`
and an isomer sits higher in energy, so beta-minus is a near-certain
inference. It is refused for that reason: NUBASE's format header
documents no mode vocabulary to appeal to, and inferring would be this
application supplying physics the source declined to state. The branch is
reported as *underspecified*, which is deliberately **not** one of the
three physical leaf reasons — it describes the data, not the nucleus.

**Spontaneous fission and two cluster expressions have no single
daughter**, so those branches terminate with the reason written on them
rather than being followed.

**A half-life is not always a measurement, and the marks say which.**
`>` and `<` are bounds, `~` is approximate, and *(estimated)* means the
value comes from systematics rather than from experiment. A branching
marked *(unconfirmed)* is a decay nobody has quantified — **not** one
that never happens. Reading an estimated value as a measured one is the
easiest mistake to make here, which is why the marks are in the text and
not only in a colour.

**Four nuclides are marked stable AND carry a decay nobody has ever
observed** — Pb-204, Pb-206, Pb-208 and Hg-204, with `A ?` or `2B- ?`.
That is a genuine contradiction in the source, not a parsing error, and
it is why a uranium-238 chain continues past lead into mercury and why
the status line reports which stable nuclides a chain *reaches* rather
than where it "ends".

**253 and 254 are both correct for the stable count.** Ta-180m is an
isomer marked `stbl`, so a count over every state gives 254 where every
textbook says 253 ground states.

**A molfile records a mass number, not a nuclear state.** Tc-99m and
Tc-99 would write identical bytes, so applying an isomer to a structure
is refused rather than silently writing the ground state. Its half-life
and decay modes are still shown; only the write is refused.

**An element's "longest-lived radioactive isotope" is a property of the
isotope, taken over its states.** Silver's answer is Ag-108 at 439 years
— via Ag-108m, a metastable state. The swatch names the state, because
Ag-108's *ground* state lasts 2.37 minutes and attributing 439 years to
it would be wrong.

**Isobaric analogue states are listed.** Carbon shows four rows suffixed
`i` with no measured half-life. They are real entries in NUBASE and are
shown rather than filtered; deciding a reader may not see a state the
source lists would be this application editing its source.

## Crystal structures

### A crystal has to be MEASURED. You cannot get one from a SMILES.

Stated first because it is the question people actually arrive with —
"how do I turn the SMILES for table salt into a crystallography
structure" — and because the honest answer is no, in a way that is easy
to mistake for a missing feature.

**Going from a molecular graph to a lattice is crystal structure
prediction**, and it is an open research problem, not a menu item this
app is missing. It means searching the space of packing arrangements and
ranking them by lattice energy, where the relevant energy differences
between real polymorphs are often under 1 kJ/mol — smaller than the error
of the methods doing the ranking. Blind tests run by the CCDC have been
the field's benchmark for it precisely because the answer is so often
wrong. Nothing in this application attempts it, and a tool that produced
a lattice from a SMILES without saying which of those assumptions it had
made would be worse than one that declines.

So a crystal enters this app **only as a measured structure**, through
`File ▸ Import Crystal Structure...`, which reads a CIF. Where CIFs come
from:

| source | covers | access |
| --- | --- | --- |
| COD (Crystallography Open Database) | small molecules, minerals | open |
| ICSD | inorganic, including simple salts | subscription |
| CCDC / CSD | organic and metal-organic | subscription |
| RCSB PDB | macromolecules, as mmCIF | open |

Sodium chloride is in COD, which is where the two CIFs in
`tests/fixtures/cif` came from.

**What this app then does with it is read it, not refine it.** Everything
below is about a structure somebody else measured, and none of it
improves on the deposited coordinates.

A periodic solid is **not a molecule**, and `domain/crystal.py` does not
inherit from the molecule model in either direction. Most molecular
calculators mean nothing for one — a molecular weight, a logP, a
rotatable-bond count — so the crystal report names them as inapplicable
rather than leaving a reader to wonder why the Properties panel is empty.
That list is read from the live calculator registry, so a calculator added
later is covered without anyone remembering to update it.

**What is computed, and how it was checked.** The cell volume uses the
general triclinic expression, which for an orthogonal cell reduces to
`abc` — so a cubic structure cannot tell the real formula from a bare
multiplication. Three published structures spanning three crystal systems
were used instead:

| structure | source | cell volume | density |
| --- | --- | --- | --- |
| Halite, Fm-3m | Walker et al. 2004 | 179.339 vs 179.34 Å³ | 2.1645 vs 2.165 |
| Gypsum, I2/a | Cole & Lancucki 1974 | 494.372 vs 494.37 Å³ | 2.3132 vs 2.31 |
| Low quartz, P3₁21 | Baur 2009 | 112.9785 (3 routes) | 2.6493 vs 2.65 |

Independently, `det(M)` — the determinant of the fractional-to-Cartesian
matrix that actually places atoms — equals the closed-form volume exactly
for every cell shape. The two share no code, so a wrong conversion matrix
cannot hide behind a right volume.

**Density is the X-ray density of an ideal cell.** A measured density is
lower wherever the real material has vacancies, porosity or inclusions,
and nothing here can see any of those. Occupancies below 1 are honoured,
so a partly-vacant site lowers it exactly as it does in the material.

**Coordination number is a judgement, and is reported as one.** There is
no measurement saying where a shell ends; the rule used here is the first
jump in sorted neighbour distances larger than 15%. Halite is unambiguous
— six neighbours at 2.820 Å and the next shell 41% further out — and the
report says whether a given case was that clear-cut or not. **The
distances are the measurement; the count is an interpretation of them.**

**The Cartesian convention is fixed and stated**: a along x, b in the xy
plane. Any rotation of that is equally valid crystallography and will not
match these coordinates.

### Clicking a site, and what its geometry does and does not mean

Clicking an atom in the unit cell reports that crystallographic site's
first coordination shell: the neighbours, their distances, and the
coordination polyhedron. The polyhedron uses **the same classifier as the
molecular path**, with the same 10° tolerance and the same references —
one answer computed one way, whether the subject is a metal complex or a
lattice site. Halite's sodium comes out octahedral at 0.0° RMSD, six
chlorides at 2.820 Å.

**The geometry describes whatever the shell rule returned, and the shell
rule is not a bond-finder.** The shell is cut at the largest relative gap
in the sorted distances, which works for the ionic and mineral structures
it was built for and less well wherever hydrogen and heavy atoms mix: the
biggest gap is then usually the one between the hydrogens and everything
else. Measured on COD 1511792, a methyl carbon's shell is its three
hydrogens at 0.986–0.996 Å, with the C–C bond at 1.47 Å beyond a 47.6%
jump. Three hydrogens 109° apart score 11.0° against trigonal planar and
are reported irregular — correct for that set of neighbours, and
misleading only if you cannot see what the set is. **That is why the
neighbour composition is always named** ("3 (3 H)") rather than only
counted.

**A neighbour is a contact, not a bond.** Nothing in a site report
asserts that two atoms are bonded, and several neighbours of any site
normally belong to adjacent unit cells — they are found as explicit
periodic images.

**A crystal click and a molecule click are different index spaces.** They
travel on separate signals and reach separate consumers; a crystal atom
and a molecular atom that share index 7 are not the same object.

### Which calculators a crystal is offered, and why it is none of them

Every calculator declares the structure kinds it applies to, and the
default is molecule-only. Today **none of the 62 registered calculators
declares a crystal**, so the crystal report says so outright rather than
implying some subset applies. (The one calculation that *is* about a periodic
solid — EQeq partial charges, below — is a section of that report rather than
a registry entry, because a `CalculationRequest` cannot name a crystal.) That is not a gap being admitted — a
molecular weight, a logP or a rotatable-bond count is a property of a
discrete molecule, and running one on a single arbitrary formula unit
would give an arithmetically correct number about a species that does
not exist in the material.

The declaration replaced a hand-maintained list of category names, which
had drifted badly: 27 of the 49 were silently treated as applicable —
IUPAC Name, Tautomers, Molecular Dynamics and NMR Shifts among them —
while three of the thirteen blocked names matched no live category at
all. A calculator that genuinely applies to a periodic solid can opt in;
one registered without a thought cannot claim one by accident.

**A crystal is saved as its CIF text, not as a parsed structure.**
Reopening a project reparses it, so a project saved today reads better
tomorrow if the CIF reader improves — and nothing the reader currently
ignores is lost by being written out in a reduced form.

### What the CIF reader does not do

Anisotropic displacement parameters, disorder groups, restraints and
refinement statistics are **recorded in `Crystal.unhandled` rather than
dropped**, because a structure with disorder is still worth showing and
silently ignoring the fields is how a tool starts implying it understood
more than it did.

Standard uncertainty is stripped, not parsed: `5.6393(2)` becomes 5.6393.
Propagating it would only be worth doing everywhere, and a half-propagated
uncertainty is worse than none.

**The reader is exercised against six real depositions** from the
Crystallography Open Database, committed as fixtures — see
`tests/fixtures/cif/SOURCES.md` for provenance and licences. Between them
they carry everything the reader claims to survive: multi-line `;` fields,
quoted values containing commas, extra `_atom_site_` columns, anisotropic
and geometry loops, tags with slashes, negative fractional coordinates,
both the old `_symmetry_` and new `_space_group_` tag families, elements
from lithium to uranium, and atom labels containing apostrophes.

**Each file states its own `_cell_volume` and `_exptl_crystal_density_diffrn`,
computed by the depositor's software from the depositor's structure.** All
six are reproduced to the printed precision, which exercises parsing,
symmetry expansion, wrapping, deduplication, composition and cell volume
together against numbers this project did not produce.

Disorder and partial occupancy are covered by four of them:

| COD | disorder |
| --- | --- |
| 1511792 | an amine over two sites at 0.897/0.103, labelled `N2` and `N2'` |
| 1569411 | a water at 0.4212(76) **on a twofold axis**, giving 2 images not 4 |
| 1004002 | two-site disorder at 0.746/0.254, 238 sites |
| 1502211 | five distinct partial occupancies, 1488 atoms after expansion |

Leucopterin (1569411) is worth singling out. It states a rounded formula
(`C6 H5.34 N5 O3.17`, giving 12.68 O per cell) **and** a density of 1.888,
and the two are not quite consistent — 12.68 O would give 1.882. The
reading here gives 12.842 O and 1.8878, agreeing with the density. That is
the right one to agree with: the formula is rounded for display and the
file's own remark calls the water content "very uncertain".

What remains untested: **modulated and incommensurate structures**, which
this model has no vocabulary for at all, and **CIFs whose coordinates are
Cartesian rather than fractional**, which are refused by name.

### The calculated powder pattern gives positions AND intensities now

**File → Import Crystal Structure** reports where a powder X-ray
diffraction pattern's peaks fall — an (hkl) list with an interplanar
spacing, a Bragg angle and a multiplicity — and, since 2026-09-07, a
**relative intensity** beside each one.

**This section used to say the intensities were refused, and the refusal
is lifted. The paragraphs below it are kept, because the measurement in
them is real and only the conclusion drawn from it was wrong.**

The refusal rested on a scan 29.7% numerically corrupted, and on only 6 of
11 parameters per row having an oracle. Both facts still hold. What did not
hold is what was concluded from them: that the five `b` values were
unverifiable. **They were unverifiable by HAND, from that scan.** The
registry entry named its own unblocking condition — "a machine-readable
copy of this table" — and nobody had checked whether one existed. One does,
and with a candidate table in hand the paper itself becomes the oracle for
all eleven parameters rather than six.

| | |
|---|---|
| values found verbatim in the copy we hold | 1280 of 2321 (55.1%) |
| against that scan's own ceiling | ~70% |
| species, and cctbx reports the same independently | 211 |

**The acceptance test is a closed form, not a reference table.** For rock
salt the structure factor collapses to `16(f_Na + f_Cl)²` for all-even
`hkl` and `16(f_Na − f_Cl)²` for all-odd, and the computed `|F(hkl)|²`
matches both to nine significant figures. That is sharp because three
things must be right together — the scattering factors, the symmetry
expansion that puts four of each ion in the cell, and the phase sum — and
any one of them wrong still yields a plausible-looking pattern.

**What the intensities still omit is stated on every pattern.** There is
**no Debye–Waller factor**, because `chem/cif.py` parses no atomic
displacement parameters at all — so there is nothing to apply, and
defaulting `B` to zero would turn missing experimental information into
the assumption that the atoms are motionless. That assumption grows with
angle, which makes it least visible exactly where a reader would check
it. Measured against published NaCl intensities, this project's residual
is concentrated at high angle, which is that term. Treat the column as an
upper bound there rather than a prediction of peak height.

**And the scale is over the reported lines.** Normalising over every
family in range would make the number independent of the list length,
which is the nicer property and costs a structure factor per reflection:
measured at 60°, 2934 reflections over 476 atoms is 1.59 s and 918 over
1488 atoms is 2.40 s, against a crystal report already taking 3.6–10.6 s
on those same structures. So a truncated pattern is normalised within its
own window, and two patterns cut at different lengths are **not on one
scale**.

---

**THE PARAGRAPHS BELOW ARE SUPERSEDED AND ARE KEPT.**

**The two halves rest on different kinds of evidence, which is why one
ships and the other does not.**

Positions are lattice geometry. `1/d² = [h k l] G* [h k l]ᵀ` and Bragg's
law — nothing fitted, nothing tabulated, and the answer is checkable by
arithmetic you can redo: for a cubic cell the general expression must
reduce to `a/√(h²+k²+l²)`, and it does to six decimal places. Halite's
first lines come out at 27.37°, 31.70°, 45.45° and 53.87° for Cu Kα₁,
which is what a powder-diffraction text prints.

Intensities need `|F(hkl)|²`, and that needs a tabulated atomic
scattering factor per element. The standard parameterisation is
Waasmaier & Kirfel (1995) — five Gaussians, eleven parameters per
species. **The refusal is a measurement, not an estimate of effort.**
Over the four pages of its Table 1 in the copy available here:

| | |
|---|---|
| numeric tokens on the table pages | 2267 |
| visibly corrupted | 673 (29.7%) |

…and 70.3% "clean" is an *upper bound* on correctness, because a token
can be well formed and still wrong. Element labels are corrupted too —
the calcium row extracts as `Cs`, which would silently put caesium's
scattering factors on calcium.

**The deciding point is that only 6 of the 11 parameters can be
checked.** A neutral atom's scattering factor at zero angle is its
electron count, so `Σaᵢ + c = Z` is a per-row oracle over `a₁..a₅` and
`c`. The five `b` values have no such check: a wrong `b` is wrong at
every non-zero angle and exactly right at θ = 0, which is the one place
the checksum looks. A plausible intensity of unknown correctness is
worse than none.

### What the powder pattern is not

- **It is kinematic.** Extinction, multiple scattering and anomalous
  dispersion are not represented.
- **It is an idealised cell.** No preferred orientation, no strain, no
  instrument broadening, no zero-point offset, no sample displacement,
  and **no peak shape at all** — a reflection is a line at an angle, not
  a profile. Comparing it against a measured diffractogram is comparing a
  stick pattern with data that has all of those in it.
- **A systematic absence here is a statement about the space group**, not
  a prediction that an experiment sees nothing. The absences are derived
  from the structure's own symmetry operations rather than from a table
  of extinction conditions, so they are only as good as the space group
  the CIF resolved to — see the space-group section above.
- **The wavelength is the experiment's, not the crystal's.** The pattern
  uses the CIF's own `_diffrn_radiation_wavelength` when the file states
  one, and refuses when it does not. Nothing defaults to a laboratory
  tube: the whole angle axis scales with that number, and inventing it
  would be inventing the result.
- **The reported list is capped and says so.** A large organic cell with
  Mo radiation has tens of thousands of reflection families out to 60°;
  the report lists the twelve lowest-angle ones and states how many it
  did not list. **It is still ordered by ANGLE rather than by intensity**,
  now that there is something to rank by: ranking by intensity would
  silently change which reflections a truncated pattern contains for every
  caller already passing a cap, and a powder pattern is read along its
  angle axis, so the low-angle window is the one a reader expects to be
  complete.
- **An ion whose charge the table does not carry falls back to the neutral
  atom**, and the pattern says which. The paper tabulates 211 species,
  short of every oxidation state a CIF can declare; the difference is a
  few electrons at low angle and almost nothing past `s ≈ 0.5 Å⁻¹`, so
  refusing the whole pattern over a charge would lose far more than it
  protects. A species absent from the table **entirely** is a different
  case and does refuse the intensities, naming the element — a pattern
  computed while skipping an atom is a pattern of the other atoms.

### Partial charges for a crystal (EQeq)

**File → Import Crystal Structure** reports a partial charge on every atom
of the unit cell, by element, with the spread beside the mean. It is the
first calculation here that is about the periodic solid rather than about a
molecule — and it is **not a registered calculator either**, for a structural
reason: `CalculationRequest` carries a `molecule_uuid` and nothing else, so a
crystal cannot be addressed to one at all. It ships as a section of the
crystal report, where the powder pattern already lives.

**What the number is.** The charges Wilmer, Kim & Snurr's extended charge
equilibration assigns to this structure — never "the charges of this
material". EQeq is an empirical equilibration built on measured ionization
potentials and electron affinities, solved once rather than iterated.

**Validated against the source's own numbers.** Every one of the 3,452 atoms
of the twelve MOFs published with the method reproduces its published charge
at the printed precision. Ten of the twelve reproduce again through the
application's own path.

**The other two are the interesting ones, and they are a property of the
method.** A lattice sum of a `1/r` kernel truncated at 5×5×5 cells is
conditionally convergent: its value depends on the region summed. Translating
the *whole* structure changes nothing; translating **one atom** by a cell edge
changes its pair terms by electronvolts. The deposited Ni-MOF74 and Zn-MOF74
files place atoms up to 26 Å outside their cell, and their published charges
are what those coordinates give. A CIF's fractional coordinates are read into
the cell, so this application computes the in-cell answer — well defined for
any file, which the published convention is not — and the report says how many
sites it moved. At 5×5×5 cells the difference reaches 0.16 e, and it does not
shrink at 8×8×8.

**It is not converged, and the published setting is the one that reproduces.**
Going from 5×5×5 to 7×7×7 changes the third decimal of 10 of MIL-47's 72 atoms
and 78 of ZIF-8's 276. The shipped setting is the paper's own, because that is
what its charges are; it is not a claim that the sum has converged.

**What it refuses, rather than approximating:**

- **any site with partial occupancy, or any two atoms closer than 0.5 Å** —
  choosing between disorder alternatives is not something the file does. This
  is the binding constraint on real structures rather than anything about the
  model: **four of the six CIFs shipped as test fixtures refuse here**, and
  the corpus that validated the method was fully ordered;
- **an element with no entry**, or one whose charge centre is deeper than the
  ionization potentials printed;
- **an element at a neutral charge centre whose sources print no bound
  electron affinity** (magnesium and zinc print "<0"). Never substituted with
  zero;
- **a structure with no unit cell**, which is not what this method computes.

**The charge centres are an input, and the paper's two artifacts disagree
about them.** Its data file lists Mg, Co, Ni, Cu and Zn at +2, V and Zr at +4,
and no palladium; its text names "Pd: +2". Measured on Pd(2-pymo)₂: with Pd at
+2 every atom reproduces, and with Pd at 0 — what the file implies — 2.4% do.
The shipped table is the union, each entry recording which artifact it came
from, and the result names the centre used for every element. An element
outside the table takes 0, which for a metal is a different model, so that is
stated rather than assumed harmless.

**These are not DFT charges.** The method's own paper reports a mean
|q − q_REPEAT| of 0.11 to 0.24 e per atom against DFT-derived ESP charges on
those twelve MOFs, and that number travels with every result.

**The report will not equilibrate an arbitrarily large cell.** It is rebuilt
synchronously whenever a crystal is selected and the solve grows with the
square of the atom count — 0.46 s at 276 atoms, 3.46 s at 624 — so above 500
atoms the report says it did not run rather than freezing. That cap is a
budget for a report, not a limit of the method: `chem/periodic_charges.py`
itself has none.

**One last order dependence, inherited deliberately.** After rounding to three
decimals the cell need not still be neutral, and the source restores it by
moving the first atoms by 0.001 e. Which atoms carry that therefore depends on
the order the file writes them in. The count of atoms it moved is reported
beside the charges rather than left silent.

<!-- help:limits-synthesis -->
## Synthesis route planning

**A route is a hypothesis from a program, not a synthesis.** The Synthesis panel shows what an external planner (AiZynthFinder, which you install) proposes. Nobody has run these reactions.
The planner supplies no conditions, reagents, solvents, temperatures, yields or selectivity, and the application invents none: a field the planner did not give is shown as "not provided",
never as zero. Stereochemistry in a route is the planner's and is often incomplete or dropped.

**What was measured, and what it does not show.** Two benchmarks were run, and the one to quote is the second.

*Routes from papers after the model's training data (protocol 3, `benchmarks/synthesis/RESULT_3.md`, run 2026-10-24).* 51 routes were transcribed from journal papers published after the public models were trained (190 papers
read from 21 medicinal-chemistry journals, 2017 to 2025; each paper's lead compound by a fixed rule, its own route of 4 reactions or fewer), and each was searched with the settings of the first two benchmarks on a stock
holding the paper's own starting materials. **The paper's route was among the first 10 routes shown for 13 of 51 = 25.5% (95% interval 15.5% to 38.9%):** 5 of 15 where the paper's route has 1 step, 6 of 10 at 2, 2 of 14 at 3,
0 of 12 at 4. For the 36 routes of 2 steps or more this is *lower* than the patent figure below predicts at the same depths (8 recovered against 14.0 expected; probability of so few 0.0073, fixed in advance as the test).
Most misses are the model never proposing the paper's reaction (none of a route's reactions appears in any returned route for 18 of the 38 misses), not the order the routes are shown in. The stock decides a great deal: with the
stock the application ships by default (ZINC, which sells some of the papers' own intermediates) the figure was 3 of 51, because a route that stops at a purchasable intermediate is a shorter valid route the exact rule cannot credit.
**A route that differs from the paper's is the normal outcome, not a fault, and a missing paper route is not evidence that a plan is wrong:** a route made from the paper's own starting materials was among the first 10 for
17 of the 51 targets, and for 10 of the 38 misses. What this cannot say: whether any route can be carried out (nothing was run); anything about long, hard or poorly documented routes (only 51 of the 190 papers qualified, and
their chemistry is analogue-library chemistry of ordinary reaction types); other models. The 2017 papers are a few months after the training data and may hold similar chemistry, and the reference transcriptions were made by
reader agents and re-read by a second, with 19 of the 51 resting on some inferred reactant. With 51 routes a subgroup (a journal, a year, a depth) supports a description and not a comparison.

*Patent routes the model probably saw (protocols 1 and 2).* Before any of this was built, the planner was run on 300 seeded targets from PaRoutes' set-n1 (patent routes from US patents), with
its own stock and a fixed search budget, twice: `benchmarks/synthesis/RESULT.md` (the planner's own order, at most 25 routes) and, after reading how the published figure is counted,
`benchmarks/synthesis/RESULT_2.md` (every solved route, ranked as the application ranks them). It returned a route with every starting material in stock for 96.7% of them. It had the
patent route among the **first 10 routes shown** for only **41.7%**: 81% where the patent route had 2 steps, 39% at 3, 4% at 4; it had it anywhere among all its solved routes for 54.7%,
which is the most any ranking of them could reach. Counted the way PaRoutes publishes its top-10 (every route in the first ten score levels, a median of 37 routes here) the figure is 53.3%;
that count is generous by construction and is not the one the application quotes. The first run's 37.3% was mostly this difference in counting (73% of the gap), then the number of
routes asked for (21%), and only 6% the ranking. 51% of the first routes were *shorter* than the patent route, so the planner often finds routes the patent did not use; that is not the
same as finding good ones. The public models were probably trained on these very reactions, so 41.7% is **not** a figure for how it does on a molecule it has not seen, and **it is never quoted alone**:
the routes from papers after the training data (above) are the figure for that. What the
application therefore says is "internally consistent, repeatable proposals that often differ from known routes", never "known routes". The sentence is shown under every plan.

**The numbers on a route are the planner's.** A policy probability is the model's score for a template, not a yield and not the chance a step works. A route score ranks the planner's search
states; its authors warn it is "rather indiscriminate with regard to the quality of the route". "In stock" is a match to a catalogue snapshot (the default stock is from April 2020), not
availability, not price, and not whether the compound may be bought.

**"No route found" is an answer about a search, not about chemistry.** The search stops at an iteration or time limit and says which; routes found are the ones found so far. The tree is not
deterministic (the node count differed on all 20 repeated targets; whether a route was found, and whether the patent route was recovered, did not).

**The checks beside a route are bookkeeping.** They say whether its molecules parse, whether each step's reaction is made of the molecules the step connects, whether atoms are conserved where
the mapping allows it, and which stock flags the planner gave. Passing them says nothing about whether the chemistry is right.

**Regulatory alerts are list matches, not legal determinations.** Every molecule of every route is screened against the shipped rulesets and yours, and what matched is listed with its rule, kind of
listing and how sure the rule is. Ordinary solvents and reagents match workplace-exposure listings, so a route with an alert is common and the kind of listing is what to read; a molecule with no alert
is not thereby free of obligations, and a molecule that could not be screened is said to be one. The only refusal is a target that matches the structural rules of the Chemical Weapons Convention's
first schedule (`cwc-schedule-1`): nothing is planned for it, and a target the check could not be applied to is treated the same way. That ruleset's own known limits apply to the refusal, and
a refusal is not an accusation.

**A saved plan is as old as the day it was made.** A plan is written into the project file and read back with it. When it comes back, the regulatory check on its target is run again and the route checks are recomputed, but the regulatory alerts beside its molecules are the ones from the day it was planned (the plan says the date) and are not repeated on opening, so a ruleset added or changed since then is not reflected until the molecule is planned again. The planner's models and stock are likewise as they were; a plan is a record of one search, not a standing answer.

**It runs on your machine, and what the assistant reads leaves it.** The planner is a program of its own in your Python environment (about 1.7 GB on disk, 3 to 5 GB of memory while it runs). If you
let the AI Assistant read a plan, the plan is sent to its provider as part of the conversation; the assistant can ask for a search, which starts only if you approve it, and cannot start one itself.

## Where this is enforced

Most of these limits are also written into the module that implements the
method, next to the code they constrain. Where a limitation was discovered
by measurement rather than assumed, the measurement is recorded with it —
see [VALIDATION.md](VALIDATION.md) for the numbers.

## Calculated isotope envelopes are not measured spectra

The Mass Spectrum calculator and the chart on Elemental Analysis compute an
ion's natural-abundance isotope distribution. That is exact arithmetic over
a tabulated set of abundances, and it is **not** what an instrument records.

**What moves a real spectrum away from it:** ion sampling, ion-ion
interactions, detector response, centroiding and related processing
([source:claesen2023]). Peak intensities in a measured spectrum also depend
on the ionisation method, the source conditions and the analyser, none of
which is modelled here.

**No fragmentation is modelled at all.** Every line these calculators report
is the molecular ion's own isotope distribution. A real electron-ionisation
spectrum is mostly fragment ions, and the molecular ion may be weak or
absent entirely — so a calculated envelope is not a library-searchable
spectrum and must not be compared with one as though it were. Predicting
fragmentation needs a documented model and a validation corpus; the gate for
it is in `docs/ROADMAP.md`.

**The abundances are RDKit's**, so a result depends on that library's
version, which is recorded in the result's provenance. Standard atomic
weights and isotope abundance tables are revised by IUPAC independently, so
the average mass computed here differs slightly from `Descriptors.MolWt` --
about 0.003 on a dibromo compound. Neither is wrong; they come from
different tables.

**The pruning threshold is declared**, and a spectrum computed with one is
an approximation of the reported peak list only. Every summary mass --
monoisotopic, average, base peak -- is computed before pruning, so none of
them moves when the threshold does. At threshold 0 the envelope is
unpruned, which is still not "exact": floating-point arithmetic and a finite
isotope table both bound it.

**A nominal-resolution spectrum cannot resolve fine structure.**
Isotopologues sharing a mass-number shift are combined, so a peak cannot say
whether it is `81Br` or `13C + 79Br`.
