# Which refused calculators could be verified next on a held hypervalent structure

Measured 2026-12-05 by `refused_survey.py` (results: `refused_survey_result.txt` / `.json`), on ClF3, BrF3, ClF5,
BrF5 and IF7 handed the held (unsanitised) Mol with its VSEPR conformer, bypassing the boundary through
`registry.compute`. The registry has 62 calculators; 10 are in `HYPERVALENT_VERIFIED_CALCULATORS`; 52 were surveyed.
**This verifies nothing.** A returned number is not a pass (see the note on `HYPERVALENT_VERIFIED_CALCULATORS`); the
tiers below are a ranking of where an independent oracle exists, which is a judgement, not a measurement.

## What the 52 did

* **Refuse by themselves (23, all five molecules alike):** `admet_ml`, `pka`, `ionisable_sites` (sidecar not set up),
  `regulatory_screen` (cannot sanitise: stays a refusal, see the design), `bird_aromaticity`, `homa_aromaticity`,
  `huckel_analysis`, `huckel_pi_density` (no ring / no pi system), `isoelectric_point`, `pka_microspecies` (no
  ionisable centre), `dipole_moment`, `orbital_electronegativity`, `molecular_dynamics` (element outside the parameter
  set), `detonation`, `oxygen_balance`, `steric_analysis` (no donor atom), `alignment_3d`, `lewis_adduct`,
  `markush_enumeration` (input required), `nmr_database` (not built), `hansen_solubility`, `joback_properties`
  (not a structure), `griffin_hlb`.
* **Raise (1):** `gasteiger_charge_at_ph` (Dimorphite-DL returns no protonation state for ClF3).
* **Return a result (28):** the rest. All 28 returned finite output on all five molecules; none was checked.

## The 28 that return a result, in the order I would verify them

**Tier A: structural, an independent oracle exists by definition (cheap).** These are answers a hand check or the
`stereo_elements.py` rule settles.

1. `stereocenters`, `stereo_descriptors`, `stereoisomers`. Rule: a centre with more than four neighbours is not
   assessed (`MAX_STEREO_COORDINATION`). **Observed inconsistency:** `stereo_descriptors` says "1 centre(s) with
   five or more neighbours" for ClF5 and only "No stereo elements" for ClF3 and IF7. IF7 has seven neighbours, so it
   should carry the same statement; the other two are unchecked. `stereoisomers` was not read at all.
2. `ring_systems`, `structural_frameworks`, `functional_groups`, `locants`, `substructure_search`, `torsion_table`
   (rotatable bonds 0), `tautomers`, `resonance_forms`. All five molecules are acyclic stars, so the right answer is
   known by hand (no rings, no framework, no rotatable bond, no tautomer). Little can go wrong, and the value is
   mostly in not showing a refusal for a structure the person drew.
3. `polar_surface_area`. TPSA counts N, O, S and P only, so 0.00 is right by definition for all five; its 2D
   companion row says "Could not build the dominant microspecies" and would need an honest wording.
4. `hbond_sites` (0 donors, 0 acceptors): the definition (`rdkit-hbd-hba`) is the oracle, but whether F on a Cl(III)
   centre should accept is a chemistry question, so check what the definition says before claiming it.

**Tier B: an oracle exists, but needs a chemistry source.**

5. `iupac_name`: the local engine cannot derive a name for any of the five ("Could not derive a ..."); the shown name
   is PubChem's lambda name (`trifluoro-lambda3-chlorane`, `pentafluoro-lambda5-chlorane`,
   `heptafluoro-lambda7-iodane`). The oracle is PubChem itself and a network call, so this verifies a lookup, not the
   engine.
6. `lewis_sites`: reports ClF3 as four donor sites including the chlorine, and every fluorine as a donor with a lone
   pair. No oracle held; ORCA could supply one (a charge or Fukui comparison) at real cost. Do not ship on a table.

