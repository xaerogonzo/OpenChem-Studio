# Salt composition engine: design

**Status: slices 1–5 plus Mode A workflow 3, drawn-water / listed-hydrate
evidence, and bounded `balance_many` (Analyze diagnostic) are in the library
and on Tools > Salt Composition. Charge-valid is never an isolable salt.**
This note is the scientific and module-boundary contract. It is not an
implementation plan: file names below are the intended homes when code exists,
not a commitment to write them in this change. No calculator is registered. The
UI is Tools > Salt Composition, beside the pKa view as evidence, and a
charge-valid composition is never an isolable salt.

This document lives on branch `cursor/salt-composition-design`, created from
fetched `origin/master` in an isolated worktree. It was not written on
`claude/nl005-close-validator`. Implementation, if it happens, is a later
session with its own plan after this file is accepted.

## What is computed, and what is never claimed

The engine answers: **given ionic species with known identities and formal
charges, what charge-neutral positive-integer compositions are allowed**, and
(when asked) **what happens if a proton is transferred between two parent
structures**. Exactly two opposite-sign identities have one unique reduced
ratio (`balance_two`). Three or more distinct identities may have many
primitive count vectors (`balance_many`, bounded); the search does not pick
a winner and does not infer a pairing.

It does **not** answer whether that composition crystallizes, is stable, is
pharmaceutically acceptable, or has been isolated. Those are different
questions. The four evidence claims below are recorded independently so a
charge-valid result cannot be read as an experimental salt.

The product is a **compositional** representation (structures, counts, formulas,
masses, evidence). It is not a 3D ion pair, not a unit cell, and not a CIF.

## Layers

Six units. The domain solver never learns whether a cation came from an amine,
a pyridine, an amidine, a metal, or a permanent charge, or whether an anion
came from a carboxylic acid, a sulfonic acid, a hydrohalide, or a polyprotic
inorganic acid.

1. **Domain stoichiometry** — pure integer arithmetic, no RDKit, no import of
   `lattice_energy`. Exact **binary** charge balance (`balance_two`) and a
   bounded many-ion enumerator (`balance_many`), plus `compose_mode_a` and
   `compose_hydroxide_neutralization`.
2. **Chemistry components** — graph-sensitive identity, formula, mass, formal
   charge. Mode B perception adapter.
3. **Ionization** — a **fully specified** user-selected ionic structure is
   the v1 state of record (not a bare net charge). Optional pKa-ladder adapter
   with its own refusals. Proton transfer conserves elements, **weighted by
   formula-unit multiplicities**.
4. **Assembly** — multiplicities on the composition, combined formula from
   **element counts**, multiplicity-weighted conservation of the complete
   formula unit. Structures are primary; formula strings are presentation.
5. **Evidence** — four independent claims, not a score.
6. **UI** — Tools > Salt Composition (`ui/dialogs/salt_composition_dialog.py`),
   companion to the pKa view: Analyze / two neutrals (workflows 1 and 3) /
   two ions / enumerate.
   Never presented as a crystal.

```
drawing / pair
    -> component identity
    -> ionization (user first; pKa ladder optional)
    -> balance_two (exactly one cation identity and one anion identity)
    -> balance_many (three or more identities, both signs; Analyze diagnostic)
    -> element-count assembly
    -> independent evidence record
```

`chem/substance.py` feeds Mode B. It is not the engine.

## Existing code: reuse as input, not as authority

### `substance.py` — measured limits that the engine must not inherit

`_components()` groups fragments by `(formula, charge)`. That is **not**
molecular identity. Two constitutionally different ions can share an elemental
formula and a formal charge and must not collapse into one component. Formula
equivalence is not structural equivalence.

The `Component` dataclass (atom indices, formula, charge, count) remains a
useful *shape* for "a piece of the drawing". The engine's identity key is
**graph-sensitive**, not a universal chemical-species equivalence:

- Use a consistent sanitized, canonicalized representation: the chemistry
  engine's isomeric canonical SMILES of the fragment (the same
  canonicalization the rest of the application already uses).
