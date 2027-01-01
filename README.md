# OpenChem Studio

[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![Platform: Windows](https://img.shields.io/badge/platform-Windows-lightgrey.svg)](docs/QUICKSTART.md)

A desktop chemistry workbench that draws, visualises, computes, docks and
names molecules in one offline application.

It combines a 2D structure editor, two 3D viewers, 63 calculators, molecular
docking, quantum chemistry, IR and NMR prediction, batch screening over a
whole project, regulatory intelligence, and an offline IUPAC naming engine —
no account, no network, no per-seat licence. What sets it apart is
not the feature count but the standard applied to it: every number the app
reports is benchmarked against literature or a reference implementation
before it ships, and each prediction is labelled with the confidence it has
actually earned rather than presented as equally authoritative. Several
plausible features were built, measured, and deliberately **not** shipped.

![The main window — 2D editor and the Properties panel](docs/images/main-window.png)

| | |
|---|---|
| ![Electrostatic potential mapped onto a surface](docs/images/esp-surface.png) | ![Docking poses with interaction analysis](docs/images/docking.png) |
| A continuous scalar field painted onto a molecular surface | Docked poses, scores and per-pose interaction analysis |
| ![Predicted NMR spectrum for caffeine](docs/images/nmr.png) | ![The contents of a receptor structure, chain by chain](docs/images/receptor-contents.png) |
| Predicted ¹³C shifts on the structure, the peak spectrum and the signal table | Every chain in a deposit, before deciding what to dock against |

## Verified features

Each capability below carries the measurement behind it. Methods and sample
sizes are in [docs/VALIDATION.md](docs/VALIDATION.md).

**Offline IUPAC naming.** A vendored deterministic engine names structures
nothing has ever registered, with no model and no network. Every generated
name is parsed back with OPSIN before it is shown -- and withheld when its
stereodescriptors contradict the structure, which is separate from a name that
merely leaves stereochemistry out. **187/187** on the naming
benchmark, scored by structural round-trip rather than string equality, with
stereochemistry **11/11 and nothing silently flattened** — the best ML
alternative managed 5/11 and quietly dropped three. Known
compounds resolve against PubChem instead, and names
carry their source and whether they are `exact`, `derived` or `parsed`.

**NMR prediction, three ways.** A HOSE-code lookup over an nmrshiftdb2 index
with a *measured error per confidence band* — held-out MAE **1.12 / 3.36 /
10.00 ppm** for good / medium / rough environments across 24,280 carbons.
ORCA ab initio shielding with TMS calibration. And a hybrid that picks
per atom on measured expected error, chosen on a development split of
DELTA50 and confirmed on molecules it never saw.

**Molecular docking.** AutoDock Vina, with **49 curated receptors** carrying
binding-site boxes validated by redocking their own crystallographic ligands.
Per-pose interaction analysis, chain exclusion, and a box that refuses to run
when it contains no receptor.

**Reaction tables.** File ▸ Reaction Table takes an equation you write and gives the limiting reagent, what to
weigh or measure, theoretical and percent yield, atom economy and an E-factor from the listed inputs. It never
predicts or balances, leaves a value blank with its reason rather than assuming one, and is checked against a
worked aspirin example.

**A solution calculator.** Tools ▸ Solution Calculator works out what to weigh for a molar solution, or how to
dilute a stock, and saves it in the project with a name and notes.

**Project export.** File ▸ Export Project as SDF writes every molecule to one file, with names and, if you ask,
the computed properties.

**Series analysis.** Tools ▸ Series Analysis tabulates molecules around a shared core: the group at each attachment
point, drawn, with any molecule that does not fit listed and explained. It also lists matched pairs and a two-position
grid of any stored property. It is saved in the project and exports to CSV or SDF.

**63 calculators across 22 categories** — physicochemical, topological,
geometric, surface, medicinal-chemistry, ADMET, quantum, stereochemical and
regulatory. Each is labelled `empirical` or `ab_initio` where a basis exists
to state one.

**Batch mode over a whole project**, and the analytics that need it. Any set
of calculators across every molecule, as a sortable table whose cells keep
the provenance and the empirical/ab-initio label the single-molecule views
carry — measured at **181 molecules × 63 columns in 1.7 s**. Then
correlation with the coefficient stated, deterministic PCA over the
descriptor matrix, Butina clustering, per-column distributions, and virtual
screening against the curated receptors. The correlation view is the in-app
form of the check that overturned this project's own hERG result: on a real
181-molecule set it puts molecular weight against Labute surface area at
**r = +0.984**, the same scale as the size confound it exists to catch.

**IR spectra from a calculation already being run.** ORCA's `opt_freq`
computes a full vibrational analysis and only its thermodynamic totals were
being read. Frequencies, IR intensities and normal modes now come out of the
same job, with each mode classified as a stretch, bend or torsion by
internal-coordinate decomposition — methane's five bends and four stretches,
acetone's two methyl rotors and no others. Benchmarked against NIST CCCBDB:
MAE **64.7 → 27.6 cm⁻¹** with a fitted scaling factor of **0.9666**, which
lands inside the published B3LYP band. Intensities are checked by symmetry
rather than a table, because group theory gives an exact answer: every
IR-silent band came back at **0.00**.

**Structural annotation from the naming engine.** The IUPAC engine works out
ring systems, functional groups, stereocentres and atom numbering on the way
to a name, and all of it was discarded. Now surfaced as per-atom colouring on
2D and 3D, as IUPAC locants drawn beside the atoms in the editor and in the
Atom Inspector, plus a derivation tree showing how a name was built and an AI tool
that answers "why is this carbon numbered 4?" from the engine's own record
rather than from recollection.

**Regulatory intelligence.** Which frameworks have something to say about a
structure — never whether it is legal. Rules separate the regulation's
verbatim text from our machine reading of it, carry assumptions and
limitations, and explain a near miss: diisopropyl fluorophosphate reports
*has phosphoryl, P–F, O-alkyl; lacks the P–C bond*, which is the whole
distinction from a scheduled agent. A "no match" always states which rulesets
ran and how complete they are. See [benchmarks/regulatory/](benchmarks/regulatory/).

**Structure handling.** PDB, mmCIF, BinaryCIF and gzip, detected by content
rather than extension, including the deposited biological assembly rather
than only the asymmetric unit.

## What it does, and what it does not

The honest version of a comparison table: this one is about our own software.

| Does | Evidence |
|---|---|
| Deterministic offline IUPAC naming | 187/187, [benchmarks/naming/](benchmarks/naming/) |
| NMR shift prediction with per-band error | 24,280 held-out carbons |
| Docking with validated binding-site boxes | 49 curated receptors; redocking 7 of them, 0.16–0.71 Å |
| 2D editing, 3D visualisation, macromolecules | Ketcher, 3Dmol, Mol\* |
| Plugin extension without touching the core | [docs/PLUGIN_SDK.md](docs/PLUGIN_SDK.md) |
| IR spectra with mode character | MAE 27.6 cm⁻¹ scaled, [benchmarks/ir/](benchmarks/ir/) |
| Batch screening across a project | 181 molecules × 63 columns in 1.7 s |

| Does, with stated caveats | The caveat |
|---|---|
| Electrostatic potential surfaces | two methods, side by side and labelled: point charges (instant, no ORCA; Gasteiger, EEM or QEq) still have no lone-pair directionality or sigma holes; the ab initio surface has both, [benchmarks/esp/](benchmarks/esp/) |
| Dipole moments from Gasteiger, EEM or QEq charges | none is accurate for magnitude: mean absolute error 0.79, 1.79 and 1.69 D against 15 experimental dipoles; a model that declines a molecule says so, [benchmarks/charges/consumers/](benchmarks/charges/consumers/) |
| Crystal structures from a CIF: cell, symmetry, density, coordination shells, powder pattern, EQeq partial charges | a crystal must be **measured** — see the "does not" row below. The charges reproduce every one of the 3,452 atoms of the method's own twelve MOFs, and are still not DFT charges (0.11–0.24 e per atom from ESP-derived ones, carried on every result). Disorder is refused rather than resolved, and that is the common case: 4 of the 6 CIFs used as test structures decline, [benchmarks/charges/periodic/](benchmarks/charges/periodic/) |
| ADMET predictions | tiered Basic/Advanced/Research; accuracy is the vendor's held-out figure, not ours — the shipped model trained on all of TDC ([benchmarks/admet/](benchmarks/admet/)) |
| pKa (optional sidecar) | no solvent model |
| Interaction energy decomposition (LED) | only the total energy is an observable — ORCA's own words — and the split into electrostatics/dispersion/charge transfer is scheme-dependent. No counterpoise correction, so binding is over-estimated (BH₃·CO: −36.6 kcal/mol against ~−25 experimental). Aromatic partners cost ~3× their size, and nothing drug-sized is a candidate |
| Molecular dynamics | vacuum, no thermostat, no solvent, no periodic boundaries |
| Hypervalent molecules (ClF3, BrF3, ClF5, SF4, SF6, PF5, XeF2/4, iodine(III) reagents) | drawn, held and given a measured 3D starting geometry (no energy, no relaxation). On the ones RDKit refuses only eight calculators run (elemental analysis, mass spectrum, substance analysis, oxidation states, per-atom surface area, three topology ones; ORCA also works) and the rest decline with a reason; on the ones RDKit accepts most calculators run but some are weaker (SF6 polarizability 21% low, with a warning). [docs/SCIENTIFIC_LIMITATIONS.md](docs/SCIENTIFIC_LIMITATIONS.md) |
| hERG | a risk-factor checklist, explicitly not a prediction |
| Continuous integration | the suite and the naming, regulatory and ruleset checks gate every PR on Windows. Six benchmarks stay hand-run because they need ORCA, Vina or a multi-hundred-MB sidecar that no hosted runner can install |
| Regulatory screening | an intelligence report, NEVER a compliance determination. Ships 4 rulesets across 2 domains (CWC Schedules 1–3, DEA listed chemicals — 91 rules); the other 12 domains register empty and say so, and a screen can be dated to ask what applied then. One rule knowingly over-broad at precision 0.50, [benchmarks/regulatory/](benchmarks/regulatory/) |
| Solubility | ESOL baseline (~1.3 log RMSE), pH curve, and a bounded BCS screen that answers PASS/FAIL only when both bounds agree. Non-aqueous solubility for 91 solvents is a **lookup** on both sides — a compound nobody measured is refused by name. The non-aqueous shift cannot be validated (its coefficients were fitted to that endpoint); what is scored is the composite, MAE 0.68 against ESOL's own 0.61 on the same compounds, [benchmarks/solubility/](benchmarks/solubility/) |
| Derived scores: a formula of your own over the application's numbers, as a sortable column of the project table | always labelled *user-defined, unvalidated* and never a prediction; units are checked and never converted; two estimates of one quantity cannot be combined; it reads results that already exist and starts no calculation; today it reads the drawing's numbers only. [docs/WHATS_NEW.md](docs/WHATS_NEW.md) |
| AI Assistant that reads the stored results and runs the quick calculators itself | works with Anthropic, OpenAI-compatible (including a local Ollama), the Claude CLI and the Cursor CLI; anything slow, large or unclassified waits for your **Approve**; ORCA and Vina jobs are described and started from their own panels. Checked in the real window with a scripted provider, and live on a local Ollama model, the Claude CLI and the Cursor CLI (one model and one prompt each), [docs/AI_CALCULATION_BRIDGE.md](docs/AI_CALCULATION_BRIDGE.md) |
| Lewis acid-base pairing from stored ORCA runs | reproduces the documented BH₃/CO and BF₃/CO numbers within 0.01 eV at B3LYP/def2-SVP on ORCA 6.1.1 (preregistered gate, [benchmarks/lewis_gate/](benchmarks/lewis_gate/)); no other method, solvent or molecule is covered, and the three lines of evidence are never combined into one score |

| Does not | Why |
|---|---|
| ML-based naming | licence-blocked, and measurably worse than the deterministic engine |
| Solvent-dependent pKa | needs a QM/COSMO-RS-scale undertaking |
| Missing-residue repair | measured and rejected — unsafe near a binding site |
| macOS / Linux packaging | untested; source install may work, unverified |
| Derived scores over other 3D numbers (force-field energies, the smallest radius from the centroid, Bird's index, per-ring HOMA values, torsions, the dipole's components and other charge models, ASA+ and ASA-) | not offered: the ten shape descriptors, eight of Geometry Analysis's sizes, HOMA's highest and lowest ring value, the Gasteiger dipole's magnitude and five surface numbers are, read from the conformer every calculation uses (a salt has none of the sizes, the dipole or the surface numbers; HOMA only from an ORCA-optimised geometry; the dipole only of a neutral species; the accessible areas only at the default probe on the structure as it is) |
| The assistant starting an ORCA or Vina job | it describes the job and a person starts it from its panel |
| Crystal structure prediction — a lattice from a drawing or a SMILES | an open research problem, not a missing menu item: real polymorphs sit under 1 kJ/mol apart, below the error of the methods ranking them. A crystal enters only as a measured structure |

## Why this is built differently

The project's rule is that **claims are measured, not asserted** — and the
sharpest evidence for that is what is missing. Miller polarizability, HLB,
the TSEI steric index and a trained NMR shift model were each built far
enough to be measured, failed to beat what was already there or could not be
validated against a primary source, and were dropped. Each refusal is
recorded in the code where the feature would have gone, with the numbers.

The same discipline applies to what did ship. The naming benchmark has twice
overturned a conclusion reached without it. The docking receptor library
exists because redocking exposed a whole class of bug where the receptor
handed to Vina and the receptor read back by the analysis were not the same
receptor.

See [docs/SCIENTIFIC_LIMITATIONS.md](docs/SCIENTIFIC_LIMITATIONS.md) for what
each prediction can and cannot tell you.

## Install

**From a release** — Windows, no Python required, runs fully offline.
Download from [Releases](https://github.com/xaerogonzo/OpenChem-Studio/releases)
either the **installer** (`OpenChemStudio-v<version>-windows-x64-setup.exe`) or the
**zip**. The installer asks whether to install for just you (no administrator needed)
or for all users, adds a Start menu entry, replaces an older version cleanly, and
its uninstaller asks whether to also remove your settings and the caches and
downloaded tools (it never touches your saved project files). For the zip,
**extract all of it into a new folder** (running the `.exe` from inside the zip preview
cannot work, and extracting over an older version can mix two versions' files), then run
`OpenChemStudio.exe`. Ship the whole directory; the `.exe` alone does nothing. It is
~720 MB unpacked, almost all of it PySide6 — QtWebEngine alone is a full Chromium, and
the app hosts three web views. Each release lists a `SHA256SUMS.txt`; checking a download
against it (for example `certutil -hashfile <file> SHA256`) detects a damaged download,
but it is a checksum, not a signature. **The installer and the exe are not code-signed
yet**, so Windows SmartScreen may say "unknown publisher" the first time: choose More
info, then Run anyway.

**From source:**

```bash
uv sync --extra ai --extra network --extra openbabel
uv run python -m openchem.main
```

Full instructions, including the test suite and building your own
distributable, are in [docs/QUICKSTART.md](docs/QUICKSTART.md).

## Optional external tools

None are required. The app runs without all of them, and each missing tool
degrades to a clearly-labelled "not installed" state rather than an error.
All are installed from **Tools > External Tools**, into a configurable data
directory rather than into the application. That opens the External tools
section of **Edit > Settings** (Ctrl+,), which also holds the app's other
preferences.

| Tool | Unlocks |
|---|---|
| AutoDock Vina | molecular docking |
| ORCA | ab initio quantum chemistry, NMR shielding, geometry optimisation |
| nmrshiftdb2 index | the HOSE-code NMR lookup and the hybrid predictor |
| AiZynthFinder | the synthesis planner behind the Synthesis panel; Set Up Automatically builds a separate Python environment, or Browse an existing one |
| Knowledge Vista (`kv`) | nothing in the app; a separate program that keeps track of where your paper library is, for the development tools to use |
| pkasolver | numeric pKa, and true Henderson–Hasselbalch logD |
| ADMET-AI | hERG and CYP predictions alongside the rule-based checklist |
| Temurin JRE | OPSIN name parsing, and the naming round-trip verification |

They are deliberately not bundled: several are multi-gigabyte, individually
optional, and separately licensed.

## Documentation

Everything lives in [`docs/`](docs/):
[Quickstart](docs/QUICKSTART.md) ·
[User Guide](docs/USER_GUIDE.md) ·
[Validation](docs/VALIDATION.md) ·
[Scientific Limitations](docs/SCIENTIFIC_LIMITATIONS.md) ·
[Architecture](docs/ARCHITECTURE.md) ·
[Roadmap](docs/ROADMAP.md) ·
[Plugin SDK](docs/PLUGIN_SDK.md) ·
[What's new](docs/WHATS_NEW.md)

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). It is
worth reading first, because this project has an unusual bar: a new claim
needs a measurement, and "I measured it and it was not better, so I did not
ship it" is a perfectly good outcome for a pull request.

## Code signing policy and privacy

Releases are **not code-signed yet**; the project is applying to the
[SignPath Foundation](https://signpath.org/) for free signing, and until then Windows
SmartScreen may say "unknown publisher" (More info, then Run anyway). The program
collects nothing about you: no accounts, no telemetry, no update checks. It contacts
other services only when you use a feature that needs one. The signing policy, who
approves a release, and the list of every service the program can contact are in
[docs/CODE_SIGNING_POLICY.md](docs/CODE_SIGNING_POLICY.md).

## License

GPL-3.0-or-later — see [LICENSE](LICENSE).

The licence is GPL because the project optionally links against Open Babel's
Python bindings, which are GPL. RDKit (BSD) and PySide6 (LGPL) are both
GPL-compatible, so they do not force the choice; Open Babel does.

## Sources

Every paper, dataset, legal text, standard and bundled library this project
rests on is registered in [docs/SOURCES.md](docs/SOURCES.md), with what uses
it and how far the citation has been checked. It is generated from
`docs/sources.toml` and guarded by `tests/test_sources_are_current.py`, so a
citation that bypasses it, an entry for a deleted feature, or a bundled
library with no licence file all fail the suite rather than going unnoticed.

It records provenance, not correctness: it cannot tell you a citation points
at the right paper, and it does not establish licence compatibility. Both
limits are stated at the top of the document.