**Tier C: scope, not correctness. Keep refused.** The method is outside its training domain, so a number is not the
method's number. `cns_mpo`, `bbb_descriptors`, `logd`, `solubility` (ESOL), `crippen_logp_contrib`,
`crippen_mr_contrib`, `polarizability` (21% low for SF6, measured earlier), `atomic_polarizability`,
`tsei_projection`, `hbond_vs_ph`, `major_microspecies`, `interaction_analysis`, and `surface_analysis` (its
polar/hydrophobic split is built on charges that do not exist: ClF3 gives ASA_P 148 of 184 A^2 and IF7 gives
ASA_H 0.00; the geometry-only ASA is already verified as `atom_sasa`).

## Limits of this survey

Five held molecules only; RDKit-accepted hypervalent molecules (SF6, PF5, XeF4, SF4) take the ordinary path and are
covered by `ACCEPTED_RESULT.md`. Outputs were read through their first facts, not exhaustively. Nothing was compared
with an external reference.

## Outcome (2026-12-05)

Tier A items 1, 2 and 3 were verified (`tests/test_hypervalent_structural.py`, 46 tests, hand oracles) and added to
`HYPERVALENT_VERIFIED_CALCULATORS`: `stereocenters`, `stereo_descriptors`, `stereoisomers`, `ring_systems`,
`structural_frameworks`, `functional_groups`, `torsion_table`, `tautomers`, `resonance_forms`, `polar_surface_area`.
One real defect was found and fixed: the "not assessed" sentence of `stereo_descriptors` depended on RDKit perceiving a
stereo element, so IF7 (seven neighbours) read "No stereo elements"; `unassessed_centres` now lists every atom over
four neighbours (a mutation check: the unfixed code fails the IF7 tests). **Not verified, still refused:** `locants`
(the engine answers "No IUPAC numbering available", an honest absence), `substructure_search` (its default pattern is
a carboxylic acid; there is nothing hypervalent to test), `hbond_sites` (item 4, the definition question is open),
and all of tiers B and C. The oracle for these ten is "nothing to find", so passing says they do not invent
something, not that they model hypervalent chemistry.

## Second outcome (2026-12-05): the five that were left open

`hbond_sites`, `locants`, `substructure_search`, `iupac_name` and `lewis_sites` are verified in
`tests/test_hypervalent_remaining.py` (41 tests) and on the allowlist, each with a stated limit:

* `hbond_sites`: 0 donors and 0 acceptors follows from the module's own definition (N, O, S and aromatic n/o/s only) and
  equals RDKit's `CalcNumHBD`/`CalcNumHBA`. Whether fluorine on a hypervalent centre could accept a hydrogen bond is not
  tested; the definition is a convention.
* `locants`: no numbering is invented. Its sentence says the structure "is named by a retained name", which is the general
  text for any structure with no numbering and is not shown to be true of these; left as it is.
* `substructure_search`: counts follow the formula; the default pattern (a carboxylic acid) matches nothing.
* `iupac_name`: the lookup sends `FCl(F)F`-style SMILES and reports PubChem's answer, which is held to the formula PubChem
  returned and to the IUPAC lambda name worked out by rule (`trifluoro-lambda3-chlorane` ... `heptafluoro-lambda7-iodane`).
  The answers are recorded in `tests/fixtures/pubchem_held_hypervalent.json` and the test never uses the network. **The
  local naming engine still cannot name these molecules**; this verifies the lookup only, which sends the structure to NCBI
  as for any molecule.
* `lewis_sites`: the lone-pair counts equal a hand VSEPR table (centre 2, 2, 1, 1, 0; each fluorine 3), every fluorine is a
  donor and never an acceptor, the centre is an acceptor (and a donor exactly when it has a lone pair), and the signs agree
  with ORCA Hirshfeld (centre +0.51 to +1.00, fluorines negative, `held_charges_result.json`). **Not verified:** donor
  strength, which pair donates, the size of the sigma hole; the report states those limits itself. Mutation checks: a lone
  pair count off by one fails 7 tests, a fluorine admitted as an H-bond acceptor fails 6.