- Strip atom-map annotations from the identity key.
- Preserve defined stereochemistry.
- Preserve isotope information.
- Keep formal charge as an **independent** consistency check that must match
  the SMILES; it is not a substitute for the graph. `[Na+].[O-]` is not
  sulfate: identity and charge stay independent.
- Do not collapse different constitutional structures because formula and
  charge match.
- Do not silently normalize tautomers or resonance forms into one identity.
  If tautomer or resonance equivalence is ever wanted, it is a separate,
  validated operation, not an implicit part of canonicalization.

Sanitization failure is a refusal, not a fallback to formula. v1 identity is
the molecular graph as written after that sanitization, not "the same
species" in a chemical-equivalence sense.

`_classify_ionic()` records `total charge` in its evidence but **does not
require it to be zero** before returning `IONIC_SALT`. Any disconnected drawing
with at least one charged fragment reaches that path, so a **neutral disconnected fragment
beside ions** can still be labelled an ionic salt. The engine must classify
independently. `SubstanceKind.IONIC_SALT` is not proof of a valid neutral
salt, and the existing classifier does not necessarily resolve the cases
below.

| Situation | v1 engine |
|---|---|
| Exactly one distinct cation species and one distinct anion species, `drawn_total_charge = 0` | Eligible for Mode B as a charge-neutral input; report drawn counts and the theoretical ratio as **separate** facts |
| Same two species, `drawn_total_charge ≠ 0` | Not a charge-neutral composition. May report `balance_two`'s theoretical ratio as a **diagnostic**. Must **not** present the drawing as that salt |
| More than two distinct ionic species, both signs, not several-cations-and-several-anions (two cations + one anion; one cation + two anions) | Classify from **drawn** charge (`charge_neutral` / `unbalanced`). Attach `balance_many` as a diagnostic: primitive all-species count vectors in `1..8`, at most 50, not ranked. Do not call `balance_two`. Do not infer a pairing. An empty bounded search is not a claim that no integer solution exists |
| Several distinct cations **and** several distinct anions | Ambiguous pairing: keep that code; do not invent NaCl+KBr versus NaBr+KCl. Still attach `balance_many` count vectors as diagnostics when the search is attempted |
| More than eight distinct ionic identities, both signs | Drawn-charge classification still applies. `balance_many` returns a typed species-cap **refusal**, not an empty successful search |
| Three or more ionic identities, all the same sign | Unbalanced (no opposite-charge partner). Do not call `balance_many` |
| Multiple copies of the **same** ionic species | One component identity; preserve the drawn count (`2 × Cl−` is one species, count 2) |
| Ionic pair plus disconnected **neutral** fragment | Ions follow the two-species rules above. Non-water neutrals are **unclassified extras**, not a coformer or solvate. Ordinary molecular water is counted separately as **drawn water** (below), not labelled a crystal hydrate |
| Drawn water beside a salt | Disconnected ordinary H2O (`fragment_key` `O`; charge 0) is `drawn_water_count` = sum of those `drawn_count`s. Not `[OH-]`, `[OH2+]`, H2O2, organics, or heavy water (`[2H]O[2H]` stays a distinct extra and is not ordinary H2O). Preview names the count; it is not `· n H2O` as a crystal formula |
| Listed hydrate (catalog) | Small cited rows of known `listed_n` for one cation identity and one anion identity. Evidence only: never invents water, never feeds `balance_two`, never rewrites ion counts. A match is not a phase |
| First-class crystal hydrate / non-water solvate | **Still out.** v1 does not emit a claimed crystal formula unit or treat ethanol as a solvate |
| Mixture of only neutrals | Not a salt (existing `MIXTURE` path) |
| One connected zwitterion | One molecule, not a cation/anion pair |

`formula_unit` in `substance.py` reports **drawn** multiplicities. The solver
must not treat those as already reduced.

### Mode B invariant: no automatic stoichiometric correction

