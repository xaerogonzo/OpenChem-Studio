# Hypervalent structures RDKit accepts: measurement, 2026-11-30

Measurement only. Nothing in the application was changed. Scripts: `accepted_scan.py` (every calculator through `DescriptorService`, 15 molecules, 945 cells), `accepted_oracles.py` (charge models against ORCA Hirshfeld, rule committed before the run; raw output in `accepted_oracles_result.txt` and `.json`).

**Two corrections to what was assumed before.**
1. `defect_scan.py` calls the registry directly and so skips the non-finite guard (WP1, in `DescriptorService`); its NaN flags are raw output the application already refuses.
2. `tools/calculator_census.py` attaches its conformer with the raw embedder (`generate_conformers(optimize=False)`), which gives SF6 bonds of 1.41 to 2.48 A and angles of 10 degrees: a shape the application never builds (its conformer path, `search_conformers`, builds the VSEPR octahedron at 1.561 A). Every geometry-dependent census cell for these molecules is an artifact; the first scan here gave SF6 a 1.74 D dipole for that reason. `accepted_scan.py` uses the application's conformer path.

## What the application shows for the seven stars (SF6, PF5, XeF4, XeF2, SF4, IF5, PCl5)

Census classes over 63 columns (62 calculators plus the always-on set) x 7 molecules: 288 ready, 104 limit, 21 needs-input, 28 needs-setup, 0 fault, 0 errors logged. The columns where a star gets a class no ordinary control gets: `gasteiger_charge_at_ph`, `orbital_electronegativity` (refused where Gasteiger is undefined, by the non-finite guard), `polarizability` and `atomic_polarizability` (refused for xenon; the WP4 warning is on the rest), `tsei_projection` (xenon), `molecular_dynamics`. One FAULT among the three embedded centres: `molecular_dynamics` on PIDA, "the simulation became unstable at 2 fs".

## Findings that have a reference

| # | Calculator | Molecules | What the app shows | Reference | Reading |
|---|---|---|---|---|---|
| 1 | `dipole_moment` (Gasteiger) | IF5 | 0.00 D | ORCA B3LYP/def2-SVP, same geometry: 2.937 D | **Silently wrong.** Gasteiger is undefined (NaN) on I and F; the dipole code reads an undefined charge as zero, so it reports no dipole for a molecule that has one. |
| 2 | `dipole_moment` | PF5, XeF4, XeF2, PCl5 | 0.00 D | ORCA 0.000 D | Right by symmetry, but computed from undefined charges, so the zero is a coincidence of the shape. SF6 0.00 and SF4 0.98 (ORCA 0.736) have defined charges; for scale, the ordinary controls differ from ORCA by 0.07 (ethanol) and 0.9 D (DMSO). |
| 3 | `surface_analysis` ASA+ / ASA- | PF5, XeF4, XeF2, IF5, PCl5 | 0.00 and 0.00 | no reference; the split rests on Gasteiger charges that do not exist here | **A split of undefined charges shown as zeros** (not as "not computed"). SF6 (0 / 215.2) and SF4 (23.7 / 170.6) have defined charges. The areas themselves (ASA, vdW) do not use charges. |
| 4 | Charge models against ORCA Hirshfeld (rule: error on the stars no worse than the model's own error on eight ordinary molecules, plus 0.05 e) | 7 stars | see below | ORCA Hirshfeld (deciding), Loewdin (sensitivity) | see below |

Charge models, heavy atoms, absolute error against Hirshfeld, stars against controls:

| Model | Result | Detail |
|---|---|---|
| Gasteiger | **INCONCLUSIVE** (undefined on 5 of 7) | defined on SF6 and SF4 only: S +0.431 against Hirshfeld +0.692, +0.379 against +0.589 (errors 0.26 and 0.21, inside the controls' 0.36); undefined (NaN) on PF5, XeF4, XeF2, IF5, PCl5 |
| EEM, Bultinck 2002 | **REFUSED** on all seven | no parameters for S, P, Xe, I, Cl |
| EEM, Ionescu 6-31G* and 6-31G** | **REFUSED** on all seven | no parameters for F (and the centres) |
| QEq | **FAIL** (Hirshfeld): E_stars 0.950 against E_controls 0.611 + 0.05; Loewdin (sensitivity only) PASS, 0.740 against 1.265 | refused on XeF4 and XeF2 (no Xe). The centre charge is too high: P in PF5 1.637 against 0.687 (+0.95), P in PCl5 1.017 against 0.394 (+0.62), S in SF6 1.059 against 0.692 (+0.37), S in SF4 0.871 against 0.589 (+0.28), I in IF5 0.965 against 0.936 (+0.03) |

So: the three EEM sets already refuse honestly, Gasteiger's undefined values are caught by the guard where it applies, and QEq returns centre charges 0.3 to 0.95 e too high on P and S centres by the deciding reference (the reference dependence is large: Loewdin passes it).

## Findings with no oracle (finite, unvalidated, listed so none is read as checked)

- `steric_analysis` on PF5 reports donor atom P1 with a 206 degree cone angle; P(V) in PF5 has no lone pair, so it is not a donor. SF6 refuses (`NO_DONOR_ATOM`), PF5 does not. A valence-model failure by reasoning, not by a measured number.
- `logd`, `cns_mpo`, `bbb_descriptors` and `solubility` on SF6, IF5 and XeF4 return numbers built on Crippen logP (SF6 3.17, IF5 2.99, XeF4 1.68) and Crippen's typing of these atoms is unvalidated; XeF4, PF5, IF5 and PCl5 also react with water, so a solubility has no defined meaning. No measured logP or solubility was checked.
- `lewis_sites` lists fluorine lone pairs as donors on SF6 and a donor Xe on XeF4; plausible, not checked.
- `polar_surface_area` is 0.00 on all seven (no N or O; correct by the definition).

## Already handled, re-confirmed

Non-finite numbers refused by `DescriptorService` (WP1), stereocentre counts (WP2), Dreiding typing (WP3), polarizability warned for five or more neighbours and for xenon and multi-bonded halogens (WP4), geometries from the VSEPR table (WP6). `CLAUDE.md`'s line that SF6, PF5, XeF4 and SF4 "keep those defects" is out of date for all of these.

## Fixed afterwards (2026-11-30): findings 1 to 3

An undefined Gasteiger charge is no longer read as zero: `evaluate_charges` refuses it (so the dipole and the ESP pane), `dipole_from_charges` and `electrostatic_potential_for_conformer` refuse a non-finite charge, the Inspector dialog declines, and the ASA+/ASA- split says it was not computed. IF5 now has no dipole line instead of 0.00 D (ORCA 2.937 D). Tests: `tests/test_undefined_gasteiger.py`. Finding 4 (QEq on hypervalent P and S centres) became a warning on the result (`geometry_charges.qeq_hypervalent_note`), not a refusal. The findings with no oracle are unchanged.

## What I would change, not done (as written before the fix)

Findings 1 to 3 share a cause: a Gasteiger charge that is undefined (NaN) is turned into zero by the dipole code and the surface split instead of making the number undefined. The fix is to refuse those two numbers when any atom's charge is undefined, as `evaluate_charges` already can. QEq (finding 4) would get a warning or refusal on P and S centres, to be decided. Findings with no oracle stay as they are, labelled.
