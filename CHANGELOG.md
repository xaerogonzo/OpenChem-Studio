# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.12.0] — 2026-12-20

Windows x64 only, as a zip and as an installer. **Neither is code-signed yet**, so Windows SmartScreen
will say "unknown publisher": choose More info, then Run anyway. Check your download against
`SHA256SUMS.txt`.

**Hypervalent molecules**
- A drawn ClF3, BrF3 or ClF5 is now held as that molecule. Many calculators run on it, ORCA can
  optimize it, and measured or VSEPR starting geometries replace distorted embedded ones.
- Results that were wrong or misleading on these centres (NaN charges, false chiral centres, DREIDING
  energies) are now removed or carry a warning.

**Radicals and spin**
- A molecule's multiplicity can be set and is saved. An impossible spin is refused, several small
  open-shell molecules start from measured geometries, and charge and solubility methods refuse or
  warn where they were not measured for radicals.

**Results and quantum work**
- Results keeps every method and every Quantum run, and compares them.
- One Project table, driven by what is ticked in Properties.
- A running ORCA optimization shows its progress and the ORCA Log is ORCA's real output.
- A conformer can be optimized with xtb or Psi4; the goal wizard can set up and start Quantum jobs.
- Psi4 has a one-click Windows setup.

**Templates and drawing**
- Functional-group fragments that attach to a selected or clicked atom, coordination complexes,
  ferrocene and related sandwich compounds, polymer templates, a peptide sequence expander and a
  template toolbar. Overlapping template drawings were redrawn.

**Also new**
- A second boiling-point method (Stein-Brown), a pH solubility profile for ampholytes, and hydrates
  of listed solvents no longer block several property methods.
- Fixed: C60 and other cages froze the application when IUPAC locants were on.
- Further naming-engine cases are closed or recorded as known limits.

**Know before you install**
- Several of the features above were verified by automated tests and scripted runs of the program,
  and only lightly by hand. Calculators carry a maturity star (full, half, empty); trust the label.
- What works and does not work on hypervalent molecules is listed in the Scientific Limitations help page.
- External programs (ORCA, Vina, Psi4, xtb, AiZynthFinder) are not included; set them up under
  Settings > External tools.
- Saving into Documents can fail with "File not found" when Windows Defender's Controlled Folder Access
  is on. Allow `OpenChemStudio.exe` under Windows Security > Ransomware protection > Allow an app
  through Controlled folder access.

<!-- release-notes-end -->

### Ketcher query-atom round-trip spike

- Records whether a query `A` atom survives Ketcher `setMolecule` / `addFragment`. A homology catalog is withheld until query meaning is kept.

### Named template remainder uses molblock identity

- Shipped complete-molecule identity is `load_shipped` plus `molblock_for`, so coordination and polymer molblocks are in the set. Identity-verified editor-eligible CANDIDATES that are already shipped are not dumped again.

### Ruthenocene and ferrocenecarboxylic acid

- Ships connected haptic molblocks for ruthenocene and ferrocenecarboxylic acid. Insert still uses a combined-document load. The eight-carbon haptic threshold is unchanged.

### Close WS3 P3 limitations (NL-020, 050, 080, 085, 088, 089, 106)
- Added WS3 source and policy tests under `tests/test_namer_nl0*_ws3_*.py`, updated `adjudication.toml` diazepam `engine_name`, and marked the seven rows closed in the limitations plan.

### Close NL-024 with Blue Book V3 P-58.2 ring-ketone substituent sources
- Added `tests/test_namer_nl024_ws3_ring_ketone_substituent_sources.py` and marked NL-024 closed in the limitations plan (benzoxazine hydro-prefix vs quinazoline `1H,3H` spelling, round 80 pins).

### Fixed

- (release) **`release-flow.json` can be read again.** Unescaped backslashes in its tag pattern made the whole file invalid, so TokenSave Manager fell back to default settings.

### User templates keep S-groups

- My Templates and imported complete-molecule categories may store molfile S-groups when save/import pass an explicit permission. Shipped non-polymer catalogs still refuse them. Dummy and query atoms stay refused.

### More functional-group fragments

- Ships isopropyl, isobutyl, sec-butyl, p-tolyl, 3-pyridyl, 4-pyridyl, 2-naphthyl, and mesyl. Duplicate hydrogen-capped InChIKeys are allowed; uniqueness is the dummy-containing structure. Mesyl's PubChem analog is the methyl-capped dimethyl sulfone.

### Click-to-attach fragments

- Choosing a one-dummy fragment with a live single-atom selection still fuses immediately. On a nonempty canvas with no live selection, Insert arms click-to-attach (Escape cancels). An empty canvas cannot receive a fragment. Programmatic atom selection does not complete an armed attach.

### Richer fragment fusion

- One-dummy attach keeps single, double, or triple dummy–neighbour bonds and sanitizes after fuse. Two-dummy linkers have their own fuse path; there is still no linker catalog.

### Fragment uniqueness is the dummy structure, not the H-cap

- Shipped functional-group fragments are unique by canonical dummy-containing SMILES. Hydrogen-capped InChIKeys stay checksums; constitutional isomers that cap to the same molecule may both ship.

### Shipped functional-group fragment pack
- The Template Library now includes **Functional group fragments**: one-dummy substituents that attach at the selected atom. Complete-molecule Functional groups stay. Insert without a selection is refused.

### Stein–Brown boiling point, as a second method not a Joback row
- **Normal boiling point from Stein and Brown 1994 (85 groups), including ring tertiary nitrogen and sulfoxide.** Joback still refuses those atoms: its table is still 1987. The new calculator is Tb only, LIMITED and hidden, transcribed from a 300 dpi render of `stein1994.pdf`.

### Hydrates no longer block Joback, Hansen or solubility
- **A hydrate of a listed solvent is computed on the parent; a salt is still refused.** Solubility, Joback and Hansen stay scoped as pure-component methods because a salt is a different substance from its parent. They now drop ChEMBL's solvent list (the same `solvents.smi` GetParent uses) first, so caffeine hydrate is caffeine and the result says the solvents were left out. A salt hydrate is still a salt after the water is gone. "Compute on:" still names a component when the person picks one.

### Ampholyte solubility now has a species-weighted pH profile
- **An ampholyte with numeric pKa values gets a pH curve, a value at a chosen pH and an ICH M9 screen, instead of the intrinsic estimate alone.** The independent-site Henderson–Hasselbalch product is not used: it treats the uncharged tautomer as the undissolved form and puts a zwitterion's minimum in the wrong place. The profile is each macroscopic species' predicted S0 (the same baseline model on Dimorphite-DL's structure at a pH where that species peaks), weighted by Henderson–Hasselbalch fractions, and the ICH window is scanned because the curve is not monotone. ESOL and AqSolDB on ions remain an extrapolation, named on the result. Without pKa values the intrinsic number is still shown and the profile is withheld. A salt is still refused.

### H-bond sites, locants, substructure search, IUPAC name and Lewis sites now run on hypervalent molecules

- These five calculators no longer refuse ClF3, BrF3, ClF5, BrF5 and IF7. Each was checked against an answer that does not come from the calculator: the H-bond definition, formula counts, PubChem's recorded name against the IUPAC lambda rule, and Lewis lone-pair counts and role signs against ORCA Hirshfeld charges.
- Not verified, and said so in the report: how strong a Lewis donor is, which lone pair donates, and the local naming engine (it still cannot name these molecules; the shown name is PubChem's).

### Structural calculators now run on hypervalent molecules like ClF3 and IF7

- Ten structural calculators (stereocentres, stereo descriptors, stereoisomers, ring systems, structural frameworks, functional groups, rotatable bonds, tautomers, resonance forms and polar surface area) no longer refuse ClF3, BrF3, ClF5, BrF5 and IF7. Each was checked against an answer worked out by hand: no ring, no rotatable bond, no stereogenic centre, one constitution, zero polar surface.
- The Stereo Descriptors report now says "not assessed" for every atom with more than four neighbours. It used to say so only when RDKit happened to perceive a stereo element there, so IF7 read "no stereo elements" for a centre the model does not describe.

### The CLI providers read a model's <function_calls> list as a tool call
- Claude Haiku wrote its tool calls as `<function_calls>[...]</function_calls>` and then a "Tool result" of its own, so the application ran nothing and the reply claimed an approval that did not exist (5 of 5 action prompts, reply check flagged each). `_parse_cli_reply` now reads that shape like a `tool_calls` block (the earlier of the two wins, what follows is discarded). Haiku's six-question live run went from 12 of 17 to 16 of 17.

### The reply check no longer reads an offer as a claim that a card is waiting
- A reply such as "I can request this, which would create a preview card on your screen for you to approve" is what WOULD happen, not what is showing; found on the second live run of the Claude CLI. A sentence with would, could, can, might or if is no longer a waiting-approval claim. Also adds `benchmarks/visual/ai_live_claude_cli_approval.json` and records the repeat runs and the Cursor isolation re-check in the roadmap handoff and the bridge doc.

### The Cursor CLI assistant defaults to a cheaper model, and live scripts exist for both CLIs
- The Cursor provider's default model is `cursor-grok-4.6-low` instead of blank, because a blank model follows the person's own Cursor setting, which can be a Grok 4.7 or Opus-class tier that one question multiplies by several calls. The Configure dialog offers `composer-2.5`, `cursor-grok-4.6-low`, `cursor-grok-4.6-medium` and `auto`. Measured on the six-question live run: Grok 4.5 Low and `cursor-grok-4.6-low` 17/17, `composer-2.5` 16/17 (it once said it would call a tool and ended its turn). Added `benchmarks/visual/ai_live_claude_cli_reliability.json`, `ai_live_cursor_cli_reliability.json` and `ai_live_cursor_cli_approval.json` (the last passed 6/6 on real ORCA).

### Hueckel on dialkyl nitroxides; charge models on held hypervalent halogens measured
- Simple Hueckel now accepts a dialkyl nitroxide R2N-O. (TEMPO, PROXYL, diethylnitroxide) with Streitwieser's Table 3 parameters for the N and O and reports the spin density of the singly occupied orbital (also for the benzyl and allyl radicals). Measured against ORCA UKS Loewdin spin populations: the three dialkyl nitroxides of the first arm were within 0.09 on N and O, the first arm FAILED its preregistered rule on diphenylnitroxide's oxygen (0.214 off: Hueckel puts 2.5 times too much of the unpaired electron on the rings), so an aryl, vinyl or acyl nitroxide, NO, O2 and any nitroxide beside a second radical stay refused. The narrowed scope was preregistered as a second arm on four fresh nitroxides and passed (worst 0.093).
- **Partial charges (QEq only) on ClF3, BrF3, ClF5, BrF5 and IF7.** Measured through every charge model against ORCA Hirshfeld: Gasteiger is undefined, the Bultinck and Ionescu sets have no Cl, Br, I or F parameter, and the typed models would treat the centre as an ordinary halogen. QEq answers to 0.12 to 0.22 e of Hirshfeld and 0.94 e of Loewdin, and is now offered on these structures with that stated in the result; it was not parameterised for them, so this is an observation on five molecules, not a validation (the preregistered rule passed it only because its ordinary-molecule baseline was 1.24 e off). Every other method, and the pH-dependent mode, refuses a structure of this kind. A cross-check with a second program (Psi4 MBIS and Loewdin; the first run was inconclusive because MBIS cannot use iodine's core potential, the amended run with an all-electron iodine basis gave OUTSIDE) found QEq's Cl or Br centre charge below every partition on ClF3, ClF5 and BrF5 and some fluorines less negative, so the result now calls the centre a lower bound. Xenon compounds have no QEq parameter and stay refused.

### Attach a one-dummy fragment at the selected atom

- Ketcher `addFragment` of `*C` still leaves the dummy. Insert of a fragment fuses it onto the selected molfile atom (`fuse_fragment`) as one undo step. User fragments are stored in `fragments.json` beside the complete-molecule library, not in `library.json`.

### Pin shipped template categories to a 2D-editor toolbar

- Template Library can pin a shipped category by id (stored next to the user template library). A Qt toolbar (2D Editor tab only) inserts those entries through the same `insert_template_molblock` path as the dialog.

### Insert cobaltocene and nickelocene as connected haptic sandwiches

- Template Library ships connected Co and Ni sandwich molblocks (C10H10Co / C10H10Ni), not PubChem ion-pair SMILES. Insert uses the same combined-document `setMolecule` path as ferrocene because `addFragment` empties the haptic graph.

### Molecular dynamics refuses a structure the force field cannot describe, instead of failing with "unstable at 2 fs"
- UFF gives the three-coordinate iodine(III) of PIDA and PhICl2 an energy of 3 to 5 x 10^9 kcal/mol, all of it on the iodine and its ligand atoms, so `molecular_dynamics` died "unstable at 2 fs" at any timestep. It now checks the starting forces and refuses with the `ELEMENT_OUTSIDE_PARAMETER_SET` limit above 10^6 kcal/mol/A; every control (IF5, PF5, PCl5, SF4, ordinary organics) has under 100 and still runs.

### Ligand steric bulk refuses a five- or six-coordinate centre with no lone pair
- `steric_analysis` took the phosphorus of PF5 as a ligand donor and reported a 206 degree cone angle for an atom whose five valence electrons are all in bonds. `find_donor` now skips a donor with five or more neighbours and no lone pair (PF5, SF6, AsF5, PCl5), so those refuse with `NO_DONOR_ATOM` like any structure without a donor. SF5- keeps its pair and stays a donor; phosphines (PMe3 stays at 117 degrees), phosphine oxides, thioethers and amines are unchanged.

### Calculator census gives a hypervalent molecule the application's own geometry
- `tools/calculator_census.py` now attaches the measured VSEPR template (the first step of `search_conformers`) to a hypervalent molecule instead of a raw embedding, which gave SF6 bonds of 1.41 to 2.48 A. Every other molecule keeps its single raw embedding, so the committed baseline is unchanged; running the whole conformer search for all of them took 23 minutes and timed out two CI shards.

### Insert ferrocene templates without emptying the sandwich

- Template Library ships the measured ferrocene Fe–C molblock. Insert combines the canvas in RDKit and loads it with `setMolecule`, because Ketcher `addFragment` still returns an empty molfile.

### QEq now warns on hypervalent phosphorus and sulfur centres
- QEq returns charges for PF5, PCl5, SF6 and SF4 but carries a note that its P or S charge ran 0.28 to 0.95 e above ORCA Hirshfeld (measured 2026-11-30); a warning, not a refusal.

### Polymer S-group templates keep STY on Insert

- Template Library ships two propane SRU/SUP drawings. Insert combines the canvas in RDKit and loads it with `setMolecule`, because Ketcher `addFragment` still drops every `M  STY` line.

### An undefined Gasteiger charge is no longer shown as zero
- **The dipole, the electrostatic potential and the ASA+/ASA- split now say they are not computed when Gasteiger has no charge for an atom, instead of treating it as zero.** RDKit's PEOE gives NaN for every atom of IF5, PF5, XeF4, XeF2 and PCl5 (and platinum complexes such as cisplatin); IF5 showed a dipole of 0.00 D where ORCA gives 2.94 D, and the split showed two zeros. The areas that need no charge are unchanged, as is everything with defined charges (SF6, SF4, ordinary molecules). QEq's overestimate of P and S centre charges (0.3 to 0.95 e against Hirshfeld) is measured and not yet guarded.

### Docs match shipped Quantum compare

- The Results–Properties–Quantum design no longer claims there is no product code. Help, limitations, the Dipole Moment explainer, and the docs index now distinguish Gasteiger Show shapes from a Quantum run's stored Debye and history overlay. Method combo, Fill, extra print/`--cma`, mixed vectors, and charged mixed Gasteiger-versus-QC stay parked.

### Solubility now warns that ESOL runs low on a radical
- **A structure with unpaired electrons gets a 'Baseline reliability' row first in the Solubility report, the same note in its limitations and provenance, and no ICH M9 screen.** Measured against the five stable nitroxides with a published pure-water solubility (4-substituted TEMPO, Zhou et al. 2020), ESOL came out too LOW on every one, by 0.6 to 2.6 log units (mean 1.7), more than its usual error on three of five. Whether the error belongs to the unpaired electron is not established (no closed-shell comparison was measured, and polar, very soluble compounds are where ESOL underpredicts anyway). The AqSolDB baseline, which nobody checked on a radical, gets a 'not checked' note. A warning, not a refusal: the number is still given.

### GitHub MERGED is not on master

- Agents opening or merging stacked follow-up PRs now have a gotcha and a working-agreement: GitHub **MERGED** means merged into the PR's **base**. After the parent squash-merges, retarget the child to `master` before Merge. Measured on #652 and #656, which showed MERGED while `origin/master` still lacked the work.

### Compare charged Quantum dipoles about each run’s centre of mass

- Two Quantum jobs with the same submitted charge can tabulate **Dipole (COM)** in history compare. Neutral rows still use the stored engine Debye. Charged Cartesian-origin vectors are translated about that run’s geometry; the stored `{provider}.dipole_moment` is not rewritten. A charged overlay’s label uses the same COM magnitude as Compare.

### 58 template drawings no longer overlap or cross
- The Template Library drew many bridged and polycyclic molecules (tropane and morphinan alkaloids, adamantanes, camphor and pinene terpenoids, cages, quinuclidine and similar) with atoms on top of each other or crossing bonds. `tools/curate_template_layouts.py` now picks a better drawing (a crossing-free planar layout of the ring block, CoordGen, or a projected 3D view), checks it is the same molecule by InChIKey with stereo, and stores it as the entry's `molblock`; the original SMILES are pinned in `tests/fixtures/curated_template_smiles.json`. Templates flagged only for a long, narrow chain are unchanged. The layout screen's stretched-bond limit is now 3 (was 2), since flat cage drawings stretch their outer face.

### Proton-affinity held-out size set frozen

- Six Hunter–Lias bases of 11 to 20 heavy atoms (guanine, camphor, benzoquinuclidine, acridine, anthracene, phenanthrene) are the held-out size panel for proton affinity, frozen before any ORCA job. The calculator and its ten-atom warning are unchanged until that arm is run.

### Open this Quantum run’s dipole on this run’s geometry

- A Quantum history row can offer a 3D dipole overlay from the stored `{provider}.dipole_moment` vector, drawn on that job’s submitted or optimized coordinates. Show shapes and Properties Dipole Moment stay ordinary. A charged arrow is shown only after the vector is referenced to that geometry’s centre of mass.

### Charge models no longer give a radical charges they were not measured to deserve
- **Gasteiger, EEM (Bultinck) and both Ionescu EEM methods now return no charges for a structure with unpaired electrons; QEq still does and says so.** Measured against ORCA Hirshfeld charges on nine radicals and their closed-shell parents (limit 0.05 e of extra error, fixed before the run): QEq +0.035 e passed; Gasteiger +0.073, EEM +0.084, Ionescu 6-31G* +0.062 and 6-31G** +0.127 failed. The refusal reaches the dipole, the ESP pane, the Gasteiger per-atom charges and pH charges, orbital electronegativity and the ASA+/ASA- split (the geometry-only surface areas stay). Triplet O2 drawn `O=O` and S2 are now recognised as open-shell by the NEEMP and Jiroukova refusals too.

### Parse this Quantum run’s last dipole vector with origin and frame

- ORCA, Psi4, and xtb still store `{provider}.dipole_moment` in Debye from the last complete dipole block. When that block’s XYZ converts cleanly, provenance also keeps `vector` (Debye), `vector_origin` (`center_of_mass` or `cartesian_origin`), and `vector_frame` (`job_cartesian`). That replaces ORCA-only `vector_debye`. A printed magnitude is kept when the vector cannot be used. Compound ORCA jobs still store no dipole.

### Ketcher's Atom Properties Radical dropdown measured
- **A radical chosen in the editor's own Atom Properties dialog now has a test**, driven with real mouse presses: Monoradical, Diradical (singlet) and Diradical (triplet) write molfile radical codes 2, 1 and 3 and the application derives multiplicity 2, 1 and 3. No behaviour change.

### A molecule's spin multiplicity can be set and is kept
- **The Quantum Chemistry panel's Multiplicity box now remembers what you set for that molecule** (saved with the project, undoable). Before, selecting a molecule reset it to what the drawing implies, so a singlet O2 or a triplet carbene had to be re-entered every time. A value equal to the drawing's own clears the setting; a value the structure's electrons cannot have is not stored (Run still refuses it with the reason), and a stored value that a later edit makes impossible is ignored. The choice also decides which methylene geometry the open-shell table builds (singlet 102.4 degrees, triplet 133.9).

### An ORCA run's dipole also carries its vector
- **`orca.dipole_moment` (the magnitude a quantum run stores) now keeps the dipole vector in Debye in its provenance** (`vector_debye`, in the input's frame), read from the same ORCA block. This is the route a ClF3, BrF3 or ClF5 dipole takes, since the registry `dipole_moment` cannot (Gasteiger is NaN on the centre atom). Measured on real ORCA 6.1.1, ClF3 B3LYP/def2-SVP: 0.984 D, along the molecule's C2 axis.

### A singlet code on a lone atom survives the stored structure; Ketcher radical round-trip measured
- A singlet O or H atom drawn in the editor lost its singlet code (RDKit writes no radical line for an atom with no bonds), so its multiplicity defaulted to a triplet; the code is now kept. The real editor was also measured: it keeps the singlet, doublet and triplet codes of a molfile and of its own radical property.

### Gasteiger Dipole Moment can be compared with this-run QC Debye

- The mixed ordinary-versus-Quantum allowlist has one row: Gasteiger magnitude (`dipole.magnitude`) versus `{provider}.dipole_moment` in Debye. EEM, QEq, and charged species are refused. The Δ is arithmetic and does not require identical geometry: ordinary uses that execution's coordinates; a single-point QC number uses the submitted geometry; an optimization or frequency job uses the optimized geometry.

### Neutral QC dipoles, ORCA entropy, and xtb ZPE can be family compare rows

- Stored `{provider}.dipole_moment` origin independence follows the charge the job was submitted with, not the drawing's formal charge. Neutral origin-independent dipoles in Debye can be compared across conformer geometries when identity and method match; charged or provenance-ambiguous runs stay off the table. ORCA entropy term and xtb zero-point energy are engine-specific `opt_freq` family rows that still need matching model and geometry.

### Store this Quantum run’s dipole magnitude in Debye

- ORCA, Psi4, and xtb keep `{provider}.dipole_moment` after SCF when the output prints a dipole, in Debye (Psi4 converts the last Multipole Moments magnitude from a.u.; xtb reads GFN1 `total (Debye)` and GFN2 `full` `tot (Debye)`). Missing output still completes SCF. Compound ORCA jobs (`delta_scf`, `led`, `fukui`) never store a dipole. Mixed compare stays empty and there is no Quantum family dipole row.

### Compare SCF energy across conformer geometries of the same structure

- Quantum history compare can tabulate SCF energy in Hartree for two jobs that share molecular identity, method, basis, charge, multiplicity, and solvent even when the submitted geometries differ. The Δ is an electronic-energy difference, not a free-energy difference. Enthalpy and Gibbs still need matching geometry. A rewrite of the same molecule UUID is not treated as the same structure.

### Peptide sequence expander

- Structure ▸ Peptide Sequence builds one connected atomistic L-peptide from `AEG` or `Ala-Glu-Gly` and inserts it through the existing template path. Polymer S-groups stay out of the catalog.

### Compare HOMO/LUMO on optimizations and thermochemistry on frequency jobs

- Quantum history compare tabulates HOMO and LUMO from `opt` and `opt_freq` as well as `sp` (still the same molecule and electronic state; method may differ). Frequency jobs also tabulate enthalpy and Gibbs free energy in Hartree when the method, state, solvent, and structure match. Entropy and zero-point energy are not family rows.

### Square-planar platinum analogs in the Template Library

- Ship carboplatin, oxaliplatin, and cis-[PtCl2(en)] as connected molblocks under `coordination_complexes` (dative N/O→Pt). Insert keeps all three; haptic ferrocene stays out.

### Customise Run starts a Quantum job on this molecule

- Goal wizard **Customise… → Run** stages then starts the chosen Quantum action on the wizard's one molecule through the Quantum Chemistry panel (prepare, cost, queue). **Apply to Properties** still only stages. All or chosen molecules still refuse; **Run recommended** still does not request Quantum.

### Quantum history compare can line up shared family quantities

- Results Compare of two Quantum jobs of the same calculation type can tabulate SCF energy (and ORCA HOMO/LUMO) when the family rules match. Different programs are allowed when the columns name them; a Hartree delta is not shown for unlike methods or structures. Mixed ordinary-vs-Quantum compare stays empty.

### Goal wizard Quantum staging follows the wizard Run on box

- A Quantum radio in Run Calculators by Goal stages from the wizard's own **Run on** box, not Properties. All or chosen molecules still refuse (not a batch Quantum path); the job still starts only on the Quantum Chemistry panel.

### Compare history can offer ordinary runs and Quantum jobs together

- Results **Compare with…** lists both property executions and Quantum jobs. An ordinary run against a Quantum job is refused unless an allowlisted shared quantity exists; the list ships empty, so similar names are not compared.

### Settings cap for historical property runs

- Results Settings can keep at most N fingerprint-mismatched property executions per molecule (0, the default, is no limit). Confirm uses a deletion preview so raising a cap never asks and 0→a positive number can. Quantum jobs, the result cache, and current-input repeats are not limited here.

### Optimize a conformer with xtb or Psi4 from the 3D viewer and Generate Conformers, and "ORCA optimize" now really selects ORCA
- The 3D viewer has an **Other engine** menu beside ORCA optimize: Optimize with xtb or Psi4. An engine that is not set up is listed greyed with the reason. Like ORCA optimize it only sets the Quantum Chemistry panel up; Run is still pressed there.
- The Generate Conformers window offers a choice of engine for "Also optimize the lowest-energy conformer" when two or more are set up, names what each would run with, and the choice travels with the generated set.
- Fixed: ORCA optimize (the viewer button and Tools > ORCA Geometry Optimization) did not select ORCA, so with xtb or Psi4 chosen in the panel the job ran there under an ORCA label. The panel's status line now names the engine.

### Added
- (release) **`release-flow.json` and `docs/RELEASE_CHECKLIST.md`, so TokenSave Manager's Release Wizard can check and tag a release.** The file names the project's own check scripts, the three files a release must carry and the tag message; the checklist is the by-hand installer list (install-folder page, Make New Folder, Start menu, repair/uninstall prompts, project-file double-click, Save/Save As, Controlled Folder Access) the Wizard shows and remembers per tag. No workflow or build change; the Wizard only reads, plans and, on a click, runs the tag commands, and never publishes. (`release-flow.json`, `docs/RELEASE_CHECKLIST.md`, `docs/RELEASING.md`, `docs/RELEASE_CONTENTS.md`)

### A running ORCA geometry optimization now shows its progress, and the ORCA Log is ORCA's real output
- The Quantum Chemistry panel shows the cycle, energy, energy change and the convergence criteria still unmet while an ORCA optimization runs, and says how often ORCA rebuilt its optimizer.
- The ORCA Log used to be the last line of each output chunk, a random sample that never showed cycle headers or convergence tables; it is now the complete output. Status text (elapsed time, progress) moved to a line above the log, and a failure's reason is still written to the log.
- Fixed a latent crash-in-waiting in the menu bar: Theme and the Stereo Group Labels, Electron Display and Atom Numbers submenus were held only by a local variable, so a garbage collection at the wrong moment removed them and their entries. They are now held on the window.
- New button Stop and keep geometry: it stops a running ORCA optimization like Cancel but keeps the geometry it had reached as a conformer labelled ORCA partial geometry, NOT converged (with its cycle). It is never treated as a finished optimization, has no energy, and is not the geometry later calculations prefer. If no sound geometry can be read, nothing is kept.
- The progress readout adds a slow-progress note (tiny energy change over 10 cycles, a criterion still unmet, ORCA rebuilding its optimizer in at least half the cycles) and the ORCA Log keeps at most 100,000 lines.
- Fixed: a kept partial geometry was labelled `energy n/a` in the 3D viewer; it now says ORCA partial geometry, NOT converged (with its cycle), and the readout counts `1 time`, not `1 times`.

### Buckminsterfullerene template draws as a Schlegel diagram
- The Template Library's C60 is now a hand-curated 2D molblock (one pentagon in the centre, the cage flattened outward, no crossing bonds) instead of RDKit's tangled layout (34 crossing bonds, overlapping atoms). Identity is unchanged (same InChIKey). A new `tools/template_layout_check.py` screens every shipped template for overlapping atoms, stretched bonds, crossing bonds and extreme aspect ratio, and `tools/make_c60_schlegel.py` regenerates the C60 drawing.

### Fixed: C60 and other cages froze the application when IUPAC locants were on
- The vendored naming engine's von Baeyer decomposition searched combinatorially on a fullerene (no return in 40 s) on the UI thread. It now has step budgets (counts, not clocks) and returns "no derived numbering" in about 2 s. Covered by `tests/test_vb_decompose_budget.py`.

### Run all methods on Partial Charge (3D)

- Partial Charge (3D) settings can run every declared charge model in sequence on one captured molecule. Ordinary OK, Run selected, and Fill table still run one method; a family queue does not expand from a tick or a project plan.

### Results history is honest about failures, always-on rows, and compare

- Failed ordinary calculator runs are kept as property executions even when the cache already holds the same slot. Always-on descriptors stay current-value rows. Deleting a Quantum job withdraws the cache numbers it projected (`source_run_id`, not a wider cache key). Compatible non-NMR history compare is a named-value table; NMR stays per-atom. Opening an older file does not invent execution ids.

### Results keeps every method and Quantum run

- Ordinary calculator clicks are stored as property executions (method/model and parameters, a new id on every Run) beside the existing cache, not by widening the cache key. Results lists those executions and Quantum `run_id`s, groups methods so they collapse, labels rows whose structure no longer matches as historical, and offers delete and compare that refuse incompatible pairs. Goal-wizard Quantum staging reads the wizard's own Run-on box.

### Help matches the Project table and Quantum staging

- The user guide no longer describes a separate Batch panel or "Results > Project table" as the place a goal run lands. `help:batch` is titled Project table: Properties owns ticks and Fill table consumes that plan. Running by goal distinguishes Apply to Properties from Run, and Quantum radios as staging. Results says what the ordinary cache actually keeps. The design for a later Results hub over cache, property-execution history, and Quantum runs is `docs/RESULTS_PROPERTIES_QUANTUM_DESIGN.md`.

### Session notes convention for PR drafts
- Add `docs/session-notes/` with per-PR folders for PR bodies, commit drafts, and probe scripts; document the workflow and link from the PR-body feedback doc.

### Session notes and fork #101 vendoring row
- Record fork merge xaerogonzo/open-iupac-namer#101 in `VENDORING.md`.
- Commit WS3/NL-012 session notes (PR bodies, commit drafts, OPSIN probes) under `docs/session-notes/2026-11-16-naming-ws3-nl012/`.

### NL-012 spiro diketones: OPSIN-readable ``-2',4(3H)-dione``
- Vendor: on spiro parents whose two ring ketones cite mixed primed and unprimed locants, cite the unprimed lactam as ``(3H)`` on the merged diketone suffix (rounds 84–85 pteridinone pairs; measured with OPSIN).

### Naming: programme pins for NL-066, NL-096, NL-104, and spiro joints post–round 84
- Add four programme test files pinning retained-registry backlog counts (293 entries, 171 UNKNOWN), OPSIN vocabulary file sizes (705 + 821), round-14 residue exemplars with cluster residuals, and round 84/85 spiro joint fixes plus the KEPT saturated lactam ketone without `(1H)`.

### WS5/WS3: close NL-056..NL-064 carried programme rows
- Re-measured exemplars (`tests/test_namer_nl056_nl064_programme.py`, `tests/test_namer_nl057_ws3_opsin_unreadable_programme.py`); NL-064 P-14.5.4 pentyl tie and mixed-anion esters noted as residual.

### WS5 P2: close NL-051..NL-055 (carried ion rows)
- Re-measured exemplars from naming rounds 41–54 (`tests/test_namer_nl051_nl055_ws5_carried_ions_programme.py`); residual NL-051 (e)(f) and curated ring-cation backlog noted in the plan.

### D-086b/c OPEN xfail housekeeping
- Sync von Baeyer strings in `test_namer_known_defects.py` `OPEN` with NL-030/031 pins; assert book fusion PINs are not emitted in `test_namer_nl030_nl031_ws4_fusion_vonbaeyer.py`.

### WS5 P3: close NL-025 and NL-026
- Programme pins for round-84 spiro ketone `(1H)` policy and round-81 exocyclic adenine naming (`tests/test_namer_nl025_nl026_ws5_spiro_ketone_and_purine_pins.py`).

### WS5 P3: close NL-032..NL-042 (round-5 known defects)
- Engine pins for eleven round-5 `OPEN` rows (`tests/test_namer_nl032_nl042_ws5_known_defect_pins.py`); `OPEN` xfails in `test_namer_known_defects.py` stay until book PINs are reached. D-088h and D-130 “today” strings synced in that table.

### Quantum goal actions stage on the QC panel
- Spectra Customise can stage one ab initio NMR, ORCA IR, or xtb frequency job on Quantum Chemistry; Run there starts it. These are not `GoalRun.calculator_ids` or Fill table rows.

### One Project table, owned by Properties ticks
- Fill table and Run selected share Properties' ExecutionPlan; the Batch dock is the one table (Analyze, title Project table); Results no longer builds a second ProjectTableView.

### Shift+click on the rail fills a tab group you already made
- Shift+click (or Open beside) now tabifies into a visible user-made tab group in the same dock area, and Unlock of a tabbed panel actually returns that panel to the rail-managed column.

### Properties: Expand all and Collapse all
- The Properties panel now has **Expand all** and **Collapse all**, wrapping under Find so a narrow dock still leaves Find usable. They open or fold every category and workflow section currently in the panel, including ones added after the buttons were built, and they do not run calculators or change ticks.

### Small open-shell molecules get measured 3D geometries
- Triplet O2, NO, OH, SO, S2, Se2, CH3, NH2 and CH2 (singlet and triplet, by the drawing's multiplicity) are now built from published geometries instead of distance geometry and a force field, which put O2 at 1.316 or 1.151 A and NO at 1.424 A against 1.208 and 1.151 measured. The conformer has no energy, is labelled an experimental geometry, and names its source; ORCA still refines it. Other radicals are unchanged.

### A nitroxide nitrogen is no longer counted as a basic amine
- TEMPO and other nitroxides had their nitrogen counted as a basic centre by LogD (0.96 against a LogP of 2.38 at pH 7.4), as a hydrogen-bond acceptor, and as the donor atom of the ligand cone-angle calculator. The measured pKa of the protonated radical is about -5.5 to -6.2 and protonation is on oxygen, so none of the three applies. Real amines, hydroxylamines and nitroso nitrogens are unchanged.

### Open-shell literature registered; triplet ground states cited
- Fifteen papers and books on nitroxide basicity, small open-shell geometries, methylene and spin contamination are registered with what was read from each; the O2, SO and S2 triplet ground states are now cited to Huber and Herzberg. Documentation only.

### Naming: NL-071 refusal and NL-030/031 von Baeyer pins
- `NL-071`: `C=[N+]=C` stays a positive-charge refusal (`tests/test_namer_nl071_ws5_diazo_azaallenium_refusal.py`).
- `NL-030` / `NL-031`: D-086b/c von Baeyer names pinned with OPSIN read-back when Java is present (`tests/test_namer_nl030_nl031_ws4_fusion_vonbaeyer.py`).

### WS4 P3: close NL-092 and NL-093 fusion policy
- Fusion/multiparent behaviour pinned with OPSIN read-back when Java is present (`tests/test_namer_nl092_nl093_ws4_fusion_policy.py`): multiparent names where built, von Baeyer fallbacks, retained helicene/hydro phenanthrene, three-parent refusal unchanged.

### WS5 P3: close NL-082..084, NL-091, and NL-094
- Engine pins with OPSIN read-back when Java is present (`tests/test_namer_nl082_nl094_ws5_nonpreferred_pins.py`); dimethylcarbodiimide `engine_name` in `adjudication.toml` updated to `bis(methylimino)methane`.

### WS5 P3: close batch A (NL-078..087) and batch D (NL-105)
- Seven non-preferred engine pins with OPSIN read-back when Java is present (`tests/test_namer_nl078_nl087_ws5_nonpreferred_pins.py`).
- Six adjudication rows pinned on current `engine_name` without moving `fix_status` to FIXED (`tests/test_namer_nl105_ws5_adjudication_pins.py`); `h4cid4750` spelling updated in `adjudication.toml`.

### WS5 P3: close NL-072..NL-076 as non-preferred round-trip pins
- Nine structures pinned with OPSIN read-back when Java is present; programme records engine spellings the Blue Book does not prefer (`tests/test_namer_nl072_nl076_ws5_nonpreferred_pins.py`).

### Geometry analysis now runs on ClF3, BrF3 and ClF5
- The radii and the projection shadow (areas, enclosing-circle radii, sizes) are computed for held hypervalent structures, checked against an independent raster and circle fit (within 0.2% on areas and radii, 0.4% on sizes). No force field energy is computed for them, and the conformer and relaxation options that need one are refused with the hypervalent limit instead of raising an unhandled valence error.

### NL-002: validator limit closed with partial oracle
- WS1 pins for `9-chlorobicyclo[3.3.1]nonan-1-ol`: flat name, distinct pre-validation names, CIP-suite P-93.5.2 descriptor agreement, and RDKit check on cited centres (`tests/test_namer_nl002_ws1_partial_oracle.py`). No exact Blue Book PIN on that skeleton; residual risk documented in `docs/NAMING_LIMITATIONS_PLAN.md`.

### Coordination complexes in the Template Library

- Ship cisplatin and transplatin as connected square-planar molblocks (dative N→Pt, cis/trans in the 2D layout) under `coordination_complexes`. Insert keeps both; haptic ferrocene stays out because Insert returns an empty molfile.

### Ketcher coordination round-trip probe

- Measure connected coordination drawings on the vendored Ketcher bundle: `setMolecule` then `getMolfile` keeps cis-platin (dative N→Pt, cis Cl–Pt–Cl) and haptic ferrocene; `addFragment` (Template Library insert) keeps cisplatin the same way and returns an empty molfile for ferrocene. Haptic metallocenes stay out until insert preserves them.

### A drawn singlet carbene keeps its multiplicity
- RDKit rewrote a singlet carbene (`M  RAD  1`) as a triplet in the stored structure. The stored molfile now keeps the singlet code, so the drawing's multiplicity survives undo, redo and the project file (no format change), the Quantum panel defaults to it, and a drawn singlet run at multiplicity 1 gets no closed-shell warning. Identity (SMILES, InChI) is unchanged.

### Open-shell molecules: spin default, impossible-spin refusal, and no more closed-shell answers for radicals
- The Quantum Chemistry panel now sets the multiplicity from the selected drawing (unpaired electrons plus one), as it already did the charge. It stayed at 1, and real ORCA ran triplet O2 at multiplicity 1 without a message, 39.7 kcal/mol above the triplet. A closed-shell drawing such as `O=O` still gives 1.
- A charge and multiplicity the electrons cannot have (a methyl radical or NO at multiplicity 1, which ORCA refuses after queueing) is refused before the job is queued, and a multiplicity that does not match the drawn radicals is noted on the run.
- Joback and Hansen refuse a structure with unpaired electrons (`OPEN_SHELL`): ethyl radical had been given a vinyl CH2 group and benzyl radical ethylbenzene's CH2. Hueckel now includes a carbon radical centre as a pi centre (benzyl 8.72 beta, allyl 2.83, the textbook values) and refuses other radical atoms; it had dropped the benzyl carbon.
- Measurements, the shared-cause question against the hypervalent work and the proposed packages: `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`.
- O2, SO and S2 drawn closed-shell now default to multiplicity 3 (real ORCA: the triplet is 24 to 40 kcal/mol lower), ORCA results carry `<S**2>` for unrestricted runs, and Psi4 refuses an impossible electron count before running.

### Naming: tautomer note vs stereo hydrogens
- The user guide, architecture, and naming notes now say when Identity's tautomer note is real (metformin) and when it was a drawing with explicit stereo H (#611).

### Template library draft checker

- Add a ChatGPT prompt and a checker that scores isomeric-SMILES drafts (parse, stereo-in-name, InChIKey duplicates) so the catalog can grow without name-searching PubChem.

### Template library named remainder

- Ship the remaining identity-verified complete molecules from the research inventory: fused and bridged polycycles, the leftover crown ethers, (1R,4R)-camphor, and beta-carotene. Grow the catalog to about 2000 named complete molecules from isomeric SMILES (solvents, reagents, functional-group examples, heterocycles, terpenes, fatty acids, cofactors, nucleotides, named drugs), checked by parse, stereo-in-name, and InChIKey duplicate. Adipic acid is the C6 diacid (the previous SMILES was pimelic). cis- and trans-Decalin and `(+)-Camphene` are shipped with stereo.

### Drive: registry Inspector walk, Markush, ORCA panel, NMR oversized 2D
- `inspect_walk` opens the Calculator Inspector on every in-process per-atom calculator and logs sidecar/ORCA ids as skip of Inspector ``compute``. `calculator_walk` `group=sidecar` starts pkasolver and ADMET asynchronously. Markush is dumped from Results. ORCA on water at HF STO-3G runs opt, single point, NMR, Fukui and delta-SCF (not PA/BDE/tautomer/LED). NMR dumps `2d_oversized` from splitter share.

### Ketcher S-group round-trip probe

- Measure polymer S-groups on the vendored Ketcher bundle: `setMolecule` then `getMolfile` keeps SRU and SUP; `addFragment` (Template Library insert) drops every `M  STY` line. Polymer templates stay out until insert preserves them.

### Document CIP suite + close NL-023 with Blue Book V3 sources
- Added `benchmarks/naming/CIP_VALIDATION_SUITE.md`, `BLUEBOOK_V3.md`, and `tools/naming_cip_suite_probe.py`; closed NL-023 in the limitations plan with WS3 source pins (`tests/test_namer_nl023_ws3_cation_ester_sources.py`).

### Naming: explicit stereo hydrogens are not a tautomer
- A drawing with explicit H on stereo carbons (the 2D editor's wedges to hydrogen) no longer gets the "different tautomer" note: the name still round-trips; OPSIN just omits those extra H atoms. Real tautomer pairs such as metformin still show the note.

### Docs match Psi4 and xtb Set Up

- Notes, the agent map, and the tab comments no longer say Psi4 or xtb are locate-only. USER_GUIDE already described Set Up; this catches the leftover comments that still claimed there was none.

### Template library nested categories

- Nest Template Library catalogs under headings (Scaffolds, Building blocks, Laboratory, Natural products, Elements, Mine). Selecting a heading lists every child; each molecule still has one category.

### Psi4 Set Up downloads the pinned Windows installer

- On Windows, External Tools > Psi4 offers Set Up Automatically: it fetches the Psi4conda 1.11 installer from the project's Georgia Tech host (URL, size and SHA-256 pinned after a live hash), silent-installs it into the app's tools folder, and points the path at `Scripts\psi4.exe`. Test still runs the two-atom job.

### Template library stereo review 2

- Ship remaining named identities with reviewed stereo, including morphine-class alkaloids, tropanes (atropine as the racemate with default tropane C3 wedges, plus hyoscyamine and scopolamine), extra vitamers, cofactors, and cholesterol. Insert writes up/down bonds for specified stereo.

### Compare's Show as tabs keeps a usable reader
- Moving the side-by-side readers into tabs left every page painted at once (titles stacked, a near-blank or overlaid window). Panes are hidden before they are reparented, splitter size limits are cleared, and a driven run presses the real layout button and asserts that only the current tab is visible at a usable height.

### Template library second promotion

- Expand the Template Library with alkaloids (including protoalkaloids), nucleic acids, flavonoids, vitamins, allotropes, and reactive species. Singlet and triplet oxygen are two Lewis drawings of O2, not a PubChem name-search hit.

### Results stay put, and a second ORCA job is refused

- Renaming a molecule, or moving it on the canvas without changing the chemistry, no longer clears calculator results or marks them stale. A repeated copy of a result that is already saved no longer marks the project unsaved.
- Compare fills its columns from saved results, and Open in Calculator Inspector opens the molecule whose pane you clicked.
- pH charts use their own names. Results can expand or collapse all sections. New Molecule is on the Project Explorer menu.
- Run recommended for Identity, Charge, and Shape includes the isotope envelope, oxidation states, intramolecular contacts, and the dihedral table.
- Only one ORCA job runs at a time, and the status bar names it. xtb can be downloaded from its stable Windows release. Psi4's Get button opens the v1.11 install page.

### Documented what works and what does not on hypervalent molecules
- README and `docs/SCIENTIFIC_LIMITATIONS.md` now say which calculators run on structures RDKit refuses (eight, plus ORCA), why the rest decline, and what is known to be weaker on the ones RDKit accepts; documentation only, no behaviour change.

### Hypervalent: aryl-IF2 and aryl-IF4 cores, PCl3F2 and TeF7- from their sources, aryl-SF5 from the CIFs
- A drawn ArIF2 (p-tolyl, phenyl and the like) and an ArIF4 now get a measured T-shaped or square-pyramidal core (nine free ArIF2 molecules in four crystals; one ArIF4), grown with its aryl group by the hybrid builder; an alkyl-IF2 takes the same lengths as a labelled estimate.
- PCl3F2 is now a measured geometry (gas electron diffraction, Macho 1986) instead of an estimate; TeF7- uses its labelled crystal (ROLSOA) instead of the mean of an ambiguous printed table; the aryl-SF5 core uses the means of the nine deposited crystals instead of midpoints of the printed ranges (the equatorial S-F falls from 1.595 to 1.586 A).
- The ArIF2 core is now the mean of twelve molecules in six crystals and the ArIF4 core the mean of four molecules in three (adding PhIF4, C6F5IF4, C6F5IF2 and an o-fluorophenyl-IF2), so each rests on more than one compound.

### IF3, ClF4+, IF4-, BrF4-, IF2- and AsF4- get their measured 3D geometry
- **A drawn IF3 is built as the planar T of the crystal** (I-F 198.3 and 187.2 pm, F-I-F 160.3 and 80.2 degrees) instead of the trigonal planar shape RDKit embeds, and **ClF4+ as the seesaw of its SbF6- salt** (Cl-F 1.617 and 1.530 A, 173.9 and 103.1 degrees), the first cation. Both are crystals and say so; the bridging contacts to neighbours are omitted. Real ORCA B3LYP/def2-SVPD keeps both shapes.
- **IF4-, BrF4-, IF2- and AsF4- are built from their crystal structures too** (IF4- I-F 200.7 pm square planar, BrF4- Br-F 1.89 A square planar, IF2- 207.9 pm linear, AsF4- a seesaw). IF5(2-) stays unsupported: its only lengths are calculated.
- **A trigonal pyramid template** (three bonds and a lone pair) was added with **XeO3** (crystal mean Xe-O 1.76 A, 103 degrees) and **BrO2F** (one averaged Br-(O,F) distance of 167.4 pm for all three ligands, because the crystal's oxygen and fluorine are disordered; the row says so).
- **SbCl5** (gas electron diffraction, axial 2.338 and equatorial 2.277 A) and **PCl2F3** (chlorines equatorial, P-F 1.593 and 1.546, P-Cl 2.004 A) are built too; antimony joins the hypervalent rule table. **XeF6** is built as a labelled MODEL (a C3v distorted octahedron, Bartell and Gavin's Model C: three Xe-F 1.912 and three 1.862 A): the molecule has no single measured geometry, and a quantum optimisation at the B3LYP/def2-SVP level relaxes it to a regular octahedron, so it is a starting point only. **BrO2F** now has separate Br=O (1.60) and Br-F (1.80 A) lengths and its O-Br-O (107.4) and O-Br-F (100) angles from the 2019 adduct crystal (Supporting Information, Table S4).
- **Every geometry now says how well its numbers are known** (`measured`, `model`, `calculated` or `estimated`) in the conformer's note, and three more species are built: **TeF7-** (crystal, with the paper's ambiguous table said), **IF5(2-)** (a published calculation, labelled calculated) and **PCl3F2** (lengths transferred from the measured PCl2F3, labelled estimated). XeF6 is marked a model and ClF5 estimated.
- **A hypervalent centre with organic or hydrogen groups now gets its measured core with the groups grown on it** (a new `chem/vsepr_graft.py`): triphenyldifluorophosphorane (two crystals), (CH3)2PF3 and CH3PF4 (gas electron diffraction) and PH3F2 (rotation-vibration spectra) are built with every hydrogen, several conformers and the core exactly as measured; another carbon ligand than the measured kind is labelled an estimate. **Cores for the most-drawn reagents are in too**: PhI(OAc)2 (two crystals), PhICl2 (a 100 K crystal) and aryl-SF5 (nine crystals, at the midpoints of the published ranges), each measured only for the kind of ligand that was measured and an estimate otherwise.

### The regulatory screen refuses a structure it cannot read instead of saying "no matches"
- **`RegulatoryEngine.screen` now raises `UnscreenableStructureError` for a structure RDKit cannot sanitise, and the Regulatory Screen calculator turns it into a stated limit (`HYPERVALENT_UNSUPPORTED`).** Before, a held ClF3, BrF3 or ClF5 handed to the engine or the calculator function answered "No matches in the 5 rulesets consulted", a silent false negative. The application's own route already refused such a structure; this closes the other ways in.
- **The synthesis gate and a route's node screen already failed closed** (unscreened) and are now tested to. Structures RDKit accepts, including SF6, PF5, XeF2 and perchlorate, are screened exactly as before.

### Topology analysis now runs on a drawn ClF3, BrF3 or ClF5
- **Topology analysis, atom eccentricity and atom distance degree are allowed on a held hypervalent structure.** They are arithmetic on the heavy-atom graph, and were refused only because topology analysis counted a chiral centre on five- and six-coordinate atoms (fixed in the stereocentre work). Checked against a breadth-first search and the textbook definition of each index (Wiener, hyper-Wiener, Harary, Platt, Randic, Balaban with bond-order distances, Szeged, Wiener polarity, cyclomatic number) on eight held structures, including ones with a ring, an aromatic ring and a stereocentre.
- **Still refused on a held structure, measured wrong or meaningless:** geometry analysis, surface analysis, the dipole moment (0.00 for a T-shaped ClF3), polarizability, logD, solubility, the CNS score and the regulatory screen.

### Polarizability warns for over-coordinated centres: SF6 and SeF6 were measured 21% and 23% low
- **The additive polarizability now carries a warning when a centre has five or more neighbours**, with the measured errors: against the CRC Handbook's values SF6 came out 21% low, SeF6 23% low and PF5 8% low, far outside the stated 2% on solvents and 8% on the CRC set. A xenon atom, or a halogen with more than one neighbour, is called unvalidated because the data holds no such molecule.
- **Nothing changes for sulfones, sulfates, phosphates, sulfoxides or perchlorate** (mean absolute error 8.8% on the 20 the CRC and solvent data hold, near the CRC set's stated 8%), and no number moves; only the wording of the result for the affected molecules.

### Geometry no longer shows a DREIDING energy for SF6, PF5, SF4, IF5, perchlorate and similar over-coordinated centres
- **DREIDING refuses to type a centre that has more neighbours than its type allows**, so the Geometry report leaves the DREIDING energy empty instead of showing a number that means nothing. Measured before: SF6 typed `S_3` gave 708 kcal/mol, PF5 163, SF4 394, IF5 as a one-bond halogen 1053, a perchlorate chlorine 404, phenyl-SF5 623 and phenyl-iodine diacetate 256.
- **The limit comes from the atom's own electrons for sp3 centres** (neutral C 4, N 3, P 3, O and S 2; N+, P+ 4, S+ 3, B- 4), one bond for a monovalent halogen, three for sp2 and resonant centres. Ammonium, phosphonium, sulfonium, borate, silane, thiols, amides, benzene, iodobenzene and PPh3 keep their types. The MMFF94 and UFF energies are unchanged.

### SF6, PF5, PCl5, IF5, Ar-SF5 and CH3-PF4 are no longer reported as having a chiral centre
- **Topology analysis said "Chiral center count: 1" and the stereo descriptors "1 stereo element(s), 1 undefined" for these**, because RDKit applies its tetrahedral model to centres with five or six neighbours. Only centres with three or four neighbours are counted now; a higher coordination is reported as "not assessed" (a chiral octahedral complex can be stereogenic, so it is not called achiral either).
- **The always-on stereocentre count and the stereocentre calculators already said 0 and are unchanged**, as are CHFClBr, sulfoxides, sulfoximines, phosphines, ammonium centres and double bonds. The rule is `chem/stereo_elements.py`.

### No NaN or infinity is published as a result: PF5, xenon and iodine(III) no longer show Gasteiger charges that were NaN
- **A calculator, descriptor or per-atom dataset whose number is NaN or infinite is now refused as the method's limit (`ELEMENT_OUTSIDE_PARAMETER_SET`)**, naming the elements where it can, instead of being shown. Measured before: Gasteiger charges were NaN for PF5, PCl5, IF5, XeF2, XeF4, phenyl-iodine diacetate and CH3-PF4, in Properties and in the per-atom data.
- **A per-atom set with one bad atom is refused whole** (charges with a hole do not sum to the structure's charge); the other descriptors of the same molecule are unaffected, and sulfate, DMSO, perchlorate, phosphate, ethanol, benzene, SF6 and SF4 publish what they did. The guard is `domain/finite_guard.py`, applied in `DescriptorService`.

### Hypervalent geometries: SeF6, TeCl4 and five oxyfluorides added, PCl5 moved to its primary paper
- **A drawn SeF6 and TeCl4 now get their measured 3D geometry** (SeF6 octahedral, Se-F 1.685 A; TeCl4 seesaw, 2.430 and 2.298 A, 175.9 and 103.0 degrees), and PCl5 cites Adams and Bartell 1971 instead of a compilation. Tellurium joins the hypervalent rule table.
- **ClF3O, XeOF4, XeO2F2, SOF4 and SF5Cl are built from the published structures** (electron diffraction, microwave or, for XeO2F2, a neutron crystal), instead of the wrong shape RDKit embeds. The builder now takes molecules with two kinds of ligand and with a double bond to oxygen, and ClF3O (which RDKit refuses) is held like ClF3.
- **An oxo molecule with no recorded geometry is untouched**: sulfuric acid, perchlorate, XeO3 and XeO4 still take the ordinary path.

### ORCA runs on a drawn ClF3 (and BrF3): the VSEPR start is optimized and kept
- **An ORCA optimization or single point now starts from a held hypervalent geometry.** ORCA needs atoms, charge and coordinates, so the run path reads the stored conformer through the opt-in parse (descriptors still refuse the structure). The panel's run display, the source-atom map and the charge default use it too, and the Tautomers button says the structure is outside its scope instead of raising.
- **Measured on a real ORCA 6.1.1, B3LYP/def2-SVP, from the VSEPR geometry:** F-Cl-F 87.2, 87.2 and 174.3 degrees, Cl-F 1.654 (equatorial) and 1.740 Angstrom (axial). The T-shape holds; the lengths are longer than the gas-phase 1.597 and 1.697 A, as a small basis gives. `tests/test_hypervalent_orca.py` checks the written input (atom order, charge, multiplicity, Angstrom, no hydrogen) without ORCA and runs the optimization when `OPENCHEM_ORCA_EXE` names one.
- **Found by driving the real window:** after redrawing ethanol as ClF3 the Properties header still read "C2H6O Molecule" (the header is the substance analysis, which a hypervalent structure refuses, so nothing replaced it). It now keeps only the molecule's name. The 3D builder also tilts every geometry by a fixed rotation, because the default camera looked straight down the axis ClF3 lay along (it drew as a line) and XeF2 would have drawn as a dot; no length or angle changes. `benchmarks/visual/hypervalent_3d.json` (PASS) draws seven hypervalent molecules through `canvas_edit`.

### A drawn ClF3 (BrF3, ClF5) is now the molecule; calculators say why they have nothing for it
- **Drawing chlorine trifluoride makes the molecule ClF3**: the editor, undo and redo, duplicate, "use this conformer in 2D", the conformer service and the ORCA panel's charge default hold structures OpenChem's hypervalent table accepts and RDKit cannot sanitise. Conformer generation gives the T-shape (F-Cl-F 87.45 and 174.9 degrees), labelled as an unoptimised VSEPR geometry.
- **Everything that needs an RDKit molecule refuses, once, at the shared input step**, with the new limit code `HYPERVALENT_UNSUPPORTED` (kind LIMIT): a calculator result says "Not available for this hypervalent structure", and the always-on properties report the same sentence, with no traceback in the log. Measured on ClF3 first: Gasteiger charges came out NaN and Crippen logP and TPSA returned numbers that mean nothing, which is why nothing is allowed through by default. Five always-on properties are plain arithmetic on the atoms and stay available on ClF3 (molecular weight 92.447, exact mass 91.964, formula ClF3, formal charge, heavy-atom count); everything else is refused. An IF3-style structure with no measured geometry now fails conformer generation with a stated reason and a warning, not a traceback.
- A real-window test (`tests/test_hypervalent_window.py`) holds the molecule to this, and fails on an exception inside a Qt slot as well as on a logged error, because the first version of the change had one in the ORCA panel that logging alone did not show.

### Hypervalent molecules get a VSEPR geometry in conformer generation, labelled as unoptimised
- **XeF2, XeF4, SF4, SF6, PF5 (and ClF3 / BrF3 when a structure can be held) are built from the VSEPR template instead of embedded.** Embedding gave XeF2 bent at 112 degrees and SF6 with 42 degree angles. The geometry is one deterministic conformer with an unknown energy; `converged` still means "reached a minimum" and is not raised by it, and the new `unoptimised` count says what it is.
- **It is labelled honestly.** Its method is `vsepr_template` (not `rdkit+MMFF94/UFF`), the provenance records `force_field: null`, `geometry_method` and `conformers_unoptimised`, the status line says "idealised ... VSEPR geometry ..., not optimised", and a conformer chooser reads "idealised VSEPR geometry, not optimised". ORCA optimize is what refines it.
- **A hypervalent structure with no recorded measured geometry (IF3, IF5, mixed ligands, PCl5) now fails with a stated reason instead of returning a wrong shape.** Ordinary molecules, sulfate and perchlorate included, take the unchanged search.
- ClF3 and BrF3 reach this path now that the window holds them (see the calculator-refusal entry).

### A VSEPR starting-geometry builder for hypervalent molecules (not wired in yet)
- **`chem/vsepr_geometry.py` builds coordinates for ClF3 and BrF3 (T-shaped), XeF2 (linear), XeF4 (square planar), SF4 (seesaw), SF6 (octahedral) and PF5 (trigonal bipyramidal)** from the molecule's graph (one centre, terminal single bonds, no charge; lone pairs from the electron count) and published bond lengths and angles, each read from NIST's CCCBDB experimental-geometry table and recorded with its original source. The result is an idealised starting geometry: no energy, not optimised.
- It reports three outcomes apart: built, hypervalent but unsupported (no measured geometry recorded, mixed ligands, no template; the caller must not fall back to embedding, which gives a wrong shape), and not applicable (everything else, left to the normal conformer path). Nothing is estimated from radii. ClF5, IF3, IF5, IF7 and XeF6 are deliberately not covered yet.
- Nothing calls it yet; the conformer pipeline uses it in the next step.

### AsF5, SeF4, PCl5 and the anions ClF4- and XeF5- get a VSEPR geometry; a drawn XeF5- is no longer rejected
- **Five more starting geometries from the papers** (Clippard and Bartell 1970 for AsF5, Bowater, Brown and Burden 1968 for SeF4, Scheibe et al. 2020 for ClF4-, Christe et al. 1991 for XeF5-; PCl5 from NIST CCCBDB). The builder now accepts a formal charge on the centre (the lone pairs follow the outer shell less the charge), has a pentagonal planar template for XeF5-, and keys each reference by charge. The two anions are CRYSTAL structures and say so.
- **A drawn XeF5- was rejected as invalid.** RDKit refuses it, but the acceptance test compared the atom's effective valence with RDKit's list and xenon's list already holds six. The test now asks whether RDKit actually refuses the atom and the hypervalent table allows it (and leaves anything RDKit sanitises, perchlorate included, alone). Arsenic and selenium join the table, since a paper was read for each.
- Real ORCA B3LYP/def2-SVP (def2-SVPD, charge -1 for the anions) keeps every new shape: SeF4 100.0 and 170.2 degrees against 100.55 and 169.20 measured; ClF4- stays square planar and XeF5- a regular planar pentagon (`tests/test_hypervalent_orca.py`). XeOF4, SOF4 and SF5Cl are read or located and not shipped: they need per-ligand lengths and a Xe=O or S=O ligand.

### The engine can hold a hypervalent structure (ClF3, BrF3, ClF5) when asked; nothing asks yet
- **A structure OpenChem's hypervalent table accepts but RDKit will not sanitise now raises `UnsanitizableStructureError`**, a subclass of `InvalidStructureError`, so every existing caller behaves exactly as before. Its message says the structure is accepted but not supported yet, and names the atoms.
- **`ChemistryEngine.hypervalent_mol_from_molblock` and `set_structure_from_molblock(..., allow_hypervalent=True)` are the opt-in path.** The valence test is waived only on the accepted atoms; any other wrong atom, or a ligand the table does not list, is still refused. The identity (SMILES, InChI) must read back from the stored molblock or the structure is refused. The shared rule is `checkers.valence.is_allowed_hypervalent`, used by the structure check too.
- The window, the undo commands, the conformer service and the charge default pass the flag (see the calculator-refusal entry), after the calculators were made to refuse what they cannot compute.

### Four more hypervalent geometries from the papers: BrF5, IF5, ClF5 and IF7
- **BrF5, IF5 and ClF5 (square pyramids) and IF7 (pentagonal bipyramid) now get a VSEPR starting geometry**, read from the original papers rather than a compilation (Robiette, Bradley and Brier 1971; Bodenseh, Huttner and Nowicki 1976; Adams, Thompson and Bartell 1970). The registry (`docs/sources.toml`) and the literature log record what each paper does and does not determine, including the negative results.
- **ClF5's two bond lengths are an assumption, and the row says so**: the microwave paper fixes only the apical-basal angle (86.5 +/- 1.0 degrees) and states that a complete structure is not possible, with both lengths about 1.65 A. NIST CCCBDB's single 1.650 A and its D3h point group (which cannot describe a square pyramid) were not usable as listed. A real ORCA B3LYP/def2-SVP optimisation from that start gives apical 1.664, basal 1.709 A and 85.6 degrees (`tests/test_hypervalent_orca.py`).
- BrF5's basal-basal angle, 89.53 degrees as NIST lists it independently, is reproduced by the builder from the 84.8 degree apical-basal angle. IF3 and XeF6 stay unsupported (no gas-phase structure found; XeF6 is not one geometry).

### A drawing the molecule cannot hold is now reported, not silently dropped
- **Drawing chlorine trifluoride left the previous molecule (chlorine monofluoride) in the 3D viewer and in every result.** RDKit allows chlorine only one bond, so it refuses a drawn ClF3 (also BrF3 and ClF5), and the editor discarded the refusal with a bare `return`: the canvas showed the new drawing while the molecule kept the old structure. The window now says so in the status bar and the console, in RDKit's own words (the atom and its valence), and leaves the message up until a drawing is applied again. The molecule, its identity, conformers, results and undo/redo history are untouched.
- This message stays for drawings that are genuinely not molecules (a carbon with five bonds). ClF3, BrF3 and ClF5 are accepted as of the hypervalent entries below.

### Design note: hypervalent structures that RDKit accepts, and a defect scan behind it
- **`docs/HYPERVALENT_COVERAGE_DESIGN.md`** records what was measured on SF6, PF5, XeF4, XeF2, SF4, IF5, PCl5, Ph-SF5, an iodine(III) reagent and six ordinary controls, why a class-wide refusal is the wrong design (RDKit's acceptance is arbitrary; the same atoms are everyday sulfone, phosphate and perchlorate chemistry), and seven work packages with acceptance tests. The two calculators and one dataset that showed objective defects are the first targets: the always-on Gasteiger charges are NaN for P(V), Xe and I(III) centres, and topology analysis reports a chiral centre for any five- or six-coordinate atom.
- `benchmarks/hypervalent/defect_scan.py` reproduces the numbers (non-finite values, exceptions, spurious stereocentres only; nothing that needs a reference). No application behaviour changes.

### Properties works on a drawn ClF3: five calculators verified against independent oracles
- **Elemental analysis, mass spectrum, substance analysis, oxidation states and per-atom accessible surface now run on a structure RDKit cannot sanitise (ClF3, BrF3, ClF5)**; the Properties header reads "ClF3 Molecule" again instead of the molecule's name alone. Every other calculator still refuses with `HYPERVALENT_UNSUPPORTED`. The list is `calculation_input.HYPERVALENT_VERIFIED_CALCULATORS`.
- **Each one was checked against values worked out separately, on ClF3, BrF3, SF6 and PF5** (`tests/test_hypervalent_calculators.py`): percent composition from IUPAC atomic weights, the chlorine (3:1), bromine (1:1) and sulfur isotope patterns from natural abundances, oxidation numbers by hand, and per-atom surface area against a second Shrake-Rupley implementation written in the test.
- **Measured and deliberately NOT allowed:** topology analysis reports one chiral centre for octahedral SF6, geometry analysis includes a Dreiding energy for ClF3 that means nothing, surface analysis splits polar and hydrophobic area on charges these molecules do not have, the additive polarizability of SF6 is 21% below experiment, and the regulatory screen said "no matches" on a structure it could not read. **SF6, PF5, XeF4 and SF4 are accepted by RDKit, so they never met the refusal and still show those same defects on the ordinary path** (a follow-up).

### A sidecar recipe rebuilds the planner environment without keeping the tree
- `tools/sidecar_recipe.py` freezes Python, the lockfile hash, and sha256 of AiZynthFinder's public data files. Verify never installs; a missing file is absent, not a pass. The first recipe is `benchmarks/synthesis/sidecar_recipe.json`.

## [0.11.0] — 2026-11-12

The first release since 0.9.0 (the 0.10.0 tag was never published as a release). Windows x64 only,
as a zip and as an installer. **Neither is code-signed yet**, so Windows SmartScreen will say
"unknown publisher": choose More info, then Run anyway. Check your download against
`SHA256SUMS.txt`.

**Installing and trusting a download**
- A Windows installer (per-user or all-users, upgrade-safe, always asks where to install). It adds a
  Start menu folder with the program, **Uninstall OpenChem Studio**, the documentation and the
  changelog, and running it
  again over an existing install asks whether to repair or uninstall. The uninstaller asks before
  it removes your settings or data. The zip unpacks into a versioned folder.
- The install folder is small and contains no loose documentation: just the program, `plugins\`, the
  licence, a short `README.txt` and the citation file.
- The built-in Help is compiled into the program, so it can no longer be broken by editing a file;
  its "Open file" button opens a read-only copy.
- The program checks its own data files at startup and tells you (About, and the status bar if
  something is wrong) when an install is damaged. It reports; it never repairs or blocks.
- Every release is built by a public workflow, smoke-tested by running the built program, and
  published only after a person approves it.

**What is new in the program**
- **AI Assistant** can use the application's calculators, read your ORCA jobs and scores, and ask for
  ORCA runs (proton affinity, bond dissociation, tautomers, Fukui, NMR on tautomers) that start only
  when you approve a card saying what will run. Providers: OpenAI-compatible (including local
  Ollama), Claude CLI and Cursor CLI on your own login. Its replies are checked against what the
  application actually knows.
- **Derived scores**: write your own formulas over calculated results, see them in Results and the
  project table.
- **Lewis pairing** recipe, **synthesis route planning** (AiZynthFinder set up from Settings,
  behind a regulatory screen), **structure template library**, **salt composition** (Tools menu),
  proton affinity and gas basicity, X-H bond dissociation enthalpy, tautomer distribution, Fukui
  functions (experimental), xtb and Psi4 as extra quantum engines.
- **Interface**: Light, Dark and Follow-the-system; interface size; grouped and ordered menus with
  icons; a layout menu on every panel; Settings and External tools reorganised with a Setup guide;
  a dedicated pKa window; Compare opens values in Results and reads them in plain English; goal runs
  (including 1H NMR).
- **Save and Save As**: **File > Save Project** (`Ctrl+S`) writes to the project's own file without asking
  again, and **Save Project As...** (`Ctrl+Shift+S`) always asks. Before, every save opened the file dialog.
- **Docking** says plainly that pose 1 is the best-scoring pose, not a verified one, and gives each
  pose four physical plausibility checks.
- **Naming** engine: many more structures are named and read back correctly (spiro, bridged, ylidene
  and ion cases), with the known limits recorded.

**Know before you install**
- Several of the features above were verified by automated tests and scripted runs of the program,
  and only lightly by hand. Calculators carry a maturity star (full, half, empty); trust the label.
- External programs (ORCA, Vina, Psi4, xtb, AiZynthFinder) are not included; set them up under
  Settings > External tools.
- Results are computed estimates with stated limits; see the Scientific Limitations help page.
- Saving into Documents can fail with "File not found" when Windows Defender's Controlled Folder Access
  is on (it blocks the unsigned program without a notification). Allow `OpenChemStudio.exe` under Windows
  Security > Ransomware protection > Allow an app through Controlled folder access.

<!-- release-notes-end -->

### Installer: Start menu folder, repair prompt, and no maintainer documents in the install

- The installer makes a Start menu folder with the program, **Uninstall OpenChem Studio** and a
  link to the online documentation. The uninstaller was always installed (`unins000.exe`, and in
  Windows Settings > Apps) but nothing led to it.
- Running Setup again over an existing install asks: repair or update, uninstall, or cancel. A silent
  run still installs without asking.
- The install folder holds a short `README.txt`, `CHANGELOG.md` and a `docs\` folder of the
  user-facing documents (the list is `packaging/release-docs.txt`: the four Help documents and what
  they link to, about 1 MB). The repository's other 7 MB of design notes and benchmark records, the
  README's screenshots and the contributor files are no longer shipped; upgrading clears them from
  an install that has them. The in-app Help is still compiled into the exe and is unchanged.
- A new icon (a flask holding a benzene ring) for the program, its windows and Setup, and side and
  corner pictures for Setup and the uninstaller. All drawn in `tools/make_brand_art.py`, so there is
  no third-party image licence to track.
- Setup now always shows the install-folder page, including when re-run over an existing install
  (Inno hides it by default then, which left no way to choose a location).
- Setup offers to associate `.ocsproj` project files with OpenChem Studio (ticked by default,
  removed on uninstall). Double-clicking a project starts the program and opens it; a second
  double-click while it is running starts a second window.
- Setup's Browse button now offers **Make New Folder**, so a folder that does not exist yet can be
  created from the picker instead of typed.
- The test installer uses its own Start menu folder, so testing it cannot touch a real install's
  shortcuts.

### Salt composition, slice 5 (Tools menu)

- Tools > Salt Composition asks for a charge-balanced formula unit from one
  drawing or two project molecules (Analyze, two neutrals, two ions, or
  enumerate). A charge-balanced composition is not an isolable salt, a
  crystal, or a 3D ion pair. pKa is evidence and does not rank the list.

### Salt composition, slice 4 (library, no UI)

- Mode C enumerates candidate ionization states of one two-component pair:
  user structures first, then ladder species, then identity; identical
  compositions are kept once; at most 50 are returned with generated /
  returned / omitted counts. pKa is not used to rank. Still no panel.

### Template library first promotion

- Ship cycloalkanes, extra heterocycles, solvents, and more named sugar anomers in the Template Library. Each molecule stays in one category; the research candidate dump is still not loaded.

### Salt composition, slice 3 (library, no UI)

- Fully specified ionization (site transforms; net charge alone refused;
  several microspecies at one charge listed, not picked), two supplied ions
  as given, a small cited ion catalog, and `pka_compatible` as named-step
  evidence that never feeds `balance_two`. Still no panel and not a crystal.
- Site ionization counts a bonded hydrogen atom. `GetTotalNumHs()` does not,
  so an `AddHs` acetic acid refused deprotonation and a protonation could
  stack an explicit-H property on the real hydrogen.

### Structure template research catalog

- Add a docs-only candidate inventory (195 complete molecules, 26 categories) with PubChem identity verification and ChEBI InChIKey matching. The files are not loaded by the application.

### Salt composition, slice 2 (library, no UI)

- Mode A for two molecular neutrals: `balance_two` on the product ions,
  multiplicity-weighted formula-unit conservation, and refusals for
  metal-hydroxide neutralization and a neutral plus a supplied ion with
  no proton source. Still not a claim that a salt exists. No panel.

### Help no longer says to install AiZynthFinder by hand
- The Synthesis help topic, the architecture and roadmap notes, and the helper design now match **Set Up Automatically** (#572): the planner is still a separate Python, but the application can build that sidecar after asking first.

### Drive: NMR, Results, and async Inspector dumps
- `nmr_panes` and `results` emit one compact JSON object per tag (pane sizes and hide state; focus, search, jumps, report ids). `inspect` can take `"source": "result"` after `calculator` and `jobs_wait`, so a pH-charge Inspector is built from the filed dataset instead of a second synchronous `compute`.

### VENDORING: record squash for fork #100 / app #576
- NL-005 validator-limit port merged at `cf8fe964`; replace the fork row’s `squash pending` and the pre-merge base with the real squash and PR base.

### Salt composition (library, no UI)

- Two-ion charge balance as a domain function, and Mode B analysis of a
  disconnected drawing: drawn counts, a diagnostic theoretical ratio, and
  refusals for unbalanced, unsupported, and ambiguous inputs. Not a claim
  that a salt exists. No panel and no calculator row.

### Record that catalog docks are closed and must not be polled per ligand
- ROADMAP, ranking benchmark, and DATA_AND_MODEL_NOTES now state the cheap learned/smina/PLEC/gnina path is closed (CNNaffinity HARMFUL, #564). A lesson and the docking README record that a per-ligand agent notify burned a week's usage on the 833-ligand GPU rescore.

### Drive: louder Calculator Inspector dump
- `inspect_report` writes one compact JSON object per tag: drawing vs 2D depiction vs the structure supplied to the 3D viewer, pane sizes, and the requested calculator id beside the result's property id. A walk without `expect` stays observational. `#:` comments on `SCHEMA_VERSION` and `INSPECT_REPORT_EXPECT_KEYS` keep them on the documented-constant ratchet.

### The test suite runs in eight CI shards instead of seven
- Shard 1 of seven timed out at the 30-minute step on PR #575 (`1e86235f`): 99% at 26 min, then four minutes of no output, no test failed. The other six shards of that run passed in 12–18 min. Eight carry the same files. The step limit is unchanged. The master ruleset's required checks must change from `test suite 1/7`…`7/7` to `1/8`…`8/8` when this merges.

### Close NL-005 as a WS1 validator limit
- Record programme disposition for the round-88 ylidene 23 (triage 2026-10-30; one row is `NL-108`) and close the adamantane-spiro flat name as a validator limit. Pin flat naming and OPSIN non-pinning in `tests/test_namer_nl001_nl005_ws1_validator_evidence.py`; dashboard updated in `docs/NAMING_LIMITATIONS_PLAN.md`.

### Windows CI retries a shard that exits 1 after every test passed
- A Windows shard can print a clean pytest summary (`3523 passed`, nothing failed) and still exit 1: a crash at interpreter exit with no `Windows fatal exception` text. The crash-rate workflow already classified that shape; the suite retry did not, so the job went red and was not retried (shard 5 of PR #575). `tests.yml` now passes `-ExitCode 1` into the classifier. A real failure and a timeout still fail the job.

### Record the NL-109 ring-s fork port
- VENDORING.md now cites fork #99 against already-merged app #571 (`7a4bc009`). The row was not in the code PR because the fork PR number did not exist yet.

### Structure template library
- Add an OpenChem-owned catalog of complete molecules (rings, free L-amino acids plus glycine, nucleobases, named sugar anomers), a Template Library dialog, and a normalized user library under the application data folder. Insert places a structure to the right of the drawing through Ketcher `addFragment` as one undo step. Peptide sequences and polymer S-groups stay on the roadmap; dummy-atom fragments are refused. After Undo, a lagging Ketcher molfile of the undone drawing is not pushed as a new command, so Redo stays available.

### Dedicated pKa results window
- Opening pKa or Microspecies Distribution now shows one window per molecule with mapped site labels, the sequential distribution chart, and pictures of that protonation ladder when they can be built from the stored site records; Major Microspecies stays the separate Dimorphite calculator.

### AiZynthFinder can be set up from Settings
- **Set Up Automatically** on the AiZynthFinder External tools tab builds a separate Python 3.12 environment, installs `aizynthfinder==4.4.1` with `pyarrow<21`, and runs `download_public_data`, after showing the size (~1.7 GB) and sources (PyPI, Zenodo, Figshare) and asking first. Browse still accepts an environment you already have; do not point it at the GitHub source zip.
- Remove from Disk only deletes the copy this app built, not an environment you pointed it at yourself.

### NL-109 VS231 cites (1s) with the cumulene (1p)
- RDKit still leaves the cyclohexyl centre as `?`. Pair that SMILES `@`/`@@` with the one restored helix (`p`+`@` → `s`). Name `(1s)-1-ethyl-4-[(1p)-prop-1-en-1-ylidene]cyclohexane`.
- Close NL-001 as a validator limit: two oracles already agree; OPSIN still reads no `r`/`s`; existing pins stay.

### The test suite runs in seven CI shards instead of five
- Shard 1 of five timed out at the 30-minute step with no test failing on unrelated PRs (#567, #569, Results navigation/settings). Six shards were tried on this PR: modelled even at ~1083 s, then shard 6 timed out at 98% of the step with no test failing. Seven carry the same 820 files. The step limit is unchanged. The master ruleset's required checks must change from `test suite 1/5`...`5/5` to `1/7`...`7/7` when this merges.

### Naming programme: NL-109 VS231 cumulene axis cites p

- Restore even-cumulene helical letters from SMILES `=[C@]=` / `=[C@@]=` (RDKit still drops the tag) and cite them on the ylidene (`1-ethyl-4-[(1p)-prop-1-en-1-ylidene]cyclohexane`; opposite winding `(1m)`).
- The cyclohexyl `7s` remains omitted (RDKit CIP still `?`).

### Naming a molecule no longer prints RDKit's parse and kekulize notes
- The inorganic name table stored hydronium as `[H3O+]`, which RDKit rejects, so the entry was never used and the first name of a session printed a parse error. The key is now `[OH3+]`, the form RDKit writes, and the name is still oxidanium.
- The ring table's bare purine skeleton cannot kekulize. Asking for atom numbers printed that and then kept the curated locants. It still keeps them, and it no longer prints.

### A fact name still opens its result when the Showing filter hides that name
- Clicking a fact name in All results keeps that result open when the Showing filter does not name it. The filter matches calculator names and sections, so the jump used to land and then snap back to All results.

### Partial charge at pH 7.4 draws the structure that was charged
- The 2D picture for a pH 7.4 partial charge is the microspecies the charges were computed on. A base that is protonated at 7.4 is drawn protonated, for both Gasteiger and MMFF94.
- An older result that did not store that structure still draws the structure you drew. A result MMFF94 cannot compute does not invent one.

### NMR viewer: hide the structure pictures, and stop the drag at a floor
- **Hide 2D** and **Hide 3D** take those pictures off the spectrum. Hiding both removes the empty band above the plot. Showing one brings the pictures back. Reset Settings shows both.
- A drag stops at about 80 pixels, so a picture cannot be dragged away. The choice lasts for this viewer only.

### Run by goal: 1H NMR, saved choices, and Run all recommended
- The Spectra goal looks up 1H NMR. A direct NMR Shifts run still starts on 13C.
- A choice saved from a goal's Settings is used the next time that calculator is run from a goal: saved choice, then the goal's recommendation, then the registered default. An old or unknown value is ignored. Cancel does not save it. The same choice does not change a run started from Properties.
- Customise shows the chemistry those settings will use (nucleus, charge method, pH, and the same kind of choice). Decimal places stay in Settings.
- **Run all recommended** runs every recommended calculator once, after a confirmation that says how many calculations that is, which need a 3D structure, and what will be left out. Cancelling starts nothing. It does not change which calculators are ticked.

### Results: jump from All results into one result, and back
- In All results, a fact's name opens the result that produced it. The number stays text, and a fact that already has its own link (the > button) keeps that link as a separate action.
- **All results**, beside Showing, returns to the full list. It is hidden while you are already there, and the search you typed is kept.
- Side-by-side readers follow the same way they already follow the Showing list: a linked pane moves with the one you clicked, and an unlinked pane does not.

### Naming programme: WS1 evidence, WS3 NL-022, NL-109 fork notes
- WS1 validator-limit regression pins for `NL-001`, `NL-002`, `NL-005` (`tests/test_namer_nl001_nl005_ws1_validator_evidence.py`).
- WS3 `NL-022` Blue Book sources and round 81–82 assembly name pins (`tests/test_namer_nl022_ws3_ring_assembly_sources.py`); programme row closed.
- Cumulene-axis fork checklist for `NL-109` / VS231 (`benchmarks/naming/NL109_VS231_FORK.md`).

### Naming programme: NL-008 and NL-021 closed; NL-109 VS231 measured
- Re-measured NL-008 (methyl-branched alkenyl E/Z): round 44 pins hold with OPSIN read-back pins (`tests/test_namer_nl008_ws1_alkenyl_ez.py`).
- Closed NL-021: Blue Book P-24.5/24.8 and P-73.4 sources for heteroatom spiro joints; D-384 spelling notes (`tests/test_namer_nl021_ws3_hetero_spiro_sources.py`).
- NL-109: pinned VS231 flat name and RDKit gap; strict `xfail` for future cumulene `p` descriptors (fork) (`tests/test_namer_nl109_vs231_cumulene_axis.py`).

### Close NL-009 (WS1) and NL-018 (WS3) in the naming limitations programme
- Re-measure atropine, scopolamine, galantamine and ibogaine; pin names and OPSIN read-back in `tests/test_namer_nl009_ws1_natural_products.py`.
- Record NL-018 as source-verified via round 87 `CONVENTIONS` in `tests/test_namer_nl018_ws3_numbering_conventions.py`; update the limitations plan dashboard.

### Record CNNaffinity ranking power as HARMFUL
- The frozen test (`PREREGISTRATION_CNN_AFFINITY.md`) finished 2026-11-08: 35 deciding series, median Δρ −0.130, series bootstrap [−0.330, −0.014], 0 dropped. Default-ensemble CNNaffinity of the representative Vina pose is closed (`RESULT_CNN_AFFINITY.md`).

### Close NL-090 and NL-097 in the WS2 naming-limitations programme
- Programme-close `NL-090` (6a/13a letter-locant methyls read back; 12b fusion carbon not drawable) and `NL-097` (ownership audit remains substitutive-only; scope documented in `KNOWN_LIMITATIONS.md`).
- Add `tests/test_namer_nl090_letter_locant_methyls.py` and `tests/test_namer_nl097_ownership_audit_scope.py`; update the limitations plan, coverage matrix, and suite shard pins.

### Document WS2 closure of NL-011 and NL-013
- Update the limitations plan and coverage matrix: NL-011 closed with 19/20 OPSIN read-backs and chain #13 a strict validator xfail; NL-013 closed with the 3H arm pinned and the 1H arm not reproduced from round-81 data.
- Add `tests/test_namer_nl013_purinone_purine.py` and a `naming_consumers.toml` row for the regression; pin the new file in `tools/suite-shard-pins.json` (`suite_shards.py --pin-new`).

### VENDORING fork #97
- `VENDORING.md` sync row for open-iupac-namer#97 / OpenChem-Studio#556 (NL-011 bucket C narrow).

### NL-011 bucket C narrow
- Multicomponent dispiro cites expanded partner names only for ``N``-alkyl on aza partners (#13); fixes spurious ``5-methylbicyclo`` citations on chains #6/#7/#14. Remeasured seed 8901: 19/20 OPSIN read-back (#13 validator xfail).

### Freeze CNNaffinity ranking power vs Vina
- `PREREGISTRATION_CNN_AFFINITY.md` is Frozen 2026-11-05. The question is whether gnina CNNaffinity of the representative Vina pose ranks the frozen 77 within-assay ChEMBL series better than that pose’s Vina score (paired complete-case Δρ; 35 deciding series after CrossDocked PDB hold-out). No catalog CNNaffinity in this commit. Nothing is in `src/`.

### VENDORING fork #96
- VENDORING.md fork #96 row (naming round 94 / NL-011 bucket C, app #553).

### EEM: Model J measured against CHELPG and stays paused; a boron probe says not yet
- Jiroušková's Merz-Kollman EEM model (Model J) was measured against ORCA's CHELPG charges on 37 molecules, with the shipped default EEM as the yardstick, under rules registered first (`benchmarks/charges/models/eem_second_models_preregistration.md` sections 13 and 15). Mean error 0.134 e and 1.13 times the yardstick's, but one heavy atom is 0.68 e off (the limit was 0.5 e), so by the registered rule it stays paused and is not offered. Eleven atoms are over 0.4 e and the default EEM is within 0.14 e of Model J on every one, so the default EEM shares the error. (A Merz-Kollman reference, below, turned out to say the same.)
- A probe of whether one fitted boron type could be added (16 boron compounds, leave-one-out against CHELPG) came to 0.19 e mean error but 0.65 e on the worst boron atom (a hydridic B-H boron against halide and oxygen boron), over the registered 0.5 e. Boron stays refused by both models; nothing ships from the probe.
- Model J was then measured against Merz-Kollman charges computed here from ORCA's electrostatic potential (checked on water and against CHELPG first). Same verdict: mean 0.141 e, but 0.65 e on the worst atom, so it stays paused. The earlier suspicion that CHELPG was to blame was wrong: the two references agree to 0.019 e on average.
- A further panel of 26 chlorine, bromine and sulfur compounds (rule registered first, `eem_second_models_preregistration.md` sections 19 and 20) found Model J accurate on those elements: mean 0.087 e, worst atom 0.23 e, better than Model N's 0.125 e on the same atoms. The carbons beside them are not (worst 0.68 e). Measured and passed.
- Model J is now a method of the 3D partial charge calculator ("EEM, Jiroušková 2009, Merz-Kollman 6-31G* (Cl, Br, S only)"), offered only for molecules containing chlorine, bromine or sulfur: a molecule with none of them is refused, and every result carries the measured errors (0.23 e at worst on those atoms; up to 0.68 e on carbons beside them; charged molecules not checked). Its general rule still failed, so it is offered for these elements and is not called unpaused.

### Polarizability: the additive table was refitted to experiment, and is no longer called Jensen
- The additive atomic polarizability had no recorded source and was labelled Jensen et al. 2002 in error. H, C, N, O, F, S, Cl, Br and I are now fitted to the experimental polarizabilities of 425 solvents (Bosque and Sales 2002), by a procedure fixed before fitting (`benchmarks/polarizability/`). On held-out solvents the mean error is 2.1 % (the old table: 7.8 %, always high); on a second, gas-phase set of 88 compounds it is 4.3 % (old: 9.8 %). It is weakest on very small molecules (water comes out 28 % low) and fused aromatics (about 11 % low), and the result says so. Phosphorus, silicon, boron and selenium were not fitted (no data) and keep unsourced values, with a warning on any result that uses one. The method id changes from `jensen` to `additive_refit`, and results stored under the old id came from the old table.
- A second refit the same day added the CRC Handbook's table of molecular polarizabilities (264 more molecules) and one constant per molecule, because the first table was 16 % low on average for molecules of six atoms or fewer. On held-out molecules that bias is now 9 % low (water: 28 % low before, about 6 % now), the mean error on the CRC holdout 7.7 % against 8.4 %, and the solvent set unchanged at 2.1 %; the criteria were registered first (`benchmarks/polarizability/PREREGISTRATION_2.md`). Phosphorus and silicon are now fitted, to eight and six molecules, and say they are less certain; only boron and selenium remain unfitted. The per-atom values include an equal share of the constant.

### Record gnina default dock as NULL
- The frozen default-dock run (`PREREGISTRATION_GNINA_DOCK.md`, freeze `6301920e`) is NULL: 29 of 29 deciding receptors, Vina 20/29 vs gnina 21/29 (gained 4, lost 3, p = 0.5). Default gnina dock on this catalog is closed. Nothing is in `src/`.

### Polarizability: the additive method no longer claims to be Jensen et al. 2002
- The additive atomic polarizability table was labelled "Jensen (additive)" and cited to Jensen et al. 2002. Reading that paper shows it is a dipole-interaction model fitted for H, B, C, N, O, F and Cl only, and none of the table's numbers appear in it or in any held paper, so the origin is unrecorded. The method is now called "Atomic additive"; projects that stored the old label still select it, and the numbers are unchanged. The docs say what is and is not known about the table.

### Freeze gnina default dock vs Vina
- `PREREGISTRATION_GNINA_DOCK.md` is Frozen 2026-11-05. The question is gnina's own search (no `--score_only`; `--help` default `--cnn_scoring rescore`) into the survey box, not CNN rescore of Vina's poses. No catalog gnina dock in this commit.

### Cao-Liu TSEI now computes for platinum, with a warning
- Platinum has no covalent radius in Lange's Table 4.7, so the TSEI projection refused it. It now uses Cordero 2008's 1.36 Å, and the result carries a note that this radius is on a slightly different scale and that TSEI was only validated on alkyl, halogen and ether substituents. Other missing elements are still refused by name.

### NL-011 bucket C
- NL-011 seed 8901 chain #13: cite N-methyl on the `8-azabicyclo[3.2.1]octane` partner inside `dispiro[...]` instead of a `1-methyldispiro[...]` prefix (multicomponent partner sub-mol expansion + display name).

### Record the gnina CNN pose-rescore as NULL
- The frozen test (`PREREGISTRATION_GNINA.md`) ran on 2026-11-05: 29 deciding receptors, Vina 20/29 vs CNNscore 21/29, gained 3 lost 2 (p = 0.5). CNN rescore of these Vina poses is closed (`RESULT_GNINA.md`).

### Freeze the gnina CNN pose-rescore test
- `PREREGISTRATION_GNINA.md` is Frozen 2026-11-04 with `run_gnina_test.py`. The question is CNNscore re-ranking of Vina's nine poses (not gnina-as-dock, not affinity). Deciding n=29 after 18 CrossDocked2020 hold-outs. No catalog receptor is CNN-rescored in this commit.

### gnina obtain-and-start spike PASSed
- gnina v1.3.3 starts in WSL2 with the RTX 4060. The GitHub "static" binary still needs CUDA 12.8 + cuDNN 9 (~6.4 GiB on `D:/_scratch/gnina/`). No catalog receptor, no `src/` change, not an External Tools tab.

### Sync bookkeeping
- VENDORING.md fork #95 row (naming round 94 / NL-011 bucket A, app #548). `vendoring_mark_synced.py` gains `--append-row` for when the sync row was not added before merge.

### Record the gnina obtain-and-start spike (not yet run)
- `docs/GNINA_SPIKE.md` is slice 1 of the learned-scorer program: WSL2 + CUDA, official v1.3.3 Linux static binary first (~1.91 GiB), `--version` plus a visible GPU to PASS, no catalog receptor, nothing in `src/`. A Frozen preregistration waits on this slice.

### Close the Vina-family second-engine pose-ranking route
- `docs/DOCKING_ENGINE_CANDIDATES.md` records the frozen deciding run (overall HARMFUL) and says not to build an engine seam. Learned scorers (gnina, DiffDock-class) are named as a separate program if started, not an Amendment of this test.

### Record the frozen engine pose-ranking deciding run
- 690 docks (46 receptors × 5 arms × 3 seeds) finished after freeze. Primary vs Vina: vinardo NULL (0/1), dkoes_fast HARMFUL (0/8), ad4 HARMFUL (3/15); smina-default matched Vina on all 46. Overall HARMFUL. Artifacts in `benchmarks/docking/artifacts_engine/` (jsonl, `RESULT.md`).

### Naming
- NL-011 multicomponent `dispiro[...]`: von-Baeyer chain components with empty `numbering_options` now get spiro locants from `compute_vb_numberings` (seed 8901 bucket A; sixteen more chains read back).

### Freeze the docking-engine pose-ranking test
- `PREREGISTRATION_ENGINE.md` is Frozen 2026-11-04 with `run_engine_test.py` `list`/`dock`/`report`. Deciding docks are 5×3×46 = 690 (G4 drop 4PE5; training overlap empty). `list` starts nothing; `report` writes `RESULT.md` only on a complete, single-commit jsonl.

### Mutation-check the engine preregistration gate rules
- Thirteen unique-needle edits of `engine_core.py` (G1–G5 tolerances and comparators, G4 drop cap, failed-gate short-circuit, Bonferroni α, seed majority) are each killed in-process. A missing needle fails; the live file is not rewritten.

### Pin G5 crystal-score fractions from the 17-pilot probe
- Favourable is `--score_only` affinity < 0. Thresholds stay 16/17 (ad4 15/17). Catalog 47-receptor G5 PASSed all five arms (4PE5 on smina; 4DKL and 4PE5 on ad4). `run_engine_test.py g5` scores crystals without rewriting G1–G4 artifacts.

### Close the engine-prereg training-overlap stratum
- Open item 1 is resolved: Vina's PDBbind 2007 refined set (1300), Vinardo's Core 2013 (195), and the BindingDB CSAR dkoes index (746) each intersect the catalog in 0 ids, so `TRAINING_OVERLAP` stays empty and `TRAINING_PROVENANCE_UNRESOLVED` is cleared. PDBbind 2007 general's `1HSG` hit is not the Vina list.

### Docs
- Document PR body convention: no unchecked Test plan checkboxes; use Verified prose instead.

### VENDORING workflow
- Add `tools/vendoring_mark_synced.py` and a master guard so fork rows use `synced` in the code PR, or one post-merge commit instead of a follow-up PR (#547).

### Wire G3/G4 gates and lock an empty training-overlap stratum
- `gates` runs G3 (byte-identical re-dock of 7E2Y on each arm and seed) then G4 (47-receptor paired coverage; skipped on `--pilot`). Open item 1: DeepChem Core 2013 and the dkoes BindingDB proxy intersect the catalog in 0 ids, so `TRAINING_OVERLAP` stays empty; PDBbind 2020 PL hits are not the stratum.

### VENDORING
- Record open-iupac-namer#94 synced after NL-012 / D-395 (application #545).

### Wire G2 score-only control into engine test runner
- `run_engine_test.py gates` now runs G2 after G1 (Vina vs smina-default `--score_only` on nine poses for the first five pilot receptors, 0.01 kcal/mol) and skips G5 when G2 fails; `engine_g2_score_only.py` holds the measurement.

### Set G1 tolerance from full-catalog Vina remeasure
- `G1_DISTANCE_TOL` is 0.05 Å on the survey's two-decimal top-pose distances (was 0.005 Å in draft text); `PREREGISTRATION_ENGINE.md` amendment 1 records the 2026-11-04 remeasure and repeat probe; G1 compares at centi-Å precision like `prep_box_survey.py`.

### NL-012 shape 4: bis methano-benzazocine spiro (D-395)
- When articulation-split spiro cites the same ring-table PIN on both partners, the primed side now uses the von Baeyer systematic name so OPSIN read-back matches the input (locants `4,8'`).

### Wire G1 survey-repro gate into engine test runner
- `run_engine_test.py gates` now reruns Vina at seed 20261029 against `artifacts_prep_box` before G5, writes `g1_results.jsonl`, and skips G5 when G1 fails; logic lives in `engine_g1_survey.py` with tests pinning the 47-receptor recorded set.

### Engine preregistration: pure decision rules and literature checklist
- `benchmarks/docking/engine_core.py` holds the frozen majority-over-seeds rule, gained/lost tallies, Bonferroni sign tests and gate helpers for `PREREGISTRATION_ENGINE.md`; per-arm `G5_MIN_FRACTION` is pinned from the pilot crystal probe. `run_engine_test.py gates` runs G1 then G5 on the measurable catalog (or `--pilot`); shared crystal scoring lives in `engine_g5_crystal.py`. `tests/test_engine_core.py` pins the boundaries. The preregistration's open items now list which training-set sources are held locally versus still needed.

### Naming round 93: flat dispiro, azanide enclosure, boron spiro uide
- `name_polycyclic_spiro` offers `_try_multicomponent_spiro` before nested articulation (NL-011; D-390, D-393, D-394). Compound acyl azanides parenthesise inline substituents (NL-081; D-391). Ring spiro boron anions name as P-72.4 `-uide` PINs (NL-010; D-392).

### Naming limitations: three leftover matrix cells closed
- `NL-010` (`D-392`), `NL-016` and `NL-056` met their cells. `NL-011` gained `D-393` and `D-394`. `NL-013`, `NL-090` and `NL-097` stay open.

### Naming limitations: the remaining coverage cells were run
- `NL-006`, `NL-015`, `NL-077`, `NL-081` (`D-391`) and `NL-095` met their cells and closed. `NL-016`, `NL-056`, `NL-090` and `NL-097` were run and stay open.

### Naming limitations: five round-14 misnames read back
- `NL-099`: the acylamidine, the thioamidine oxime ether, the purine, the hydrazide and the steroid oxime ether each read back as the drawing. `D-162` was not reopened.

### Naming limitations: the two methano-benzocyclooctenes read back
- `NL-098`: `census1027625` and `census1746625` are now named as the oxa and aza tricycles, and each name reads back as the drawing. The old methanobenzocyclooctene names still denote other molecules.

### Naming limitations: the tetrahydropteridinone assembly reads back
- `NL-014`: the one round-82 assembly is named `3-hydroxy-8-(5,6,7,8-tetrahydropteridin-4(3H)-on-7-yl)-5,6,7,8-tetrahydropteridin-4(3H)-one`, and OPSIN reads that name as the drawing. The earlier `1-hydroxy-5-` name is not what is emitted.

### Naming limitations: the stored purinone pair reads back
- `NL-013`: the round-81 hypoxanthine joined to a `3H-purin-3-yl` is now named as the 6-one, and OPSIN reads that name as the drawing. The `1H-purin-1-yl` pair was not in the saved output, so the cell stays open.

### Naming limitations: four spiro shapes re-measured
- `NL-012`: the round-85 tricyclic case now reads back. Two names that OPSIN could not read are unchanged. A spiro of two methano-benzazocines still reads back as another molecule.

### Naming limitations: three-component spiro chains do not read back
- `NL-011`: twenty polycyclic spiro chains (seed 8901) are each named as a nested `spiro[spiro[...]]`, and OPSIN reads none of them. The flat dispiro name of the first chain does read back and is filed as open defect `D-390`.

### Agent instructions: the drive-step catalogue left CLAUDE.md
- The `OPENCHEM_DRIVE` step catalogue now lives in `docs/DRIVE_STEPS.md`, and the lesson-title index is a pointer at `docs/LESSONS.md`, so `CLAUDE.md` fits inside the text Cursor pastes into an agent prompt.

### Naming limitations: the first WS2 cell, unusual spiro atoms
- `NL-010` was run: an arsenic, stibonium, sulfur(VI) and selenium(VI) spiro atom each read back through OPSIN. The borate spiro `C1CC[B-]12CCCC2` is refused rather than named as the neutral compound, so the cell is not met.

### Naming limitations: the WS2 coverage matrix, and the two NL-108 rows classified
- The WS2 coverage matrix is written before any population (`docs/NAMING_COVERAGE_MATRIX.md`, seeds 8901 and 8902); no probe was run.
- `NL-108`: the `(6'Z)` on the bicyclo[2.1.1]hexane one-atom bridge matches the CIP label and OPSIN cannot verify it, so it stays a validator limitation; the bicyclo[1.1.1]pentane name omits E/Z because the CIP label is seqTrans, not E or Z.

### The assistant's replies are now checked against what the application knows, and a false claim is said so under the reply
- If a reply says a preview is waiting for your approval but no approval card is showing, a line under the reply says so ("Nothing was requested and nothing will start"), and the model is told with your next message so it can correct itself. A reply that says the opposite ("there is no preview waiting") is left alone, and so is a true claim.
- If a reply states a decimal number that appears in nothing the model was shown (the molecule summary, your messages, any calculator result in the conversation), a line names it and says to treat it as the model's own, not a result from this application. Rounding is allowed; more places than were shown is not. This applies only when the calculator tools were offered.
- It never blocks or edits a reply and never starts or stops anything. Found by a live local-model run (it said a preview was waiting when none was, and quoted a molecular weight it had not read). It looks at the cards a moment after the reply, because a card can arrive just after it, and the line is scrolled into view.
- The drive harness gains `ai_expect` with `findings`, and `ai_wait` logs what the check found.

### Docking engine candidates: only smina brings another scoring function to native Windows, and a pilot plus a draft test are written up
- New `docs/DOCKING_ENGINE_CANDIDATES.md`: licence, Windows binary, size, version and whether it ran, for smina, QuickVina 2 / QuickVina-W, Vina-GPU, AutoDock4, AutoDock-GPU, Uni-Dock and the closed-source engines, plus a pinned-seed redock of 17 catalogued receptors through the survey's own harness (`benchmarks/docking/engine_pilot.py`). The speed-up engines use Vina's own function and so cannot change pose ranking; smina's other functions gave a mixed result on one seed. Nothing is added to `src/` and no engine ships.
- New `benchmarks/docking/PREREGISTRATION_ENGINE.md`: a DRAFT, not frozen, preregistration for the full test (2.0 A cutoff, three seeds, gained/lost per receptor, exact one-sided sign test, input gates before any count is read).

### Measured: agreement among Vina's poses does not reliably say whether pose 1 is right
- `benchmarks/docking/pose_agreement.py` counts, per catalogued receptor, how many of the other poses sit within 2 A of pose 1 and compares that with whether pose 1 is right. The trend points the hoped-for way (70% right with no agreeing pose, 82% to 88% with two or more) but is not distinguishable from chance on 46 receptors (p = 0.26 at best), so no agreement cue was added to the Docking panel; `RESULT_AGREEMENT.md` holds the table. `RESULT_PLEC2.md` also records that ODDT's `master` already carries the hash fix. No change under `src/`.

### A local model's reply is now bounded and retried when empty, and the assistant says when a reply was empty or cut off
- The Ollama provider now asks for at most 1,024 tokens per reply, with a frequency penalty of 0.5, and asks again once when a reply comes back with no text and no tool call. A live `qwen2.5:14b` run generated one reply for over 15 minutes (it was writing an endless list of invented settings); 4 of 6 first turns did that before the bound. OpenAI and Anthropic are unchanged.
- When a reply is empty, or stops at the length limit, the transcript now says so instead of showing a blank line.
- Measured, and recorded in `docs/AI_CALCULATION_BRIDGE.md` section 27: the whole approval path ran once with a live model (card, Approve, real ORCA, the note), but over ten action prompts the model left a card in 4, twice said a preview was waiting when no card existed, and answered a question as if it had read a result it had not. Nothing ever started without an Approve. One model on one machine.
- The drive harness gains `ai_wait` (wait for a live model to finish) and `OPENCHEM_DRIVE_CAPTURE` (write the first live request to a file, to replay against the server).

### The assistant can use its tools through the Cursor CLI, on your Cursor login and with no API key
- A new provider, `cursor_cli`, runs the assistant through `cursor-agent` (sign in once with `cursor-agent login`). It takes the same tools as the Claude CLI provider through the same written protocol, so the approval cards and the regulatory check are unchanged. Calls count against your Cursor plan; the default model is whatever Cursor is configured to use, and Configure... lists a few others.
- Cursor's agent cannot have its own tools switched off, so each call runs in a throwaway folder in read-only mode with a permissions file that denies file, shell, web and MCP access. Measured: in read-only mode it still read a file outside its folder, and the permissions file stopped that. Shell and write were refused with or without the file, so those rules are untested defence in depth here. `tools/check_cursor_cli_isolation.py` re-runs the probe (and a control without the file); run it when Cursor updates.
- The Ollama model list in Configure... now offers `qwen2.5:14b`. Tried live on one model and one prompt (`benchmarks/visual/ai_live_cursor_cli.json`): it searched, described the calculator, requested it with valid settings and left a card with nothing started.

### The assistant can use its tools through the Claude CLI, on your Claude subscription login and with no API key
- The `claude_cli` provider now takes this application's tools, so the assistant can read results, ask for calculators and leave approval cards while running on a Claude subscription instead of the API (each call counts against your plan's limits). The CLI has no tool interface for them, so the tools are offered through a written protocol: the model writes one fenced `tool_calls` block, the application reads the first block, runs the tools as it does for any provider (the approval cards and the regulatory check are unchanged) and shows the model the results. A reply that does not hold to the protocol is shown as written, never lost.
- Every call to the CLI now leaves your own Claude Code context out (your CLAUDE.md files, skills and MCP lists): a one-word prompt created 60,075 prompt tokens before and 1,090 after. This also applies to the plain-text path the provider already had. Your login still works.
- Tried live on one model and one prompt (`benchmarks/visual/ai_live_claude_cli.json`): it described the calculator, requested it with valid settings and left a card with nothing started. The Cursor CLI is not done.

### The assistant answers in the language you write in, and a local Ollama model is asked at a lower temperature
- The system prompt now says to reply in the language the user writes in (English if they write English). A live `qwen2.5:14b` run answered an English question in Thai when nothing said which language to use.
- The Ollama provider asks for a temperature of 0.2 instead of the server's default (0.8 on Ollama), which was loose for tool calling: the same run invented about seventy settings for one calculator. The OpenAI and Anthropic providers are unchanged.
- The drive harness's `ai_send` step takes `"live": {"provider": ..., "model": ...}` to send through a real provider and record what it did (`benchmarks/visual/ai_live_ollama.json`).

### PLECscore re-tested on properly built inputs: it ranks Vina's poses worse, not better
- The first PLECscore test was invalid: ODDT 0.7 hashes with Python's tuple `hash()`, which changed in Python 3.8, and the poses and receptor arrived without bond orders, charges or non-polar hydrogens. `benchmarks/docking/PREREGISTRATION_PLEC2.md` repeats the test on the same poses with the old hash restored, ligands rebuilt on their chemical-component template, the receptor written out before the PDBQT step and a fidelity gate; both gates passed and the verdict is HARMFUL (1 receptor gained, 10 lost, `RESULT_PLEC2.md`). No change under `src/`.

### The assistant can ask for Fukui functions, and ORCA starts only if you approve a card that says what it is and that it is experimental
- `run_calculator` on `orca.fukui` now leaves a card instead of "run it from its panel". The card names the method, how many ORCA single points the run is (counted from the same plan the run is written from, under your Settings > Quantum chemistry choices: the neutral, the cation and the anion, extra starts for an anionic state at a basis with diffuse functions, and the three cation starts that look for other cation states), that the states are vertical, and, for an anion, that its f+ comes from a dianion. It also says the stage in the registry's own words: experimental, and which two preregistered checks it failed. Approve is the only thing that starts it; the calculator stays experimental and hidden by default.
- An open-shell request, or a species whose electrons cannot all be paired, is refused before a card exists, in the words the Quantum Chemistry panel uses. Conformer averaging is not something a card can choose.
- `QuantumChemistryService.fukui_options()` is a read-only view of the two Fukui settings, so a card and the run read the same ones. The two drive scripts that used Fukui as their example of a calculator that is only described now use docking.

### Compare: open a value in Results, calculate the basics, and read it in plain English
- Double-click a value in Compare (or press Enter, or **Show in Results**) to select that molecule and open that one fact in the Results panel, with its evidence and limits; the Property column opens the first molecule that has a value. A value that is no longer stored says so instead of doing nothing.
- A **Calculate basic properties** button works out the everyday properties for the ticked molecules only (reusing anything already held), with progress shown, so the first look at two molecules is not a table of blanks. Opening Compare still calculates nothing by itself.
- Rows are now keyed by the report they came from, so two calculators that both report "Energy" are two rows instead of one overwriting the other. Copy, CSV and the table text are unchanged.
- **Explain things in plain English** (Settings, Appearance; on by default): selecting a row says what the property means, the highest value is marked with a triangle that does not claim better or worse, two molecules get a short summary worded as calculated/estimated, and ratios are only quoted where a ratio means something (not for LogP). Off gives the plain table.
- **Open side by side** (Compare): the ticked molecules in their own window, one linked Results reader each (side by side for two, tabs for more). Choosing a report or typing a fact filter in one pane moves all of them, double-clicking a value in Compare takes all of them to it even with linking off, and a molecule without that result says so instead of silently showing everything. The panes are fed from each molecule's stored results without selecting it and without publishing anything, held to the selected-molecule panel by a parity test (`ui/reader_entries.py`).

### The assistant can ask for NMR on the tautomers of a finished tautomer distribution, and ORCA starts only if you approve the card
- New calculator `orca.tautomer_nmr` (experimental, hidden by default like the tautomer distribution it starts from). `run_calculator` on it leaves a card that names the finished distribution run it would start from (the newest, or the one named by `distribution_run_id`), the tautomers, the number of ORCA NMR jobs, that it takes the representative conformer of each tautomer, anything it leaves out and why, and that a missing cached reference for the method stops the run at its first result. Approve is the only thing that starts it. With no finished distribution the assistant is told to run the distribution first.
- It runs on the geometries that distribution optimized, so nothing is embedded or optimized again, and a drawing edited after the card withdraws it. The run shows in the Quantum Chemistry panel, can be stopped from its card, and the assistant is told how it ended with your next message.
- The Tautomer NMR button's question, queued line and start moved into `chem/quantum_run_request.py` as `PreparedTautomerNmr`, shared with the card; the button's behaviour is unchanged (its tests pass as they were). The card and the calculator have an explainer in `docs/explainers/nmr_tautomers.md`.

### SOURCES.md index leads with the article title and DOI
- The index and each entry heading in the generated `docs/SOURCES.md` now show the article or book title and a DOI link beside the registry key, so a source can be found without knowing the author-year key. Generator change only; `sources.toml` is untouched.

### Docs: menu icons, the contrast finding and the dead-submenu lesson
- The user guide now says which menu commands carry an icon, the appearance design page records that increased contrast was measured and not built, and the lessons file explains the "QAction already deleted" flake that the menu icons exposed.

### Icons on the menu entries used most
- Nine commands (New, Open and Save Project, Undo, Redo, Recalculate Now, Settings, Exit and Help for the Current Panel) now carry a small drawn icon beside their name. The icons follow the Light or Dark look and grey out with a disabled command; every other entry stays text-only, and no command's name, id or shortcut changed.

### The Synthesis panel can screen a saved plan against the regulatory rulesets again
- A plan kept in a project file comes back with the alerts it had on the day it was made. The new **Re-screen** button screens the plan's molecules again today, in the background, and replaces the old alerts and the line saying they were not repeated. The regulatory check on the target runs first, as for any request, and a target it no longer allows replaces the plan with the refusal. Only the alerts change, never a route, and no planner is started.
- If the screen cannot be made, the plan keeps its old alerts and its dated line. The assistant can read a plan but cannot ask for a re-screen.

### An ORCA job you approved for the assistant has a Stop job button in the assistant's panel
- Approving the assistant's card for an ORCA job now leaves a running card with a **Stop job** button until the job ends. It cancels the job the way the Quantum Chemistry panel's Cancel button does. Pressing it only asks: the run ends when ORCA's run record says it was cancelled, so the ledger, the note the assistant is given with your next message and the stored run agree. If the job cannot be stopped from there, the card says so and gives the button back.
- Only you can press it: the stop is on the approvals handle, which the assistant's tools are never given, and the run's own message now says a person stopped it rather than naming the panel.

### Bond dissociation: past six bond classes, the O-H, N-H and S-H bonds are kept before the C-H bonds
- When a molecule has more than six X-H bond classes, the Bond dissociation dialog's ticked default and an assistant's card now keep a heteroatom X-H bond before a C-H bond, in the molecule's own order. Before, the first six by atom order were taken, so hexanol's O-H was left out while five of its six C-H classes were computed. The dialog and the card use one function (`bond_dissociation.default_bond_atoms`), so they cannot disagree; a molecule with six or fewer classes is unchanged, and the dialog still lets a person tick any six.

### Settings > Appearance has an Interface size: Default, Larger or Large
- Every panel, dialog and table scales its text from the system's own size (x1.15 or x1.3), and a change applies at once with no restart. The pixel-sized notes and the element cells scale with it, and the Settings list refits. The 2D editor and the 3D viewers are web pages and keep their own zoom. A 1.5 step was measured and left out: it elided two Properties controls at the default panel width. See `docs/INTERFACE_SIZE_DESIGN.md`.

### Settings > External tools lists its tools under headings instead of a scrolling tab strip
- The twelve tool pages needed about 1040 px of tabs in a window about 600 px wide, so the strip scrolled sideways and hid the last third of the tools. They are now a list down the left (Programs, Python environments, Downloads, Disk) and every tool shows at once. The pages' button rows wrap so a page no longer sets the window's width.

### Geometry partial charges: NEEMP 2016 EEM method with a resonance option
- `geometry_partial_charge` gains a fourth method, NEEMP 2016's Ccd2016 EEM (typed by element and highest bond order; fitted to NPA charges of PDB ligands; H, C, N, O, F, S, Cl, Br, P). Nitro and carboxylate oxygens would get different parameters by how the structure is drawn, so a new option averages them over the resonance forms (default), uses the drawing as it is with a warning, or refuses. Boron, iodine, metals, several components and unpaired electrons are refused with a named reason. Sulfur bonded to two oxygens and phosphorus above 1.5 e carry a warning: against CHELPG and Loewdin charges this model ran about 1 e higher on them. Jiroušková's Merz-Kollman model stays unoffered.

### The assistant can ask for a tautomer distribution, and ORCA starts only if you approve the card
- `run_calculator` on `orca.tautomer_distribution` now leaves a card, like the other ORCA calculations. It states the charge, multiplicity and method and basis, how many ORCA geometry optimizations the enumeration gives (the tautomers, their stereoisomers and the lowest distinct conformers of each), and, when it applies, that a tautomer or stereoisomer over its cap makes the result incomplete with no population percentages. Approve is the only thing that starts it. It runs on the drawing, so no 3D conformer is needed, and a drawing edited after the card withdraws it.
- A card uses the default conformer search whatever the panel's Full ORCA conformers box says, since that box is a different model and a card cannot state a widget; the card names the Tautomers button as where to choose the other.
- The tautomer-distribution run record carries no input fingerprint, so its completion is matched by molecule and calculation type; the assistant is told how it ended and reads the run as `unverifiable` (the record cannot be compared with the drawing), by the run id the note names.
- The Tautomers button's job count, cost question and queued line moved into `chem/quantum_run_request.py` as `PreparedTautomers`, shared with the card; the button's behaviour is unchanged (its tests pass as they were).

### Phase B computed arbiter: result for pentaerythritol and NIBTN (computed, not measured)
- The arbiter plan's coupled-cluster runs finished and `benchmarks/energetics_props/arbiter/RESULT.md` records them, labelled `computed`: validation RMS 1.31 kJ/mol (floor 3.0), pentaerythritol gas phase -785.4 kJ/mol with 2U 8.6 (it separates the sublimation rows, favouring the two low ones), NIBTN -330.2 with 2U 10.9 (neither condensed measurement is compatible under the fixed rule, so it cannot arbitrate), and PETN 26.7 kJ/mol below its derived comparator, which weakens the NIBTN reading. No `value_kind`, rule or section-11 number changes and R1 is unmet. `arbiter_run.py` gained `--fast-scratch` so ORCA's temporary files can go to a fast drive; the first attempt on a hard disk was too slow.

### The 2D editor's dialogs and the macromolecule viewer's panels are dark in a dark window
- The 2D editor's own dialogs (Atom Properties, Bond Properties, Settings, the periodic table and the rest) used to open as a white box in a dark window; they are dark now, and so are the macromolecule viewer's side panels (Home, Structure Tools, the sequence panel). The structure keeps its own colours in both: nothing above the 3D canvas or the drawing is filtered. Light mode is unchanged.
- An imaginary vibrational mode's row in the IR view is a lighter red in a dark window (pure red was 3.4:1 on the dark table).
- A colour sweep of the interface's own code: every hex literal is now either given a dark value, readable on dark (4.5:1), or listed with the reason it is neither; a new unreviewed one fails a test. The result and a table of how each part of the interface follows the look are in `docs/APPEARANCE_DESIGN.md`.

### The assistant can ask for a bond dissociation enthalpy, and ORCA starts only if you approve the card
- `run_calculator` on `orca.bond_dissociation_enthalpy` now leaves a card, like the single-job ORCA calculations and the proton affinity. The protocol is fixed; its one choice, which bonds, is what the Bond dissociation dialog ticks by default (every X-H bond class, the first six when there are more), and the card lists them, says how many ORCA jobs that is and whether the benchmark measured the molecule, and says which bond classes it leaves out and that the Bond dissociation button is where to choose others. Approve is the only thing that starts it. It runs on the drawing, so no 3D conformer is needed, and a drawing edited after the card withdraws it.
- The weakest bond is what the run finds, so the card cannot pre-select it: the result states the weakest bond computed and every bond's own value.
- The Bond dissociation button's rules (the structure check, the scope refusal, the job count and the question) moved into `chem/quantum_run_request.py`, shared with the card; the button's behaviour is unchanged (its tests pass as they were).

### The assistant can ask for a proton affinity, and ORCA starts only if you approve the card
- `run_calculator` on `orca.proton_affinity` now leaves a card, like the single-job ORCA calculations. The protocol is fixed, so the card has nothing to choose: it states the base, how many ORCA geometry optimizations with frequencies that is, and whether the benchmark measured it; Approve is the only thing that starts it, and a base the protocol cannot compute (a charged one) gets its reason and no card. It runs on the drawing, so no 3D conformer is needed, and a drawing edited after the card withdraws it.
- The proton-affinity button's rules (the structure check, the scope refusal, the job count and the question) moved into `chem/quantum_run_request.py`, shared with the card; the button's behaviour is unchanged (its 11 tests pass as they were).
- The preview of a calculator that runs from its own panel no longer lists "a 3D conformer" as a requirement for proton affinity, bond dissociation and the tautomer runs, which need none.

### Settings has section headings, the Keyboard page remembers its groups, and the command palette shows where a command lives
- The Settings section list now has two headings, **Window** and **Calculations**, over the sections (still A-Z inside each). A heading is not a page: the arrow keys step over it, Home goes to the first section, and clicking it changes nothing. Every page is found by the section's id, never by its row, so opening Settings at a section from anywhere works as before.
- Settings > Keyboard gains **Expand all**, **Collapse all** and **Reset layout**. Which groups you left closed is remembered between sessions (stored under stable group ids, not the headings you read, so rewording a heading cannot lose it). A search is only a temporary view: it opens the matching groups, and clearing it puts the groups back as you had them.
- The command palette draws each result's menu path (for example `Tools > Calculators`) dimmed on the right of its name; a long path is shortened from its left and never pushes the name aside, and a narrow window no longer scrolls sideways.
- The Settings text for Appearance still said the 2D drawing area stays light in dark mode; it now says what it does.

### The AI Assistant can ask for an ORCA job, and ORCA starts only if you approve the card
- `run_calculator` on a single-job ORCA calculation (`orca.sp`, `orca.opt`, `orca.opt_freq`, `orca.nmr`, `orca.nmr_coupling`, `orca.delta_scf`, `orca.led`) now leaves a card with the molecule, the method and basis, the charge and multiplicity and what the job costs, instead of only describing it. **Approve is the only thing that starts ORCA**, and the assistant has no call that presses it. The job then runs in the Quantum Chemistry panel by that panel's own Run rules (the same refusals, the same conformer, the same arguments to the service), where it can be followed and cancelled, and the assistant is told how it ended with your next message and reads it with `read_quantum_runs`. Proton affinity, bond dissociation, tautomers and Fukui stay "run from its own panel".
- A card is bound to the drawing as well as the conformer: the stored conformer keeps its fingerprint when the drawing is edited, so a card for a structure that has since changed would have survived the edit. It is withdrawn now and hands nothing to ORCA.
- The Quantum Chemistry panel's interaction-breakdown cost dialog reads its rules and words from the same shared review the card uses; the boxes it shows are unchanged.

### Preregistered test: does PLECscore order Vina's poses better than Vina does?
- `benchmarks/docking/PREREGISTRATION_PLEC.md` fixes, before any receptor is rescored, a test of re-ranking the nine Vina poses of each catalogued receptor by ODDT's shipped PLECscore, with the decision rules in `plec_core.py`, a three-stage runner (`run_plec_test.py`, and `plec_rescore_runner.py` run by ODDT's own Python) and `tests/test_plec_core.py`. Eight receptors that are in the model's own training set are reported apart. The one-receptor smoke test found three places where ODDT 0.7 meets a modern library; they are recorded in the preregistration. Run: INCONCLUSIVE by the preregistered sanity rule; 1 receptor gained and 18 lost their correct top pose (`RESULT_PLEC.md`). No change under `src/`.

### The Quantum Chemistry panel's Run rules are in one function (`chem/quantum_run_request.py`)
- Every rule for "may this molecule be run on ORCA as asked, and with what" (a molecule, a conformer, a usable one, a method, an open-shell Fukui run, an average over conformers) moved out of the Run button's 125-line handler into `prepare_run`, with `RunChoice`, `PreparedRun`, `RunRefusal` and `start`. The button reads its widgets into a `RunChoice` and calls it; nothing it does changed. This is the first step of letting an assistant's card start an ORCA job the person approves: the card has to be checked by exactly the rules the button is, and could not be while they lived in a handler that read widgets.
- The button's behaviour was pinned through the real panel before the move (`tests/test_quantum_run_button.py`, 16 tests; most branches had none), and the function is tested directly (`tests/test_quantum_run_request.py`, 14 tests).

### Naming round 92: ring and ylidene stereo is named, and a polyspiro system's terminal rings are numbered both ways
- RDKit's legacy stereo perception cleaned the chiral tag off ring atoms whose branches differ only by another centre's configuration, and the stereo of a double bond between two rings, when a SMILES was parsed, so the engine never named them (`4-methyl-1,1-bis(4-methylcyclohexyl)cyclohexane` lost the central ring's `1r,4r`, a cyclohexylidene lost `E` and `s`, a carbinol between two such rings lost its `R`). `name_smiles` now runs under RDKit's non-legacy perception (counted and restored, so concurrent calls are safe), and three CIP Validation Suite entries carry the suite's labels. Closes most of NL-109.
- A terminal ring of a polyspiro system is numbered in both directions, the numberings that tie are offered to the stereodescriptor tie-break, and a chirality centre precedes a pseudoasymmetric one when every rank ties: the tetraoxatetraspiro of the book's P-93.5.3 example 5 is `(3R,4r,7S,10s)-1,5,8,11-tetraoxa...` in 16 of 16 atom orders (it was `1,6,9,12` or `1,5,9,12`). Closes NL-107 (D-389).

### Naming limitations plan: the CIP Validation Suite recorded as a second oracle, NL-109 filed
- NL-001's bridged cases agree with the suite's labels; NL-107's descriptors are right at atom level (numbering direction only); NL-109 records four suite entries where the engine states fewer or different stereo descriptors. Documentation only; nothing from the suite is copied into the repository.

### The AI Assistant can read the ORCA jobs you ran (`read_quantum_runs`)
- A new read-only tool lists the ORCA jobs run for the selected molecule: which calculation, the method and basis, charge and multiplicity, whether it finished, failed or was cancelled, what it warned about, and which outputs it produced. Asked for a job by id (up to three at a time), it also reads the numbers, an infrared analysis as its modes. Before, the assistant could read an ORCA energy but could not see a job that failed or was cancelled, a warning, a spectrum or a vibrational analysis. A run on an earlier structure is marked historical and listed only on request. It cannot start, stop or approve a job, and the structure that went to ORCA is never sent.
- The serialiser behind `read_results` told every infrared spectrum as "0 peaks" (a vibrational spectrum keeps its numbers in modes, not per-atom values). It now tells the modes, for a stored result as well as a run.
- New drive step `qc_fixture_run` gives a molecule a run without starting ORCA, and `benchmarks/visual/ai_quantum_runs.json` drives the tool in the real window.

### A person can choose which piece of a salt or mixture the calculators describe
- **Properties** shows a "Compute on:" row under the header when a drawing has two or more different components: Automatic (ChEMBL's parent, else the largest piece, as before) or any one component. The pick is a command, so it undoes and redoes, and it recomputes the molecule's results for the piece now meant.
- **Saved with the project** as the component's canonical SMILES (`component_choice` on the molecule, written only when set), so a redrawn or reordered drawing keeps the choice and an older project opens with the automatic pick. A choice no component matches any more (the drawing was edited) falls back to the automatic pick.
- **The result says so**: its first limitation and `caveat` read "the component you chose", and its record has `component_choice = "chosen"` where the automatic largest-component pick records `"largest"`. The choice is part of the drawing's input fingerprint, so a result for one piece is never replayed for another.
- **Not covered yet**: the three pure-substance methods (solubility, Joback, Hansen) still refuse any second component, and a metal complex still refuses (ChEMBL's exclusion), whatever is chosen.

### Docs: the roadmap's Phase 1 to 4 status paragraph is current again
- `docs/ROADMAP.md` said bond dissociation energy was "preregistered and not yet reported", that scores over 3D numbers were not built, and that the synthesis helper's Stage 1 was built with only the second quality protocol left. All three were out of date. The paragraph now says what is true on master: proton affinity and bond dissociation are LIMITED and shown (since 2026-10-23 and 2026-10-25), scores over 3D numbers are built, the planner's quality was measured three times (the patent-route figure of protocol 2 and the lower figure of protocol 3, on routes newer than the model's training data), and what is still not built is the ORCA dispatch adapter and the live provider run for Phase 1.

### The Docking panel says pose 1 is the best-scoring pose, not a verified one
- A sentence under the pose table quotes the redocking measurement (the top pose was within 2 A of the crystal pose for 35 of 47 receptors, and for 9 more a pose that close was among the nine but ranked lower) and names, in this run, the poses that score within 2.85 kcal/mol of pose 1 yet sit more than 2 A from it, because the score cannot separate those. Hovering such a row says where it sits. It never names a correct pose. The arithmetic is `chem/pose_choice.py`, and a test holds the quoted figures to `benchmarks/docking/PREP_BOX_RESULT.md`.

### Naming limitations plan: Blue Book oracle for NL-001 and the 23 ylidene molecules triaged
- The Blue Book's `r`/`s` worked examples agree with the engine's pre-validation descriptors on three bridged constructions (`NL-001` stays a validator limit); `NL-002` has no book oracle and is blocked; 18 of the 23 ylidene inputs are not embeddable by RDKit so the pin test cannot judge them; two new rows (`NL-107` tetraspiro numbering, `NL-108` ylidene stereo on a one-atom bridge). Documentation only.

### Research: Phase B evidence file, Font and Muntasell 1995 (G70, G71) makes pentaerythritol's sublimation enthalpy four studies, not three
- `benchmarks/energetics_props/PETN_EVIDENCE.json` and `.md` gain two rows read in the paper, and the B03 and G68 notes are tightened. Font and Muntasell 1995 measured pentaerythritol themselves, where their 1994 paper had re-reported Nitta's value: 134 +/- 7 kJ/mol for the crystalline phase at 441 to 461 K (142 extrapolated to 298 K, G70) and 96 +/- 9 for the plastic phase at 465 to 477 K, a different solid that is not pooled with the crystalline values (G71). The crystalline values are now 131.4, 143.9, 161.0 and 134 kJ/mol from four studies; the new one sits 27 kJ/mol below Barone's over almost the same temperatures, so the spread is real and not a temperature artefact. B03's seven rows rest on four studies, which replaces the looser "five measurements at most". No entity state, no `value_kind` of an existing row and no number of the preregistration changes.

### Docking: a survey of whether bad default poses come from setup
- `benchmarks/docking/prep_box_survey.py` redocks all 49 catalogued receptors in two preparation arms and classes each result. On real Vina, 35 of 47 top poses were within 2 A of the crystal ligand and 44 of 47 had a correct pose among the nine; no setup step failed, so the gap is pose ranking and not receptor or box preparation. Benchmark only; the application is unchanged. Details and limits are in `benchmarks/docking/PREP_BOX_RESULT.md`.

### Naming: a bridged parent keeps the stereo descriptors OPSIN can read (round 91)
- When OPSIN rejects a name, the validator now drops bridged and spiro R/S descriptors one atom at a time, fewest first, and keeps the first name that reads back to exactly the input, instead of dropping by locant number across the whole name. A norbornyl group on a bicyclo[2.2.2]octane (10 of 10 sampled isomers were named flat) and 2,4-difluoroadamantane (2 of 4) now keep descriptors that pin each isomer (D-388). Where OPSIN cannot read a bridgehead or an `r`/`s` descriptor and no subset pins the isomer, the flat name stays.

### Docs: assistant notes moved into versioned pages
- The naming engine rounds history (docs/NAMING_ROUNDS.md) and notes on CI and the suite, worktrees and tooling, the quantum-chemistry programs, data and models and product planning (five more pages under docs/, named *_NOTES.md) moved from private assistant notes into the repository, verbatim, so they can be read, searched and linked. Nine papers those notes cite were added to docs/sources.toml as reference-only rows (eight checked against their Crossref records, one recorded without a check), and two stale calculator counts in the notes are declared as history. No code changed.

### Research: Phase B evidence file, five rows (G65 to G69) that check a literature search's leads for nitroisobutylglycerol trinitrate and pentaerythritol's sublimation enthalpy
- `benchmarks/energetics_props/PETN_EVIDENCE.json` and `.md` gain five rows, each read in the paper, and one note correction (B03). No third measured combustion or formation enthalpy for nitroisobutylglycerol trinitrate turned up: Dong et al. 2017 says its heats of combustion were measured, but its Table 3 gives this compound's 2205.2 kJ/mol to the literature (Zeman 1995), which is NIST's Médard and Thomas figure again (G65); a 2008 Russian preparation patent states -54 kcal/mol with no source (G66); and the 1971 handbook AMCP 706-177 has an entry with no enthalpy in it (G67). Pentaerythritol's four published sublimation values (131.4, 143.9, 161.0 and 163.0 kJ/mol) are three measurements: Font and Muntasell 1994 did not measure it and re-report Nitta's value as 131.3 (G68), and Jones 1960 compiles Nitta and Bradley and Cotson (G69). No entity state, no `value_kind` of an existing row and no number of the preregistration changes; the nitroisobutylglycerol trinitrate entity stays `disagree` and R1 stays unmet.

### Restart protocol v3: Arms C, D, D-Ph and C-Br run — C PASS, D PARTIAL (benchmark records)
- Arm C (six C-H bonds next to F and Cl, ATcT): PASS, MAE 0.94, mean error -0.94, max 1.86 kcal/mol. Arm D (four thiol S-H bonds, references from the gas-phase acidity cycle that share an anchor): PARTIAL, MAE 1.78, mean error -1.78 (limit 1.5, within the band that cannot tell the sides apart), max 2.90; the first arm in which the numerical-frequency step for radicals fired (nine jobs, eight clean, one "frequencies not verified"). D-Ph (thiophenol) and C-Br (four bromine bonds) are reported only, with no claim. A follow-up numerical job on the largest error's analytic radical (1-propanethiol) moved that bond only +0.34 kcal/mol, from -2.90 to -2.56, so the arm stays PARTIAL (1.69) and about 1.2 kcal/mol of it is unexplained. The calculator is unchanged: no scope change and no S-H value is made by these results. Records and reports are in `benchmarks/restart_v3/artifacts/`, the results in `RESULT_C.md`, `RESULT_D.md`, `RESULT_Dph.md` and `RESULT_CBr.md`.

### Naming limitations: the first stereo audit (workstream 1) is recorded
- `docs/NAMING_LIMITATIONS_PLAN.md` now holds the measured result for `NL-001` to `NL-005`: a bridged parent inside a larger molecule loses all its stereo although a pinning name exists (`NL-003`), 2,4-difluoroadamantane is flattened needlessly in 2 of 4 isomers (`NL-004`), and the pseudoasymmetric, substituted-bridgehead and adamantane-spiro cases are validator limits whose descriptor identity is still unresolved. Documentation only; no engine change.

### Docking: a driven check of the pose checks on real Vina
- `benchmarks/visual/docking_pose_checks.json` docks fentanyl into 5C1M with the real Vina through the Docking panel and captures the "Vina score" column and the physical-checks sentence under the pose table (passed 2026-10-29, nine poses). Checking tooling only; the application is unchanged.

### Docking: the score is called a score, and every pose gets four physical checks
- The Docking panel's "Binding Affinity" column is now "Vina score (kcal/mol)", and its tooltip and the User Guide say it is a pose score for ordering poses of one ligand or comparing similar ligands docked the same way, not a Kd. Under the pose table the panel now states how many poses failed four distance checks (a clash with the receptor, the ligand folded through itself, leaving the search box, touching no receptor atom), with each row's detail in its tooltip and a reminder that passing does not mean the pose is right. The stored field and the Help id are unchanged, so saved projects open as before.

### Research: the three Phase B density papers are in the literature log and manifest, with their printed errors and the leads their reference lists name
- `docs/LITERATURE_LOG.md` gains a section for Tarver 1979 and Keshavarz 2009 (two papers): what was read, how it was checked, and the printed errors found (Tarver's furan volume, Keshavarz's CNG coefficient, a caption count). `docs/research/literature.toml` carries the same findings on the three held entries, replaces a placeholder title with the one on the file's first page, and records three papers the reference list names and the library does not hold (two 2007 Keshavarz density papers, Nielsen 1973) as `not_held`. Records only; no code or number changes.

### Research: Phase B enthalpy arm, a second root for pentaerythritol's solid, the `historical` flag, and a study-stated combustion step (Amendment 4)
- `benchmarks/energetics_props/PREREGISTRATION.md` gains section 18. Stohmann and Langbein 1892 (read on the page images) measured pentaerythritol's combustion enthalpy independently of Médard and Thomas 1954, which the NIST WebBook, the CRC Handbook, Lange's and both Domalski compilations all trace to: 5.4 kJ/mol apart on the combustion enthalpy, 5.5 on the formation enthalpy. Three owner decisions are written in: a combustion measurement may be filed with a formation enthalpy computed by this study's own fixed step (CODATA CO2 and liquid-water values, frozen with the corpus; 3.1's `derived_from_measured` row is reworded); a `historical` flag, defined by property (no standard-state correction or an undefined calorie, not a date), with its 8.2 rule (compared on the combustion enthalpy, the 10 kJ/mol tolerance unchanged, with a 0.2% calorie uncertainty stated beside the comparison and not added to it, never turns `disagree` into verified); and R1 is stated to be still unmet, because the sublimation leg (131.4 to 161.0 kJ/mol) is unchanged. The three pentaerythritol observations are recorded as rows B08 to B10 of `PETN_EVIDENCE.md` and its JSON. No number of section 11 changes and no corpus row is written. `tests/test_energetics_props_inventory.py` now expects sections 1 to 18.

### External Tools opens on a Setup guide
- Settings > External tools now opens on a Setup guide: for each tool, what it is for, what stops working without it, whether it is Recommended, Optional or Advanced, the one next step, links to get it and to the Help, and its live status; an "I want to" box narrows it to the tools one task needs. A test holds the guide to the tool tabs, the Help topics and the links, so a new tool cannot ship without a row.

### xtb compared with ORCA and Psi4

- Ran the frozen comparison of xtb with ORCA and Psi4 and recorded the outcome. xtb structures are close to ORCA's B3LYP/def2-SVP ones (median 0.014 A, worst 0.26 A) but should be treated as quick and rough; its energy differences are not reliable for ranking isomers or conformers (tier C); and starting an ORCA optimization from an xtb structure does not reduce ORCA's cycles. The xtb tab's note now says this.

### The menus are grouped and in order, the Keyboard page is collapsible, and the 2D drawing is dark in dark mode
- Every menu is laid out from one table (`src/openchem/app/menu_layout.py`): the conventional commands stay where they were (New, Open and Save Project, Undo and Redo, Settings, Exit, Help for the Current Panel, About), related commands sit in submenus that open on hover (File > Molecules, Structure > Layout and Clean-up, Tools > Calculators and Reference, View > Panels, Help > Manual), and everything else is A-Z. View > Panels lists every panel A-Z, and a plugin panel joins it in its place. No command id or default shortcut changed (a committed snapshot test holds that), so a shortcut you set is still yours.
- Settings > Keyboard shows one collapsible section per menu a command lives in, in the menus' order, with its count; only the first is open, a search opens the sections with a match and hides the rest, and clearing it puts every section back as you left it. The Settings sections themselves are now two runs, each A-Z: how the window looks and behaves, then how calculations run.
- Dark mode now darkens the 2D drawing area too. Only the ink the editor draws in black (bonds, carbon labels, charges, stereo wedges) turns light; nitrogen blue, oxygen red, chlorine green, selection and hover are untouched (a live test compares every atom colour dark against light), and the editor's own image export is identical either way.
- The top-level menus were Python-owned wrappers that the window did not keep, so a menu and its actions could be destroyed when the wrapper was collected; the window now owns them.

### xtb engine

- Added xtb (GFN2-xTB and GFN1-xTB) as a third quantum-chemistry engine for single points, optimizations and frequency jobs. Download the Windows build yourself, then point the new xtb tab in External Tools at it (Locate or Browse; its Test runs a two-atom calculation); with xtb set up, the Engine box on the Quantum Chemistry panel offers it and the method box offers its two methods. It is far faster and far less accurate than ORCA or Psi4 and has not yet been compared with them.

### Restart v3: a computed 0 K to 298 K step for the propanethiol references, and the runner for Arms C, D and C-Br (benchmarks only; no calculator changed)
- `benchmarks/restart_v3/thermal_step.py` replaces the borrowed +5.2 kJ/mol with a step computed from B3LYP/def2-TZVPD frequencies. The method gives 5.16 kJ/mol for ethanethiol against Ervin 2015's published 5.2, and 5.09 and 4.98 for 1- and 2-propanethiol; the two references move by -0.02 and -0.05 kcal/mol (87.72 +- 0.62 and 87.08 +- 0.63). The records are committed and `tests/test_restart_v3_references.py` recomputes the steps from them.
- A caution recorded in the preregistration, and followed up: two of three optimised 2-propanethiyl structures are saddle points (-233 cm-1) on a very flat double well, 0.04 kcal/mol above two minima (reached by following the mode, +216 cm-1) that match the one already used. The step is unaffected, but a radical left on such a saddle would get a numerical-job enthalpy about 0.5 kcal/mol too low; the report prints the frequencies so it is visible.
- `run_restart_v3.py` and `restart_v3_core.py` add the numerical-frequency stage (one `NumFreq` job for a radical still imaginary after the re-run, no displaced restart, enthalpy kept and labelled when the numerical mode is below -20 cm-1, any radical size, labelled above 12 atoms) and the bond lists, references and reading rules of the three arms. Tested with excerpts of real ORCA output and a stand-in ORCA, and run once on a spent bond (methanethiol S-H) on real ORCA: the numerical job replaced an imaginary mode of -1328 cm-1 with +601 cm-1 and moved the radical's enthalpy by +0.99 kcal/mol (bond energy 84.97 against 87.35, disclosed in the preregistration). No arm has been run.
- **Arm D-Ph (thiophenol S-H, reported only):** the one aromatic thiol, read against every determination (Lim 2007 and Devine 2008 at 0 K, converted to 298 K with a COMPUTED thermal step of 4.30 kJ/mol; Borges dos Santos 2002; Luo's range), with Devine's value as a one-sided upper limit and a claim only for a gross failure (more than 5.0 kcal/mol outside the whole span, 77.83 to 83.5). Devine's upper limit (81.17 at 298 K) lies 2.3 kcal/mol below the top of the other determinations. No verdict; no scope change follows from it.
- **Arm D has a fourth deciding bond, tert-butanethiol S-H** (decision D7): its reference is the same acidity cycle with a thermal step computed for it (5.14 kJ/mol; 87.36 +- 0.63 kcal/mol), and its 14-atom radical is the benchmark's only test of the numerical job above 12 atoms. NOT EVALUABLE is now two or more of the four missing. The second independent read's findings are fixed: a refused report states no verdict anywhere, the drift check sees uncommitted edits and no longer refuses a run for a commit that touched nothing watched, ORCA's process tree is killed on the time limit, and a structures file is stamped with its bond list.
- **Arm C was run (2026-10-28, frozen commit `a14c01a3`): PASS** on its six halogen C-H bonds, mean absolute error 0.94 kcal/mol, mean signed error -0.94, largest 1.86 (fluoroform), standard error 0.24. No radical kept an imaginary mode, so the numerical stage was not exercised. `benchmarks/restart_v3/RESULT_C.md`; no calculator changed.

### Naming: a diazo compound drawn C=[N+]=[N-] is named as a diazo compound
- Diazomethane drawn `C=[N+]=[N-]` was named `imino(methylidene)azanium`, which OPSIN reads as CH3N2+, a different molecule; 124 of 150 generated diazo compounds read back wrong. The diazo functional group overlapped the imine it contains with no subsumption entry, and the imine won. The names are now the Blue Book's (`diazomethane`, `ethyl diazoacetate`, `1-diazo-1-(trimethylsilyl)propan-2-one`, P-61.4). On diazo populations never looked at while fixing: 447 of 450 read back exactly, the other three differing in stereo only. The other Lewis form, a diazonium and an azide are unchanged.

### External tool candidates inventory

- Added `docs/EXTERNAL_TOOL_CANDIDATES.md`: a provisional triage of open-source tools (xtb, CREST, RXNMapper, Syntheseus, docking pose checks, gnina, Meeko and others) that could follow the locate/test/measure pattern, with the gate that would promote each. Documentation only; no code and no tool is added.

### Research: Phase B crystal density, the published candidates transcribed and Candidate D's group list fixed (Amendment 3)
- `benchmarks/energetics_props/PREREGISTRATION.md` gains section 17 and closes items (d) and (e) of 15.9. Tarver 1979 (188 compounds, 26 + 47 group volumes) and Keshavarz 2009's two correlations (113 and 59 compounds) are transcribed and checked three ways: each row against its own arithmetic or printed correlation, and 84 shared compounds between the papers (80 agree to the printed digit). The full tables stay in the maintainer's private notes; `density_candidates_manifest.json` holds entity keys, counts, hashes and the printed inconsistencies by id (6 of the 256 printed compounds are in the COD corpus, 5 of them held out, so they are removed from those models' evaluation). Findings worth knowing: Tarver's volume for furan is half its group sum, and Keshavarz's arene correlation prints its CNG coefficient as -0.751 while its own tables need -0.0751. Keshavarz reports an rms deviation, not a mean absolute error, so the replication criterion is not applied to it. Candidate D's ten groups, element list, weights, ridge grid and refusals are fixed before any fit (`epb_density_candidates.py`, tested on synthetic data). Nothing scored; no COD label compared with a prediction.

### Naming limitations: one inventory of what the engine still gets wrong
- Added `docs/NAMING_LIMITATIONS_PLAN.md`: 93 canonical rows (class, priority, confidence, workstream, next action, closure criterion) mapping the 13 strict-xfail `OPEN` regression rows, the round 80 to 89 "left open" bullets and the older "Open after round N" sections. Documentation only; no engine, test or `KNOWN_LIMITATIONS.md` change.
- Records the baseline it was read against (application `4c0696b1`, fork `58058f0`, both files' blob hashes) and that the printed round dates in `KNOWN_LIMITATIONS.md` disagree with the merge history (round 89 printed before rounds 87 and 88).
- Re-measuring the older sections on the current engine found one confirmed wrong molecule, `NL-070`: a diazo compound drawn `C=[N+]=[N-]` is named as an iminoazanium that OPSIN reads back as a different formula (six of six shapes). The four cluster rows are split; 8 rows are unadjudicated read-back mismatches and 6 are stereo identities no check can settle.

### The five CI test shards are balanced on weights measured from a real run
- Shard 4 of five took 29m45s (15 s under the 30-minute step limit) and timed out once, while the others took 19 to 22 minutes: the committed weights were stale (many files had none), so the split that looked even at 972 s per shard was really 1010 to 1686 s. The weights, the Qt-test counts and every pin were regenerated from that run's JUnit; the re-balanced shards model at about 1299 s each, and the old pins under the new weights reproduce the measured spread, which is the check that the model is right now.

### Restart-v3 preregistration: decisions taken, a thiol S-H arm from the gas-phase acidity route, and a reported-only bromine arm (benchmarks only; no calculator changed)
- `benchmarks/restart_v3/PREREGISTRATION.md` records decisions D1 to D5 (12-atom cap for the numerical frequency job; R1 alone with the 4-in-40 miss stated, and a numerical result below -20 cm-1 kept and labelled "frequencies not verified"; the six halogen bonds deciding; S-H re-decided; bromine a reported-only sub-arm). It is still a DRAFT and nothing in it has been run.
- **S-H is now a deciding arm (Arm D) of three bonds** (ethanethiol, 1-propanethiol, 2-propanethiol), from Ervin 2015's re-anchored gas-phase acidities and photodetachment electron affinities. Ethanethiol's value is published (87.16 +- 0.53 kcal/mol); the propanethiols' are derived here with a borrowed thermal correction and say so. The three share an acidity anchor with the first run's methanethiol bond, which the report must state.
- **Bromine stays reported only (Arm C-Br).** An independent bromination value agrees for bromomethane, but a coupled-cluster calculation sits 2 to 7 kJ/mol below Seetula's values, bromoethane and bromochloromethane are contested by other determinations, and Leplat 2013 shows the R + HBr method is disputed.
- `benchmarks/restart_v3/references.json` holds the printed inputs; `tests/test_restart_v3_references.py` recomputes every derived number from them and holds the ethanethiol cycle to the paper's own published figure.
- `benchmarks/restart_v3/LITERATURE_LOG.md` is the record of what was searched, fetched and read (PDF file names, NIST values, what an outside search got right and wrong, the reusable prompt); eleven papers are registered in `docs/sources.toml`.

### Research: Phase B preregistration, Amendment 2 (the correction study's minimum and pair population)
- `benchmarks/energetics_props/PREREGISTRATION.md` gains section 16: the density correction study needs at least 35 held-out entities (section 11.2's derivation at the study's own ceilings, no allowance; fewer is NOT EVALUABLE), its pairs are drawn from every organic nitrogen-containing crystal rather than only the four explosophore groups (369 pairs of 349 entities, 82 held-out), the explosophore pairs are flagged and reported beside the whole and never gate it, and the mechanics now fixed in code are written down. It also states that the widening followed a count (8 held-out explosophore entities against a minimum of 35), no density having been compared with anything. Items (d) and (e) of 15.9 remain open. Text only; nothing scored.

### The test suite runs in five CI shards instead of four
- Shard 1 of four took 27 minutes on one run of master and 32 on the next over identical code and hit the 30-minute step limit with no test failing, so four shards were at capacity on a variable runner. Five shards carry the same files at about 970 s of modelled cost each instead of 1215 s. The step limit is unchanged. The master ruleset's required checks must change from `test suite 1/4`...`4/4` to `1/5`...`5/5` when this merges.

### Research: Phase B low-temperature density correction study, code and tests only (nothing scored)

- `benchmarks/energetics_props/epb_density_correction.py` is the correction study of `PREREGISTRATION.md` 15.8: a constant and a temperature-linear thermal-expansion form, both fitted in closed form (least squares on the density ratio) on development pairs only, chosen on selection pairs, scored once on held-out pairs behind a lock and a frozen file list, with an entity-resampling 95% bootstrap interval and the bar of 0.015 g/cm3 (interval's upper end 0.02). It reads `cod_correction_pairs.json` and refuses a pair outside the rules of 15.8.
- **The pairs are widened to every organic, nitrogen-containing crystal (owner, 2026-10-27).** The four explosophore groups alone gave 49 pairs and 8 held-out entities, below the minimum of 35 held-out entities that the code uses (the section 13 derivation at the 4/3 bar, 34.6 rounded up; confirmed by the owner), so the outcome would have been `NOT_EVALUABLE` however the fit behaved. `pairs_for_study` no longer asks for an explosophore family, so `cod_correction_pairs.json` now holds 369 pairs (23 more dropped on the volume ratio), 82 held-out entities, and the study can be evaluated. Each pair carries an `explosophore` flag (both determinations carry one of the four groups); the 49 flagged pairs and their 8 held-out entities are reported beside the whole as a descriptive subset, never as the gate. The split manifest is unchanged. The preregistration text does not yet say either the 35 or the wider population; an amendment will, after the other open amendments merge. 46 tests, and every mutation of the rules is caught.

### Research: Phase B crystal-density corpus built from the full COD snapshot (counts only, nothing scored)

- `benchmarks/energetics_props/epb_cod_corpus.py` reads the February 2025 COD archive as a stream (133,170 candidate entries, 0 unreadable) and gives every entry one disposition under the rules of `PREREGISTRATION.md` section 15: 2,970 accepted determinations make 2,848 entities (one heavy-atom connectivity each), of which 2,797 have a resolved label (median of one form; 43 have different forms and 8 spread over 0.03 g/cm3, both left unresolved). The 60/20/20 split is development 1,687 / selection 591 / holdout 519, with the two previously examined compounds that COD holds at room temperature forced into development. The corpus stays beside the archive; `cod_split_manifest.json` (checksum recorded), `cod_corpus_summary.json`, `cod_correction_pairs.json` (49 matched low/room-temperature pairs for the correction study) and the generated `COD_CORPUS_REPORT.md` are committed.
- Bond orders for the accepted determinations are perceived from coordinates (2,926 of 2,970), replacing Open Babel's unusable ones: nitro groups are set aside as placeholders, the rest is perceived by RDKit, and 15 known explosophores came back with identical InChI. `cod_structure_pass.entity_key` now hashes heavy atoms only, so unplaced hydrogens do not split an entity. 13 mutations of the builder's rules and 5 of its committed outputs are each caught by a test.

### A layout menu on every panel's title bar, and buttons that belong to the panel
- Every panel (Console and Jobs included) now has a **…** button in its title bar. Its menu moves the panel to the left, right, top or bottom, shows another panel alongside it, locks it open or releases it, floats it into a window of its own and docks it back, and returns it to the side it started on. What those did already worked by dragging or from the rail's right-click menu; nothing on screen said so. **Expand panel** grows the panel along its side as far as the window allows (the editor keeps its minimum size and the other panels shrink to theirs), and **Restore size** puts every panel back, not only that one. It stays expanded when you resize the window, any other change to the layout ends it first, and closing restores first so an expanded arrangement is never saved as your layout. The float icon moved into the menu, so the bar has the same three fixed buttons. See `docs/DOCK_LAYOUT_DESIGN.md` for the measurements behind Expand.
- Panels can put their own buttons in the title bar. **Results** has **Report** (Copy report, Export report...), greyed with no report showing and on the project table; **Structure Check**'s Check again moved up from the bottom of the panel; **Jobs** has **Cancel all**, which asks every job that can be cancelled to cancel (and says it *requested* that, never that they stopped, because a job stops when its service stops it). It asks first for more than one job, and is greyed when none can be cancelled.
- Panel titles that are too long for the bar now end in an ellipsis instead of being clipped, with the whole title in the tooltip, and every title-bar control has a fixed name and an accessible name.
- A move followed at once by View ▸ Reset Panel Layout could leave the reset panel marked as placed (the rail would then not hide it); the reset now drops any placement decision still waiting.
- Found by driving the real window: the first version of the layout button drew the Qt logo, because the standard title-bar menu icon is the window's own icon on Windows. It is a text ellipsis now.

### Research: Phase B preregistration, Amendment 1: the owner's decisions of 2026-10-26 on crystal density

- `benchmarks/energetics_props/PREREGISTRATION.md` section 15 records the decisions: the primary population for crystal density is COD entries that carry a nitrate ester, nitramine, C-nitro or azide group (a ring with two nitrogens is not an explosophore), with the books' known energetic materials as a separate side stratum; label quality is a quality filter (R at most 0.07, 273-303 K, repeats to the median, repeats spreading over 0.03 g/cm3 unresolved) with the agreeing subset as a side check; the gate, the numbers and the 60/20/20 split are confirmed; the famous compounds stay out of the sealed set; no CSD access is assumed; room temperature only for the claim, plus a gated low-temperature correction study with a 0.015 g/cm3 admission bar.
- The entity key for a COD entry is an element-graph hash of its heavy-atom connectivity (`cod_structure_pass.entity_key`), tested to ignore bond orders, charges and stereochemistry. The preregistration is still a draft: it freezes when the corpus builder and its parser tests merge, and nothing is built or scored.

### Naming: stereoisomers of a substituted bridged bicycle no longer share one name
- The names of 3-methylbicyclo[2.2.2]octan-2-ol's four stereoisomers were all flat, because OPSIN cannot take the descriptors of a bicyclo[2.2.2]octane's bridgeheads and the validator then dropped every bridged descriptor with them. Only the descriptors OPSIN rejects are dropped now, and a shorter name is kept only if OPSIN reads it back to exactly the input. On 39 generated bridged bicycles, molecules with distinct names for all isomers went from 27 to 35 and names that did not say which isomer they were from 31 to 12; no name is wrong. Isomers that differ only in a pseudoasymmetric r/s centre, or at a substituted bridgehead, still share a name because OPSIN cannot read them.

### Thiyl probe, its calibration, a halogen reference set and a draft restart-v3 preregistration (benchmarks only; no calculator changed)
- `benchmarks/thiyl_probe/` shows that the imaginary modes on the methyl- and ethyl-thiyl radicals are spurious (the analytic M06-2X Hessian is wrong there and a numerical Hessian is clean; the cause inside ORCA is not isolated, only associated with a very soft orbital-rotation direction) and that a radical which passes can still carry a quiet analytic error of about 0.3 kcal/mol, so "an imaginary mode appeared" cannot be the rule for when to compute numerical frequencies. `calibrate.py` measures how the smallest stability eigenvalue relates to that shift on radicals the two earlier benchmarks had already computed (nothing in it is held out).
- `benchmarks/bde_heldout/candidates_halogen.json` holds six chlorine- and fluorine-containing C-H bonds from the saved ATcT table, chosen from the table's names alone; `tests/test_bde_heldout_halogen.py` recomputes every one.
- The probe also shows the integration grid is not the cause: a finer grid keeps the imaginary mode, and a coarser one removes its sign but leaves the frequencies wrong. The draft lists four literature bromine C-H bond energies (Seetula 2003, Seetula and Eskola 2008) as an open decision, D5; none is adopted.
- `benchmarks/restart_v3/PREREGISTRATION.md` is a DRAFT, not frozen: nothing in it has been run. It waits on five decisions (D1 to D5).

### Naming: spiro joints to bridged partners, and a heteroatom as the spiro atom
- Round 88 tried a new population shape, a ring spiro-joined to a bridged partner (adamantane, norbornane, tropane, norcarane, noradamantane and others), and found four defects: a spiro joint to norcarane or bicyclo[3.2.0]heptane was a NAMING ERROR, a tricyclic partner's spiro locant named another molecule, two polycyclic partners were skipped (or lost to an unreadable `octacyclo[...]` descriptor), a silicon, N+ or P+ spiro atom with a polycyclic partner was a NAMING ERROR (161 of 200), and the E/Z of an ethylidene on a spiro name's primed ring was dropped (both isomers had one name). Of 400 plain molecules 295 read back through OPSIN before and all 400 after; 1,800 more over three seeds and 1,100 hetero-spiro-atom molecules also read back, and no name took over 1.2 s.

### Light, Dark and Follow-the-system colour schemes
- There is now a real colour-scheme setting. **Settings ▸ Appearance** and **View ▸ Theme** are the same setting (a stored 0 follow the system, 1 light, 2 dark): change it in one and the other follows. It applies at once, with no restart. Until now the program had no setting at all and was dark only when Windows was, which is why it could not be turned on or off.
- Follow the system is the default and keeps following Windows while it is chosen; Light and Dark hold whatever Windows is set to, including the window's title bar. Choosing Follow the system gives the choice back to Windows rather than copying its present value.
- Every colour that was written for a light window now reads in a dark one: muted notes, status chips, the structure checker's severities, spectra, charts, the Lewis shell diagram and the rail's icons, kept through `src/openchem/ui/theme.py` and rewritten when the look changes. A test fails when a stylesheet is set around it.
- A widget with its own stylesheet kept the colours it was built with after a live switch (collapsible-section headers stayed black and the rail's buttons stayed pale); they are now refreshed on every change.
- The 3D viewer and the macromolecule viewer's canvas follow the scheme. In the 2D editor the four toolbars go dark and the drawing area stays white and untouched, so atom colours, bonds and selection are exactly what they were (measured: the drawing region is pixel-identical in light and dark). The macromolecule viewer's side panels and the editor's dialogs keep their light styling.
- The minimum PySide6 is now 6.8, where Qt's colour-scheme setting begins; the locked version (6.11.1) is unchanged.

### Naming: the curated ring table's numbering exceptions are checked against the Blue Book and its label pairs against OPSIN
- Round 87 closed the two checks round 86 left open, with no engine change. The 17 numbering conventions of the curated ring table were read against the IUPAC 2013 recommendations (anthracene, acridine, xanthene and thioxanthene, morphinan, adamantane and the bridge-atom rule are confirmed, each with its page in the test; perylene is the declared deviation; corrin and two large systems are not printed in the book). A new `tools/naming_ring_table_vs_opsin.py` has OPSIN read `i,j-dichloro-<ring name>` for every pair of labelled positions of 303 neutral entries (8,585 pairs) and compares the skeleton with the table's: no disagreement, and no swapped symmetric pair of the kind rounds 82 and 85 found.

### Phase B: an evidence hunt on PETN and the nitrate esters (benchmark records, nothing scored)
- `benchmarks/energetics_props/PETN_EVIDENCE.md` and `PETN_EVIDENCE.json` (137 rows) inventory what exists for PETN and its family against the preregistration's R1 and R2 conditions, with seven primary papers read on the page: PETN has no measured gas-phase enthalpy (derived -388 kJ/mol, W1-F12 -395.5), pentaerythritol is the one four-arm compound with measured data and does not meet R1 as drafted, the R1 pattern is also matched by a hydrocarbon, four printed enthalpies are one Cheetah input table and one of them (-371) is contradicted by 171 kJ/mol. A COD pass outside the census window (`cod_nitrate_ester_pass.py`, `cod_nitrate_extra.json`) finds 73 nitrate-ester entries, 41 of them the census could not see. The fit tables of the held papers were mined (they repeat NIST, so NIST holds at least 26 nitrate esters, the closest measured neighbours of PETN being solid-phase only; Cawkwell 2021 adds gas-phase nitroglycerin). Klapoetke's 4th edition, Viswanath, Akhavan's nitroglycerin table and Boddu were read too and add no independent value. Chavez 2008 and Barone 1990 were read, and the nitramine stratum (R2) was counted: 14 nitramines in NIST (12 solid, 2 verified by the preregistration's agreement rule, 8 eligible for a holdout) and about 17 more names in Klapoetke's Encyclopedia, against about 150 verified entities needed; Keshavarz and Sadeghi's experimental column is the NIST WebBook. The eleven primaries behind NIST's nitramine rows were read: five of the eight eligible solid nitramines now rest on a primary page, and NIST's rows turn out to be re-evaluations that differ from the papers' printed figures by up to 15 kJ/mol. A 2009 recommended set (Miroshnichenko et al.) adds six measured solid nitramines and shows methyldinitramine is a liquid, so about 10 of about 13 eligible solid nitramines are now verified, still far short of the 150 R2 needs. Pedley 1986 confirms, on readable pages, the Medard-Thomas digits for pentaerythritol, EDNA, DINA, nitroguanidine, trimethylolpropane trinitrate and dipentaerythritol hexanitrate (same lineage, so no independent root). Stegeman's 1945 OSRD report (found on archive.org) is a primary for nitroguanidine, HMX, DINA and tetryl; its HMX value is an outlier. Cox and Pilcher (1970) was read from its scanned data tables: it prints the Medard-Thomas digits with decodable reference codes, shows that its nitroguanidine value is a National Bureau of Standards measurement (McEwan and Rigg 1951, [DOI in the maintainer's library]), and gives PETN a derived gas-phase enthalpy of -387.0 kJ/mol. Its N6 block holds dipentaerythritol hexanitrate (-979.5 kJ/mol, Medard and Thomas 1956); McEwan and Rigg's 1951 paper only quotes the NBS nitroguanidine value (Prosen and Gilmont, OSRD 1590, 1943); the Bradley-Cleasby file fetched is Part I (oxamide), the pentaerythritol paper is Bradley and Cotson (Part II), now read: its 143.9 kJ/mol, Nitta's 131.4 and Barone's 161.0 are second-law slopes over different temperature ranges that rise with temperature. Edwards 1953 and Cundall 1978 (the sublimation primaries for PETN and, new here, RDX, HMX, tetryl and nitroguanidine) were read. Values are quoted as facts with locators. No number of the preregistration changed and no method was scored. The 2023 Rzhevskiy paper and its Supporting Information (row G42) give a computed -402 kJ/mol for nitroisobutylglycerol trinitrate, 176 kJ/mol from the -226 that NIST prints from Medard and Thomas 1949; unresolved. Muravyev 2021 and its SI (rows G43-G51) add a measured-sublimation plus W1-F12 solid enthalpy for ten nitramines and nitramides (seven within 10 kJ/mol of the nearest experimental value, three not), DSC melting and fusion data, the SI's calculated-against-'experiment' gas-phase comparison with two internal inconsistencies, the paper's own accuracy statements (up to 25 kJ/mol) and the sublimation rule behind the Rzhevskiy numbers; the nitramine stratum stays far below R2's size. Meyer's 2016 *Explosives* (rows G52-G54) prints nitroisobutylglycerol trinitrate (-228.2 kJ/mol) and nitrourea (-282.5), agreeing with NIST but being a compilation of the same Medard-era data, and disagrees with it on DINA, metriol trinitrate and mannitol hexanitrate by 25 to 33 kJ/mol. The whole book is mined (rows G55-G57; the parsed corpus stays in private notes): 214 entries, 13 nitramines and 21 nitrate esters with a printed enthalpy, all unlabelled. The Army Encyclopedia (rows G58-G60) holds nitrourea (-281.2 kJ/mol) and an early combustion value (unstated source) for nitroisobutylglycerol trinitrate that, read as kcal/kg, gives about -403 kJ/mol (-375 bias-scaled), supporting the computed -402 and contradicting the -226 of NIST and Meyer; the Memorial de l'artillerie francaise index (G61) confirms Medard's tables as vol. 28 no. 2 p. 415. Vol. 2 of the Encyclopedia (rows G62-G64) prints Medard and Thomas's own combustion value for nitroisobutylglycerol trinitrate, which converts to -226.8 kJ/mol and shows NIST's -226 is correctly derived; the disagreement with the computed -402 is between two combustion measurements 8% apart, and the citation is corrected to Mem. Poudres 31 (1949) 196. Two lessons from the sweep are written up in docs/LESSONS.md: that four books agreeing to the last digit were one 1949 measurement, and that the DOI guard in tests/test_sources_are_current.py sweeps every tracked file and so can fail on a pure data edit.

### Naming: the curated ring table's labels are checked against the ring's bonds
- Round 86 added a structural check, with no OPSIN, that the consecutive locants of every curated ring entry (3,104 pairs over 371 entries) are bonded atoms or joined through one atom. It found one mislabel, the tetracenetrione's C1 and C3 carbonyls swapped against C12a (D-380; no name changes, since the two are symmetric), and 17 pairs that are the book's own numbering, now listed in a test that fails for any other pair. Rounds 83 to 85 found the generated populations nearly spent; the last two real finds were table labels, which this guards.

### Naming: a substituent on a spiro joint to a methano-bridged azepinoquinoxaline takes the right locant
- Round 85 scanned three-ring chains (400, clean) and spiro joints with one or two substituents (500: 489 read back, 11 did not). Eight of the eleven had one partner, the curated `7,8,9,10-tetrahydro-6H-6,10-methanoazepino[4,5-g]quinoxaline`, which labelled 11 of its 16 atoms and had its two nitrogens swapped, so a substituent on an unlabelled atom got the generic number (`...-16-carboxamide`) that OPSIN cannot read (D-379). All its atoms are labelled now (`...-2'-carboxamide`), the molecule that used to hang the namer in round 84 reads back, and 498 of 500 do. An audit of the other curated entries (475 single-chlorine variants) found no second case.

### Research: a first count of the Crystallography Open Database for the energetic-materials crystal-density benchmark

- `benchmarks/energetics_props/cod_census_headers.json` (from `inventory_scripts/cod_index.py` and `cod_census_headers.py`) counts, from header fields alone, how many of the 521,901 entries in the February 2025 COD snapshot could be crystal-density labels under the Phase B rules: organic, a diffraction density, a measurement temperature in 273-303 K, no stated pressure. About 72,000 organic entries qualify, and 1,921 pass a nitrogen-rich composition screen, against the 235 verified crystal densities the held books can supply at most.
- These are entries, not compounds, and the screen is a formula cut, not a structure test; the counts say so, and say that COD overlaps the Cambridge Structural Database, so CSD-trained density methods stay unevaluable on COD labels. Nothing is scored and no preregistration number changes. The COD archive and its index live outside the repository.
- A second pass (`cod_structure_pass.py`, `cod_census_structures.py`, counts in `cod_census_structures.json`) reads the connectivity of the 55,674 nitrogen-containing candidates straight from the archive and finds the section 5 groups with bond-order-agnostic patterns, because Open Babel's bond orders were measured unusable on this data. About 5,600 entries (about 4,000 single-component, from at least 3,000 distinct formulas) carry a nitrate ester, nitramine, C-nitro or azide group; a ring with two nitrogens is counted separately and not treated as explosophoric.

### Energetic materials (Phase B): a draft preregistration and an evidence inventory, nothing built or scored
- `benchmarks/energetics_props/PREREGISTRATION.md` (DRAFT, unmerged for the owner's decisions) sets out how crystal density, condensed-phase enthalpy of formation, melting point and decomposition are to be validated on known energetic compounds, in Phase A's discipline: separate targets with their reference states, a `value_kind` field (a calculated value is never a reference label), a leakage status per candidate method (most published ones are `unknown` because their papers do not list their fit populations), label-error detection fixed before scoring (within-row plausibility, cross-source agreement with lineage, review that never sees a prediction), compounds the earlier survey already examined forced out of the holdout, one holdout look per property, and a minimum n derived rather than copied (60 paired verified holdout entities, so about 300 verified entities). Kamlet-Jacobs stays `NEEDS_INPUT`; the PETN reversal conditions are given a rule. Fourteen owner decisions, each with a recommendation, are listed at the end.
- `benchmarks/energetics_props/INVENTORY.md` (generated from `inventory.json` by `inventory_report.py`, which refuses a count without a locator) counts, per held source and property, the entries that print a numeric value, with page or table locators, hand-check error rates and the printed errors found while counting; LMU dissertations are recorded as NOT in the library.
- `benchmarks/energetics_props/epb_families.py` fixes the structural families before any score; Phase A's "organic" rule is not inherited because it would have dropped NTO, nitroguanidine and the aminotetrazoles. `tests/test_energetics_props_families.py` holds them on public structures (three mutations caught after the cage definition was fixed).

### X-H bond dissociation enthalpy is LIMITED and shown by default
- **Promoted from EXPERIMENTAL and hidden to LIMITED and shown**, the same move the proton affinity made (#445): it was held back for one reason, that this implementation had not been driven through the application on real ORCA with the benchmark's numbers read back from the stored result. The recorded run of 2026-10-23 was made before the scope-warning change reached it, and its first attempt had failed for a cause nobody found, so it was driven twice more on master `c86f3e0a` with a clean tree: both VERDICT PASS, 6 of 6, and the stored values agree to the last digit with each other and with the record (methanol C-H 397.76 and O-H 429.8 kJ/mol, hydrogen peroxide O-H 355.62, methanethiol's S-H with no value for the same stated reason).
- **LIMITED and not STABLE**, and the reasons are on the calculator: the measured scope is neutral closed-shell molecules of at most nine heavy atoms of H, C, N, O and S (beyond that it still computes, after a warning, as an estimate); the calculation runs about 1.4 kcal/mol low and 3.3 low for an O-H next to O or N; an S-H gets no value because its thiyl radical keeps an imaginary vibration; and one held-out arm is not the stratified independent result STABLE asks for.
- **The unexplained first failure is not explained**: two clean runs do not show its cause is gone, and `docs/BDE_DESIGN.md` says so. A long run is best left with the machine otherwise quiet. The execution policy is unchanged: a model may not start it without a person's approval.

### Research: the family-grouped generalisation report for the melting- and boiling-point benchmark

- `benchmarks/mp_bp/FAMILY_REPORT.md` (from `mpbp_family.py`) asks what the hash-split headline cannot: does Candidate C, fitted on some families, predict a family it never saw? Leaving each of the 16 families out in turn, its pooled error is 25.0 K for boiling point and 42.2 K for melting point, against 20.8 K and 38.6 K on the headline holdout. It is a different claim, descriptive, with no preregistered threshold and no verdict (Amendment 3 fixes it before the numbers existed).
- The headline scorer, its results and the spent holdout are untouched. Nothing user-facing changes.

### Synthesis planner benchmark: protocol 3 addendum for two late papers
- Two papers that arrived after protocol 3 was frozen (Kral's article and Singh's SI, which the frozen run had to drop for missing text) were read with the same rules and searched once: 0 of 2 recovered in the first 10, which protocol 2's depth rates predict (0.43 expected). A third (Ma) was excluded because its lead route needs about 8 reactions. The addendum is reported beside the frozen result (LOWER, 13 of 51), which it does not revise, and `tests/test_synthesis_protocol3_addendum.py` holds the two sets apart. Benchmark records and notes only; nothing in `src/` changed.

### Research: result of the melting- and boiling-point benchmark: no method passed

- The preregistered holdout was scored once (`benchmarks/mp_bp/RESULT.md`, `results/`). Candidate C, Joback's 41 groups refit on development rows, FAILED both gates on the point-error ceiling alone: 20.8 K for boiling point against 19.35 K, and 38.6 K for melting point against 33.9 K; it beat the family-mean baseline by 66% and 43% with intervals clear of the thresholds. Joback and Marrero-Gani cannot make an independent claim because neither paper lists its fit population, so they are NOT EVALUABLE; Marrero-Gani's melting-point error (36.4 K against a 37.35 K ceiling) would have met every numeric criterion, and that is reported as exploratory.
- Joback's freezing point as a melting-point proxy runs 38 K high on average and is never gate-eligible. No calculator is added or promoted; nothing user-facing changes.
- The scorer (`mpbp_score.py`) keeps the holdout to one look in code, and `mpbp_result.py` writes the result document from the committed reports.

### Marrero-Gani first-order fragmenter: structure to Table 6 group counts, all 182 groups
- `benchmarks/thermophysical/marrero2001_groups.py` turns a SMILES into the first-order group counts of Marrero and Gani (2001), by the paper's own rules (a full and disjoint splitting, the heavier group wins, aC-R groups first) and refuses what Table 6 cannot describe, naming the atoms no group claimed, or a tie it cannot rank (benzanilide), instead of returning a partial sum. "Aromatic" is the paper's meaning, not RDKit's (dicoumarol's pyranone, furan and imidazole are ring groups). Results are keyed by group id because the paper prints `aC-NCO` for two groups. `marrero2001_table.py` and `energetics_groups.py` are unchanged.
- `tests/test_marrero2001_groups.py` (606 tests) holds it to the paper: every group's sample compound gives the printed occurrence count, Appendix B's six examples give the printed groups, sums and Tb/Tm, the paper's own rule examples come out as printed, counts do not change with the SMILES spelling, and the ten-group counter agrees wherever it applies. Eleven mutations of the fragmenter (a weakened SMARTS, a changed priority or tier, an order-dependent search) are each caught. Found on the way: `energetics_groups.py` labels a ring N-H `N (cyclic)` where the paper has `NH (cyclic)` (not changed here; no molecule of its corpus has one).

### Research: the melting- and boiling-point corpus, built from two handbooks and not yet scored

- `benchmarks/mp_bp/` reads Lange's Handbook (15th ed., Table 1.15) and the CRC Handbook (97th ed., organic constants) from the local PDF library by where each value sits on the page, not by reading order, recovers the minus signs the text layer drops by drawing each symbol, and gives every melting- or boiling-point cell exactly one disposition: accepted, evidence only (decomposition or sublimation), reduced pressure, unreadable, or one of five identity outcomes. Names resolve through OPSIN and must match the printed formula and weight.
- Comparing the two books found real faults in the books themselves (a melting point printed as -100.7 for a compound that melts at +100.7, a value repeated from the row above, a whole row shifted one column); a within-row check and a malformed-number check refuse some, and each entity is marked as agreeing or disagreeing between the books for a secondary analysis.
- Committed: the parser's tests, the 60/20/20 split manifest (keys and partitions, no values), an aggregate summary and a quality report generated from it. The handbook tables and the corpus stay outside the repository. No method has been scored and nothing user-facing changes.

### Research: a draft preregistration for a melting- and boiling-point benchmark, and the validation-row schema it needs

- `tools/validation_rows.py` now keeps what a source observed (melting, boiling, sublimation, decomposition, ...) apart from what a method predicts, with an explicit scoring decision for every pair; a normal-boiling-point admission that checks the pressure; a record with no value for "there was no clean event"; ranges scored as intervals; a deterministic 60/20/20 split on the molecule's skeleton; and unknown leakage as a status that can never clear a held-out claim.
- `benchmarks/mp_bp/PREREGISTRATION.md` is the draft design. No corpus has been built and no method scored. It records that neither Joback's nor Marrero-Gani's fit population is listed in its paper, so neither could pass an independent-holdout gate on handbook data; at the owner's decision it adds a third candidate, Joback's groups refit on the development partition only, whose fit population is known by construction.
- No calculator changes; the one existing test that used `boiling` as an invalid event now uses `freezing`.

### A drawing with no single parent is computed on its largest component, labelled, instead of refused
- **Sixteen compound-property calculators** (pKa, logD, polar surface area, ADMET, the CNS and BBB scores, charges and microspecies at a pH ...) and the always-on descriptors used to refuse sodium acetate, potassium benzoate, calcium acetate, magnesium succinate, trisodium citrate and choline salicylate, because ChEMBL's parent rule keeps every component of those (all listed salts, or none). They now compute on the component with the most heavy atoms, re-neutralised as ChEMBL's own parent is (sodium acetate gives acetic acid's numbers, checked equal to the neutral control). Computed on the ion as drawn the numbers were wrong (the citrate trianion's Crippen logP is -5.25, citric acid's -1.25), which is why it is neutralised.
- **The result says so**: its first limitation, its `caveat` (read by the assistant and the Atom Inspector) and its record (`component_choice`, `components_left_out`) name the drawn ion, the neutral form computed and what was left out, and add "close in size, so this is a guess" when the runner-up has at least half the heavy atoms (choline salicylate: 7 and 10). The formula and weight still describe the whole drawing.
- **Still refused**, because there is no one species to hand over: components of one size that are different species (NaCl, calcium chloride, naphthalene beside quinoline), and ChEMBL's metal exclusion (ferrocene drawn as ions: the ligand ions' numbers would describe a different compound). Solubility, Joback and Hansen still refuse any second component.
- Not built: naming the component in the window, so the guess can be corrected without redrawing. Recorded in `docs/ROADMAP.md`.

### Naming: spiro joints of lactam rings are named, and a polycycle with dozens of bridges no longer hangs the namer
- Round 84 scanned 600 spiro joints of two curated rings: 566 read back, 30 were a naming error. The finds: a spiro joint on a bridged, benzo-fused polycycle made the von Baeyer numbering search try billions of bridge orderings and the call never returned (D-376; a system with more than 50,000 orderings now has no von Baeyer numbering); and a spiro ring ketone on a pyridone-type, bridgehead-nitrogen or sulfur component was a naming error because the partner could not be rebuilt without its `=O` (D-377, D-378: `spiro[5,6,7,8-tetrahydroquinoline-6,1'-cyclopropane]-4(1H)-one`, `spiro[6,7,8,9-tetrahydro-4H-pyrido[1,2-a]pyrimidine-8,1'-cyclohexane]-4-one`). After the fixes 593 of 600 read back; the rest are listed as open.

### Synthesis planner wording: protocol 3's figure first, the patent figure beside it
- The sentence under every plan (`chem/aizynth_planner.BENCHMARK_FINDING`) now leads with protocol 3 (`benchmarks/synthesis/RESULT_3.md`, 51 routes from journal papers published after the models' training data): the paper's route was among the first 10 shown for 13 of 51 = 25.5% (95% interval 15.5% to 38.9%), by depth 5 of 15, 6 of 10, 2 of 14 and 0 of 12 at 1 to 4 steps, lower than the planner's depth-matched rate on patent routes (preregistered reading LOWER, p = 0.0073). Protocol 2's 41.7% stays, labelled as the figure for 300 patent targets the models probably trained on and "not a figure for a molecule the model has not seen", and is never quoted alone.
- The sentence also says that a route that differs from the paper's is the normal outcome and not a fault, that a missing paper route is not evidence a plan is wrong (a route from the paper's own starting materials was among the first 10 for 17 of 51 targets), and that feasibility and long or hard routes were not measured. The User Guide's Synthesis section and the Scientific Limitations "Synthesis route planning" section say the same.
- `tests/test_synthesis_planner.py` now holds every figure in the sentence to the matching row of `RESULT_3.md` or `RESULT_2.md`. Wording only: no search, ranking or parsing behaviour changed.

### Naming: a purine ketone with no ring N-H takes the oxo carbon's indicated hydrogen
- Round 83 ran four new populations (curated rings joined by 12 functional linkers, richer substituents on every curated ring, charged rings, and 6,000 more ring pairs; about 11,000 molecules) and found them clean apart from OPSIN's beta-lactam and morphinan stereo defaults and one case round 81 recorded. That case is fixed (D-375): a hypoxanthine drawn with no ring N-H was named `methyl 6-oxo-9H-purine-8-carboxylate`, with a hydrogen on N9 the drawing does not have; it is now `methyl 6-oxo-6H-purine-8-carboxylate`, and `6-oxo-6H-purin-8-yl` as a substituent (a thione the same: `6-thioxo-6H-`).

### Oxygen balance: phosphorus, molybdenum, tungsten and iodine

- The Oxygen Balance calculator now also computes structures containing phosphorus (burned to
  P₂O₅), molybdenum (MoO₃) and tungsten (WO₃), on the CO₂ basis. The products are the ones
  Conkling & Mocella's *Chemistry of Pyrotechnics* states: phosphorus in its Table 3.5 (and in
  Shimizu's *Fireworks*), molybdenum in the worked answer to its Exercise 4, tungsten in its
  Table 3.4. The tests reproduce that book's "grams of fuel per gram of oxygen" column for eleven
  elements, its molybdenum delay composition, and phosphoric acid balancing at zero.
- A phosphorus, molybdenum or tungsten halide is refused: no source says how many halogens such
  a compound holds.
- Iron and copper are now computed, at the oxide of the charge they are drawn with: Fe(II) to
  FeO, Fe(III) to Fe₂O₃, Cu(I) to Cu₂O, Cu(II) to CuO. No source states this as a rule; it is
  what every printed value follows (Meyer's ferrocene −223.6% and iron acetylacetonate, to the
  digit; Conkling's two copper oxides). An atom drawn with another charge, or none, is refused
  by name, and the other oxide's figure is printed beside the answer.
- Persson, Holmberg & Lee's closed form (Eq. 4.43) is now held against the calculator term for
  term, an independent statement of the oxide and halogen conventions (boron to B₂O₃, chlorine
  and fluorine sparing half an oxygen each).
- Cerium is now computed, to CeO₂: a Klapötke-group thesis states it and prints ceric ammonium
  nitrate at +35.02%, which reproduces.
- Bromine is now computed, to HBr (or the metal's bromide), as chlorine is. It took a long search:
  an NBS report (Tsang & Domalski 1974) states the HBr product in its formula and prints propargyl
  bromide at −94.1%, Lease et al. (2023) print three brominated PETN derivatives that agree
  to 0.3, and Wang et al. (2024) print two bromo-trinitroanisoles that agree to the digit. A metal bromide is not printed by either, so it follows the chlorides and the result
  says so. Bromine beyond what hydrogen and metals can take is refused.
- Still refused, by name: every other element. Jain's
  1987 paper, where the method comes from, covers C, H, O, N and Cl only.
- Iodine is now computed too, left as I₂ (it takes no hydrogen, unlike chlorine), following He,
  Hooper & Shreeve's formula; seven of their printed balances reproduce with iodine untouched.
- Where Klapötke's *Energetic Materials Encyclopedia* leaves chlorine as Cl₂ (guanidinium and
  hydrazinium perchlorates, trinitrochlorobenzene) and Meyer, Conkling and Jain count HCl, the
  result now prints the Cl₂ figure beside the HCl one whenever a hydrogen took a chlorine.

### The proton affinity and X-H BDE rows say "With limits" for a structure outside what was measured
- Both calculators now compute a structure the benchmark did not measure (larger, other elements, a metal) after a warning instead of refusing it. Their structure-coverage hooks (`chem/coverage_hooks.py`) read the same `scope_warnings`, so the row's `△` appears and its tooltip quotes the warning, instead of the `○` it showed while that was a refusal. `check_scope` remains the refusal (several components, a radical, a charged structure, no protonation site, an element the basis set lacks).

### The Hansen row says "With limits" for a structure it now computes outside its stated domain
- Hansen no longer refuses fewer than three carbons: it computes and labels the result as outside the paper's stated domain. The structure-coverage hook (`chem/coverage_hooks.py`) reads that same label off `fragment`, so the row reads `△ With limits` and its tooltip quotes the sentence the numbers will carry, instead of the `Not applicable` it showed while that was a refusal.

### Oxygen balance beyond C/H/N/O

- The Oxygen Balance calculator now computes structures containing sulfur, chlorine,
  fluorine, boron, silicon and sixteen metals (Al, Li, Na, K, Mg, Ca, Sr, Ba, Ti, Zr, Cr, Co,
  Zn, Pb, Hg, Ag) on the CO₂ basis, with each element burned to the product a source states or
  prints: Meyer, Köhler & Homburg's *Explosives* (7th ed.) and Conkling & Mocella's *Chemistry
  of Pyrotechnics* (3rd ed., Table 2.5), with boron's B2O3 also stated by US patent 6,599,380.
  Sulfur to SO₂; chlorine and fluorine to HCl/HF or the metal's halide (the number is the same
  either way); each metal to its oxide, mercury and silver left as the metal as Meyer does.
  35 of Meyer's printed balances are tests, as are Conkling's printed net valences and worked
  mixtures, Klapötke's two borate esters, the patent's boron igniter and three rows of
  Akhavan's *The Chemistry of Explosives*. Every assumed product is named in the result.
- Mercury is the one product the two books disagree on (Meyer leaves the metal, Akhavan
  burns it to HgO). The result follows Meyer and gives the HgO figure beside it.
- Still refused, by name: bromine, iodine, phosphorus, copper, iron (the sources give
  different products for it), every other element, and more halogen than the structure's
  hydrogen and metals can take (carbon tetrachloride, Teflon). The CO basis is still reported for
  C/H/N/O only, and C/H/N/O results are unchanged.
- Kamlet–Jacobs detonation stays C/H/N/O only: all four Kamlet papers and Meyer's entry
  state it for C-H-N-O explosives.

### Properties says, before you run anything, whether each calculator takes the structure on screen
- Before a run, a calculator's status chip now reads `Can run` (the structure is inside what the method covers), `△ With limits` (it will run, and the tooltip names the limit) or `○ Not applicable` (it will refuse, and the tooltip says why); a calculator that has nothing to say still reads `Not run`. The answer comes from the very function the calculator refuses with, so a calculator changed to refuse less makes its row say so with no second edit, and it follows the drawing as it is edited (`domain/structure_coverage.py`, `chem/coverage_hooks.py`, `docs/STRUCTURE_COVERAGE_DESIGN.md`).
- Every calculator with a component scope (a salt given to a pure-substance method, a structure with no carbon given to an organic one, a metal complex given to a parent-compound one) now says "Not applicable" for it, from the same `components.select` call a run makes. Hooks were added for Griffin HLB, oxygen balance, Joback, Hansen, HOMA and Bird, proton affinity and X-H bond dissociation enthalpy; HOMA and Bird stay silent until the molecule has a 3D structure.
- The rows that open another panel (proton affinity, bond dissociation) have no chip, so they carry a `✓`, `△` or `○` before their name and the same sentence in their tooltip.
- New setting, Settings > Recalculation > "Say whether each calculator takes the structure, before I run it" (on by default; off skips the check entirely). Measured over the 29-molecule census panel plus three: the whole pass for every calculator that has a hook or a scope takes a few milliseconds and runs once per settled structure, never while dragging.

### Synthesis benchmark: the two protocols' stock checked, and a stray character fixed in the protocol 2 record
- `benchmarks/synthesis/stock_identity.py` (a diagnostic of saved records, deciding nothing) asks whether protocol 2 searched with the stock protocol 1 searched with, from what each search recorded, because protocol 1's key file was never kept: of the 1,634 leaves both protocols recorded, 1,634 got the same `in_stock` flag, and running `make_stock.py` again reproduces protocol 2's key file byte for byte. Only the literal checksum of protocol 1's own key file stays unknown. The result is a dated section of `benchmarks/synthesis/RESULT_2.md`, output in `artifacts_protocol2/stock_identity.txt`.
- `RESULT_2.md` carried a carriage return where a backslash and an `r` belonged in the path of the records backup, which most terminals draw as a missing letter; fixed, the second copy of the records added, and `tests/test_docs_are_current.py` now fails on a lone carriage return in any tracked markdown file (checked against the defect put back).

### Hansen and solubility: outside the stated domain is labelled, not refused; and the refusals that still need work are on the roadmap
- **Hansen solubility parameters** for a molecule with fewer than three carbons (ethanol, acetonitrile, ethane; checked) are now computed when every atom is in the group table, and every number carries "outside the model's stated domain" (the paper states it for three or more carbons) in its row, the report's first limitation and the stored caveat. A structure with an atom in no group is still refused: there is no number to label.
- **Solubility of an ampholyte** (glycine, a zwitterion) now shows the model's intrinsic estimate, with a first row saying the pH profile, the value at a chosen pH and the BCS screen are not computed and why (Henderson-Hasselbalch puts a zwitterion's minimum in the wrong place, so those would describe a different compound). Before, the whole result was refused.
- `docs/ROADMAP.md` ("What is left") records the refusals that stay because the calculation cannot be done yet, in order of the work each needs: oxygen balance (and Kamlet-Jacobs) beyond C/H/N/O first, then several disconnected pieces with no single parent, elements missing from a parameter table, group-contribution coverage, an ampholyte's pH profile, and the benchmarks that would widen a limited scope; and the five that stay refused by definition.

### Proton affinity and bond dissociation: outside what was measured is a warning, not a refusal
- A molecule the benchmarks did not measure (more than ten heavy atoms for proton affinity, nine for bond dissociation, or an element such as a halogen, silicon or a metal, or a bond of an unmeasured kind such as P-H) is now **computed after a question** that names what was not measured, and the result says "outside what was measured ... an estimate, the measured error does not apply" in the panel, in the stored result's provenance (`within_measured_scope`, `outside_measured_scope`) and in its accuracy note. Before, it was refused, which made molecules above ten heavy atoms impossible to compute at all. Only what the protocol **cannot** compute is still refused: a charged or radical structure (the jobs are written as a neutral base and a +1 ion, or a neutral parent and a doublet radical), a mixture, a molecule with no protonation site or no X-H bond, or an element the def2 basis set lacks. Halogens and selenium are now candidate protonation sites (unmeasured, so with the warning), and any X-H bond can be chosen, an unmeasured kind marked in the bond-choice window.

### A small star beside each calculator says how far its result can be trusted
- Properties rows and the Results reader now carry a quiet star for a calculator with a declared support stage: a full star is Stable, a half star Limited, an empty star Experimental. It sits at the right edge of the row, follows the light or dark theme, and its tooltip says what the stage means and gives the calculator's own reason. In Results it appears beside "Showing" for a focused calculator and on each fact of "All results"; a focused result says it once, not on every row.
- A calculator nobody has classified (66 of 73 today, treated as Stable so nothing changed) gets no star: a star there would claim a validation that has not been made. Rows of a section that has a star keep the room for one so their buttons and chips stay in line; a section with none is unchanged. No calculator's stage or visibility changed.
- `domain/support_marker.py` holds the meaning (no Qt), `ui/widgets/stage_marker.py` draws it, `tests/test_support_marker.py` (21 tests) pins the mapping, the tooltip, the pixels of each fill, the palette, the placement and the real registry's workflow rows, and `benchmarks/visual/stage_markers.json` drives the real window in light and dark (new drive steps `color_scheme`, `stage_report`, `reader_filter`).

### Proton affinity and gas basicity: promoted from experimental to limited, and shown in the Properties launcher by default
- `orca.proton_affinity` was experimental and hidden for one reason: its preregistered benchmark passed (28 bases against NIST, mean absolute error 1.55 kcal/mol for PA and 1.53 for GB), but the implementation had not been driven through the application on real ORCA. It now has been, twice (2026-10-22 and 2026-10-23, the second on this commit's base): ammonia and methylamine reproduce the benchmark's PA and GB from the stored result, water has no value as the benchmark found, and chloromethane is refused. It is **limited** (the scope stays neutral closed-shell bases of at most ten heavy atoms of H, C, N, O, P and S), shown by default, and still needs a person's approval before a model can start it. The evidence is in `docs/PROTON_AFFINITY_DESIGN.md`.

### Remove the retired BASIC_INSTRUCTIONS.md
- Its text has lived in `CLAUDE.md` since the instruction-chain migration and nothing included it, so an edit there would have silently done nothing. The docs-currency list and the release-contents page no longer name it.

### X-H bond dissociation enthalpy: the calculator, the button and its bond choice, stage 3 of three (experimental, hidden by default)
- `orca.bond_dissociation_enthalpy` is registered (EXPERIMENTAL and hidden by default until a recorded driven run on real ORCA promotes it; execution policy: needs approval) with one fixed-choice parameter showing the benchmarked protocol. The Quantum Chemistry panel gains a **Bond dissociation...** button: a molecule the benchmarks did not measure is refused before anything is asked; otherwise a dialog lists the molecule's X-H bond classes (equivalent atoms count once) with every one ticked up to six, marks an O-H next to another oxygen or a nitrogen (measured to run 3.3 kcal/mol low) and an S-H (whose radical may have no value), states the measured error, and will not run with none or more than six ticked; a long run is confirmed with its job count. The result reads the weakest bond in kJ/mol, then every chosen bond in kJ/mol and kcal/mol or the reason it has none, and the measured error for the classes chosen; a stored run re-renders the same from the Runs history.
- A User Guide section, a reference explainer and the drive steps `bond_dissociation_run` (the real button and the real dialog, answered through its own widgets) and `bond_dissociation_report` (the stored output, the run, the panel's text), with `benchmarks/visual/bond_dissociation_run.json` for the run on real ORCA.

### Naming: polysubstituted rings are clean; ring assemblies find a benzodithiete, sibling rings and unreadable bi-components
- Round 82 added two populations: every curated ring with three or four mixed substituents (about 6,000 molecules; clean apart from OPSIN's beta-lactam stereo and the first find) and curated rings joined to one or two copies of themselves (about 3,100). The finds: the curated 1,2-benzodithiete numbered four of its ten atoms, so a substituted one was a naming error (D-371; the pin `5-fluoro-1,2-benzodithiete` is now the lowest locant, `4-fluoro`); two copies of a ring joined by a bond numbered the parent by the generic fallback when the hydrogen-pinned query matched only the other ring (`...-2H-benzotriazole-5-carboxylic acid` for a 4-acid, also two beta-carbolines and two benzoxazinediones; D-372); ring assemblies of tricyclic, hydro or von Baeyer components, and of xanthene, thioxanthene, phenothiazine or phenoxazine, were unreadable or another molecule and are now enclosed with their indicated hydrogen (`3,1'-bi(9H-xanthene)`, D-373); and an assembly bond at a fusion atom took locant 1 (`3a,3a'-bi(octahydropentalene)`, D-374).

### X-H bond dissociation enthalpy: the service sequence, stage 2 of three (no registered calculator or panel button yet)
- `QuantumChemistryService.request_bond_dissociation` runs the stage-1 protocol under the molecule's single job slot: the hydrogen atom first (its failure ends the run, since no bond can have a value without it), the parent's conformers, then a radical per chosen bond and conformer as a doublet, with the one `Calc_Hess` retry of a structure that kept an imaginary mode. A structure whose output cannot be read costs that structure; a cancellation or a crash ends the operation with no result. It publishes ONE result (`orca.bond_dissociation_enthalpy`, the weakest computed bond, stamped with the parent's charge and multiplicity) and records ONE run for the whole operation. A molecule outside the benchmarks' scope, or a choice of bonds that is not valid, is refused with its reason before any job starts.
- `tests/test_bond_dissociation_service.py` (13 tests) drives the real sequence with a real subprocess standing in for ORCA, printing real outputs of hydrogen cyanide (a new fixture is the parent; the stand-in reads each output from a file, because a real ORCA output is far past Windows' command-line limit).

### X-H bond dissociation enthalpy: the chemistry of the calculation, stage 1 of three (no service or panel yet)
- `openchem.chem.bond_dissociation` ports the protocol of `benchmarks/bde/` (and of the held-out arm of `benchmarks/restart_v2/`): scope, the X-H bond classes of a molecule (an O-H next to another oxygen or a nitrogen is flagged), the parent's conformers and a radical's starts made from them, the ORCA input and its output reader, the radical-skeleton check, the bond enthalpy `H(R.) + H(H.) - H(RH)` from the lowest structure of each species, a pure sequence of jobs (hydrogen atom first, one `Calc_Hess` retry) and the typed output `orca.bond_dissociation_enthalpy`. It states the measured error beside every number: 49 bonds, mean absolute error 1.48 kcal/mol, mean signed error -1.38 (the calculation runs low), and 3.3 for an O-H next to O or N.
- `tests/test_bond_dissociation_calculation.py` (39 tests) holds the library to both benchmarks' own records: the structures, the input, the parsed output, and the bond enthalpy of all 63 judged bonds equal the benchmarks' to the digit, the stated error is recomputed from the committed records, and five mutations of the library each fail a test. A new real ORCA output of hydrogen cyanide is a fixture.

### Instruction chain: BASIC_INSTRUCTIONS.md spliced into CLAUDE.md
- CLAUDE.md now includes only `@project-baseline.md`; the text of the old BASIC file replaces the one line that included it, so the same text loads in the same order. The BASIC file was deleted in a follow-up.
- `project-baseline.md` is refreshed from TokenSave Manager's current template and three shared lessons are delivered to `docs/gotchas/` (`release-hardening`, `changelog-fragments`, `installer-and-user-data`).

### Held-out BDE arm: the second reference column (Luo's handbook, Ruscic 2015), read after the result and reported only (benchmark records)
- `benchmarks/restart_v2/second_column.py` holds Luo's handbook values for the held-out bonds (read by page and by boldface, since the recommended datum is marked in bold) and Ruscic's 2015 tables for the first run's methane, ethane and methanol bonds. Luo gives one usable gas-phase number for 14 of the 27 deciding bonds; computed minus Luo has mean -1.21 (SE 0.45), the same sign as the ATcT result, but the handbook scatters about ATcT by 1.5 kcal/mol and cannot tell -1.25 from -1.53. Ruscic's version 1.122 agrees with the ATcT 1.228 references to within 0.24 kcal/mol. Neither changes the verdict or the bias test (`PREREGISTRATION.md` section 14).

### Displaced restart (protocol v2): both arms run — stress DO NOT ADOPT, held-out PASS, the first run's bias did not reproduce (benchmark records)
- Stress arm: the restart triggered on 2 of 14 new structures (ethanethiyl conformers) and rescued neither, so it is not adopted into the calculators' protocol; it repaired three of the four controls (H3O+, toluene, ethoxyl). Held-out arm (27 bonds against ATcT, unchanged judge): PASS, MAE 1.25, mean error -1.25, max 3.27 kcal/mol, 0 missing. The preregistered bias test: the first run's -1.53 is outside the held-out interval (-1.50, -1.01), so a correction is not supported; every deciding error is negative and the stated bias stays about 1.3 kcal/mol low. Records and reports are in `benchmarks/restart_v2/artifacts/`, the result in `PREREGISTRATION.md` section 13.

### Naming: scanning pairs of curated rings finds N-linked purines, added hydrogen on the wrong nitrogen and a bi-assembly
- Round 81 added a population: two curated rings joined directly or through CH2, O or NH (about 13,000 molecules in all), read back through OPSIN. The finds: a purine joined through a ring nitrogen kept the curated `9H` (`(9H-purin-7-yl)acetic acid`, another molecule); now `(7H-purin-7-yl)` (D-367). The added hydrogen of a ring ketone stayed on N3 beside a substituent on N1 (`1-methyl-5,6,7,8-tetrahydropteridin-4(3H)-one`, and `-4(3H)-on-1-yl`); it follows the substituted nitrogen (D-368). A ring assembly of an indicated-hydrogen fusion component ran the hydrogen into the `bi` (`3,1'-bi5H-dibenz[b,f]azepine`); it is now `3,1'-bi(5H-dibenz[b,f]azepine)` (D-369). Adenine joined through its amino nitrogen was named with the nucleoside form `adenin-9-yl`; it is `[(9H-purin-6-yl)amino]` (D-370).

### Displaced restart (protocol v2): the preregistration is frozen after an independent read of the runner (benchmark tooling; no job has run)
- A reviewer who had not written the runner read it against the text. Four defects were fixed before any job, each with a test: an ORCA that could not be started closed the structure's chain as a permanent missing cell (it now stays open and is redone); the held-out report gave a verdict with chains still open (now NOT EVALUABLE); the Hessian file's frame was assumed to be the geometry's (now checked, and measured on real ORCA: one common translation, modes are Cartesian displacements); a Hessian with no imaginary mode displaced along a rotation (now ends the restart). `benchmarks/restart_v2/PREREGISTRATION.md` section 12 records the freeze and what was not done before it (the second reference column, reported only).

### Naming: scanning every curated ring as a substituent finds ring ketones, cation esters and a fusion label
- Round 80 added a population: every substitutable ring atom of every curated ring joined to a more senior parent (acetic acid, acetamide, acetate, thioacetate, a methyl ketone, a secondary alcohol, acetonitrile; 1,952 molecules each), so the ring is named as a `-yl` prefix, read back through OPSIN. Clean apart from OPSIN's stereo defaults for the cephem, penam, carbapenem and morphinan rings. The finds: a ring ketone cited as a substituent put its indicated hydrogen before the oxo prefixes, `(2H-2,4-dioxo-1H-3,1-benzoxazin-6-yl)`, a name OPSIN cannot read (now `(2,4-dioxo-1,4-dihydro-2H-3,1-benzoxazin-6-yl)`, D-364); an ester of a ring O+, S+, Se+ or Te+ cation was refused (`chromen-2-yl acetate` named the neutral ring; 61 molecules), and a cation outranks an ester, so it is `2-(acetyloxy)chromenylium` and the pyrylium ester is `4-(acetyloxy)pyrylium` (D-365); and the curated octahydro-1H-pyrrolo[3,4-b]pyridine labelled its fusion carbon `3a` instead of `4a` (D-366).

### Displaced restart (protocol v2): the runner and its tests are written (benchmark tooling, still a draft preregistration; no arm has been run)
- `benchmarks/restart_v2/run_restart.py` and `restart_core.py` run the two arms of the draft: for each structure the first run's optimization and its `Calc_Hess` re-run, and for one still imaginary with its skeleton intact a Hessian job and two optimizations from the geometry displaced +0.15 and -0.15 Angstrom along the most imaginary mode (the two results are ordinary structures of the species; every chain ends in a closing record, so an interrupted structure is redone and a finished one is not). The stress set is 15 species by class (18 structures, four of them the first run's own failures as controls with no weight) with the preregistered adoption rule; the held-out arm is the 30 ATcT bonds judged by the first run's unchanged judge on the 27 deciding ones, with the three excluded reported and the preregistered bias test (does the first run's -1.53 reproduce) and a standard error beside every mean.
- `tests/test_restart_v2_runner.py` (37 tests) reads a real ORCA Hessian of planar H3O+, checks the displacement and the two rules, runs the chain against a stand-in that returns the benchmark's real output text, and was checked by three mutations. It also found a defect before any run: a Hessian job recorded under its structure's own id would have crashed the first run's selection. One structure was run through real ORCA 6.1.1 in a scratch folder (4 min 38 s): the planar H3O+ saddle at -601.55 cm-1, the mode read from the Hessian, and both displaced optimizations reaching the real minimum, 0.30 kcal/mol below the saddle.

### Bond dissociation: the held-out arm is drafted from the Active Thermochemical Tables (benchmark record; nothing is run, nothing in the application changes)
- Blanksby and Ellison's Table 1 has no in-scope X-H bond the first run did not use, so `benchmarks/bde_heldout/` builds the held-out set from ATcT 1.228 instead: 30 bonds chosen by a rule before any value was computed (20 C-H, 8 N-H and 2 O-H), 27 deciding and 3 excluded and documented (the radicals NCO, N3 and HCCO, linear pi radicals the first run's scope did not cover, with what would lift the exclusion), each reference with an uncertainty of at most 0.47 kcal/mol. The arithmetic was checked on the 22 first-run bonds both sources cover (ATcT minus Blanksby and Ellison -0.11 kcal/mol on average; one bond beyond three combined uncertainties, propene's allylic C-H). A post-hoc diagnostic, not a re-judging: the first run's mean error over the 17 bonds ATcT also gives is -1.27 against ATcT and -1.48 against Blanksby and Ellison, so the bias is not an artefact of the reference.
- `benchmarks/restart_v2/PREREGISTRATION.md` is rewritten (still a DRAFT: not frozen, no runner) into a restart stress set (11 species by class, counts and no verdict) and the held-out arm judged by the unchanged rule, with a preregistered test of whether the first run's -1.53 bias reproduces. Four sources are registered (`atct1228`, `ruscic2004`, `ruscic2015`, `luo2007`).

### Changelog fragments: a PR adds a file, not a section of CHANGELOG.md (`tools/changelog.py`, `changelog.d/`)
- Every PR used to insert its section at the top of `## [Unreleased]`, so whichever merged second conflicted, was rebased and waited for CI again. A PR now adds one uniquely named file under `changelog.d/` (`new`, `check` and `preview` are read-only or create-only); `build` folds them into `CHANGELOG.md` during release preparation and deletes them, writing the changelog completely before removing any fragment and touching no Git index.
- The release workflow now fails a tag that still has unfolded fragments, before the long build, and `tools/changelog.py` is in its pull-request path filter. `tests/test_changelog_fragments.py` includes a disposable-repository test that two same-slug fragment branches merge cleanly and two branches editing `[Unreleased]` do not. Existing `[Unreleased]` entries are left as they are. Nothing enforces that a PR adds a fragment; that is a convention.

### Proton affinity: a run with no value no longer breaks the Runs history, and the real window can be driven through it
- Driving the new **Proton affinity...** button in the real window on real ORCA found a defect the unit tests had not: the Quantum Chemistry panel's **Runs history** formatted every stored output as a number, so re-rendering a stored proton-affinity run whose structures were all dropped (water, as the benchmark found) raised `TypeError` on `None` the moment the next molecule was added. It now reads through the same line and site-table readers the live result uses, so a stored run shows its reason, its sites and the measured error as it did when it finished. New drive steps `proton_affinity_run` and `proton_affinity_report` (`benchmarks/visual/proton_affinity_run.json`): in the first real run the refusal of chloromethane was asserted, ammonia reproduced the benchmark's PA and GB to the last printed digit (844.5166 and 810.1305 kJ/mol), and water gave no value, as the benchmark found. A second, complete run on 2026-10-22 (master as of b41c2e93, real ORCA 6.1.1, about 9 minutes) passed all five assertions with no application error: the chloromethane refusal, ammonia (844.5166 and 810.1305 kJ/mol, the benchmark's own numbers to the last digit), water with no value, and methylamine (890.8002 and 856.3339 kJ/mol against the benchmark's 890.8003 and 856.3341, nitrogen site), each with the identity the panel captured stored beside the result.

### Naming: scans of the ring table find bridged parents, ring cations and a missing numbering
- Round 79 added a population: every substitutable ring atom of every curated ring given one substituent (OH, Cl, CO2H, NH2; 2,800 molecules) or two (944), and every aromatic curated ring turned into its ring ketone or diketone (770), named and read back through OPSIN. The substituent scans are clean apart from the stereo OPSIN adds to a cephem, a penam, a carbapenem or a morphinan; the finds: a ring alcohol on a bridged fusion parent was named with the bridge carbon as a hydro position, a name OPSIN cannot read (`2,3,4,5,6,11-hexahydro-1H-2,6-methano-3-benzazocin-1-ol`, D-361); an `oxo` prefix on a ring cation said nothing of the hydrogens the ketone needs, and `3-oxochromenylium` is read as another tautomer (D-362; twelve chromenylium-type cations); and the curated 3H-pyrrolo[2,3-d]pyrimidine had no atom locants, so its pyrrole nitrogen was `8` (D-363).

### Psi4: memory and threads settings
- **Settings > Quantum chemistry now has a Psi4 section: memory per job (GB) and threads.** Psi4 was given a fixed 2 GB and ORCA's core count; both are now yours to set. The defaults change nothing (2 GB, and Automatic threads, which follow ORCA's core count when set and the machine's otherwise), so a default Psi4 input is byte-for-byte what it was. A threads value of your own wins over ORCA's; a damaged stored value falls back to the default. Applies to the next Psi4 job. `app/settings.py` (`PSI4_MEMORY_GB`, `PSI4_THREADS`), `chem/psi4_engine.py`, `tests/test_psi4_settings.py` (5 mutations of the new code, all caught).

### Psi4: the panel no longer offers ORCA's workflows while Psi4 is chosen
- **With Psi4 in the Engine box, the buttons that start an ORCA job are disabled, with a tooltip that says why.** The tautomer distribution (and its NMR, and the Full ORCA conformers box), Proton affinity and the TMS and scaling calibrations always ran ORCA whatever the Engine box said, so a Psi4 user could start an ORCA job under a log tab named "Psi4 Log". They are switched off while Psi4 is chosen, come back as they were when ORCA is chosen again (a job finishing in between cannot re-enable them), and **Configure** now reads "Configure Psi4..." and opens the Psi4 tab. Nothing changes for ORCA alone. `ui/panels/quantum_chemistry_panel.py`, `tests/test_psi4_tool.py` (5 mutations of the new code, all caught).

### Psi4 vs ORCA: a preregistered test of the B3LYP residual (written, not yet run)
- `benchmarks/psi4_agreement/PLAN_FUNCTIONAL_LADDER.md` asks whether the steady +0.1 to +0.3 mEh DFT offset that no grid removes is common to every density functional or lives in one functional's coding: HF (control), PBE, BLYP, B3LYP and PBE0 on six molecules at def2-SVP, both engines, with the rule fixed before any job. Its runner (`run_functional_ladder.py`, which adds a `functional:` variant to `run_agreement.py` that swaps only a functional's name, never reached by an earlier plan) and 18 tests (mutations of the rule's boundaries and of the input swap are all caught) are committed; **no job has been run**, and nothing changes in the engine either way.

### Proton affinity calculation, stage 3: the calculator, the button and the help (experimental, hidden from the launcher)
- `orca.proton_affinity` is registered as a calculator (EXPERIMENTAL and hidden by default: the benchmark passed, but this implementation has not yet been driven through the application on real ORCA; execution policy: needs approval, as ORCA runs are), with no method parameters because the protocol is exactly the one that was benchmarked. The Quantum Chemistry panel gains a **Proton affinity...** button that refuses a base the benchmark did not measure before queueing anything, names the number of ORCA jobs before a long run, and shows PA and GB in kJ/mol with the site table, the structures not accepted and the measured error. A quantity with no value (a base whose structures were all dropped) now reads "no value" with its reason, where the panel's result line would have raised on formatting `None`. A tooltip, a User Guide section and a reference explainer (`docs/explainers/thermochemistry.md`) state what was measured and what is refused.

### Naming: hydro scans find wrong fusion-atom labels in the ring table
- Round 78 added a population: partly hydrogenated polycycles (1 to 4 ring double bonds saturated, an optional ring ketone, one or two CH replaced by N; 2,100 molecules), and a dihydro scan of every fully aromatic curated ring (505), named and read back through OPSIN. A hydro name cites the fusion atoms, so a fusion label the ring table gets wrong shows at once: the 4a/8a labels of the isochromenylium family and 1,5-naphthyridine, the 3a/7a of 2,1,3-benzoxadiazole and the 14a/7b of dibenz[a,h]anthracene were swapped (the last two named another molecule); the bridgehead nitrogens of imidazo[1,2-b]pyridazine and pyrazolo[1,5-a]pyridine were `3a` and `7a` instead of `4` and `8` (D-356 .. D-359). The constructor wrote the book's superscript for an interior atom (`2a1`), which OPSIN cannot read; it writes the CAS letter (`8b`), a declared deviation (D-355). `dihydroselenochromenylium` was read as a hydroseleno prefix on another molecule; a hydro prefix before a selenium or tellurium parent takes a hyphen (D-360). Hydro scan: 31 of 2,100 -> 0; ring table 22 of 505 -> 0.

### Proton affinity calculation, stage 2: the service that runs it (no panel or calculator entry yet)
- `QuantumChemistryService.request_proton_affinity` runs the benchmarked protocol on a base: every structure of the base and its conjugate acids as an ORCA `Opt Freq` with the preregistered keywords, one after another under the molecule's single job slot, with the one `Calc_Hess` re-run of a structure that keeps an imaginary mode, a structure whose output cannot be read costing only that structure, and Cancel ending the whole operation. One `QuantumChemistryResultReady` carries `orca.proton_affinity` and `orca.gas_basicity` (kJ/mol, each with its site table, the symmetry-number overrides, the structures dropped and why, and the benchmark's measured error and limits); a quantity with no accepted structure is a failed output naming the dropped structures, never a zero. One run (`calc_type = "proton_affinity"`) and one stored result per output are recorded. A base outside what the benchmark measured is refused with its reason before any job starts. Tested with a real subprocess printing the benchmark's real ORCA outputs, and by mutation.

### Restart protocol v2: the exploratory rerun is recorded and a preregistration is drafted (benchmark record; nothing in the application changes)
- `benchmarks/restart_diagnosis/` records an exploratory rerun of the four structures the proton-affinity and bond-dissociation rules dropped (H3O+, the ethanol radical, toluene, the CH3S radical), re-optimized from a geometry displaced along the imaginary mode: H3O+ repaired in both directions, the ethanol radical and toluene in one, the CH3S radical not. `benchmarks/restart_v2/PREREGISTRATION.md` is a DRAFT (not frozen, not run) of the displaced-restart rule with a held-out arm as its only evidence, because the four cells' outcomes were seen first; the v1 verdicts are unchanged.

### Proton affinity calculation, stage 1: the chemistry core (no application behaviour yet)
- `openchem.chem.proton_affinity` ports the protocol `benchmarks/proton_affinity/` measured (PASS for PA and GB, 2026-10-20): the scope check (neutral closed-shell bases of at most ten heavy atoms with H, C, N, O, P and S; anything else is `OutOfScope` with its reason), the conformers and every protonation site, the preregistered ORCA input, the output reader, the symmetry-number override, and `resolve`, which returns PA and GB with the site table from a base's job records. `tests/test_proton_affinity_calculation.py` checks it against the benchmark's own runner and its 77 committed job records (the same PA and GB for all 28 bases) and against mutations. The service, panel, execution policy and help topic follow in later stages.

### Naming: ring-atom scans find fused systems with no name
- Round 77 added a population: every CH of a polycyclic skeleton (naphthalene to coronene, carbazole, dibenzofuran, dibenzothiophene) replaced by N, up to three at a time, and the five-membered ring's heteroatom varied (916 + 1,443 systems), named and read back through OPSIN; the census molecules with one ring atom changed (2,200) are clean to a fraction of a percent. On the bare ring systems 150 of 916 failed: the six naphthyridines were not fusion components, so `pyrido[2,3-b][1,6]naphthyridine` had no name (D-351); the aza analogues of carbazole, dibenzofuran and dibenzothiophene had no multiparent name, `furo[3,2-b:4,5-b']dipyridine` (D-352); the von Baeyer route dropped the aromatic bonds, so an aza-coronene was a saturated `...tetracosane`, another molecule (D-353); and a peri descriptor citing one label twice was emitted (D-354). 916 -> 0 failures, and 1,443 of 1,443 with a methyl on each.

### Bond dissociation benchmark: the primary arm was run, PARTIAL (benchmark record; nothing in the application changes)
- 68 structures of M062X/def2-TZVPD `Opt Freq` with ORCA 6.1.1 on commit 6ec0fd29, 10 h 35 min wall at 3 workers x 4 cores; on the 25 deciding X-H bonds (22 computed, 3 missing to unremoved imaginary modes: ethanol O-H, toluene benzylic C-H, methanethiol S-H) MAE 1.76 and largest 4.57 kcal/mol pass, but MSE -1.53 exceeds the 1.5 limit by 0.03, so PARTIAL. Peroxide O-H is the worst class (MAE 2.79, all negative); no radical is spin-contaminated. The DLPNO arm was not written or run. Details in `docs/BDE_DESIGN.md`; report, verdict and per-job records in `benchmarks/bde/artifacts/` (force-added).

### Synthesis helper Stage 1, slice 11: plans are saved in the project file
- A plan that found routes, or found none, is written into the `.ocsproj` under `synthesis_plans` and read back with it (`domain/synthesis_route_codec.py`, `domain/synthesis_plan_store.py`, `SynthesisPlanningService.set_project` / `plan_store`). A project that never planned a synthesis is byte for byte the file it was; an older build opening one drops the block at its next save, as with every block it does not know. A finished search marks the project unsaved and reaches the recovery copy.
- **A file is treated as input from outside.** On opening, the regulatory gate is asked again for each plan's target (a refusal, an inability to tell and a gate that raises all drop the plan), each route is validated again, the sentences are this build's (the standing ones and the planner's CURRENT measured result; a sentence in the file is not read), a plan for a molecule the project lacks is dropped, and every field is bounded, printable and typed (`PlanDecodeError`, one bad plan costs only itself).
- The regulatory alerts of a saved plan are the ones from when it was made, shown with that date and a note that they were not repeated on opening (screening takes 0.9 to 3.7 s a plan, measured, too long for opening a project). A plan for a structure edited since comes back labelled as the earlier plan, as within a session. Not kept: refusals, failures, cancellations and a planner that was not set up.

### Help topics for the three other plugin panels
- The AI Assistant, Database Search and Reaction Prediction docks now have a `?` in their title bar and F1 inside them opens their own section (`HELP_TOPIC_BY_PLUGIN_DOCK`, the map slice 10 added). The user guide's Plugins section is split into one section per panel (the assistant's text moved unchanged; Database Search and Reaction Prediction are new, written from the panels' own behaviour: what is sent where, that a template match carries no confidence, that a product is a proposal). The plugin-dock tests now run over every entry of the map.

### Synthesis helper Stage 1, slice 10: the Synthesis panel's Help topic, and what was measured about the planner said beside every plan
- The Synthesis dock's `?` and F1 open its section of the user guide (`HELP_TOPIC_BY_PLUGIN_DOCK`, a map beside `HELP_TOPIC_BY_DOCK` for a plugin's own docks, which the windows those tests build never contain; `help_topic_of_dock` reads both). It is tested in a window built with the real plugins.
- **Every plan now carries the planner's benchmark result** (`chem/aizynth_planner.BENCHMARK_FINDING`), as the 2026-10-20 decision said the product would: a route for 96.7% of 300 patent-route targets but the patent route among the first 10 for 37.3% (81%, 29% and 2% at 2, 3 and 4 steps), 48% of first routes shorter than the patent route, the public models probably trained on those reactions. A test holds each figure to `benchmarks/synthesis/RESULT.md`. The panel, the assistant's `read_synthesis_plan` and the standing limitations all show it, since they read `RouteSet.all_limitations`.
- A "Synthesis route planning" section in `SCIENTIFIC_LIMITATIONS.md`; the user guide's "Who may ask" no longer says nothing but a button starts a search; the roadmap's status line is current.

### Synthesis helper Stage 1, slice 9: the assistant can ask for a plan and read it (`plugins/ai_assistant/synthesis_tools.py`)
- Two new assistant tools. `plan_synthesis` takes no arguments (a model cannot name another molecule) and starts nothing: it leaves a card on the user's screen naming the molecule, its structure and the policy, stock and filter the planner would use, and the planning program starts only when the person presses **Approve**, which calls `request_plan` where the regulatory gate speaks first whoever asked. `read_synthesis_plan` reads the plan stored for the molecule as it was when the user pressed Send: a summary of every route, or one route's steps in the order they would run, with a field the planner did not supply as `null`, the route's own consistency checks, and the standing limitations on every reply.
- The tools are built from `context.synthesis` (reads) and never `context.synthesis_requests` (the object that starts a plan), so the split slice 8 made is now a fact about which object a model's tool holds. `PluginSynthesis.structure_of(uuid)` is new: an approval re-reads the molecule and starts nothing if its structure changed since the card was drawn.
- **What the model is not told:** a plan the gate declined or could not screen comes back as one fixed sentence, never the reason (which names the rule that matched); an alert comes back as its rule id, ruleset, domain, jurisdiction, section and confidence, never the name of the listing; a failed search comes back as its status, never the planner's message (which can hold paths on the user's machine). The person sees all of those in the Synthesis panel. A plan made for an earlier structure is reported with no routes. The model is told with the user's next message how a search it asked for ended, as it already is for a preview or a proposed score.

### Regulatory screen: two Schedule 1 rules narrowed to the entries they implement
- `cwc-1-a-4` and `cwc-1-a-6` matched a shared structural motif, which is broader than the entries they cite: each entry is a heading followed by a closed list of named sub-items with printed identifiers, and the tell is that the generic entries in the same part introduce theirs with "e.g." while these two do not. Both are identity rules now (9 and 3 sub-items, `confidence` `approximate` -> `verified`, `match_type` `structural_family` -> `identity`, `interpreter_version` 2), every key anchored on the identifier the entry prints per the sources README and corroborated by its name (12 of 12 agreed), checked against two official reproductions that agree on every sub-item and identifier. The former `expression` is removed rather than left beside the keys, because the engine takes the identity path whenever a rule carries keys and would never have evaluated it.
- **Measured over the 23,432 PaRoutes stock and patent-target structures: 12 matched before, 1 after, 0 newly matched** — and the surviving 1 is a listed sub-item matched by exact salt-normalised identity, so the over-refusal recorded for the synthesis gate was 11 rather than 12. `cwc-1-a-6`'s benchmark precision goes **0.50 -> 1.00** and `cwc-1-a-4`'s true positives 3 -> 9; all 91 non-Table-Z-1 rules now score 1.00/1.00. Salts and stereoisomers of a sub-item are still reached by the engine's existing policy.
- Corpus: 8 sub-item positives added (4 were already there), 11 negatives added from the measurement, and the half-mustard edge case went from expecting `cwc-1-a-4` to expecting nothing — the row that recorded the over-broad match now records its end. No expectation was loosened, and none of the 11 produces even a near miss anywhere in the shipped file.
- New guards: every sub-item of an enumerated entry must be reached by a corpus structure *and* by an exact identity rather than under the isomer wording (a rule-level positive case is not a sub-item-level one, and for a nine-substance rule the difference is eight of them); a structure sharing the motif without being listed matches neither rule and raises no near miss; and a verified identity must not claim it may be a false positive, which nothing asserted while every Schedule 1 family rule was approximate. 5 mutations, all caught, with 7 independent catchers on a revert to the motif patterns.
- Three tests that used these two rules as their example of an *approximate* rule were re-pointed at `cwc-1-a-5`, the remaining Schedule 1 family rule over an enumerating entry. **The one thing given up**, stated on both rules: an identity rule produces no near miss, so a structure one feature from a sub-item is now reported by neither a finding nor a near miss.

### Naming: a lone N-substituent on a later amide, and groups a plan may not take
- Round 76 added a population: ONE extra functional group attached to a random C-H, N-H, O-H or S-H of each census molecule, or two or three to a small scaffold, named and read back through OPSIN. The census molecules took a percent of it; the finds are shapes a principal-group choice or a locant had not met. `CCNC(=O)CC(C)C(N)=O` was `N-ethyl-2-methylbutanediamide`, the ethyl on the wrong amide (a primary amide was not counted as an N-bearing group); it is `N4-ethyl-...` (D-344). Two terminal thioic S-acids were `butanedithioic S-acid`, which OPSIN reads as one group (D-345); a carbamate beside a phosphate was named as a substitutive principal group, `2-(phosphonooxy)ethane-1-carbamate` (D-346); a nitro on an imidoyl carbon was an amidine (D-347); `acetamidooxy` is read with the `oxy` dropped (D-348); `R-O-O-O-H` was `(hydroxyylperoxy)` (D-349); and `anilinoacetyl` was left unenclosed after a locant (D-350). Heteroatom-H decoration: 35 -> 12 wrong or unparsable in 2,100; scaffolds with two or three groups: 13 of 1,800 -> 1 of 1,400.

### Synthesis helper Stage 1, slice 6: the route validator in `chem/` and per-molecule regulatory alerts (`chem/route_validation.py`, `chem/synthesis_gate.py`, `RouteSet.node_screenings`)
- Every route a planning request keeps now carries a `ValidationReport` from `chem/route_validation.py` (the spike's validator, moved onto the domain `Route`): molecules parse, each step's reaction parses and its sides are the molecules the step connects, atom mapping complete/partial/absent, atom conservation only where the mapping is complete (otherwise not assessable, never a pass), stock, and what the planner left out, each its own field. A step the planner gave no reaction SMILES for is `not_assessable`, where the spike called it a failure. A test holds it equal to the spike's validator on every fixture route and every mapping mutation; the spike's copy stays because the frozen quality benchmark runs it.
- Every distinct molecule of every route is screened against the wider regulatory rulesets (`screen_nodes`, the shared engine, the user's own rulesets included) by `annotate_route_set`, which the planning service applies before it stores and announces a plan. An alert flags a molecule and never removes or refuses a route; a screen that cannot run, or answers for the wrong molecules, marks every molecule NOT screened with the reason, so a missing screening is never read as "nothing matched". `RouteSet` says in its standing limitations when the molecules were not checked or some could not be screened.
- The Synthesis panel shows each route's consistency checks and alerts beside its steps (the rule, ruleset, kind of listing, jurisdiction, how sure it is, and whether the ruleset is the user's own), and the route list says how many molecules of a route carry an alert. **Measured:** ordinary solvents and reagents match workplace-exposure listings, so alerts are common; each line names the kind of listing so a controlled-substance match is not read like an exposure limit.

### Proton affinity benchmark: the primary arm was run and PASSED for PA and GB (benchmark record; nothing in the application changes)
- 74 structures of M062X/def2-TZVPD `Opt Freq` with ORCA 6.1.1 on commit 6ec0fd29, 11 h 49 min wall at 3 workers x 4 cores; on the 21 deciding bases PA has MAE 1.55, MSE -1.19, largest 2.94 kcal/mol and GB 1.53, -1.27, 2.99 (PASS needs 2.5, 1.5, 5.0). Disclosed in `docs/PROTON_AFFINITY_DESIGN.md`: water has no value (its H3O+ optimized planar with a -602 cm-1 mode that `Calc_Hess` kept, so it was dropped by the rule; low stratum, no effect on the verdict), ORCA's symmetry number differed in 25 of 73 structures, and the DLPNO arm is not written or run. Report, verdict and per-job records in `benchmarks/proton_affinity/artifacts/` (force-added).

### Synthesis helper Stage 1, slice 8: the Synthesis panel, `context.synthesis` and the step drawing (`plugins/synthesis_planner/`, `app/synthesis_host.py`, `chem/reaction_depiction.py`)
- A **Synthesis** panel (a bundled plugin, the fourth; **Plugins > Plan Synthesis** reveals it): the selected molecule, three lists filled from the planner's configuration (expansion policy, stock, filter; the defaults are the ones the benchmark ran), **Plan synthesis** and **Cancel**, the routes in the planner's order, a route's steps in the order they would be run, each step DRAWN (reactants, arrow, product), every field the planner gave about it with the rest shown as "not provided", and the standing limitations under every result. A plan for an earlier structure is shown under an EARLIER STRUCTURE warning, never as the plan for the structure drawn now. Every plan goes through `SynthesisPlanningService.request_plan`, where the regulatory gate runs first, so a refused or unscreened target starts nothing and shows its reason.
- `context.synthesis` (read: target, stored plan, what the planner offers, a step's drawing) and `context.synthesis_requests` (start, cancel, choose) are two objects over one window-side host, so a tool can be handed the reading one alone, the split `context.calculations` / `context.calculation_approvals` already makes; with no host both answer "nothing" and every request is rejected. `chem/reaction_depiction.py` draws a step from the planner's plain molecules, never from its mapped reaction, so no atom-map number is printed beside an atom.
- The planner's configuration is now read on a worker when the panel is shown (`SetupProvider.options()` and `is_warm()`), so the first plan no longer waits on a program on the GUI thread; a Plan pressed before that has finished waits for it and then asks. Two drive steps (`synthesis_panel`, `synthesis_setup`) and a committed script, `benchmarks/visual/synthesis_panel.json`, drive the real window; a plan of aspirin through the real window and the real planner found 8 routes and drew them.
- The architecture note's deferral for the plugin-system extras said "there is still no concrete fourth plugin"; the fourth exists and needed none of them (`run_async` and one purpose-built handle), so the entry was rewritten and its recorded reason is now a search of that plugin's source.

### Synthesis helper, Stage 1 slice 7: the AiZynthFinder tab and the planner setting (`services/synthesis_planner_setup.py`)
- A new **AiZynthFinder** tab in Settings > External tools, locate-only (the application never downloads, installs or removes the planner): the Python of the environment it is installed in and the configuration file (config.yml) that its `download_public_data` wrote. The status line reads the two paths and starts nothing; **Test** names the first thing wrong, in order (no Python or configuration set or found; a Python that does not start or has no `aizynthfinder`; a configuration that will not read; the policy model, template file, filter or stock that is not where the configuration says, each by file name) and then runs a real trivial search (aspirin, 20 iterations), with the known `pyarrow<21` fix in the message of the failure it causes. The planner's own Python reads the configuration (a second runner request, 0.2 s; OpenChem has no YAML reader), and the planning service's setting provider is now `SetupProvider(settings)`: it kept a reading per (path, modification time, size) and builds the setup with `uspto`, `zinc`, no filter and the benchmark's limits. `Locate Installed` finds `aizynthcli` on the PATH and asks the Python beside it. The shared tab type gained optional extra path rows; the other tabs are unchanged. Measured on the real planner: Test 44 s, a real plan through the service found aspirin's one-step route, a Schedule 1 target was refused.

### Synthesis helper, Stage 1 slice 4: the planning service (`services/synthesis_planning_service.py`)
- `SynthesisPlanningService.request_plan` plans a synthesis for one molecule and is the only way a planner process is started. The regulatory gate runs first and once: a Schedule 1 target is refused and one the gate cannot tell about is unscreened, and in both no job is registered and no process starts (tested with the real service and `subprocess.Popen` spied on). The target and the planner setting are captured before the worker starts; one slot per molecule, one search at a time on a pool of its own (the planner needs 2.75 to 5.3 GB); the Jobs panel's cancel and the application quitting kill the child; the finished result is stored per molecule for the session and read back bound to the structure it was made for (`result_for`: a plan for an earlier structure is labelled as such and never shown as current, and never for another molecule). New events `SynthesisJobStateChanged` and `SynthesisRouteReady`. Nothing in the window calls it yet; with no planner set up (the External Tools setting is a later slice) every request is `unavailable`, after the gate. The `REACHED_BY` declarations on the four synthesis modules it reaches are removed.

### Synthesis helper: routes are ranked and capped as protocol 2 measured them (`chem/route_ranking.py`)
- A plan now asks the planner for **every solved route** (`all_routes` is on by default) and keeps the **first ten** in the order protocol 2 of the quality benchmark measured: the PaRoutes route score (fewer steps and more starting materials in stock first, equal scores sharing a rank), then the planner's own score, then its order. The order is the benchmark's own, held to `benchmarks/synthesis/route_rank.py` on the planner's real output and on 200 random trees. How many more solved routes were found and not kept is said in the existing "not shown" sentence. The measured sentence under every plan now quotes protocol 2: the patent route among the first 10 shown for **41.7%** (81% at two steps, 39% at three, 4% at four; 54.7% among all solved routes), replacing protocol 1's 37.3%. The panel, user guide and scientific-limitations text no longer call the order the planner's. Ranking is for a deterministic, explainable order, not because it finds the patent route more often (125 hits against 122 of 300). The plan keeps only routes whose starting materials are all in stock, which the benchmark's pool was not (30% of the returned routes were not); re-scoring the saved records on the kept kind of route gives the same figures (`benchmarks/synthesis/stocked_rescore.py`).

### Synthesis quality benchmark, protocol 2: run
- Protocol 2 (option 3a) run exactly as preregistered, 340 searches, `benchmarks/synthesis/RESULT_2.md`: protocol-2 GO by M1 (the PaRoutes count, 0.533), 0.417 by M2 (the first 10 routes a person sees; this is the figure any product wording must quote), 0.407 by the planner's own order over every solved route (consistent with protocol 1's 0.373 within 0.05), and 0.547 as the ceiling of the pool. Of the 0.160 from protocol 1 to M1, 73% is how "top-10" is counted, 21% the pool, 6% the ranking. Protocol 1's PARTIAL stands. Design note: `docs/SYNTHESIS_HELPER_DESIGN.md`, "Protocol 2 result" (recommends `all_routes` on and M2's order for slice 3; no `src/` change in this entry).

### Synthesis quality benchmark: literature read after the result
- Option 3a, protocol 2 of the quality benchmark, built and frozen (`benchmarks/synthesis/PREREGISTRATION_2.md`, all seven choices approved 2026-10-20), NOT run: `route_rank.py` (the PaRoutes route score, shared ranks, and the three counts M1 the PaRoutes top-10, M2 the first 10 routes, M3 the planner's order), `plan_batch.py --all-routes`, `run_quality_2.py` (same 300 targets, planner and stock; `judge.py` unchanged on M1; refuses a run that is not comparable with protocol 1 or whose M3 is not within 0.05 of 0.373) and `official_check.py` (the official tree edit distance as a secondary figure, in its own small environment). 47 tests; 40 mutations, 37 killed at first, the 3 survivors closed with tests. Run instructions in the design note.
- Eight papers (Syntheseus, Models Matter, AiZynthFinder 4.0, Retro-BLEU, TED clustering, RetroCast, two 2026 preprints) registered in `docs/sources.toml`. Reading them found that the run's route pool and ranking differ from the PaRoutes paper's (5 to 25 routes by the default state score, median 11, against all solved routes, median 273, by route cost), and that PaRoutes' own script counts a reference as found only at tree edit distance below 1e-6, so the preregistration's "stricter than the paper" sentence is wrong for top-n. Ignoring stereochemistry does not move 0.373. The verdict is unchanged; option 3 is reframed as a configuration-only re-measure on the existing install (`docs/SYNTHESIS_HELPER_DESIGN.md`, "After the result").

### Synthesis helper, Stage 1 slice 3: the AiZynthFinder runner and parser (`chem/aizynth_runner.py`, `chem/aizynth_planner.py`)
- AiZynthFinder is run as a separate program in the user's own Python environment and never imported into OpenChem. `run_planner` starts it with an argument array and `-I`, sends one JSON request on stdin, reads one JSON document from stdout and returns a `RouteSet`; stdout carries nothing else, the response and the wall clock are bounded, a cancel or an overrun kills the child (no process left, checked on the real planner), and nothing retries. Every failure is typed: `failed` (malformed or unsupported output, a premature exit, a non-zero code beside a result) with the child's last words in the reason, or `unavailable` naming the planner's Python, the policy model, the templates, the filter or the stock, checked before the library loads because its own messages for them are poor. Only routes with a reaction whose starting materials are all flagged in stock are kept as routes; the rest are counted in a limitation, and a search that returned only those is `no_route`. The planner's order is kept; re-ranking and `all_routes` wait for protocol 2. Nothing is invented: a field the planner did not give is `None`. Nothing calls it yet; slice 4 does. 85 tests, four against the real planner. Built on slice 1 (the route domain).

### Synthesis helper, Stage 1 slice 1: the route domain (`domain/synthesis_route.py`)
- The type every surface will read a synthesis planner's answer from, and nothing else yet (no planner, no UI, no service). A field the planner did not supply is `None` and is shown as "not provided"; a route is a tree with one root listed in the order it would be run, refused at construction when it is not; a `RouteSet` has a closed status (`found`, `no_route`, `refused`, `failed`, `cancelled`, `unavailable`, `unscreened`) and a closed way of stopping, and says "No route found within the configured search limits", never that none exists. The planner has no field for why it stopped, so `read_termination` reads it from the limits and counters and answers `unknown` otherwise, never "completed". The standing limitations (a route is a hypothesis; no conditions or yields; a probability is the planner's number; "in stock" is a snapshot) cannot be left out of a `RouteSet`. Built from the continue-with-the-narrowed-claim decision on the quality benchmark's PARTIAL result (`docs/SYNTHESIS_HELPER_DESIGN.md`). 209 tests, including routes built from the real planner fixtures; 31 of 33 mutations killed, the other two equivalent.
- Correction in the same PR: the design note said the strychnine fixture was a bare target; it is an unsolved search whose five returned routes are the bare target and four single steps into a precursor not in stock, so the parser (a later slice) decides which routes count.

### Synthesis helper, Stage 1 slice 2: the regulatory gate (`chem/synthesis_gate.py`)
- One decision about a synthesis target before any process starts: `allowed`, `refused` (a match on CWC Schedule 1, parts A and B) or `unscreened`, with `unscreened` for anything that stops the gate from being able to tell (the ruleset missing, broken, duplicated, user-supplied or empty; a structure that cannot be read; a screen that raises). The gate has its own engine from the shipped rulesets only, screens a mixture by its parts, and returns the ruleset's version, checksum, screening date and its own known limitations with every decision. Route nodes (target, intermediates, starting materials) are screened with the wider rulesets as alerts, never refusals. Nothing calls it yet; slice 4 puts it in the service path. Measured on 23,432 real molecules it refused 12 (0.05%), all sulfur- or nitrogen-mustard-like on two approximate rules: a decision for Alex, in `docs/SYNTHESIS_HELPER_DESIGN.md`. The plan's "a user file can shadow Schedule 1 in the shared engine" is not live in the code as it stands (measured), and `Finding` does not carry its ruleset's id (read from the consulted rulesets). 57 tests; 34 of 36 mutations killed, one equivalent.

### Naming: thio and seleno acid groups the name had no prefix for
- Round 75 added a population: ONE heavy atom of each census molecule swapped for its congener (O to S or Se, S to O or Se, N to P or As, C to Si or Ge), named and read back through OPSIN. The chalcogen swaps alone gave 59 NAMING ERRORs in 1,600: a sulfonothioyl or sulfonoselenoyl group (`S(=O)(=S)`) had no prefix and its FG matched only NH2. `R-S(=O)(=X)-` is `sulfonothioyl`, `sulfonoselenoyl`, `sulfinothioyl`, `sulfonodithioyl` now (D-340), a selenium or tellurium centre takes the same shape (`[(benzeneselenonyl)amino]benzene`, where `selenonamidobenzene` was a name OPSIN cannot read, D-341), `C([O-])=[Se]` is a `carboselenoate` (D-342), and the organyl of an `S-` or `O-` ester is enclosed where OPSIN cannot read it bare (`S-(3,5-dimethylcyclohexyl) ethanethioate`, D-343). The chalcogen swaps: NAMING ERRORs 59 -> 2, unparsable names 10 -> 1, wrong molecules 8 -> 6 of 1,600.

### Naming: stereo the name used to drop
- Round 74 added a population: a random OTHER stereoisomer of each census molecule that has stereo, named and read back through OPSIN on the full InChIKey. 73 of the first 600 read back as another stereoisomer, now 20. Three families: the E/Z of a C=N bond named as an ylidene PREFIX (`N'-benzylideneacetohydrazide`, `2-[(benzylidene)amino]aniline`) was carved away and both isomers had one name, now `N'-[(E)-phenylmethylidene]acetohydrazide` (D-337); the same for N=N, `(E)-diphenyldiazene` and `4-[(Z)-phenyldiazenyl]phenol` (D-338); and a sulfoxide's sulfur is a stereocentre the sulfinyl prefix never cited, so omeprazole and esomeprazole had one name, now `5-methoxy-2-[(S)-(4-methoxy-3,5-dimethylpyridin-2-yl)methanesulfinyl]-1H-benzimidazole`; a sulfinamide's or phosphorus group's centre has no locant and is cited unlocated, `(S)-2-methylpropane-2-sulfinamide` (D-339).

### Synthesis helper: the quality benchmark was run, PARTIAL (benchmark record; nothing in the application changes)
- 300 seeded PaRoutes set-n1 targets with AiZynthFinder 4.4.1 and the set's stock: solved 0.967, first route valid 0.993, solved flag stable 20 of 20 (all PASS), but the reference route is among the first 10 returned for only 0.373 (PARTIAL; PASS needs 0.50), because the planner often finds shorter routes than the patent's (recovery 0.81 at reference depth 2, 0.02 at depth 4). The public models are probably trained on these references, so the figure is not a generalisation measure. 5.3 h for 340 searches, peak 2.75 GB. `benchmarks/synthesis/RESULT.md`; Stage 1 stays unauthorized pending Alex's decision.

### Synthesis helper: the spike (benchmark tooling and a design note; nothing in the application changes)
- `docs/SYNTHESIS_HELPER_DESIGN.md` and `benchmarks/synthesis/` record Stage 0 of the synthesis helper: AiZynthFinder 4.4.1 installed and measured on Windows (a fresh install needs `pyarrow<21`; 1.7 GB on disk; 5.3 GB peak memory with the ZINC stock, about 0.9 GB with the benchmark's), real route fixtures, a route validator whose outcomes are separate (atom conservation only where the mapping is complete), and a preregistered quality benchmark on PaRoutes set-n1 (300 seeded targets, set stock, 500 iterations; solved, reference route in the first 10, first route valid, solved flag stable) with a tested judge, matching rule and runner that have not been run. The public models are probably contaminated on that benchmark, which the preregistration states.

### Bond dissociation enthalpy: preregistered benchmark and its runner (benchmark tooling; nothing in the application changes)
- `benchmarks/bde/` holds the preregistration for X-H bond dissociation enthalpies (33 bonds from Blanksby and Ellison, 25 deciding; M062X/def2-TZVPD; thresholds approved after reading Trung 2022, St. John 2020 and Mardirossian 2017), the tested arithmetic and judge, and a resumable runner that is tested on real ORCA output and has not been run. A radical that rearranges is a failed structure, not a low-energy one. Design: `docs/BDE_DESIGN.md`.

### Proton affinity: the benchmark's primary-arm runner (benchmark tooling; nothing in the application changes)
- `benchmarks/proton_affinity/run_pa.py` builds the starting structures (28 bases, every rule-enumerated protonation site), runs the preregistered M062X/def2-TZVPD `Opt Freq` jobs resumably, reads ORCA's enthalpy and Gibbs energy, overrides its symmetry number and writes the PA and GB verdicts through the tested judge. It is tested on real water and H3O+ output and has not been run; the overnight run is recorded in `docs/PROTON_AFFINITY_DESIGN.md`.

### Psi4 as a second quantum-chemistry engine (stage 1: single points and optimizations; you install it, the app does not)
- **A new External Tools tab, Psi4, that is locate-only**: install Psi4 yourself (the project's installer or its conda package; native Windows, no WSL) and point the app at the folder, as for ORCA. Locate runs each candidate with `--version` before accepting it, and Test runs a real two-atom calculation and checks the energy. About **2 GB on disk** (1.87 GB measured; the conda download is about 330 MB).
- **An Engine box on the Quantum Chemistry panel, shown only when more than one engine is set up** (a machine with ORCA alone sees the form it always had). Psi4 runs **single points and geometry optimizations** at B3LYP, PBE0, M062X and HF; the Calculation list greys out what it does not run, and the solvent and conformer-average controls (ORCA's) are disabled. An optimized geometry lands as a conformer labelled "Psi4 optimized", with the canonical-conformer and keep-on-regenerate rules applying as for ORCA's.
- **The functional is mapped by name through a table, never passed through, because the same label is not the same functional.** Measured on water against ORCA: Psi4's `b3lyp` and ORCA's `B3LYP` differ by **37 mEh (23 kcal/mol)** (Psi4's uses VWN1RPA, ORCA's VWN5); Psi4's `b3lyp5` matches ORCA's `B3LYP` to 0.1 mEh. Pople bases are cartesian in Psi4 and spherical in ORCA (1.8 mEh on 6-31G(d)), so the engine always sets `puream true`. A functional the table does not hold, or a third word (a solvent keyword), is refused by name and never dropped.
- Tooling: `chem/psi4_engine.py`, real Psi4 1.11 outputs as fixtures (`tests/fixtures/psi4/`), 11 mutations of the new code all caught. The design and the Windows spike are `docs/PSI4_ENGINE_DESIGN.md`; the agreement check against ORCA (stage 2) is not done.
- **A preregistered grid test of the Psi4-vs-ORCA DFT offset (2026-10-20) came out PARTIAL**: Psi4's default grid is converged, ORCA's default grid is not for M062X (about 0.3 of its 0.56 mEh offset is ORCA's grid), and B3LYP's +0.26 mEh offset does not move with either grid; a uniform +0.1 to +0.3 mEh remains unexplained. No engine change. `benchmarks/psi4_agreement/PLAN_GRID_OFFSET.md`.
- **The third Psi4-vs-ORCA agreement check (2026-10-20) ran complete: PARTIAL.** Hartree-Fock PASSES (48 of 48 cells within 0.010 mEh); DFT energies carry a steady +0.05 to +0.65 mEh offset (73.4% of cells within the 0.126 mEh tolerance; none beyond 5 times it, no systematic offset by the plan's rule), with M062X the largest; geometries agree to 0.0034 A. Nothing removed from `PSI4_METHODS`; the offset is unexplained. `benchmarks/psi4_agreement/PLAN_V3.md`.
- **Psi4 engine now writes exact integrals (`scf_type pk`), and the second preregistered agreement check (2026-10-20) was also NOT EVALUABLE**: the floors are small now (HF 0.000 mEh, DFT 0.063 mEh) and HF agrees with ORCA to the microhartree, but 1 of 16 Psi4 optimizations was missing (limit 5%) because the output parser rejected `CL`, the way Psi4 prints chlorine (fixed separately). DFT energies sit +0.2 to +0.4 mEh above ORCA's (not judged). `benchmarks/psi4_agreement/PLAN_V2.md`.
- **Psi4 against ORCA, the preregistered agreement check, was run 2026-10-19: NOT EVALUABLE, and nothing about the engine changed.** The Hartree-Fock floor (Psi4's density fitting against exact integrals, 0.37 to 0.45 mEh on four molecules at 6-31G(d)) doubled to a 0.90 mEh tolerance, above the plan's 0.5 mEh ceiling, so the check claims nothing. Descriptively, Psi4 minus ORCA was +0.1 to +0.5 mEh in the median of every combination (largest +0.485, M062X def2-SVP), with no 37 mEh or 1.8 mEh offset; one Psi4 tight-optimization floor job (pyridine) did not converge. Record: `benchmarks/psi4_agreement/PLAN.md` (Outcome), `docs/PSI4_ENGINE_DESIGN.md`.

### Naming: the defects a non-canonical tautomer finds
- Round 73 added a population: a NON-CANONICAL TAUTOMER of each census molecule (RDKit's enumerator), named and read back through OPSIN on InChI with the mobile-hydrogen layer kept. 3,200 forms found three real defects. A benzene ring joined to its parent by a double bond (a quinoid ring) was named `phenyl`, which OPSIN reads as a different compound with two more hydrogens; it is now `(4-methylidenebenzen-1-ylidene)methanediamine` (D-334). `1,3,4-thiadiazole` and `1,3,4-oxadiazole` had no atom locants, so the hydrogen of an NH tautomer with an imine was placed on the carbon on read-back; `5-methyl-2-(methylimino)-3H-1,3,4-thiadiazole` (D-335). An imidic acid whose imine carries a methoxy, hydroxy, amino or acyl inside a bigger name had an error in the name; named (D-336). A guanidinium nitrogen double-bonded to its group, which lost the bond, is refused. Of 1,200 forms the names for another molecule went 17 -> 5 and the names with an error 9 -> 0 (the five left are an OPSIN charge reading and exotic bridgehead tautomers).

### Naming: two labels, hydrazide nitrogens, added-hydrogen ketones, amide anions
- Round 72 ran round 71's isotope population with TWO labels of different elements per census molecule (13C with 15N, 13C with 18O, 18O with 34S, 2H with 13C) and with one label on the ion populations. A ring ketone written with its added hydrogen cited its oxygen where OPSIN cannot read it (`pyrrolo[1,2-c]pyrimidin-1(2H)-(18O)one`, D-329); the two nitrogens of a hydrazide were one name for two molecules, `(1-15N)acetohydrazide`, now `(N-15N)` and `(N'-15N)` (D-330); the oxygen of an acylamino prefix and of the acyl on an amide anion is cited bare before the stem (`4-(18O)hexadecanamidonaphthalene-1-sulfonic acid`, D-331, D-333); and the nitrogen of an amide anion is cited before the `azanide` (`acetyl(phenyl)(15N)azanide`, D-332). On the ion populations 15N 302 -> 343 of 373; on the census 15N 323 -> 325 of 356 and 18O 315 -> 320 of 366.

### Naming: sulfur, oxygen and nitrogen nuclides in prefixes OPSIN can read
- Round 71 ran round 70's isotope population with 34S, 37Cl, 81Br and 18F: 37Cl, 81Br and 18F read back in every case (171 of 171), but `[(34S)ethylsulfanyl]` is a name OPSIN cannot assign (alone it answers nothing, inside a longer name it dropped the label and read the unlabelled molecule, six of seven), so the label now sits before the `sulfanyl` (`4-[ethyl(34S)sulfanyl]benzonitrile`, D-325). The `sulfanylidene`, `thioxo` and `oxo` prefixes, the `sulfonyl` / `sulfinyl` prefix and the compound `sulfamoyl` take their atom's label (`2-(34S)sulfanylidene-1,3-thiazolidin-4-one`, `4-[methyl(34S)sulfonyl]benzamide`, `4-[N,N-dimethyl(18O)sulfamoyl]benzamide`, D-326); the nitrogen of `methylamino`, `phenylamino` and a demoted amide is cited (`3-[methyl(15N)amino]-3-oxopropanoic acid`, D-327); and an amide nitrogen on a ring with a nitrogen of its own takes the ring atom's locant (`N-methylpyridine-2-(15N)carboxamide`, D-328). 15N 287 -> 323 of 356 read back, 18O 289 -> 315 of 366, 34S 104 -> 134 of 138.

### Naming: nitrogen and oxygen nuclides in groups, acylamino prefixes and amines
- Round 70 ran round 69's isotope population with one 15N and one 18O per molecule: 89 of 356 labelled nitrogens and 103 of 366 labelled oxygens were refused (none was a wrong molecule). The two oxygens of a nitro group, a sulfonyl or a carboxylate are one position and count once (`1-chloro-4-(18O)nitrobenzene`, `4-methyl(18O)benzene-1-sulfonamide`, D-322); an acylamino prefix cites its nitrogen's nuclide (`methyl 4-(15N)acetamidobenzoate`, `[3-(furan-2-yl)prop-2-enoyl(15N)amino]acetic acid`, D-323); and the nitrogen of an `-amine` suffix is addressed by the atom it hangs on (`(15N)ethanamine`, `2-phenylethan-1-(15N)amine`, D-324). 15N 267 -> 287 of 356 read back, 18O 263 -> 289 of 366.

### Fukui gate 4: the states the search finds, checked against the literature (PARTIAL; no change to the calculation)
- **A fourth preregistered check, the first with a reference whose cation states are identified** (`benchmarks/fukui_gate_4/`). A state's kind (a sigma or a pi hole) is read from ORCA's own Loewdin spin populations of a planar molecule, calibrated on four molecules seen before (pyridine's four lowest states in the kind and order of the EOM-IP-CCSDT calculation, gaps within 0.2 eV; thiophene, pyrrole and furan a2 then b1) and compared with the photoelectron literature for seven molecules never run before.
- **Outcome PARTIAL.** Every claim about the kind of state held: the lowest state is the kind the sources assign in all six molecules where they fix it (pyrimidine, pyrazine, pyridazine sigma; imidazole, pyrazole, oxazole pi), the second diazine state is pi in all three, selenophene's two near-degenerate pi states came out 0.18 eV apart as a2 and b1, and the application's own search found the lowest state in all seven. One distance missed: pyrazole's gap to its sigma state, 1.157 eV against a single 1973 table's 1.55; that reference is contested in its order (two 1970 papers assign the 10.0 eV band to the lone pair, a gap near 0.6), so the miss says little about the calculation. The first run stopped on a parser fault for a two-letter element (selenium) before any decided result was read; it was fixed and all seven molecules were run again, identical where both ran.
- **Two limits it found, now in the explainer.** The four uncontested gaps outside the sources' ranges all fall on the side where the sigma state is too low relative to the pi states (0.04 to 0.11 eV); and the search cannot hold two states of one symmetry, so in a Cs molecule a close second pi state is not found and the note about a competing state cannot report one.
- **A larger basis does not remove the sigma-state bias** (`benchmarks/fukui_gate_4/basis_probe/`, run after the outcome, plan committed first). The same seven molecules and pyridine at 6-31+G* and def2-TZVP on the same geometries: the sigma-pi gaps move 0.00 to 0.08 eV toward the sources (reading rule NOT SUPPORTED), no lowest state changes kind, and pyridine's four lowest states stay within 0.07 eV of their 6-31G* values (the in-plane sigma one is the one that moves, 0.07 eV lower, further from the reference). The remaining 0.04 to 0.11 eV is not the basis.
- **Nor is it B3LYP's to remove: the gaps depend on the functional** (`benchmarks/fukui_gate_4/functional_probe/`, plan and rule committed first). The same molecules with the range-separated wB97X-D3 on the same geometries: every sigma-pi gap moves toward the sources, by 0.04 to 0.35 eV (reading rule MOVED), which brings pyrimidine and pyridazine inside their printed ranges and takes pyrazine's, inside at B3LYP, 0.21 eV below its own. No lowest state changes kind and every molecule's ladder keeps the same kinds in the same order at both functionals, so what gate 4 checked (kind and order) is the same at the two functionals tried; the printed ranges do not choose between them. The application's functional is unchanged.
- **Against a reference with no functional, B3LYP's gap is the nearer one** (`benchmarks/fukui_gate_4/eom_probe/`, plan and rule committed first). IP-EOM-CCSD at cc-pVTZ on gate 4's geometries gives a sigma-pi gap of 0.80 eV for pyrimidine and 0.51 for pyrazine (the pipeline was validated on pyridine against EOM-IP-CCSDT, within 0.13 eV); B3LYP's is 0.08 and 0.13 eV larger (its sigma state a little too low, the bias gate 4 saw) and wB97X-D3's 0.21 and 0.23 eV smaller, so B3LYP is nearer in both (reading rule B3LYP NEARER). The EOM numbers reproduce the published IP-EOM-CCSD/cc-pVTZ of Ranasinghe et al. (2019) to 0.003 eV for pyridine at their geometry and 0.01 to 0.08 eV for the diazines; but in pyridine, outside the rule, wB97X-D3's gap is the nearer one (0.007 against 0.095 eV), so no functional is nearer across all three. Remaining uncertainties of about the margin's size: the EOM gap was still falling with the basis, and EOM-IP-CCSD's own error is about 0.1 eV of unknown sign (a first estimate of it on pyridine mixed method and geometry: pyridine's first pi gap moves by 0.23 eV between the B3LYP and a correlated geometry). The application's functional is unchanged.
- Tooling only: `app/fukui_gate_4.py` (typed references, the reading of a state's kind, the judge), `run_gate.py`, 84 tests, eleven papers registered in `docs/sources.toml`. The calculator stays experimental, hidden and not validated.

### Fukui functions from ORCA: built, experimental, not validated
- **A new Quantum Chemistry calculation, "Fukui functions (Hirshfeld)"**, gives f+, f-, f0 and the dual descriptor f+ - f- for every atom, from three single points (the neutral molecule, its cation and its anion) at one geometry in one ORCA job. The four per-atom results appear in the Atom Inspector and Properties; the results line names the atom where each is largest. Closed-shell species only (an open-shell one is refused before a job starts), one conformer (averaging over conformers is refused), and Hirshfeld charges are the only scheme offered: of the five ORCA prints, it was the one whose per-atom f+ stayed within 0.023 of itself between def2-SVP and def2-SVPD (Mulliken moved 0.106 to 0.222, CHELPG 0.042 to 0.279) and never went negative, on formaldehyde, propene and pyridine. A state whose charges do not sum to its charge is refused. The anion of a neutral molecule is usually unbound, and the result says so with the energy by which it lies above the neutral.
- **It failed its preregistered check and is offered as experimental and not validated, hidden from the Properties launcher's default list, with every result saying so** (Alex's decision after the outcome; the failure stands on the record). Against the published Hirshfeld tables (`olah2002`, `bultinck2007`) at B3LYP/6-31G** and HF/6-31G**, 52 of the 54 numbers were within the tolerance of 0.02 fixed beforehand and all 13 documented reactive sites were reproduced; the two misses are one quantity, CO's f- at HF/6-31G**, 0.0214 from the published value. Spin contamination of ORCA's unrestricted cation (S squared 0.967 against 0.75, where the published values used annihilated ones) is a candidate for it and not an established cause: the cations of CN-, CO2 and NCO- are as contaminated and agree with the published values, and a restricted open-shell cation brings CO's value inside the tolerance (0.0171) but lands on another electronic state for CNO-. The numbers of the check do not depend on the integration grid, the SCF starting guess or the starting embedding. Results now name an ion whose S squared is more than 10% above 0.75. The record is `benchmarks/fukui_gate/PREREGISTRATION.md` sections 11.1 to 11.6.
- **Diffuse functions are not the cure for f+, and f+ with them is not reproducible; the shipped caveat no longer says otherwise.** In the reported arm (never decided on), at 6-311+G**, f- agreed with the published values in all 17 rows (largest difference 0.012) and f+ in 6 of 17 (median difference 0.10 per atom at B3LYP and 0.20 at HF, up to 0.33). Probes afterwards found two things behind it. The 7 refused jobs (the anion's Hirshfeld charges 0.010 to 0.073 short of its charge) are ORCA's default integration grid, and every anion came within 0.005 on a finer grid. And the unbound anion has more than one SCF solution there: three of six cases had one 0.6 to 1.0 eV lower, with f+ differing by up to 0.31 between them, and one molecule embedded three ways gave two different anions at B3LYP/6-311+G**. At the 6-31G** levels the check was decided on none of that happened (a finer grid changed no value, no start found a lower solution, three embeddings agreed to 0.0004). A finer grid is not used, because it would be a different calculation from the one that was checked. The unbound-anion sentence had ended "Adding diffuse functions is the check", and the refusal of a state a few hundredths of an electron short said it was another state's table; both now say what was measured.
- **Fixed: a caveat a calculator recorded never reached the assistant, and a long one was cut.** The result envelope sent a model the assumptions and limitations of a result but not the caveat its producer recorded with the number (the Koopmans hardness that inverts ammonia and phosphine, a Fukui f+ taken on an unbound anion). It does now, whole up to 2000 characters: at the 400 a header caveat gets, the Fukui caveat lost its last sentence, the one saying the calculation is not validated.
- **New:** `chem/fukui.py` (the arithmetic, the refusals, the caveats), `app/fukui_gate.py` (the gate's rules), `QuantumEngineProvider.parse_per_atom_output` (a hook with a default of nothing), `PerAtomDataComputed` published for a quantum run; drive steps `qc_panel_report` and `fukui_gate_*` and `benchmarks/visual/fukui_run.json`, `fukui_gate_floor.json`, `fukui_gate_run.json`, `fukui_gate_reported.json` (generated by `benchmarks/fukui_gate/make_scripts.py`); 176 tests in `tests/test_fukui.py` (45), `test_orca_fukui.py` (31), `test_quantum_chemistry_per_atom.py` (13), `test_quantum_chemistry_fukui_panel.py` (16) and `test_fukui_gate.py` (71), and the envelope caveat tests in `tests/test_result_envelope.py`; five sources in the registry; the post-gate probes `benchmarks/fukui_gate/grid_probe.py`, `grid_sweep.py`, `rohf_cation_sweep.py`, `anion_guess_probe.py` and `seed_sweep.py` with their summaries in `artifacts/`.

### Fukui v2: an anion gets f- alone, a finer grid, the lowest of three starts at a diffuse basis, and the second gate's machinery
- **Changed: a species with a negative charge is given f- alone.** Its N+1 state is a dianion, which no basis set binds in the gas phase, and that is what made the first gate's anion f+ refused (an integration shortfall of 0.010 to 0.073 electrons at 6-311+G**) or irreproducible (several SCF solutions) at a diffuse basis. The result holds one dataset (`orca.fukui_minus`), says f+, f0 and the dual descriptor were not computed and why, and names the N-1 state of an anion a neutral radical. The f+ of CN-, NCO- and CNO- that the first gate compared is no longer produced.
- **Changed: `IntAcc 6.0` in every job, and `HFTyp RHF` or `UHF` in every job.** The finer grid changed nothing at the levels the first gate decided on (0.0000 on its 14 jobs, at most 0.00001 on aspirin, caffeine and ibuprofen at B3LYP/6-31G*, at most 0.0004 in the f- of seven bound anions at B3LYP/6-31+G*) and costs 8% to 28%. `HFTyp` is stated because ORCA keeps the first doublet's UHF for a later closed-shell job of the same compound input (found while building the fixtures).
- **New: at a basis set with diffuse functions each anionic state is also started from HCore and Hueckel, after every default job, and the lowest solution is read** unless ORCA's default start is within 0.01 eV of it; the result says when another start was lower. Acetone at HF/6-311+G**: the HCore start is 1.013 eV below the default one and moves f+ on the oxygen from 0.25 to 0.06. f+ at a diffuse basis is still not validated.
- **Changed: each job is read from its own stretch of output** (its echo of charge and multiplicity), so a job that did not finish is named, and an expectation of S squared belongs to its own job. A failed extra start costs only itself.
- **Changed: the closing sentence of every Fukui result** says this version failed its second preregistered check (33 of 47 numbers within 0.02, the other 14 in seven named molecules, and for three of them a published value that matches a higher cation state) and that an earlier version failed a first check by 0.0014.
- **New:** `chem/fukui_plan.py`; `app/fukui_gate_2.py` (the second gate's typed De Proft et al. Tables 4 to 6 with their column sums, the Sablon second printing, the rules and the judge: 47 numbers of 15 species, 11 site statements); drive steps `fukui2_record`, `fukui2_floor`, `fukui2_begin`, `fukui2_judge`, `fukui2_report`; `benchmarks/fukui_gate_2/` (`DESIGN.md`, the revised `PREREGISTRATION.md`, `make_scripts.py`, `make_fixtures.py`); the drive scripts `fukui2_gate_floor.json`, `fukui2_gate_run.json`, `fukui2_gate_reported.json`, `fukui_v2_anion.json` and `fukui_v2_diffuse_neutral.json` (the last two PASS in the real window against real ORCA); three real-ORCA output fixtures; about 340 tests in `test_fukui_plan.py`, `test_fukui_anions_and_starts.py`, `test_orca_fukui_v2.py` and `test_fukui_gate_2.py`; two registry sources (`deproft2002`, `sablon2007`). A mutation check of the new code (51 single-line mutations) is caught in full.
- **The second gate was run on 2026-10-18 and FAILED, and the calculator stays experimental and hidden** (`benchmarks/fukui_gate_2/PREREGISTRATION.md` section 11, `artifacts/`). 33 of 47 numbers were within 0.02 and 9 of 11 site statements were reproduced; eight of the 15 species were reproduced in every number (to 0.0067), seven were not (hydrogen cyanide, the sulfur of thiocyanate by 0.0243, anilinium, benzaldehyde, pyrrole, furan, thiophene), and the same six neutral and cation molecules miss at def2-SVP, so the basis set is not the reason. A probe made after the outcome found that for anilinium, benzaldehyde and thiophene the published values match a cation state 0.09 to 0.45 eV above the lowest one this calculation finds, and that for benzaldehyde the state the application's own input reaches changes with a rotation of one geometry, a 0.001 A displacement and the embedding it was optimized from (6 of 14 runs reached the higher state, 8 the lowest); the cause is not found for hydrogen cyanide, pyrrole, furan or thiocyanate. New: `benchmarks/fukui_gate_2/cation_states_probe.py`, `route_check.py`, `core_check.py`, `landing_check.py` and `reported_sites.py` with their results in `artifacts/`.

### Fukui: f+ for an anion is back, from its dianion, run last
- **Changed: a species that is itself an anion gets f+, f0 and the dual descriptor again**, from its N+1 state, a dianion, after the second gate decided f- alone for an anion. The dianion is the LAST job of the run (after the anion, its neutral radical and the anion's own extra starts), so when ORCA ends the run at a dianion that does not converge it costs f+ and nothing else; and when the dianion's Hirshfeld table does not sum to its charge, or the run ended at an earlier job before reaching it, the result is f- alone with the reason, where the same table of any other species still refuses the result. At a basis set with diffuse functions the dianion gets its own HCore and Hueckel starts after it.
- **What the numbers are:** no basis set binds a dianion, so the result says by how many eV it lies ABOVE the anion and that f+ depends on the basis set more than f- does, and an anion's f+ is the least trustworthy number the calculator gives. Measured on real ORCA 6.1.1: methoxide at B3LYP/6-31+G* has its dianion 5.90 eV above the anion with the largest f+ on a hydrogen (0.241); cyanide at B3LYP/6-31G** has it 13.03 eV above, and its f+ (0.5951 on carbon, 0.4049 on nitrogen) and f- are the first gate's stored run of the same molecule to four digits, which is the quantity that gate compared with the published values of Olah and co-workers (largest difference of that molecule at that level 0.0043). The second gate's two anions at B3LYP/6-31+G* both converge: thiocyanate's dianion is 4.83 eV above its anion (f+ largest on sulfur, 0.5225) and nitrite's 7.37 eV (largest on nitrogen, 0.4206), and the f- of both (sulfur 0.6303, nitrogen 0.3153) is exactly what the gate measured, so the dianion changes nothing about f-.
- **New:** three real-ORCA fixtures (`tests/fixtures/orca/methoxide_fukui_anion`, `cyanide_fukui_anion_no_diffuse` and `methoxide_fukui_failed_dianion`, the last with its dianion's job given two SCF iterations so that ORCA ends the run there), regenerated by `benchmarks/fukui_gate_2/make_fixtures.py`; a `f_plus_note` in the provenance and the summary when f+ is missing; the drive script `benchmarks/visual/fukui_anion_cyanide.json`, and `fukui_v2_anion.json` now expects four datasets.
- **New: a switch in Settings > Quantum chemistry**, "Include f+, f0 and the dual descriptor for an anion". On by default; off runs the anion and its neutral radical only, which is the calculation the second gate tested, and the result says the dianion was left out and where the switch is. It is read each time a Fukui input is written, so it applies to the next run and changes no result already computed, and it touches nothing for a neutral molecule or a cation. The service hands its settings to the provider it builds (the chemistry layer never imports them), `FUKUI_ANION_F_PLUS` is the preference, and `plan_fukui` takes `anion_f_plus`.
- **Not changed:** the second gate. It decided and failed with f- alone for an anion, that record stands, and the calculator is still experimental, hidden and not validated.

### Fukui v3: a search for other states of the cation, so that f- is a function of the structure
- **Changed: a Fukui run now looks for other states of the cation and reads f- from the lowest.** f- is a difference between the neutral and its cation, a cation can have several states a few tenths of an eV apart, and the one N-1 job reached whichever ORCA's SCF fell into: for benzaldehyde that was not a function of the structure (the second gate's probe: 6 of 14 runs one state and 8 the other, 0.13 apart in f- at the oxygen, depending on a rotation, a displacement of 0.001 A or the embedding). The run now carries three more cation jobs that start from the neutral's orbitals with the electron taken from the HOMO-1, HOMO-2 and HOMO-3 (`%scf Rotate {a, b, 90, 1, 1} end`, the probe's procedure), reads f- from the lowest state found (the average of the states if the lowest level is degenerate: benzene's two e1g components differ by up to 0.10 in an atom's charge, and their mean is uniform over the six carbons to 0.001), and says when another state lies within 0.5 eV and how far its f- is.
- **Measured in a pilot, not a gate:** benzaldehyde through real ORCA on one geometry, four rotations of it and four copies displaced by 0.001 A: without the search 5 of the 8 perturbed runs gave the other state's f- (0.127 to 0.130 from the reference), with it the worst was 0.0021. The search does **not** make the report of the competing state reproducible (it appeared in the reference and in three of four rotations and in none of the displaced geometries, where every start relaxed into the lowest state), so the absence of a note is not evidence that no other state exists. It does not make the numbers match the published ones either: for benzaldehyde, anilinium and thiophene the published values belong to a state ABOVE the lowest, and the lowest is what is read.
- **New:** `chem/fukui_states.py` (the reading: the same state is one within 0.01 eV and 0.005 in every atom's charge, f- from the lowest, the window 0.5 eV) and `hole starts` in `chem/fukui_plan.py` (`searchable_holes`: a molecule with an element heavier than krypton, or with no valence orbital below its HOMO, gets none; the holes follow the N+1 state of a neutral species or a cation and precede the dianion of an anion, because ORCA ends a compound input at the first job that does not converge); `OrcaQuantumEngineProvider` reads the hole starts back from ORCA's echo of the input (a hole start's guess line says MOREAD like any other later job's); a result carries `cation_search`, `cation_states_found`, `cation_competing_ev`, `cation_degenerate_states` and `cation_note` in its provenance, and a run written without the search says so and what that cost benzaldehyde; a switch in Settings > Quantum chemistry ("Look for other states of the cation (three more ORCA jobs)", on by default, `FUKUI_CATION_SEARCH`); five real-ORCA fixtures (HCN, HCN with a hole job that cannot converge, benzaldehyde, benzene, water), `app/fukui_gate_3.py` (the third gate's panel and judge: 12 species, three decided arms) and `benchmarks/fukui_v3/` (`DESIGN.md`, `run_gate.py`, the pilot and its logs).
- **The third gate was run on 2026-10-18 and FAILED, on one run of 114, and the search ships anyway** (`benchmarks/fukui_v3/PREREGISTRATION.md` section 11, `artifacts/`). It asked three things of 12 molecules at B3LYP/6-31G*: whether f- is reproducible (R), whether the search finds what an exhaustive hole search to the HOMO-7 finds (C), and whether it loses a number the second gate's calculation reproduced (N). **C held** (no state within 0.5 eV missed in any of the 12), **N held** (all 27 numbers within 0.02, the largest 0.0067, and the 5 decided site statements), and **R failed by one run**: 113 of 114 perturbed runs (four rigid rotations and four 0.001 A displacements of every molecule, and three re-embeddings of six) agreed with their reference to 0.0057 or better, and anilinium's `embedding101` differed by 0.0133 against the limit of 0.01. A check made afterwards found that run is a different **rotamer of the NH3+ group** (a geometry, 1.4 meV away in energy), not a different cation state: the same two geometries differ by 0.0133 with the search off. The limit is not widened and R is not rerun. **The search stays on by default, with its switch, and the calculator stays experimental and hidden.** The gate also found a second molecule where one N-1 job is a draw: for acetophenone (a held-out molecule) the default job was on a state 0.092 eV above the lowest in 5 of 12 runs, for benzaldehyde in 3 of 12 (0.146 eV), for no other molecule. **The search roughly multiplies the time of a Fukui run by 2.5** (benzaldehyde 100 to 144 s with v2's three jobs against a median of 273 s, at 4 cores). New: `benchmarks/fukui_v3/anilinium_rotamer_check.py` and `anilinium_torsions.py` with their results in `artifacts/`; the drive script `benchmarks/visual/fukui_cation_search.json`.

### Naming: nuclides on suffix carbons and ureas, and the numbering of 2-substituted naphthoquinones
- Round 69 built a new population, a 13C or a 2H on one atom of every census molecule and of the ion populations. A nuclide on the carbon of a carboxamide, carboxylic acid, carbaldehyde or carbonitrile, or on a urea, thiourea or guanidine, was dropped (a labelled urea was a `NAMING ERROR`); it is cited before the suffix word now (`pyridine-4-(13C)carboxamide`, `benzene-1-(13C)carboxamide`, `N,N'-diethyl(13C)urea`, `N-methyl(N'-15N)urea`, D-317). A nuclide on the carbon an amide's nitrogen hangs on was cited a second time on the parent (D-318). Two wrong molecules came out of it: **plumbagin was `8-hydroxy-2-methylnaphthalene-1,4-dione`** (the curated 1,4-dihydronaphthalene numbered its benzo ring backwards, D-319), and a diester of two alkyls that differ only by a nuclide had no locants (D-320). A nuclide after a `hexadecahydro` prefix is placed where OPSIN reads it (D-321). Neutral 13C 488 -> 495 of 500 read back.

### Naming: the cation is the parent, and a chain carbanion beside another anion
- Round 68. An acyclic iminium, hydrazinium, nitrilium or phosphonium that is no part of the suffix group outranks an alcohol, acid or amide (P-41): `[(2-hydroxyphenyl)methylidene](phenyl)azanium`, not `2-[(phenylazaniumylidene)methyl]phenol`, whose `-ol` made OPSIN read a following counter-ion word as an ester (D-316; the salts that read back rose from 14,736 to 14,768 of 14,881). A chain carbanion beside a carboxylate takes the `-id-` infix a ring carbanion took in round 67 (`1-oxido-1-oxopentan-3-id-2,4-dione`, D-315).

### Derived scores can read the dipole's magnitude and five surface numbers
- **A score may name the Dipole Moment calculator's magnitude and five numbers of Molecular Surface Area (3D)**: the accessible area (1.4 Å probe), its polar and hydrophobic parts, and the van der Waals area and volume. They were text rounded by the decimal-places setting (`'361.31'`) and are now numbers; every line, label, unit and table cell a person sees is unchanged (`tests/test_dipole_typed.py` and `tests/test_surface_typed.py` hold them to a recording made before the change, over molecules whose conformer coordinates are frozen in a file). Each is measured on the conformer every calculation uses and its evidence names it. A structure of several fragments has none (a salt: metformin hydrochloride's dipole is 0.56 to 2.58 D over ten embeddings), as with the eight sizes.
- **The dipole is Gasteiger's, of a species with no net charge.** One fact label carries three charge models that differ by a factor of up to five on one molecule (aspirin 0.89 D from Gasteiger, 4.76 from EEM, 3.60 from QEq; the application's own benchmark error is 0.79, 1.79 and 1.69 D), and a charged species has no dipole of its own (acetate is 4.0 D about its centre of mass and 7.7 D about the centroid of its atoms). A result made another way is declined naming how. Only the magnitude is offered: the three components are the dipole in the conformer's own frame.
- **The accessible areas are of the default 1.4 Å probe, on the structure as it is.** Only the accessible area's label carries the probe, so the other numbers would silently change with it (aspirin's area is 7% lower at 1.2 Å and 24% higher at 2.0 Å), and the major microspecies is another structure under the same labels (acetic acid's ASA+ falls 29%). The van der Waals area and volume touch no probe and are read from a result made with any. ASA+ and ASA- stay out: they are the area of the atoms whose Gasteiger charge is above or below nothing (in a hydrocarbon ASA+ is exactly the hydrogens' surface; ASA- moves 40% across butanol's conformers where ASA moves 3%).
- **Two consequences to expect.** The store keeps one result per geometry, so running the dipole with EEM or the surface with another probe REPLACES the default result and a score has no number until the calculator is run again with its defaults. And a label may not equal, contain or be contained by an output's name, so a label containing "Dipole" is now refused.
- **New:** `ApprovedOutput.run_with`; `tests/test_dipole_typed.py` (34), `tests/test_surface_typed.py` (39), `tests/test_score_dipole_surface.py` (95) and one window test in `tests/test_main_window_scores.py`; `benchmarks/visual/score_dipole_surface.json` (VERDICT PASS, 21 assertions, with a failing control).

### Naming: the open items with a cause
- Round 67 took the open items of rounds 60 to 66 that had one. A neutral dithiocarbonimidate such as `CCSC(S)=NC` carried a visible `NAMING ERROR` inside its name; the N-methyl of the demoted imido is now cited (`{[(methylimino)(sulfanyl)methyl]sulfanyl}ethane`, D-309). Two cations in an ester are named by the substitutive route instead of refused (D-310, 13 ions per dication mode). An ammonium beside a nitro group and a hydroxyl is the aminium parent, so a salt's anion word no longer reads as an ester of the alcohol (D-311). A ring carbanion beside another anion takes the `-id-` infix (D-312) and a primed `-2'-id-` is read as an anion word (D-313): 14 dianions, betaines and zwitterions named. A zwitterion with an alkoxide and a carbamate beside NaCl was a wrong molecule (D-314). Dianions 277 of 280 named (was 268), dications and quat-dications 1926 of 1930 (was 1913), salts 14,736 of 14,881 (was 14,697).

### Derived scores can read the highest and lowest ring HOMA, from an ORCA geometry only
- **The Aromaticity (HOMA) report ends with two lines, `Highest HOMA of any ring` and `Lowest HOMA of any ring`, and a score may name them.** Each is one ring's own value over the smallest set of rings and is never a sum or a mean (the report still declines a total); they are equal for one ring, and both read "not available" when any ring has no value, so "the highest" can never quietly leave a ring out. Each was reproduced from Krygowski's table and the conformer's bond lengths by a route that shares no code with the producer, on molecules with two to three rings (indole, caffeine, naphthalene, a phenyl-quinone).
- **A score reads them only from a conformer ORCA optimised.** HOMA reads bond lengths, and a force-field conformer's are the force field's own. Measured with real ORCA: naphthalene's rings are 0.942 on the MMFF94 conformer and 0.660, 0.768 and 0.739 at HF/STO-3G, HF/def2-SVP and B3LYP/def2-SVP; azulene's 0.220 and 0.136 against 0.498 and 0.254. A result on any other conformer is declined with the reason and the cure (`optimise the molecule in ORCA, then run it again`), and one whose record does not say what made its geometry is declined as unknown. Any ORCA level is accepted and named: the evidence reads `ORCA-optimised at B3LYP def2-SVP`, for these two and now also for the shape descriptors and the sizes on an ORCA conformer. HOMA is not recomputed by itself, so after an ORCA geometry lands the old number is refused as measured for an earlier geometry until the calculator is run again.
- **New:** `ApprovedOutput.needs_quantum_geometry`; `geometry_provenance` records `input_conformer_method` and `input_level_of_theory`; 46 tests in `tests/test_score_homa.py` and one in `tests/test_main_window_scores.py`; `benchmarks/visual/score_homa.json` (real ORCA, indole, HF STO-3G, VERDICT PASS with a failing control).

### Naming: salts keep the charge of their organic ion
- Round 66 names salts, a population the earlier rounds never built (every census ion paired with a counter-ion: 14,881 salts, 14,697 read back, the rest OPSIN artifacts or the known tails). A protonated amidine or nitrile beside a chloride was named as the NEUTRAL compound plus `chloride` (a different substance; the charge guard judged a single fragment and the salt path asked for the cation form only where a suffix could carry the charge). Each charged fragment of a salt is now judged by the guard (a zwitterion by polarity) and, when it fails, named the way it is named alone (D-306). An anilide beside a ketone, an amide or a ring amine, refused for lack of an `-aminide` name, is the `azanidyl` prefix (D-307, 135 refusals). The guard counted `oxalate` as one anion for two carboxylates, so `disodium oxalate` would have been refused; it counts for two (D-308).

### Naming: a ring-cation acyl on an amide anion
- Round 65 took 52 of the 56 refusals the betaine population had left. An amide anion whose acyl group carries a ring cation (`O=C([N-]C)c1cc[nH+]cc1`) was refused: the acyl is named from its acid, and the acid of a ring cation was named neutral by the plan search, so the acyl was `pyridine-4-carbonyl` and the cation was gone. The acid is named as a cation and that name becomes the acyl, `methyl(pyridin-1-ium-4-carbonyl)azanide`, which OPSIN reads (D-305). Betaines named 1465 of 1523 became 1518, zwitterions 1466 became 1519.

### Derived scores can read eight of Geometry Analysis's sizes, and a salt has none
- **A score may now name Geometry Analysis's largest and mean radius from the centroid, its smallest and largest projection area, the radius of the circle round each of those two shadows, and the size along each of those two views.** Each is measured on the conformer every calculation uses (the one the shape descriptors read) and its evidence names it. Each of the eight was reproduced by a route that shares no code with the producer (numpy over the atom positions; a raster of the union of Bondi circles at the direction the calculator reports; the smallest circle round the atoms' circles by a constrained minimisation; the extent along that direction; and a sweep of other directions that finds none smaller or larger). Left out by decision: the smallest radius from the centroid (zero when the centroid is on an atom, and the least stable size across the conformers of one molecule) and the three force-field energies (an absolute energy has no meaning between molecules, and after a real ORCA optimisation of butanol MMFF94 moved from -1.85 to -0.15 kcal/mol while UFF rose and Dreiding fell).
- **A number is read only when it was measured on the stored conformer as it is.** Geometry Analysis can measure the lowest of several conformers it generates, or a copy it relaxed, or scale its radii; its record says which (`input_geometry` against `measured_geometry`, and `radius_scale`), and a score refuses such a result naming the setting, so a run with other settings gives no number until the calculator is run again with its defaults (the store keeps one Geometry Analysis result per geometry, and the latest run replaces the earlier). A result whose record does not say is refused as unknown.
- **A structure of several fragments has no size.** Geometry Analysis measures the whole structure and the embedder packs the fragments together at an arbitrary offset (all five multi-fragment census structures carry its own "every figure is smaller than the true one" caveat), so a score declines it, from the result's own record (`input_fragments`, stamped with the conformer by `geometry_provenance` and now also on the project table's calculator cells), in Results, the table and the assistant alike. The ten shape descriptors are not asked: they are computed on the ChEMBL parent compound (metformin hydrochloride's is metformin's) and the producer refuses a mixture with no single parent.
- **New state `not_applicable`** for an input a score declines to read, with a note that says why; the assistant is told what it means. `list_score_outputs` has a budget of 20000 characters (it was 16000: 59 outputs took 14,249).

### Naming: a lactam anion beside an acid anion
- Round 64 named the pyroglutamate-type ions: a lactam's ring `[N-]` beside a carboxylate (the dianion population's biggest refusal class) was refused because the `-N-id-` infix of rounds 59 and 60 was written only for an aromatic `[n-]` and a lactam substituent. `3-methyl-5-oxopyrrolidin-1-id-2-carboxylate` is the name OPSIN reads; it is cited when it is the one ring anion, and two ring anions with a lactam stay refused (the multiplied `-ide` after the suffixes is unreadable) (D-303). Round 63's ylide test took a nitro group's `N+` beside a carbon acid for an ylide cation and refused `...-5-nitro-...-5-ide`; the nitro group is charge-separated and neutral (D-304). Dianions named 246 of 280 became 268, betaines 1436 of 1523 became 1465, zwitterions 1437 became 1466.

### Derived scores can read the ten shape descriptors, from the conformer every calculation uses
- **A score may now name the radius of gyration, the plane of best fit, the asphericity, the spherocity index, the two normalised principal-moment ratios (NPR1, NPR2), the three principal moments of inertia and the inertial shape factor.** They are measured on a conformer, so a score reads them from the one every calculation already gets (the newest ORCA-optimized geometry, otherwise the lowest force-field energy), and its evidence says which: `computed on conformer 1 (id 1a2b3c4d, MMFF94/UFF energy -12.35 kcal/mol)`. A molecule with no conformer says `it needs a conformer`; after you generate again or an ORCA geometry lands, the old number is refused as `calculated for an earlier geometry of this molecule` until the descriptors are measured again (they are, by themselves) and the score then follows the new geometry. The project table stamps each geometry cell with the conformer its run measured, and stays a snapshot.
- **Four of the ten had no unit although they are not dimensionless, and now declare the true one.** Measured: the three principal moments reproduce an inertia tensor built by hand from the atomic masses and the coordinates to six digits (amu·Å²), and the inertial shape factor is pm2/(pm1·pm3) (1/(amu·Å²)). They showed a bare number, and a score over one would have passed the unit check while a moment of inertia was added to a ratio. The score language gained the symbol `amu` (unrelated to `g/mol`, like every symbol: nothing converts). A project saved before this has those four dropped when it is opened and measured again when the molecule is selected.
- **The assistant** is told which input an output is read from and which conformer a shape input came from; `list_score_outputs` has a budget of its own (16000 characters), because 51 outputs no longer fit the general 12000 and the last rows were being dropped.
- **New:** 38 tests in `tests/test_score_geometry.py` and three in `tests/test_main_window_scores.py`; 27 mutants, all caught; `benchmarks/visual/score_geometry.json` (real ORCA, VERDICT PASS, with two failing controls). The drive's `score_results` takes `remember`, `differs_from`, `same_as` and `evidence_excludes`.

### Naming: a guanidinium, an amidinium or a carbon acid beside another charge
- Round 63 took the refusals round 62 left. Three charge classifiers claimed their motif only when it was the molecule's ONLY charge, so any second charge made the whole molecule refuse: arginine drawn as the zwitterion (a guanidinium, an ammonium and a carboxylate) was refused. A guanidinium or amidinium beside another charge now goes to the plan search, the guanidinium a `(diaminomethylidene)azaniumyl` prefix and the amidinium's `=[NH2+]` an `azaniumylidene` (D-299, D-300: `(2S)-2-azaniumyl-5-[(diaminomethylidene)azaniumyl]pentanoate`); an O-protonated amide on a ring nitrogen is no neutral `morpholine-4-carbonyl` (D-301); a carbon acid beside a cation, refused in all 57 such ions, is named (D-302: `6-azaniumyl-2,4-dioxohexan-3-ide`). Dications named 1877 of 1930 became 1913, trications 602 of 631 became 629, zwitterions 1365 of 1523 became 1437.

### Generate Conformers can also ORCA-optimize the lowest-energy conformer (off by default)
- **A checkbox in the Generate Conformers window: "Also ORCA-optimize the lowest-energy conformer."** Ticked, once the new set is installed the Quantum Chemistry panel's own Run is pressed on the conformer of that set with the lowest force-field energy, as a geometry optimization with the method, basis, charge and multiplicity the panel shows at that moment (the window names them beside the box; with ORCA not set up the box is greyed with the reason). The result takes that conformer's place in its slot, exactly as an optimization started by hand does, and the viewer lands on it. It is an ordinary ORCA job: it is in the Jobs panel, which can cancel it, and nothing asks again before it starts. **Settings > Conformers > Start the Generate Conformers window with "Also ORCA-optimize the lowest-energy conformer" ticked** (off) sets where the checkbox begins.
- *Lowest* is among the conformers just generated, never `canonical_conformer`: an ORCA geometry kept from an earlier run has no force-field energy and is the one that function prefers, so choosing by it would optimize the geometry that is already optimized. If the job cannot start (the panel is running something, ORCA unset since the window opened) the conformers are installed anyway and the status bar says why.
- The request travels with the set it belongs to (`ConformersReady.optimize_lowest`, from `ConformerService.request_conformers(optimize_lowest=)`), so the answer cannot change between asking and the conformers arriving. `QuantumChemistryPanel.start_optimization` is `prepare_optimization` plus the panel's own Run handler, so its checks, structure identity and slot are a pressed Run's.

### ORCA optimize a conformer you choose: a button in the 3D viewer, a Tools entry, a Conformer box, and a badge
- **An ORCA optimization can run on any conformer, not only the one every calculation uses.** The Quantum Chemistry panel has a **Conformer** box (Automatic, or a numbered conformer, each with its energy or its ORCA level; it applies to every single calculation, and is greyed while averaging over the conformers), the 3D viewer has an **ORCA optimize** button that points the panel at the conformer on screen (in the gallery, the cell you clicked), and **Tools > ORCA Geometry Optimization...** does the same from the menu. All three only SET THE PANEL UP (the conformer, Geometry Optimization, averaging off) and start nothing; Run is still pressed there. The job is submitted with that conformer's own identity and slot, so the result replaces it in ITS slot: measured in the real window on the second conformer of ethanol, the list went `[force field, force field]` to `[force field, orca_opt]`, the viewer landed on 2/2, Details says "number 2", and Undo and Redo put the same objects back. The box is greyed while averaging over the conformers.
- **A calculation other than an optimization, run on a conformer that is not the one every calculation uses, says where it went.** Measured: such a result shows in Properties right after the run and is NOT replayed when the molecule is selected again (a stored result is replayed only while its input is still the canonical conformer), though the run stays in the Quantum Chemistry panel's history. The panel's result now ends with "Computed on conformer 3, not the one every calculation uses (conformer 2)..." so it is not a surprise; an optimization carries no such note because its result replaces its source.
- **A molecule that holds an ORCA geometry says so**, in the Project Explorer row (`Ethanol  [ORCA-optimized]`, hover for the level) and under the name in the Properties header (`ORCA-optimized geometry (HF STO-3G)`). Neither is part of the stored name (a rename hands the chrome back), and both follow an ORCA geometry landing, being undone, and the conformers being generated again.
- `resolve_conformer_input` gives ANY conformer the validation the canonical one always had (it must parse and be 3D, else the drawing, and the result says which it was); `resolve_calculation_input` now goes through it, with its fingerprints unchanged.

### Naming: a protonated carbonyl beside another cation is cited as what it is
- Round 62 took the largest class of refusals the pair populations had left: an O- or S-protonated amide, ester, acid or ketone beside a second cation (786 of 1930 dications). The engine named the carbonyl with the neutral prefix (`oxo`, `ethoxycarbonyl`) and the guard refused the name for the cation it had lost. The fallback now names the atom it has, `oxidaniumylidene` or `sulfaniumylidene`, where it stands (D-295); an O-protonated ester is no `alkoxycarbonyl` (D-296, `2-[ethoxy(oxidaniumylidene)methyl]anilinium`); the prefix is bracketed on a one-carbon parent (D-297) and a multiplied one is `bis(oxidaniumylidene)` (D-298). Dications named: 1143 of 1930 became 1877.

### Docs: a plain-language guide to derived scores, a tour of what was built, and a sweep of stale claims
- **The Derived Scores topic of the guide now starts with what a score is for and a worked example** (aspirin, ethanol and caffeine, from an empty project to a sorted column), in the in-app Help window. The example is a committed script driven through the real window
  (`benchmarks/visual/scores_walkthrough.json`, 9 assertions), so every number in it is the application's own; writing it showed that "Run selected" needs a calculator ticked and that the table is empty until the run has finished.
- **`docs/WHATS_NEW.md` is a dated tour** of the assistant's calculator bridge, the ORCA-optimised geometry rule, the Lewis pairing recipe and derived scores: what each is for, where it is in the application, what it does not do, and what is not built.
- **The README had no row for any of them**; it has rows for derived scores, the assistant and the Lewis pairing now, and two "does not" rows. **The docs index left out 15 of the documents in the directory**; it lists them all.
- **Stale claims fixed:** the ROADMAP said Phase 2 was "designed and not built", `RECIPES_DESIGN.md` said "Nothing in this document is built", the derived scores record's status stopped at slice 3 and the bridge record described five tools where there are eight. The architecture
  document gained a section on where scores, recipes and the bridge sit, and the scientific limitations a section on derived scores.
- **Geometry-based derived scores are decided and not built:** a score will read the conformer every calculation already gets, and the first outputs will be the ten shape descriptors. The record is in `docs/DERIVED_SCORES_DESIGN.md`; the build is the next pull request.

### ORCA-optimized conformers: they land in their slot, the 3D viewer shows and marks them, and regenerating keeps them
- **An ORCA geometry optimization replaces the conformer it was run on, in its slot, instead of being appended as conformer N+1.** Measured before the change: the 3D viewer stayed on conformer 1 (a force-field geometry) while every later calculation ran on the optimized one, "Use in 2D Editor" adopted what was on screen, so it handed the editor the wrong geometry, and generating conformers again deleted the optimized one without a word. Now 7 of 20 stays 7 of 20 and the viewer lands on it; Undo puts the same original object back; a result with no single source (a Boltzmann run's lowest conformer) or whose source was regenerated away is appended and shown instead. `ConformersChanged` gained `show_conformer_id`.
- **The marker is in the label, wherever you step:** `Conformer 7/20 - ORCA optimized (HF STO-3G)` in the single view, `7 - ORCA` in a gallery cell (never a force-field-relative energy, which it does not have). The conformer's provenance now records the run's method and basis (merged into the engine's own keys) and which conformer it was optimized from and that conformer's number when Run was pressed (carried from the panel with the job, so a regeneration that moves the source while ORCA runs cannot change it); **Details** shows them, and says *not recorded* for an older project.
- **Settings > Conformers > Keep ORCA-optimized conformers when generating conformers again** (on by default). The kept geometries follow the new conformers; "off" replaces everything as before; Undo restores the previous set; a structure edit still clears every conformer.
- **Fixed, pre-existing: a quantum job that finished after its molecule's structure was edited installed the old structure's geometry and showed its numbers as current.** Nothing cancels a job on an edit. The submission's canonical SMILES is now carried on the result and compared with the molecule's at landing (`chem.isotopes.same_structure`, which shares one isotope rule with the editor's own conformer invalidation): on a mismatch no conformer is added or replaced, the numbers are not published for the molecule, the status bar says why, and the finished run stays in the history. It does not depend on `ConformersInvalidated`, which is only published when there are conformers to clear.

### Naming: the azanidyl prefix and four ways the charge guard let a charge go
- Round 61 widened the pair populations to the sites round 60 added (an alkoxide, an anilide NH, the oxygens of an ester, an acid, an aldehyde, an ether and an alcohol). An aryl `[NH-]` beside another anion was the prefix `azanide`, which OPSIN cannot read; it is `azanidyl` (D-291). The charge guard let charges go in four ways, each turning into a refusal now: a nitro carbon acid's `[c-][N+](=O)[O-]` was dropped as a dipole although it is one anion (D-292); the multiplier pattern took `dihydropyrido`, `pentanamido`, `pyridinium` and an ester's `dichloroacetate` for multiplied ion words, so a name citing one cation counted several and a protonated ester or acid beside another cation passed with its charge gone, and `pyrido` was an `oxido` (D-293); and an O-protonated ester beside a ketone was named with the ketone's `oxidaniumylidene` (D-294).

### Naming: O-alkylated carbonyls, fused azolides, the acid anion as parent, and a diacid that lost its acid
- Round 60 closed round 59's open list and widened the ion populations again (an alkoxide, an anilide, and the oxygens of an ester, an acid, an aldehyde, an ether and an alcohol). An O-, S- or Se-alkylated amide or ketone beside another charge was a visible `NAMING ERROR` inside the name (about 120 ions) and is now `(methyloxidaniumylidene)`, `(methylsulfaniumylidene)`, `(methylselaniumylidene)`; an S-protonated one is `sulfaniumylidene` (D-285). A fused azolide (`pyrano[2,3-c]pyrazole`'s `[n-]`) or a ring lactam anion as a substituent had no plan (21 ions) and takes the `-N-id-` infix (D-286). With an acid anion AND a junior anion (an azolide, an amide's `[N-]`) the junior anion was the parent and the carboxylate a prefix; the acid anion is senior (D-287, `4-(1H-pyrazol-1-id-3-yl)benzoate`). An aryl amine anion beside a nitro group is `4-nitrobenzen-1-aminide` (D-288). A diacid monoamide on an aminium or oxidanium parent lost its acid (`benzene-1,2-dicarboxamido`, unreadable) and is `[(2-carboxyphenyl)(oxo)methyl]amino` (D-289). A carved branch with more than one stereo centre keeps the whole molecule's labels, and an azolide is labelled on its neutral view because RDKit reads `[n-]` with other duplicate atoms than OPSIN and the book (D-290, a wrong spiro label).

### Derived scores: ten of the topology counts can be read
- **Ten of the Topology Analysis report's counts are numbers now, and a score may read them** (the 32nd to 41st approved outputs, all plain numbers): the bond count, the cyclomatic number, the ring atom and ring bond counts, the chain atom and chain
  bond counts, the carbo, hetero and fused ring counts and the asymmetric atom count, each an exact integer. The report's lines, labels, units and table-cell text do not move (the recording made before the indices were typed holds them). Left out,
  each for a measured reason: the atom, ring, rotatable-bond and chiral-centre counts are the always-on properties under other labels (identical on all 34 molecules compared); the ring sizes read 0 when there is no ring; and the aromatic, aliphatic and
  heteroaromatic ring counts test atoms for aromaticity, which is not RDKit's count.
- **The cyclomatic number and the asymmetric atom count share an endpoint tag with the ring count and the stereocentre count.** They are identical to those always-on properties on every census row, so a formula can read either of a pair and never both;
  they are still offered because they differ on cages (cubane: 5 independent cycles against 6 rings, and 0 asymmetric atoms against 8 stereocentres).
- **The assistant's list of score outputs no longer drops the last one.** `list_score_outputs` stopped at 40 rows, and the 41st approved output (the polar surface area, last by id) fell off the model's list with only a `left_out_for_length` to say so. The
  list has its own limit now, and a test goes red when the whole list stops fitting the assistant's reply budget with room to spare (it holds about 55 outputs).

### Derived scores: the aromatic ring count can be read
- **The BBB Score Descriptors calculator's aromatic ring count is a number now, and a score may read it** (the 31st approved output, a plain number). It is RDKit's count, an exact integer, and only for the default answer: the
  major-microspecies option counts another structure's rings under the same label, so a score over it has no number then and says why. The report's lines, labels, units and table-cell text do not move (a recording made before the change,
  119 observations over 17 molecules and seven ways of asking, holds them). The report's other numbers are not offered: the heavy atoms and TPSA are always-on descriptors already, MWHBN has a unit the score language cannot write, and the
  pKa line belongs to an optional tool.
- **Topology Analysis's aromatic ring count is not the same number, and its docstring said it was.** It filters the rings to those whose atoms are all aromatic; RDKit's count wants the ring's bonds aromatic. They differ on biphenylene (3 against 2)
  and azulene (2 against 0) and agree on the other 23 molecules measured. The docstring now says what the code does; no line moved.

### Naming: azolide anions, onium prefixes, and a charge guard that counted words for charges
- Round 59 widened the ion populations to sites no earlier round changed (N-oxide O, selenium, phosphine oxide, boronic and phosphinic acids, an O-protonated carbonyl beside another ion) and to three charges. A pyrazole or imidazole ANION beside a second ion was named with its substituent on a nitrogen (`1-(carboxylatomethyl)-1H-pyrazol-2-ide` for the 5-substituted pyrazol-1-ide: the numbering filter read the `[n-]` as a bare `=N-`), and as a substituent it had no `-id-` infix (D-278). A protonated thioether or ether beside another ion lost its charge as an ether prefix (D-279). The charge guard grouped a sulfonium and a pyridinium nitrogen as one centre, took `hexanoate` for a multiplier, let a multiplied word switch the count off, and took an ester's `ate` for an anion in a zwitterion (D-280); a ring cation beside a prefix-only anion lost its `-ium` (D-281); an O-protonated carbonyl was a neutral `oxo` (D-282); a sulfanium took the suffix of the group beside it (D-283); and a carved branch's lone stereo centre could carry the wrong CIP label (D-284). Anions 1123 of 1123 clean, census 1994 of 2000 exact (the other six are OPSIN artifacts).

### Derived scores: the topology indices can be read
- **Eight of the Topology Analysis calculator's numbers are numbers now, and a score may read them** (the 23rd to 30th approved outputs, all dimensionless): the Wiener, hyper-Wiener, Harary, Randić, Balaban J, Szeged and Platt indices and the Wiener polarity
  number, each of the molecular graph without hydrogens. Their lines carried the text they show (`'6.11'`), which a score must not rest on, so the calculator now hands over the number itself; the lines, labels, units and the project table's cell
  text do not move (a recording made before the change, 132 observations over 22 molecules and six ways of asking, holds them), and the table's cell and exports now carry the unrounded number. The report's counts (atoms, bonds, rings, rotatable bonds,
  stereocentres) stay text and are not offered. A score reads the drawing's graph and never a conformer's: aspirin's Wiener index is 246 as drawn and 850 over a conformer's explicit hydrogens.
- **The calculator's description no longer says the Szeged index exceeds the Wiener index on any cyclic graph.** The two are equal where every ring is a triangle (cyclopropane, oxirane, aziridine and spiropentane measured) and Szeged was larger on every molecule
  with a ring of four or more atoms that was measured; found by the test that asserted the old sentence on cyclopropane.

### Naming: carbon acids, a guard that mistook an ester for an anion, and a cation fused with a suffix
- The anion population gained the first CARBON acids (the CH between two carbonyls or two nitriles), enols, hydroxylamines, sultams and carbamates. A stabilised carbanion on a ring was named as the neutral compound
  (`1,3-diazinane-2,4,6-trione` for the barbiturate carbanion) or refused; it is `2,4,6-trioxo-1,3-diazinan-5-ide`, `1,3-dioxo-2,3-dihydro-1H-inden-2-ide` (D-275). The charge guard took an ester's `...butanoate` for an anion
  word, so a carbanion beside a ring nitrogen was named as its neutral ester and passed (D-276). A cation parent hydride fused with a suffix (`dimethylsulfaniumcarboximidamide`) is refused, and a thiosulfonate S-oxide
  cation is named as its sulfonium (D-277). The census is unchanged at 1993 exact.

### Derived scores: the polarizability can be read
- **The Polarizability calculator's default answer is a number now, and a score may read it** (`Å^3`; the 22nd approved output). Its first line carried the text it shows (`'18.11'`), which a score must not rest on, so the calculator now hands over
  the number itself; the lines, labels, units and the project table's cell text do not move (a recording made before the change, 91 observations over a panel and every way of asking, holds them), and the table's cell and exports now carry the
  unrounded number. **Only the default answer is typed** (the additive Jensen scheme on the drawing): Miller's two methods and the major-microspecies option are a different estimator or a different structure under the same id and label, so a score
  over the polarizability has no number after one of those is run, and its reason now says why instead of naming a Python type.

### Derived scores: the Batch panel's own table shows them too
- **Your scores are columns of the Batch panel's table**, as they already were in the Results dock's project table: the first after the molecule's name, labelled "(user-defined, unvalidated)", worked out from that table's own
  cells, named under the table when a score's inputs were not in the run, in its CSV and report, and following a definition you define, edit or remove without another run. Until now the same run showed a score in one
  table and not the other.

### Naming: the multi-charge ions that were still refused, and two more population modes
- `tools/naming_ion_populations.py` gained `betaine` (an N-methylated base beside a deprotonated acid) and `quat_dication`. An acylsulfonamide anion beside a cation, which the round 55 guard refused, is
  `carbamoyl[4-(1,3-thiazol-3-ium-2-yl)benzene-1-sulfonyl]azanide` (D-271); a sulfonamide or amide anion cited as a prefix because another anion is the parent is `4-[(carbamoylazanidyl)sulfonyl]benzen-1-olate`
  (D-272); a protonated amidoxime beside a second cation is `...(hydroxyazaniumylidene)methyl...piperazin-1-ium` (D-273); an O-protonated N-acyl urea or thiourea is named, `[1-(anilinomethanethioylamino)butylidene]oxidanium`
  (D-274). Every multi-charge population is now clean apart from 2 visible refusals (an O-methylated sulfoxide on S-S or S-P).

### Derived scores: tick what they read
- **Presets > Tick what my scores read (N)** in Properties (shown when the project has scores): ticks the calculators your scores read and adds the always-on properties they read to a project run, **on top of what you had
  ticked**, so the run gives every score a column. It never unticks or narrows anything; a calculator the launcher is not offering is named and left unticked; and scores that read only always-on properties are told that
  Run selected still needs a calculator ticked. Until now the only help was the note under the table, after the run.
- **The status line beside Run selected shows its whole text on hover.** It is one line and clips; the sentence worth reading (what a run left out) was the part that was cut off.

### Naming: two anions in one molecule, a charge guard that counts centres, and a ketone ring cation with a cation suffix
- A second anionic nitrogen is cited as an `azanidyl` prefix, `4-(acetylazanidyl)benzen-1-olate` (it was a `NAMING ERROR`, and a sulfonamide anion beside a phenolate was `[N-(4-oxidophenyl)sulfamoyl]methane`
  with the sulfonamide's charge silently dropped) (D-268). The charge guard compared WORDS with polarity, not centres; it now needs as many ion words as the molecule has centres of that polarity unless
  the name multiplies an ion word (`dioxido`, `bis(aminium)`, `diium`), so a protonated amidoxime beside a second cation, which lost its charge, is refused (D-269). A ketone ring cation that carries a cation
  suffix is `7-methyl-4-oxo-4H-pyrido[1,2-a]pyrimidin-1-ium-2-aminium`, not the unreadable `...-4-on-1-ium-2-aminium` (D-270). All six ion populations are now clean except for 25 visible refusals
  (O-acylated isothioureas, O-methylated sulfoxides on S-S or S-P, two amidoxime dications) and the bis-dioxolopyran OPSIN limit.

### Derived scores, slice 4d: the assistant can propose a score, and only a person can save one
- **Two new assistant tools:** `list_score_outputs` (what a score's formula may read) and `propose_score`. A proposal is checked by exactly the rules a score you typed meets, and if it passes **a card appears in the
  assistant's panel** with the formula, what each input reads, the declared unit, what it gives for the selected molecule, and who it will say wrote it. **Nothing is saved unless you press Approve**; Cancel saves nothing; the
  assistant is told what you decided with your next message. An approved score is saved as any other, with the owner "AI assistant (you approved it)", and you can change it in Tools > Derived Scores.
- **A refused request** comes back to the assistant in the request's own terms (the field, the rule, the place in the formula) and shows nothing to you. A request cannot name an owner, an id, a policy or a default; a label
  cannot read like a calculator's name; at most five proposals wait; and a proposal made in another project is never saved. There is no tool or handle call that approves one.
- This **amends decision 9** of `docs/DERIVED_SCORES_DESIGN.md` (the assistant cannot author a definition) to: the assistant can propose one and cannot save one; the design record states the residual risk.
- Real-window check `benchmarks/visual/ai_score_proposals.json` (9 assertions; `ai_card` takes `"card": "score"`). Mutation-checked: 120 mutants, 101 caught first time; the real gaps found have tests, one is equivalent.

### Naming: three new ion populations (zwitterions, dianions, dications), and what they found
- `tools/naming_ion_populations.py` now also changes TWO sites of one census molecule: `zwitterion` (an acid deprotonated and a base protonated), `dianion` and `dication`. A net-neutral ion was never judged
  by the charge guard at all, which looked only at the net charge. It judges each polarity now (a bonded + and - pair, the isocyanide `[N+]#[C-]` or `[Cl+]([O-])O`, is one dipole and not two ions), so an
  acylsulfonamide anion beside a thiazolium, named with the anion dropped, is refused (D-267). A cationic ring in a ring-nitrogen amide was `4-methylpiperazin-4-iume-1-carbonyl`, unreadable; it is
  `4-ium-1-carbonyl` (D-265). A cationic curated ketone ring in a substituent put `ium` after the ketone (`...-4-on-1-ium-2-yl`); it goes before it (D-266).
  Still open and recorded: two anions in one molecule where the second anion's prefix cannot be named, and a cationic ketone ring that also carries an aminium suffix.

### Derived scores, slice 4c: a default for an input nobody calculated
- **A score may declare a default for an input** (a box beside the input in Tools > Derived Scores). It is used only when that input was **never calculated** for the molecule: an input that was calculated and refused, failed,
  belongs to an earlier structure or carries another unit still refuses the score, and a score worked out from defaults alone is refused. It is the second `on_missing` policy the design record allowed only with a reason in
  writing (`docs/DERIVED_SCORES_DESIGN.md` sections 7 and 11).
- **A number that used a default says so wherever it is shown:** Results ("0.4775 (default used for ob)", the input named in the evidence and the limitations); the project table (a `*` on the cell, a hover naming the input,
  and a companion column listing the inputs a default stood in for, so the exported CSV carries it); the assistant (`computed_with_defaults`, `defaults_used`); and the window's own preview.
- **No change for any score that declares none:** such a definition is byte-for-byte what an earlier build wrote, with the digest it always had. A definition with a default is format 2; a build that reads only format 1 keeps it
  and writes it back unchanged.
- Real-window check `benchmarks/visual/score_defaults.json` (11 assertions, three shots). It found that a refused answer said it had used a default though it had no number. Mutation-checked: 102 mutants, 94 caught first time; the seven real gaps found have tests and one was an equivalent guard, removed.

### Naming: the limitations rounds 50 to 53 left open, and three silent wrong molecules found on the way
- A thioamide N-prefix beside a second acid had its O and S swapped, `[hydroxy(thioxo)methyl]acetamido` (D-256); a prefix cut off a stereo centre lost its ring double bond because the centre's hydrogen left a
  radical, `acetyl(oxan-3-yl)azanide` for a dihydropyran (D-258); the CIP descriptor of the attachment atom of a prefix on an azanide was dropped (D-259). O-protonated and O-alkylated ureas are named,
  `(diaminomethylidene)oxidanium` (D-257); a lactam anion named with a ketone suffix reads `3,4-dihydroquinolin-1-id-2(1H)-one` (D-260); an amidinium beside two or more acids is named (D-261); an
  amidoxime anion is `1-[1-(oxidoimino)ethyl]pyrrolidine` (D-262); the N-acyl isothiourea thiolate no longer claims its carbonyl oxygen twice (D-263); an amide or hydrazide anion beside a cation is named
  with the anion as the parent (D-264). The census is unchanged at 1993 exact; anions 1044 of 1046, cations 2061 of 2081 (12 refusals), quaternary 2074 of 2081, no wrong name in any population.
  Still open: two anions in one molecule beside a cation, and the book's `methoxycarbonyl` for an N-acyl sulfonamidate.

### Naming: nitrilium cations with a heteroatom, O-protonated sulfoxides, and an acyl prefix that dropped its free acid
- A nitrilium whose group holds a hydroxy, amino or halogen was refused (the plan search named the neutral nitrile); it is the cation with an `ylidyne` prefix, `[(4-hydroxyphenyl)methylidyne]azanium` (D-253).
  An acyclic O-protonated or O-alkylated sulfoxide is named as a hydroxy- or alkoxysulfanium, `hydroxydi(methyl)sulfanium` (D-254). An acyl PREFIX whose fragment also held a second acid became a diacyl
  group, `4-propanedioylanilinium`, a different molecule with no refusal; it is `4-(2-carboxy-1-oxoethyl)anilinium` (D-255, the sibling of round 52's D-250, in the engine's generic acyl substituent).
  The census is unchanged at 1993 exact; the cation population is down to 27 refusals (from 108) and the quaternary to 14, with no wrong names in either.

### Derived scores, slice 4b: no unit conversion is needed yet, and a test now says when one is
- **Measured, not built.** The 21 approved outputs carry six units; the only quantity offered in two is the solubility (`mg/mL` and `mol/L`), both of one endpoint, so no formula can name both and converting between them
  would need the molecule's molar mass. The conversion table stays empty. `tests/test_score_outputs.py` now makes every unit say what it measures and turns red if outputs of different endpoints ever offer one quantity in two
  units, which is when an entry (or a written reason not to) is owed. Design record section 4.

### Derived scores, slice 4a: the assistant can read the scores a person defined, and cannot write one
- **A new assistant tool, `read_scores`** (the sixth), returns the project's user-defined scores worked out for the molecule selected when the message was sent: each with its label (always ending "(user-defined, unvalidated)"),
  formula, declared unit and every input with the state it was read in, and a value **only when every input was read from the molecule's current results**. A score with an input nobody calculated, that was calculated for an earlier
  structure or that a calculator declined comes back as a refusal naming the input, with no number, and the tool tells the model never to supply one or treat it as zero. A score is not a stored result, so `read_results` never showed one.
- **The definitions are frozen with the results at Send**: a formula edited, a score removed or a calculator finished while the reply streams changes nothing about what the turn reads. The model cannot name another molecule, and
  **there is no tool or handle call that creates, edits or deletes a score**; it may suggest formula text for a person to enter in Tools > Derived Scores. A score's owner and note are never sent.
- **What leaves the machine changed**, and the note under the conversation says so: a remote provider sees a score's name and formula when the assistant reads it.
- Real-window check `benchmarks/visual/ai_scores.json` (10 assertions; new `ai_expect` key `tool_results_exclude`). Design record: `docs/DERIVED_SCORES_DESIGN.md`, "4a as built". Mutation-checked: 91 mutants, 79 caught first time; the nine real gaps found have tests and one is equivalent.

### Derived scores, slice 3c: a score is a column of the project table
- **The scores a person defined are the first columns of the Results dock's project table**, labelled `<label> (user-defined, unvalidated)`, with the number each formula gives for each row. A score is computed when the table is
  shown, from the table's own cells, by the rule the Results reader uses, and never run or stored: a score defined, edited or removed changes the table at once, without another run. The CSV carries the suffix in its header and
  the number whole, the report's methods section says what the column is, and the analytics see it as any other numeric column. A row whose input failed, was refused or was not computed shows a dash and says which on hover.
  A score whose inputs the run did not compute has no column; the table says which score and what it reads.
- **Safe because of #330, and held there by a test:** every approved output is read both from a real batch run and from the Results reader's stored results for a molecule that has a conformer, and the two must agree. It found
  that a calculator which declined had only a placeholder column, now read as the refusal it is. The table drive found the score columns off the dock's right edge (they are first now) and that editing a score through its window
  stored lists that made Results unable to read it (`ScoreService.update` stores what `create` does). New drive step `table_scores`, `benchmarks/visual/score_table.json` (12 assertions, 3 shots).

### A conformer that lands while an earlier drawing run is still running now wins
- **The other order of the race the next entry closes.** A selection with no conformer dispatches a drawing run that owns the ten shape descriptors and will publish "Needs a 3D conformer" for them; if the conformer lands
  first, the geometry run (ten descriptors) usually finishes first and the late refusal beat its values. Measured on the real pool with the conformer landing 0-10 ms after the selection (random delay): 263 of 300 runs on
  aspirin and 235 of 300 on C12E6 ended FAILED; with this change 300 of 300 and 300 of 300 completed.
- **How far it reaches:** a warm drawing run takes about 10 ms (a 90-atom peptide, 19 ms), so from a 20 ms delay on neither version loses; the first run in a process takes about 2 s and did not lose it either (0 of 12 fresh
  processes: the geometry run waits on the same one-time start and finishes second). It takes a fast arrival or a slow provider (a plugin), not a person clicking.
- **Mechanism:** a GEOMETRY dispatch CLAIMS the provider's geometric ids for its molecule (`_GeometryClaims`), and a drawing run stamped before the claim stops publishing them, though it still records them, so the always-on
  manifest is unchanged. The check and the emit are one step under a lock, because a check followed by an emit lets the claim land between them; emits from a worker reach the GUI thread in emit order, so a refusal emitted
  before the claim is delivered before anything the claiming run emits after it. Cost: none measurable (median warm run 7.6 ms before, 7.7 ms after, interleaved).
- Tested with a manual pool in both finishing orders, with the claim made inside the drawing run's own `compute` (the narrowest interleaving), through the real window, and with a threaded test that a claim cannot land
  between a run's check and its emit; six mutations each turn a test red. Not driven: the real pool cannot be made to produce the interleaving on demand, so a driven run would prove what the window test proves.

### A molecule that is selected already holding a conformer now shows its shape descriptors
- **Reported:** a molecule with a usable conformer and nothing stored for it (a project saved before results were kept, a result set from another build, an import) showed pmi1/pmi2/pmi3, npr1/npr2, pbf, radius of gyration,
  asphericity, spherocity index and inertial shape factor as FAILED "Needs a 3D conformer" in the Results reader until its conformers next changed. `MainWindow._restore_or_compute` asked for the drawing only; the one
  geometry request was `_on_conformers_changed`. Reproduced through the real window and service (`tests/test_result_persistence.py`) and in the driven application
  (`benchmarks/visual/descriptors_restored_with_a_conformer.json`: VERDICT FAIL on the old code, PASS now).
- **The obvious fix loses.** A geometry request next to the drawing one put two tasks on one pool writing one reader id, and the reader keeps the latest: the geometry run (ten descriptors) finishes before the drawing run
  (the whole provider), so the drawing's refusal arrived last in 37 of 40 measured runs. Each id now has ONE owner: a drawing request on a molecule that holds a conformer carries the geometry run with it, and the drawing run
  records the shape descriptors (so the always-on manifest does not depend on whether a conformer was present) but does not show them. The tests choose the finishing order with a manual pool instead of hoping for one.
- A complete restore with no geometry answer (an older project) asks for the shape descriptors only (`DescriptorService.request_missing_geometric_descriptors`); a refusal that is already held is not retried on every selection.
- The Project table was named in the report but is not affected: its "Run selected" path already reads the conformer (`batch_service`). The drive script keeps a cell assertion as a guard.
- The other order (the conformer lands while an EARLIER drawing run is still running) loses the same race and is closed by the entry above this one.
- Drive harness: `save_project` takes `"results": false`, and creates the folder it saves into.

### Derived scores, slice 3d: the Derived Scores window (Tools menu)
- **A person can define a score now.** Tools > Derived Scores... opens one modeless window: a name (always shown as `<name> (user-defined, unvalidated)`), the approved outputs the formula reads (chosen from a list with each unit, never typed as an id), optional named constants with their own units, the formula and the unit it must work out to. It checks after every keystroke with the same rule the project loader and Save use, outlines the box a problem belongs to and puts a caret under the place in the formula; nothing is stored until Save, changing the shown score with unsaved changes asks first, and Delete asks. The last line shows the value for the selected molecule from its current results and starts no calculation; a score nothing has calculated says which input.
- **Found by driving the real window:** a unit clash inside a formula was marked on the wrong box with no caret, a constant `14.` was accepted though the formula grammar refuses it, the picker said "(mol/L) (mol/L)", the longest picker entry made the form scroll sideways, an outline on a combo box squashed its arrow, and the caret was a few pixels off its text. New drive step `score_dialog` and `benchmarks/visual/score_dialog.json` (18 assertions, 7 shots); help topic `derived-scores` in the user guide.

### Derived scores, slice 3b: the scores a person defined are read in Results
- **A score appears in the Results reader under a new "Derived scores" section** for the selected molecule, labelled `<label> (user-defined, unvalidated)`, with its number; hovering the value shows the formula and every input with
  its unit and the stored result it was read from, and the footer says "A formula a person wrote. Nothing has checked it against measurements." A score whose input cannot be read is a refusal that names the input and why, and gets
  its number when the calculator finishes. It is never stored as a result, never a registered calculator, and never called a prediction.
- **Found by driving the real application:** a calculator finished and the score stayed empty, because a result's own event reaches the reader before the result store has it. The reader now re-reads once when a result is recorded
  for the molecule shown. New drive steps `score_define` and `score_results`; `benchmarks/visual/score_results.json` passes 12 assertions.

### Derived scores, slice 3a: definitions, the project-file block, the service and the evaluator (no screen yet)
- **A score is data a person authors, kept in the project file** in a block of its own (`derived_scores`), written only when there is one, so a project that never used scores is the file it always was. `ScoreService` makes, edits and
  removes definitions under the label and formula rules (a label may not be close to a calculator's or an approved output's name; the suffix `(user-defined, unvalidated)` is never part of the stored text) and **evaluates them against the
  molecule's current results only, refusing naming the input and why: never a zero, never a skipped term**, and never a guess between two current results that disagree. Nothing it reads is calculated by it.
- **Nothing a person wrote is dropped because a build cannot read it**: a definition from a newer format, a damaged one and a block from a newer envelope are kept as read and written back unchanged. File > Save, Open, recovery and the drive harness carry
  the definitions, and changing one marks the project unsaved. `ProjectDocument` gained a fifth field (five tests that unpacked it positionally now read it by name).
- The four formula modules are reachable from the application now, so their tooling-only declarations are gone. The Results reader, the project-table column and the dialog are the next parts (design record, section 11).

### Derived scores, slice 2 (continued): named unit constants (pure)
- **`domain/score_constants.py`: a named number with a declared unit**, the strict alternative to a bare number. A constant is used as a name, so it adopts no unit: a threshold in the wrong unit is refused (`ramp(tpsa, hi, lo)` with
  `hi = 140 nm^2`), and `log10(mw / one)` with `one = 1 g/mol` is writable, which a bare number could not do. At most 12, in the inputs' namespace; one nothing uses is refused. `tools/check_score_formula.py` takes
  `--constant NAME=NUMBER,UNIT`. The design record's "left for later" list records why typing the rounded-text report calculators has no shortcut.

### A conformer no longer replaces the drawing's descriptors, alerts and per-atom data (reader, Project table and saved files)
- **Reported:** draw aspirin, let the always-on descriptors compute, generate a conformer: Synthetic Accessibility 1.58 became 6.445, Bertz CT 343.2 became 609, H-bond acceptors 3 became 4, and the Project table showed the
  same figures. The conformer carries explicit hydrogen atoms and the drawing's are implicit, and `request_descriptors(molecule, GEOMETRY)` ran the WHOLE provider on it; the results share an id with the drawing's, so they
  replaced them. Reproduced in the driven application (`benchmarks/visual/descriptors_survive_a_conformer.json`), which also found four more that moved (`np_likeness`, its confidence, `esol_logs`, and `rule_of_three_pass`,
  which flipped from Pass to Fail because the acceptor count crossed 3).
- **Measured, not guessed** (`tools/survey_descriptor_inputs.py`, 29 census molecules, three structures each): the ten shape descriptors are refused on the flat drawing and vary between two embeddings of one molecule, so
  they are the only ones a geometry can answer; nine others move between drawing and conformer and never between two conformers (a hydrogen-representation artefact); two alert catalogues moved (BRENK's long-chain alert on a
  C12E6 surfactant, ferrocene's fragment counts); the three per-atom datasets came back describing 21 atoms for aspirin's 13 while their provenance still said `heavy_atoms`.
- **A conformer request now computes the provider's geometric descriptors only** (`DescriptorProvider.geometric_descriptor_ids`; the built-in provider declares the ten shape descriptors, a plugin that declares none is never
  handed a conformer). Everything else is computed on the drawing, which is what the Properties reader shows.
- **The Project table had the wider form of the same defect:** it handed the conformer to every descriptor, alert catalogue and registered calculator. Measured with every census molecule given a conformer, 22 of the 51
  drawing-declared calculators changed their answer (234 of 1479 cells; none unstable on its own input). Each column now gets the input it declares, as the Properties panel does.
- **Saved projects** written by the earlier build hold the conformer's figures under the GEOMETRY identity, and a replay publishes GEOMETRY after DRAWING, so opening one would have put 6.445 back with nothing running.
  They are dropped as the project opens (counted as `retired`); a calculator that declares GEOMETRY keeps its results.
- `test_an_unusable_conformer_falls_back_instead_of_failing_every_descriptor` asserted that a conformer request re-publishes `mol_wt` and `formula`; it now asserts that it publishes neither.

### CI: four test shards, because the runner's speed, not the suite, decided whether three fit
- **`test suite N/3` timed out with no failing test** on master's own push (`445de7e`), on `derived-scores-slice-1`, on PR #330 (shard 3 twice, shard 1 once). The same day master's run of `84469fd` took 20.0 minutes
  on shard 3 and the pull request that merged it took 30.8, over the same files. The first 10% of the tests are identical in every run and took 2.9 minutes on the fast runner and 4.2 to 4.7 on the slow ones, and the
  ratio held to 90% of the run: about 1.5x throughout. A shard sized for a fast runner does not fit on a slow one.
- **The matrix is `[1, 2, 3, 4]`** (the count is written once; `-Splits` is the matrix size) and `tools/suite-shard-pins.json` has a `"4"` table: 145 files per shard, 1215 / 1213 / 1215 / 1215 s modelled, spread 0.16%, an
  exact partition of 580 files (counted by collecting each shard separately). The `"2"` table stays for `windows-crash-rate.yml` and the `"3"` table so a past three-shard run's layout can be reproduced.
- **The weights were rebuilt first**: 103 of the 580 files had no measured weight (the model said 3438 s for a suite that cost 4798 s of test time plus collection hook at the base commit's three shards), so `suite-durations.json` and
  `suite-qapp-counts.json` come from that run's JUnit. On that run the model is within 7% of each shard; that is a fit to the run it was built from, and this pull request's own run is the test of it.
- **The master ruleset has to change with this**: the required checks are matched by exact job name, so `test suite 1/3`, `2/3`, `3/3` become `1/4` ... `4/4`. Until then this pull request reports its four checks
  and the three required names stay "Expected".
- `test_pin_new_pins_unpinned_files_where_they_already_sit_and_moves_nobody` predicted the placement with `load_durations` while the tool packs by `load_costs`; the two agreed only while the old weights happened to name
  the same lighter shard. It uses `load_costs` now.

### Naming: a second acid in an amide anion's acyl group, the thioamide anion, and S- or O-protonated thioureas and ureas that lost a nitrogen
- `tools/naming_ion_populations.py` gained ten site patterns (an acyclic amide, a urea, a thioamide, an oxime, a phosphonic and a sulfinic acid; a thiocarbonyl sulfur, a sulfoxide oxygen, a phosphine, a nitrile
  nitrogen). An amide anion whose acyl group also carries an acid was written as a DIACYL group (`(pentanedioyl)...azanide`, the free acid dropped, unreadable); it is `(4-carboxy-1-oxobutyl)...azanide` (D-250).
  A thioamide or thiourea anion was refused; it is `ethanethioyl(methyl)azanide` (D-251). S-protonated thiourea was named `thiocarbamoylsulfanium`, a different molecule with no refusal, because the thioamide group
  matched through the sulfonium sulfur; it is `(diaminomethylidene)sulfanium`, and the O-protonated ureas that came out as `carbamoyloxidanium` are named in full (D-252). The census is unchanged at 1993 exact.
  Still open and recorded: nitrilium cations with substituents and O-protonated sulfoxides are refused (visibly), and an amide anion in a molecule with another charge is a `NAMING ERROR`.

### Naming: the anion of a hydrazide, ring anions with an added hydrogen or a prime, and a nitro group beside a ring anion
- `tools/naming_ion_populations.py` gained five site patterns the first rounds never tried (a lactam NH, a hydrazide NH, an azole NH, a hydroxamic acid, and the oxygen of an amide or a ketone, protonated
  or methylated). The anion population went from 416 of 453 clean to 451 of 453. `CC(=O)[N-]N` is `acetyl(amino)azanide` (it was a `NAMING ERROR`) (D-248); a ring anion whose attachment locant
  cites an added hydrogen or a prime is named, `2-oxo-1,3-benzothiazol-3(2H)-ide`, `2'-oxospiro[pyrrolidine-3,3'-2,3-dihydro-1H-indole]-1'-ide` (it was an unreadable name or a refusal) (D-249); a nitro
  group elsewhere no longer hides a ring anion from its classifier, and the pyrazolone anion round 46 left refused is named, `5-oxo-4,5-dihydro-1H-pyrazol-1-ide`. The census is unchanged at 1993 exact.
  Still open and recorded: fused lactams the engine names with an `-on` suffix (`...-2(1H)-on-1-ide`, unreadable), and the O-protonated or O-methylated amide and urea cations (a few refused, a few wrong).

### Derived scores, slice 2: the approved outputs a formula may name (pure; no UI or project data yet)
- **`domain/score_outputs.py` is the table of the 21 outputs a derived score may name** (`docs/DERIVED_SCORES_DESIGN.md` section 3), hand-approved from `tools/sweep_score_outputs.py`'s sweep of the census panel: 17 always-on
  descriptors and 4 facts of `oxygen_balance` and `solubility`. Each carries the unit the result must carry (any other spelling is refused, nothing is converted) and an **endpoint tag: two inputs of one
  tag are refused**, so a consensus of two estimates of one quantity cannot be written. A missing, non-numeric, non-finite or wrongly-united input refuses the score; never a zero, never a skipped term.
- **The sweep found what the table could not hold.** Most report calculators put a string in a fact that is already rounded by the person's decimal-places setting (`'63.60'`), so a score rests only on a number the producer
  typed (12 of 31 report calculators carry any); the always-on descriptors are stored twice, for the drawing and for a geometry, so an output is read from the drawing; Joback is limited and hidden by default and is refused;
  Hansen's `MPa^0.5` and McGowan's `cm3/mol / 100` cannot be written in the unit language. 191 numeric outputs on the panel, 21 approved.
- **A numbers-only operand of `+`, `-`, `min`, `max`, `clamp` and `ramp` now takes the unit of the operands that name inputs** (a change to slice 1): `ramp(tpsa, 140, 60)` was refused, so no threshold on a quantity with a unit
  could be written. Two named inputs in different units, and a logarithm of a dimensioned number, are still refused.
- **Two outputs that agree on every shared census row must share a tag** (`identical_pairs`): the ESOL descriptor and the solubility calculator's log mol/L were one number on 16 of 16 rows. **`logd` was approved and
  withdrawn**: on the panel its plain id exists only for the molecules with no ionizable centre (where it equals LogP), so the guard could not exercise its main path (design record, section 11).
- `tools/calculator_census.py` gained an `observer` hook (the census itself is unchanged). Held to the registry by `tests/test_score_outputs.py`, with real-calculator control arms (a hidden one, and one whose number is text).

### Derived scores, slice 1: the grammar, the units and the checked evaluator (pure; no UI or project data yet)
- **`domain/score_formula.py` and `domain/score_units.py` are the formula language of a user-defined score** (`docs/DERIVED_SCORES_DESIGN.md` section 4): a recursive-descent parser written for it (no `eval`, no `exec`, no
  `compile`, no Python parser), a closed set of nine functions, strict opaque units with no conversions, and an evaluator that refuses a division by zero, a domain error, an overflow or any non-finite step naming the step and never
  returns a `nan` or an `inf`. Nothing in the application reaches it yet (slice 3 wires it into the project file and Results); `tools/check_score_formula.py` runs a definition and a value from the command line.
- **Verified by a rejection matrix, an independent oracle and a syntax-tree guard**: 6000 random formulas agree with a separate evaluator over Python's own parse tree (or both refuse), the canonical text means the same to Python
  as the original, and no scoring module imports a Python parser or runs a string. The design record said "eight" functions and listed nine; it is corrected. A declared input a formula never uses is refused.

### Naming: one tool for the ion populations, a bare `imino` enclosed after any prefix, and the iminium cations round 49 left refused
- `tools/naming_ion_populations.py` makes ions out of the census molecules (`anion` deprotonates one acidic site, `cation` protonates one basic site, `quaternary` N-methylates it), names each and reads it
  back through OPSIN: the method that found rounds 46 to 49's defects, which lived in scratch scripts. A bare `imino` after any prefix is now enclosed, `{...diazenyl}(imino)methanethiolate` (OPSIN reads
  `methylimino` as `=N-CH3`) (D-246); an N-sulfonyl iminium (the cation of a quinone imine) and a quaternary iminium are named, `methylsulfonyl(propan-2-ylidene)azanium`,
  `[amino(sulfanyl)methylidene]dimethylazanium` (D-247). The census is unchanged at 1993 exact; frozen sets: heldout_v6 and fresh_v1 unchanged; bluebook_frozen re-scored once (r50-final-evaluation): exact 523 -> 522 and equivalent 527 -> 528, every other count identical (one row's spelling moved, the same molecule). The stage list for `--frozen-impact` becomes `r49-fresh-v1,r50-final-evaluation,r38-final-evaluation`.

### Recipes, slice 4: the Lewis pairing gate (BH3/CO and BF3/CO on real ORCA): preregistered, then PASSED at 0.01 eV
- **`benchmarks/lewis_gate/PREREGISTRATION.md` freezes the gate before any ORCA job of BH3 or BF3**: the documented numbers, the procedure, the noise floor (carbon monoxide run twice on one input and through the whole
  chain twice), **the rule for the tolerance (`T = max(0.01 eV, floor rounded up to 0.01)`, none above 0.37 eV)**, and exactly what PASS, FAIL and NOT EVALUABLE mean. `app/lewis_gate.py` is the arithmetic, pure and tested with
  invented numbers; `lewis_gate_floor.json` and `lewis_gate_pair.json` are the scripts; `lewis_gate_begin` ends the pair run before one job unless `tolerance.json` holds the tolerance the rule gives the recorded floor.
  New drive steps `qc_wait`, `lewis_gate_begin`, `lewis_gate_floor`, `lewis_gate_pair`.
- **Outcome, 2026-10-13: PASS on the one attempt.** The carbon monoxide noise floor was 0.0 eV (six distinct ORCA jobs gave identical numbers), so the rule fixed T = 0.01 eV before the pair ran. On real ORCA 6.1.1 at B3LYP/def2-SVP the
  recipe, fed only by stored single-point and delta-SCF runs at the optimized geometries, gave BH3/CO gap 8.1260 and |d eta| 1.6321 eV (documented 8.13, 1.63) and BF3/CO gap 10.8995 and |d eta| 0.8928 eV (documented 10.90, 0.89):
  all within 0.004 eV, the two lines still disagree as documented, and no field combines them. The single point matched the optimization's own orbital table to 0.001 eV. Record: `benchmarks/lewis_gate/PREREGISTRATION.md` section 9.
  Testing the gate's reader on the real report before any measurement found that the Drago-Wayland line is a fact filed under the report's own name, so the lines are checked by the name they print under.

### Naming: the ions rounds 44 to 48 left refused or unreadable
- A protonated imidate, thioimidate, isourea or amidoxime is named as the cation, `(1-sulfanylethylidene)azanium`, `[amino(methoxy)methylidene]azanium`, `(1-aminoethylidene)(hydroxy)azanium` (D-241); before, the
  charge guard refused it. The anion of an N-acyl carbamate is `acetyl(methoxycarbonyl)azanide` (was a visible error) and saccharin's is `1,1,3-trioxo-1,2-benzothiazol-2-ide` (was refused) (D-242). The prefix for S- is
  `sulfido`, not the parent hydride's `sulfanide`, and `amino` and `imino` are bracketed so OPSIN does not read `aminoimino` as an N-N bond (D-243). A carboxylic or sulfonic acid, an ester or an acid halide outranks
  a sulfamide: `2-[(dimethylaminosulfonyl)amino]benzoic acid`, not `N-(2-carboxyphenyl)-N',N'-dimethylsulfamide` (D-244). An amidinium zwitterion with both acids on one quaternary carbon is named (D-245). The census
  is unchanged at 1993 exact; frozen sets: heldout_v6 unchanged; bluebook_frozen re-scored once (r49-final-evaluation): unparsable 43 -> 42 and equivalent 526 -> 527, every other count identical; fresh_v1 re-scored once (r49-fresh-v1): every outcome count identical. The stage list for `--frozen-impact` becomes `r49-fresh-v1,r49-final-evaluation,r38-final-evaluation`.

### Recipes, slice 3b: a kept pairing is in Results, and reads stale when the project moves on
- **A pairing kept from Tools > Lewis Acid-Base Pairing... is listed in Results under each of the two molecules** (select either), titled with both and the level
  of theory (`Lewis pairing: BH3 + CO at B3LYP def2-SVP (gas phase)`), with its facts and a limitation when the kept answer was partial. It is a projection of the kept
  `RecipeRun` (`domain/recipe_answer.py`), built each time the reader refreshes and never stored: a kept answer is **not** also a result in the session result store.
- **Stale is derived from `assess`, every time**: the entry reads stale when either molecule's structure was edited, a molecule was removed, a quantum-chemistry
  run it used was deleted, or the build has no such recipe version, and the line above its facts names which (the reader's generic "earlier version of this structure"
  is wrong for a deleted run). A new geometry is not an edit. A slot that could not be compared is neither current nor stale and says so.
- **Deleting a quantum-chemistry run now goes through `ResultStoreService.delete_quantum_chemistry_run`**, which marks the project unsaved (it did not before: the file
  held a run it should no longer hold) and publishes `QuantumChemistryRunDeleted`, which the Results reader and the pairing window follow. Keeping a recipe run publishes
  `RecipeRunRecorded`. New drive step `recipe_results` and a Results shot (`results_reader`) in `benchmarks/visual/lewis_pairing.json`.

### Naming: in a hydro azolium the cation and the indicated hydrogen are on different nitrogens
- `Cn1c[n+](C)c2CCCCc12` was `1,3-dimethyl-4,5,6,7-tetrahydro-1H-benzimidazol-1-ium`, the `-ium` and the `1H` on one nitrogen, which OPSIN reads with a hydrogen too many (a different molecule). It is
  `1,3-dimethyl-4,5,6,7-tetrahydro-1H-benzimidazol-3-ium`, as the aromatic benzimidazolium already was (D-240). Found by N-methylating one basic nitrogen of every census molecule (1036
  quaternary cations): 3 flagged, 1 of them this, and none of them the hydro omission round 47 fixed for protonated cations. The census and the frozen sets are unchanged.

### Recipes, slice 3a: the Lewis pairing window (Tools > Lewis Acid-Base Pairing...)
- **Pair two project molecules as Lewis acid and base from the quantum-chemistry runs already stored.** Pick the molecules, the method and basis, the solvent and
  the role of the first; the window shows the three lines of evidence side by side (never one score), each with the run its numbers came from, and for every
  missing number a sentence saying what would supply it. **It starts no calculation**: a job still to do is a row saying what it would run with and whether this
  machine could run it, and its button opens the Quantum Chemistry panel on that molecule and calculation at that level; when the job finishes the window updates.
- **A partial answer says it is partial** (and "Complete" only when every job is satisfied and every number bound); when no line can be evaluated there is a list
  of jobs and no report. Several runs that could be meant (an earlier geometry, two spin states) are offered for the person to **choose by run id**, and the
  choice is recorded. A run of an edited structure, or at another method, solvent or charge, is reported and not used.
- **Keep** files the answer with the project (saved with it; marks the project unsaved); looking does not. `domain/recipe_preview.py` is the pure view model
  (a row per job, a choice per ambiguity, one headline sentence); the window is `ui/dialogs/lewis_pairing_dialog.py`. New drive step `lewis_pairing` and
  `benchmarks/visual/lewis_pairing.json`. Showing a kept answer in Results is the next step.

### Naming: a protonated ring cation with a ring ketone keeps every sp3 position in its hydro prefixes
- `O=C1CCC=C2[NH2+]C=CCC12` was `5-oxo-1,4,6,7-tetrahydroquinolin-1-ium`: the sp3 fusion carbon 4a and the ketone carbon 5 were in no hydro locant, so OPSIN could not read the name (the
  Hantzsch hexahydroquinolinones) or read it as a different molecule. It is `5-oxo-1,4,4a,5,6,7-hexahydroquinolin-1-ium` (D-239). Found by protonating one basic site of every census molecule
  (1036 cations): 5 flagged, 3 of them this; 2 remain, both OPSIN limits. The census is unchanged at 1993 exact and the frozen sets are unchanged (nothing re-scored).

### Recipes, slice 2b: the Lewis pairing, the first recipe the application ships
- **`domain/lewis_pairing.py` is the plan** (two molecule slots; recipe parameters for the ONE method, the solvent and the role; four ORCA jobs a
  gap would need, each always approved by a person; one evaluating step), listed in the new **`domain/recipe_catalogue.py`**. `tests/test_recipe_model.py`
  now validates it against the real calculator registry, so the validator's first real input is a recipe that ships. The method presets and solvents
  moved to `domain/quantum_methods.py` (re-exported from `chem/orca_engine`), because a domain recipe cannot import the chemistry layer.
- **`domain/lewis_binder.py` turns a molecule's stored runs into evidence or a reasoned gap.** Only a CURRENT run is used (this molecule, and the
  geometry a run would be given today); an earlier geometry is ambiguous until a run id is chosen; repeats of one job use the newest, name the others and
  write down their largest spread; a run at another method, solvent or charge is "incompatible" and its sentence names the levels it does have; a
  failed run is a failure and not an absence; a run that kept no input is unverifiable and never fresh. The Koopmans hardness is never read.
- **`chem/lewis_pairing_eval.py` evaluates it** into a `RecipeRun`: each of the four jobs is satisfied by a stored run or blocked with its gap, a missing
  hardness makes the run PARTIAL, a pair with no evaluable line is BLOCKED with no result, and a pair that cannot form an adduct is refused as a limit.
  The result is filed as `lewis_pairing`, not `lewis_adduct`. **`chem/recipe_host.py`** supplies the one chemistry question: does a run's stored 3D input
  still describe the drawing (same constitution, charge and isotopes, and any stereochemistry the drawing specifies).
- **`services/recipe_service.py`** (in the service container) builds all of that from the open project, evaluates without recording anything, and
  answers `assess(run)` for a recorded answer. Reproduces BH3/CO and BF3/CO (frontier gap 8.13 / 10.90 eV, |d eta| 1.63 / 0.89 eV) through stored runs,
  with the disagreement between the two lines intact. Not reachable from the UI yet (slice 3).

### Naming: an anion keeps its charge beside an amide, and the anion of an imide, acylurea or sulfamide is named
- A sulfonamide anion beside an amide (`...S(=O)(=O)[N-]c3ncccn3` on an acetanilide) was named as the neutral amide, `...ethanamide`, with the charge in no word of the name; it is now
  `4-acetamido-N-(pyrimidin-2-yl)benzene-1-sulfonamidate` (D-235). The anion of an imide, an acylurea or an N-aryl sulfamide had no charge in its name either (succinimide's anion was
  `pyrrolidine-2,5-dione`, a barbiturate's the neutral trione) or a visible error; they are `diacetylazanide`, `acetyl(methylcarbamoyl)azanide`, `2,5-dioxopyrrolidin-1-ide`,
  `2,4,6-trioxo-1,3-diazinan-1-ide` (D-236). A sulfamide off a carboxylate lost its linking NH (`2-(N,N-dimethylsulfamoyl)benzoate`); it is `2-[(dimethylaminosulfonyl)amino]benzoate`
  (D-237). And an ion whose name carries no word for its charge is now refused instead of returned (D-238): a molecule the engine cannot name as an ion no longer gets the neutral compound's
  name. Found by deprotonating one acidic site of every census molecule (285 anions): 21 of the first 169 were wrong, 0 of 285 now are by this measure (the remaining 4 are thioamide
  thiolates). The census is unchanged at 1993 exact (it had no row this population would show); frozen sets: heldout_v6 unchanged; bluebook_frozen re-scored once (r46-final-evaluation): wrong_structure 21 -> 17 and no_prediction 13 -> 17, four silent wrong molecules are refusals now, every other count identical; fresh_v1 moved 2 rows and was re-scored once (r46-fresh-v1): every outcome count identical. The stage list for `--frozen-impact` becomes `r46-fresh-v1,r46-final-evaluation,r38-final-evaluation`.

### Recipes, slice 2a: the Lewis lines can take evidence from stored quantum-chemistry runs
- **`chem.lewis_adduct.lewis_report`** is the body of `compute_lewis_adduct` after its parameter checks, moved into one function that also takes an
  optional `PairEvidence`. The registered calculator passes none and its output is unchanged: `tests/test_lewis_adduct_pin.py` holds it to a recording
  of 21 calls (every branch) taken from the code before it moved. The calculator still has no parameter for a hardness or an orbital energy, so
  there is no way to type a number into its settings and have it look computed.
- **`domain.lewis.EvidenceValue / MoleculeEvidence / PairEvidence`** are strict at the door: a number exists only as `BOUND` evidence in eV with the
  copied run it came from, and anything else is a gap with a reason in words; the hardness must be `orca.dscf_hardness` (the Koopmans value, which
  inverts ammonia and phosphine, is refused), frontier energies must come from a single point and the hardness from a delta-SCF run; and two numbers
  on different methods or solvents are refused in any pairing a line uses, in either orientation.
- The evidence behind the numbers is appended to the report as facts (the run, method, basis, charge, multiplicity and input of each number, or the
  state and reason of each gap). Nothing here is reachable from the UI yet; the binder over stored runs and the first shipped recipe are 2b.

### Recipes, slice 1: the plan model, the run record, and a `recipe_runs` block in the project file
- **`domain/recipe.py`** (pure): a recipe is an ordered plan whose steps read each other's typed outputs (a slot, a recipe parameter, or an EARLIER step's
  output; a cycle cannot be written). Values have a closed type (scalar-with-unit, code, run reference, report, molecule) and a unit is part of it:
  two scalars in different units are different types and nothing converts between them. The transform table is closed and starts with `identity`
  alone. `validate_recipe` reports every problem at once, each naming where it is, and checks registry steps against the real definition
  (registered, registry-run, classified, constants through the same `validate_parameters` the assistant's bridge uses), service steps (a heavy
  program, always approved by a person) and evaluate steps (pure, instant, in process). Nothing ships yet: `SHIPPED_RECIPES` is empty until the
  Lewis pairing.
- **`domain/recipe_run.py`** (pure): `RecipeRun`, an immutable record of one evaluation, with its own store and its own envelope version, following
  the quantum-chemistry run precedent. It is not a result in `SessionResultStore`, which drops a result when its structure is edited, and that is
  the moment a person most needs to read "stale, because the structure was edited". Eight binding states with a reason each; the evidence is copied
  in (value, unit, which run, method, basis, charge, multiplicity, input); **a run with a gap is never `COMPLETED`**, enforced when it is built and
  again when it is read from a file. Staleness (edited structure, removed molecule, deleted quantum-chemistry run, unknown recipe version) is derived
  at read from a `ProjectView` the host supplies and is never stored; a missing constitution key reads as unverifiable, never as unchanged.
- **The project file** carries the block under `recipe_runs`; `ProjectService.parse/load_document` now return a `ProjectDocument` (a named tuple,
  so the fourth block is the last to break every unpacker). A newer or foreign block, or a damaged run, is skipped and reported through
  `load_problems` and the log, never silently. `ResultStoreService.record_recipe_run` is the one write path; it refuses a molecule the project lacks
  and **marks the session unsaved**, which nothing else would, because a recipe run is never also a result.
- Nothing is reachable from the UI yet: this is the model the Lewis pairing (slice 2) is built on. `docs/RECIPES_DESIGN.md` records the four refinements
  made while building it.

### An ORCA-optimized geometry is now the geometry every later calculation uses
- **`canonical_conformer` prefers the newest quantum-optimized conformer** (`ConformerModel.method` in `QUANTUM_OPTIMIZED_METHODS`, today `orca_opt`)
  to every force-field one; with none, the lowest-MMFF-energy rule is unchanged. Before, an ORCA-optimized conformer is stored without an energy,
  energyless conformers sort last, and so it was never chosen while any force-field conformer had an energy: measured, after an optimization was
  added beside force-field conformers the canonical conformer was still the force-field one, so the next ORCA job (a delta-SCF, an NMR, a single
  point), every 3D calculator and a docking ran on the geometry that had just been optimized away from. "Newest" rather than "lowest" because an ORCA
  energy and an MMFF energy are not on one scale. Adding the conformer already made the window recompute the 3D calculators, and undo removes it.
- **The optimized conformer keeps the way back to the drawing's atoms.** The engine built it with no `drawing_atom_ids`; the window now copies the map
  from the conformer the job was submitted on (found by the fingerprint the result event now carries, `chem.calculation_input.with_source_atom_map`),
  because the atom order is unchanged by an optimization. Without it the Atom Inspector falls back to matching structures, which refuses a symmetric
  molecule whose equivalent atoms differ.
- **Verified on real ORCA in the real window** (`benchmarks/visual/qm_optimized_geometry_is_used.json`, HF STO-3G on ethanol, VERDICT PASS): the
  optimization ran on the force-field conformer; the single point after it was submitted with the optimized conformer's own fingerprint; the per-atom
  charges on it projected through the recorded map with 0 element mismatches. New read-only drive step `conformer_report`.
- Effect on saved projects: a project that already holds an ORCA-optimized conformer will now use it, so its 3D results (computed on the force-field
  conformer) read as stale and recompute, as they would after any change of conformer.

### Fixed: an ORCA number reached the assistant without its method, basis, charge or multiplicity
- `QuantumChemistryService` now stamps each descriptor a job files (`run_calc_type`, `run_method_basis`, `run_charge`, `run_multiplicity`,
  `run_provider`, `run_id`, the same `run_` words the spectra already carried) before the result event and the store see it, so the run history,
  the revision cache and the event hold one set. The provider's own `orca_version` and `caveat` are kept. The ORCA provider is only ever
  handed the output text, so a stored `orca.scf_energy` from B3LYP/def2-SVP and one from HF/STO-3G used to read identically: the assistant's
  envelope showed `method.name == "orca"` and empty `parameters`. It now shows `calc_type`, `method_basis`, `charge` and `multiplicity`
  (not the run id, which is an address into the run history rather than a setting). The settings block is bounded for any result (32 names, text cut
  to the reply's caps, and a caveat says how many were left out). **The result's identity is unchanged**: nothing is added to
  `parameters_key`, so no saved project is stranded, and a project saved before this loads and reads with empty `parameters`.

### Naming: a ring cation keeps its ketone suffix after `-ium`, and an amidinium zwitterion with a second acid is named
- Camptothecin's cation was `...-3,14(4H)-dion-6-ium`, a form OPSIN cannot read; it is `...quinolin-6-ium-3,14(4H)-dione` and reads back, camptothecin itself included (D-233). An amidinium with a carboxylate and a second, neutral carboxylic acid was refused; it is `3-carboxylato-4-hydroxy-4-oxobutanamidinium` (D-234). The census scan's read-back now tries the application's OPSIN-readable respellings, so the four names whose engine form is the book's (`N1,N2-...oxamide`, `oxobis[...]phosphanyl`, `bis([1,3]dioxolo)...`, a bis-adamantane CIP) are no longer counted unparsable: census 1991 -> 1993 exact (99.65%), no unparsable row left. The frozen sets are unchanged (blind check), so none was re-scored.

### Phase 2 design records: recipes with typed dependencies, the Lewis pairing, and derived scores (design only, nothing built)
- **`docs/RECIPES_DESIGN.md`**: a recipe is an ordered plan whose steps read each other's typed outputs, distinct from the goal wizard's flat
  list. Bindings fail closed in eight named states and a failed prerequisite never becomes a default; a recipe run is its own versioned
  record (as a QC run is), with staleness derived when it is read. The first recipe wires the Lewis adduct to stored ORCA runs, with the
  frontier-gap and HSAB lines still never combined. The gate (BH3/CO against BF3/CO on real ORCA) is preregistered in the record, including
  the window its tolerance must be chosen in and what a miss means.
- **`docs/DERIVED_SCORES_DESIGN.md`**: the "custom predictor" idea narrowed to a formula a person writes over a hand-approved table of
  calculator outputs, in a small hand-written grammar (no `eval`, no Python parser), with strict units, an unremovable "user-defined,
  unvalidated" label, and a rule that makes averaging two estimates of one quantity unexpressible.
- **Measured while writing them**: the Lewis adduct calculator has never shown a frontier or HSAB line in the application (it passes
  `predict` no quantum value); `QuantumChemistryRun.input_conformer_id` is declared and never set; an ORCA-optimized conformer is
  stored with no energy, so with force-field conformers present `canonical_conformer` still returns the force-field one and the next
  ORCA job does not run at the geometry just optimized; and an ORCA descriptor reaches the assistant as `method: orca` with no level of
  theory, charge or multiplicity, because only the run records them. These are recorded as findings, not changed here.

### AI assistant bridge, step 3: the assistant can read and run calculators, and asks before anything heavy
- **Five tools** (`plugins/ai_assistant/calculation_tools.py`): `find_calculators`, `list_goals`, `describe_calculator`, `read_results` and `run_calculator`. A
  question about a number, a property or a method is now answered from the application's own record and its calculators, not from the
  model's memory; the system prompt says so and no longer claims the assistant cannot touch the project. Arguments are validated before a
  handler runs. A tool is handed only the tool-facing handle and the turn frozen when the message was sent, so a model has no call that
  could approve a preview (a test pins it).
- **A result reaches the model as an envelope** (`domain/result_envelope.py`): every number carries its result id and name, method and
  version, the settings it ran with, the structure it describes, units, status (including the refusal's code and kind), freshness and
  caveats, and per-atom data says which index space it is in. Eight result kinds are supported and any other is reported `unsupported`, never
  forced through a generic dict. A reply over its size budget is shortened by dropping rows, never by dropping a unit or a caveat, and
  says so.
- **A preview card with real Approve and Cancel** for work that needs a person (a slow calculator, a molecule above 41 heavy atoms, anything
  unclassified). Nothing starts until the button is pressed, once; the outcome reaches the model as a note on the next message, not as a
  tool result it could have forged. A ledger under the cards lists what the assistant asked for and what became of it, and a note names
  where the conversation is sent (this machine's server, or the provider), because tool output goes to it.
- **`list_goals` reads the goal wizard's table** (`domain/calculator_goals.py`) as knowledge: the question each goal answers, the calculators the
  application chose for it and why, each with what the assistant may do with it (`you_may_run`, `needs_user_approval`, `cannot_start_here`).
  With no argument it lists every goal; with a `goal_id` it gives that goal's entries in full. It is deliberately NOT a way to run a goal:
  `PropertyPanel.run_goal` never consults the execution policy, so nothing here calls it, and the assistant runs a goal's calculators one at
  a time through `run_calculator`, each checked, gated and recorded on its own. The wizard's own caveat travels with it: the lists are
  editorial, not a validated protocol. `context.calculations` gains a seventh call, `goals()`.
- **ORCA and Vina calculators are described, not run.** The assistant can say what an ORCA job would take, whether the executable is
  configured and whether the molecule has the conformer it needs, with an "Open" button for the panel that owns the job. Nothing is started and
  no run id exists.
- **Plugins > Explain Stored Results** asks the assistant to read every stored result for the selected molecule and explain it, with its
  method, units and caveats and which are not current.
- **Found by driving the real window, and fixed:** `reveal_panel` ignored built-in panel ids, so the card's "Open" did nothing; and on Windows with
  a saved layout a plugin panel came out of the first `show()` with no place in the layout and opened as a bare 256 x 240 rectangle over the
  Project Explorer with Properties still open beside it (every plugin panel, Database Search and Reaction Prediction included; the offscreen
  platform the suite uses cannot show it). A panel is now put back in the layout when it is about to be shown, from the rail, the Plugins menu and the View
  menu. `benchmarks/visual/ai_assistant_tools.json` drives all of it with a scripted provider (14 assertions).
- **Not verified:** a live run on a real tool-capable provider needs an API key, so whether a real model calls these tools well is unmeasured.

### AI assistant bridge, step 2: the host adapter, the plugin handle, a frozen turn snapshot and parameter validation
- **`context.calculations`** gives a plugin six calls: freeze a turn, search the calculators, describe one, read what is stored, prepare a
  request and run it. It carries no container, bus, registry or window, and **no way to approve anything**: a request that needs a person is
  decided on the panel's own button, through an object the tools are not given (a test pins the handle's surface). A context built without a
  host answers every call "unavailable" instead of raising. The assistant still has no tool that uses any of this.
- **A turn is frozen when the message is sent** (`domain/turn_snapshot.py`): the selected molecule, its input fingerprints and every stored
  result record. Tools read only that, and `read_results` takes no molecule argument, so selecting another molecule or a result completing
  mid-reply cannot change the evidence behind an answer. Results are classified by freshness (current, historical, unverifiable) and
  outcome (computed, refused, failed); a not-current result is never shown as current and a calculator with nothing stored is "not run",
  never a value. New `SessionResultStore.all_results`, because `fresh_results` shows only the current ones.
- **Parameters are validated against the calculator's own definition**, all problems at once: unknown names, wrong kinds, bounds, choice
  codes, required inputs left at their placeholder, unreadable SMILES. A calculator does not check these itself: `geometry_analysis` ran
  with `conformer_policy="lowest_energy"`, which is not one of its choices. The normalised settings are the dialog's dict (a float stays a
  float), so an AI run and a person's run with the same settings are one calculation in the store.
- **A requested run goes through the path a click takes** (`DescriptorService.run_calculator`), so it is recorded and shown like any other.
  It is dispatched once however many callers ask (an atomic claim; 40 racing threads start one calculation), re-checked against the live
  structure and project at the moment it starts (an edit voids it), and a run that outlives its caller's wait is reported "still running"
  rather than restarted. Previews can be approved or cancelled by the window; one left unanswered for 30 minutes is withdrawn.
- `ChemistryEngine.heavy_atom_count` and `CalculatorRegistry.definitions()`. 134 new tests, 17 mutations each caught, the threaded ones
  run 15 times without a failure, and `benchmarks/visual/ai_bridge_run.json` drives the real window from a real worker thread.

### Naming: the anion is the parent, a protonated acylhydrazone keeps its charge, E/Z survives a methyl branch, corrin has locants
- A thiolate or phenolate beside a nitrile, aldehyde, amide or ketone is named as the anion it is, the senior class: `4-cyanobenzene-1-thiolate`, `4-cyanobenzen-1-olate` (round 43 cited it as an `oxido` prefix); beside a neutral acid the charge no longer moves to the wrong group (`OC(=O)c1ccc([O-])cc1` was `4-oxidobenzoate`, now `4-carboxybenzen-1-olate`) (D-229). A protonated acylhydrazone was written neutral (`C=[NH+]NC(=O)c1ccccc1`, a different molecule) and is the cation `benzamido(methylidene)azanium` (D-230). `N-(2-methylbut-2-en-1-yl)acetamide` named both stereoisomers; E/Z is kept (D-231). A spiro ammonium with a stereocentre at a protonated N was named with no descriptors at all; its carbons keep theirs (D-232: 73 -> 79 of 79 stereoisomers exact). The octahydropyridazino[1,2-a][1,2]diazepine and corrin have atom locants (corrin from the numbering the Blue Book draws, p. 1158, checked against OPSIN): sweep 38 wrong cases -> 0. Census 1989 -> 1991 (99.55%) exact; fresh_v1 re-scored once, 1964 of 2000 read back.

### AI assistant bridge, step 1: what may run unattended is measured, and the calculator search is one rule
- **Execution policy** (`domain/execution_policy.py`, `domain/builtin_execution_policies.py`): every one of the 72 registered
  calculators now says whether a model may start it (`AUTO`: 43 instant, 14 short) or a person approves a preview first (`CONFIRM`: 15).
  It is separate from the support stage, and it separates cost, the external program started, effects beyond a stored result and
  auto-run eligibility, because one "cheap" flag answers four different questions. Nothing runs on a model's request yet; this is the
  foundation, and `docs/AI_CALCULATION_BRIDGE.md` is the design the next two PRs follow.
- **Measured, in `benchmarks/calculator_cost/`**, and the figures are read back by `tests/test_execution_policy.py` so a bound
  cannot be loosened without evidence. Four calculators' cost scales measurably with a parameter, which a default-settings sweep hides: `hbond_vs_ph`
  0.6 s at a 0.5 pH step and 16.7 s at 0.01; molecular dynamics 0.17 s at 1,000 steps and 16.6 s at 100,000; Geometry (3D) under
  `conformer_policy=always` 29.7 s at 200 conformers. Each carries its measured bound. **Alignment** took 31 s for a 41- against a
  28-heavy-atom pair (0.6 s against a 13-atom reference), so it needs approval. A molecule above 41 heavy atoms, the largest measured,
  needs approval whatever the calculator.
- A built-in's policy is attached by `bootstrap`, never looked up by id, so a plugin registering a built-in's id does not inherit its
  permission; an unclassified calculator needs approval.
- **The launcher's Find box and the assistant's future search are one rule** (`domain/calculator_search.py`): every word of the query
  must appear, in any order. The Find box used the whole query as one substring, so "lewis adduct" and "adduct lewis" disagreed;
  single-word queries are unchanged.

### AI Assistant: findable, and honest about being unconfigured; a missing plugin folder is no longer silent
- **Plugins > Open AI Assistant** is new and listed first. The assistant sat in the rail's "Compare and Extend" group and its two
  menu entries named what they do, so nothing on screen said the application has one. Opening it no longer depends on the panel
  reference existing (the host builds the panel at registration, so this is ordering hygiene, not a fix for a reported failure).
- The panel says what to do when the chosen provider takes an API key and none is stored (`setup_hint`), instead of a blank chat that
  first failed after Send. Ollama and the Claude CLI are not checked, since neither can be without a call.
- `PluginManager.load_all` warns, naming the folder and the setting, when a configured `plugins/project_directory` or
  `plugins/user_directory` does not exist. A leftover test value pointing at a deleted temp folder (measured 2026-10-12 in a
  developer's real settings) had turned off every plugin with only "(none found)" in the Plugins menu to show for it.

### Naming: amidinium zwitterions, charges that were dropped, pyrrolinium spelling, helicenes
- An amidinium beside a carboxylate, a carboxyl or a second carbonyl was refused; it is named now (`carboxylatoacetamidinium`, `carboxyformamidinium`) (D-226). A thiolate or phenolate beside a nitrile, aldehyde or amide was named as the NEUTRAL compound (`N#Cc1ccc([O-])cc1` was `4-hydroxybenzene-1-carbonitrile`, a different molecule); it keeps its charge now (`4-oxidobenzene-1-carbonitrile`), and a name that cannot place the charge is refused instead (D-227). N-substituted 1-pyrrolinium and imidazolinium cations take the retained spelling (`1-methyl-3,4-dihydro-2H-pyrrol-1-ium`), and penta- to octahelicene have atom locants (D-228: 224 of 260 sweep cases named another isomer, now 0). Census 1987 -> 1989 exact (99.45%); fresh_v1 re-scored once, 1962 of 2000 read back.

### Docking and interactions: magnesium is no donor to a carbon-bound fluorine, and a fluoride ion is told from one
- A fluorine now has two donor keys, set by its bonds (`pose_analysis.metal_donor_symbol`): bonded to carbon or boron it is a donor
  to sodium, potassium and calcium only; bonded to neither (a fluoride ion) it keeps the oxygen window for every metal. Magnesium
  leaves the first group: every measured Mg...F(C) distance is 3.2 angstrom or more (3.20 to 3.49 from the supplementary coordinates of
  Bakewell et al., 3.29 and beyond in 388 PDB entries) against a window that ended at 2.76, while a fluoride on magnesium is 1.95.
  A direct survey of 1,240 PDB entries is in `benchmarks/fluorine_pdb_survey/`: no fluorine is nearer than 3.48 angstrom to a
  zinc (559 entries), one calcium site takes a fluorinated nucleotide's fluorine at 2.57, and two tyrosinase-inhibitor entries put
  a fluorine 1.88 to 2.61 angstrom from a copper in poorly fitted ligands (real-space correlation 0.69 to 0.79), against 2.71 to 3.11
  angstrom for every measured copper(II) to CF3 contact (Maverick et al.), so copper stays out. Fourteen mutants of the rule are killed.

### Docking and interactions: a fluorine on carbon or boron is not a hydrogen-bond acceptor
- Both `analyze_pose` and Interaction Analysis counted a fluorine as an acceptor like N and O. Dunitz and Taylor's CSD survey
  finds 0.6% of C-F bonds (37 of 5,947) in a short contact with an O-H or N-H, against 42% of carbonyl oxygens, and only two of
  the 37 unequivocal; Murray-Rust et al. find C-F...O contacts with no preferred direction. A fluorine bonded to carbon is no
  longer an acceptor, and nor is a boron-bound one (Dunitz 2004: ammonium tetrafluoroborate shows no short N-H...F contact); a fluoride ion, or a P-F, S-F or Si-F fluorine, still is. Measured on ten fluorinated molecules: hydrogen-bond lines
  fall from 38 to 24, all 14 removed ones to a C-F. Interaction Analysis moves to method `interactions-v5` (a v4 result is kept and
  labelled); a saved docking result keeps what it was analysed with. `dunitz1997` and `dunitz2004` become shipped sources. A survey of 1,240 PDB entries (`benchmarks/fluorine_pdb_survey/`) found protein
  nitrogens thin out around ligand C-F fluorines at hydrogen-bond distance, where terminal C-O oxygens show a peak. Not changed: a receptor
  fluorine (no bonds to read), and the H-Bond Acceptors property, which follows RDKit.

### Docking and interactions: fluorine is a metal donor to the hard cations, not to the transition metals
- A fluorine read the metal's oxygen window for every metal, an assumption with no source. Plenio's CSD surveys and Murray-Rust
  et al. support organic fluorine as a weak donor to sodium (2.30 to 2.67 angstrom), potassium (2.80) and calcium (2.52), and
  find almost none for the first-row transition metals. Fluorine now keeps the oxygen window for Na, K, Ca and Mg (magnesium was an
  assumption, removed again in the next entry) and is no donor to Zn, Fe, Co, Mn, Cu and Ni: a fluorine at 2.3 angstrom of any
  of those was a metal coordination and is a clash now. Interaction Analysis moves to method `interactions-v4` (a v3 result
  is kept and labelled); docking results already saved keep what they were analysed with. `plenio1997`, `plenio2004` and
  `murrayrust1983` become shipped sources. (Its known limit, that a fluoride ion was not told from a C-F fluorine, is closed in the next entry.)

### Docking and interactions: a metal's bond window is its own
- **A bond to a metal no longer has one length for every metal and donor.** The 1.8 to 2.8 angstrom window `analyze_pose` and Interaction
  Analysis shared is replaced by `pose_analysis.metal_bond_window(metal, donor)`: the target distance for that metal and donor
  (Harding 2006 Table 4 for Zn, Fe, Co, Mn, Cu, Mg, Ca, Na and K; Zheng et al. 2017's CSD means for nickel) plus 0.5 angstrom,
  0.75 for sodium and potassium, with a floor of the target less 0.5 and never under 1.8. Measured: a potassium to oxygen
  contact at 3.5 angstrom was a steric clash and is now a coordination; zinc to a histidine nitrogen at 2.7 angstrom was a
  coordination and is not; sodium and potassium contacts past the bond, to Harding's secondary sphere, are neither a bond nor a
  clash. Interaction Analysis moves to method `interactions-v3` (a v2 result is kept and labelled). Docking results already
  saved keep the clash list they were analysed with. `harding2001`, `harding2002`, `harding2006` and `zheng2017` become shipped
  sources. The metal radii are untouched, and fluorine reads the metal's oxygen entry, an assumption with no source.

### Naming: a spiro compound keeps the stereochemistry of its ring junctions
- A spiro compound whose stereocentre sits at a primed or lettered position (`3a`, `10b'`, `1'`) lost its descriptor, or cited a junction atom without its letter (`10'` for `10b'`, `3R,3S` for `3aR,3S`, a locant OPSIN cannot place). The census's spiro oxindoles, pyrazolo[1,5-c][1,3]benzoxazines and the camphor spirohydantoin now name the stereoisomer they were drawn as (D-225): census 1979 -> 1987 exact (99.35%); of the census's spiro structures, 35 of 79 stereoisomers read back exactly before and 73 do now, none a different stereoisomer. fresh_v1 re-scored once, 1961 of 2000 read back.

### Naming: ring cations, cages and amidines on a ring nitrogen
- A tricyclic bridgehead iminium, a ring-N amidinium cation (a different, neutral molecule before), an amidinium beside a carboxylic acid (refused before), N-substituted fused cations that came out as `(...-ium-1-yl)methane`, the two resonance forms of a bicyclic amidinium (two names), and the adamantane and cubane numbering all read back now (D-220 .. D-224, D-221/D-222, D-212 final form: `N'-benzoyl-1H-pyrazole-1-carboximidamide`). Twelve curated ring entries gained heteroatom locants and three partial rings were completed. Furan, thiophene, pyrroline and imidazoline cations keep their retained spelling. The app's read-back also tries the spelling OPSIN reads for four names whose engine form is right (`N1,N2-...oxamide`, `oxobis[...]phosphanyl`, a bis-adamantane CIP, `bis([1,3]dioxolo)...pyran`), so those are shown verified. Census 1978 -> 1979 exact (98.95%), visible failures 0; fresh_v1 re-scored once, 1956 of 2000 read back (97.8%).

### Docking: a bond to a metal is no longer a steric clash
- `analyze_pose` reported every coordinated metal as a clash as well as a metal coordination: an imidazole with Zn at 2.1,
  Fe at 2.0 or Mg at 2.1 angstrom from its nitrogen gave one clash, and Ca or Na at 2.4 gave three (the nitrogen's own ring
  carbons, which the bond's geometry holds 3.4 angstrom away). A ligand N, O, F or S between 1.8 and 2.8 angstrom of a
  receptor metal, and the ligand atoms within two bonds of it (against that metal only), now skip the clash test and stay
  in `metal_coordination`; the 1.8 floor keeps an overlap a clash. A metal the ligand carries, bound by a receptor N, O, F
  or S, is exempt the same way and is now reported as a coordination too. All five measured cases give 0 clashes and 1
  coordination; `tests/test_pose_analysis_metals.py` pins them, Harding's sourced distances, the boundaries and a sweep that
  no distance is both, and eleven mutants of the fix are killed. The radii are unchanged.
- Not covered then, built since (see below): one 2.8 angstrom window served every metal (too short for K), and fluorine as a donor still has no source. A docking result saved earlier keeps the clash list it was analysed with; re-docking replaces it. The same
  metal-as-separate-fragment defect exists in `interaction_analysis.find_interactions` (measured: one clash and one
  coordination); fixed in "Interaction Analysis: a metal in a separate fragment" below. `harding1999` is now registered as shipped (its tables were read).

### Docs: calculator explainers, starting with the partial-charge family
- `docs/CALCULATOR_REFERENCE.md` said what each calculator needs and refuses but not what it
  DOES. Hand-written explainers in `docs/explainers/` (idea, how it works, what the result means,
  when to use it and when not, search keywords, numbered sources) are now merged under each
  calculator by `tools/build_calculator_reference.py`, so the in-app Help window shows them and
  its search finds them. First family: the 3D partial charges (EEM, QEq, Ionescu), the pH-dependent
  charges (Gasteiger PEOE, MMFF94), Dipole Moment and Orbital Electronegativity, each claim read
  against its paper or measured, and labelled published, shipped or measured.
- Citations are the repository's `[source:key]`, rendered as the registry's bibliography and the DOI
  as plain text, never a link: a URL rots, a DOI is built to outlive the site. No URL is allowed in an
  explainer. `tests/test_calculator_explainers.py` owns completeness as a named ratchet
  (`EXPLAINER_DEBT`, 68 calculators still to do; it only shrinks), the schema, the citations, and
  that Help search finds each explainer under its own calculator. Help stays as fast (17-18 ms a search).
- `OPENCHEM_DRIVE`'s `dialog` step takes `topic` and `search` for the Help window.
- `USER_GUIDE.md`'s partial-charge comparison points at the explainers and adds a dated side-by-side
  of one atom under each model.
- Shape and surface, first part: Polar Surface Area (Ertl's TPSA, N and O only, measured), Griffin HLB (with
  the Davies scale kept apart and the refusals measured), Torsion Table and Geometry (extent, the exact-area
  shadow search, and what MMFF94, UFF and Dreiding are and why their energies are never comparable, with
  the three measured side by side). `EXPLAINER_DEBT` is 61 after the second part: Accessible Surface Area, Molecular
  Surface Area (3D) and Ligand Steric Bulk, written once the papers were supplied. MMFF94 part I
  (`halgren1996_mmff1`) and six more join the sources registry (`bondi1964`, `shrake1973`, `tolman1977`,
  `bilbrey2013`, `poater2009`, `clavier2010`), each with its DOI. The three old papers print no DOI, so those
  come from Crossref and each row says so; this retired `geometry_analysis.py`, `steric.py` and
  `surface_analysis.py` from the provenance debt.
- Interactions, dynamics and alignment: Interaction Analysis, Molecular Dynamics (vacuum) and 3D Alignment have
  explainers; `EXPLAINER_DEBT` is 58. Writing the first one **measured six results that are wrong in chemistry terms** and records them as
  "Known limits" rather than hiding them: every nitro group reads as a cation (cation-π 2.86 A against its own
  ring), two acceptors count as a hydrogen bond (1,2-dimethoxyethane), two bonded rings count as stacked
  (biphenyl), sulfur is not a metal donor, a salt written as two fragments is embedded on top of itself, and a
  hydrophobic contact has no lower bound. The fixes were a separate task: see "Fixed: Interaction Analysis" below. The molecular dynamics
  measurements: energy conserved to under 0.1 kcal/mol over 0.5 ps, the 300 K you ask for becomes about half of
  that when started from a minimised conformer, and the default run never leaves the starting conformer (50 ps at
  300 K does not either; only 1000 K does). 3D Alignment: the score is not normalised (a perfect self-overlay scores
  27.6 for ethanol and 138.2 for caffeine, and 0 below three heavy atoms), and Accuracy changes nothing when the
  Flexible build succeeds, which corrects the user guide's "higher accuracy generates more conformers". `plip2015`,
  `tosco2011` (read in full), `verlet1967` and `swope1982` join the sources registry, and `molecular_dynamics.py`
  leaves the provenance debt.
- **Found while checking Bondi's paper, researched, and decided:** the "Bondi radii" the surface and steric code used are
  RDKit's table, which is neither Bondi's list nor ever was. RDKit says only "taken from BODR v10.1", BODR cites nothing,
  and the values equal Batsanov (2001) Table 9's recommended crystallographic radii for all 65 elements it lists. On
  areas the choice is small (mean 0.4% on 17 molecules), but percent buried volume ran 2 to 3.6 points high for small
  phosphines because of RDKit's phosphorus 1.95 against Bondi's 1.80. After reading Bondi, Batsanov, Mantina et al. and
  Rowland and Taylor: **Ligand Steric Bulk now uses Bondi's own radii** (`chem/vdw_radii.py`, with Mantina et al.'s
  sixteen for the elements he left out; method `steric-v2`, mean error against Clavier and Nolan's published volumes
  0.8 points instead of 1.8, the exact cone angle unchanged), and a result saved by the earlier method is kept and
  labelled `legacy-rdkit-radii-v1`. **Every other calculator keeps RDKit's table and now says so** (code comments, the
  Geometry result's limitation line, stored `radii: "rdkit_rvdw"`); no number there moved. Hydrogen stays 1.20 for areas
  and volumes (Bondi chose his radii for volumes; Rowland and Taylor's 1.10 is a contact-distance compromise, which is
  what the docking module's own table, Bondi's with that hydrogen, is for). `docs/VDW_RADII_ASSESSMENT.md` has the
  evidence, `tests/test_vdw_radii.py` and `tests/test_vdw_radii_provenance.py` pin the tables and the sources, and
  `benchmarks/vdw_radii/radii_study.py` reproduces the numbers.

- **Old Geometry results no longer say "Bondi".** A result saved before the radii were relabelled carried the stored line "Bondi
  van der Waals radii.", which was never true of RDKit's table. It now loads with a reader's note in its place
  (`STORED_TEXT_NOTES` in `domain/result_store.py`): the exact line only, with the numbers, the provenance and the method
  version untouched, because a version bump would claim the numbers differ and they do not. `alvarez2013` joins the registry:
  its Table 1 puts iron at 2.44 angstrom (the docking table has 1.56, supported by no published set), and measuring the
  docking pose analysis showed that a ligand donor bonded to a zinc, iron or magnesium is also reported as a steric clash,
  which is the real defect behind that number (fixed: see the entry below).

- Five more papers read for the radii question (`harding1999`, `harding2000`, `harding2001`, `gavezzotti1983`, `zhao2003`).
  Zhao et al.'s Tables 1 and 3 are a second transcription of Bondi's group volumes; on those 46 molecules Bondi's list errs
  1.84% on average against RDKit's 2.12% and hydrogen 1.10's 7.71%, the whole difference being in halides (1.95% against
  3.14%), so moving the surface calculators to Bondi is a provenance gain, not an accuracy one. Harding's tables give sourced
  metal-donor distances (the current table is Harding 2006's: Zn-N 2.03, Fe-N 2.16, Mg-O 2.07, Ca-O 2.39 A) and a primary-sphere rule of target + 0.5 A, and show
  sulfur is as good a donor as nitrogen. `benchmarks/vdw_radii/radii_study.py` gains the 46-molecule check.

### Interaction Analysis: a metal in a separate fragment is no longer a clash
- `find_interactions` (the Interaction Analysis calculator, a ligand with itself) reported a metal drawn as its own
  fragment as a clash AND a metal coordination: `c1c[nH]cn1.[Zn+2]` with the zinc 2.0 angstrom from the pyridine-type
  nitrogen gave one of each. A zinc bonded in the molecule was never affected, because the clash test needs a bond-path
  separation of 4 and a bonded metal is 1; between fragments the separation is infinite, so nothing excluded the pair. The rule
  `analyze_pose` already applies now applies here: a donor (N, O, F, S) between 1.8 and 2.8 angstrom of a metal, and the
  atoms within two bonds of that donor (against that metal only), skip the clash test; closer than 1.8 is an overlap and
  stays one. Measured: the case above gives 0 clashes and 1 coordination, as do Zn, Fe, Mn, Cu, Ca, Mg at Harding's mean
  distances and Ca/Na at 2.4 (where the donor's two ring carbons, 3.4 angstrom away, were clashes too).
- The exemption uses the detector's own donor test (`_is_metal_donor`: N, O, F, and sulfur with valence 2 or less, which Interaction
  Analysis v2 added), so a pair is exempt from the clash test exactly when it is reported as `metal_coordination`; a sulfoxide or
  sulfone sulfur, which is not a donor, stays an ordinary contact. The hard-coded 2.8 is now `METAL_COORDINATION_CUTOFF`.
- `tests/test_interaction_analysis_metals.py` (57 tests, all through `find_interactions`) pins the cases above, the bonded
  control, the exemption being for the bound metal only, the 1.8 floor, the 2.8 edge, and a sweep over every metal, donor
  and 0.05 angstrom step that no pair is both. Five mutants of the fix (no exclusion, neighbour depth 0, no floor,
  a wider donor set than the detector's, exemption for every metal) each fail at least one test.

### Help window: three things found by using it
- **Clearing a search lost your place.** The x in the search box re-rendered the page and put it back at
  the top, so removing the highlighting read as being thrown back to the main menu. It now drops the marks,
  restores the contents list and leaves the page where it was (the page is not reloaded).
- **It could not be maximised.** A dialog is drawn with only a close button on Windows; the window now has
  minimise, maximise and a size grip.
- **"Read the whole document" did nothing** on a document's own title, because that page already is the
  whole document. The button is disabled there, and a new **Open the file** button opens the markdown file
  in the system's program for it (and says so when there is none).

### Fixed: docking pose analysis no longer reads a nitro group as a cation and an anion
- `pose_analysis._ligand_features` called every ligand atom with a formal charge a cation or an anion, so a neutral
  group drawn with two (a nitro group, an N-oxide, a sulfoxide written `[S+][O-]`, an azide) fed a phantom ligand
  cation into cation-π and salt bridges. Measured on nitrobenzene with an Asp carboxylate 3.2 A from the nitro N, a
  Lys NZ 2.8 A from a nitro O and a Phe ring 4.5 A over the nitro N: two salt bridges and one cation-π before, none
  after; an ammonium and a carboxylate are still found. It now uses the same rule as the intramolecular analysis
  (bonded charged atoms form a cluster, a cluster that sums to zero contributes no site, nitrate keeps its anion);
  `_formal_charge_sites` moved from `interaction_analysis` into `pose_analysis`, which both import, so there is one
  copy. The rule reads the molblock's bonds, so it holds when the pose does not sanitise.
- **No method version is bumped, and that is deliberate.** Docking results are not in the result store
  (`CURRENT_METHOD_VERSIONS` has no docking id): `analyze_pose` runs once, when the job finishes, and its output is
  written into each pose's `metadata`, which nothing looks up by identity or replays. A project saved before keeps the
  old contacts on its poses until the ligand is docked again; nothing re-runs the analysis on load.
  `tests/test_pose_charge_sites.py` (11 tests) goes through `analyze_pose`; reverting to the raw charge fails 9 of
  them, and a cluster that keeps both signs fails the nitrate test.

### Fixed: Interaction Analysis no longer reads a nitro group as a cation, or two acceptors as a hydrogen bond
- Five of the six wrong results the explainer measured are fixed in `chem/interaction_analysis.py`, as method
  `interactions-v2`: **(1)** a formal charge that only draws a neutral group (a nitro group, an N-oxide, a sulfoxide or
  sulfone written with charges, an azide, a diazo group, an ylide) is no longer a cation or anion site: bonded charged
  atoms are taken together and a cluster that sums to zero contributes none, while one that does not (nitrate) keeps the
  atoms of its sign; **(2)** a hydrogen bond needs a hydrogen on at least one of the two atoms (the docking analysis keeps
  its heavy-atom-only rule); **(3)** two rings joined directly or through one atom are not stacked (nearest atoms at
  least 3 bonds apart, so bibenzyl's folded conformers still stack); **(4)** a divalent sulfur (thiolate, thiol,
  thioether, thione, disulfide) is a metal donor, as the shared constant's comment and the docking analysis already
  had it, and the 2.8 A literal is now `METAL_COORDINATION_CUTOFF`; **(5)** a hydrophobic contact is at least the sum of
  the two van der Waals radii (3.4 A for carbons), so crowding nearer than that is not reported as attraction.
- Measured on 49 molecules at 6 conformers (seed 7, MMFF94): 102 hydrogen-bond, 18 cation-π, 60 π-π and 17
  hydrophobic lines removed, 6 metal-coordination lines (all thiolate-zinc) added, nothing else moved. **Still
  limits, and documented as such:** a salt written as fragments has no real geometry; the tert-butyl contacts of
  cis-1,3-di-tert-butylcyclohexane (3.56 to 4.49 A) are beyond the floor and still reported; no hydrogen-bond angle.
- A result saved before is kept and shown as "Interaction Analysis (previous method ...)" (`legacy-contact-rules-v1`
  in `result_store.LEGACY_METHOD_VERSIONS`), never replayed as the new one. The Interactions panel's contact finder
  calls the same function and changes with it. `tests/test_interaction_analysis_rules.py` runs every structure that was
  reported through the registered calculator and measures its own precondition from the coordinates; each rule was
  reverted in turn and the tests failed. The explainer's limits are updated to match.

- **The accessible surface, van der Waals volume, projections and Geometry now use Bondi's own radii** (`chem/vdw_radii.py`),
  the table Ligand Steric Bulk already used: methods `surface-v3` and `geometry-v3`. Over 17 drug-like molecules, accessible area
  moves -0.4% on average (worst -1.9%), van der Waals volume -1.4% (worst -4.5%), the smallest shadow -0.8%; hydrocarbons do
  not move, the whole change is in the elements Bondi's list and RDKit's table disagree about. Results saved by v2 are kept
  beside the new ones and labelled "previous method", never replayed as the new. Because RDKit's volume routines take no
  radii, the volume is now the divergence theorem over the surface points (`sasa.enclosed_volume`, within 0.25% of a fine
  grid against RDKit's 1.2%) with an independent grid count as its check (`sasa.grid_volume`), which also retires the lone
  atom as the known exception to that check. Hydrogen stays 1.20.

- **The periodic table's van der Waals radius is now the shared table's, and names its source.** It showed RDKit's value
  (chlorine 1.80); it now shows Bondi's (1.75) with "(Bondi 1964)", "(Mantina et al. 2009, on Bondi's scale)" or "(RDKit's
  table, Batsanov 2001's set)" beside it, so it agrees with every area and volume the application reports. The element colour
  palette's range was widened to francium's 3.48. Five more papers join the registry (`harding2002` with its corrigendum
  `harding2013`, `harding2006`, `zheng2017`, `chernyshov2020`); Harding's 2006 table supersedes his 2001 one and adds cobalt
  and, with Zheng's, nickel, sodium and potassium; the Chernyshov DOI first given here was the cover profile's.

### Naming: ring systems keep their heteroatoms, numbering, hydrogen and name
- A spiro heterocycle on a bridged ring was `tricyclo[...]undecane-1,3-dione` (every N gone), an N-attached triazinedione was numbered as a ring OPSIN cannot build, a spiro partner lost an azole N-H, a tricycle of three monocycles had no name, and a protonated or iminium N in a fused 4-ring was a NAMING ERROR (D-215 .. D-219). Census 1968 -> 1978 exact, visible failures 4 -> 0; fresh_v1 1950 -> 1951 of 2000 read back after its one re-score (97.55%).

### Naming: an acyl imine keeps its C=N, an N-ylidene amidine its double bond, an aminooxy group its parent once
- `O=C1CCCCC1=NC(C)=O` was `2-acetamidocyclohexan-1-one` (the C=N dropped), `CNOCC(=O)O` was `[(carboxymethoxy)(methyl)amino]acetic acid` (the parent written twice, a carboxylate refused), and a carbamimidoyl on an N-ylidene nitrogen lost its double bond. All three read back to their molecule now (D-212, D-213, D-214). Census 1968 -> 1972 exact; wrong-molecule rows 6 -> 3, all OPSIN charge misreads. The frozen sets are unchanged by the fix (blind check), so none was re-scored.
- `naming_stage_artifact.py --frozen-impact` takes a comma-separated list of stages, since fresh_v1 is sealed at its own.

### Naming: a frozen, scored-once sample of 2,000 unseen molecules, and the honest ratio
- The census's 98.35% is a tuning score (every round since 12 took its targets from it). `fresh_v1` is 2,000 PubChem molecules drawn before anything was known about them, registered frozen and scored once, in aggregate: **1,951 of 2,000 (97.55%) name the molecule**, 17 (0.85%) name another one, 16 (0.8%) are unreadable by OPSIN, 6 lose stereochemistry. The wrong-molecule rate is about three times the census's. No fix is made against a row of it.
- Its draw script batches 100 CIDs per request and waits out PubChem's 429. The census builder's fetch reads any status but 500/503 as "no such compound", so a throttle silently became absence in the first version of this draw; `naming_stage_artifact.py --only KEY` scores one frozen population without re-scoring the sealed ones.

### Naming: a hydroxamic acid that is not the principal group keeps its carbon and its N-substituent
- `OC(=O)CC(=O)NO` (three carbons) was named `3-(hydroxycarbamoyl)propanoic acid` (four), and with an N-substituent (`OC(=O)CC(=O)N(C)O`) the same name, the methyl gone: the prefix "hydroxycarbamoyl" includes its carbon while the chain already named it. Hydrazides, thioamides, imidic acids and amides had each been repaired in an earlier round; the hydroxamic acid had never been added to the same lists. Under an acid, an ester or a ring it is now `3-(hydroxyamino)-3-oxopropanoic acid`, `3-[hydroxy(methyl)amino]-3-oxopropanoic acid`, `2-[hydroxy(methyl)carbamoyl]benzoic acid`, and in an ester's alcohol part `2-[hydroxy(methyl)amino]-2-oxoethyl acetate`.
- Measured with the new variants tool: 13 seeds with one substituent on each free carbon, 336 structures. Before: 44 name the molecule, 292 another one. After: 336 of 336. None that was right changed meaning; one correct name changed spelling. Census: 1,967 to 1,968 exact, the one row that moved being `census322625`, and no other name moved. The panels (1,712 structures): 0 names changed. The frozen populations were re-scored for the first time since round 22 (aggregates only): `heldout_v6` 1 wrong molecule of 40 (was 2), `bluebook_frozen` 1,047 of 1,126 reading back to their input, 93.0% (was 1,045), 21 wrong molecules (was 22). D-162, an open defect since round 14 whose target had been derived then, is the same defect in an ester's alcohol part and is closed by the same change.

### Tools: a variant generator for naming rounds, and a "what changed" label on the census scan
- `tools/naming_variants.py` builds a population from seed molecules with five operators ported from the saved round 32-35 generators (`swap_hetero`, `protonate_aromatic_n`, `protonate_sp3_nh`, `protonate_ring_imine`, `add_substituent`; `a>b` chains them), reproducing those rounds' populations exactly (114, 1,151 and 700 structures), and names it with the census scan's own naming and read-back. Its `--orderings N` names N random spellings of each structure as written and reports any that get more than one name, each read back against the canonical structure; a spelling that is not the same structure is reported as a serialization mismatch. It refuses a frozen structure by the registry's hash, before generating from a seed and before naming a generated structure, and prints an id, never the SMILES. On `1-(pentan-2-yl)-4-(pentan-3-yl)benzene` it finds the documented P-14.5.4 instability in the real engine (two names over 41 samples, both reading back exactly).
- Spellings are written from a seeded shuffle of the atom order, not `MolToSmiles(doRandom=True)`: in RDKit 2025.09.6 `doRandom` ignores `SeedRandomNumberGenerator`, so the same seed wrote different strings on every call.
- `tools/naming_census_scan.py` records `delta` on each `mismatch_formula` / `mismatch_same_formula` row (charge lost or changed, which element was dropped or gained, ring atom count, same formula with other connectivity, or a fallback) and the summary groups those rows by it. Records from before this change fall in a `legacy/unknown` bucket and still compare.

### Naming: a fused ring system with a bridgehead N+ in a double bond is named
- Quinolizinium (`c1cc[n+]2ccccc2c1`), its tetrahydro and dihydro-indolizinium cations, and the bicyclic amidiniums drawn with the charge on the bridgehead (`C1C[N+]2=C(CCCCC2)NC1`, the protonated DBU skeleton) were a visible `[NAMING ERROR: No valid naming plan found ...]`: the fusion namer describes a ring on a neutral copy, and a bridgehead N+ with three ring bonds and a double bond has none. It is described on a twin (the N+=C bond made single) with the hydrogens planned on a carbon analogue (the bridgehead nitrogen is a pi atom, as in naphthalene), and the `-ium` goes at the nitrogen's own locant: `quinolizin-5-ium`, `1,2,3,4-tetrahydroquinolizin-5-ium`, `2,3,4,6,7,8,9,10-octahydro-1H-pyrimido[1,2-a]azepin-5-ium`. 288 bridgehead-N+ bicycles, master -> now: naming error 190 -> 28 (all with a four-membered ring), exact 98 -> 260. D-210.

### Naming: a ring cation with an exocyclic double bond keeps its hydro prefixes
- `C=C1CCC[NH+]=C1`, the cation of 3-methylidene-3,4,5,6-tetrahydropyridine, was named `5-methylideneazinan-1-ium`: the saturated piperidinium, a different molecule. The hydro derivation for a retained parent counted the ylidene carbon as an sp2 ring member, so the hydro positions were odd in number and it gave up; the neutral ring never showed it because a curated entry matches it with the ylidene as a substituent. A ring carbon whose double bond goes out of the ring to a carbon is a hydro position (`5-methylidene-2,3,4,5-tetrahydropyridin-1-ium`). 231 ylidene ring cations and their neutral rings, master -> now: wrong molecule 37 -> 0, exact 194 -> 231, none worse. D-209.

### Naming: a ring cation on a curated fused parent keeps its -ium
- The cation of a protonated 2-amido-thiazole fused to a saturated ring, of a pyrazolo[1,5-a]pyrimidine, a thiazolo[5,4-d]pyrimidine and the tetrahydro-triazolo, -thieno and -benzothiazole parents was named as its NEUTRAL parent (`2-methyl-4,5,6,7-tetrahydro-1,3-benzothiazole`), which OPSIN reads as another molecule. Six curated ring tables left out the locants of their heteroatoms, so the engine had no place for the `-ium` and skipped it. They are complete now, and a plan whose cationic ring atom has no locant fails (the next plan names it) instead of dropping the charge. 700 cations of the six parents, master -> now: wrong molecule 528 -> 0, unreadable 44 -> 0, exact 128 -> 700. D-208.

### Naming: a partly saturated ring cation keeps its hydro prefixes
- A cyclic iminium or amidinium (`C[N+]1=C(C)NCC1`, `C1CC=[NH+]C1`, `CC1=[NH+]CCCC1`) was named as the aromatic or the fully saturated ring with an `-ium`: `2,3-dimethyl-1,3-diazol-3-ium` (an imidazolium), `azol-1-ium` (a pyrrolium), `6-methylazinan-1-ium` (a piperidinium), all different molecules. Two helpers refused a ring on its first charged atom, although an N+ in a C=N+ is in the double bond and is no hydro position. 1151 protonated or N-alkylated cyclic imines, amidines and their substituted forms, master -> now: wrong molecule 1005 -> 0, exact 146 -> 1151, none worse (`C[N+]1=C(C)NCC1` -> `2,3-dimethyl-4,5-dihydro-1H-1,3-diazol-3-ium`). D-207.

### Properties: "Dock a molecule into a receptor" as a section, and collapsible settings inside the workflow sections
- Docking is now also a Workflows section of Properties, the second after alignment: receptor and ligand, the search box, preparation, search settings, Dock, and the pose table. It is the Docking panel's own class built a second time, so the pose table, the replicate-spread note, the rescore column and every message are the rail panel's; the rail panel stays as the baseline. A finished dock shows in both copies because they share the project.
- **Each group inside a workflow section can be closed, and says what it holds while closed**: for example `pH 7.4 · waters removed · cofactors kept`, or `0 molecules onto Ibuprofen · Common scaffold (MCS) · Normal · Flexible`. The Align and Dock buttons and the status line stay outside the closing part. The search box starts open; Preparation and Search start closed with their summaries. With every group closed the two workflows take about 545 px less of the list.
- **The settings close themselves when a run finishes**, but only in the copy the person started it in (both copies hear every result), and never after a failed run, whose settings are what gets edited next. Checked in a real alignment and a real Vina docking.
- An empty score table, pose table and a blank 320 px picture area are no longer shown in a section until there is a result (the rail panels keep them).
- The docking search box is drawn on the structure for ONE copy at a time: the section's while it is open and Properties is showing, otherwise the rail panel's while Docking is showing.
- Fixed: a workflow hosted in the Properties list was squeezed to half its needed height once a result made its table and picture appear (settings rows crushed, picture cut off). The list sized it from a minimum that did not match its height at its real width. `HeightStatingHost` states the real height and offers no height-for-width to the list; every workflow is hosted in one. See docs/LESSONS.md.
- Drive: `workflow_group`, `properties_height_report`, `properties_width_report`, `properties_grab`; the docking steps take `"in": "section"`; `dock_panel` can `expect`. `benchmarks/visual/docking_section.json` ran a real Vina docking from the section (nine poses, both copies showing the same table); `workflow_groups.json` captures the list with every group open and closed.

### Properties: "Align several molecules" as a section, the first workflow moved in
- 3D Alignment lived only in its own right-hand panel, apart from every other calculation. Properties now has a **Workflows** heading above the calculator list with a collapsed section, **Align several molecules**: reference, the molecules to align, method, accuracy, flexibility, the Align button, the score table with its per-row Show ticks, and the 3D overlay with Style, Colour and its pop-out. Searching "align" or "overlay" in Find opens it.
- It is the panel's own class built a second time, not a copy, so the two cannot drift: one alignment fills both tables and both pictures. The 3D Alignment panel in the rail is still there and unchanged; it is the baseline until every row of `docs/PANEL_FEATURE_INVENTORY.md` is shown equal. The two differences are deliberate: the section saves its pop-out window under its own id, and its picture has a minimum height because a section sits in a scroll area.
- `PropertyPanel.add_workflow()` is the mechanism, so Docking and Quantum Chemistry can follow. A workflow has no tick box and is not part of "Run selected": it has inputs and a Run of its own.
- Drive: `align`, `align_report`, `ensemble_visible` and `overlay_colour` take `"in": "section"`; `align_report` can `expect` rows and that the two copies agree; `expand` opens `workflow:<id>`; new `properties_scroll`. `benchmarks/visual/alignment_section.json` ran a real alignment: both copies showed the same cells, the overlay rendered, hiding one structure and switching to element colours worked.

### Hydrogen-Bond Sites: which atoms donate and accept, and which change with pH
- **Hydrogen-Bond Sites** (Topology, beside the H-Bond curve): every atom that can donate or accept, with its role and, for a donor, its hydrogens, named by canvas number. The definitions are the ones behind the **H-Bond Donors** and **H-Bond Acceptors** properties: RDKit exposes a count and no atoms, so both are written out as patterns and held to the count over 125 structures in the drawing's form and with explicit hydrogens. They count atoms (an NH2 is one donor) and say which atoms CAN take part, not how strongly or in what geometry.
- **At a pH** (the shared "Take major microspecies" option): the same table on the major microspecies, each role carried back to the atom it is about, and every atom whose role changes flagged: acetic acid's hydroxyl is a donor as drawn and an acceptor at pH 7.4 (the carboxylate), GABA's amine becomes a three-hydrogen ammonium donor. If the structure at that pH cannot be built, the drawn table is still given and the pH half says why it is missing.
- Two things the corpus forced, both in `chem/hbond_sites.py`'s docstring: RDKit's module-level acceptor pattern counts every aromatic nitrogen with no hydrogen (caffeine 6 against RDKit's own 3), so an aromatic nitrogen here is an acceptor only with two connections (pyridine-type); and an explicit hydrogen on a hydroxyl is a neighbour that turns an acid's OH into an apparent acceptor (acetic acid 2 against 1), so matching is done on a hydrogen-free copy.
- Classified LIMITED, with the reason. Tests that hard-coded a list of calculators were updated (the geometry-input list, the visibility rows, the setup-chip table, which now routes Ionisable Sites to the pKa predictor's tool, and the provenance set), which a full-suite run found after the previous change.
- Drive: `benchmarks/visual/hbond_sites.json`.

### Torsion Table and Ionisable Sites, and the pKa site label was off by one
- **Torsion Table** (Geometry): every rotatable bond of the conformer with the dihedral about it, in degrees, each row naming its four atoms by canvas number. The bonds are exactly the ones the **Rotatable Bonds** count counts: RDKit exposes no list, so its strict definition is written out as a pattern and `tests/test_torsions.py` holds it to RDKit's count over 85 structures, in the drawing's form (implicit hydrogens) and a conformer's (explicit ones, which change every atom's degree). Where a bond end has a choice the heaviest neighbour is used, then the lowest atom number, so the answer does not depend on atom order. One conformer, not a scan; a 2D structure is refused with the way out.
- **Ionisable Sites** (pKa): each centre pkasolver predicts, **acid or base read from the charge of the model's own proton-holding state** (neutral or anionic: acid; cationic: base), the share ionised at a chosen pH (Henderson-Hasselbalch for that site alone, said on every row), and the range that the model's own spread gives. It reads the predictions pKa keeps, so values, atoms and refusals are pKa's: the calculator census row is identical to pKa's over all 29 structures. Checked with the real sidecar: ibuprofen's acid at pKa 4.82 on O15, 99.74% deprotonated at pH 7.4; GABA's acid 5.07 and amine 10.61. Classified LIMITED, with the reason.
- **Fixed: the pKa line named the site by its zero-based index.** Acetic acid's acidic oxygen read "O3", which the canvas, the Atom Inspector and the bond reports give to the carbonyl oxygen beside it. One label (`drawing_label`) now counts from 1 and the pKa line, the torsions and the new sites share it.
- Drive: `benchmarks/visual/torsions_and_ionisable_sites.json`.

### Geometry and Molecular Surface Area (3D) gain reference-editor-style options, and the accessible surface area was wrong
- **Fixed: the accessible surface area was computed with a radius of zero for every atom.** `rdFreeSASA.classifyAtoms` looks atoms up by PDB atom name and returns zeros for anything else, so ethanol read 97 A^2 where Bondi radii give 199, benzene 127 against 234, water 41 against 124. Ordering was right (a longer chain read larger) and every test compared one molecule with another, so nothing noticed. It now uses Bondi radii through `chem/sasa.py`, a deterministic Shrake-Rupley accurate to about 0.3% against a 200,000-point reference. RDKit's slicing read 3.8% low on flat benzene and its analytic routine 4.5% high, so neither was used as the arbiter; lone spheres match 4 pi r^2 exactly and a diatomic its closed form to 1%. The same bug affected the ASA+/ASA-/ASA_H/ASA_P splits and the per-atom surface.
- **Molecular Surface Area (3D)** takes a **solvent probe radius** (1.4 A default, named in the result when it is not) and **the major microspecies at a pH** (the stored conformer's protons moved, heavy atoms unmoved, the result says whether it changed anything), and reports the **van der Waals surface area**. Per-atom surface takes the probe too.
- **Geometry** searches the orientations for its minimum and maximum projection (exact area per orientation, `chem/disc_union.py`; benzene's minimum was 20.07 A^2 on the principal planes and is 18.75 A^2), reports the **size along** each, and takes reference-editor-style options built on OpenChem's own conformer provider: energy unit (kJ/mol converts the stored energy), optimise a COPY before the MMFF94 energy and/or the projections, use the lowest of N seeded conformers (never called the global minimum), the optimisation limit, and a radius scale on the projections. The 3D axes are drawn only when the numbers were measured on the displayed geometry.
- **Method versions**: Geometry is `geometry-v2` and the surface calculators `surface-v2`. A result saved before is kept beside the new one in its own slot and labelled as the previous (surface: withdrawn) method, never replayed as the new one.
- Not built, and why: the vendor's per-atom steric hindrance, which has no published formula (`docs/GEOMETRY_DEFINITIONS_CHECKLIST.md`).
- Drive: `benchmarks/visual/geometry_and_surface.json` ran both calculators with options in the real app.

### Batch gaps closed in Properties and Results: pick individual properties, Details that computes, bulk ticks
- **Choose some of the always-on properties or alert catalogs.** "Include always-on properties" and "Include structural alerts" each have a **Choose...** button (shown with a project scope). It opens a grouped, filterable list: tick one of the 41 properties or one of the five catalogs, **All shown** / **None shown** act on what the filter leaves visible, ticking a heading never touches a row the filter is hiding, and nothing ticked is refused. The box says how many ("Include always-on properties (2 of 41)"). Without a choice the box means all, as before.
- **Presets carry the choice** (only when somebody chose a subset; a preset made with the boxes at "all" is unchanged). The one-time copy of the Batch panel's selection now carries its property and alert ids too, which it used to drop. A copy made before this is upgraded once, behind its own marker, only if it still holds exactly what the first copy gave it.
- **Details in the Results project table computes what is missing.** For a molecule the table left out, or whose structure has changed since, it runs the table's calculators for that molecule on the table's own settings, then opens; it never replaces the table and is refused while another run is going. Always-on properties and alert catalogs are not part of this: the store holds calculator results only.
- **Bulk ticks:** Presets > **Tick all shown**, and right-click a calculator > **Tick / Untick every calculator in this section**. Both touch only what Find is showing and never what is hidden by default.
- Settled by reading and recorded in `docs/PANEL_FEATURE_INVENTORY.md`: per-calculator settings were already a right-click ("Settings for project runs..."), the molecule dialog already has *None*, an empty chosen scope already refuses, and hidden-by-default calculators are revealed from the link under the list.
- Drive: `project_run` takes `descriptor_ids` and `alert_ids`; `results_details` presses Details in the project table and asserts what it computed and that the table kept its rows. `benchmarks/visual/project_properties.json` ran it with real calculators.

### Run calculators by goal: a wizard, and "Run recommended" on every group
- **Tools > Run Calculators by Goal...** (also the **Run by goal...** button in Properties) asks what you want to know (identity, charge, solubility and pKa, shape, topology, drug-likeness, other structures, spectra and energy), says exactly what it will run, and has two paths. **Run recommended** is the whole quick path: one press, on the scope Properties has (this molecule, the project, or chosen molecules). **Customise...** shows the set as a checklist (recommended ticked, optional unticked, each with the reason it is there and its own Settings...), the size of the run and what is left out, then **Run**.
- Every task-group heading in Properties has a **Run recommended** button that runs that goal's set. Its tooltip lists what it will run.
- **It never changes your ticks, presets or scope control.** A run is an immutable value (`GoalRun`) made when Run is pressed; "this molecule" is read when the run starts, so changing the selection afterwards changes nothing about a run already made. It goes down the same route as **Run selected** (same plan, same Project table, same cost question for a large run), so a calculator that needs input, one already running, or a molecule with no structure is handled in one place.
- The curated sets (`src/openchem/domain/calculator_goals.py`) are checked against the real registry: a retired id, a calculator that runs only from its own panel, one hidden by default, one that needs input only you have, or a setting outside its range fails a test. A calculator that needs a 3D structure says so, with a button to generate conformers.
- Fixed on the way: **Run recommended** on a molecule with no structure used to start calculators that each logged a failure; it now says the molecule has no structure yet.
- Drive: `goal_wizard` presses the real buttons (`press`: `run_recommended`, `customise`, `run`; `tick`, `untick`; `expect.ran_all`, `ran_none`, `status_contains`), and `shot` takes `"widget": "goal_wizard"`. `benchmarks/visual/goal_wizard.json` ran real calculators through the quick path on one molecule and a customised path on the project.

### Docking and 3D Alignment can live in Properties or in their own tab, as ONE panel that moves
- Properties has a **Workflows** heading above the calculators, with a collapsed section for each of **Align several molecules** and **Dock a molecule into a receptor**. Each is the existing panel, built once: a **Move here** button in the section takes it out of its rail tab and into the section, and **Move to its own tab** puts it back. It is the same widget both ways, so everything you set (pH, the search box, ticked molecules), the pose table or alignment on screen, and the 3D view come with it. Nothing is rebuilt.
- Where it lives is remembered. A workflow starts in its own tab, as before. While it is in Properties its tab stays in the rail and says so, with buttons to show it or move it back, and a click on that rail entry goes to the section instead of an empty tab. Find ("align", "overlay", "vina") opens the section.
- **Each group inside a workflow can be closed, and says what it holds while closed**: `pH 7.4 · waters removed · cofactors kept`, or `1 molecule onto Ibuprofen · Common scaffold (MCS) · Normal · Flexible`. The Align and Dock buttons and the status line stay outside the closing part. The search box starts open; Preparation and Search start closed with their summaries.
- **The settings close themselves when a run this panel started finishes**, so the table and the picture have the room; a failed run leaves them open, since they are what gets edited next.
- An empty score table, pose table and a blank 320 px picture area are no longer shown until there is a result. With every group closed and nothing run, the two workflows take about 1,200 px less of the list (2,695 px before, 1,447 px after, measured) than they did open with empty tables.
- Presentation change to the two tabs as a result: their groups are the same closing sections (they were fixed group boxes) and the empty tables are absent. No control or message was removed; `docs/PANEL_FEATURE_INVENTORY.md` has the row-by-row check.
- The docking search box is drawn on the structure while the panel is on screen where it lives: its tab showing, or its Properties section open.
- Fixed: a workflow hosted in the Properties list was squeezed to half its needed height once a result made its table and picture appear (settings rows crushed, picture cut off). The list sized it from a minimum that did not match its height at its real width. `HeightStatingHost` states the real height and offers no height-for-width to the list. See docs/LESSONS.md. Also fixed on the way: the score table's second row was cut off because its height was measured while the table was hidden.
- Drive: `workflow_move` (presses the real button), `workflow_group`, `properties_height_report`, `properties_width_report`, `properties_grab`, `properties_scroll`; `expand` opens `workflow:<id>`; `align_report` and `dock_panel` can `expect` where the panel lives (`home`). `benchmarks/visual/docking_section.json` ran a real Vina docking from Properties, moved the workflow to its tab and back with the nine poses and the settings intact; `alignment_section.json` did the same with a real alignment; `workflow_groups.json` captures the list with every group open and closed.

### Fixed: the Virtual Screening button's help described a different feature
- The tooltip on the Virtual Screening button in the project table (help id `batch.virtual_screening`) said it filters the project against property thresholds. It opens the docking screen: every molecule is docked into one receptor and ranked. The text now says that, that it can take a long time, and that the scores rank ligands against that receptor only. The Tools menu entry and the User Guide already said so.

### Run on more than one molecule from Properties, into a project table in Results
- Running calculators on several molecules meant leaving Properties for the Batch panel and re-ticking from a 91-item tree. Properties now has **Run on: this molecule / all molecules / chosen molecules**; the same ticks run on every molecule in that scope through the batch service, and Results gets a **Project table** page (one row per molecule, one column per property, with the column menu, CSV and report export, Analyse and Virtual Screening the Batch panel has). The page switch appears only once a project run has made a table, so a dock nobody uses this way is unchanged. A run is decided once, as an immutable plan: calculators that run from their own panel, or need an input with no default, are left out and named, and the "about N calculations" question counts the jobs that will actually start. Optional: the always-on properties (on), structural-alert catalogs (off) and how per-atom results collapse to one number; a calculator's own settings for project runs are in its right-click menu. **Presets** save a set of ticks under a name; the first launch copies (never moves) what the Batch panel had ticked into one called "From the Batch panel".
- The Batch panel is still there and unchanged in behaviour; its results table is now a separate widget (`ProjectTableView`) that both use, so the two cannot drift. A project run on the same molecules and calculators gives the same cells as the Batch panel (`tests/test_project_run.py` compares them).
- Found on the way: the Batch panel asked the structure checker for `current_version()` with no molecule, which raises and was swallowed, so every batch result was keyed at version 0 and an edited molecule's batch results never read as stale. Project runs carry each molecule's own version.

### Right-hand navigation: three labelled groups instead of five bare icons
- The five icon buttons (Analysis, Compute, Compare, AI, Extensions) had no visible names, two held a single panel and one was empty until a plugin loaded, so people clicked each to find a panel. There are now three, with their names beside the icons and a one-line description under the heading: **Analyze** (Properties, Results, Atom Inspector, Interactions, Structure Check), **Compute** (3D Alignment, Batch, Docking, Jobs, Quantum Chemistry) and **Compare and Extend** (Compare, plugin panels). Names stack above the list rather than beside it, so the rail is no wider than before (about 264 px) and folds to the icons alone. Properties and Results lead Analyze and the rest run A to Z; plugin panels list after the built-in ones, A to Z, whatever order they loaded in. A plugin using an old group id (`analysis`, `compare`, `assist`, `extensions`) is filed under its new group.

### Calculators: nine task groups, A to Z inside, and a Find box
- Properties listed 22 sections in a hand-picked order and the buttons inside each in registration order, so finding a calculator meant opening sections one by one. Sections now sit under nine task headings (Identity and naming; Charge and electrons; Solubility and pKa; Shape and surface; Topology and stereo; Drug-likeness; Structure generation; Spectra and energy; Other calculators), ordered by the heading you read, and the buttons inside a section run A to Z. A Find box above the list matches a calculator's name, tags, description and heading, opens the matching sections while you type and puts them back when you clear it; it never changes ticks or options. The Results selector follows the same section order; inside a section it keeps its own order. Category ids, stored results and caches are unchanged. A plugin may name one of the nine groups for a category of its own with `CalculatorDefinition.task_group`; anything else lands under Other calculators.

### Compare table: every molecule fits, and a long value is cut off rather than taking the table
- Every molecule column was sized to its longest value, so one IUPAC name made its column about 700 px wide, squeezed the Property column to "Chain atom co..." and pushed the second molecule off the right edge (two molecules at 640 px: columns 100 / 706 / 379 px). The Property column now takes its names (capped at 260 px), the molecules share the rest, and a value that does not fit is elided with the whole of it in the tooltip. Highlight cells and press Ctrl+C to copy them tab-separated (whole values, not the cut-off text), and right-click offers the table as CSV like the other tables.

### Switching molecule no longer rebuilds the Results reader once per stored result
- Switching to a molecule whose results are stored replays them as one event per result, and each one rebuilt the whole Results reader. Measured with 50 calculators run on two molecules: 398 rebuilds of 230-350 facts, 30-90 ms each, which froze the window for 2-4 s on every switch (more as more calculators have run). The replay now rebuilds the reader once at its end (`PropertyPanel.batched_reader_refresh`, used around `store_service.replay`); after the change a switch costs 1-4 rebuilds (50-85 ms). A result arriving on its own still refreshes the reader at once. Nothing is recalculated either way: the values were already stored.

### Results: highlight a value, or copy one fact at a time
- Two IUPAC names (PubChem's and our own engine's) could only be copied together, as part of Copy report. Every value in the Results reader, the pop-out window and the Atom Inspector reports (so every calculator) is now selectable by dragging, and right-clicking a value offers `Copy value` (the highlighted text, or the whole value if nothing is highlighted) and `Copy "<name>: value"`, above the report actions that were already there. Which fact is copied is read off the row clicked, so two rows with the same name copy their own values. Row heights are unchanged.
- The Calculator Inspector follows: its headline sentences (name, total, note, balance) can be highlighted, and its per-atom table copies the cell or the row under the pointer from a right-click (`Copy cell`, `Copy row`), or the current row with Ctrl+C, in the same tab-separated form as Copy All.

### Naming: the cation of a fused ring system, and the lettering of a ring fused on purine
- A protonated fused heteroaromatic (`c1c[n+]2c([nH]1)[nH]c1ccccc12`, the cation of imidazo[1,2-a][1,3]benzimidazole; 8 of 300 such molecules, 3 of the census's 2000 rows) was a visible `[NAMING ERROR: No valid naming plan found ...]`: no table holds the cation. The ring is named once more from a neutral copy when the first pass found nothing, and the `-ium` is rendered from the full molecule (`9H-imidazo[1,2-a][1,3]benzimidazol-4-ium`, `8-chloro-4-(3,3-dimethylpiperidin-1-yl)-5H-pyrimido[5,4-b]indol-1-ium`), each read back exact.
- A ring fused on purine was lettered by sorting purine's locants, but purine's periphery runs 1, 2, 3, 4, 9, 8, 7, 5, 6, so the bond N7-C8 is `f` and the engine said `g`: `imidazo[1,2-g]purine` for the skeleton OPSIN calls `imidazo[2,1-f]purine`, which OPSIN reads as another molecule, and `imidazo[2,1-h]purine` and its kin, which it cannot read. 32 purine-fused ring systems, master -> now: exact 21 -> 32 (9 unreadable, 1 wrong molecule and 1 naming error before). The 2000-row census: 3 `NAMING ERROR` rows are exact (1963 -> 1966), nothing else moves; the 1712-row panel does not move.

### Naming: a benzo-fused bridged ring system with a ring heteroatom
- A Biginelli-type adduct, a 2,6-methano-1,3-benzoxazocin-4-one, was named `6-acetyl-9-methyl-3-nitro-5,6,7,8,9,10-hexahydro-5,9-methanobenzocycloocten-7-one`: a carbocycle with no oxygen and no nitrogen, so a different molecule. `benzo_fused_bridged` names a carbocycle and never looked at an element; it now declines a system with a ring O, N or S, and the generic bridged path names it (`12-acetyl-9-methyl-4-nitro-8-oxa-10-azatricyclo[7.3.1.0^{2,7}]trideca-2,4,6-trien-11-one`, read back exact). Both census rows of this shape were wrong. 114 heteroatom variants of twelve skeletons, master -> now: wrong molecule 89 -> 0, exact 25 -> 114; the 20 carbocyclic controls keep their names. The preferred fusion-bridged name (`2,6-methano-1,3-benzoxazocine`) is not built.

### Two idle web views are built when first used instead of at launch
- The Macromolecule Viewer (Mol*) and the Alignment panel's 3D view were each a Chromium renderer created at start-up whether or not a structure or an alignment ever existed. Each now has a stable empty container from the start and builds its view on first use: a structure to show, or the container/panel being shown. The editor and the main 3D viewer stay eager. Nothing about what they draw changed; the cost moves to the first use, and `docs/PERFORMANCE_CENSUS.md` has what it measured.

### pKa predictor: the model is loaded once per session, not once per structure
- Every NEW structure sent to pkasolver (pH-dependent charges, logD, the pKa calculator and everything else that asks for a pKa) used to start a fresh Python process that spent about three seconds loading the 50-model ensemble before the 0.3-1.2 s prediction. The application now keeps one sidecar warm (`chem/pka_worker.py`, `pka_runner.py --serve`): a structure after the first costs the prediction alone, a structure already seen is still answered from the existing per-structure cache (pH was never part of that key), and the sidecar exits after two idle minutes and when the application quits. The predictions are identical to the one-process-per-structure route field for field, and `use_cache=False` (the fresh-install check) still runs a fresh process. `OPENCHEM_PKA_WORKER=0` restores the old behaviour for a machine where the worker misbehaves.

### An empty structure no longer takes the whole descriptor set down (perf census F7)
- `RDKitDescriptorProvider` raised `ZeroDivisionError` on a drawing with no atoms, because RDKit's NP-likeness scorer divides by the atom count, so an empty canvas got no descriptors at all (logged once in six idle census runs). The NP score is now refused with the same `NO_KNOWN_FRAGMENTS` answer a molecule sharing no fragment gets, and its confidence reads 0.00; every other descriptor is computed as before. No descriptor value changed.

### Naming: the indicated hydrogen of a hydro-named ring ketone
- `8-(methylsulfanyl)-5,9-dihydro-2H-purin-6-one` named another molecule (OPSIN reads a CH2 at C2); the molecule is `8-(methylsulfanyl)-5,9-dihydro-6H-purin-6-one`. The retained lookup writes the parent's default indicated hydrogen into its text and the planner's correct answer (the hydrogen on the group carbon, P-58.2.3.1) was declined because that placeholder was not among the atoms it described. Seven purin-6-one tautomers were wrong and all read back exact now, as do two more rings found in a population of odd tautomers (`2,3a,4,7-tetrahydro-3H-isoindol-3-one`, `1,3a,5,7a-tetrahydro-4H-imidazo[4,5-c]pyridin-4-one`). The 2000-row census moves 2 names, both `mismatch_formula` -> `exact`; the 1712-row panel moves none.

### Naming: the two oxygens of a carboxyl group, a ketone's neighbours, and a nuclide in a fused ring
- `CC(=[18O])OC` and `CC(=O)[18O]C` were both `methyl (1-18O)acetate`: two molecules under one name that OPSIN reads as neither, and the same for a free acid's carbonyl and hydroxyl oxygen. They are `methyl (18O)acetate` and `methyl (O-18O)acetate` now (`methyl prop-2-en-1-(18O)oate`, `propan-1-(O-18O)oic acid` for a systematic acid), each read back exact.
- `CC(=O)[15N]1CCCCC1` was `1-[(1-15N)piperidin-1-yl]ethan-1-(15N)one`, two 15N for one: a ketone's group lists its two neighbours and only its oxygen is named by `-one`. It is `1-[(1-15N)piperidin-1-yl]ethan-1-one`. A nuclide between a locant and a suffix keeps the infix's elision (`prop-2-en-1-(18O)amide`, not `prop-2-ene-1-...`).
- A nuclide in a fused ring system was a naming error or a von Baeyer name (`[1,2,4]triazolo[4,3-b]pyridazine` with a labelled bridgehead nitrogen): the ring is looked up without its nuclides for every kind of ring now. 300 census molecules with one ring nitrogen labelled (15N, or a deuterium on it), master -> now: exact 269 -> 295, unreadable 16 -> 2, naming errors 11 -> 0, wrong molecule 3 -> 2; none that was exact became anything else. The 2000-row census and the 1712-row panel do not move.

### Naming: isotopic labels are placed where OPSIN reads them, and a labelled ring is still the ring it is
- `[13cH]1ccc2ccccc2c1` was a naming error, labelled benzene `cyclohexa-1,3,5-triene`, labelled pyridine `azine`, labelled tetralin a `bicyclo[4.4.0]` name for another molecule: a nuclide anywhere in a ring made it unrecognisable. They are `(7-13C)naphthalene`, `(6-13C)benzene`, `(5-13C)pyridine` and `1,2,3,4-tetrahydro(6-13C)naphthalene` now, and the bracket sits where OPSIN reads it: after the locant of a suffix (`butan-1-(18O)amide`), after hydro prefixes (`3,4-dihydro(4-13C)quinolin-1(2H)-yl`), before `amino` and before the `oxy` of a compound alkoxy. On 400 labelled census molecules the unreadable names went from 40 to 10 and the exact ones from 290 to 331; the 2000-row census does not move. Found and not fixed: the carbonyl and the alkoxy oxygen of an ester get the same name (D-197). Details in `src/openchem/vendor/CHANGELOG.md`.

### Naming: the bonding number and the isotopic modification of the substituents choose between two parents (P-45.3, P-45.4)
- When the parent can be either of two chains that tie on everything before them, the one that carries more substituents attached through a hypervalent atom (`lambda6` before `lambda4`), then the one whose isotopically modified substituents have the lower locants (then the higher atomic number, then the higher mass number), is chosen, so `2-bromo-1-{[2-(81Br)bromopentyl]oxy}pentane` is the name on every spelling where it came out about half the time chosen by the order the SMILES atoms were written in. The Blue Book's own examples are one name each. Census: 0 of 2000 rows moved. Details in `src/openchem/vendor/CHANGELOG.md`.

### Naming: a name keeps every isotopic label, and isotopic brackets are placed where OPSIN reads them (D-193, D-195, D-196)
- `[15NH2]c1ccccc1` used to be named `aniline`, `[15N]#CCC(=O)O` `cyanoacetic acid` and `C[18O]CC(=O)O` `methoxyacetic acid`: names for the unlabelled compound. They are `(15N)aniline`, `(15N)cyanoacetic acid` and `(18O)methoxyacetic acid` now, the parent's bracket sits before the parent name (`1-bromo(4-13C)butane`, `1-phenylethan-1-(18O)one`), and a hypervalent phosphorus with five single bonds carries its lambda number (`pentamethyl-lambda5-phosphane`). A name that would still lose a label is refused, not shown. On 400 census molecules with one labelled atom, wrong-molecule names went from 86 to 2 and exact ones from 89 to 290; the 2000-row census does not move. Details in `src/openchem/vendor/CHANGELOG.md`.

### Naming: of two parents that tie, the name earlier in alphanumerical order (P-45.5)
- When the parent can be either of two chains or rings that tie on everything before it, the one whose name is earlier in alphanumerical order is chosen, so `bromo` comes before `dibromo`: `2-bromo-4-chloro-N-(2,4-dibromophenyl)aniline` is now the name on every spelling (the Blue Book's own example) where the other, `2,4-dibromo-N-(2-bromo-4-chlorophenyl)aniline`, came out about half the time, chosen by the order the SMILES atoms were written in. Names with a nuclide or a bonding number are left alone (the earlier rules are not applied across parents). Census: 0 of 2000 rows moved. Details in `src/openchem/vendor/CHANGELOG.md`.

### A renamed paper is no longer a changed paper: Knowledge Vista lookup for `index_literature.py --check`

`file` in `docs/research/literature.toml` is a locator and drifts the moment a PDF is renamed; the check used to call that a mismatch.
When [Knowledge Vista](https://github.com/xaerogonzo/knowledgevista) (`kv`, a separate local program that knows where a hash is *now*) is
installed, a held file that is not at its recorded name is looked up by sha256 (`tools/kv_client.py`; only the hash is sent) and passes as
`MOVED` if the path KV names **hashes to the recorded sha256 here** -- KV's catalog may be stale, so what it says is a lead, never
evidence. KV absent, slow, wrong-protocol, malformed or crashing changes nothing about what is checked (tests drive a mock `kv` through
each of those). `--link-kv [--write]` proposes the new optional `kv_document_id` field for held entries. OpenChem remains fully useful with
KV absent. Not changed: `tools/library_index.py` (it records no hash for a name the caller types, so there is nothing to look up by).

### An optional Knowledge Vista tab in External Tools

[Knowledge Vista](https://github.com/xaerogonzo/knowledgevista) (`kv`) is a separate local program that recognises PDFs by content, so a
paper is still found after its file is renamed. Settings > External tools gains a **Knowledge Vista** tab beside Vina and ORCA: a path,
Browse, **Locate Installed** (each candidate is *run* with `capabilities` before it is accepted) and **Test** (asks the program what it is
and which integration protocol it speaks). It has no Set Up and no Remove -- the app neither installs nor owns it -- and it says nothing
in OpenChem Studio depends on it. Every failure (no program, an unrelated `kv`, a timeout, unparsable output, a protocol this build was
not taught) is one readable sentence. `openchem.services.knowledge_vista` holds the logic; tests drive a mock `kv`.

**Not shipped: "Open in Knowledge Vista".** It was planned, and it needs a screen that shows a paper; nothing in the application does (the
literature manifest is a development record). A button with nothing to attach to would be unreachable code, so it waits for the screen.

### Naming: the principal chain has the greater number of multiple bonds (P-44.4.1.1)
- The parent chain is chosen by the number of multiple BONDS, not unsaturation endings, so a triene beats a diene of the same length: the Blue Book's P-45.2.3 examples 6 and 9 now give its name on every spelling, and a `-ylidene`/`methylidene` substituent on a shorter-unsaturated chain becomes a longer `-diene` parent (`4-ethylidene-2,3-dimethylhex-1-ene` is `4-ethyl-2,3-dimethylhexa-1,4-diene`). Measured: census 2000 rows 0 moved, panel 1712 rows 0 changed; a 700-molecule polyene sweep moved 238 names, all reading back exact with a same-length parent and more bonds. P-44.4.1.2 (more DOUBLE bonds) is still open. Details in `src/openchem/vendor/CHANGELOG.md`.

### A resource census: `tools/perf_census.py` and `docs/PERFORMANCE_CENSUS.md`

An external `psutil` sampler plus debug-only drive steps (`drive_probes.py`: `mark`, `object_census`, `loop_lag`, `tracemalloc`, `cache_probe`, `panel_cycle`, `call_window`) measure memory (private bytes), CPU, threads, handles, child processes and live widgets/timers over scripted scenarios. Nothing runs in a normal launch. First survey: a launch builds four web views and idles at ~1.08 GiB; the pH-dependent charge spawns a ~1.76 GiB-committed sidecar per uncached call; the leak hypotheses tested (dialogs, Results dock, Jobs timer) were ruled out. `psutil` is in a new `perf` dependency group.

### A headless command line: `openchem-cli`

Any registered calculator can now be run on a SMILES from a script or an agent, with no window and no Qt:
`uv run openchem-cli calculate --smiles CCO --calculator elemental_analysis`. It prints one JSON envelope --
the status in the application's own word (`status_of`), the result as plain data with its provenance,
the parameters it ran with, and what structure it was handed -- and exits 0 for ready, 1 for a limit or a
fault, 2 for a missing input and 3 for a missing sidecar. `calculators` lists all 59 with their parameters,
stage and whether the command line can run them; `commands --json` is the manifest, with every flag read
from the parser.

**A returned value is not a pass.** With no sidecar configured, `admet_ml` returns an alert and `pka` a report,
both saying "not configured"; those read `needs_setup`, not success. Measured on aspirin with a conformer,
over the 58 runnable calculators: 47 ready, 5 needs_setup, 4 needs_input, 2 inapplicable, none failed, 1.3 s in
all. A bare SMILES gave 16 "failed" results, every one "the available conformer is 2D", so `--conformer`
generates one seeded, unoptimised embedding (the embedder's own default seed is none, so it is set) and says
beside the result that the geometry is a starting one.

**It does not touch the machine.** All 58 were run with file writes, subprocesses, sockets and temp files
recorded: none did anything. `iupac_name` did (Java twice, the network, two temp files), so it is refused by name,
and a test repeats the measurement. The settings store -- the Windows registry -- is never opened, so the
pKa and ADMET sidecars refuse as `needs_setup`. A misspelt `--param` is refused (the registry would pass it
through to the calculator), and a result over `--max-bytes` is withheld whole, never cut.

It reproduces what `DescriptorService`'s calculation task does around the call rather than importing it (the task
is a `QRunnable`), so `tests/test_cli.py` runs the real task beside it for ten cases covering every status and
four result shapes and compares them; each guard was confirmed to fail on a planted fault. See
"The command line" in `docs/ARCHITECTURE.md`; the shared-function follow-up is an OPEN item there.

### P-45.2.3: of two parent structures that tie, the one whose prefixes have the lower locants in their order of citation

- Between parents that tie on the number of prefixes (P-45.2.1) and on their locant set (P-45.2.2), the senior one has the lower locants "in their order of citation in the name" (BlueBookV2.pdf p. 419). The engine took whichever parent its plan order gave first, which follows the order the SMILES atoms were written in, so one molecule had two names: `2-bromo-N-(4-bromo-2-chlorophenyl)-4-chloroaniline` (the book's) on 4 of 13 spellings and `4-bromo-N-(2-bromo-4-chlorophenyl)-2-chloroaniline`, which the book says is NOT preferred, on 9. `engine._break_parent_tie` (it was `_break_parent_stereo_tie`) names each tied parent alone, as before, and `_senior_by_citation_locants` takes the one whose prefix locants, read as the name writes them (`1,5,1,6` before `1,6,1,5`; `N,3` before `3,N`), are lowest. P-45.6 (the descriptors) follows for what it leaves tied, and only a molecule that carries stereo pays for that. Parents are compared only when they have the same name once prefixes and descriptors are set aside, and at most twelve DISTINCT ones are named (#235's bound; hypotheses it shows to name the molecule identically count once). The prefixes' locants are read with the descriptors set aside, as the book reads them for this rule ("ignoring the configuration symbols", P-45.6.2): left in, they decide how prefixes merge, and the rule ruled two of the four parent choices of P-92.5.2.2 example 5 out before the configuration comparison saw them. It is the first of these tie-breaks to reach an ACHIRAL molecule.
- The book prints **fifteen** examples (pp. 420-422), not five. Measured over 13 random spellings each: ten (1, 2, 3, 4, 5, 7, 8, 10, 14, 15) had the book's name 7, 4, 5, 8, 10, 8, 7, 8, 8 and 6 of 13 times and have it 13 of 13; 13 was already 13 of 13 (the book frames it as a numbering choice); 6 and 9 are blocked by a rule that comes first, P-44.4.1.1 (the principal chain has the greater number of multiple bonds), which is not implemented: `strategy._parent_selection_score` counts unsaturation infixes, so a diene and a triene tie, and the engine names both molecules as a diene with an ethenyl substituent on every spelling; with the bonds counted (a throwaway patch, not shipped) the rule gives the book's name for both. Examples 11 and 12 could not be named at all until D-191 and D-192 (xaerogonzo/OpenChem-Studio#238, merged while this was open) made the engine write a `[PH4]` group's lambda number and a labelled bromine's label; with both, this rule gives the book's name for them too, on 13 of 13 spellings each (example 11 in the engine's `lambda5` spelling, where the book prints the glyph). That closes #238's open defects D-194a and D-194b, and the six tests that pinned the rejected order (D-191p, D-192p, D-194a, D-194b and two rows of `tests/test_naming_providers.py`) moved to the book's names with it. The three P-45.5 examples (the name earlier in alphanumerical order, `bromo` before `dibromo`) tie on this rule and are still two names over the spellings: the next rule in line. `src/openchem/vendor/KNOWN_LIMITATIONS.md` has each, with the numbers.
- Measured. The census (2000 rows, canonical SMILES, OPSIN read-back): 3 rows moved. Two are this rule, an `N` locant against a numeral (`4-chloro-N-[4-(4-methylbenzamido)phenyl]benzamide` to `N-[4-(4-chlorobenzamido)phenyl]-4-methylbenzamide`; `1-(furan-2-yl)-N-[(2-methoxyphenyl)methyl]methanamine` to `N-[(furan-2-yl)methyl]-1-(2-methoxyphenyl)methanamine`), `exact` before and after. The third is the hydrazide fix below: the census's one `mismatch_same_formula` row, now `exact` (1958 to 1959 `exact`, 1 to 0 `mismatch_same_formula`, every other class identical). A canonical spelling cannot see an atom-order choice, so each row was also named over 6 random spellings on both trees: 55 rows had more than one name before and 50 do now (this rule stabilised the two above and the hydrazide fix three `N`/`N'` rows; none was made unstable, and no name appeared that the tree before did not already give for that row). `tools/naming_ref_compare.py` against the tree this sits on: 5 of 1712 panel names changed, all in `bluebook_tuning`, all round-trip before and after, two of them the book's own examples 3 and 15 now carrying the book's name; each is listed in `benchmarks/naming/stages/manifests/P45-2-3-citation-locants.toml`. Over the census the rule was reached on 176 of 9,317 calls to the tie-break (at every recursion depth), decided 2, tied 174 (symmetric parents), and its same-parent guard never declined.
- **A wrong molecule it exposed, and fixed.** `N,N'-dibenzoylhydrazine` came out as `N-benzoylbenzohydrazide`, which OPSIN reads as the N,N-diacyl isomer (the vendored suite's D-075f, D-088a and D-117e caught it). The two hydrazide groups of a diacylhydrazine share one N-N, `_role_primes` processed the group of the OTHER parent as well, and its roles overwrote the first's, so the parent that came out second cited the terminal nitrogen as `N`. Plan order took the half that came out right for the two symmetric molecules (24 of 24 spellings each), so nothing there was wrong until `N` (lower than `N'`) met the wrong tree; it did not for an unsymmetrical one, `O=C(C=Cc1ccc(F)cc1)NNC(=O)Cc1ccccc1`, which the census had been counting as its one wrong-locant row (`3-(4-fluorophenyl)-N-(phenylacetyl)prop-2-enehydrazide`, now `...-N'-(phenylacetyl)...`). `_role_primes` now skips a group whose acyl carbon is neither in the parent nor bonded to it; `N'-benzoylbenzohydrazide`, `N'-acetylacetohydrazide` and `N'-acetylbenzohydrazide` are one name over 24 spellings and read back.
- **One pinned name changed, and it was one of two.** `tests/test_namer_known_defects.py` pinned `CN(N=O)NN` as `2-amino-1-methyl-1-nitrosohydrazine`, the canonical spelling's name. Over 24 spellings the tree before gave that on 11 and `1-hydrazinyl-1-methyl-2-oxohydrazine` on 13 (both read back to the one molecule): two hydrazine parents tie on the key, three prefixes each, the set 1,1,2. The rule takes `1,1,2` over `2,1,1`, so it is the second name on all 24 and the row now says so. Neither is claimed to be the PIN (the four nitrogens form a chain, and the engine does not name it on that chain).
- `tests/test_namer_parent_citation_locants.py`: the book's names pinned over 16 spellings each, the same spellings splitting without the rule, both names read back to one molecule, the comparison and the wiring of `_break_parent_tie` on stand-ins, the hydrazide cases, and the open defects as strict xfails. Mutation-checked (see `docs/LESSONS.md`).

### The Windows suite runs as three shards, balanced on wall time

- Master's `test suite 2/2` timed out at its 30-minute step limit on the squash of #232 (and on the pull request behind it) with no test failed: after the stereo tests the two shards ran 1737 s and 1769 s of 1800 s (97% of the pair's capacity, 91% before). They were already balanced to 32 s, so re-pinning could not have helped; the fix is a third shard, as `tests.yml`'s own comment said. `tests.yml` runs `shard: [1, 2, 3]` and hands the script `-Splits ${{ strategy.job-total }}`, so the count is the size of the matrix and nowhere else; `tools/ci_suite_shard.ps1` has no default for it (a matrix of 2 with `--splits=3` would silently drop a third of the suite). 11 of 477 files move, all into shard 3, so shards 1 and 2 stay subsets of compositions CI has already run; the predicted wall time per shard is 1050 s to 1290 s against 1800 s. The split is balanced on `load_costs` (reported time + 0.4 s for each test that requests `qapp`, which is followed by a full `gc.collect()` outside the reported time) instead of reported time alone, which had hidden 714 s of hook in shard 1 against 394 s in shard 2; `suite-durations.json` is refreshed from CI (328 files, 882 s, to 477 files, 2398 s) and `suite-qapp-counts.json` and `--count-qapp` are new. `windows-crash-rate.yml` keeps the 2-way split its records were measured on, now stated with `-Splits 2`. `suite_shards.py`'s `--splits` now defaults to that matrix size, so a plain `--pin-new` in a PR that adds a test file pins into the table CI uses. Not yet seen in CI: how shard 3 behaves; see the lesson in `docs/LESSONS.md`.

### A hypervalent group keeps its lambda number, and a nuclide on a one-atom prefix is named (D-191, D-192)

- The Blue Book's own P-45.2.3 examples 11 and 12 (BlueBookV2.pdf p. 422) were each named as a DIFFERENT molecule. `3-[2-bromo-1-(λ5-phosphanyl)propyl]-5-chloro-4-(λ5-phosphanyl)hexanoic acid` came out with `phosphanyl` (read back C9H18BrClO2P2 for C9H22BrClO2P2), and `4-(81Br)bromo-3-[1-(81Br)bromo-2-bromopropyl]-5-chlorohexanoic acid` with no labelled atom. With OPSIN present the application withheld both ("did not parse back to this structure"), and without it showed them marked "Not verified" (measured, on the unedited tree, for both and for two minimal shapes). Both are now shown verified.
- **D-191, the bonding number.** A one-atom group was the ordinary prefix whatever its hydrogens, so PH4-, SH3-, SH5-, AsH4-, SeH3- and IH2- groups read back with two to four hydrogens fewer. They are `3-(lambda5-phosphanyl)propanoic acid`, `3-(lambda4-sulfanyl)propanoic acid`, `3-(lambda3-iodanyl)propanoic acid` and so on; `=PH3`, `=SH2`, `=SH4` and `=SeH2` (`3-(lambda4-sulfanylidene)propanoic acid`, `4-(lambda4-sulfanylidene)cyclohexan-1-one`) are no longer `thioxo`, `sulfanylidene` or a selone; and a heteroatom parent that still has a hydrogen is `methyl-lambda5-phosphane`, with the hyphen the book prints.
- **D-192, the nuclide.** A labelled halogen, hydroxy, amino, sulfanyl, selanyl, oxo or imino prefix lost its label: `3-(81Br)bromopropanoic acid`, `(81Br)bromobenzene`, `3-(15N)aminopropanoic acid`, `3-(18O)hydroxypropanoic acid`, `1,2-di[(81Br)bromo]ethane`. A labelled prefix is cited before a plain one and never merged with it (`1-(81Br)bromo-2-bromoethane`, P-82.2.2.1), and is no longer filed under its mass number: `1-ethyl-2-[(1-13C)methyl]benzene`, where it was `1-[(1-13C)methyl]-2-ethylbenzene`.
- Measured: 45 pinned rows and 10 open ones in `tests/test_namer_known_defects.py` (each name read back by OPSIN); the census over 2000 rows moved 3 names (a phosphorus with one real hydrogen, `exact` before and after, the read-back identical; the first version moved 13, ten of them an artefact of counting a carved substituent's placeholder hydrogen); the reference comparison over 1712 structures moved 2 names, both listed in a new manifest, 0 violations; the vendored suite 5632 passed; the application session 3,181 passed, 2 skipped, 25 xfailed, 0 failed; 20 of 21 undone fixes turn a test red.
- Not fixed, measured, in `src/openchem/vendor/KNOWN_LIMITATIONS.md` ("Open after D-191 and D-192"): a nuclide on an atom a retained parent name or a multi-atom prefix owns (`[15NH2]c1ccccc1` is `aniline`; the application withholds it), the parent chain of P-45.2.3 and P-45.4.1 chosen by atom order (the same molecule is named two ways over random spellings, every name reading back exact), and the parent's isotope descriptor placed where OPSIN cannot read it. The fork has not been ported.

### Seven tautomer papers are recorded in the literature manifest

- alkorta2022, rybczynski2023, claramunt2024, anandan2004, kim2007, wieder2021 and rzepiela2020 were in the library but cited nowhere in the repo (the session that fetched them was archived). Each is recorded with its DOI and sha256 from the library index and page 1, as `context_only` with a provisional `tautomerism` property (new in the closed vocabulary) and a note that it has not been read through.

### koch2019 is recorded in the literature manifest

- Koch's 2019 nitroguanidine review (held as a journal proof) is recorded in `docs/research/literature.toml`, with the two things it is useful for: a lead on nitroguanidine's water solubility (3.45 g/L at 298 K, citing McBride et al. 1951, not yet read) and the fact that its solvent table cites only a 1929 Desvergnes note, not the 1926 one behind ethyl tetryl.

### The ESOL warning cites a second, separate evidence set (EPA OPERA)

- The EPA OPERA water-solubility table holds nine aliphatic nitrate esters and nitramines (propylene dinitrate, erythrityl tetranitrate, N,N'-dinitroethylenediamine, trimethylolethane trinitrate, nitroisobutylglycerol trinitrate, 1,3-dinitroimidazolidine, butyl-NENA, mannitol pentanitrate, isosorbide mononitrate), none of them in AqSolDB. ESOL is too high on all nine, by 0.5 to 2.6 log units (mean 1.8); the AqSolDB model is within 0.3 on eight and 0.9 low on the ninth. The two aromatic N-nitro compounds in the same table are the counterexample: ESOL is within 0.15 on both N-nitroaniline and N-(4-nitrophenyl)nitramide (the warning still fires on them, so it is over-cautious there; the AqSolDB model is 1.1 low on the second). The set is kept apart from the ten measured compounds because OPERA's own sources are not traced (temperatures unstated, two values rounded to one figure, erythrityl tetranitrate possibly including a predicted figure). The warning gains one sentence saying so; the ten-compound numbers are unchanged. Evidence and the AqSolDB predictions are recorded in `tests/test_solubility.py`.

### "R precedes S" beyond the numbering: prefix order, the parent of a meso compound, the ester route

- Three more choices that went by the order the SMILES atoms were written in follow the Blue Book now. Prefixes that differ only in their descriptors are cited R before S, Z before E (P-45.6.3): the R,S di-sec-butylbenzene is `1-[(2R)-butan-2-yl]-3-[(2S)-butan-2-yl]benzene`, the book's own example, where it was that or `3-[(2S)-...]-1-[(2R)-...]benzene` by spelling, and `1-[(1Z)-prop-1-en-1-yl]-3-[(1E)-prop-1-en-1-yl]benzene` has Z at the lower locant (it had E). A meso diether or diamide, whose two halves can both be the parent, is named on the half the book prefers (P-45.6.2; a parent with a like pair of R/S descriptors before one with an unlike pair, P-44.4.1.12.2): `{[(2R,3S)-3-phenoxybutan-2-yl]oxy}benzene`. And a diester on the acyloxy form takes R at the lowest locant of its alcohol component again, `(2R)-1-[(2S)-2-(acetyloxy)propoxy]propan-2-yl acetate`: the tier that was taken out of the P-14.4 (j) change for naming a meso diester as the R,R compound is back, because the cause was the naming cache and not the tier. Open when this was written, measured: P-45.2.3 (the parent chosen by the lowest locant set in order of citation) was not implemented, and none of the book's first five examples for it was stable; it is the entry above.

### P-14.4 (j): a meso compound has one name, not one per way of writing its SMILES

- When two numberings tie on everything else, R (and Z, M, r) now takes the lower locant, as criterion (j) of P-14.4 prints: `(2R,3S)-butane-2,3-diol`, `(1R,2S)-cyclohexane-1,2-diol`, `(2R,4S)-2,4-difluoropentane`, `(2Z,5E)-hepta-2,5-dienedioic acid`. Before, the order the SMILES atoms were written in chose between the two valid descriptor sets (18 of 18 probed structures gave two names). It also numbers the `-diyl` group of a polyol's diester, so naming round 26's `(2R,3S)-butane-2,3-diyl diacetate` is R-first and one name in every atom order. What it does not reach, each measured: see `src/openchem/vendor/KNOWN_LIMITATIONS.md` and `src/openchem/vendor/CHANGELOG.md`, 2026-10-06.

### The glycerol dinitrate solubilities are checked against their primary paper

- Dunstan, Griffiths and Harvey (J. Chem. Soc. 1965, 1319; now held) measured the two dinitrates in water at 20 C (saturated at 25 C, cooled, aliquots weighed and evaporated; mean of three): 6.57 g/100 g water for the 1,2-isomer and 7.84 g/100 g for the 1,3-isomer. The handbook's 61.65 and 72.70 g/L are exactly those figures read as g per kg of solution taken as g/L, so the two values the ten-compound evidence uses are confirmed, and the density assumption shifts logS by about 0.01. The ethyl tetryl value (the handbook's source is a 1926 Desvergnes paper in a French trade journal) remains the handbook's alone: it has no DOI, the Internet Archive scans of the journal stop at 1909, and it is recorded as the weakest of the ten. Nothing in the evidence or the warning changes.

### The Ketcher notices workflow could never have worked on a real Dependabot PR, and now can

- #215's workflow used `pull_request_target` and a token stored as an ordinary Actions secret. GitHub's documentation says that for a workflow initiated by Dependabot on `pull_request_target`, when the PR's author is `dependabot[bot]` (this workflow's own condition), "the GITHUB_TOKEN will be read-only and secrets are not available" -- so on every real bump it would have taken its do-nothing branch. Found by replaying its steps and then reading the documentation for the part a replay cannot test. It now runs on **`pull_request`**, where Dependabot-initiated runs read the **Dependabot** secret store (`gh secret set NOTICES_PUSH_TOKEN --app dependabot`; the token stays in the Actions store too, for the push's own follow-up run). Because a `pull_request` run executes the PR's own copy of the workflow, its first step now lists the PR's files through the API and stands down unless they are only the two Ketcher manifests and the notices file, and the generator it runs is the base commit's, checked out by SHA; the token it is handed gets `pull-requests: read` and nothing that writes. Replayed locally on the real stale state of #211 (Dependabot's commit before my manual fix), the regenerate steps produce a notices file **byte-identical** to the commit that was made by hand, with `npm ci --ignore-scripts`. Not exercised on GitHub: no Ketcher Dependabot PR is open, and it needs the Dependabot secret to be added first.
- The handbook's references for the three second-edition values are now in the literature record: the glycerol dinitrates trace to Dunstan, Griffiths and Harvey, J. Chem. Soc. 1965, 1319 (DOI-bearing, not held); ethyl tetryl to a 1926 French trade journal (no DOI), which is the handbook's own lowest-scored source of the three.

### CL-20 is the independent test: ESOL is out by 5.4, AqSolDB by 0.1

- CL-20 (an N-nitro cage compound) is not in the curated AqSolDB data and has two independent measurements at 25 C: 4.33 mg/L (Karakaya et al. 2005) and 3.6 mg/L (Monteil-Rivera et al. 2004), logS -5.01 and -5.09. ESOL puts it at +0.39, an error of +5.4 log units, the largest of the seven compounds checked; the AqSolDB model gives -5.13, within about 0.1 of both. The second edition of the Yalkowsky and He handbook then added three more measured compounds with these groups (glycerol 1,2- and 1,3-dinitrate, ethyl tetryl), and they change the picture: ESOL overpredicts on all ten, always in the same direction, but by only 0.4 to 0.8 on those three (more than 1.0 on seven of the ten), and the AqSolDB model is NOT better on nitrate esters: 1.2 log units too low on glycerol 1,2-dinitrate, which is outside its training data (and 1.7 too high on PETN). The maintainer chose a **warning instead of a refusal**, so ESOL now answers for these compounds again: the number is returned and the seven census cells that #204 moved from Ready to Limit are back at Ready. The warning ("ESOL is not reliable for ...", with the ten-compound evidence: 0.4 to 5.4 log units too high, more than 1.0 on seven; AqSolDB within about 0.1 on CL-20 but not on nitrate esters, 1.2 too low on glycerol 1,2-dinitrate and 1.7 too high on PETN; prefer a measured value) is the FIRST line of the report's limitations, on each value row and on the solubility category, and recorded in provenance as `domain_warning`. **The ICH M9 high-solubility estimate is withheld** (UNDETERMINED, "the baseline model is known to overpredict for this molecule") for those molecules, because a regulatory-shaped PASS built on a baseline that runs high was the one output that could do harm. The `ESOL_OUTSIDE_DOMAIN` refusal code is gone from the limit-code table; choosing AqSolDB carries no warning. The eight compounds searched for in the held library (PGDN, BTTN, ETN, EDNA, DINA, dimethyl- and diethylnitramine, TNAZ) have no measured water solubility in it; TNAZ's 1.1 g/L in a held book is software-predicted. `docs/research/literature.toml` gains eight records (the two CL-20 papers, the Yalkowsky handbook, two Boddu books, three Lynch/Pennington papers) and a `solubility` property.

### A local full-text index of the PDF library

- `tools/library_index.py` reads every PDF in the held library once into a SQLite full-text index beside the folder (`<library>.index.sqlite`, never committed) and answers `search` with page-level snippets, `--near` proximity and `a | b` synonyms; `show` prints a page and `stub` drafts a `literature.toml` entry (hash, page count and a first-page DOI; the title and judgement are left to be written). It re-reads only files whose size or modification time changed, lists files with no text layer instead of silently never matching them, and needs pymupdf only to `update` (`uvx --with pymupdf`). It replaces opening every PDF to find a compound: that took minutes and stalled on a 2,643-page handbook. Tests stand in for the PDF reader (and one builds a real PDF where pymupdf is present); four mutations of the behaviours that make an index trustworthy are each caught.

### CI: a pre-registered attempt to fix the early shard 1 crash did not work

- Hypothesis: the crash is a parentless `CalculatorInspectorDialog` dying by refcount (the crashing test discards `_inspect(...)`'s return value) with its `QWebEngineView` destroyed as a child inside the dialog's destructor. Test: a `__del__` that destroys the view first, behind an env var, 100 attempts per arm on the `15:20` window, one Fisher test registered beforehand. **Result: baseline 7/100, with the change 15/100, p = 0.112: inconclusive and in the wrong direction.** The change is not merged (branch `eventfilter-hardening`); the cause is still not identified. A 3000-iteration local stress loop of the same create-and-discard pattern did not crash either.

### The ESOL refusal no longer recommends AqSolDB without saying what the evidence is

- The refusal for N-nitro and nitrate-ester groups said "Choose the AqSolDB model", which had not been measured. Measured against the six CRC Handbook values (97th ed., Table 5-153), AqSolDB is within about half a log unit on five (RDX -0.18, nitroguanidine -0.18, tetryl +0.51, nitroglycerin -0.42, isosorbide dinitrate +0.48) and 1.72 log units too soluble on PETN, against ESOL's +1.1 to +4.3. **That agreement is not evidence.** All six compounds, and the three aromatic C-nitro controls, are in the curated AqSolDB dataset (matched by InChIKey, 9,982 rows), and for RDX, tetryl, isosorbide dinitrate and trinitrobenzene its own value equals the CRC value to the second decimal: the model was scored on its own training labels. PETN's "error" is a disagreement between data sources (AqSolDB holds -3.87, the CRC -5.20) and the model reproduced the dataset's number. The message now says it matches these compounds only because they are in its training data, and prefers a measured value. The ESOL half is unaffected: ESOL was not trained on them, which is why it justifies the refusal.

### CI: the early shard 1 crash is identified; a PySide6 downgrade is not a fix

- **Bisect harness** for the Windows crash workflow: `ranges` (slices of a shard's file list, each an arm), `attempts` (fresh processes per leg, no retry), `treatments` (the same window under a different environment per arm), opt-in native minidumps (`OPENCHEM_CAPTURE_DUMPS=1`) and `OPENCHEM_PYSIDE_VERSION`; `suite_shards.py --slice=a:b`. Also fixed in it: artifact names with a colon, and an unquoted ` #` that made YAML drop the replica from the job name.
- **Finding** (`benchmarks/windows_crash/`): the crash needs `test_calculator_inspector_structure.py` after files 15-18 of shard 1 (about 14% of attempts on that window, 0 alone), is unaffected by GPU, GL and context-sharing settings, and is a **null read in `shiboken6.abi3.dll`, `Shiboken::BindingManager::releaseWrapper`**, entered from a QtGui wrapper's destructor. **Pre-registered confirmation: PySide6 6.9.3 crashed 1/100, the locked 6.11.1 8/100 (Fisher p = 0.0349); present from 6.10.0.** A related upstream report exists (stale wrapper, 6.10.2 and 6.11.1, no fix). The locked version is unchanged.
- The test `qapp` gains an env-gated `AA_ShareOpenGLContexts` switch (off by default) that the experiment showed to be irrelevant.
- **A downgrade to PySide6 6.9.3 is not a fix** (whole-suite check, exploratory, 4 legs per arm per shard): 6.9.3 crashed 8 of 8 whole-shard legs against 2 of 8 for the locked 6.11.1, at other places, inside the app's own `eventFilter` overrides (`scroll_safe.py:37`, `mol3d_viewer_backend.py:148`); the pre-registered window result stands, but the crash is not simply a 6.10 regression.

### CI regenerates the Ketcher notices on a Dependabot bump

- A Dependabot bump of `tools/ketcher-host/package-lock.json` failed suite 2/2 every time (#167, #211) because `THIRD-PARTY-NOTICES.txt` records the lockfile's hash. New `.github/workflows/ketcher-notices.yml` regenerates it and pushes one commit to the PR branch. It needs the repository secret `NOTICES_PUSH_TOKEN` (a fine-grained token, Contents read/write on this repository): a push with the built-in token would not start CI again, leaving the old red result standing. Without the secret it does nothing and says so. It is `pull_request_target`, so it runs only the base branch's generator, installs with `npm ci --ignore-scripts`, handles only Dependabot's own PRs from this repository, and never forces; `tests/test_ketcher_notices_workflow.py` holds those properties. Untested against a real bump until the next one arrives; `@dependabot recreate` on an open Ketcher PR will exercise it.

### Naming round 26: the esters of one polyol are named as the Blue Book names them

- **A polyol esterified with one acid is `<organyl>-diyl di<anion>` (P-65.6.3.3.3.1, the PIN):** `ethane-1,2-diyl diacetate`, `propane-1,3-diyl bis(chloroacetate)`, `propane-1,2,3-triyl triacetate`, `1,2-phenylene dibenzoate`, `cyclohexane-1,2-diyl diacetate`; heroin is `(5R,6S,9R,13S,14R)-4,5-epoxy-17-methyl-7,8-didehydromorphinan-3,6-diyl diacetate`, and the diacetoxy-oxo morphinan that started round 24 is `...-6-oxomorphinan-3,14-diyl diacetate`. These were `2-(acetyloxy)ethyl acetate` and so on, which the book calls acceptable in general nomenclature only. Every new name was read back by OPSIN to the identical structure, stereo included.
- **Different acids on one polyol are unchanged**, deliberately: the book's PIN (`propane-1,2,3-triyl 1,2-diacetate 3-propanoate`) is a form OPSIN cannot read in any variant tried, so it could not be checked.
- Building it fixed four things in the generic polyvalent substituent path that nothing had reached: `ethan-1,2-didiyl`, a divalent ring written `phenyl`, free valences numbered by the first alone (catechol was `1,6-phenylene`), and `methane-1,1-diyl`/`benzene-1,4-diyl` where the book prefers `methylene`/`1,4-phenylene`. See `src/openchem/vendor/CHANGELOG.md`, round 26.

### Naming round 25: stereo on four natural products, and a stable name for polyesters

- **Atropine, scopolamine, galantamine, ibogaine** keep the stereodescriptors OPSIN can read (galantamine and ibogaine are now exact). Four different causes, see `src/openchem/vendor/CHANGELOG.md`, round 25.
- **A diester no longer has a different name for each way of writing its SMILES** (heroin, diacetates of diols): the senior acid, then the lowest locants, decide which ester is the principal anion.

### CI: the shard pins guard asserted more than the pins guarantee

- `test_adding_a_test_file_moves_no_other_file` (#202) asserted that NO existing file moves when test files are added, but only PINNED files are guaranteed not to: an unpinned file is packed among the other unpinned ones, and 8 files were unpinned. It passed on master by luck of the current set, and failed in every non-crashed leg of the crash measurement's control arm (a tree with one file fewer), so it would have failed some future PR for no reason. It now asserts the pinned files only.
- **`suite_shards.py --pin-new`** pins every unpinned file at the shard it already sits in, so a PR that adds a test file can make its placement permanent without moving anyone. Run once now: the 8 unpinned files are pinned and both shard lists are identical before and after (234 and 236 files).

### CI: the pre-registered shard 2 crash measurement came back inconclusive

- Run 37395773485 (shard 2, 15 legs per arm, #197 reverted in the control): **0/15 crashed with the fix, 2/15 without, Fisher p = 0.483, inconclusive by the rule registered beforehand.** One of the two crashes is at the fix's own target (`test_result_presentation.py`, 82%); both are at the `conftest.dispose` frame. Not a finding at this n, and not reported as one. The Known-TODOs item is closed (SETTLED) and nothing further is planned.
- The control arm's 13 non-crashed legs all "failed" one test, `test_suite_shards.py::test_adding_a_test_file_moves_no_other_file`: not the docs-guard artifact the pre-registration expected, but a real flaw in that guard (it asserted that no existing file moves, which is only guaranteed for pinned files). Fixed separately.

### The line chart uses the shared zoom code

- `LineChartWidget` carried its own copy of the Ctrl+wheel zoom, Shift+wheel pan and double-click reset; the histogram and stick chart got `XZoomable`, and the line chart now uses it too. No behaviour change: its existing zoom, cursor and widget tests pass untouched (62 across the chart files), and about 60 lines of duplicate arithmetic are gone.

### Naming round 24: morphinans, colchicine, and bridged stereo

- **Names keep their stereodescriptors on bridged rings.** The app ran the naming engine without Java on PATH, so the engine's own OPSIN checks failed and dropped the stereo of every bridged centre (camphor had no `1R,4R`). Fixed in `naming_providers.py`.
- **Morphine, codeine, heroin, hydromorphone, oxycodone, naloxone, thebaine** are named on the retained `morphinan` parent (`4,5-epoxy-...-7,8-didehydromorphinan-3,6-diol`) instead of a von Baeyer pentacycle; **colchicine** is named on `benzo[a]heptalene` and no longer withheld. See `src/openchem/vendor/CHANGELOG.md`, round 24.

### CI: the Windows crash measurement is on record, and run 2 is pre-registered

- `benchmarks/windows_crash/` holds the first measurement (run 37383273300, shard 1, 10 legs per arm): **inconclusive** (4/10 crashed as-is, 6/10 with #197 reverted, Fisher p = 0.66) and **the wrong shard for the question**, since #197 targeted the shard 2 crash at about 82%. It did show that about half of shard 1's legs crash at 4-8% of the run (about 80 s in) with no frame outside pytest, which #197 does not touch.
- The README pre-registers run 2 before it is dispatched: shard 2, 15 legs per arm, one two-sided Fisher test at 0.05, no extension or pooling. The Known-TODOs item for the dispose fix is now about its own target and stays OPEN until run 2's report is committed.

### Status chips: a calculator that files its result under another name now has its chip, and Joback's chip knows before it is run

- **`nmr_database` and the other aliased calculators.** The chip beside a calculator was removed (an absence of a claim) once it had been run if the result was filed under a different name (`nmr_database` files `nmr_13c`), because no result carries the calculator that made it. The dispatcher does know: `ResultRecorded` carries the producer. The panel now attributes a result by it, so the chip reads Ready/Stale/Needs setup exactly, and pressing it opens the entry the result is filed under. If another producer later files the same name (the ab initio path also files `nmr_13c`) the first calculator has no result to show, not the other's. Checked in the real app: `nmr_database` on ethyl acetate reads Ready.
- **Joback pre-flight.** A calculator may now declare `CalculatorDefinition.preflight`, a cheap check that returns why it is certain to refuse the molecule. Joback declares its own `fragment()`, so the chip reads "Not applicable" with the uncovered atom named in its tooltip BEFORE any run (RDX and HMX; TNT, PETN and aspirin stay "Not run"). It is the refusal itself, not a second rule, it is evaluated on the same component a run would be handed, and a result always outranks it. Joback is still hidden by default.

### Compare now takes spectra: the database lookup against an ab initio run, atom by atom

- A predicted NMR spectrum is one number per nucleus, so it joins the per-atom results that "Compare with..." sets side by side, with every refusal that already protected them (another molecule, an edit between the runs, other atoms, other units, one calculation twice). The NMR view has the button. Two runs of one calculator under different settings used to give two columns with the same heading; they are now told apart by the parameters that differ (`max_spheres=2`), in the menu and the window. A refused or empty spectrum joins nothing. Checked in the real app on ethyl acetate (carbonyl 173.99 vs 171.73 ppm between two sphere settings).

### Histogram and stick charts zoom

- Ctrl+wheel zooms along x around the cursor, Shift+wheel pans, a double-click resets, and a plain wheel still scrolls the page, as on the line chart. A stick outside the window is neither drawn nor clickable; a zoomed histogram rescales its count axis to the bins in view. The stick chart keeps the whole chart's y scale, so a weak region is not blown up to look strong. The histogram's count axis also stopped repeating a label ("1, 0, 0" for a tallest bin of 1).

### CI: chase the early Windows shard 1 crash by bisecting the shard

- About half of shard 1's runs crash at 4-8% of the run (about 80 s in, roughly tests 290-650, files 11-28 of the shard) with no frame outside pytest. `windows-crash-rate.yml` gains **`ranges`** (comma-separated slices of the shard's file list, e.g. `0:28,10:28`; each is an arm, compared by the report) and **`attempts`** (fresh processes per leg, no retry, for slices where one attempt takes minutes instead of 25). `tools/suite_shards.py --slice=a:b` prints a window of a shard; an empty or malformed window is an error, never a clean pass of zero tests. Exploratory, so no pre-registered test: it narrows where the crash lives.

### CI: the crash measurement's first run, and two defects in the instrument

- First dispatch of `windows-crash-rate.yml` (run 37356155136, shard 1, master, 10 legs per arm): **the whole control arm failed**, because reverting #197 conflicts in `docs/ARCHITECTURE.md` (that section was edited after the fix). A revert conflict in prose (docs, changelog) now keeps the current text; a conflict in anything that runs still stops the leg.
- **A crash that exits non-zero after a CLEAN pytest summary was counted as an ordinary failure** (leg 5: "6535 passed ... in 1322.04s", exit 1, no fatal-exception text), so the rate read low. `ci_classify_crash.ps1` takes an optional `-ExitCode` and calls that shape a crash; only the measurement passes it, so what the CI retry retries is unchanged.
- What the as-is arm showed (informational; it is one arm, so it is a rate and not a comparison): 10 legs, 7 passed, **2 crashed at 5% after about 80 s with no frame outside pytest, 1 crashed at exit**; none at the `conftest.dispose` flush #197 targets. The early 5% crash is the unexplained kind the Known-TODOs item records.

### Click-to-cycle bonds now works with any atom tool armed

- Settings > Drawing > "A click on a bond cycles its order" worked only in the Select tool, which is rarely the tool you are in when you want to fix a bond. It now also works with **any element's atom tool** armed (C, N, O, ...), as in the reference editor: keep the element, click a bond, single -> double -> triple. The bond tool already cycled natively and is untouched. Still off by default. In an atom tool the press is withheld from Ketcher together with its release and click (without that the edit does not stick). Atoms under the pointer still belong to the atom tool. `benchmarks/visual/bond_click_cycle.json` gains N and O rows; the ketcher bundle is rebuilt. **Not yet confirmed with a real mouse in an atom tool** (the driven check dispatches the events inside the page).

### ESOL no longer answers for nitramines and nitrate esters

- ESOL is built on Crippen logP, which reads an N-nitro or nitrate-ester group as far too polar (RDX -1.65, PETN -1.19), so ESOL reported RDX as freely soluble (logS +0.03). Against the CRC Handbook's tabulated aqueous solubilities (97th ed., Table 5-153) it overpredicts by **3.60 (RDX), 4.30 (PETN), 1.79 (nitroglycerin), 2.14 (isosorbide dinitrate), 1.51 (nitroguanidine) and 1.07 (tetryl)** log units, every one in the same direction, while the three aromatic C-nitro controls from the same table (TNT, picric acid, trinitrobenzene) sit within -0.97 to +0.61. A wrong logS0 also fed the pH profile and the ICH M9 "high solubility" estimate. With ESOL selected, a molecule carrying either group is now a coded limit (`ESOL_OUTSIDE_DOMAIN`) saying so and pointing at AqSolDB; choosing AqSolDB is unaffected. A nitro group on carbon is not caught. This is a domain statement from six sourced compounds in two families, not a fitted correction, and "no known problem" is not "validated". Census moved exactly seven cells, all solubility `Ready` -> `Limit`: dinitrodiazetidine, RDX, HMX, tetryl, PETN, nitroglycerin, nitroguanidine. HMX and the diazetidine are in no CRC row; they are refused because they carry the same group.

### A table of 41 measured crystal densities of energetic molecules (survey data, not a calculator)

- `benchmarks/thermophysical/kim2008_crystal_densities.py` holds Kim et al. 2008, Table 1: 41 CSD crystal structures, each with its refcode, structure, X-ray density and the temperature of the experiment, as `ValidationRow`s (`crystal_density`, phase `crystal`, all `selection`; none is an untouched holdout, and CSD-trained methods may have seen them). Not read from the PDF at run time. **The source contradicts itself once**: Table 1 prints picric acid at 1.655 (TNT's value on the line above); Table 3 prints 1.771 and its seven deviations are arithmetic on 1.771, so the row uses 1.771. Also found: SIQKAE's printed formula lacks its hydrogens, and four names have print damage (a lost prime, `alpah`, a missing `-one`, a loose `difluoroamino`). Every structure matches its printed formula and OPSIN's reading of its (repaired) name; the cubanes and cages were built from their skeletons. `tests/test_kim2008_crystal_densities.py` pins the second printed copy of every density and the two exception sets exactly.

### The visual oracle now measures item-view header titles

- `visual_check` walked child widgets only, so a column title clipped at both ends ("Substance classification" drawn as `ostance classificat`) was invisible to it: Batch reached 12-13 painted items and Compare 5, against Properties' 40. New `HeaderSection` / `header_sections` / `clipped_headers` measure every visible horizontal-header title against its section in the header's own font, `check_surface` includes them, and the drive log prints the header-title count beside the painted-item count so a clean result says how much it covered. Driven on Batch (4 titles, 0 findings; the tolerance control still reports). Compare's table reports 0 header titles: its view has none to measure.

### Boltzmann runs publish the averaged SCF energy beside the lowest conformer's

- A Boltzmann-averaged QC run now also publishes `SCF Energy (Boltzmann-averaged)` as a descriptor (Results, Properties, run history), next to the lowest-energy conformer's own SCF energy: two clearly labelled numbers. SCF energy is the one scalar whose average is unambiguous, since the weights are computed from it. Every other scalar stays the lowest conformer's. A one-conformer run adds nothing. Decided, recorded in ROADMAP.

### An empty pKa list no longer reads as "no information": logD stops reporting logP as Henderson-Hasselbalch

- logD, CNS MPO and the BBB inputs each did `compute_pka(...) or []`, folding three situations into one: nothing configured, a run that errored, and a run that worked and had no value for this structure. The third did real damage: for an amine, logD fell into Henderson-Hasselbalch with an empty list and reported logP (2.96) labelled "Henderson-Hasselbalch on the predicted pKa values", when the protonated form at pH 7.4 is about 1.5. `pka_providers.predicted_pkas` is now the one definition of the three states. logD takes its existing labelled-approximation branch for "no prediction" and says pkasolver ran and has nothing, rather than telling the person to configure an environment that is configured; a predictor error still fails loudly. CNS MPO and the BBB inputs change no number (the pKa term is still omitted, never assumed) but say which of the three it was. A molecule with no ionizable centre no longer asks the predictor at all.
- Solubility's model comparison (`compare_models`) is now OFF by default: it ran a second sidecar process (measured ~14 s warm, ~64 s for the first call; the comments claimed ~6 s and ~300 s) for one advanced "Model disagreement" row on every default run, batch included. Tick "Compare against the other model" to get it; no number changes. Results stored under the old default recompute once.

### Solubility: a mistyped pKa asks for input instead of reading as a fault

- "3.49, 9.x" in the pKa box was filed under `PKA_FAILED`, the code for a crashed predictor, so the launcher said Failed. It is a new `PKaStatus.INVALID_INPUT`, refused as `INPUT_REQUIRED` with `missing_inputs = [pka_values (invalid)]`, so it reads Needs input and names the field. The text, not the molecule, is what is wrong, and retyping it gives an answer again (test).

### MMFF94 pH charges: a carbanion is a limit of the method, not a fault

- MMFF94's own charges sum to 0 on a drawn carbanion (formal charge -1): measured on cyclopentadienide, methyl anion, acetylide and an enolate carbon. The conservation check treated that as a bug in this application and raised `ValueError`, which read as a fault. The raw sum is MMFF94's own output, so a miss there now returns "Not covered by MMFF94" like an untypable atom; the check on the folded (implicit-hydrogen) sum, which IS this application's arithmetic, still raises. Ionic ferrocene, where this was first seen, is refused earlier now by the parent rule, so the carbanion is the case that reaches it.

### Nitroguanidine's NH2 is no longer counted as a base

- `BASIC_AMINE_SMARTS` (the one definition behind logD, solubility, the pH curves and the hERG checklist) excludes an amine on an sp2 carbon whose other nitrogen carries a nitro group: the lone pair is delocalised into a nitroimine, and nitroguanidine's conjugate acid has pKa about -0.9. An ordinary guanidine, an aminal beside a nitramine, and a real amine elsewhere on a nitroguanidine all keep their count (tests). Census cells that moved, exactly three and all for nitroguanidine: isoelectric point and pKa microspecies `Needs setup` -> `Limit` (nothing to ionise), solubility `Needs setup` -> `Ready`. Whether ESOL's number is plausible for it is a separate, still-open question.

### Feature vocabulary: the nine recorded charge-state defects are decided, and the list is empty

- Decided, not patched: a deprotonated sulfonamide is declared (`sulfonamidate`, the Blue Book's name); a protonated acyl(thio)hydrazone is declared (`hydrazidium`/`thiohydrazidium`) because excluding it would orphan its C=O, the Ertl cross-check's lesson; an oxazolinium is a cationic imidate (`imidatium`). Excluded in the pattern instead: a charged acyl nitrogen is not an amide nitrogen (protonated acylguanidine; also lactam and thioamide), and `[N+]=` is not a hydroxylamine (protonated oxime, nitronic acid). Each has a charged or negative fixture in `coverage.toml`; `known_vocabulary_defects.toml` is now empty and `test_feature_vocabulary_sweep.py` tolerates that.

### Status messages name the key Undo actually has

- "Applied '...'. Ctrl+Z undoes it." and the isotope-edit message hardcoded Ctrl+Z, so after rebinding Undo in Settings > Keyboard they told you to press a key that did something else. They now read the registry (`MainWindow._undo_hint`), and point at Edit > Undo when the shortcut is cleared. Help texts that mention Ctrl+Z are static prose and unchanged.

### External Tools pages: every control now carries a help contract

- The Settings > External Tools tabs (Vina, ORCA, pkasolver, ADMET, Java, NMR database, Storage) had 45 controls with no contract, because the bare-context guard could never build the dialog and `test_every_preference_control_carries_a_help_contract` skipped the section. Each control's contract is built from the descriptor that built it (`src/openchem/ui/dialogs/external_tools_help.py`), so a tab cannot describe a different tool than the one it sits on; the skip is gone and the whole Settings window is walked. ORCA's hidden Set Up and Remove buttons still get walked, so they say they are not offered rather than describing what they never do.

### CI: a way to measure the Windows crash, on demand

- **`windows-crash-rate.yml`** (manual dispatch only) runs one Windows shard N times per arm, each leg a single attempt with NO retry, and **`tools/crash_rate.py`** reports crashed / failed / passed per arm with a Wilson interval and, for two arms, Fisher's exact p. The control arm is the same tree with named commits reverted (`-f revert=655abcc9` for the dispose fix), so both arms run the same files in the same pinned shard. A leg that never reports is shown as MISSING and kept out of the denominator; a real test failure is reported but never counted as a crash. This is the only way to learn whether a change to the access violation did anything: it cannot be reproduced locally and three green pushes at a ~50% rate happen by chance one time in eight. Not run yet; the Known-TODOs item for the dispose fix stays OPEN until a measurement is committed.

### CI: a test file keeps its shard when another file is added

- `tools/suite_shards.py` re-packed every file by timing, so adding one test file moved about fifty others between the two Windows shards: each PR ran a shard combination master had never run, and master's green history said nothing about it (it muddied every "is this crash the flake?" question). Each file's shard is now PINNED in `tools/suite-shard-pins.json` (generated to reproduce the current split exactly: both shards' file lists are byte-identical before and after). A file with no pin is packed onto the lighter shard, which moves no pinned file; the set partitioned is still read from disk, so a new or unpinned file still runs. `--repin --splits=2` re-packs everything from the current weights, as a PR of its own. Guards: adding files moves no other file (with a control showing the unpinned packer does), stale or missing pins are bounded, balance within 25%.

### Tautomer NMR (P5), step 5 of 5: the live check, and three defects only a real run found

- **First real-ORCA run of the whole chain** (acetaldehyde / vinyl alcohol, HF STO-3G, through the real buttons: `benchmarks/visual/tautomer_nmr_live.json`, new drive steps `tautomer_nmr_run` and `tautomer_nmr_report`): distribution, then NMR on each tautomer's kept geometry, then both tautomers' referenced peaks drawn over the molecule's own 1H spectrum, with the average correctly withheld ("populations are not validated for this model"). Plumbing only; no chemistry claim at HF STO-3G.
- **ORCA's output has CRLF line ends on Windows, and the optimized-geometry regex required a bare newline**, so it found no coordinate block in any real run: a tautomer distribution kept each energy with no structure behind it (so Tautomer NMR could never start), and the same parser serves ordinary Geometry Optimization. Every fixture was LF, so every test passed. Fixed, with a CRLF regression test.
- **A stored NMR run chosen from the Runs combo left the 1D Signals tab on its "No NMR signals" placeholder** (it has no 2D drawing and the view refused to build without one), which also hid any tautomer peaks drawn onto that view. It now depicts the run from the 3D structure ORCA was given.
- **After a tautomer NMR run the Runs combo named the new run while the panel showed the molecule's own spectrum**; it now keeps naming the run whose content is on screen.

### Tautomer NMR (P5), step 4 of 5: the viewer

- **Tautomer peaks drawn over the 1D spectrum.** `NmrSpectrumWidget` draws one trace per tautomer (its own colour, sticks as tall as the hydrogens they stand for, on the molecule's own scale; labile N/O/S hydrogens dashed) and the fast-exchange average (near-black, thicker, with a dot). View state like the measured reference: never on a shielding axis, never touching a signal, and it works for a molecule with no spectrum of its own. `TautomerOverlayControls` lists a checkbox per trace with its population (only when validated) or relative energy, the average's row (disabled, with the reason, when unavailable), what the average covers, and what it leaves out, with the app's one-based atom numbers. `NmrViewWidget.set_tautomer_nmr` wires it to the viewer's nucleus choice.
- **Quantum Chemistry panel**: **Tautomer NMR...** (needs a selected distribution run with stored geometries; confirms the job count and method first), **Average NMR over conformers** (remembered, off by default), and **View Tautomer NMR...** for a stored run; the peaks go over the molecule's referenced spectrum when it has one, otherwise into their own window. Runs appear in the Runs combo as "Tautomer NMR". `chem/tautomer_nmr.tautomer_overlay` builds the traces (pure); a tautomer whose NMR failed is listed with its reason, never silently absent.

### Tautomer NMR (P5), step 3 of 5: the population-weighted fast-exchange average

- **`chem/tautomer_nmr.average_tautomer_nmr(nmr, distribution)`** combines a tautomer NMR result with the distribution's validated populations: a carbon's 13C shift is the weighted mean over the tautomers; a carbon's 1H peak is the weighted mean of its hydrogens' mean shift, only when the carbon has the same number of hydrogens in every tautomer; hydrogens on N, O, S or any heteroatom are never averaged. Each peak left out is returned with its reason, never dropped silently.
- **There is no partial average.** It is unavailable, with the reason, unless the distribution is validated and complete, the NMR result is complete and was computed from that same distribution run, every spectrum is referenced (ppm, not shieldings), the populations sum to one, the structures are stored, and the tautomers' heavy atoms correspond. Hydrogens on one carbon are merged into one peak per tautomer, so diastereotopic hydrogens are not resolved. Mutation-checked.

### CI: a crashed Windows shard is retried once, and said so out loud

- The Windows suite shards die with an access violation and no failed test on about half of master's pushes. A shard that **crashes** (a fatal exception, no pytest summary line, no test reported FAILED or ERROR; decided by `tools/ci_classify_crash.ps1`) is now rerun once, with a warning annotation naming where it died, the crashed attempt's log uploaded, and a notice if the retry passed. A real failure, a timeout, or a crash that repeats still fails the job. Each attempt keeps its own 30-minute budget (the job's limit is 65), so the gate on suite growth is unchanged. The crash annotations are the only record of the crash rate over time, which is how a fix will be judged.

### Tautomer NMR (P5), step 2 of 5: the NMR run over a distribution's tautomers

- **`QuantumChemistryService.request_tautomer_nmr`** runs `nmr` on the optimized geometry each tautomer of a stored distribution kept (its lowest calculated conformer), or, with `per_conformer`, on every succeeded conformer of that stereoisomer, which are then Boltzmann-averaged atom by atom. Sequential, one job slot for the whole run, one `TautomerNmrResultReady` and one stored run (`tautomer_nmr`). Shifts are referenced with the same cached TMS reference or scaling an ordinary NMR calculation uses; with none cached the run stops at its first result and says so, instead of publishing shieldings that read as shifts.
- **Failure handling**: a structure whose output will not parse, or whose stored geometry cannot be read, fails that tautomer and the run continues; one failed conformer fails its tautomer rather than averaging the survivors; a crash or cancellation ends the run with no result. The result is never a `SpectrumComputed`, because its atom indices are the candidates', not the user's molecule's.
- **`chem/tautomer_nmr.py`** chooses the structures from a stored result and reports, never substitutes, a tautomer with no stored geometry or no success. `TautomerNmrResult` round-trips through the project codec. No UI yet (steps 3 and 4).

### Tautomer NMR (P5), step 1 of 5: the design, and keeping each tautomer's optimized geometry

- **`docs/TAUTOMER_NMR_DESIGN.md`**: tautomer peaks on the NMR spectrum, as agreed: one trace per tautomer, plus a population-weighted fast-exchange average trace offered only for a validated, complete result; one geometry per tautomer (its lowest calculated conformer) by default, with per-conformer averaging as an optional, off-by-default setting; and the per-heavy-atom averaging rule, which excludes N/O/S hydrogens and carbons whose hydrogen count changes between tautomers, and names every exclusion.
- **The service now keeps the geometry ORCA's optimization ended at** for each succeeded tautomer candidate (`CandidateResult.optimized_molblock`, and the result entry's `optimized_molblock`); it used to read it and discard it, so a later calculation on a tautomer could only start from the embedded start geometry. No energy, model version or percentage changes.

### Tautomer distribution: a validated model now shows population percentages

- **A population percentage appears, for one model only.** `M062X def2-TZVP` with the default conformer search (revision 5, top-3 of 50 conformers) passed the preregistered validation (#192), and the service now stamps a result `validated` when a validation record matches its exact `model_version` AND the current criteria hashes and the result's candidate set is complete (`chem/tautomer_validation.validation_branch_for`; the record is `chem/data/tautomer_validation_record_v2.json`, derived from the committed artifact and refused if edited). Any other method or basis, the Full ORCA conformers setting, another RDKit release, changed criteria or an incomplete candidate set keeps percentages withheld (an incomplete set of the validated model shows energies as `ranking_only`).
- **What that does and does not mean** is stated in the result text, the User Guide and `docs/VALIDATION.md`: eight small two-state systems (four held out) is a narrow benchmark, not a general probability model.
- The two criteria/record JSONs are bundled in the frozen build (`packaging/openchem.spec`), guarded by a test, because a build missing them would silently read every result as unvalidated.

### Tautomer validation v2: the preregistered run PASSED (nothing wired yet)

- **The criteria-v2 run** (revision 5, `M062X def2-TZVP`, 61 ORCA optimizations, clean tree at `8f03ebb7`) recorded `validation_gate_outcome: passed`: all eight required systems, regression and held-out partitions both, pooled MAE 0.26 kcal/mol, largest per-system maximum error 0.99 (held-out: 0.85). The artifact, with every optimized geometry and conformer-pool record, is `benchmarks/tautomer_validation_v2/`; `docs/VALIDATION.md` states what a four-system, small-heterocycle held-out set does and does not establish.
- **No behaviour changes yet.** Results still compute as `unvalidated` and show no population percentage; the lookup that lets a matching record authorize one is a separate change.
- Adds `docs/LITERATURE_LOG.md`: every paper opened in Phase R, what it was read for and what came of it, including the dead ends.

### Tautomer validation v2: the preregistration (nothing has been run)

- **`chem/data/tautomer_validation_v2.json`** freezes a second attempt at the percentage gate for model revision 5 at `M062X def2-TZVP`, with the same tolerances as v1 (not retuned). Every system carries a `partition`: `regression` (the four v1 systems v4 was shaped on, so a pass is not independent evidence) or `held_out` (indazole, hypoxanthine and both triazoles, frozen in the manifest before v4 existed). The preregistration carries a `design_disclosure` (v4 was designed after v3 failed; the exploratory acetylacetone check; the method screen; the aggregate Goller sentence that was read; the defect fixed as revision 5) and pins the manifest and the method-screen rule by hash. Its declared model string is compared with what the code would run, and the runner refuses on any difference.
- **The closed schema** (`chem/tautomer_validation.py`) now accepts schema version 2 beside 1; v1's three content hashes are unchanged and tested against its artifact.
- **The runner** (`tools/tautomer_validation.py`) prints the ORCA job count before it starts, stores every job's optimized geometry and conformer-pool provenance (revision 3's artifact could not say which minimum a job reached), reports the gate by partition, and refuses the revision-3 file.
- **`benchmarks/tautomer_validation/method_screen/`** commits the rule, scripts, energies and results behind the method choice, with what it does not show. Three newly cited sources are registered (Perry 2025, Ganyecz 2019, Barone 2023).

### Tautomer model revision 5: azole tautomers were being merged into one candidate

- **Fixed: tautomers that differ only in which aromatic ring nitrogen carries the hydrogen were one candidate.** The candidate identity was a hash of the structure's molblock, and a molblock written for the aromatic form carries atoms and bonds but not that hydrogen count, so 1H- and 2H-indazole, 1H- and 4H-1,2,4-triazole, 1H- and 2H-1,2,3-triazole and hypoxanthine's N7-H and N9-H forms hashed identically and were deduplicated. The Tautomer Distribution calculator therefore calculated ONE structure of a two-state azole system and reported it complete (hypoxanthine kept 3 of the 8 states RDKit enumerates). The identity now also hashes the isomeric SMILES, which does carry the hydrogen placement. Found by the preregistered held-out systems' mapping check, which asked whether each reference tautomer was among the enumerated ones. `TAUTOMER_MODEL_REVISION` is 5 (a different deduplication is a different model); no model has been validated, so no percentage is affected.

### Tautomer validation: the held-out manifest, frozen before v4 exists

- **`benchmarks/tautomer_validation/heldout_manifest_v2.json`**: indazole, hypoxanthine, 1,2,3-triazole and 1,2,4-triazole, selected by a written rule that never looks at any model's behaviour, pinned by hash (`tests/test_tautomer_heldout_manifest.py`). Göller 2022's Table 1 fails its own gas/water/delta check for adenine and 1,2,3-triazole, so adenine is excluded and the 1,2,3-triazole reference is Balabin 2009's CCSD(T)/CBS 3.98 kcal/mol (which equals the value Göller's own delta column implies). The SI's structure names fixed a mis-read of the scheme drawing for 1,2,4-triazole. Four sources registered.

### Tautomer distribution model revision 4: a conformer search (no validation claim)

- **A conformer search per stereoisomer** (`chem/tautomer_conformers.py`). Revision 3 optimized one embedded geometry; for acetylacetone that start kept the enol's O-H 4.76 A from the carbonyl and the result sat 14.7 kcal/mol too high (measured, PBE0/def2-TZVP, and the cause of v3's failed preregistered gate). Now 50 ETKDG conformers (seed never 0: `randomSeed=0` returns N identical conformers), MMFF94 (UFF as a stated rule where MMFF has no parameters), the project's own `distinct_conformers` (heavy atoms plus polar H, so OH rotamers stay distinct), then the lowest 3 go to ORCA; a **Full ORCA conformers** checkbox optimizes every distinct one up to 10. Identity is the conformer's recipe, never its rank; a selection is not a truncation, a pool cut at the cap is.
- **The model identity** gains the conformer policy (engine release, effective ETKDG parameters, prune rule, prefilter rule, counts) and `TAUTOMER_MODEL_REVISION = 4`. The two modes are different models, each with its own `model_version`. Results say "lowest calculated conformer", never "lowest-energy conformer".
- **`M062X def2-TZVP`** added to the method presets. It is the method a development-set screen selected (PBE0 and a double hybrid each failed two rankings); that screen is not a validation claim.
- The result table gains Conformer, Conformers selected, Lowest calculated for stereoisomer and Conformer recipe fingerprint columns, and the provenance records every conformer pool (counts, force field, retained and selected recipes).

### Survey items 3-7: IR export, chart zoom, table export, tautomer table

- **IR JCAMP-DX export** (`chem/ir_export.py`, an **Export JCAMP-DX...** button on the IR view): the predicted bands as a labelled peak table (wavenumber, km/mol), predicted and harmonic, with the frequency scaling and any imaginary modes named and the imaginary ones left out. A peak table and not a broadened trace, because the viewer applies no lineshape; this application's own overlay import refuses peak tables by design, so the file is for other tools.
- **Line and scatter charts zoom** with **Ctrl+wheel** (around the cursor), **Shift+wheel** pans the line chart, double-click resets, and the drawing clips to the plot. A plain wheel is deliberately NOT taken: these charts sit in a scrolling reader. The NMR correlation tabs gain a **Reset Zoom** button (enabled only while zoomed). Histograms and stick charts are unchanged.
- **Every result table can be copied or saved:** right-click the Quantum Chemistry spectrum, hybrid and correlation tables and the Docking poses, Interactions, contacts and Alignment tables for **Copy table as CSV** / **Export CSV...** (what the table shows, hidden columns left out, UTF-8 with a BOM, formula-looking cells protected).
- **Tautomer distribution result: Export table (CSV)...** in its dialog, one row per candidate at full precision with the absolute and relative energy, status, stereo search, what qualifies the energy, and the model identity. The population column is blank unless the model is validated, so a file cannot carry a percentage the screen was not allowed to show. Each entry now keeps its absolute energy (additive metadata).
- Item 6 of the survey (reset settings elsewhere) needed no code: no viewer other than the NMR one has persisted settings to reset.

### IR viewer navigation and a right-click picture menu on every plot (survey items 1 and 2)

- **The IR spectrum is navigable.** Wheel-zoom around the cursor, drag to pan, double-click or the new **Reset Zoom** button to restore the full span, a cursor wavenumber readout, and bands outside the window neither drawn nor clickable. Zoom is view state only: a stick's height still means the same intensity at every zoom (the scale is the whole spectrum's strongest band), and a click now registers on release, so a drag no longer selects a band. Reuses the NMR plot's `plot_zoom` arithmetic.
- **Copy Spectrum Image** on the IR view, and a **right-click Copy picture / Save picture** on the IR spectrum, the NMR spectrum, the NMR correlation plot, the pH curve and the other chart widgets, through the same `picture_export` actions the results reader uses (a reader chart keeps its own menu, with no duplicate). A copy now says what it did even where there is no status line.
- Not verified on screen with real fonts (the offscreen renderer has none); the geometry is covered by tests.

### Tautomer distribution: the validation run, outcome `attempted_failed` (Phase O, commit 2 of 2)

- The preregistered gate was run once on commit `239f1e6a` with real ORCA at `PBE0 def2-TZVP` (20 optimizations, every tautomer complete). **It did not pass**: the ranking gate failed on cytosine, acetylacetone and 2-pyridone (acetaldimine passed), so **no population percentage is shown**; results remain `unvalidated`. The artifact is `benchmarks/tautomer_validation/tautomer_validation_artifact.json` and the outcome, with what it does and does not establish, is in `docs/VALIDATION.md`. The acetylacetone enol landing 5.3 kcal/mol above the diketo is consistent with the single-start-geometry limitation but was not verified.

### Tautomer distribution: the validation gate is preregistered (Phase O, commit 1 of 2; branch `tautomer-validation-gate`)

- **The criteria are frozen before any number exists.** `chem/data/tautomer_validation.json` declares the model under test (`PBE0 def2-TZVP`, ORCA 6.1.1, gas phase, electronic energy, no ZPE or thermal terms), the gate rules and tolerances (reference tie 1.0, MAE <= 1.0 and maximum error <= 2.0 kcal/mol, every required system on its own, no compensation between systems) and the reference values, each with its source, DOI, table, units and zero. It is a **closed schema** (an unknown key is refused, so a result cannot be carried in under another name) and `tests/test_tautomer_validation.py` pins its three content hashes. The file contains no computed value; the measured artifact and the gate outcome are the second commit.
- **Four required systems, two optional.** Cytosine (Trygubenko 2002, three application-level tautomers, CCSD(T) at the basis-set limit), acetylacetone (Belova 2014, from the Supporting Information's own energies at MP2/cc-pVTZ, not from its Table 1, which mislabels two B3LYP rows), acetaldimine/vinylamine (Fogarasi 2010, CCSD(T)/cc-pV5Z) and 2-pyridone/2-hydroxypyridine (Goller 2022, Table 4). Formamide and acetaldehyde are reported but never gate. Rotamers and E/Z isomers are not tautomers: a reference tautomer's value is the lowest of its source variants (cytosine 2a/2b is one enol).
- **A reference row that is not the quantity the model computes cannot gate.** A solvent, zero-point or thermal term, a vertical energy or an experimental equilibrium is refused at load, and a row's reference value must agree with the energy difference of the source's own printed absolute energies.
- **Disclosed before the run:** Goller 2022's own PBE0-D3(BJ)/def2-TZVP energies put 2-pyridone below 2-hydroxypyridine, against a reference that puts it above, so the 2-pyridone system is expected to miss the ranking gate. The tolerances were not loosened and the system was not made optional for that reason; a recorded `attempted_failed` is a legitimate outcome here, as it was for Miller polarizability, HLB and TSEI.
- `chem/tautomer_validation.py` holds the comparison as pure functions (tautomer-level energies, rebaselined to the lowest reference-listed tautomer on each side rather than the application's global minimum; one error per reference tautomer, not per pair) and the artifact builder, which keeps `validation_execution_status` (did the experiment run to completion) apart from `validation_gate_outcome` (`passed` / `ranking_only` / `attempted_failed` / `not_evaluable`). `tools/tautomer_validation.py` runs it through the application's own service with real ORCA.

### NMR viewer: a measured JCAMP-DX reference overlay, and export (branch `nmr-viewer-p3`)

- **Import Reference...** draws a measured 1D NMR spectrum (JCAMP-DX, `XYDATA` with a ppm or Hz axis) behind the prediction. It is a separate immutable record (`chem/nmr_measured.py`): provenance (filename, nucleus, frequency, solvent, format) plus a SHA-256 of the **original bytes**, so two different files stay distinguishable even if they render alike. **Scaling is display state** (`set_reference_scale`), the record is never rewritten, and import, scale, peak marks and clear are tested never to change a signal, `coupling_groups`, shift or integral. An FID, a non-NMR file, an Hz axis with no spectrometer frequency or an unknown unit is refused by name; a reference for another nucleus is kept but not drawn, and the note says why. Reference peaks are plain local maxima of the original trace.
- **Export** (a menu) writes the predicted spectrum from the signal list and the viewer's parameters, never from the screen: a JCAMP-DX spectrum that round-trips through this application's own reader, an SD file with explicit hydrogens and per-atom predicted shifts (atom numbers are the molfile's), and a one-page PDF. All three say they are predicted; the JCAMP-DX notes it is a first-order model. The decoupled switch reaches the export.
- Controls moved to a third toolbar row so the first rows stay readable at 1300 px.
- Not covered, by design: NTUPLES / complex (real+imaginary) NMR files and peak-table JCAMP are refused, not guessed at.

### NMR viewer: overlapping signals, explicit H, table views and palettes (branch `nmr-viewer-p2`)

- **Clicking through overlapping multiplets.** `signals_at` returns every signal under the cursor in a deterministic order (nearest, then shift, then atom indices; never container order); the first click selects the nearest and repeat clicks cycle, wrapping. The cycle ends when the cursor leaves the union of the hit regions that began it (measured in ppm, so a resize does not end it), when the view range changes, or when a new spectrum loads. Selection still goes through the existing `_select_signal`.
- **Explicit H** draws the 2D structure's implicit hydrogens as atoms on a copy (`render_2d_svg(explicit_hydrogens=...)`), keeping every heavy-atom index; the molecule, the signals and the selection are untouched.
- **The signal table is now three tabs over the same signals** (Signals, Atoms, Couplings). Every row carries the owning signal's atom-index identity, never a row number, so a selection in any tab resolves to the same signal even after the Signals table is sorted. Atom numbers are the app-wide one-based ones; a signal with no calculated coupling has no Couplings row.
- **Three fixed colour palettes** (default, colour-blind safe, high contrast) for the plot and the structure highlight together; presentation only. Part of the reset defaults. (Not persisted: no viewer setting is, and one that was would be inconsistent.)
- **The controls are now two toolbar rows.** One row overflowed into its "..." menu at 1300 px, hiding the newest controls and both Reset actions; seen only by rendering the whole viewer.

### NMR viewer: legend, Reset Settings, and report links that select the tab (branch `nmr-viewer-p1`)

- **A "Legend" checkbox** draws a key for what is on the plot (predicted signal, selected signal, and the integral and solvent line only while they are shown), in whichever top corner hides less signal. Display-only, off by default, and it never touches a signal.
- **"Reset Settings"** restores every toolbar control to its default and **keeps the zoom**; Reset Zoom keeps the settings. The defaults are one frozen `NmrViewerSettings` (`NMR_VIEWER_DEFAULTS`) read by construction, by Reset and by a test asserting a fresh viewer reports exactly them, so a control added without a default fails loudly instead of surviving a reset.
- **The Molecule Report's "Open IR" / "Open NMR" links now select the matching Quantum Chemistry tab** (they used to reveal the panel only), via `QuantumChemistryPanel.show_spectrum_tab`.

### RDKit tautomer preference ordering, and a heuristic-vs-ORCA cross-check (branch `tautomer-rdkit-ranking`)

- **The RDKit "Tautomers" generator now orders its results by RDKit's own preference score** (`TautomerEnumerator.ScoreTautomer`, the same rules that silently pick the "(canonical)" one) and labels each "heuristic rank N of M". It is not an energy and not a probability: equal scores are a **competition-ranked tie** (10, 10, 5 is rank 1, 1, 3, marked ", tied"), the raw score is stored unrounded, the RDKit version is recorded (the score is implementation-defined), no percentage or bar is drawn, and the shared grid's validated-population `score` field is never used.
- **The ORCA Tautomer Distribution result gains an "RDKit heuristic" line** comparing RDKit's most-preferred tautomer with ORCA's lowest energy, tautomer by tautomer (a multi-stereoisomer tautomer is compared once). The verdict is four-valued, `agrees` / `differs` / `tied` / `indeterminate`, and is `indeterminate` for any incomplete ORCA result. A tie on either side (RDKit scores equal, or ORCA energies within 0.5 kcal/mol, a comparison resolution and not a claim of degeneracy) is `tied`, never `differs`. Informational only: it feeds neither populations nor the validation gate.

### Tautomer Distribution enumerates undrawn stereo and represents a tautomer by its lowest stereoisomer (branch `tautomer-stereo-enumeration`)

- **Replaces #177's single pinned configuration with a real stereo search.** Every unique stereoisomer of each tautomer's undrawn centres and C=C bonds is its own ORCA job; a tautomer's energy is its **lowest successful** stereoisomer. Enantiomer pairs are calculated once (mirror image = tetrahedral tags inverted only, so E/Z isomers and diastereomers are never merged), and a drawn centre keeps its configuration.
- **Stated model assumptions, not implementation details:** one tautomer is one statistical state, enantiomer multiplicity is deduplicated and assigned unit degeneracy, and higher-energy diastereomers contribute no separate weight. They are held as a frozen `ModelPolicy`; the model version (`tautomer-boltzmann-v3|...`) is built from that structured policy, never from the English shown in the result, so rewording prose can not mint a new model.
- **Completeness is a per-tautomer state, `complete` / `incomplete` / `failed`,** and the single authority for whether populations may appear. A failed or dropped stereoisomer makes its tautomer incomplete even if another succeeded; a tautomer over the stereo cap (8 unique jobs, counted AFTER enantiomer deduplication) uses a deterministic fallback configuration and is incomplete even though its optimization succeeded. The energy baseline and a machine-readable `energy_reference` follow completeness, and an incomplete tautomer is never labelled "lowest-energy stereoisomer".
- The cost confirmation names jobs and tautomers and warns before a truncated tautomer is run. The Results panel gains "Tautomers" and "Stereochemistry" lines; the driver's `tautomer_report` can print the per-job table.

### Tautomer Distribution compares candidates in one stereo configuration (branch `tautomer-stereo-honesty`)

- **A molecule with two or more undrawn stereocentres no longer has its tautomers compared across arbitrary diastereomers.** Each candidate was embedded under its own seed, and the embedder picks an arrangement for every element the structure leaves unspecified: measured on 2,3-dimethylcyclohexanone, the keto and enol forms landed on different cis/trans ring configurations across seeds, so the reported gap mixed a tautomer difference with a diastereomer difference nobody asked about. The first candidate that embeds now decides each undrawn element's configuration from its real 3D coordinates, and every later candidate is constrained to match; an element the user drew is never touched. An undrawn C=C (the tautomer enumerator marks a bond it just made as "any", which embedded E and Z across seeds) is fixed the same way.
- **It fixes one configuration; it does not enumerate the others** (that would multiply the ORCA jobs by the number of stereoisomers). So when the fixed choice can move an energy (diastereomers or E/Z, not a lone enantiomer pair, whose energies are identical), the result says so: a "Stereochemistry" line in the Results panel's summary and a sentence in the Quantum Chemistry panel's status line. The label under each structure still shows the stereo as drawn, never the configuration that was pinned.
- The result's model version moves to `tautomer-boltzmann-v2`, since the energies now describe a different, consistent quantity; a stored stamp from v1 can never authorise a percentage under it.

### Runs history refreshes when a run finishes (branch `tautomer-live-drive`)

- **A run that finished while its molecule stayed selected never appeared in the Quantum Chemistry panel's "Runs" list**, and "View Tautomer Distribution..." stayed disabled, until you switched molecules and back. Found by driving the real app with real ORCA (`tautomer_run`/`tautomer_report` steps, `benchmarks/visual/tautomer_distribution_reachability.json`) after the unit tests and a direct-call live check had both passed -- they refreshed the list by hand, which the app never does. The panel now adds a finished run to the list straight away. Every run type had the same gap; it was only visible for tautomer runs because they show a dialog instead of painting the panel's own tabs.
- **A tautomer candidate is no longer labelled with a stereocentre nobody drew.** Racemic propylene glycol came back as `C[C@@H](O)CO`, because the label (and the drawing) were read back off the 3D start geometry, which picks one arrangement for every unspecified centre. Each candidate now carries a flat 2D drawing built from the tautomer before embedding, so an undrawn centre stays undrawn and a drawn one is kept. ORCA still gets the 3D geometry; the energies are unchanged. (A molecule with two or more unspecified centres still has its tautomers compared between arbitrary diastereomers, which can differ in energy -- not addressed here.)
- **The Results panel's entry for an energy-bearing structure set (the ORCA tautomer distribution) now says what it is.** It read "Structures 2" and nothing else: no energies, and none of "not validated" or "incomplete", which were visible only in the dialog. It now shows the relative-energy range, the energy reference, how many candidates were optimized, and whether populations are shown. Its open button, previously labelled "Send to 2D Editor..." although it opens the window with the energies, now reads "View structures and energies...".

### Tautomer Distribution results are now reachable after the fact (branch `orca-wiring-and-nmr-deferred`)

- **The ORCA Tautomer Distribution calculator's result is no longer lost the moment its dialog is closed.** It now records into the same Results panel "Showing:" list the RDKit `enumerate_tautomers` generator's own results already use, survives molecule reselection and project reload, and gets a fixed `set_id`/producer (`orca.tautomer_distribution`) matching its registered calculator id -- a latent mismatch that would have silently filed it under the wrong Properties category the moment it started being recorded.
- **The Quantum Chemistry panel's own "Runs" history gained a matching fix**: selecting a past tautomer-distribution run used to show nothing at all, even though the full result was already retained there. A new "View Tautomer Distribution..." button reopens the exact stored result for the selected run -- never auto-popped, so reselecting an unrelated molecule never interrupts with an unsolicited window.
- The RDKit "Tautomers..." row in Properties now mentions the ORCA-based alternative, and vice versa.

### IR view reachability, and a real Molecule Report bug found while adding it (branch `orca-wiring-and-nmr-deferred`)

- **A full audit of what ORCA can do versus what's reachable from Properties/Results** found one real gap: the vibrational/IR spectrum had no "open it" link the way the NMR spectrum already does. The Molecule Report's spectroscopy section now offers an "Open IR" link, routed to the Quantum Chemistry panel exactly as "Open NMR" already is.
- **While adding it, a real, previously-unknown bug surfaced in the Molecule Report's spectroscopy-fact builder**: it was iterating `context["spectra"]` -- a dict keyed by spectrum type -- directly, which iterates its *keys* rather than the spectrum objects. Every molecule-level spectroscopy fact (NMR included, not just the new IR case) has therefore shown an empty label and "0 predicted shifts" regardless of the real spectrum, silently, since this path was never exercised by a test. Fixed alongside the new IR case, with an explicit regression test for both spectrum types plus an unrecognized-type case that must never be silently routed to NMR.
- Everything else ORCA computes (the seven uniform calc types' scalar descriptors, QM surfaces, LED) was confirmed already correctly wired -- recorded as an audit result, not re-built.

### NMR viewer: a coupled/decoupled display toggle and a first-order pattern tooltip (branch `orca-wiring-and-nmr-deferred`)

- **A "Decoupled" checkbox** on the NMR viewer's toolbar, beside "Smooth rendering" -- a pure display switch collapsing every multiplet to its nominal shift in both sticks and smooth mode, computing nothing new and never touching the stored `coupling_groups`/`multiplicity`.
- **A first-order compound pattern tooltip** ("First-order pattern: qddd"-style) on hover, derived directly from a signal's real `coupling_groups` -- informational only; the Multiplicity column and the underlying `multiplicity` field are unchanged. Uses explicit `QToolTip.showText`/`hideText` rather than the passive `setToolTip()` API, so the tooltip updates immediately when the cursor moves directly between two adjacent signals with no intervening pause over empty space.
- Both were listed as "explicitly deferred" when the NMR splitting-tree fix shipped, pending the `coupling_groups` data they're built from -- both now built on it.

### Tautomer distribution: ORCA-based electronic-energy population estimates (branch `nmr-toolbar-and-tautomers`)

- **A real tautomer distribution/population calculator**, replacing the only thing that existed before: `enumerate_tautomers` silently flagging one tautomer `"(canonical)"` via an RDKit internal heuristic score, with no distribution, no energy, nothing validated. The new "Tautomers..." button on the Quantum Chemistry panel enumerates and deduplicates every distinct tautomer RDKit can reach, embeds each one in 3D with an explicit, recorded seed, and runs a real ORCA geometry optimization on every one of them, sequentially -- one combined result, not one calculation per candidate.
- **This is a gas-phase electronic-energy Boltzmann population *estimate*, not a full equilibrium probability** -- no vibrational, thermal, entropic, or solvent correction, and one optimized minimum per tautomer (no per-tautomer conformer search). A population percentage is only ever shown once checked against real reference data for the exact method/basis/weighting used; until then, each candidate's real relative energy is still shown, just not a population built from it.
- **If any candidate's geometry optimization fails to converge, no percentages are shown for any candidate.** A distribution normalized over only the survivors would be a different, weaker claim than "the distribution" -- the candidates that did succeed still report their real energies, explicitly labelled as relative to the best of the survivors rather than the true minimum, since the failed candidate could have been lower still.
- Built on the existing `chem/boltzmann.py` Boltzmann-weighting function (reused unmodified, not reimplemented) and the existing `QuantumChemistryService` sequential multi-job machinery (`_BoltzmannRun`/`_finish_conformer_job`'s own pattern for "N real ORCA jobs over N candidate structures, one combined result, one `QuantumChemistryRun`"), generalized to tautomer candidates. The result reuses the same `StructureSetResult`/structure-grid view every other generated structure set (tautomers, stereoisomers, resonance forms) already uses.
- Live-verified end to end against a real ORCA install (cyclohexanone's keto/enol tautomers): both candidates optimized and converged, the keto form came back overwhelmingly favoured, as expected. The real scientific validation study (checking computed populations against published reference data at a properly chosen level of theory, the two-gate ranking/quantitative check that decides whether a percentage ever ships) is a separate, substantial piece of work and remains open.

### NMR/IR viewer quality pass: scroll fix, honest multiplets, 1D zoom (branch `nmr-viewer-quality`)

- **Scrolling past a Nucleus/Frequency/Solvent combo box (or a QC panel spin box) on the way down a pop-out no longer silently changes it.**
  A second, different scroll-wheel bug from the one fixed on the branch below: an ordinary unfocused `QComboBox`/`QAbstractSpinBox` accepts a
  wheel event unconditionally in Qt. A new focus-gated `ScrollSafeFilter` lets the event propagate to the parent (so the page scrolls
  normally) unless the control actually has focus.
- **Two real bugs were found and fixed behind what first looked like a UX gap: isopropanol's NMR + Spin-Spin Coupling run showed no
  multiplet splitting at all.** TMS referencing was silently dropping `couplings`/`coupling_error` on every referenced spectrum (a manual
  dataclass reconstruction that never copied them over); separately, coupling extraction wasn't filtering ORCA's full coupling matrix down to
  real structural partners, so a signal's `coupling_hz` could carry chemically-irrelevant values (wrong element, wrong bond distance)
  alongside the real one. Both fixed; the 1D spectrum now states plainly which of three cases is on screen (real coupling, genuinely none
  calculated, or a parser failure) rather than leaving an unsplit "d" to read as a defect.
- **The 1D spectrum can now be zoomed and panned**, matching the 2D correlation plots' own interaction (scroll to zoom around the cursor,
  drag to pan, double-click to reset) via zoom/pan arithmetic extracted into a shared `ui/widgets/plot_zoom.py` that both widgets now use.
  Selecting a signal (a peak click, a table row, or a 3D atom click) also re-centres and zooms on that signal's full multiplet extent by
  default ("Zoom to selection", matching the reference editor's own "Zoom Follows Selection" -- an opt-out checkbox, not forced). Both the 1D and 2D plots
  now draw real intermediate numeric ticks at a "nice" spacing instead of only the axis endpoints.
- **The NMR and IR pop-outs are resizable instead of a fixed stack.** Nested `QSplitter`s (NMR: an inner [2D structure | 3D view] pair inside
  an outer [structures | spectrum | table]; IR: the same outer three, with no inner pair since IR has only one structure pane) replace the
  previous plain `QVBoxLayout`/`QHBoxLayout`. The 2D depiction's own large minimum size used to eat most of the default space regardless of
  how the rest of the window resized -- the default split now favours the spectrum instead, with every pane keeping a real minimum so no
  handle can be dragged into an unusably tiny sliver.
- **Every numeric column in the NMR signal table, the IR mode table, and the HSQC/HMBC/COSY and Hybrid tables now sorts by its real value,
  not its printed text** (`SortableItem`, already used elsewhere in the app -- these tables were simply the ones that hadn't adopted it yet).
  A "6H"/"12H" integration or a "9.0"/"18.3" ppm pair now sorts numerically rather than by digit order, and a column mixing real numbers with
  an em dash for "nothing calculated" groups the dashes at one end instead of scattering them by string comparison. Selection survives a sort
  by the row's own logical identity (an atom set, a mode's position in the spectrum, an atom pair) rather than by row position, which a sort
  changes out from under it -- the correlation tables already worked this way by construction; the NMR and IR tables needed the same fix.
  Found and fixed along the way: a freshly created `QHeaderView`'s sort indicator already points at column 0, descending, by Qt's own
  default -- so `setSortingEnabled(True)` after a table's very first population silently pre-sorted it before anyone had clicked anything
  (`docs/gotchas/qt-table-sort-indicator-default.md`).

### NMR multi-group splitting trees, Hz display, spectrum labels (branch `nmr-splitting-tree`)

- **A signal coupling to more than one distinct partner group ("m") now actually draws its real splitting, instead of falling back to one
  unsplit line.** `multiplet_lines()` used to gate rendering entirely on the structural `multiplicity` letter, which maps "m" to "no pattern" by
  construction -- so a signal with real, honest per-partner J values (propylene glycol's methine, coupled to 3 equivalent methyl H's, 2
  diastereotopic CH₂ protons, and the OH) rendered flat even though the table showed the real couplings right next to it. `NMRSignal` gains a
  `coupling_groups` field -- `(partner_count, mean_abs_J_hz)` per real equivalence-group coupling, populated for every signal -- and
  `multiplet_lines()` now cascades across every group into the real first-order product pattern (never inventing a J; only using the real ones
  already present), merging any positions that coincide. Multi-group first-order splitting is rendered from calculated ORCA J values and may
  include symmetry-completed equivalent-partner values when ORCA reports only a subset of an equivalent group -- flagged via
  `coupling_groups_inferred` and a sentence in the existing honest-coupling note, never silently presented as if every member had been directly
  reported. This is a first-order approximation, not a full spin-Hamiltonian simulation -- no roofing, no second-order effects, no magnetic
  nonequivalence. The stored `multiplicity` letter is unchanged ("m" still reads "m", matching the reference editor's own choice for genuinely complex cases);
  only what gets drawn changes.
- **The 1D spectrum can show ppm or a Hz frequency offset.** Restricted to a referenced chemical shift -- disabled on a raw-shielding spectrum,
  since isotropic shielding has no reference-frequency relationship to convert through and showing one would look like a fabricated
  experimental number. Axis, ticks, peak labels, the cursor readout, and the signal table's own column all agree and update together; the
  underlying `NMRSignal.shift` is never mutated by the display choice.
- **A live cursor coordinate readout** shows δ/Hz under the mouse while hovering the plot (`setMouseTracking` was missing, so a passive hover
  never fired `mouseMoveEvent` before), tracking the current zoom/pan viewport and clearing outside the actual plot rectangle.
- **Spectrum Labels: None / Chemical shifts / Atom indices**, applied identically to sticks and smooth mode (smooth mode drew no labels at all
  before this). "Atom indices" uses the same one-based display numbering already used throughout the app (Atom Inspector, `report_format.py`),
  not the raw 0-based RDKit index. "None" is the direct fix for two signals close enough to crowd each other's label.

### NMR viewer toolbar: Reset Zoom, Copy Spectrum Image (branch `nmr-toolbar-and-tautomers`)

- **The NMR viewer's loose row of combo boxes and checkboxes is now a `QToolBar`**, carrying every existing control (Nucleus, Frequency,
  Solvent peak, Unit, Labels, Smooth rendering, Relative integral, Zoom to selection) unchanged -- same widgets, same wiring, just a different
  container. Fixed (not movable/floatable), since this toolbar lives inside a docked panel rather than a main window.
- **Reset Zoom** and **Copy Spectrum Image** are two small, previously-missing actions now on that toolbar: Reset Zoom restores the full
  spectrum span (until now only reachable via double-click or wheeling back out); Copy Spectrum Image copies the spectrum plot itself
  (not the structure panes or the table) to the system clipboard as an image.

### Quantum Chemistry panel: run history, chart UX, help, scroll fix (branch `qc-panel-run-history`)

- **A calculation result now survives save/reload, and running a new calc_type no longer discards the last one.** Every ORCA job (NMR,
  IR, Surfaces, Boltzmann-averaged runs counted as one) is recorded as its own durable `QuantumChemistryRun`, kept apart from the generic
  per-calculator revision cache so it is never pruned when the molecule is later edited. A spin-spin coupling parse failure is now its own
  state ("Spin-spin coupling data unavailable") rather than reading identically to "no coupling for this pair."
- **One history picker for the whole panel**, newest first, with delete (project history only -- a reusable wavefunction in the quantum-
  chemistry cache is untouched) and "Compare NMR Shifts..." between two runs, refusing cleanly when their atom numbering cannot be safely
  lined up. Selecting an older run repaints every tab from its own stored geometry, wavefunction and spectra -- it never changes what
  Properties shows as the molecule's current values.
- **The 2D correlation plots (HSQC/HMBC/COSY) can be zoomed and panned** (scroll to zoom around the cursor, drag to pan, double-click to
  reset), and a cross peak can be clicked to select its table row and back, through a stable (atom_a, atom_b) identity rather than nearby
  coordinates. The 1D spectrum has a Sticks/Smooth render toggle (the smooth curve is a Lorentzian convolution whose per-signal area is
  provably proportional to integration) plus an optional cumulative "relative integral" overlay. Each tab now shows a status glyph for the
  active run, "Configure/Calibrate" are collapsed behind a "More" menu, and "Help for this tab" opens documentation specific to whichever
  tab is active (new USER_GUIDE.md sections on raw/TMS/scaled shift referencing, the 2D correlation tabs, and what the Hybrid tab merges).
- **Scrolling over any embedded 3D view (NMR, IR, Surfaces, Alignment, the Calculator Inspector, the main 3D viewer) no longer hijacks a
  scroll meant for the panel it sits in.** A `QWebEngineView` consumes wheel input for its own camera zoom unconditionally -- confirmed with
  a new `OPENCHEM_DRIVE` `wheel_trace` diagnostic that it never reaches a Qt ancestor at all, which no Python-side `wheelEvent` override
  could have fixed. Fixed once, centrally, in `Mol3DViewerBackend`: a wheel over a view that does not have focus scrolls the page instead;
  click into the view first and it zooms, the same two-step gesture every embedded map or 3D view already asks for.
- **A Boltzmann-averaged QC run's descriptors (SCF energy, HOMO/LUMO, dipole, ...) now reach Results too, from the lowest-energy conformer.**
  The "current/latest value" store PropertyPanel reads on reselect/reload above only covered a single (non-averaged) job; a Boltzmann
  sequence discarded every conformer's descriptors once it had used the SCF energy to weight the spectrum. A weighted-average SCF energy is
  also computed (reusing the same population weights `chem/boltzmann.py` uses for the spectrum) but kept in run history only, not yet
  published as a descriptor -- see docs/ROADMAP.md ("What is left, and why each one is left") for the open question that is blocking it.

### NMR: referencing, and what makes it slow (branch `nmr-referencing-and-speed`)

- **A raw NMR result no longer draws as a mirror-image spectrum.** ORCA returns isotropic shielding sigma, and a chemical shift is
  delta = sigma_ref - sigma, so the two run in opposite directions. Until someone pressed Calibrate, the 1D Signals view drew sigma on the
  descending delta axis: aliphatic carbons (high sigma) landed downfield and carbonyls upfield, with a "13C d (ppm)" label. A raw result is now
  drawn ascending, labelled sigma, and its table column says so.
- **The TMS reference now runs by itself.** After an NMR job with no cached reference for that method/basis, the service runs TMS once and
  republishes the same result as delta. The raw result still appears first. A refused or failed reference leaves the raw result, labelled sigma.
- **Recorded, not built: selecting nuclei does not make an NMR run faster.** Measured on Salvinorin A (59 atoms, B3LYP/pcSseg-1, one core,
  ORCA 6.1.1): all nuclei 743 s, 13C only 883 s, 1H only 784 s. The ground-state SCF is 8 to 10 minutes of that and is the same whichever
  nuclei are asked for; the shielding tensors themselves take 4 s. A nuclei control was written and removed for that reason. PBE/pcSseg-1
  took 214 s for 13C (about 4x, accuracy not yet benchmarked).
- **ORCA now uses several cores (Quantum Chemistry panel: "CPU cores").** It ran on one, which is why NMR took 12 minutes. Measured on the
  same Salvinorin A job, all nuclei: 1 core 743 s, 8 cores 97 s, 16 cores 111 s, so the automatic choice (half the logical cores) is capped at
  8; PBE/pcSseg-1 13C on 8 cores took 33 s. Needs Microsoft MPI (`mpiexec`, `winget install Microsoft.msmpi`); without it the box is pinned to 1,
  because a parallel input with no MPI aborts the job rather than running slowly. Benchmarked and NOT offered as a "fast" preset: on DELTA50 13C
  (209 carbons, 47 compounds, scaled against the same 11 standards) PBE/pcSseg-1 has a mean error of 3.33 ppm [95% CI 2.96, 3.72] against
  2.64 [2.28, 2.99] for B3LYP/pcSseg-1. The bar was set before either number existed: within 0.5 ppm. The 0.69 ppm gap misses it, and with
  eight cores B3LYP already takes 97 s where PBE takes 33 s.

### Post-round-14 program: nitramine hotfix, driver ledger, refusal kinds (branches `nitramine-hotfix`, `outcome-model`)

- **Settings > Conformers: an EXPERIMENTAL stop rule, off by default.** "Stop early when the lowest conformers stop changing" ends a search when no new shape would rank among the conformers the run keeps, instead of when no new shape of any energy turns up (higher-energy shapes keep arriving on a flexible molecule, which is why the default rarely stops early there). Measured by replaying 1000-embedding searches of ethylmorphine, phenomorphan and fentanyl on three seeds against the same search run to 1000: it never stopped later than the default, used about a quarter fewer embeddings, and recovered about 18 of the 20 lowest shapes against about 19 (worst run 16 of 20; the single lowest-energy shape was the same in every run). Three molecules is a small sample, hence opt-in. The stop is its own reason in the run's record (`kept_set_steady`, with `stop_rule: kept_set`) and Details says so. Driven through the REAL Settings checkbox on fentanyl in the app: stopped at 600 of 1000 embeddings, 331 distinct, 20 kept, `benchmarks/visual/conformers_early_stop.json`, verdict PASS, setting restored; seven guards were each removed to confirm a test fails.
- **Conformers: a Finish now button, and a readout that says how the search is going.** A conformer search on a flexible molecule can sample for minutes, and the only way out was Cancel, which throws every shape away. **Finish now** (beside Generate Conformers in the 3D viewer, and in a new Finish early column of the Jobs panel) ends the search after the embedding in progress and KEEPS what it found: the shapes so far are de-duplicated, ranked and shown like any run, the run's record says `finished_early`, and Details says so. It is greyed unless a search is running for that molecule, a run with nothing found yet publishes nothing rather than an empty set, and a cancel still outranks it. The readout between the arrows now reads `Sampling shapes 359/1000 - 224 found so far - lowest 20 still changing` (or `unchanged for 150`): "lowest 20" is the number the run keeps, and it says nothing about them until the archive holds that many. **Measured, not assumed:** no stop rule replaces the default, because every rule tried (a quiet batch, no new shape entering the kept set, no gain in the kept energies, sample coverage) sits on one recall-versus-embeddings curve; the one that was never worse than today's is the opt-in experimental setting in the next entry. With that setting off, a search nobody interrupts is unchanged. Driven with `benchmarks/visual/conformers_finish_now.json` on fentanyl (388 of 1000 embeddings, 240 distinct, 20 kept, verdict PASS), and each of six guards was removed to confirm a test fails.
- **A click on a bond can cycle its order (single, double, triple), if you turn it on.** Settings > Drawing, OFF by default, because in the Select tool a click on a bond selects it and cycling takes that away. It reports the same thing the number keys do, so it is one undo entry with the same refusals (aromatic, query, wedge, a broken valence); it acts only in a Select tool, on a click that did not move, and never when an atom is under the pointer or another tool is active. `benchmarks/visual/bond_click_cycle.json` drives it through the real Settings checkbox; the two guards were each removed to confirm they fail it.
- **Settings > Conformers: how many starting structures Automatic tries.** The ceiling was fixed at 1000, about a minute and a half on a flexible drug-like molecule with nothing else running. It is now a setting (10 to 5000, default 1000, so nothing changes until it is lowered). Measured on such a molecule, the conformers within 3 kcal/mol of the best that a search finds are 71% found at 300, 93% at 500 and all at 750, so 500 is roughly half the time for most of them; the setting's tooltip says so. The search does not stop sooner by itself on these molecules: it counts any shape not yet seen, and a flexible molecule keeps producing them.
- **Conformer progress no longer says "933/1000 conformers".** The number was embeddings TRIED against the search's ceiling, and a run that read 933 of 1000 and returned 30 looked like a defect. It now reads `Sampling shapes 933/1000` while the search runs. The search itself is unchanged; see the pull request for what was measured about when it stops.
- **Right-click a panel in the rail to open it beside what is showing, or to lock it open.** A left click still replaces the panel on screen. What was missing was a way to say otherwise: a panel dropped beside another, or in another area, was locked by that drop and then stayed on screen through every later click with nothing saying why, and a click on a locked panel hides nothing. The rail now shows a lock on those panels and its menu has Open beside what is showing, Lock open / Unlock, and Pin to top. Released, a panel stays released until it is moved again.
- **A nitramine crashed the structural-alert pass and took every alert with it.** `fg:hydrazine` matched the N-N bond of `N-[N+](=O)[O-]`, so
  `detect_features` raised `UndeclaredChargeState` and dropped all features for the molecule; the alert pass logged and recorded nothing, so no test
  saw it. A nitramine N-N is no longer a hydrazine, and the same nitro exclusion is applied to the one shared basic-amine SMARTS (which had counted a
  ring N bonded to a nitro N as a base and sent solubility off to predict a pKa that does not exist). Recorded, not fixed: nitroguanidine's NH2 is
  still counted as basic.
- **A driven run now ends in a verdict.** `OPENCHEM_DRIVE` collects every WARNING and traceback the app logs (de-duplicated by logger, exception,
  origin and message), asserts positive expectations (`expect_results`) as well as the absence of errors (`expect_clean`), writes
  `<script>.report.json` and exits non-zero on failure. Each scripted run writes its own `drive-<pid>.log`, because two processes rotating one log
  file is a `PermissionError` on Windows.
- **"Did not produce an answer" is now three different things.** A refusal has a KIND (`domain/refusal_kinds.py`): *limit* (the method does not
  cover the molecule), *needs input* (the method covers it and wants a number only you can give) or *needs setup* (this machine lacks something).
  Two new launcher states, `△ Needs input` and `△ Needs setup`, join the six. Kamlet-Jacobs Detonation, which read "Not applicable" for a method
  that works, now says which inputs it needs and in what units, and names both at once; a compound the method cannot use at all (nitroglycerin is
  over-oxidised) is reported as a limit *before* asking for inputs that could not help. A refusal whose code nobody classified is a fault, not a
  quiet limit.
- **A pKa predictor that ran and returned nothing is "no prediction", not "failed".** `PKaStatus.NO_PREDICTION` separates a working predictor with
  no answer for a structure (a limit of the model) from one that crashed (a fault) and from none configured (needs setup). Solubility now says
  which, and the pH-dependent curves refuse instead of drawing a one-species "curve" from an empty list.
- **A pattern defect now costs one instance, not every feature of the molecule.** The application's feature detection is tolerant: an instance it cannot
  evaluate is skipped, logged once per structure (not once per edit) and recorded as a `Completeness` on Fragment Counts and Functional Groups, so a
  partial "nothing found" is never read as a complete one; the Results reader says so above the facts. The vocabulary's own tests and the census
  keep the strict detector, so a defect stays loud where it can be fixed. The reader's status line now leads a refusal with its kind
  (“Needs input”, “Needs setup”, “Not applicable”) instead of one sentence for all three.
- **Calculators that refuse most of what people draw are no longer offered as everyday equipment.** Every calculator can now declare its support level
  (`domain/calculator_support.py`): a stage (experimental, limited or stable -- the maturity of this application's implementation, never a verdict on the published
  method) and, separately, whether it is offered by default. Thermophysical Properties (Joback) is *limited* and hidden -- measured on 2026-09-24, it refuses
  RDX, HMX and 1,3-dinitro-1,3-diazetidine and runs TNT and PETN -- and Detonation is *stable* and hidden as a specialist calculator. Properties says how many are
  hidden and opens **Settings > Calculators**, which names each with the reason, what it covers and a Learn more button to its own reference section; one setting
  offers them all and a tick offers one, and neither runs anything. The calculator reference states each calculator's level. Sixty-six older calculators are
  listed as not yet classified, and a guard lets that list only shrink.
- **Every calculator has a way to its own help.** Right-click a calculator's button and choose *About this calculator*, press F1 with its button or tick box focused, or use the
  *About this calculator* button in the dialog every calculator opens -- each lands on that calculator's own section of the reference, where the tooltip used to point at the whole
  Properties chapter. A limited or specialist calculator also states its support level and reason in its dialog, where a person who enabled it is about to run it. A new guide,
  *Comparing partial charge models*, says what each of the five charge models needs and refuses; it describes and ranks nothing, and a guard holds it to that.
- **The calculator census.** `tools/calculator_census.py` runs every registered calculator, and the always-on set, over 29 structures chosen for shape (nitramines, energetic materials,
  hydrazines, ring tertiary amines, salts, metals, a peptide, a large molecule) through the application's own service, recording what each returned (ready, limit, needs input,
  needs setup, fault) AND what the application logged while it ran. A guard fails on a fault, an error logged, a calculator that never answered, a refusal code nobody classified, or
  any cell that differs from the committed baseline. Its first run found the experimental NMR database's "not built" refusal and a 3D descriptor's "needs a conformer" reading as
  faults, and eleven calculator-specific refusal codes that read as limits only by a legacy flag; all are classified now. It also reports which calculators refuse a quarter or
  more of the panel as a limit -- a *proposal* for the limited classification, never an assignment.
- **A failure that repeats no longer fills the log.** A traceback that repeats within 30 seconds is printed once, in the file, the console and the in-app Console alike, and
  the log says it repeated: one line at the first repeat, and a count when the failure next appears. "The same failure" is defined once
  (`failure_log.py`: where it was raised, not what it said) and shared with the driven-run ledger, so a verdict and a log cannot disagree about how many
  problems there were.
- **A slow calculation can no longer read as current for a structure it was not computed on.** The calculation and the always-on descriptors were handed the live
  molecule on a worker thread, read it at several different moments while the editor went on changing it, and stamped the result with the structure version
  *when the result came back* -- so a value computed for structure A that finished after an edit to B read as current for B (AqSolDB takes about five
  minutes; a pause-then-refresh recompute makes the window routine). The molecule, its conformers and the structure version are now captured on the calling
  thread (`domain/input_snapshot.py`) and the worker reads nothing else.
- **Every feature pattern was swept over 2,187 structures, and eight defects came out.** `tests/test_feature_vocabulary_sweep.py` runs each structural-feature pattern over the census
  and naming corpora with the strict detector; eight patterns misread a sulfonamide anion, protonated acylguanidines, oximes and acylhydrazones, an oxazolinium and an N-hydroxy nitro
  group. They are recorded in `tests/fixtures/structural_features/known_vocabulary_defects.toml`, which may only shrink; fixing them needs a vocabulary decision and is not done here.
- **What drawing costs is now measured, before anything is changed.** The driven `edit_burst` step records each structural edit's latency, the longest the event loop was blocked and how
  many recalculations a burst caused (`benchmarks/visual/edit_burst_baseline.json`). It is a baseline, not a test: it measures the Python side only, not Ketcher's own JavaScript.
- **Several Calculator Inspectors can stand side by side.** The inspector was a modal window, so comparing two charge methods meant closing the first and remembering it. Each result now
  opens its own window (modeless, titled with the calculator and its method), the same result raises the window already open instead of opening a duplicate, and the cap the Batch panel
  already applies (a Chromium process each) holds here too. `expect_inspectors` in the driver counts them.
- **A "Needs input" or "Needs setup" chip now takes you to where it is fixed.** Those two states say what you have to do, so pressing them no longer just opens a reader that can only
  describe it: "Needs input" opens the calculator's settings with the missing values named above the form and the cursor on the first (nothing runs until you confirm), and "Needs setup"
  opens Settings > External Tools on the tab that sets it up. The chip's tooltip says which before you press. A calculator can now declare a parameter `required` (it has no usable default);
  "Run selected", which uses defaults, skips such a calculator and says what it wants instead of running it to a refusal you did not ask for. Detonation's two inputs, alignment's
  reference and the Lewis adduct's partner are declared this way, and the last two now name the empty field in their refusal.
- **Drawing no longer recomputes everything on every edit.** A canvas edit used to fan out to every descriptor provider, a substance perception and a structure check, so drawing
  lagged (a median 1.1 s per edit on aspirin, the event loop blocked for up to 4 s -- `benchmarks/visual/README.md`). A canvas edit is now `MoleculeChanged(during_edit=True)`: what only has
  to *know* acts at once (the version bumps, so results read Stale immediately), and what *computes* waits for `RecalculationDue`, published by `RecalcScheduler` under a policy chosen in
  Settings > Recalculation: after I pause (default, 800 ms, every edit restarts it), while I draw, or only when I ask (Tools > Recalculate Now, F5). Undo, redo, import and selecting another
  molecule still recompute at once. Two latent races the pause would have widened are closed with it: an alert or descriptor computed for structure A read as current for B whenever an edit
  landed mid-run (they were stamped with arrival time, not dispatch time), and an older run finishing late could replace a newer result. Measured on the maintainer's machine over twelve
  edits of aspirin, a new structure each: edit latency 1,121 ms -> 18 ms (median), the longest the event loop was blocked 3,993 ms -> 93 ms, full recomputations 12 -> 1. A profile of the
  first "after" run found two more costs, both fixed: the Results reader was rebuilt once per descriptor *event* (now once per turn of the event loop), and the Atom Inspector's atom table
  was rebuilt with IUPAC locants on every edit (now at the pause). Both tables are in `benchmarks/visual/README.md`; Ketcher's own JavaScript is not measured.
- **Calculators run from another panel have a real row in Properties.** Vina docking, the seven ORCA jobs and Hardness/Softness were skipped by the launcher and represented by one italic
  sentence naming a panel, so a person looking for an ab initio NMR found a hint and nothing to press. Each now has a row under **Docking**, **Quantum Chemistry** or **Lewis Acid/Base**
  ("NMR (raw shielding) > Quantum Chemistry panel"): a button with no tick box and no status chip, which shows that panel with the calculation already chosen and runs nothing.
  `ServiceExecution` gains a `panel_id`, and a guard holds every one to a panel that exists. The status line beside "Run selected" now says what the tick boxes are for ("Tick boxes to run
  several at once", then "N ticked - runs with default settings") until a real status replaces it. The Properties panel has 22 sections, not 20.
- **Two charge methods can finally be compared.** The result store keeps one result per calculator per structure, so running a second model replaced the first and the two could never be
  on screen together -- the reason comparing methods was hard. The Properties panel now keeps a short pool of the per-atom results a molecule has produced (one per method and parameters),
  and a Calculator Inspector's new **Compare with...** menu offers the others that can honestly be set beside it and opens one table: a row per atom, a column per method, a shaded
  **Spread** and each later method's difference from the first. `domain/compare.py` REFUSES what would publish a wrong difference -- a different molecule, an edit between the runs, a
  drawing beside a conformer, one protonation state beside another, different units or atoms, or the same calculation twice -- and the menu never offers a comparison it would refuse.
  Not saved with the project. Driven on ethanol: EEM against QEq disagree most at the oxygen (0.09 e).
- **A note on what Ketcher does when drawing** (`docs/KETCHER_SPIKE.md`), **corrected the same day.** It first said hover-aware hotkeys were native (hover a bond and press 1/2/3) and that a hover
  could not be produced from automation. Both were wrong. A hover CAN be produced: Ketcher's own tools set it with `editor.hover(editor.findItem(event, null), null, event)`, which needs only a
  client position, and the key has to be dispatched inside the editor's DOM. With that, hovering an atom and pressing `n` replaces it and `/` over a bond opens its properties dialog, **but a
  number over a hovered bond changes nothing** -- the bundle's hotkey table has no bond handler. So bond hover+number and click-to-cycle are new work, recorded as an OPEN item in
  `docs/ARCHITECTURE.md`; `benchmarks/visual/ketcher_hover_keys.json` asserts all three facts, so an editor upgrade that makes a number over a bond native fails it. The `ketcher_hover` step
  now sets the hover this way and asserts the result, instead of sending a real mouse move that never registered.
- **A nitro group on a ring nitrogen is named as a nitro prefix** (naming round 15, D-163). 1,3-Dinitro-1,3-diazetidine, the molecule that started the program, was shown as
  `oxido{3-[oxido(oxo)azaniumyl]-1,3-diazetidin-1-yl}(oxo)azanium`; RDX, HMX, TNAZ, N-nitropyrrolidine and the N-nitro azoles were named the same way. The engine's `nitro`
  pattern needed a carbon neighbour, so the nitro nitrogen was offered as a one-atom azanium parent that outranked the ring. They are now `1,3-dinitro-1,3-diazetidine`,
  `1,3,5-trinitro-1,3,5-triazinane`, `1,3,5,7-tetranitro-1,3,5,7-tetraazocane`, `1,3,3-trinitroazetidine`, `1-nitropyrrolidine`, `1-nitro-1H-imidazole`. Acyclic nitramines
  and N-nitroso compounds are not covered and are recorded as open. None of the existing corpora contained a nitramine, so the standing measures (census, ref-compare, frozen
  populations) all report no change and are not evidence for the fix; the nine new `D-163` rows, verified by OPSIN read-back, are.
- **The chalcogen analogue thiohydrazide, `R-C(=S)-NH-NH2`** (naming round 23, D-179). P-66.3.4 (pdf p. 672), verbatim: "Chalcogen analogues of hydrazides are named substitutively using suffixes formed by functional replacement, i.e., 'thiohydrazide', 'carbothiohydrazide'"; printed `propanethiohydrazide (PIN)` and `benzenecarbothiohydrazide (PIN)`. `fg:hydrazide`'s SMARTS matched only a carbonyl oxygen, so a thiohydrazide was never recognized as the hydrazide class at all (`CC(=S)NN` was `(1-thioxoethyl)hydrazine`). One new `thiohydrazide` FG entry mirrors `hydrazide` exactly, but three engine.py sites keyed on the literal string `"hydrazide"` also needed the new type name: N-substituent carving (Pass 2.5a), N/N' role primes, and the anchor-in-parent guard (without the last, a thiohydrazide inside a longer acid chain briefly double-counted its own carbon -- a WRONG STRUCTURE caught before it shipped). **Measured:** census and the frozen sets 0 changes (the family is rare); ref-compare 2 changes, both the book's own printed examples, 0 violations. Nine guards were each removed in turn and a row failed for eight; one (a double-counting preprocessing step, verified dead behind the anchor guard for every shape tried) is kept only so the function is right on its own, the same reasoning round 19 kept a guard for.
- **Hydrazones of a carbon-acid hydrazide are named on the hydrazide, with an N'-ylidene** (naming round 22, D-171). P-66.3.3 prints the same pattern round 19 built for the nitric/nitrous hydrazide, "N'-hexylidenenitrous hydrazide (PIN)": `CC(=O)NN=CCCCCC` was `1-acetyl-2-hexylidenehydrazine` and is `N'-hexylideneacetohydrazide`. The `fg:hydrazide` SMARTS (`data/functional_groups.json`) required both nitrogens at `NX3` (three connections), which a hydrazone's terminal `=N-` (`NX2`, double-bonded to carbon) failed; the fix is one recursive clause on the terminal nitrogen, `$([NX2;!R]=[#6])`, restricted to a carbon partner so a genuine azo/triazene nitrogen (`-NH-N=N-R`, a different class) is not mistaken for a hydrazone. Everything downstream -- the N/N' prime locants, the ylidene substituent itself -- was already general machinery (Pass 2.5a's "PCG N-substituents"), untouched. **Measured:** census 0 class changes, 40 name changes (39 exact -> exact, 1 same_connectivity -> same_connectivity, all this pattern -- the family is common in drug-like corpora); ref-compare 1 change (a heldout_v5 row, reads back both ways), 0 violations against a manifest; the frozen sets moved on 1 of 1126 and 1 of 40 rows and were scored once in aggregate, every population IDENTICAL to round 21 (`bluebook_frozen` exact 511). Two guards were each removed in turn and a control row failed.
- **Also found, not fixed:** plain thiohydrazides (`CC(=S)NN` is `(1-thioxoethyl)hydrazine`, not `acetothiohydrazide`) are a separate, pre-existing defect -- the `fg:hydrazide` SMARTS matches only `(=O)`, with no chalcogen-generic path the way carboxamide/carbothioamide share one -- recorded in `KNOWN_LIMITATIONS.md` rather than folded into this round.
- **The retained prefixes `benzyl`, `benzylidene`, `benzylidyne` are unenclosed and unsubstituted-only** (naming round 21, D-173). P-29.6.1 (pdf p. 312): "benzyl, benzylidene, benzylidyne are retained preferred prefixes"; printed "2-benzylpyridine (PIN)". `benzyl` (bond order 1) was already right; this round adds `benzylidene`/`benzylidyne` (bond orders 2/3) and reaches two hand-built compound prefixes that bypass the usual spelling substitution entirely, so even plain `benzyl` needed a second fix there. A substituted one (ring or alpha) stays systematic, per the book's own `carboxy(4-carboxyphenyl)methylidene` example. **Measured:** census 0 class changes, 10 name changes (all this family, exact both times); ref-compare 2 changes (one tuning, one the r8 `benzonitrilium` reference row), both read back, 0 violations against a manifest; the frozen set moved on 5 of 1126 rows and was scored once in aggregate: `bluebook_frozen` exact rose 510 -> 511 (one row moved equivalent -> exact), every other bucket unchanged. Ten guards were each removed in turn and a row failed.
- **Amides of the mononuclear halogen oxoacids, `R2N-X` and its `=O` homologues** (naming round 21, D-178). P-62.4 (pdf p. 528): "compounds such as `R-NH-Cl`, `R-NH-NO`, and `R-NH-NO2` are now named as derivatives of amides" -- the same reclassification round 17 built for nitro/nitroso, extended to a halogen. `CCNCl` was `(chloroamino)ethane` and is `ethylhypochlorous amide` (the book's own printed example); the fluorine, bromine and iodine analogues follow by the same rule. Iodine alone climbs the oxidation ladder to `iodous amide` and `iodic amide` (`CNI(=O)=O` had **no name at all** before -- a NAMING ERROR, not merely a non-PIN one); the book's own bromous-amide example (`R-NH-Br=O`) is **not reachable through this engine**, because RDKit's own valence table refuses a neutral tri- or pentavalent chlorine or bromine outright, so that molecule cannot even be constructed here. **Measured:** census and ref-compare 0 changes (no N-halogen structure in either); ten guards were each removed in turn and a row failed.
- **Investigated, not fixed** (`KNOWN_LIMITATIONS.md`): hydrazones of carbon-acid hydrazides (P-66.3.3 names the hydrazide; the FG-detection SMARTS that would need extending is broad enough that a self-contained fix could not be found this round), the azine/triazane/ring-N2 imino cases, the book's own inconsistent `hydrazin-1-yl` locant, a cyano group on cyanamide's own nitrogen competing with a nitro group (P-66.1.6.2's cyanamide is a preselected name of the same class as nitramide, and no printed example resolves the tie), and ethylenedinitramine (a multiplicative parent this route does not build) -- for which a candidate PIN, `ethane-1,2-diylbis(nitramide)`, is now recorded and OPSIN-verified, though not implemented.
- **`=N-NH-R` is `hydrazinylidene`, not `(R-aminoimino)`** (naming round 20, D-170). The Blue Book prints `3-amino-3-hydrazinylidenepropanoic acid (PIN)` (P-66.4.1.2, pdf p. 682) and `nitrosohydrazinylidene (preselected prefix)` (p. 717); the engine read the group as an imino group on an amino group, which OPSIN parses back correctly and which is not the name. `OC(=O)CC(N)=NN` was `3-amino-3-(aminoimino)propanoic acid` and is `3-amino-3-hydrazinylidenepropanoic acid`; `OC(=O)CC(C)=NNC` was `3-(methylaminoimino)butanoic acid` and is `3-(2-methylhydrazinylidene)butanoic acid`; an acyl hydrazone was `3-acetamidoiminobutanoic acid` and is `3-(2-acetylhydrazinylidene)butanoic acid`; round 18's stopgap `(nitramidoimino)acetic acid` is `(nitrohydrazinylidene)acetic acid`. N2's substituents are cited at 2, a lone nitro or nitroso group is unlocanted as the book prints it, and the bare group is unenclosed. An azine, a triazane and a ring nitrogen on N2 keep the imino form. **Measured:** census 2000 rows, 0 changed class and 19 changed names (all this prefix, all exact both times); ref-compare 1712 structures, the same 19 (all in the tuning population, all read back, listed in a manifest, 0 violations); the blind frozen set moved on 14 of 1126 rows and was scored once in aggregate, IDENTICAL to round 19 (`bluebook_frozen` exact 510); the tuning population gained three exact names. Each guard was removed in turn to confirm a row fails (one, the ring test, is an equivalent mutant: a ring N2 is already declined by the substituent walk). Queued, not fixed: hydrazones of carbon acid hydrazides (the census's acyl hydrazones are named on the other parent, an aldehyde or a ring, where the book names the hydrazide).
- **Nitric and nitrous hydrazides are named as such** (naming round 19, D-169). The Blue Book (P-67.1.2.6.3, pdf p. 708) makes them preselected parents, printing `N'-hexylidenenitrous hydrazide (PIN)`. `O2N-NH-NH2` was `nitrohydrazine` and is `nitric hydrazide`; `ON-NH-NH2` was `1-amino-2-oxohydrazine` and is `nitrous hydrazide`; `CNN[N+](=O)[O-]` was `1-methyl-2-nitrohydrazine` and is `N'-methylnitric hydrazide` (N is the nitrogen that bears the nitro or nitroso group, N' the terminal one); a hydrazone was a hydrazine with an ylidene and is `N'-(propan-2-ylidene)nitric hydrazide`; and a hydrazide outranks an alcohol, so `OCCNN[N+](=O)[O-]` is `N'-(2-hydroxyethyl)nitric hydrazide` and not an ethanol. A carbon hydrazide, amide, acid or ester elsewhere, an amidine, guanidine or hydrazonoyl carbon next to the nitrogen, a triazane and a ring nitrogen keep their parents. **Measured:** census 2000 rows, 0 changed class and 1 changed name (a nitrous hydrazide, exact both times); ref-compare 1712 structures, 0 changed; the blind frozen set moved on 1 of 1126 rows and was scored once in aggregate, IDENTICAL to round 18 (`bluebook_frozen` exact 510). A first version named nitroaminoguanidine as a nitric hydrazide, wrong because a guanidine outranks it; a control row caught it and a guard now stops it, and each guard was removed in turn to confirm a row fails. Queued, not fixed: the SUBSTITUENT names of a hydrazone (D-170: `3-amino-3-hydrazinylidenepropanoic acid` is printed, `3-amino-3-(aminoimino)propanoic acid` is written).
- **The `-NH-NO2` prefix is `nitramido` and `-NH-NO` is `(nitrosoamino)`** (naming round 18, D-168). Where a nitramide is not the parent, `OC(=O)c1ccc(N[N+](=O)[O-])cc1` was `4-(nitroamino)benzoic acid` and is `4-nitramidobenzoic acid`, the book's preselected prefix (P-67.1.4.3.2, pdf p. 717: "the substituent group derived from this amide by the loss of one hydrogen atom is called 'nitramido'"); `OC(=O)c1ccc(NN=O)cc1` was `4-nitrosoaminobenzoic acid` and is `4-(nitrosoamino)benzoic acid`, because `nitrosoamino` sat in the list of prefixes that need no enclosing marks though it is a substituted amino group (two of them were `3,5-dinitrosoaminobenzoic acid`, now `3,5-bis(nitrosoamino)benzoic acid`). A round-17 guard was also too loose: a hydrazone of nitramide (`C=N-NH-NO2`) was named as a nitramide with an ylideneamino prefix, and now keeps its hydrazine name until the hydrazide route (D-169) exists. **Measured:** census 2000 rows, 0 changed; ref-compare 1712 structures, 0 changed (no visible population contains either prefix); the blind frozen set moved and was scored once in aggregate, IDENTICAL to round 17 (`bluebook_frozen` exact 510, equivalent 535), so some frozen names changed and no outcome class did. Each of the five changes was removed in turn and a table row failed. Queued, not fixed: the nitric and nitrous hydrazides (D-169).
- **Nitramines and nitrosamines are named as NITRAMIDES and NITROUS AMIDES, the book's PINs** (naming round 17, D-166, D-167). Round 16 named `CN(C)[N+](=O)[O-]` `N-methyl-N-nitromethanamine` and NDMA `N-methyl-N-nitrosomethanamine`; the Blue Book (P-67.1.2.6.3, pdf p. 708) says the preferred names are based on nitric and nitrous AMIDE "in accordance with the seniority order of classes rather than as nitro and nitroso amines", and prints `(chloromethyl)(methyl)nitramide (PIN)` beside the amine form. They are now `dimethylnitramide` and `dimethylnitrous amide`; `H2N-NO2` is `nitramide` (it had no name at all, D-166); an N-nitro or N-nitroso carbamate is `ethyl nitrocarbamate` / `ethyl methyl(nitroso)carbamate` (D-167, was a hydrazine name because the carbamate split took the nitro nitrogen for a carbazate's). A carboxamide, urea, guanidine, carbamate, sulfonamide, acid or ester elsewhere outranks the amide of a mineral acid, so those keep the parent round 16 gave them; a ring nitrogen, a second nitramide group (ethylenedinitramine) and a hydrazine are left as they were. **Measured:** census 2000 rows, 0 changed; ref-compare 1712 structures, 3 names changed, all tuning and each now EQUAL to the name the book prints (`methyl(nitro)nitramide`, `(chloromethyl)(methyl)nitramide`, `isocyanatonitramide`); the blind frozen set moved on 5 of 1126 rows, scored once in aggregate: `bluebook_frozen` exact 506 -> 510, equivalent 539 -> 535, nothing else moved, `heldout_v6` identical. One census row moved on the first attempt (a nitroguanidine hydrazone named as a nitramide, a wrong parent) and a guard now stops it. Found and NOT fixed, queued as D-168: the `-NH-NO2` prefix is `nitramido` in the book and `(nitroamino)` here, and `-NH-NO` lacks its parentheses (`4-nitrosoaminobenzoic acid`). The vendored suite passes (5404), and the fork port follows.
- **Nitramines, nitroguanidine, nitrourea and nitrosamines are named with a nitro or nitroso prefix** (naming round 16, D-164, D-165). Round 15 fixed the ring cases; the acyclic ones
  were `(dimethylamino)(oxido)(oxo)azanium`, `imino{[oxido(oxo)azaniumyl]amino}methanamine` (nitroguanidine) and `1,1-dimethyl-2-oxohydrazine` (NDMA), all of which read back.
  They are now `N-methyl-N-nitromethanamine`, `N-nitroguanidine`, `N-nitrourea`, `N-methyl-N-nitrosomethanamine`, `N-methyl-N-nitroacetamide`. Nitramide itself and N-nitro carbamates
  are recorded as open. One census row moved and every other standing measure reports no change, so they are not evidence for the fix; the 18 new rows are.
- **Pointing at a bond and pressing 1, 2 or 3 sets its order.** Ketcher does nothing with those keys over a bond, so the page reports the hovered bond and the key and the
  application makes the change itself (`ChemistryEngine.edit_bond`, pushed as an `EditStructureCommand`), the way the atom menu's changes are made: one undo step, recalculated
  like any deliberate edit, every other bond and every coordinate untouched (the molfile is edited as drawn rather than sanitised, which would have rewritten a whole kekulé
  ring). Aromatic, query and wedge/hash/either bonds, and a change that would break a valence, are refused with the reason in the status bar; the order a bond already has is
  not an undo entry. Pointing at an atom is untouched. **Settings > Drawing** turns it off. Driven in the running app end to end (`benchmarks/visual/bond_order_keys.json`).
  The Ketcher bundle was rebuilt for this (the main file differs by the new interceptor and two chunk names). **Click-to-cycle is not built:** a click on a bond selects it.
- **The gate retries a crashed chunk five times, not three.** The Windows disposal crash in `test_result_presentation` hits that chunk about 30% of the time on master as well (measured 3/10 there,
  2/10 on this branch), so three in a row -- what one gate saw -- is a few percent of gates; five is a fraction of a percent. Only exit 139 is retried; any other non-zero exit is still a result.
- **Menu shortcuts can be changed: Settings > Keyboard.** Every command in the menus (and Search facts and the Command Palette) is listed with the shortcut it holds; click a box, press
  a combination, and it applies at once, survives a restart, and can be cleared or reset per command or all at once. A combination another command holds is refused and names that command
  rather than being taken from it, and one without Ctrl, Alt or Meta (unless a function key) is refused because the drawing canvas owns the bare letters and digits -- these are the
  window's shortcuts, not the editor's. A stored choice that collides with a key a later release gives another command yields to the shipped default instead of leaving both dead (Qt
  runs neither of two actions on one key). Commands are named by the key their menu contract already used, and a key several actions share (every panel's View entry) by title, in a way
  that does not depend on menu order. Driven in the running app, including the real key press (`benchmarks/visual/keyboard_shortcuts.json`).
- **The atom right-click menu changes the atom.** Ketcher's own menu had these and ours did not, so replacing it took them away: **Change *X* to** C, N, O, S, P, F, Cl, Br, I or H, **Add
  positive / negative charge**, and **Delete this atom**. Each is an edit of the structure by the chemistry engine pushed as one undoable command (`ChemistryEngine.edit_atom`), so it
  recomputes like any deliberate change, recomputes the hydrogens the new atom needs (an oxygen turned nitrogen gains its hydrogens: `CCO` -> `CCN`), and a change that would not be a
  molecule is refused with the reason instead of drawn. A first attempt through Ketcher's own atom and charge tools armed the tool and changed nothing, because its tools read pointer
  state a synthetic event does not carry; driven through the real menu, all three now work (`benchmarks/visual/atom_menu_changes.json`).
- **Right-clicking an atom and choosing Edit... now works.** It opened nothing and logged nothing: the menu dispatched Ketcher's `elementEdit` event itself with a bare object, where
  Ketcher's own callers pass an array of atom objects from the selection and hand the returned promise to an internal function that writes the answer back -- so even a dialog that opened
  could not have applied its result. It now selects the atom and double-clicks it, which runs Ketcher's own path. Driven on the real page: the Atom Properties dialog is up, Cancel leaves the
  structure alone, and Apply of a +1 charge turns ethanol into `CC[OH2+]` as one undo entry that Undo reverses.
- **The Results "Showing" list is readable.** Its popup took the width of the narrow docked box and elided entries such as "Thermophysical Properties (Joback)"; it is now as wide as its
  longest entry, and each entry carries its full text as a tooltip.

### Naming round 14 (branch `naming-round-14`)

- **Census 95.70% -> 97.95% exact** (1914 -> 1959 of 2000 structures; no row left `exact`), candidate wrong structures 0.90% -> 0.60%, embedded errors and
  refusals 1.15% -> 0.45%. The round-13 scan had never been saved and was reconstructed row by row against the r12 baseline first.
- **A sulfonamide on a ring nitrogen** (`4-(piperidine-1-sulfonyl)benzoic acid`): an acid lost its suffix and an ester was named as an ester of the
  piperidine, a different structure. **A sulfamoyl with two different N-substituents** reads `N-cyclohexyl-N-methylsulfamoyl`, not the unparsable
  `N,N-cyclohexylmethylsulfamoyl`.
- **Ring cations that had no name** (four separate roots): fused cations that are not retained rings, a cation drawn on the bridgehead nitrogen,
  a quaternary bridgehead cation with a substituent (and the quinolizidine nitrogen's locant, `4a` -> 5), and a cation inside an acyl prefix that
  lost its charge. Tricyclic cations are deliberately not covered.
- **Stereo no longer dropped** on a retained ring substituent (`[(2R)-oxolan-2-yl]methanol`, 18 census structures) or on a spiro parent at a plain
  locant. **Tropone, tropolone and hinokitiol** are named as the trienones, not as saturated cycloheptanones.
- **Ring locants:** heptacene to nonacene and the phenes now have tables derived from the fusion numbering rules; octahydroindole, the biotin skeleton
  and triazolobenzothiazole have complete tables. The four helicenes are still unnumbered.
- **Recorded, not fixed:** an N-hydroxy-N-alkyl amide inside an ester loses its N-substituent (D-162), and 41 census rows in about ten clusters, each with
  its reason. See `src/openchem/vendor/KNOWN_LIMITATIONS.md`, "Open after naming round 14".

### Naming round 13 (branch `naming-round-13`)

- **A wrong ring locant on a heterocyclic substituent, fixed (27 of the 2000 census structures, 1.35%).** `N-(5-methyl-1,3,4-thiadiazol-3-yl)acetamide`
  is now `...-2-yl...` (a monocyclic ring is numbered with its senior heteroatom at 1; a lower combined heteroatom set had outranked it), a
  benzodioxine benzo carbon is `-6-yl`/`-5-yl` and no longer `-2-yl`, azepane's carbons are no longer `azepan-1-yl`, and 1,2,3-oxadiazole is no
  longer named "1,2,5-oxadiazole" (a data row was keyed on the wrong ring; real furazan is now the systematic `1,2,5-oxadiazole`, as the Blue Book
  gives it). The application already withheld every one of these names; they are now shown.
- **A demoted ketone no longer claims its aryl carbon, fixed (13 census structures embedded an error, and a silent half no read-back can see).**
  `4-(2-oxo-2-phenylethoxy)benzoic acid` is now named instead of failing an ownership check, and `4-oxo-4-phenylbutanoic acid` is no longer
  named `3-carboxy-1-phenylpropan-1-one` (nor its amide `4-amino-4-oxo-1-phenylbutan-1-one`).
- **Measured, then fixed:** the census went from 93.45% to 95.70% of structures whose name reads back exactly, candidate wrong structures from
  2.40% to 0.90%, and embedded errors and refusals from 1.90% to 1.15%. A new ring-locant sweep (`tools/naming_ring_locant_sweep.py`) tested all
  371 curated rings at every attachable position: 295 table-backed rings were clean (0 wrong in 5,681 cases), which located the defects in the
  numbering code and data and not in the locant tables.
- **A correction to round 12's documentation:** the application does not show an embedded engine error as an unverified name; it withholds it,
  and it withholds a name whose read-back is a different structure. Three tests pin each gate on real engine output.
- **Recorded, not fixed:** an ester of an acid that also carries a ring-nitrogen sulfonamide is named as an ester of the piperidine (2 census
  rows, D-151); 11 all-carbon fused rings (acenes, phenes, helicenes) are named with a bare `-yl`; and the ring-cation family is now the largest
  remaining cluster (14 rows, 0.70%). See `src/openchem/vendor/KNOWN_LIMITATIONS.md`, "Open after naming round 13".

### Naming census scan (branch `naming-census-scan`, before round 13)

- **`tools/naming_census_scan.py` names every row of the 2000-structure census sample and reads each name back through
  OPSIN**, classifying each row (exact, same connectivity, a wrong molecule of different or same formula, unparsable, an
  embedded naming error, a refusal) and clustering the embedded-error messages. Run once over the merged round-12 engine
  it found the largest wrong-molecule cluster in the census (a 1,3,4-oxadiazol/thiadiazol-3-yl locant, 21 structures,
  1.05%, present since round 6) that no backlog row had recorded: 93.5% of the sample reads back exactly, 2.4% are
  candidate wrong structures, 1.9% are visible failures. `--compare` shows what moved since a previous scan;
  `--names-only` needs no JRE. Refuses a sample that does not match `census_sample.meta.json`'s hash.

### Naming round 9 (branch `naming-round-9`)

- **A source-backed battery first, then a fixed, ledger-enforced set of fixes:** a Blue Book PDF harvest
  (`bluebook_tuning.json`/`bluebook_frozen.json`, 1129 tuning rows), an ordinary-compound battery (`battery_r9.toml`, 306
  rows across dipeptides, salts, dyes, reagents, drugs and more), and a 2000-row frequency census, run BEFORE any fix; 13
  findings admitted into a hash-frozen ledger (`benchmarks/naming/admissions_r9.toml`), guarded by a check on item count
  and set-immutability that is never pinned to a literal cap number.
- **Wrong molecules fixed, each verified via OPSIN round-trip and a 1129-row stage comparison showing 0 structural
  regressions:** DCC (a carbodiimide) no longer names as a saturated bis-amine; two carboximidamide groups at the same
  ring position no longer collide onto one N/N' pair; a naphthalene-2,3-diyl diacetic acid no longer drops an entire
  fused ring to plain benzene; a sulfinyl bromide with an extra imine substituent no longer silently drops its bromine
  and its S=N bond (now an honest naming failure instead); a P(V) phosphine oxide no longer loses its oxidation state
  to a P(III) phosphanetriyl; an ethynediide dianion, a bicyclic phosphide anion, and an imine-nitrogen anion (butaniminide)
  no longer drop their charges to a neutral structure.
- **A preference gap closed to the book's own worked example:** the retained "-yl" acyl convention for peptide bonds
  (P-103.2.5/P-103.3.2) is now built — a closed, stereo-matched table of the 20 proteinogenic amino acids reaches
  "glycylalanine" for the book's own worked example; 14 of the ordinary-compound battery's 20 dipeptides now use the
  retained form (the other 6 all involve threonine or isoleucine, whose stereo is under-specified in that battery's own
  data, so declining is correct, not a miss).
- **A regression caught and fixed before it ever reached a commit:** a first version of the phosphide-anion classifier
  claimed an acyclic phosphide (`dimethylphosphide`) that already had a correct name through a different route, and
  rendered it wrong; the stage-comparison discipline this round follows caught it immediately, and the classifier is now
  gated to ring phosphorus only, with the regression pinned as a converse test.
- **Not done, recorded with their diagnosis** in `src/openchem/vendor/KNOWN_LIMITATIONS.md` ("Open after naming round 9"):
  a carbamimidate/oxime prefix-bracketing ambiguity (fix identified, deferred for its regression risk across all
  substituent naming), two dye-molecule ring-numbering defects (methylene blue's phenothiazine core, fluorescein's spiro
  xanthene — different root causes, neither yet isolated to a fix), and a polycarbocation needing multiplicative and
  charge-perception machinery to work together (no existing pattern to build from).
- **Instruments added:** `tools/naming_bluebook_harvest.py` (PDF extraction with a stratified hand-check),
  `tools/naming_battery_build.py` (the ordinary-compound battery, dipeptides through ChEMBL drugs), `tools/naming_census_build.py`
  / `naming_census_count.py` (the frequency census), `tools/naming_plan_trace.py` (every ranked candidate plan for a
  structure, the candidate-set proof), a per-row worker-process timeout in `naming_stage_artifact.py` (the coronene hang
  this round's own B1 measurement hit).

### Naming round 10 (branch `naming-round-10`)

- **All 4 items round 9 deferred, closed — each turned out deeper than round 9's own diagnosis:** methylene
  blue's phenothiazine ring now names correctly (`[7-(dimethylamino)phenothiazin-3-ylidene]di(methyl)azanium
  chloride`, matching PubChem's own name verbatim) — the actual bug was a third, unrelated numbering function
  whose aromaticity gate silently dropped the correct locants for charged/conjugated dye structures, not a
  missing table entry. Fluorescein's spiro-xanthene locant is fixed the same way
  (`3',6'-dihydroxyspiro[1,3-dihydro-2-benzofuran-1,9'-xanthene]-3-one`, matching its real IUPAC name) — the
  xanthene ring's own table was structurally incomplete (missing 5 of 14 real positions), which broke the
  spiro-combined numbering entirely. The carbamimidate/oxime bracketing ambiguity is fixed — the engine's
  internal structure was correct the whole time; a narrowly-scoped bracket rule now protects a non-leading
  "-oxy" prefix on a one-carbon parent, closing both the original case and a second, independent instance of
  the same bug found during diagnosis. The polycarbocation classifier now correctly engages instead of
  silently dropping both charges; composing an actual preferred name is still open, so it now raises an
  honest, precedented refusal rather than emitting a wrong molecule.
- **A discovery-only frequency check on the older backlog:** reusing round 9's frozen census sample, 6 more
  shapes from rounds 5-8's open list were measured. Two are genuinely common (a ring-nitrogen acyl on a chain
  parent, over 5x the admission threshold; a multiparent fusion hub, over 2x) and are strong candidates for a
  future round; four are genuinely rare. Nothing here was fixed — see
  `src/openchem/vendor/KNOWN_LIMITATIONS.md`, "Open after naming round 10".

### Naming round 11 (branch `naming-round-11`)

- **Two fixes, each re-verified against the current engine before being admitted:** a one-carbon ketone
  parent with two distinct ring substituents now encloses the second one
  (`(morpholin-4-yl)(phenyl)methanone`, matching P-16.5.1.3.1 — the single most common open shape in the
  backlog, 8.4% of a 2000-structure frequency census); a carbamimidoyl prefix with BOTH nitrogens substituted
  now splits into the book's own printed N'/N,N form (`4-(N'-ethyl-N,N-dimethylcarbamimidoyl)benzoic acid`,
  p. 676 verbatim) instead of the generic, OPSIN-misreadable decomposed form — gated so it does not fire when
  doing so would collide with an adjacent guanidinium group, catching a regression on the metformin-cation
  fixture before it ever reached a commit.
- **Two backlog rows re-tested and found already fixed** by other rounds' own general work, never reflected
  back into the documentation until now: a ring-nitrogen acyl prefix on a chain parent (e.g.
  "piperidine-1-carbonyl"), and the citrate-trianion / biguanidium-dication charge-ledger pair from round 7.
- **One row re-diagnosed to its actual root cause and re-deferred:** a charged acid group inside a carved
  substituent still names wrong (e.g. `sulfonato` emitted as the generic `oxidosulfonyl`), traced to a
  computed-but-never-threaded prefix value between two naming layers — broader than previously documented
  (affects a demoted carboxylate the same way, not only sulfonate) but not rushed given the shared code path.
- **A second census extension:** 6 more still-unmeasured backlog shapes. One (a fused aromatic ring cation)
  clears the frequency floor but needs ring-table triage before it names an actual defect; the other five are
  genuinely rare. See `src/openchem/vendor/KNOWN_LIMITATIONS.md`, "Open after naming round 11".

### Naming round 12 (branch `naming-round-12`)

- **A charged acid group inside a substituent now keeps its charge in the right words.** A carboxylate or
  sulfonate on a substituent chain was named atom by atom (`3-carboxy-4-(2-oxido-2-oxoethyl)benzoate`,
  `4-[(oxidosulfonyl)methyl]benzoate`); it is now `3-carboxy-4-(carboxylatomethyl)benzoate` and
  `4-(sulfonatomethyl)benzoate` (P-65.6.2.3.1). The information was correct in the outer plan and lost when
  the substituent was named by a fresh, recursive call; the fix re-derives it from the fragment itself.
  A first version broke a thiolate-plus-carboxylate case (`D-121u`) and was caught by the known-defects suite
  before commit. Of 292 charged structures in the census sample, one other name changed (an aminophosphonate
  zwitterion, now with `carboxylato`), and it reads back.
- **The fused-ring-cation signal from round 11 was triaged and not admitted:** 8 of its 36 hits (and 6 more
  cationic ring systems outside the proxy) fail to name, visibly and never as a wrong molecule, but they are
  spread over about ten different ring systems; the largest is 4 of 2000, under the 10-structure floor.
- **New tooling:** `tools/naming_stage_artifact.py --frozen-impact <sealed stage>` tells, without revealing a
  row, whether a change moved any frozen-population name. See
  `src/openchem/vendor/KNOWN_LIMITATIONS.md`, "Open after naming round 12".

### Naming round 8 (branch `naming-round-8`)

- **Wrong molecules fixed, each found by a test that could not have passed before:** the trianion of a tricarboxylic
  acid (citrate) was named with one carboxylate as a neutral prefix, two charges for three sites; the biguanidium
  cation was named as a dication; every protonated or alkylated aminopyridine, dialkyl triazolium and
  benzotriazolium was another molecule; a lysine or histidine zwitterion beside a salt was named for the wrong
  ionisation state; an isothiourea's demoted prefix `(aminosulfanylmethylidene)amino` was read by OPSIN as another
  molecule (the one wrong structure `heldout_v4` had held). All are correct now, and a name that reads back as a
  different TAUTOMER (PubChem's own metformin drawing, proguanil) is shown with a note instead of being withheld.
- **Names that were right and not the book's** now match it: `2-hydroxypropane-1,2,3-tricarboxylic acid`, `1H-imidazol-3-ium`
  (and protonated benzimidazole, which was a refusal), condensed guanidines and ureas including `diimidotricarbonimidic
  diamide` and the skeletal-replacement names for n >= 5, `N-acetylbenzamide` for the imide parent, the pseudoketones
  (`1-(piperidin-1-yl)propan-1-one`, `bis(phenyldiazenyl)methanone`), acid hydrazides ranked below acids, ring cations
  above every junior group, `4-sulfonatobenzoate` and `2-oxidobenzoate` for mixed-class polyanions.
- **Found by naming ordinary compounds, and in no benchmark row:** acrylamide was `prop-2-eneamide` and allylamine
  `prop-2-ene-1-amine` (now `prop-2-enamide`, `prop-2-en-1-amine`); an oxime ether was `(methyloxyimino)` (now
  `methoxyimino`); the Weinreb amide was `methyl acetylmethylazinite` (now `N-methoxy-N-methylacetamide`), and
  `N-methoxymethanamine`, `N-ethoxyaniline` are named as the book prints them; biacetyl was `3-oxobutan-2-one` (now
  `butane-2,3-dione`); dimethyl carbonate was `dimethoxyoxomethane`; amyl nitrate was `1-(nitrooxy)pentane` (now `pentyl
  nitrate`); phosphonium and sulfonium cations are named on the cation, not on an amide or alcohol beside them; a ring-nitrogen
  amide on a ring is `4-(piperidine-1-carbonyl)benzoic acid`; carbonyldiimidazole no longer crashes the engine and is
  `bis(1H-imidazol-1-yl)methanone`; an embedded engine error is never shown as a name.
- **Measured:** the new 60-row addendum panel goes from 8 wrong molecules, 2 oracle errors and 2 ownership holes to none of
  them (exact 20 to 44); the round-7 panel's exact rows 79 to 91; against the engine the round began with, 37 of 543
  structures changed, none structurally regressed, 13 went from unreadable to reading back. The fresh `heldout_v5` (40 rows,
  scored once, aggregates only) has ZERO wrong structures; the tuning populations moved only where the round meant them to.
- **Instruments added:** `tools/naming_ref_compare.py` (two engines, one manifest of expected changes), `tools/naming_probe.py`
  (the ordinary-compound battery, with the plans that failed to execute), `tools/naming_app_check.py` (the driven check),
  a pinned-name snapshot of 200 shapes no corpus contains, the KNOWN_DEVIATION registry, and the naming-consumer manifest.
- **Not done, recorded with their targets** in `src/openchem/vendor/KNOWN_LIMITATIONS.md` ("Open after naming round 8"):
  peptide acyl prefixes, a charged acid group inside a substituent, carbazate esters, chloroformates and polynitrates,
  the P-15.3 multiplicative constructions, the silicon rows, fusion, and a thiolate beside an acid anion.

### Naming round 7 (branch `naming-round-7`)

- **Anions that carry another group are named as anions.** A carboxylate or sulfonate beside a
  hydroxy, amino or sulfanyl group, a second acid or a nitro group used to come out with `oxido`
  prefixes on the wrong parent: salicylate as `2-oxidooxomethylphenol` (a different molecule),
  lactate as `1-oxido-1-oxopropan-2-ol`. They are now `2-hydroxybenzoate`, `2-hydroxypropanoate`,
  `3-carboxypropanoate` (the mono-anion of a diacid, as the book prints it) and so on, and
  choline salicylate's engine name is no longer withheld. Aspartate and glutamate drawn as they
  are at pH 7 (two carboxylates, one ammonium) are named too.
- **Retained names the Blue Book prints for anions:** `methoxide`, `ethoxide`, `propoxide`,
  `butoxide`, `tert-butoxide`, `phenoxide` and `glycinate` (and their salts); an amide anion is
  `acetylazanide`, not `acetylamide`; a salt with two identical organic anions is
  `calcium diacetate` / `calcium bis(2,3,4,5,6-pentahydroxyhexanoate)`, not `calcium acetate acetate`.
- **A wrong molecule fixed:** the glutamate mono-anion zwitterion was named as the dianion.
- **Measured on a new 108-row panel of charged species built by class** (charged group x
  neighbouring group x context), against the Blue Book: wrong molecules 13 to 0, non-preferred
  names 42 to 9, exact 45 to 90. No name changed in the 307 tuning rows at any stage.
- **Ownership is a checked property.** `perception/charge_ownership.py` reports, for every charged
  atom, which route claims it and which the engine took; a site no route owns is a test failure
  unless its class is declared unsupported with a reason (deprotonated phosphorus acids are).
- **Not done, recorded:** chiral amino-acid anions (`alaninate`; need a stereo policy), the
  `hydrogen phenylphosphonate` construction, `imidazolium` (and protonated benzimidazole, which is a
  NAMING ERROR), and the betaine prefix form. Found AFTER the final evaluation and not fixed: the trianion of a
  tricarboxylic acid (citrate) is named as if one carboxylate were a neutral `carboxy` group, a wrong charge that the
  app's round-trip gate withholds; and the biguanidium cation is named as a dication. See `KNOWN_LIMITATIONS.md`.
- **The held-out boundary is executable.** One registry (`benchmarks/naming/populations.toml`)
  decides which populations any tool may read; a frozen one is refused before its file is opened. The
  fresh set for this round (`heldout_v4`) was drawn and hashed before any diagnosis and was scored
  once, at the end: 19/40 verbatim, 20/40 equivalent and ONE wrong structure, which was not read (it is
  the first row to read in round 8, when v4 becomes a tuning population).

### Functional groups v3 (branch `functional-groups-v3`)

- **Fifteen more features, each defined from a source before it was matched.**
  Thiocarboxylic acids, thiocarbamates (thiono, thiolo and dithio; rhodanine's
  ring is one), thioaldehydes, thioimidates, S-alkylisothioureas, cyanates,
  thiocyanates, cyanamides, acylals, sulfenic acids and sulfenamides, sulfinic
  acids, esters and amides, and acylium ions: 107 in all. Each cites a Gold
  Book headword and page, or the Blue Book rule where the Gold Book is silent.
  Fragment Counts and Functional Groups pick them up from the one detection
  (epalrestat's rhodanine ring and tolnaftate now read "thiocarbamate").
- **A candidate the plan named was refused: N,S-acetals** (penicillin's
  thiazolidine carbon). No source names the class, so a definition would have
  been this vocabulary's own. It, sulfenic esters, thiuram disulfides and
  sulfinohydrazides are recorded in `EXCLUDED_CLASSES` with the reason, and a
  test requires the reason.
- **A project saved by the previous build opens, keeps its Fragment Counts
  (shown as "previous method: vocabulary v2"), and recomputes under the new
  method.** The saved v2 result is never relabelled as v3. A project that
  holds both an older and a newer earlier method now shows the newer one, not
  both.

### Naming round 6 (branch `naming-cyano`)

- **Cyanamides and cyanic / thiocyanic acid esters are named as the Blue Book
  names them.** `NC#N` is `cyanamide` (was `aminomethanenitrile`),
  `CCN(CC)C#N` is `diethylcyanamide`, `CC(C)SC#N` is `propan-2-yl thiocyanate`,
  and `3-(thiocyanato)propanoic acid` replaces `3-(cyanosulfanyl)propanoic
  acid`. The molecules were right before; the names were not the preferred
  ones. Nothing in the three tuning populations changed.

### Naming round 5 (branch `naming-round-5`)

- The vendored IUPAC namer gains general fusion nomenclature (P-25.3),
  multiplicative names, an atom-ownership invariant on the semantic tree,
  a gate over the 1,824 names harvested from OPSIN's parse dictionary,
  principal-group seniority fixes (urea below amides, chain amidines,
  silanols, hydroxamic acids), hydro-locant numbering, and five
  serialization rules. Two WRONG MOLECULES were found and fixed, and three
  registry entries that named the wrong molecule were removed.
- A derived name OPSIN cannot parse is now shown, marked unverified,
  instead of being withheld (`chem/naming_providers.py`).
- Held-out corpus v3 (40 fresh molecules, frozen before the work): 0 wrong
  molecules, 13 matching PubChem's string exactly.

### Added

- **Atom numbers on the 2D editor.** View ▸ 2D Structure Display ▸ Atom
  Numbers offers *Drawing atom numbers* (the atom's position in the drawing,
  from 1 — the same number the Atom Inspector's `#` column shows) and *IUPAC
  locants* (the naming engine's numbering). The status bar says how many atoms
  were numbered and where the numbering came from; a structure named by a
  retained name gets none, which it says rather than leaving a blank canvas.
  The numbers are recomputed when the structure changes and add nothing to the
  undo stack, and a set of labels is drawn only if it is for the structure on
  the canvas -- the payload carries a structure key the page checks, so labels
  computed just before an edit are refused rather than drawn on the wrong
  atoms.
- **The Atom Inspector has a Locant column**, filled from the same numbering
  the canvas draws. Blank means the atom has no locant; "?" means the
  numbering could not be computed, with the reason on the cell.
- **IUPAC locants now number the rings inside substituents too**, as each
  substituent's own name cites them: naproxen's naphthalene is numbered as
  "6-methoxynaphthalen-2-yl" says. Before, only a ring-table guess was
  available, and for naproxen it was the mirror image (the methoxy carbon
  labelled 2). Over the naming corpus coverage rose from 38.5% to 47.5% of
  heavy atoms. The Atom Inspector's locant cell says where each number came
  from, since a substituent's 2 and the parent's 2 are different atoms, and
  fused rings numbered from the table now show their 3a/7a positions.

### Changed

- **A salt's properties are its parent compound's.** Every calculator now
  declares which components of a drawing it describes. Properties of the
  compound (logP, polar surface area, pKa, logD, the drug-likeness rules,
  QED, the CNS and BBB scores, ADMET) are computed on the parent: ChEMBL's
  rule, which strips listed counter-ions and solvents and re-neutralises what
  is left. The molecular weight, formula, exact mass and net charge still
  describe the whole drawing, as ChEMBL's own FULL_MWT and FULL_MOLFORMULA
  do. So metformin hydrochloride has metformin's logP and passes the rule of
  five, and metformin pamoate no longer "fails Lipinski" on its larger
  counter-ion. When a salt has no single parent -- sodium acetate, where
  every component is a listed salt, or choline salicylate, where none is --
  those properties say so instead of giving a number for the ions together.
  Each result records which components it was computed over.
- **A refusal says which one, everywhere.** Calculators that decline a
  structure record a stable code with the reason (no pi system, element
  outside the method's parameter set, an input you have to supply, a sidecar
  that is not set up), and the method's own limits no longer paint like
  faults. Batch cells carry the same code as Properties.

- **Functional Groups and Fragment Counts are one detection, from one
  vocabulary.** Both used to answer "what groups does this have" with their own
  definitions, and disagreed: Fragment Counts, 24 of RDKit's counters, called an
  imine, an oxime, an azo or nitro group, an azide and a pyridine N a "Tertiary
  Amine" (caffeine had four), counted urea's NH2 as primary amines, a lactone as
  an ester AND an ether, and an acetate as a carboxylic acid. Now 92 features --
  each defined from the IUPAC Gold Book (or the Blue Book where it has none), each
  with a page -- are detected once per structure and projected: Functional Groups
  draws them, Fragment Counts counts them, the Atom Inspector lists them per
  atom. Where one feature is the better description of another's atoms the view
  says so (an acetal's oxygens are not also two ethers; a lactam is counted once
  and shown beside its amide). Charged forms are labelled as drawn: a carboxylate
  is a "carboxylate", a protonated amine an "ammonium". Amides are no longer
  called "secondary" or "tertiary" by their N-substituents, which the Gold Book
  says those words must not mean.
- **Fragment Counts labels changed** (from "Amide (1)", "Tertiary Amine (2)",
  "Benzene Ring (1)" to the vocabulary's own: "amide (1)", "tertiary amine (1)",
  "benzene ring (1)"). A project saved before this keeps its old Fragment Counts
  result, shown as "Fragment Counts (legacy: RDKit fr_* counters)", and never
  mixed with or overwritten by the new one; the always-on set is recomputed on
  opening.

- **Naming round 4: many names move to the Blue Book's preferred forms.**
  Every change was checked against the page it cites. Among them: substituted
  hydrazides, amidines and guanidines are named on their own parent
  (`N'-methylbenzohydrazide`, `N-methylguanidine`); silanols, boronic acids and
  phosphine oxides take the book's forms (`trimethylsilanol`,
  `phenylboronic acid`, `triphenyl-lambda5-phosphanone`); ring ketones cite
  their hydrogens as the book does (caffeine is
  `1,3,7-trimethyl-3,7-dihydro-1H-purine-2,6-dione`); `(acetyloxy)` rather
  than `acetoxy`; substituent order and locant order follow P-14.4/P-14.3.5.
  Several names that denoted a DIFFERENT molecule were found and fixed on the
  way (two dihydrofurans, a biguanide, a dihydrazide). The full account is in
  `src/openchem/vendor/CHANGELOG.md`.

- **Functional Groups reports ring amines, ring systems and structural
  features, each labelled with the detector that found it.** A fentanyl used
  to show one group and a tryptamine none, because the naming engine's
  detector answers a nomenclature question: a ring nitrogen is named by its
  ring, and an ether has no group form at all. It now merges that detector
  with the engine's new ring-amine and aromatic-N-H perception, a pattern
  catalogue (ether, thioether, ammonium, quaternary ammonium) and the ring
  systems already perceived — so fentanyl shows its amide, its piperidine
  amine and both phenyl rings, and MPMI its pyrrolidine amine, its indole N-H
  and both rings. Tick "Suffix-eligible groups only" for the old, narrower
  list.
- **The always-on RDKit fragment counter is now "Fragment Counts"**
  (`fragment_counts`). It shared the id `functional_groups` with the
  calculator above, and results are stored by id — so each overwrote the
  other, in the session and in saved projects. Projects saved with the old id
  are migrated on load.

- **Partial Charge (3D) has a pH-dependent option; the separate
  "Partial Charge (3D, pH-dependent)" calculator is gone.** Tick it to compute
  the charges on the dominant ionization state at the pH beside it; the pH box
  is greyed out, and ignored, while the option is off. Results saved by the old
  pH calculator are not restored (rerun it; it takes under a second), and
  results from the plain 3D calculator are unaffected.
- **The Calculator Inspector is easier to read, for every per-atom
  calculator.** It opens larger, with draggable dividers and maximise and
  minimise buttons; turns the 3D molecule to face you; labels heavy atoms in 3D
  (and N/O/S hydrogens too in 2D) in larger text; shows any atom's value on
  hover in 3D; and adds a sortable, filterable table of every value whose rows
  highlight their atom in both pictures. Copy All includes the table.
- **The 2D depiction no longer marks an ammonium nitrogen as a stereocentre.**
  A protonated amine inverts; the hashed bond it was drawn with said otherwise.

### Fixed

- **Graph-distance results on a salt were RDKit's "unreachable" sentinel.**
  Eccentricity read 100000000 for every atom of sodium acetate and the Wiener
  index 400000009. Distances are now taken within each component.
- **pH-dependent charges, the major microspecies and logD failed on every
  salt** with "the protonated form has 4 heavy atoms where the drawing has
  5": protonation dropped the counter-ion and a check then refused the
  result. They now run on the parent compound.
- **Glycine drawn as its zwitterion had no ionizable centre**, so its pH
  curves and isoelectric point were refused. A carboxylate or ammonium now
  counts as the same centre as the acid or amine it came from.
- **Polarizability and atomic polarizability failed outright on sodium,
  potassium and other elements Jensen's table does not cover**; they now
  refuse as outside the method and name the elements it does cover.

- **A ring system's name carried the molecule's configuration** --
  "(5R)-hexadecahydro-1H-cyclopenta[a]phenanthrene", "trans-decalin" -- in
  Functional Groups, Ring Systems and now Fragment Counts. A ring system is a
  skeleton, and a skeleton has no configuration (Blue Book P-91.3), so the
  names are stereo-free now.

- **A sodium salt got no results at all.** Any structure containing an element
  outside the McGowan volume's twelve (sodium, potassium, lithium, calcium,
  magnesium, any metal, selenium, arsenic) lost every always-on descriptor,
  alert and per-atom result, because that one descriptor raised and took the
  rest with it. Now the McGowan volume alone says it does not apply, naming the
  element, and everything else is computed; a descriptor failure also no longer
  discards the alerts and per-atom data, which never depended on it.

- **The Atom Inspector printed a functional group as a number.** "Functional
  Groups: 1" on every atom of a group, and "Ring Systems: 1" likewise, because a
  categorical value was printed as its colour id. It now says what the atom is
  part of -- "acetal; ether (non-primary)" on an acetal oxygen.
- **Lactams, imides, cyclic ureas and ring carbonyls were claimed by no group**
  (caffeine, phenobarbital, pyrrolidinone, penicillin's beta-lactam), and
  phenobarbital showed no functional group at all. They are lactams, imides and
  ureas now.

- **A retained name is shown beside the preferred IUPAC name.** Where a
  compound is widely known by a name IUPAC keeps only for general use --
  caffeine, camphor, ibuprofen, chloroform -- the IUPAC Name result now
  gives the preferred name first and that name second, labelled as not the
  preferred one. Without it those names would have disappeared from the app
  entirely, since PubChem answers with the systematic string too. A name
  that IS both, like `toluene`, is shown once.

- **`isoxazole` and `benzofuran` are named as IUPAC prefers.** They become
  `1,2-oxazole` and `1-benzofuran`, which is also what sulfamethoxazole's
  name now uses. Both were inconsistent with their own neighbours in the
  same table -- plain oxazole was already `1,3-oxazole`, and
  `1-benzothiophene` sits beside benzofuran with its locant -- and the `1-`
  is what distinguishes 1-benzofuran from 2-benzofuran.
- **Trivial names are no longer shown as the IUPAC name when they are not
  one.** `butyraldehyde` becomes `butanal`, `triethylamine` becomes
  `N,N-diethylethanamine`, and camphor, caffeine and ibuprofen now get their
  systematic names. The table these came from asserted that all 292 of its
  names were preferred IUPAC names while citing a rule for 31 of them -- 161
  were harvested from a name PARSER's dictionary, which only establishes
  that a name can be read. Each entry now records whether it is preferred
  and why, with the quotation, in `benchmarks/naming/adjudication.toml`.

  Only the names the benchmark actually depends on were audited, and the
  remaining 274 entries behave exactly as before: denying them on no
  evidence would be the same mistake in the other direction.
  `tools/retained_name_audit.py` shows what is still unaudited.

  Two went the other way on reading the source. `toluene` IS a preferred
  IUPAC name and keeps it; and `1,4-xylene` turns out to be preferred over
  the engine's `1,4-dimethylbenzene`, which is still to fix.
- **Nested substituent names use the right kind of bracket.** Atenolol was
  `2-{4-{2-hydroxy-...}phenyl}acetamide`, with a brace directly inside a
  brace; IUPAC's nesting order cycles through parentheses, square brackets
  and braces and then starts again, so the outer one should be a
  parenthesis. Six names were affected. The same fix stops a spiro or
  bicyclo descriptor -- `[4.5]`, `[2.2.1]` -- from being counted as a level
  it was never part of.
- **Silyl groups are named `silyl`, and a single-atom parent no longer
  invents a locant.** `(trimethylsilan-1-yl)methanamine` becomes
  `(trimethylsilyl)methanamine` -- the prefix every chemist writes for a TMS
  group -- and betaine's `2-(trimethylazanium-1-yl)acetate` becomes
  `2-(trimethylazaniumyl)acetate`. One rule governs both directions: a
  single-atom parent must not cite the locant, while a polycyclic one like
  adamantane must, and the engine had each of them the wrong way round.
- **Organosilicon, phosphorus and iodine compounds get the right parent.**
  `trimethyl(phenyl)silane`, `triphenylphosphane` and `diphenyliodanium`
  replace `(trimethylsilan-yl)benzene`, `(diphenylphosphan-yl)benzene` and
  `(phenyliodaniumyl)benzene`. The rule was never in doubt -- silicon
  outranks carbon, so the silane is the parent -- but the engine never got
  to apply it: the plan search spent its whole budget enumerating numberings
  of the benzene ring, and no silicon candidate was ever proposed. A third
  of the benchmark was naming from a truncated search like this. The budget
  is now split so one candidate parent cannot consume what another needs,
  and naming the whole 227-molecule benchmark still takes about seven
  seconds.

- **A correct name is no longer withheld when two calculations overlap.**
  The name verifier shells out to OPSIN, which wrote its input to one fixed
  filename shared by every caller, so two naming calculations in flight
  together clobbered each other -- 5 of 16 concurrent calls came back
  correct. A lost call reads as "this name does not parse", which the app
  correctly treats as grounds to withhold the name, so the failure looked
  like the namer being unable to name something it names fine.
- **Naproxen is now named exactly as PubChem names it**, and so is every
  other substituent on a fused ring. The engine said
  `2-(2-methoxynaphthalen-6-yl)propanoic acid` where the preferred name is
  `2-(6-methoxynaphthalen-2-yl)propanoic acid`: both denote naproxen, which
  is why the benchmark accepted it for months. A substituent's attachment
  point takes the lowest available locant, ahead of any substituent prefix,
  and on a fused ring the usual answer of 1 is not available at all — the
  code asked for 1, found nothing, and then stopped applying the rule
  instead of applying it to the positions that were available. Checked
  across naphthalene, anthracene, phenanthrene and quinoline, where the
  right locant differs per skeleton.

- **A substituted adamantane was named as a different compound**, and it was
  found by a corpus chosen before the engine was consulted.
  `1-(2-cyclohexyladamantan-5-yl)-N-methylpropan-2-amine` denotes
  `HQMBUZVFGUDZCC`, not the `RNYOSRZCHQLRMT` it was given: in adamantane
  numbering locant 2 is adjacent to 1 and 3, never to 5, so that pair of
  locants describes a constitutional isomer rather than a non-preferred
  name. Bare adamantyl was always right — the defect needs a second ring
  substituent to appear — which is why the 187-molecule regression corpus
  scores 187/187 both before and after the fix. The new held-out corpus
  (40 molecules drawn by a fixed PubChem CID stride, admitted by a filter
  settled in advance, engine never consulted) found it on its first run and
  now scores 40/40. A substituent's free valence takes the lowest locant
  consistent with the ring numbering, and bridged rings were the one ring
  class still deciding that by a tie-break rather than by the rule.
  Correcting it exposed a second defect underneath: the `-yl` suffix dropped
  locant 1 from stems that cannot absorb it, which also leaves five
  organoelement names better formed than before.

- **Names for substituents: a wrong stereodescriptor, a wrong prefix order and
  a wrong locant.** All three were reported from one screenshot and none was
  visible to the naming benchmark, which scores by parsing a name back.
  MPMI's R centre was named (S) — and every E/Z inside a substituent was
  inverted — because a nested carve recomputed CIP on the capped fragment.
  Acetyl fentanyl was named
  `N-[1-(2-phenylethyl)piperidin-4-yl]-N-phenylacetamide`, because a nested
  bracket reached the alphabetisation key and sorts before every letter;
  `dimethylamino` was filed under m. And a pyrrolidinyl substituent was
  numbered `-5-yl` instead of `-2-yl`, because the free valence was scored
  nowhere and a symmetry tie decided it. Nicotine, in the benchmark corpus,
  had the same locant defect.
- **A name whose stereochemistry contradicts the structure is now withheld.**
  Any stereo difference over a matching skeleton was reported as "does not
  express stereochemistry present in the structure", so a name for the other
  enantiomer was shown with a soft note. Omitted, added and contradicted
  stereochemistry are now separate verdicts.
- **A name the checker cannot read is shown, marked unverified, instead of
  withheld.** A derived name is parsed back with OPSIN; when OPSIN could not
  parse it at all, that counted as a wrong name and it was hidden. The first
  real case was a Blue Book PIN -- "N1,N2-bis(cyanomethyl)oxamide" -- which
  OPSIN cannot read. A checker failure now reads "Not verified: the checking
  parser (OPSIN) could not read this name back"; a name that parses to a
  different structure is still withheld. The IUPAC Name report also now
  shows a derived name's note at all: it built each line from the name
  alone, so that note -- and the stereochemistry notes before it -- never
  reached the screen.

- **The pH-dependent 3D charges were drawn on the wrong structure.** Both
  pictures showed the conformer as drawn, so a protonated amine's N-H never
  appeared, and for an acid whose removed hydrogen was not the last atom every
  later value was drawn on the next atom. The result now carries the structure
  it was computed on, and the Inspector draws that, in 2D as well as 3D -- so
  the 2D pane no longer refuses a molecule with two symmetric rings.
- **QEq results were never saved in a project.** A numpy number in their
  record was refused by the project file's encoder, logged as "Not saving",
  and the result was recomputed on every open.

### Added

- **Charge ▸ Partial Charge (3D): Ionescu 2013's EEM, two of its 24 models.**
  The Mulliken gas-phase models at 6-31G\* and 6-31G\*\*, for H, C, N, O, S
  and Ca. The implementation reproduces the paper's own EEM charges on its
  protein fragments and two test proteins (36 of 36 model-by-dataset rows),
  and that is the whole of its validation.
  - **On anything that is not a protein fragment it is an extrapolation**, and
    every result says so on screen. It can be wrong in sign without refusing.
  - **Two refusals, both from measurements.** A sulfur bonded to oxygen is
    refused: every sulfoxide, sulfone and sulfonamide checked came back wrong
    by 0.84 to 1.75 e. A charge beyond 2.051 e, the most the model reaches on
    its own validation proteins, is refused as a runaway solve.
  - **Its energy has no minimum when sulfur is present**, because the paper's
    sulfur hardness is negative; the result says when that is the case.
  - The other 22 models are not offered: only these two were measured off
    their protein domain. Why, and why the guards above amount to a patch
    stack worth reworking, is in
    `benchmarks/charges/models/ionescu_src_preregistration.md`.

- **Partial charges for a crystal (EQeq).** Opening a CIF now reports the
  charge on every atom of the unit cell, by element, with the spread beside
  the mean. It is the first calculation in the application that is about a
  periodic solid rather than a molecule.
  - Validated against the twelve MOFs the method was published with: every one
    of their 3,452 atoms reproduces the published charge. Ten of the twelve do
    so again through the application's own path; the other two depend on atoms
    written outside their unit cell, which a CIF does not carry, and the report
    says when a file does that.
  - A disordered structure, an element the sources do not parameterise, and a
    cell over the report's size budget are each refused with the reason rather
    than approximated. Four of the six CIFs shipped as test fixtures refuse for
    partial occupancy, which is the honest state of this method on real files.
  - **Not DFT charges**: the method's own paper puts them 0.11 to 0.24 e per
    atom away from ESP-derived ones, and that number travels with every result.

- **Dipole Moment and the ESP comparison can use EEM or QEq charges.**
  - Gasteiger stays the default.
  - A model that declines a molecule (EEM on chlorine, QEq on LiH) is shown
    as not applicable with its reason, never computed with another model.
  - Each dipole states its model's error against 15 experimental dipoles on
    the application's own conformers: Gasteiger 0.79 D, EEM 1.79 D, QEq
    1.69 D. Both 3D models overestimate polar molecules.

### Fixed

- **A 3D per-atom value could appear on the wrong atom.**
  - After an edit that keeps the molecule but renumbers its atoms (erasing
    and redrawing one), the Atom Inspector could show one atom's 3D charge
    or surface area on another. Ethanol's oxygen showed a carbon's charge.
  - Values are now placed on the atom they were computed for, and when that
    cannot be known the atom says so.
  - The Calculator Inspector also shows 3D values on the conformer they came
    from, and colours an EEM or QEq result's potential surface with its own
    charges.

### Added

- **Charge ▸ Partial Charge (3D, pH-dependent).** The geometry-dependent
  charges, computed on the dominant ionization state at a pH instead of the
  structure as drawn. The state is carried onto the stored conformer rather
  than rebuilt: every heavy atom and every hydrogen it keeps holds its
  coordinates exactly, and only hydrogens the state adds are placed, by MMFF94
  with every other atom held fixed. Ionization states only, never tautomers.
  It refuses instead of choosing when a proton leaves an atom whose hydrogens
  are not equivalent — a CH₂ next to a stereocentre, say — because which one
  goes is not determined by the structure. It is a separate calculator from
  the plain 3D one so that results saved under that one keep their identity.

- **Charge ▸ Partial Charge (3D): QEq beside EEM.** Rappé–Goddard charge
  equilibration can now be chosen as the method. It ships under a stated
  scope rather than the gate it originally failed: λ = ½ with the
  experimental hydrogen parameters, refusing molecules whose iteration does
  not settle or whose solution reaches a charge bound, and noting silicon
  as a disagreement with the 1991 paper. Its integrals are now evaluated in
  closed form: a 76-atom drug takes under half a second instead of minutes,
  with the same charges.
- **Charge ▸ Partial Charge (3D, EEM).** Partial charges that depend on the
  conformer's geometry, by Bultinck's electronegativity equalization with the
  parameters that paper publishes (H, C, N, O, F). They are computed on the
  stored conformer as it is, with its own hydrogens and net charge. Open
  Babel's "Bultinck" EEM file turned out to hold a different parameter set,
  so it is not used. Rappé–Goddard QEq was implemented too and was at first
  not offered (it is now; see the entry above): it reproduces the paper's
  halides but not all its hydrogen charges. Its
  solver now uses λ = ½ for every element, the rounding the paper's text
  describes, which reproduces 66 of 76 of its polyatomic charges; the
  choice was made after comparing, and is recorded as such.
  Why LiH and SiH₄ still miss is now measured rather than guessed: LiH's
  printed charge is not a solution of the paper's equations, and a 1996
  paper from the same group contradicts the printed silane sign. That 1996
  paper's disiloxane charges are reproduced to 0.002 e by the adopted λ = ½.
  Repeating the paper's own hydrogen fit also failed. Under the shipped
  equations and eight other pre-registered readings of them, neither
  published hydrogen parameter pair comes back. So the reason for LiH and
  the HF-fitted set is still not found, and nothing shipped changes.
  Nor is geometry the reason. Cioslowski's LiH reference charge was
  recomputed to 5e-5 from his own definition and basis. His slightly
  longer LiH bond leaves the fit unchanged, and a sweep of methanol and
  formamide structures brings only one near-miss into tolerance.
  The EEM has also been checked against a study it was never fitted to:
  Mathieu 2007's correlations on 194 molecules are all reproduced, and on 55
  reaction transition states five of six are. The miss is fluorine, which
  that set has only five atoms of.

### Fixed

- **Three records said the EQeq paper's supplement held data it does not.**
  `docs/sources.toml`, the model triage and the roadmap each stated that
  Wilmer 2012's supporting information gives the ionisation table (S2) and
  the 12 MOFs' per-atom charges (S5). The held PDF shows S2 only as plots and
  S5 as a one-line pointer to a zip; the table, the structures, the charges
  and the source code are accompanying files. The periodic feasibility check
  that found this is at `benchmarks/charges/periodic/FEASIBILITY.md`. The
  structures and their per-atom charges have since been fetched, so its outcome
  is now FEASIBLE with the ionisation table as a named substitution; what the
  PDF alone contains is unchanged.

- **The EEM element triage now has one exactly reproducible source.** Ionescu
  et al. 2013's twelve element-typed EEM models were reproduced from their
  published parameters on their own structures: every atom of the training set
  and of both test proteins, with the test proteins agreeing to the charge
  file's own printing precision. Two conventions the paper leaves ambiguous
  were identified by that reproduction rather than assumed — its distances are
  in angstrom, and the correlation it prints is the squared Pearson
  coefficient, which its own equation 7 contradicts. The record is TRIAGE
  check 2.8, and the models are a candidate for shipping under their own keys,
  in the protein-fragment domain they were fitted for.

- **SQE's misses now have a measured cause, and it is not where it was
  looked for.** Mathieu 2007 says its C and λ came from minimising its own
  error measure, so that point should sit at the bottom of ours. Measured: it
  does not. Our error falls 3.8% by moving to C = 56.8 eV while λ barely moves
  (0.8147 against the paper's 0.816), and the curvature at the printed point
  is indefinite, so the instrument declines to certify stationarity either
  way. Three candidate causes are ruled out — the numerical solver, the
  Coulomb kernel's form, and the parameter set, since the paper's second
  printed model misses in the same direction. The record is TRIAGE check 2.6.

- **A 3D result could name a conformer it was not computed on.** Which
  conformer a calculation used was read after the calculation finished, so a
  conformer search landing mid-run filed the result under the new conformer
  beside the old one's fingerprint. It is now read when the input is resolved.

- **A long value in Results left a blank gap under it.** A wrapped value kept
  the height its text would need in a column 100 px wide, so the charges'
  six-line Finding took seventeen lines of space and a one-line value could
  take three. Every value row in Results and the Atom Inspector is now exactly
  as tall as its text, and rows follow the panel back down when it is widened
  again. The explanatory hints in Properties sections, such as the one under
  NMR, had the same gap and lose it too.

- **The Atom Inspector showed QM NMR shifts computed for an earlier
  conformer.** ORCA spectra carried no record of the structure they were
  computed on, so they were shown unchecked. Each spectrum is now stamped
  with the conformer it was submitted with, or for a Boltzmann average the
  exact conformer set, and is withheld once that changes, with the line
  above the facts saying "computed for an earlier conformer". The run's
  method, charge and multiplicity are recorded with it. A conformer with no
  3D coordinates is now refused before ORCA runs; it used to be sent as a flat
  geometry.

- **A drawing carrying atom-map numbers broke the pH-dependent protonation.**
  The map numbers were written into the structure handed to Dimorphite-DL,
  which then returned no state at all for a mapped imidazole, and every atom
  of the result lost its map. Libraries now get an unmapped copy, and each
  atom's map is restored on the way back; the pKa sidecar is handed no map
  numbers either.

- **Results docked across the top still scrolled.** At 190 px the reader
  needed 234 px and had about 162, all of the difference its own chrome. The
  **↗** pop-out button now sits in the Results title bar beside float and
  close instead of on a row of its own, the bold title that repeated the
  **Showing** box is no longer drawn, and a short reader gives up its margins
  and tightens its spacing. It now needs 152 px, and an ordinary dock keeps
  its normal spacing. A folded note given a height between whole lines also
  no longer draws its last line cut in half.

- **A new conformer search did not refresh the Atom Inspector.** Its report
  cache was keyed on the drawing alone, so anything computed on a conformer
  kept its old value on screen until the drawing changed. The cache now
  follows the conformers too.

- **pH-dependent partial charges were on the wrong atoms.** The dominant
  protonation state came back from a SMILES round trip in the library's own
  atom order, and the charges were numbered by that order. On the reported
  O-O-C=N ring, nitrogen's +0.00 was shown on an oxygen. The protonated form
  is now renumbered back into the drawing's order before anything is
  computed on it, and every per-atom result that uses it (Hückel π density,
  Lewis sites under "major microspecies") benefits. Measured over 126
  molecule/pH pairs: each comes back as the same molecule the library chose,
  in the drawn order, stereo included. Two cases now refuse rather than
  guess: a drawn hydrogen that the protonated form removes, and two
  equivalent sites of which only one is protonated.

- **The Atom Inspector showed an earlier structure's per-atom values.** After
  an edit, a charge computed for the previous drawing was still laid over the
  current atoms, where the same number can name a different atom. Each
  per-atom result now carries the identity of the structure it was computed
  on. The inspector withholds one that does not match, and says so in the
  line above the facts ("computed for an earlier structure"); undoing back to
  that structure brings the values back without recomputing. The Results
  panel still shows the old result, marked stale.

- **Results squeezed its facts to a couple of rows in a narrow panel.** With
  Results beside Properties, the list of result names above the facts and the
  explanatory note below them took their full height, and the filter box was
  cut to "Filter f...". Measured in the running app, the reader needed 1634
  px of height before this change and 277 px after. Long notes now fold to
  three lines with **More** / **Less**, give way to one line when a panel is
  short, and never take the facts' last few rows. The filter box gets its own
  row when the panel is narrow, and in a wide panel the results filter shares
  the "Showing:" row. Copy report still carries every word.

- **Opening a result's inspector held up every other panel.** When a
  calculator you ran finished, its Calculator Inspector opened from inside
  the event delivery, so panels that listen after Properties -- the Atom
  Inspector among them -- did not receive the result until that dialog was
  closed. The dialog now opens once every panel has the result.

- **Units were printed twice** in the Atom Inspector ("-0.1394 e e") and in
  Solubility's adjustment limit ("... sampled pH values logS"). Measured
  over 1170 fact lines from 68 calculators: no other fact did this.

- **3D rotation mode could be entered and not left.** Turning it off hid the
  bar and told the page nothing, so the full-canvas overlay stayed up
  swallowing every click -- and turning it off also HID the Cancel button
  that was the only thing calling the exit. There are four ways out now: any
  of the four controls that turn it on, **Escape** from anywhere in the
  window, and **Done** on the banner over the canvas itself. Cancel still
  discards; everything else keeps the turn, and Cancel now puts the
  *structure* back rather than only the page -- it had been restoring the
  canvas while the model kept the rotation.

- **Conformer generation returned a different count every run.** The same
  molecule gave 6, then 9, then 8, then 7: the search was unseeded, and one
  run of a fixed number of embeddings finds only part of what is there
  (measured: 80% of the discovered set, a different 80% each time). It is
  seeded now and samples in batches until new shapes stop appearing.
  Measured on the reported molecule: 9 every run. On a flexible drug-like
  molecule the count rose from 20-21 to 26-27. It is slower -- about 40 s
  against 8 s on the reported case -- and it shows progress and can be
  cancelled.

  The **Details** dialog after a run now says *why* the search stopped, and
  explains the commoner question directly: asking for 20 and getting 9 means
  9 distinct shapes were found, not that anything failed.

- **The NMR calibration was fitted on whichever cyclohexane turned up.**
  Reference geometries were built from a single unseeded embedding, and
  cyclohexane's twist-boat (5.93 kcal/mol above the chair, and not what its
  experimental shift describes) came up about one run in three. Reference
  geometries are now the lowest-energy of several, and reproducible.

- **A run of conformer searches dropped the results of the drawing on
  screen.** Results are kept for the last eight versions of each molecule so
  an undo does not recompute, but drawings and conformers shared one count.
  Every conformer search reruns the descriptors on the new geometry, so eight
  searches in a row pushed out the drawing's results, including calculations
  run by hand, which nothing reruns. They are now counted separately.

### Changed

- **Settings, in one window: Edit ▸ Settings… (Ctrl+,).**
  - Four behaviours that were fixed choices are now settings:
    - whether choosing a panel from the rail hides the others;
    - whether recovery copies of unsaved work are written;
    - how long after a change a copy is written;
    - how many versions of each molecule keep their results.
  - Every default is what the app already did, and changes apply as you make
    them. Lowering the versions kept asks first, and says how many result sets
    it would remove.
  - Each kind of file dialog's remembered folder can be forgotten from there.
  - **External Tools is now a section of the same window.** Tools ▸ External
    Tools… and the Docking and Quantum Chemistry Configure buttons open it,
    on their own tool's tab.
  - A setting for results computed by an earlier version of the app was
    planned and is not in this release. It needs those results labelled with
    their version first, and they are not yet.

- **"Add to Project" is now "Send to 2D Editor".** Picking a tautomer or
  stereoisomer out of a generated set and working on it has been possible
  since that grid was built -- it adds the structure as a new molecule,
  leaves the one you have alone, and is undoable -- but the label described
  the mechanism rather than the destination, so nobody looking for a way to
  edit a tautomer would have found it. Same behaviour, plus it now reveals
  the editor instead of leaving you on whichever tab you were on.

  The **Results panel** says so too: a structure-set result's button reads
  **Send to 2D Editor...** rather than "Open in Calculator Inspector". Four
  kinds open that window and naming it is right for three of them; a set of
  tautomers goes there to be picked from, which the label never said.

### Added

- **An ionization-model cross-check on the pH-dependent charges and logD.**
  The charges use Dimorphite-DL's dominant form and logD uses pkasolver's
  pKa values, and on some molecules the two disagree about a site's
  protonation (on the O-O-C-N ring at pH 7.4, pkasolver says neutral and
  Dimorphite protonates the nitrogen). With the pkasolver sidecar installed,
  both results now name each such atom, with the pKa and its distance from
  the pH. No number changes, and neither model is declared right. pkasolver's
  answer for a structure is kept for the session, so logD, solubility, pKa and
  the charges share one call (about 3 s) instead of each paying for it.

- **LogD draws the curve it lies on.** Running **LogD (pH-dependent)** now
  gives the value at your pH and the LogD-vs-pH curve together; hover the
  curve to read logD at any sampled pH and click to keep the reading. The pH
  you asked for is one of the samples, so the kept reading there is the same
  number as the value above it. **LogD vs pH** is retired as a separate
  calculator -- a search for it still finds LogD. The value itself is
  unchanged on every branch (checked against the previous implementation's
  numbers); without a pKa sidecar it stays the labelled approximation and
  draws no curve.

- **Switch Solubility's units in the Results panel without running it
  again.** A **Units** box (log mol/L, mg/mL, mol/L) changes the chart, the
  rows, Copy report and a saved picture together. The calculator's own
  **Units** setting is gone: every unit was already being computed, so it was
  a display choice dressed as a calculation parameter. Any result can now
  declare several renderings like this; the panel offers the switch only
  when the declaration holds together, and says why when it does not.

- **Partial Charge (pH-dependent) offers MMFF94 beside Gasteiger.** Choose
  the method in the calculator's settings. MMFF94's charges were checked
  against the table Halgren published with the force field: RDKit
  reproduces every printed charge and atom type for 19 of its 20 molecules
  and ions, and the 20th disagrees with the same table's acetate row. The
  two methods are different models and give different numbers for the same
  atom. Running it again with the other method replaces the result, as
  changing the pH does. Open Babel's EEM and QEq are recorded as deferred in
  the roadmap, with the reasons.

- **Structure > Redraw in 2D**, the way back from **Use in 2D Editor**. That
  button brings a conformer across as a projection of the real geometry,
  which for a caged molecule can be unreadable -- and neither of the two
  actions people reach for first is the answer. **Clean Up** flattens the
  third dimension and keeps the overlapping positions; **Layout** re-reads
  the drawing, and on a projection whose atoms overlap that was measured
  changing the compound. Redraw in 2D reads the structure instead, keeps
  your generated conformers, and Ctrl+Z puts the 3D drawing back. It is on
  the Structure menu and the canvas right-click menu.

- **Mass spectrometry, as a capability rather than a feature.** Elemental
  Analysis draws the molecular ion's natural-abundance isotope envelope
  beside its percentages -- the picture the reference editor's own window shows --
  and a new **Mass Spectrum** calculator carries the ionisation modes: eight
  ions from a closed vocabulary, unit or exact resolution, and a minimum
  reported intensity. Both call ONE engine, so the envelope cannot differ
  between them.

  An ion's identity is a **composition plus a charge**, never a scalar mass
  delta. A scalar expresses `[M+H]+` and `[M+Na]+` and cannot express
  `[M+Cl]-`: an adduct with its own isotopes contributes its own envelope and
  a number has nowhere to put it. `[M+2H]2+` is in the first vocabulary for a
  related reason -- nominal binning divides the isotope shift by the charge, so
  an implementation that adds the shift straight to m/z works at every
  singly-charged fixture and silently mis-draws every ESI spectrum.

  The caption says CALCULATED and never "theoretical spectrum". `SpectrumBasis`
  is measured / calculated / predicted, declared by the producer and reaching
  the screen, so a future predicted fragmentation spectrum cannot render as
  this one does. EI fragmentation, MS/MS, fine structure and GC retention
  indices are on the roadmap behind explicit acceptance gates, and nothing here
  implements any of them.

- **A producer-declared chart channel on `ReportResult`.** A calculator may
  declare a chart the way it can already declare a 3D annotation: a closed set
  of kinds, a structural validator that fails closed, and a renderer that
  refuses a malformed annotation rather than repairing it. The view derives
  nothing -- a report whose facts contain `"C: 55.34%"` and no declared chart
  renders no chart.

- **One results window per molecule, modeless and live.** "Details..." used to
  open one calculator's report, so running a second calculator replaced the
  first window with the second and the search box built for a hundred facts was
  being handed four. Every existing button now arrives at one window holding
  everything computed for that structure, focused on the report whose button was
  pressed. Results for an earlier revision of the structure are marked stale and
  kept, never silently served and never silently blanked.

### Fixed

- **The isotope fold was exponential in the atom count**, so Elemental Analysis
  could not answer for most drug-sized molecules: aspirin took 4.1 seconds and
  ibuprofen never returned. Every isotopologue was kept as its own branch and
  merged only at the end, making the entry count `k^n` in the ATOM count --
  10.6 million branches for aspirin, 19 billion for ibuprofen -- and all of them
  were then averaged away. Merging inside the fold is exact rather than an
  approximation, because a probability-weighted mean is linear, so the reported
  distribution is unchanged and the rendered chart is byte-identical. Aspirin
  now takes 0.2 ms.

- **`MassPeak.mz` documented a fine structure the engine does not resolve.** At
  exact resolution it carries the probability-weighted mean exact m/z of its
  nominal bin, not one isotopologue's: M+1 of a CHNO molecule is 13C, 17O and
  2H at three different exact masses reported as one peak. The contract says so
  now, and telling them apart is the roadmap's fine-structure entry.

- **The ligand was prepared at neutral pH while the receptor was prepared
  at 7.4.** Ligand preparation called a bare `mol.addh()` -- Open Babel's
  hydrogen addition with pH correction *off* -- while the receptor path had
  been moved off that same call and the ligand path was left behind. The
  consequence is not cosmetic: a basic amine reached Vina typed `NA`, a
  hydrogen-bond **acceptor**, where the pH 7.4 ammonium is `N` plus an `HD`
  polar hydrogen, a **donor**. Measured on three anilidopiperidines, every
  one went from net charge 0 with an acceptor nitrogen to +1 with a donor.
  The pH control governs both now, and is labelled and documented as doing
  so.
- **A docking result recorded settings it had not used.** Scoring function,
  exhaustiveness and seed were written as the fixed literals `"vina"`, `8`
  and `None`, describing the defaults the code happened to hold rather than
  the run -- and one of them was a second copy of a default this release
  moves. They are read back from the run itself now.

### Added

- **Exhaustiveness, scoring function and random seed are settable**, in a
  new *Search* group in the Docking panel. All three were previously fixed
  in code.
- **Vinardo** is offered beside Vina as a scoring function. Its scores are
  on a different scale from Vina's and must never share a ranking, so the
  function used is shown and stored with every result.
- **A warning when the ligand is longer than the search box's shortest
  side**, which excludes whole orientations from the search. Reported,
  never silently resized -- a box that quietly grew would change what was
  docked without saying so.
- **The seed is chosen and recorded rather than left to Vina**, so a run can
  be repeated afterwards rather than only when someone thought to pin it in
  advance. Under the same Vina version and settings; the engine version is
  stored beside it for that reason.

### Changed

- **The default exhaustiveness is 25, up from 8.** A published study of
  1, 8, 25, 50, 75 and 100 found Vina's default of 8 "performs well
  overall" and that median pose error "changes little with values higher
  than 25", recommending 8 with 25 as the resources-available option. 25 is
  that value -- a documented choice, not one shown to be best for these
  receptors. 8, 16 and 32 remain selectable.
- **The docking limitations now say what Vina is and is not good at.**
  Published benchmarks place it strong at finding the right pose and weak at
  ranking affinities, so a set of close analogues scoring within a few
  tenths of a kcal/mol is expected behaviour rather than a result about
  those molecules.

### Added

- **The periodic table answers nuclear questions.** Tabs for *Facts*,
  *Atom*, *Isotopes* and *Decay*. The Isotopes tab lists every nuclear
  state of the selected element with its natural abundance, half-life,
  decay modes and branchings, and spin/parity — 5,684 states from a
  committed NUBASE2020 snapshot. Two new colour modes shade the whole
  table by stability and by longest-lived radioactive isotope.
- **Decay chains, drawn on the chart of the nuclides.** Neutrons across,
  protons up, so alpha decay is two cells down and two left and
  uranium-238 comes out as the staircase textbooks draw. Line weight is
  the branching ratio, nothing is omitted, and clicking any box follows
  the chain from there. Metastable states stack inside their own cell.
- **Set an isotope from the table, keeping your geometry.** Pick an atom
  and a row and *Apply* labels it — or every atom of that element, in one
  undo entry. Labelling an atom moves nothing, so generated conformers
  survive it.
- **Click an element, then click the canvas.** Selecting an element in
  the periodic table arms the editor, so placing an atom is two clicks
  and no dialog. A chosen isotope rides along, and the status bar says
  what is armed because arming is otherwise invisible.
- **Right-click an atom in the 2D editor** for *Isotopes…*, *Show in Atom
  Inspector*, and Ketcher's own *Edit…*. Right-clicking empty canvas
  still opens the editor's own menu unchanged.
- **The Lewis diagram zooms and scrolls**, draws a faint guide under
  every bond so the skeleton stays visible, and is laid out by whichever
  of two engines gives the roomier result for that molecule.

- **Every interactive control can say what it means.** A control now
  declares a *help contract* — what it does, at what tier of care, and
  where any external claim came from — of which the tooltip is one
  rendering. 287 contracts cover the Quantum Chemistry panel, the whole
  menu bar, the Properties panel, the Docking panel and the shared dock
  title bar; `tools/list_tooltips.py` queries them and reports what is
  still undocumented. Prompted by there being nothing in the application
  that could say what the pose table's *RMSD l.b.* column meant.
- **The docking search box can be derived from the receptor's own bound
  ligand.** *Derive from ligand...* lists what is bound in the structure
  and boxes the copy you pick; choosing a receptor from the library places
  the box on its annotated site automatically.

### Fixed

- **The pH-dependent protonation state was chosen by the process hash
  seed.** `protonate_at_ph` took the first entry of Dimorphite-DL's
  output, which *enumerates* microspecies rather than ranking them and
  orders them by a set iteration. Measured on one molecule at pH 7.4,
  eight separate processes returned net charges of **0, +1 and +2**, and
  logD ranged **1.68 to 4.38** — a factor of 500 in partition
  coefficient. It reached six calculators: logD, the pH curves,
  electronic properties, the charge and ESP surfaces, and the shared
  "molecule at this pH" helper. The dominant state is now requested
  explicitly and the selection is sorted, so the answer cannot depend on
  arrival order.
- **Every tertiary amide was protonated at pH 7.4.** Dimorphite-DL's
  amine rule matches any nitrogen bonded to an aliphatic carbon (pKa
  8.16) with no exclusion for an adjacent carbonyl, while its amide rule
  requires an N–H — so a tertiary amide matched neither. Measured over
  sixteen drug-like molecules with literature charge states, five were
  wrong and every one was that class: DMF, DEET, N,N-dimethylacetamide,
  N-methylpyrrolidone and fentanyl. That one protonation is now removed
  and the atoms are reported; nothing else the library does is changed.
- **A correct refusal looked like a crash.** *Detonation
  (Kamlet–Jacobs)* and *Thermophysical (Joback)* both refuse for correct,
  permanent reasons — Joback's table has no ring tertiary amine group,
  and Kamlet–Jacobs needs a measured loading density no structure can
  supply — and both rendered with the same red ✕ as a genuine failure.
  A producer now declares whether a failure is a fault or a limit of the
  method, and the two are styled differently. "Needs a 3D conformer"
  stays a fault, because it names something the user can do.
- **The Calculator Inspector did not say what it was showing.** It
  rendered neither the calculator's name nor the fact that a charge
  calculation had protonated the molecule, so "Net calculated charge:
  1.00 e" sat beside a Properties panel reading "Total charge 0" for the
  same neutral structure with nothing relating the two. Both are shown
  now, and the species is declared by the producer rather than inferred
  from the numbers.
- **The orbital diagram silently dropped electrons.** It packed rows
  against the widget's height and stopped when it ran out, so polonium's
  panel ended at `5s` — **22 of its 84 electrons undrawn** — while the
  configuration string directly above printed `[Xe] 4f14 5d10 6s2 6p4` in
  full. The string and the picture disagreed and the picture lost
  quietly. The diagram now reports the height it needs and scrolls.
- **34 of 118 elements were drawn with no nucleus at all.** Every element
  with no naturally occurring isotope — technetium, promethium, polonium,
  astatine and everything above radon bar thorium and uranium. Refusing
  to invent a neutron count was right; refusing to draw the protons was
  not, and the two refusals no longer collapse into one.
- **"Typical valences" was RDKit's implicit-hydrogen model wearing a
  chemistry label.** It reported one typical valence for bromine and
  three for iodine, where both do 1/3/5/7. Relabelled to say what it is.
- **A 32-electron shell drew as a solid band**, because a fixed dot
  radius leaves uranium's N shell half a pixel between electrons. The
  radius is scaled against the arc each electron has to itself.
- **The facts table was squeezed off the bottom of the dialog**, and on a
  1366×768 laptop the action row sat 105 px below the screen with no way
  to resize — a `QTabWidget` takes the maximum minimum over its pages, so
  one tab's floor set it for all four. The dialog also gains a maximise
  button and a size grip.

- **The docking search box had never actually been placed.** The panel
  read the annotated ligand only in order to *strip* it, so every run used
  the constructor default of `(0, 0, 0)` — measured at **55.1 Å from the
  real site** on 5-HT2A (6WGT). A box far from the site is still allowed,
  because blind and allosteric docking are real uses, but it is no longer
  silent.
- **The 3D viewer was showing a different copy of the receptor from the
  one being docked.** Mol\* built *biological assembly 1* while docking
  runs against the deposited coordinates; on 6WGT that is chain A against
  chain B, so the search box was drawn about 43 Å from anything on screen.
  The viewer now shows the deposited model.
- **Interaction colouring painted every copy of a residue.** Contacts were
  named by residue name and number alone, so on a structure with several
  copies of the receptor `GLN72` highlighted all of them — 370 of 6WGT's
  388 residue keys collide across chains. The colouring now names the
  chain the pose was computed against.
- **Menu entries showed no help at all.** Qt does not display a menu
  item's tooltip unless asked, so the menu bar's explanations were
  invisible.
- **CIP stereo descriptors on the 2D canvas now follow the structure.**
  *Calculate CIP Stereo Descriptors* was a one-shot calculation, so
  editing a molecule while the labels were on left the old `(R)`/`(S)`
  and `(E)`/`(Z)` on screen until it was clicked again — a descriptor
  could outlive the centre it described. It is now a checkable **Show CIP
  Stereo Descriptors (R/S, E/Z)** toggle that recomputes on every edit and
  clears when switched off.
- **Lone pairs now follow an edit made on the canvas.** The overlay was
  refreshed on selection, undo, paste and adopt but not when the user drew
  on the canvas, and its counts are keyed on molfile position — so after
  deleting an atom the dots were drawn on the wrong atoms.

### Changed

- Showing or hiding the stereo descriptors no longer counts as a structure
  edit: it adds nothing to the undo stack and does not clear conformers.
  Ketcher's own *Calculate CIP* button does both.
- The docking panel reports where the search box sits relative to the
  annotated site before each run, and says which ligand defined it.
- Vina's scoring error is quoted with the paper behind it rather than from
  memory: a standard error of 2.85 kcal/mol on the authors' own
  190-complex set.

### Release: a Windows installer (Inno Setup), tested by installing it
- `packaging/openchem.iss`, compiled by `tools/make_installer.py` (`build.ps1 -Installer`), makes `OpenChemStudio-v<version>-windows-x64-setup.exe`. The person chooses per-user (no administrator, the default) or all-users at the start. An upgrade replaces the old version in place and deletes the previous `_internal` first, so a file the new version no longer ships cannot linger; `plugins\` is never cleared because people add their own there. Uninstall removes the program and then shows a small form with two UNTICKED boxes: remove settings and window layout (the registry key), and remove caches, downloaded tools and recovery copies (the default data folder). Saved project files are never touched; a data folder that was moved elsewhere is only reported, never deleted; Cancel aborts. Silent uninstall keeps everything unless `/REMOVESETTINGS=1` and/or `/REMOVEDATA=1` is given.
- `tools/drive_installer.py` really installs it (per-user, silent, into a folder with a space), runs the installed app through the smoke test, upgrades over it (a stale file goes, an added plugin stays), uninstalls (runtime and registration gone, plugin and user data kept), and with the TEST build (own AppId, sandbox data folder and registry key) drives each removal option, the moved-folder case and the not-our-folder refusal. It refuses to run if the installer's AppId is already registered, rather than replace a real installation's uninstall entry. Its first run found the harness itself was wrong: Inno's uninstaller exits at once and finishes in a second process, so results must be read after its log closes.
- Not signed. Code signing needs a certificate or, for open-source projects, SignPath Foundation, which wants an automated CI release build first; recorded as the next step rather than shipped untested.

### Docs: what is in a release, and what is not
- New `docs/RELEASE_CONTENTS.md`: every part of the release zip with what it is, whether the app reads it and whether editing it is safe; and every tracked top-level entry of the repository with whether it reaches a release. `tests/test_release_contents.py` keeps it true: a new top-level entry with no row fails, as does a "not shipped" entry that the spec or `build.ps1` copies, or a file the build refuses that the page does not mention.

### Release: the build runs the built app, and makes a release zip that cannot be mistaken for a finished one
- `build.ps1` now launches the real exe on a drive script (`benchmarks/visual/frozen_smoke.json`, run by `tools/frozen_smoke.py`) and fails the build unless the report is a clean PASS: exit status 0, a fresh report, every required assertion present and ok, nothing dropped from the error ledger. It asserts the help is read from the bundle (new `help_report` driver step) and that the install self-check reached `verified` (new `install_report` step, which waits for the worker). The launcher is Python, not `Start-Process -Wait`, so a hung run cannot hang the build, and on a timeout it kills only its own process tree.
- `build.ps1` refuses a tree with uncommitted changes (`-AllowDirty` for local experiments; the stamp records it and About says "MODIFIED TREE"), and `-Release` refuses a dirty tree outright, and an unknown version or commit.
- `-Release` (`tools/make_release_zip.py`) writes `OpenChemStudio-v<version>-windows-x64.zip` with one versioned top folder (the old fixed `OpenChemStudio\` let an unzip over an older version mix two versions' files), checks its inventory, extracts it to a folder with a space in its name and smoke-tests THAT copy, and only then writes `SHA256SUMS.txt` from the final bytes and promotes both files. A failure leaves no file that looks final; an existing release is never overwritten without `-Force`.

### Release: the app checks its own data files against the build
- A release now carries a manifest of the hash and size of every data file the application ships (generated by `packaging/openchem.spec` from its own `datas` list, so there is no second path map; `openchem/install_check.py`). At startup, off the UI thread, the app compares them and, if anything is changed or missing, says so in the status bar and in Help > About. It never blocks, repairs or deletes anything, and it detects accidental damage only: it is not tamper protection, since the expected hashes ship inside the same unsigned exe.
- `build.ps1` proves the manifest against the tree PyInstaller actually produced (`tools/verify_install_tree.py`) before it stages anything.

### Release: the in-app help is bundled, not shipped as editable files
- A release build now carries the four help documents inside the exe's archive (`tools/build_help_bundle.py` generates `openchem/_help_bundle.py`; `help.py` reads it whenever the app is frozen and never falls back to disk). Before, the markdown sat loose in `_internal\openchem\docs\` and the Help window's Open file button opened it, so saving there could remove a help anchor and leave F1 empty.
- Open file now opens a read-only copy in a temporary folder. A checkout still reads `docs/*.md` directly.

### Release: a GitHub Actions workflow builds and drafts the release from a tag
- `.github/workflows/release.yml` builds the release on a clean Windows runner when a `v<version>` tag is pushed: `build.ps1 -Release -Installer` (which smoke-tests the built app, the extracted zip and the installed app), a checksum check, a build provenance attestation (`gh attestation verify` proves a file came from this workflow and repository), then a DRAFT GitHub Release with the zip, the installer and `SHA256SUMS.txt`. Nothing is published; a person tries the installer and presses Publish. A pull request that changes how a release is made runs the same build as a dry run, and `workflow_dispatch` runs it on demand.
- Safety shape, held by `tests/test_release_workflow.py` (five mutations each fail it): no permissions by default and only the draft job can write; every third-party action pinned to a full commit SHA; no `${{ }}` spliced into a shell script; Inno Setup pinned by version and sha256 (Chocolatey has no 6.7.3); a tag that does not match `pyproject.toml`, or a version with no changelog section, fails in seconds before the long build (`tools/release_info.py`).
- New `docs/RELEASING.md`: how to cut a release, the by-hand checklist before Publish, how to check a download, and what to do when it fails. Still not signed; SignPath Foundation is the free route and wants exactly this kind of build.

### Docs and code: other companies' products are no longer named in the repository
- Comments, docstrings, documents, test names and user-visible descriptions that described a commercial structure editor and its maker by name now say "the reference editor" and "the vendor", defined once in `docs/README.md`; where a number was checked against it, the text still says what was checked and where it was read. 95 files; the geometry definitions checklist was renamed to `GEOMETRY_DEFINITIONS_CHECKLIST.md`; `CALCULATOR_REFERENCE.md` and `SOURCES.md` were regenerated, not edited. A roadmap section of reference programs to emulate was removed from `docs/ROADMAP.md`. Third-party bundles (Ketcher, Mol*) and a file-format header tag in molfile fixtures are left as they are.
- New `tests/test_no_competitor_names.py` fails if any tracked text file (or a file name) names such a product, so it cannot creep back. Git history is not rewritten.

### Release: the exe says which product and version it is, and the code signing policy and privacy page
- `OpenChemStudio.exe` carried NO version information (blank product name, company and version in Properties > Details); the installer already did. `packaging/win_version_info.py` now writes the exe's Windows version resource from the one version in `pyproject.toml` (the spec passes it to PyInstaller), the installer script states its product name, company and version explicitly, and `build.ps1` reads the BUILT exe back and fails if the product name or version is not what it should be. Code signing wants this: SignPath Foundation's terms enforce product name and version metadata.
- New `docs/CODE_SIGNING_POLICY.md`, linked from the README: the signing policy (what is signed, built by the public release workflow, a person approves every release, roles, account security) written for SignPath Foundation's terms, honest that releases are NOT signed yet and that the project is applying, and a privacy statement: no accounts, telemetry, usage statistics or self update checks, and a table of every service the program can contact, when, and what is sent. `tests/test_code_signing_policy.py` fails if the code names a host the page does not, so the privacy statement cannot fall behind the code.

### Release: the built app was missing RDKit's natural-product scorer, which broke the descriptor batch
- Found by running the scores and AI-assistant drive scripts against the BUILT app (the "feature smoke" in progress): the whole rdkit descriptor batch failed with `No module named 'npscorer'`, so every derived score that reads a descriptor had no value. `packaging/openchem.spec` collected `Contrib/SA_Score/*.py` but not `Contrib/NP_Score/*.py` (the model file came with the data collection; the module did not), the same trap that once broke every Physicochemical property. The spec now collects it, `build.ps1` checks the module and its model are in the built tree, and `tests/test_packaged_data.py` scans the code for every `RDContribDir/<name>` it reads and fails if the spec or the build check does not name it, so a third one cannot be added silently.

## [0.10.0] — 2026-08-17

328 commits since 0.9.0. Summarised by capability; the git log is the
per-commit record.

### Added

**Solubility**
- A **Solubility** category in the Properties panel: intrinsic solubility
  in logS / mg·mL⁻¹ / mol·L⁻¹, a Low/Moderate/High category, solubility at
  a chosen pH, and a pH–solubility curve. The baseline is ESOL; a pKa can
  be typed in and overrides the predictor.
- A **BCS high-solubility screening estimate** against the ICH M9 window
  (pH 1.2–6.8, ≤ 250 mL). It is bounded rather than capped: the dose number
  is sandwiched between the solubility floor and the uncapped
  Henderson–Hasselbalch ceiling, and PASS or FAIL is reported only when
  both bounds agree. Four of five reference drugs get a sound verdict where
  a capped version returned one blank class.
- **Solubility in 91 non-aqueous solvents**, via Abraham's solvation
  equation. Both halves are looked up rather than predicted — measured
  solvent coefficients and measured solute descriptors — so a compound
  nobody has measured is refused by name, and two literature sources that
  disagree by more than a factor of ten in the answer are refused rather
  than averaged.
- Salt precipitation is bounded by Avdeef's cited *sdiff 3–4* rule
  (4 log units for an acid, 3 for a base in 0.15 M NaCl), replacing a
  symmetric constant that had been inferred from a screenshot.
- Two benchmark corpora with **de-leaking**: the Solubility Challenge
  (Llinàs 2008) and its 2020 tight set, scored against ESOL with the
  General Solubility Equation as a published baseline.

**Working with conformers**
- Conformers are superimposed on the lowest-energy one for display, and
  stepping between them keeps the camera where you put it — so flipping
  through a set shows the difference in shape and nothing else. The stored
  coordinates are untouched; the superposition is recomputed for viewing.
- The energy shown is relative to the lowest rather than the raw
  force-field number, with the absolute in the tooltip.
- **Use in 2D Editor** hands the editor the 3D structure *as you have it
  rotated*, keeping z, so the canvas shows a projection of the geometry
  you were looking at. Crossing bonds are what that looks like. Ketcher
  holds those coordinates through subsequent edits.
- An angle whose projection puts atoms on top of each other is reported
  rather than silently replaced with a tidier one.

### Fixed

- **The solubility benchmark double-counted three polymorph pairs**, and
  the published Solubility Challenge figures moved as a result. SC-1
  carries chlorprothixene, sulindac and phthalic acid twice each — one
  InChIKey, two solid forms, differing by up to 0.88 log. ESOL predicts one
  number per *structure* and has no representation in which the forms
  differ, so scoring both counted those compounds twice **and** charged the
  polymorph gap to the model as prediction error. They are refused now, the
  same way ampholytes are:

  | stratum | was | now |
  | --- | --- | --- |
  | all | n=67, bias −0.20 | n=61, bias −0.17 |
  | acid | n=22, bias +0.06 | n=18, bias +0.26 |
  | base | n=29, bias −0.52 | n=27, bias **−0.59** |

  Found when `benchmarks/solubility/base_bias.py` halted on the
  contradiction rather than averaging it away. The superseded numbers
  appear in PR #28's body, which is immutable history — these are the
  current ones.

- **Multi-site ionization composes multiplicatively, not additively.** The
  Henderson–Hasselbalch factor was computed as `log10(1 + Σ terms)` where
  it should be `Σ log10(1 + term)`, so a molecule with two or more
  ionizable centres never reached the doubly-ionized scaling. Measured on a
  pKa 3.0/4.5 diacid at pH 8, the old form understated the adjustment by
  **3.49 log units**. This reached logD, the logD curve, CNS MPO and the
  BBB descriptors as well as solubility. Monoprotic answers are unchanged,
  which is why it survived so long — and the correct form was already
  present one module away, in the pH-curve microspecies code.
- A drawing derived from a conformer no longer loses its chiral flag,
  which had it describing a resolved molecule as a relative arrangement
  ("AND Enantiomer" rather than "ABS") while its SMILES kept the
  stereocentre.
- The Atom Inspector no longer raises when the structure changes while an
  atom is selected — a stale index reached RDKit and unwound the whole
  event dispatch.


**Crystallography**
- Open a CIF, draw its unit cell, and report what the structure is.
- A crystal is a first-class project object — renameable, deletable,
  undoable — and stores its CIF *text*, so a later reader improvement
  reaches projects already saved.
- Clicking a site in the cell answers what that site is: the coordination
  polyhedron named from real angles, with the tolerance derived from the
  reference geometries rather than chosen.
- Lattice energy for salts with complex ions, from formula-unit volume
  rather than from ionic radii, so nitrates and hexachlorometallates are
  answerable at all.
- Ion charges are read from the CIF where the deposit states them.

**Biological assemblies**
- Read, validate and *build* the assembly a depositor annotated, from
  both PDB `REMARK 350` and mmCIF `_pdbx_struct_oper_list`.
- Dock against the built assembly, opt-in and with no silent fallback.
- An external gate scores what is built against RCSB's own generated
  assemblies.

**Chemistry**
- Lewis acid/base adduct prediction on evidence rather than a score, with
  conceptual-DFT descriptors and ΔSCF (Koopmans inverts the ammonia /
  phosphine ordering, so it is reported with that caveat attached).
- Metallocenes drawn the way people actually draw them — bonds from the
  metal to both rings — are now perceived, by normalising the drawing
  rather than forking the vendored engine.
- Oxidation states, built around refusing to answer where it cannot.
- A molecule analysis engine, with the Structure Check panel as its first
  consumer.

**Provenance**
- **[docs/SOURCES.md](docs/SOURCES.md)** — every paper, dataset, legal text,
  standard and bundled library this project rests on, with what uses it and
  how far the citation has been checked. Generated from `docs/sources.toml`
  and guarded, so a citation that bypasses it, an entry for a deleted
  feature, or a bundled library with no licence file all fail the suite.
  60 sources; `citation` means the reference is right,
  `citation_and_claim` means the number this project *uses* was checked
  against the source.
- **Ketcher's licence, which had never shipped**, plus
  `THIRD-PARTY-NOTICES.txt` generated from the lockfile for the 318
  further packages inside its bundle. Their notices are not recoverable
  from the artifact — the build strips comments, so two banners survive in
  35 MB — so they are produced from `package-lock.json` and the licence
  files in `node_modules/`.

**Elsewhere**
- A `?` on every panel, with help search that reads the document text
  rather than only the headings.
- A periodic table that answers questions; a Structure menu and context
  menus; batch operations over the project.
- Plugins can contribute reaction templates.

### Fixed

- **A Drago E/C parameter was wrong, and only the paper could say so.**
  Methylamine's `C_B` shipped as 3.13 where Vogel & Drago 1996 Table 1
  prints 3.12 — 52 of the 53 shipped parameters matched. It never showed
  up because the validation averages eight adducts and cannot see one
  value 0.01 out.
- **`electronegativity.json` claimed the Allred set is "reproduced in the
  CRC Handbook".** Against table 9-103 of the 97th edition, 72 of 85 agree
  and 13 do not, because that table gives values for the most common
  oxidation state — a different quantity. No shipped value was wrong; the
  word was.
- **The documentation guard was checking the machine, not the
  repository.** It enumerated files with `rglob` over the whole tree —
  38,680 files against git's 1,021 — so a cited path resolved if anything
  in `.venv` matched it. It asks `git ls-files` now, and is 120× faster.
- **The same deposit loaded as mmCIF and as PDB was not the same
  receptor.** Two-letter element symbols (Zn, Cl, Fe, Se, Na) were
  silently dropped from mmCIF because the element lookup is
  case-sensitive and the PDB archive writes them uppercase; which copy of
  a repeated ligand defined the docking box depended on chain labels that
  mean different things in the two formats; and no hydrogens were added
  to an mmCIF receptor at all. Prepared-receptor parity across the 48
  curated targets went from **0 of 48 to 38 of 48**; the remainder differ
  only in polar hydrogens and nitrogen typing, which is documented rather
  than claimed fixed. See `docs/VALIDATION.md`.
- The conformer de-duplication threshold had been calibrated on a
  molecule whose distance distribution is bimodal, and did not
  generalise.
- Results were cached under a key that survived editing the molecule.
- The docking box was drawn around a ligand that was then left in it.
- Undo now reaches the panels and the docking poses, not just the
  project; the undo stack belongs to the document, and unsaved work is
  asked about.
- Numerous Qt lifetime bugs that crashed the test suite: self-capturing
  lambdas leaking their widgets, the undo stack making window destruction
  fatal, and garbage collection running inside another test's event
  dispatch.

## [0.9.0] — 2026-08-04

First public release. The history behind it is 153 commits; this entry
summarises by capability rather than listing them, because a per-commit log
of the whole project is not what a changelog is for.

Versioned 0.9.0 rather than 1.0.0 deliberately: the functionality is
extensive and benchmarked, but the project has essentially one user, no
continuous integration, and packaging verified only on Windows.

### Added

**Structure editing and visualisation**
- 2D structure editor (Ketcher), with its native actions — Aromatize,
  Layout, Clean Up, Calculate CIP, Check Structure, explicit hydrogens —
  reachable from the application's own menus.
- 3D conformer viewer (3Dmol) with style switching, conformer navigation,
  distance/angle measurement, and molecular surfaces (vdW, SAS, MS).
- Macromolecule viewer (Mol\*) with cartoon representations and per-residue
  colouring.
- Visualisation layers that composite: per-atom colouring, per-residue
  colouring, surfaces, and continuous scalar fields painted onto a surface.
- Continuous 2D property heat maps alongside discrete atom colouring.

**Calculators**
- 46 calculators across 23 categories, driven by a registry so a new one is
  a registration rather than a UI change: physicochemical, identity,
  topology (Wiener, Randić, Balaban, Platt, Szeged, Harary), 3D geometry,
  surface area, stereochemistry, medicinal chemistry (Lipinski, Veber,
  Ghose, Egan, Pfizer 3/75, GSK 4/400, Rule of Three, QED, PAINS, BRENK),
  ADMET, Hückel π systems, dipole, CNS MPO, polarizability, steric
  parameters (exact cone angle, percent buried volume), substructure search,
  interaction analysis, structure generators and Markush enumeration.
- A generic settings dialog built from each calculator's declared
  parameters, and an inspector showing 2D and 3D projections of per-atom
  results from one shared colour scale.
- pH-dependent calculators — charge, logD, TPSA, microspecies — and pH-curve
  charts.

**Docking**
- Molecular docking via AutoDock Vina, with per-pose interaction analysis
  covering hydrogen bonds, salt bridges, π-stacking, cation-π, hydrophobic
  contacts and metal coordination, painted onto the receptor.
- A curated library of 49 receptors with binding-site boxes already located
  and validated by redocking.
- A structure contents dialog listing chains and residues, with chain
  exclusion before docking.
- Search boxes derivable from a bound ligand.

**Quantum chemistry and NMR**
- ORCA integration for single point, geometry optimisation, frequencies,
  NMR shielding and spin–spin coupling.
- TMS reference calibration, cached per method/basis, plus empirical linear
  scaling of computed shieldings, CPCM solvent and Boltzmann conformer
  averaging.
- An nmrshiftdb2 HOSE-code shift lookup with measured per-band error, built
  from a one-click download.
- A hybrid predictor selecting between lookup and ab initio per atom on
  measured expected error.
- 1D signal view with equivalence grouping, integration, first-order
  multiplicity and diastereotopic splitting; HSQC/HMBC/COSY correlation
  tables, scatter plots and contour rendering.

**Naming**
- A vendored deterministic IUPAC naming engine, working offline, with every
  generated name verified by OPSIN round-trip.
- PubChem lookup and OPSIN name-to-structure import, each labelled with its
  source and exactness rather than merged.

**Structure I/O**
- PDB, mmCIF, BinaryCIF and gzip, detected by content rather than extension.
- Deposited biological assemblies rather than only the asymmetric unit.

**Sidecars and infrastructure**
- One-click installation for pkasolver, ADMET-AI, a Temurin JRE and the NMR
  index, each into a configurable, movable data directory, each individually
  removable.
- A job system with progress and cancellation, a jobs panel, and on-disk
  logging so a failure outlives its session.
- A plugin system loading plugins as source beside the application; AI
  assistant, database search and reaction prediction ship with it.
- PyInstaller packaging into a one-directory Windows build that requires no
  Python, with a verification step for every payload item that fails
  silently at runtime.
- An About dialog reporting version, build commit, library versions and
  detected external tools, with a Copy button for bug reports.

**Benchmarks**
- A permanent naming benchmark: 181 molecules scored by OPSIN round-trip.
- NMR benchmarks including a held-out nmrshiftdb2 split and DELTA50 as
  external ground truth, scoring selection accuracy and regret rather than
  MAE alone.
- Docking redocking validation across the receptor catalogue.
- ADMET benchmarks that measure the size confound rather than reporting
  around it.

### Changed

- NMR band error constants now have one owner rather than two copies that
  had drifted apart.
- The hybrid NMR predictor no longer refuses a merge on calibration
  disagreement; it reports the calibration check instead. DELTA50 showed the
  gate cost a real gain and prevented no measured harm.
- External tool configuration points at a folder rather than a buried
  executable.
- Every outbound HTTP request identifies the application — a missing
  User-Agent was a 403 on some hosts.
- Reference documentation moved into `docs/`.

### Fixed

- **The receptor Vina docks and the receptor the analysis reads back are now
  the same receptor.** Five separate instances of this bug class were closed:
  stripped residues, alternate locations in mmCIF as well as PDB,
  symmetry-generated copies, excluded chains, and one untyped atom that made
  Vina reject an entire receptor.
- Multimeric receptors: every subunit is now seen.
- Residue numbering in interaction analysis.
- The ESP surface was computed for a molecule carrying a net charge it does
  not have — an incomplete charge map is now refused rather than defaulted.
- Per-atom polarizability overran the atom-colour range.
- A Hückel π-electron count that ignored formal charge, so cyclopentadienyl
  anion and tropylium cation — the two textbook aromatic ions — were both
  wrong.
- HOSE environments are coded from the heavy-atom view, merging two
  vocabularies that had been kept apart.
- The frozen build was broken, and the ADMET runner was never bundled.
- ORCA's scratch directory is kept space-free, as the code already claimed.
- Open Babel's format plugins are bundled, without which docking dies with
  an error naming neither Open Babel nor a file.
- Sidecar re-runs repair a partial install rather than failing on step one.
- The test suite no longer writes settings into the Windows registry, and no
  longer hangs — the cause was accumulating QtWebEngine helper processes.

### Removed

- STOUT — dead upstream, and superseded by the vendored deterministic namer,
  which is more accurate, has no ML dependencies and runs 16× faster.
- The empirical SMARTS NMR estimator, replaced by the nmrshiftdb2 lookup.
- The 3D viewer's "Color by" dropdown, superseded by the registry-driven
  calculator inspector.

### Measured and deliberately not shipped

Recorded here because it is part of the release, not an omission from it:
Miller polarizability, HLB, the TSEI steric index, a trained NMR shift
model, and PDBFixer-based missing-residue repair were each built far enough
to be measured and then dropped. See
[docs/VALIDATION.md](docs/VALIDATION.md).

[0.10.0]: https://github.com/xaerogonzo/OpenChem-Studio/releases/tag/v0.10.0
[0.9.0]: https://github.com/xaerogonzo/OpenChem-Studio/releases/tag/v0.9.0