Evaluate the input on its **actual drawn** multiplicities:

    drawn_total_charge = sum(component.count * component.charge)

Only `drawn_total_charge = 0` may be reported as a charge-neutral
composition of that drawing. `balance_two()` returns the unique reduced
theoretical ratio for the two charges. That ratio **must never silently
correct** an unbalanced drawing.

Example: `[Ca+2].[Cl-]` has drawn total charge +1. The theoretical Ca²⁺/Cl⁻
ratio is 1:2. The engine may say so as a diagnostic. It must not report the
drawing as calcium chloride. `[Ca+2].[Cl-].[Cl-]` is the balanced drawn
input.

Facts stay distinct in every Mode B result:

1. **Drawn counts** (component identity unchanged). `balance_many` receives
   one `(identity, charge)` per distinct ion and never uses `drawn_count` as
   a bound.
2. **Reduced theoretical ratio** from `balance_two` (binary only) **or**
   bounded primitive count vectors from `balance_many` (three or more
   identities). Those diagnostics never rewrite the drawing.
3. **Input charge validity** (`drawn_total_charge == 0` or not).

`perceive()` already refuses `[Na+].[Cl-].[K+].[Br-]` as ambiguous pairing.
The engine keeps that **code**. It does not invent which pair. Count vectors
that include every identity are a separate diagnostic
([source:salt_multicomponent_nomenclature] is nomenclature for component
lists, not a derivation of the integer search).

### `lattice_energy.py` — sibling, not a dependency

Two pathways already exist, and both **consume** a composition; they do not
define one.

- `kapustinskii()` — monatomic binary salts; a local GCD produces ion counts
  for the Kapustinskii formula. Refuses polyatomic ions because they need
  thermochemical radii, a different measurement.
- `volume_based_lattice_energy()` / `ionic_strength_term()` — any ion types,
  given a formula-unit volume (imported crystal). `2I = sum(n_k z_k^2)`.

The domain solver **must not import** this module to reuse GCD. Duplicate the
two-ion GCD in `domain/` (a few integer lines). Do not introduce a shared
chemistry-layer utility solely to DRY that. Lattice energy remains a later
consumer of an established composition, on a crystal or on a classified
binary salt, not a step of composition.

### `formulation.py` — do not extend

Energetic **mass-fraction** recipes with a required condensed-phase ΔfH. Wrong
question.

### `components.py` (ChEMBL parent) — opposite job

Strips counter-ions so compound properties run on the organic piece. The salt
engine must not select a parent and discard the ion.

### Naming salt multipliers — different job

Names a drawn salt. Does not compose one. The salt-multiplier naming test
named in an earlier research note is not in this tree.

## Modes

**A. Generate.** Three workflows; mixing them in one step without
explicit proton accounting is a refusal. Workflow 1 (`compose_mode_a`)
does not silently accept a metal hydroxide as an ordinary molecular
base. Workflow 3 is `compose_hydroxide_neutralization`.

1. **Two molecular neutrals** (organic or molecular parent + molecular parent
   acid/base). The ionization layer models proton transfer of the form
   `B + HA → BH+ + A−`, then `balance_two` runs on the resulting ions.
   Supplying acetic acid or sulfuric acid as a **molecular** parent is this
   path. **Metal hydroxides are not this path.** NaOH is ordinarily `Na+`
   and `OH−`; treating it as `B` is a `hydroxide_neutralization` refusal
   of `compose_mode_a`. Use workflow 2 if the user supplies `Na+`
   (already ionic, no invented protons), or workflow 3 for
   `HA + M(OH)_n`.
2. **Already ionic counter-species.** Supplying `Na+` or `SO4^2-` is not
   supplying the parent acid/base. The ion is used as given. The engine must
   **not** invent the hydrogens or charge needed to protonate a remaining
   neutral. A neutral organic base plus sulfate dianion does not, by itself,
   provide the protons for `BH+` or `BH2^2+`. Require one of: the organic
   parent already in its selected protonated state; a user-specified
   protonation transform with explicit proton-source accounting; or a
   modelled proton donor (neutral parent acid or other accounted source).
   Distinguish **supplied** ionic components from species **generated** by
   proton transfer.
3. **Metal hydroxide plus one molecular acid.** Spectator cation, hydroxide
   as proton acceptor, water as a **neutralization product** (not a hydrate
   field, not a salt component, not a Mode B extra):

   `M(OH)_n + n_acid HA → M^{n+} + n_A A^{z−} + n H2O`

   then `balance_two` on `M^{n+}` and `A^{z−}`. Keep `n` (hydroxide groups),
   `n_acid` (acid molecules consumed), and `water_count` (waters produced)
   as three integers even when they are equal. `water_count` is recorded
   on the composition (`ModeAComposition.water_count`; 0 for workflows 1
   and 2) and shown as a separate preview line. Conservation is
   multiplicity-weighted over hydroxide + acid on the left and the two
   ions **plus `n` H2O** (`WATER_COUNTS` = H2 O1) on the right.

   **Parser** (chem layer; structured `MetalHydroxideParse`, not a
   boolean). Metal = atomic number > 1 and not in the closed
   non-metal/metalloid set `H, He, B, C, N, O, F, Ne, Si, P, S, Cl, Ar,
   Ge, As, Se, Br, Kr, Sb, Te, I, Xe, At, Rn`. RDKit dummy/`*` is not a
   metal. `B(OH)3` is excluded because B is in that set.

   - **Disconnected:** any fragment order; one metal-only fragment (one
     metal atom, charge `z > 0`); `n` hydroxide fragments (`O`+`H`, one
     heavy atom, charge −1, one hydrogen); nothing else; **`z == n`**.
   - **Connected:** one component, only M/O/H, one metal, net **charge 0**,
     `n` = oxygen count ≥ 1. Each oxygen is bonded to the metal by a
     single or RDKit dative bond, carries exactly one H (implicit or
     explicit), and is not oxo. Charge-separated connected graphs are
     refused (use the disconnected form). The product cation is isolated
     `M` with charge `+n` and its own `fragment_key`; it is not the
     hydroxide molecule's identity.

   Hydroxide-like but unsupported (oxo such as FeO(OH), extra ligand,
   `z ≠ n`, two metals, dummy) is a **named refusal**, not
   `KIND_MOLECULAR_NEUTRAL` falling into workflow 1.

   **Acid ionization** in the window is the Neutrals unique **net −1**
   state. Polyprotic acids follow that unique −1 structure (sulfuric
   acid → hydrogen sulfate when that is unique −1). Do not present the
   result as fully deprotonated sulfate merely because the acid has two
   ionizable hydrogens. `deltaH` is acid H minus anion H; `n_acid` is
   the exact positive integer with `n_acid * deltaH == n`. pKa does not
   pick `n`, `n_acid`, the anion, or the ratio.

   Neutrals mode: exactly one recognized hydroxide and one uncharged
   molecular acid, **either field order**. Two hydroxides refuse.
   Hydroxide plus a supplied ion refuses (workflow 2 is Ions mode).
   Analyze, Ions, and Enumerate do not run this path.

**B. Analyze.** Already-charged disconnected fragments. Graph identity.
`drawn_total_charge` on the drawn counts. Neutral fragments stay in
`extras`. Ordinary molecular water among them is **drawn water**
(`ModeBResult.drawn_water_count`), a third water concept beside
neutralization water (`ModeAComposition.water_count`) and catalog
`listed_n`. Those three are never added together. Zwitterion is one
molecule. `balance_two` only when extras are set aside and **exactly one**
distinct cation species and **exactly one** distinct anion species remain
(drawn water does not enter `balance_two`). Three or more distinct ionic
identities with both signs: `balance_many` as a diagnostic; 2+2 stays
`ambiguous_pairing`; all-same-sign stays unbalanced without a many-ion
search. No silent correction of drawn counts. Hydrate catalog lookup stays
binary-pair only.

Hydrate catalog lookup (Analyze) only for that binary ion pair, including
an unbalanced pair. Verdicts, independent of `charge_valid`: `missing`
(no row — even if drawn water is present; the shipped catalog does not
know the pair, not that the hydrate is impossible); `listed_not_drawn`
(rows exist, drawn water is 0); `drawn_matches_listed`; `drawn_not_listed`.
Ions mode looks up listed n only and never emits `listed_not_drawn`.
Neutrals and Enumerate do not consult the catalog. Neutralization water
never becomes drawn water.

**C. Enumerate (v1).** Cartesian product of **candidate ionization states of
one selected two-component pair**. Deduplicate identical species+compositions.
Hard cap: **50** unique compositions. Order is **deterministic** for identical
inputs: user-specified fully specified states first, then ladder species in
the ladder's own index order, then by identity key. Record three integers:
**generated** (unique compositions before truncation), **returned** (at most
50), **omitted** (`generated - returned`). If more than 50 would be produced,
return those 50 in that order and those counts. Repeated runs of the same
input must produce the same ordered list and the same three counts. This is
**not** general multicomponent salt search.

## Bounded `balance_many` (Analyze diagnostic)

For two opposite-sign charges `z+` and `z-`, the reduced positive integers

`n_C = |z-| / gcd(|z+|, |z-|)`  
`n_A = |z+| / gcd(|z+|, |z-|)`

are unique. That closed form is **`balance_two` only**. `balance_many` refuses
fewer than three distinct identities so it cannot become a second, bounded
binary solver.

For `m >= 3` distinct identities with charges `z_i`, the enumerator solves

`sum n_i z_i = 0`

subject to `1 <= n_i <= 8` (`MANY_ION_COUNT_CAP`) and `gcd(n_1,…,n_m) = 1`.
Every hit includes every supplied identity exactly once. The search does not
take subsets, partition ions into several salts, or pick a smallest-sum
winner.

Further bounds: at most eight identities (`MANY_ION_SPECIES_CAP`); at most
50 returned hits (`MANY_ION_RETURN_LIMIT`, independent of `MODE_C_LIMIT`).
Species are sorted by identity; count vectors are lexicographic in that
order. `generated` is every primitive hit before truncation; `returned` is
`len(hits)`; `omitted` is `generated - returned`. Search continues after 50
so those integers stay exact. The first 50 are an ordering convention, **not
a ranking**.

A valid mixed-sign search with no hit in `1..8` is an empty `ManyIonBalance`,
not a refusal, and does **not** mean no unbounded integer solution exists.
Invalid input and more than eight identities are typed refusals.
`pairing_undetermined` is true iff the input has at least two cation
identities and at least two anion identities.

Zero charge, same-sign charges, and non-positive multiplicities remain
refusals of `balance_two` on the binary path. Same-sign Mode B drawings do
not call `balance_many`.

## Ionization versus pKa

Three objects, never interchangeable:

1. A predicted ionization **site**
2. A particular molecular **microspecies**
3. A complete ionic **salt composition**

A site does not prove a dominant solution species. A microspecies does not
prove an isolated salt.

**User-selected ionization must identify a structure.** A net charge alone
does **not**: several site arrangements can share a charge.

| User input | v1 |
|---|---|
| Fully specified ionic structure (drawing, molblock, or registry ion) | Accepted as the proposed state |
| Specific ionization-site selection that yields one structure | Accepted |
| Number of protons added or removed, when that maps to **exactly one** structure | Accepted |
| Desired net charge only | **Not enough.** Must not protonate whichever site is encountered first |
| Several valid structures at the same charge (alternative microspecies) | Present the candidates, or refuse to pick one automatically |

Protonation and deprotonation, when applied, must update **both** the
hydrogen count and the formal charge on the chosen structure.

**Already-charged input:** pKa compatibility is **not assessed**. The
protonation state is in the drawing.

### `pka_species_ladder.py` — optional adapter, limited reuse

The ladder is sequential macroscopic dissociation from a fully protonated
state, in a shared predicted-pKa order. It produces a series of structures,
not every microscopic state. It refuses the whole ladder when a site cannot
be mapped, sanitized, or given an acid/base direction, and when the parent
already has **explicit hydrogen atoms** (`explicit_hydrogens`). It carries
`LADDER_NOTE` (interacting sites, similar pKa values).

It is **not** a universal catalog of ionic structures. An adapter may expose
ladder species as *candidate states* for Mode C on structures the ladder
accepts. Every such result must propagate `LADDER_NOTE` and any refusal. Do
not broaden the ladder's scientific claim. Do not feed the integer solver a
pKa value.

### `pka_compatible` is evidence, not proof

Keep pKa out of `balance_two`.

For `B + HA ⇌ BH+ + A−`, a screening comparison under **comparable**
conditions is `ΔpKa = pKa(BH+) − pKa(HA)`, with `log10(K) ≈ ΔpKa`. That
favours proton transfer **in solution**. It does not establish a crystal.

For a polyprotic acid, use the **dissociation step that matches the proposed
ion**. Hydrogen sulfate is not "sulfuric acid is diprotic, so the salt is
2:1". A triprotic parent is not automatically assigned its third pKa when
the proposed anion is still protonated.

The same rule applies to a **polybasic** molecule. Sequential conjugate-acid
pKa values are different steps. Assessing `BH2^2+` with the first
protonation pKa of B is the same class of error as assessing `SO4^2-` with
the first pKa of sulfuric acid. `pka_compatible` must name the
protonation/dissociation step that corresponds to the **proposed
microspecies**, not reuse the first step for every subsequent one.

Record, when used: pKa value, measured vs predicted, solvent/medium,
temperature, ionic strength, uncertainty, and step identity. Do not compare
values from incompatible conditions as exact thermodynamic constants.

The claim name is **`pka_compatible`** (equivalently `acid_base_plausible` in
prose). Never unqualified `acid_base_supported`. The report states the
evidence, or that pKa was not assessed.

## Proton transfer and elemental conservation (Mode A from neutrals)

One reaction, written once:

    B + HA → BH+ + A−

The same accounting applies whichever parent is described as the acid or the
base. Do not treat a swapped writing as a second mechanism.

Conservation is **multiplicity-weighted over the complete formula unit**, not
a 1:1 pairing of two parent molecules. For a generated composition:

    sum over neutrals (n_parent * elemental_counts(parent))
        = sum over ions (n_ion * elemental_counts(ion))

Example:

    B + 2 HA → BH2^2+ + 2 A−

Compare one B and two HA against one BH2²⁺ and two A⁻. A 1:1 check of B
against BH2²⁺ would fail for the wrong reason (missing two hydrogens that
came from two HA).

Charge balancing and proton-transfer accounting stay separate:

- The ionization layer produces valid structures and named transformations
  (which protons moved, from where). It must not invent atoms.
- `balance_two` only assigns integer multiplicities from charges.
- The assembly layer verifies **formula-unit** conservation: total element
  counts, total hydrogen (explicit and implicit, not double-counted),
  isotopes where the representation supports them, and total charge before
  versus after the modelled transfer (the ions' `sum n_i z_i` is 0; the
  neutrals' net charge is 0).

Combined formula is summed from component element counts, never by
concatenating formula strings.

An already supplied ion skips this transfer and is used as given (Mode A
workflow 2). Combining a remaining **neutral** with that ion still requires
explicit proton-source accounting; the generator must not treat "neutral
parent + counterion" as a complete acid-base reaction.

## Evidence (independent dimensions, not a scale)

| Claim | Means | v1 |
|---|---|---|
| `charge_valid` | For Mode B: `drawn_total_charge = 0`. For a generated composition: `sum n_i z_i = 0` at the **assigned** multiplicities. Theoretical `balance_two` output does not make an unbalanced drawing valid | Required to report a charge-neutral composition |
| `structurally_consistent` | Structures, charges, formulas, valences, and identities internally consistent | Required for a successful composition |
| `pka_compatible` | pKa evidence for the stated proton-transfer step under stated conditions | Optional; **absent / not assessed** for already-charged input |
| `experimentally_established` | An identifiable reference for **this** composition | Unset in v1 |

A result can be charge-valid and structurally consistent with no pKa and no
reference. An experimental salt can be referenced while the predicted pKa
model is uncertain. Charge validity does not mean crystallizable, stable,
pharmaceutical, or isolated.

## Data model

Multiplicity lives on the **composition**, not on the component.

An ionic component is more than `(id, formula, charge, mass)`:

- stable identity (graph key as in the identity policy above; no atom maps)
- molecular structure (canonical representation; **primary**)
- molecular formula (presentation)
- formal charge
- molecular mass
- isotope information (in the structure)
- provenance (drawing fragment, user state, registry row, ladder species)
- ionization-state identifier, if applicable
- parent-structure identifier, if generated from a parent
- proton-transfer transform, if generated
- source of the ionic-state definition (registry citation, user, ladder)

### Ionic-species registry

A general catalog of **ions**, not a pharmaceutical counterion whitelist:
anions from parent acids, cations from parent bases, permanently charged
ions, monatomic and polyatomic inorganics, organic ions. Each row
distinguishes the neutral parent, the actual ionic structure, charge, and
ionization relationship. Curated rows need source metadata in
`docs/sources.toml`. Presence in the registry does **not** mean
pharmaceutical acceptability or safety. `HSO4−` and `SO4^2−` are different
rows.

v1 catalog is small and cited (hydrohalides, sulfate / hydrogen sulfate,
phosphate ladder, acetate, nitrate, plus a few organic ions as examples).
Unusual species still pass through the same machinery if the user supplies
the structure and charge.

## Test matrix (v1)

**Mathematics.** Opposite-sign two-ion GCD for +1/−1, +1/−2, +2/−1, +2/−2,
+3/−2; reject charge 0, same-sign, negative multiplicities; large |z|;
reduce when drawn counts share a factor. Property: every successful
`balance_two` has total charge 0 and is the smallest positive integers.
**Identities and drawn multiplicities are unchanged** when the theoretical
ratio is calculated (the ratio is a separate fact).

**Mode B correction forbidden.** `[Ca+2].[Cl-]` unbalanced (drawn +1);
`[Ca+2].[Cl-].[Cl-]` balanced; `[Na+].[SO4-2]` unbalanced; `[Na+].[Na+].[SO4-2]`
balanced; `[Na+].[O-]` is not sulfate (identity ≠ formula guess).

**Structure.** Same formula and charge, **different constitution** (must not
collapse); stereo; isotopes; explicit hydrogen; atom maps stripped from
identity; no tautomer/resonance merge; permanent charge (quaternary
ammonium, no protonation required); unsanitizable structures refuse;
implicit-H formulas still distinguish graphs.

**Ionization selection.** Net charge only is refused or listed as candidates;
two microspecies at the same charge are not auto-picked; site-specific
selection is accepted. Net-charge listing tries N, O, P and S sites only, so
a carbon deprotonation of acetic acid is not treated as a competing microspecies.

**Acid-base / Mode A.** Monoprotic; diprotic first vs second deprotonation
(hydrogen sulfate vs sulfate); triprotic with partial deprotonation; one
basic site; several basic sites (do not assume max protonation); polybasic
second protonation assessed with the **matching** conjugate-acid pKa, not the
first; `B + 2 HA → BH2^2+ + 2 A−` multiplicity-weighted conservation;
user-selected **structure** with pKa unused; pKa missing or incomparable;
**neutral base + supplied sulfate** without a proton source is refused, not
auto-protonated; **NaOH + HA** is not two-neutral proton transfer
(`compose_mode_a` still refuses); workflow 3 composes it with water as a
product; unique −1 does not invent sulfate from sulfuric acid.

**Classification.** Balanced binary; net-charge-nonzero drawing not reported
as the theoretical salt; **unclassified** non-water extra (not labelled
coformer/solvate); drawn ordinary water counted separately; zwitterion vs disconnected ions;
two cations + one anion / one cation + two anions: drawn-charge code plus
`balance_many` diagnostic; several distinct cations and anions ambiguous
(count vectors still listed, not a pairing); repeated identical components
(drawn vs reduced); ethanol + benzene not a salt.

**Conservation and output.** Multiplicity-weighted elemental and hydrogen
conservation on proton transfer; combined formula vs independent element
arithmetic; mass vs independent RDKit component-mass sum; original identities
and drawn counts preserved beside the theoretical ratio; extras not mixed
into a crystal hydrate field. Drawn water is a count as drawn. Workflow 3
conservation includes neutralization water and does not write a hydrate
field. Mode C: identical inputs → identical order and the same
generated / returned / omitted counts.

Handbook checks: **one printed formula unit at a time**, not a bulk table.

## Intended modules (when code exists)

Named implementation modules. This document's citations stay on files
that already exist.

- domain salt_stoichiometry — `balance_two`, `balance_many`, `compose_mode_a`,
  `compose_hydroxide_neutralization`; no RDKit; no lattice-energy import.
- chem salt_components — graph identity; Mode B around `perceive`
  fragments, **not** `_components()`'s `(formula, charge)` key.
- chem salt_ionization — fully specified user states; optional ladder
  adapter; proton-source accounting when a counter-species is already ionic.
- chem data ionic_species (JSON) — general ions, cited.
- chem data salt_hydrates (JSON) — listed `n` for a binary ion pair, cited (`src/openchem/chem/data/salt_hydrates.json`).
- chem salt_hydrates — loader; identities must equal `fragment_key`.
- domain salt_hydrate_evidence — lookup vs drawn-water verdict; no RDKit.
- chem salt_assembly — element counts; multiplicity-weighted formula-unit
  conservation; evidence record.

UI: Tools > Salt Composition, companion to the pKa view, never presented as a crystal.

## Explicitly out of scope (unchanged)

- CIF import and COD search. Roadmap already decided (2026-09-16): search by
  formula or name plus fetch-by-ID **together**, through `net.py`, disk cache,
  no network tests. That is finding a **measured** deposit. It is not this
  engine. Crystal structure prediction from a drawing remains refused
  (`docs/SCIENTIFIC_LIMITATIONS.md`).
- Ion-pair 3D geometry and conformer packing. Disconnected ionic fragments
  are not a meaningful pose; the application already embeds a salt on top of
  itself (documented for sodium acetate). The engine must not interpret
  composition as coordinates.
- Crystal lattice reconstruction.
- Crystal hydrate formula units and non-water solvates (ethanol as solvate).
  Drawn ordinary water may be counted; listed n is evidence only.
- Pharmaceutical safety or acceptability.
- Unbounded or ranked multicomponent formula picking; inferred pairings;
  claiming a double-salt crystal phase. Bounded `balance_many` is an Analyze
  count-vector diagnostic only.
- Automatic full deprotonation of polyprotic acids in workflow 3 (unique
  −1 only).
- Treating neutralization water as a first-class hydrate/solvate.

Preserve `substance.py`'s distinction: an ionic **association** is not a
covalent bond, carries no length, and must never grow a fake edge.

## Order of work after this note is accepted

1. Review this file. Amend it here if a contract statement is wrong.
2. Separate implementation plan (tests first for `balance_two`). Not
   authorized by this revision.
3. Mode B on real drawings: graph identity, `drawn_total_charge`, no silent
   correction, >2 ionic species refused.
4. Fully specified user ionization, proton-source rules, small cited registry.
5. Mode C state pairs with deterministic truncation; pKa as annotation only.
6. UI.
7. Mode A workflow 3 (metal-hydroxide neutralization), library plus
   Neutrals-mode dispatch.
8. Drawn water count and listed-hydrate evidence (Analyze / Ions lookup).
9. Bounded `balance_many` (Analyze diagnostic; not a pairing or crystal).
