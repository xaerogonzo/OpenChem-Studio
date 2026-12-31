# Architecture

## Layering

Strict one-directional dependency flow. UI code never imports `rdkit` or
`openbabel` directly — enforced by a test (`tests/test_layering.py`) that
scans `app/` and `ui/` for those imports.

```
UI (widgets/panels)
   |  dispatches
   v
Commands (QUndoCommand — undo/redo, and the future scripting/automation surface)
   |  call
   v
Services (async, progress-aware, publish typed Events)
   |  operate on
   v
Domain models (pure dataclasses, no RDKit/Qt — referenced everywhere by UUID)
   |  realized by
   v
Chem engine (the ONLY layer that imports rdkit / openbabel)
```

Events flow orthogonally to this stack: services publish typed `Event`
objects (`src/openchem/events/events.py`) on a typed `EventBus`
(`src/openchem/events/base.py`); UI panels — and eventually plugins —
subscribe by event type rather than by ad-hoc signal name.

## Package map

| Package | Responsibility |
|---|---|
| `openchem.domain` | Pure data: `MoleculeModel`, `ProjectModel`, `DescriptorValue`, `ConformerModel`, the report types (`Fact`/`Detail`/`AtomReport`/`BondReport`/`MoleculeReport`/`ReportResult`, plus the producer-declared `ArrowAnnotation`/`ConeAnnotation`/`AxesAnnotation` a result carries on `ReportResult.spatial` — geometry the CALCULATION produced, validated fail-closed by `valid_spatial_annotation` and never UI decoration; `ReportResult.charts` is the SECOND such channel, built to that precedent — a `StickChartAnnotation` validated by `valid_chart_annotation`, which checks the SHAPE of the declaration and refuses to judge the chemistry, so a chart is declared by its producer and never derived from whatever numbers a report's facts happen to contain), `MergedResults` (several reports for one molecule kept WHOLE beside a flattened fact view, so charts, spatial annotations, provenance and stale state are read off the reports rather than copied into one anonymous result that could carry only one `report_id`), `mass_spectrum.py` (`IonSpecies`/`MassPeak`/`MassSpectrum`/`SpectrumBasis` — an ion's identity is a COMPOSITION plus a charge and never a scalar mass delta, because an adduct with its own isotopes contributes its own envelope and a number has nowhere to put it), `MacromoleculeModel`, `DockingBox`/`DockingPoseModel`/`DockingResultModel`, plus the shared `CacheState` enum and `Provenance` dataclass (`domain/common.py`). No RDKit, no Qt. Molecules (and macromolecules, and docking results) are identified by UUID, never filename or list position. **`crystal.py` (`Lattice`/`SymmetryOperation`/`Site`/`Crystal`) is the periodic solid, and it does NOT inherit from the molecule model in either direction** — see "A crystal is not a molecule" below, which is the load-bearing decision of that work. |
| `openchem.chem` | The only place `rdkit`/`openbabel` are imported, and by some margin the largest package (**186 modules, counted 2026-12-31**, plus the `regulatory/` subpackage; the newest, `series_analysis.py`, suggests a shared core for a set of molecules and splits each into core and R-groups, the toolkit's `rdRGroupDecomposition` with every setting named, and is the only chemistry behind Tools > Series Analysis). Grouped by what they are for, since the flat listing is no longer navigable: **core** — `engine.py` (`ChemistryEngine`: MoleculeModel <-> RDKit Mol, canonicalization, 2D depiction including the property heat map, 3D measurement, and `formal_charge()`, the one place UI gets a chemistry-derived default without importing rdkit), `identifiers.py`, `io_backends.py`, `camera_orientation.py` (the rotation a 3D viewer camera applies, as a matrix — pure arithmetic with no RDKit in it, so the one transform that can be plausibly backwards is testable without a molecule or an event loop). **Structure files** — `structure_io.py`, `binarycif.py`, `structure_summary.py`, `molblock_summary.py` (counts and charge from a held molblock, for the Inspector dump), `structure_assembly.py`; see the pipeline section below. **Docking** — `docking_providers.py`, `vina_engine.py`, `pose_analysis.py`, `reaction_components.py` (formula, molar mass, elements and charge of a reaction-table row), `pose_plausibility.py` (four distance checks on each pose, stored beside the interactions), `pose_choice.py` (the sentence under the pose table saying pose 1 is the best-scoring pose and not a verified one, and which poses the score cannot separate from it; pure), `binding_site.py`, `receptor_library.py`, `interaction_analysis.py`. **Sidecars** — `sidecar_binding.py` (which calculators run in a sidecar interpreter and the one wrapper that binds a path to them; `bootstrap` binds the person's settings, the command line binds `--interpreter NAME=PATH`, so a calculator cannot be a sidecar one in one and not the other). **Structure coverage** — `coverage_hooks.py` (the hooks behind `CalculatorDefinition.preflight`: each calls its calculator's own refusal function and says covered, covered with a limit, or certain to refuse, so a row can say so before a run; design in `docs/STRUCTURE_COVERAGE_DESIGN.md`). **Quantum/spectroscopy** — `orca_engine.py`, `orca_partial.py` (the geometry an ORCA optimization had reached when stopped, read from `job.xyz` or the trajectory's last complete frame and kept only if sound: atom count, element order and finiteness; never the input geometry as a stand-in), `orca_progress.py` (an incremental, pure reader of an ORCA geometry optimization's stdout: cycle, energy, the five convergence criteria, optimizer resets; a field not yet printed is None, never 0; the snapshot types are `domain/opt_progress.py`), `proton_affinity.py` (the chemistry of the proton-affinity and gas-basicity calculation, ported from the benchmark that measured it: scope check, structures and ORCA input, output reader, symmetry-number override and the selection of PA and GB with the site table; no engine, the run is a later stage), `bond_dissociation.py` (the chemistry of the X-H bond dissociation enthalpy calculation, ported from the two benchmarks that measured it: scope, the bond classes, the parent's conformers and the radical starts made from them, the radical-skeleton check, the bond enthalpy from the lowest structure of each species and the measured error stated beside it; no engine, the run is `QuantumChemistryService.request_bond_dissociation`), `quantum_run_request.py` (every rule for whether a molecule may be run on ORCA as asked, with what, and what the service is handed: the Quantum Chemistry panel's Run button reads its widgets into a `RunChoice` and calls `prepare_run`, and an assistant's card is to call the same function, so the two cannot disagree; no widget, no event), `psi4_engine.py` (Psi4 as a second engine for single points and optimizations: the functional mapped by name through a table checked against ORCA, because the same label is not the same functional; `docs/PSI4_ENGINE_DESIGN.md`), `xtb_engine.py` (xtb, GFN2/GFN1-xTB, as a third engine for single points, optimizations and frequency jobs; registered with the service and offered by the Engine box when `xtb/executable_path` is set, with a locate-only External Tools tab and its own method presets (`QuantumEngineProvider.method_basis_presets`). The charge, spin and job travel in a header comment on the input’s first line because `command_args` is not handed them, the geometry is a Turbomole block because xtb refuses a `.inp` name, the electron count is checked because xtb accepts an impossible one, and a run is judged from stdout only; `docs/EXTERNAL_TOOL_CANDIDATES.md`), the `nmr_*` family (database lookup, HOSE codes, scaling, TMS referencing, the lookup+ORCA hybrid, correlation, signals), `huckel.py`, `electronic_properties.py`, `dipole.py`, `qc_dipole` (last complete QC dipole block: Debye magnitude plus optional vector, origin and frame), `fukui.py` (condensed Fukui functions from the Hirshfeld charges of a molecule's neutral, cation and anion: pure arithmetic with no ORCA in it, which refuses a state whose charges do not sum to that state's charge; `orca_engine.py` supplies the charges), `fukui_plan.py` (which ORCA jobs a Fukui run has and which finished one it reads: an anion's N+1 state is a dianion, written last so that its failure costs f+ and not f-; the extra SCF starts an anionic state gets at a basis with diffuse functions and the choice of the lowest solution, and the hole starts of the N-1 state that look for other states of the cation; pure), `fukui_states.py` (which state of the cation f- is read from: the lowest of the N-1 jobs, a degenerate level averaged, the states within 0.5 eV reported as competing; pure), `boltzmann.py`, `tautomer_conformers.py` (the conformer pool behind one stereo class of one tautomer: seeded ETKDG, a force-field prefilter, the project's own distinct-conformer prune, a top-K or capped selection, and a recipe-based identity) and `tautomer_nmr.py` (tautomer NMR, P5: which stored tautomer geometries NMR is run on and which conformers of a tautomer belong in one average -- the part that needs no ORCA; the run itself is in `services/quantum_chemistry_service.py`) and `tautomer_distribution.py` (candidate generation, conformer-search policy, 3D embedding and incomplete-aware Boltzmann combination for the real tautomer-distribution feature -- builds on `boltzmann.py`'s own `boltzmann_weights`, never reimplements it; the QC orchestration that runs the actual ORCA jobs lives in `services/quantum_chemistry_service.py`), `nmr_measured.py` (a MEASURED NMR spectrum read from JCAMP-DX, as an immutable record with its provenance and a hash of the original bytes -- never merged into a prediction, and scaling is view state, not data) and `nmr_export.py` (a predicted spectrum written as JCAMP-DX or an SD file, read from the signals and the viewer's parameters and labelled predicted), `tautomer_ranking.py` (RDKit's own heuristic tautomer preference score, competition-ranked with ties kept as ties, and its four-valued cross-check against ORCA -- a heuristic, never an energy or a probability, so nothing in it may feed a population or the validation gate), `tautomer_validation.py` (the PREREGISTERED validation of the tautomer-distribution model: its criteria and reference values are data in `data/tautomer_validation.json`, a closed schema frozen before any number was computed and pinned by hash, and this module is the comparison -- tautomer-level, rebaselined to the reference's own zero, pairwise tie-aware ranking and a per-system MAE AND maximum-error gate -- as pure functions; the ORCA half is `tools/tautomer_validation.py`, which drives the application's own path), `ir_export.py` (a predicted IR spectrum written as a labelled JCAMP-DX PEAK TABLE -- positions and integrated intensities with no lineshape, the same decision the IR plot makes, and not readable by this application's own overlay import, which refuses peak tables by design), `vibrational_modes.py` (normal-mode character by internal-coordinate decomposition), `mode_animation.py`, `orca_surfaces.py` + `cube.py` (driving `orca_plot` and reading Gaussian cubes into the existing `ScalarField`), and `jcamp.py` + `spectrum_overlay.py` (reading a measured spectrum and reconciling it with a computed one). **Calculators** — `descriptor_providers.py` plus the per-topic modules it registers (`topology_analysis`, `geometry_analysis`, `surface_analysis`, `elemental_analysis`, `steric`, `substructure`, `structure_generators`, `markush`, `logd`, `ph_curves`, `pka_sites`, `pka_species_ladder`, `mpo_scores`, `bbb_stereo`, `stereo_elements` (which perceived stereo elements count: an atom is a stereocentre only with four neighbours or fewer, so SF6 and PF5 are not reported as chiral), `open_shell_charges.py` (what the partial-charge models do with a radical: the models that failed the preregistered measurement against ORCA Hirshfeld return no charges for an open-shell structure, QEq passed and carries a note; `open_shell.is_open_shell` is the one predicate), `open_shell_geometry.py` (the measured geometry of eight small open-shell molecules, built rather than searched: six diatomics at their spectroscopic r_e, methylene by multiplicity, CH3 and NH2 as listed by NIST CCCBDB; no energy, not optimised, each with its source), `open_shell.py` (what a structure says about unpaired electrons and the spin choices that follow: the high-spin default multiplicity, electron parity and the spin note, pure; RDKit stores no multiplicity, so it is a default and never a fact; `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`), `scalar_field`, `alignment`, `molecular_dynamics`, `calculator_options`), and `components.py` (WHICH components of a drawing each calculator is handed -- the one place a `CalculatorScope` is applied, so Properties, Batch and the 3D overlay cannot select differently: a compound property on the ChEMBL parent, a description of the drawing on the whole of it, and a coded refusal when a salt has no single parent), `salt_mode_a.py` (Mode A from four molecules: two parent neutrals and two product ions, with domain refusals; metal-hydroxide parse and workflow-3 adapter; no UI), `salt_mode_c.py` (Mode C: cartesian product of candidate states of one two-component pair, cap 50, pKa not used to rank; Tools > Salt Composition uses it), `salt_compose.py` (the window's one chemistry entry: Analyze / two neutrals / two ions / enumerate into a SaltPreview; pKa never ranks; charge-valid is never an isolable salt), `salt_ionization.py` (fully specified ionization: a site transform moves hydrogen count and formal charge together, net charge alone is refused, and several microspecies at one charge are listed rather than picked; no UI), `ionic_species.py` (a small cited ion catalog from `data/ionic_species.json`; structures only, no pKa numbers; no UI), `salt_hydrates.py` (cited listed-n for a binary ion pair from `data/salt_hydrates.json`; evidence only, never invents water; no UI), `salt_components.py` (Mode B analysis of a disconnected drawing: graph identity, drawn counts, a diagnostic theoretical ratio, and no silent rewrite of an unbalanced drawing; no UI), `route_ranking.py` (the order a plan's routes are shown in: the PaRoutes route score, equal scores sharing a rank, then the planner's own score; pure, and held to the benchmark's own ranker by `tests/test_synthesis_route_ranking.py`), and `route_validation.py` (what can and cannot be checked about one planned route, as separate outcomes on the `ValidationReport` and never one pass/fail: molecules parse, each step's reaction parses and its sides are the molecules the step connects, atom mapping complete/partial/absent, atom conservation only where the mapping is complete and `not_assessable` otherwise, stock, and what the planner did not supply; nothing is repaired or invented; moved from the spike's `benchmarks/synthesis/route_validator.py`, which the frozen quality benchmark still runs and a test holds it equal to), `reaction_depiction.py` (one step of a planned route drawn as an SVG, reactants then arrow then product, from the planner's PLAIN molecules and never from its mapped reaction, so no atom-map number is printed beside an atom; raises `DepictionError` naming the molecule it cannot read, and the panel shows a sentence in its place), `synthesis_gate.py` (the regulatory gate on synthesis planning: one decision about the TARGET before any process starts, `allowed`, `refused` on a CWC Schedule 1 match or `unscreened`, from its OWN engine built from the shipped rulesets only and failing closed, plus alerts on the molecules of a planned route from the wider rulesets; the decision types are `domain/synthesis_gate.py`). **Sidecars** — `pka_providers.py`/`pka_runner.py` and `admet_providers.py`/`admet_runner.py`, each a pair where the `_runner` is executed BY the sidecar's own interpreter and imports nothing from `openchem`. `pka_worker.py` keeps ONE pkasolver sidecar warm between structures (a single owner thread over a request queue, `pka_runner.py --serve` as the child, idle expiry, killed on timeout, an idempotent `shutdown_worker()` wired to `aboutToQuit`): it removes the ~3 s model load a fresh process paid per new structure, while a structure already seen is still answered from `pka_providers`' own cache without reaching it, and `use_cache=False` still runs a fresh one-shot process. `aizynth_planner.py`/`aizynth_runner.py` are a third such pair for the synthesis helper, with one difference: the child runs in the USER'S OWN planner environment (AiZynthFinder needs Python 3.10 to 3.12 and `numpy<2`), never in OpenChem's and never imported into it; `aizynth_runner.py` takes one JSON request on stdin and writes one JSON document on stdout, checks every named model, template and stock file before the library loads, and is handed to that interpreter as a path, while `aizynth_planner.py` starts it with an argument array and `-I`, bounds its output and wall clock, kills it on cancel, types every failure, and turns the document into a `RouteSet` (`domain/synthesis_route.py`). **Naming** — `naming_providers.py` (structure <-> name across PubChem, the vendored engine, and OPSIN, each result labelled with its source and whether it is `exact`, `derived` or `parsed`) and `structure_annotation.py`, which takes the SECOND return value the naming engine always had: ring systems, functional groups, stereocentres and atom numbering, as plain atom-indexed data no vendor type escapes from, plus `atom_numbering.py` (the numbers the 2D editor draws beside the atoms: the drawing's own 1-based positions, or the engine's IUPAC locants -- and the STATUS LINE that keeps "numbered nothing" apart from "could not be numbered", since both draw an empty canvas) and `feature_vocabulary.py` (vocabulary v2's ontology -- what each feature IS, cited to the Gold Book by page, with its roles, charge states and relations -- written before any pattern; see "A feature is detected once" below) and `structural_features.py` (its detector: one SMARTS spec per feature with atom ROLES carried as map numbers, the charge state measured off the drawing, and the relation resolution and per-view projections every consumer reads). **Substances and bonding** — `substance.py` (what a structure IS rather than what it contains: molecule / ion / ionic salt / coordination / organometallic / mixture, each with its evidence, and a REFUSAL with its reason when the graph does not decide — `[Na+].[Cl-].[K+].[Br-]` could be NaCl+KBr or NaBr+KCl and nothing in the drawing says which; it also names the coordination polyhedron, but only from a real 3D conformer and only as an RMS deviation over EVERY donor-metal-donor angle against a reference with the same donor count -- the donor count never decides on its own, and the 10-degree tolerance is bounded below by the tris-chelate octahedra it must accept and above by the closest pair of references it must not match together), `organometallic_adapter.py` (**the only file that touches the vendored namer's perception**, deliberately, so that when that engine changes one file needs repairing rather than four), `lattice_energy.py` (Kapustinskii from the Shannon six-coordinate radii in `data/ionic_radii.json`; refuses polyatomic ions by name because they need a thermochemical radius instead), `nuclides.py` (NUBASE2020 as a read model, 5,684 nuclear states keyed on a `NuclideKey(z, a, state_index)` -- a TYPE rather than a bare tuple, because it is the identity contract carried through the chart, the click and the write refusal, and three places reassembling `(z, a, i)` by hand is where a click starts landing on the wrong state; half-lives in seconds with an eight-state qualifier vocabulary, because a bound, an estimate and a measurement must not render alike), `decay.py` (the decay-mode GRAMMAR rather than a 45-entry lookup, so a mode NUBASE adds later parses without a code change, plus the chain walk, whose every leaf states the reason it is one -- three PHYSICAL reasons and a fourth that is deliberately not physical, since `underspecified` describes the DATA rather than the nucleus and folding it into `unfollowable` would tell a reader no daughter exists when one does; and `DaughterProvenance`, because NUBASE names no daughter STATE, so drawing a chain at all means choosing one and every edge records whether it did), `decay_svg.py` (that chain on the chart of the nuclides -- (Z, N) determines the CELL and the state index chooses a slot within it, with the row pitch growing so a stack cannot reach the row below; an assumed edge is DASHED and the legend explains the dash, because a provenance that exists while failing to protect interpretation is worse than none), `isotopes.py` (writing a mass number onto a molblock; the element is DERIVED from the atom index and never passed in, which makes "apply C-13 to every oxygen" unexpressible rather than merely validated -- and `IsotopeRefusal` is a VALUE with generated text so `if "isomer" in message` never becomes application logic, since a molfile records a mass number with no place for a nuclear state and **the refusal is the feature**), `submitted_structure.py` (canonical SMILES of a Quantum run's submitted `input_molblock`: constitution, charges, isotopes and stereochemistry, no coordinates; empty is cannot-tell; this is not `same_structure`, which treats a mass label as the same molecule), `electron_shells.py` (an atom's configuration as `(n, l, occupancy)` triples — **the configuration string is an OUTPUT, never the state**, because taking an electron off the end of the displayed string is wrong for exactly the ions people try first: Fe's 4s empties before 3d though it filled after). **Crystallography** — `cif.py` (a small-molecule/mineral CIF reader, **separate from `binarycif.py`**, which is protein-oriented and reads neither crystal symmetry nor site occupancy — the overlap is "both are text with loops in"), `space_groups.py` (resolving a CIF's space-group SYMBOL to the operations it stands for, which is the fallback when the file lists none -- and `Crystal.symmetry_source` records which of the two answered, because a cell that was never expanded still has a formula and a density and every one of them is wrong), `crystal_analysis.py` (density, coordination shells under explicit periodic images, and the scene a viewer draws; a `Neighbour` carries the position of the IMAGE that is close, not the asymmetric-unit atom's, which is what lets `describe_site` answer a click with the same geometry classifier the molecular path uses), `crystal_report.py` (the facts, and the list of molecular calculators that do not apply -- derived from each calculator's own `applies_to` declaration, whose default is molecule-only, rather than from a blocklist of category names that had rotted in both directions), `powder_xrd.py` (the calculated pattern that report carries: d-spacings from the reciprocal metric tensor, absences from the structure's own symmetry operations rather than a table of extinction conditions), and `periodic_charges.py` (EQeq partial charges for a cell -- **the only calculation here about a periodic solid**, reached through `crystal_report.py` because a `CalculationRequest` cannot name a crystal; see the settled Known TODO)). **Batch** — `result_reduction.py` (every result shape collapsed to table cells), `analytics.py`, `clustering.py`. **Charges** — `charge_equilibration.py` (Rappé–Goddard QEq, Bultinck EEM and Ionescu 2013 EEM, all geometry-dependent, each refusing rather than approximating: QEq declines a non-convergent or final-bound-active solution by name, Ionescu a runaway charge; Ionescu's two shipped models live in `data/eem_ionescu2013.json`, built from the Table S1 test fixture by `tools/build_ionescu_parameters.py` and never edited by hand), `typed_eem.py` (two further EEM models typed by element and highest bond order -- Jiroušková 2009 B3LYP/6-31G* Merz-Kollman and NEEMP 2016 Ccd2016 NPA -- each its own model with its own kappa, never combined; pure numpy on element symbols, coordinates, a Kekule bond list and a net charge, refusing a type a model lacks by name and naming the other model when it has it; data in `data/eem_second_models.json` built by `tools/build_eem_second_models.py`; the plan and its checks are `benchmarks/charges/models/eem_second_models_preregistration.md`; reachable as methods of the 3D partial-charge calculator, NEEMP's for any molecule it can type and Jiroušková's for molecules with Cl, Br or S only), `resonance_forms.py` (the resonance forms of a molecule for those typed EEM models -- RDKit's own enumeration of the kekulised molecule, only the forms with the smallest sum of formal charges kept, a cap that makes the average refuse instead of guess -- and `typed_eem_for_molecule`, the one call that charges a molecule with the `resonance` option `averaged` (default), `as_drawn` or `refuse`; design `benchmarks/charges/models/eem_resonance_typing_design.md`), `geometry_charges.py` (those models ON the stored conformer, which is what makes them different answers from the drawing-based ones) and `protonation_geometry.py` (the dominant ionisation state at a pH on a conformer, with the geometry carried across rather than rebuilt — heavy atoms and retained hydrogens stay bit-identical and only the new hydrogens move), plus `result_structure.py` (which structure a per-atom result's indices refer to — the one it carries, for a result computed on a structure nothing stores, such as that pH state — and so which one a view must draw; kept apart from `atom_identity.py`, which answers the different question of which atom of one structure is which atom of another). `periodic_charges.py` is under Crystallography, because a crystal is not a molecule. **Lewis structures** — a deliberately layered family, and the layering is the point: `lewis_diagram.py` (what a Lewis structure SAYS, as data — no chemistry, no drawing, no Qt), `lewis_builder.py` (**the only RDKit in the feature**), `lewis_layout.py` (which 2D layout to draw it from), `lewis_svg.py` (the picture — no RDKit, no Qt, no chemistry), plus `lewis.py` (Lewis acid/base SITE analysis, offline from the structure alone) and `lewis_adduct.py` (whether a given acid binds a given base, and how strongly, from Drago–Wayland E and C parameters) and, for the first recipe (`domain/lewis_pairing.py`), `lewis_pairing_eval.py` (that pairing evaluated over stored quantum-chemistry runs into a `RecipeRun`) and `recipe_host.py` (the one chemistry question a recipe asks of a stored run: does its 3D input still describe the drawing). The two senses of "Lewis" living in one package is a naming collision worth knowing about: the first four are the electron-dot diagram, the last two are acid/base chemistry. **Group-contribution and empirical properties** — `group_contribution.py` (the mechanics two methods share, and nothing more), `joback.py`, `stein_brown.py`, `hansen.py` (Stefanis–Panayiotou), `gutmann.py` (donor and acceptor numbers from the classical tables), `energetics.py` (oxygen balance and detonation), `aromaticity.py` (HOMA per ring), `conceptual_dft.py` (hardness, softness, electrophilicity). **Three of these ship under a narrower claim than their output suggests**, and their docstrings say so in their own first lines: `hlb.py` ("and where it means anything"), `tsei.py` ("under that name only") and `polarizability_miller.py` ("both methods, with the traps") — see SCIENTIFIC_LIMITATIONS' "Numbers whose applicability is narrower than their output". **Elements and the periodic table** — `element_reference.py` (one element's facts, assembled from the three places they live), `element_palettes.py` (**what a cell's colour is allowed to MEAN**, which is a claim rather than a style choice), `electron_layout.py` (where a lone pair may be drawn, as rules rather than a placement) and `electron_overlay.py` (what the canvas overlay is TOLD, and nothing about where it draws). **Structure handling** — `structure_templates.py` (shipped complete-molecule catalogs as 2D molblocks and right-side placement for the Template Library; no dummy-atom fragments; `combine_to_the_right` keeps molfile S-groups for the `polymers` catalog because Ketcher `addFragment` drops `M  STY`), `fragment_fuse.py` (one-dummy fragment fused onto a selected canvas atom because Ketcher `addFragment` leaves `*`; complete-molecule insert stays a separate path), `peptide_sequence.py` (parse `AEG` / `Ala-Glu-Gly` into one connected L-peptide molblock via RDKit `MolFromSequence`; Structure ▸ Peptide Sequence inserts it through the template path), `structure_check.py` (the analysis engine: issues, checkers and their registry), `structure_clipboard.py` (reading a structure out of whatever happens to be on the clipboard), `stereochemistry.py` (what a geometry DID to a structure's stereochemistry), `conformer_providers.py`, `vsepr_geometry.py` (an idealised, unoptimised starting geometry for hypervalent molecules such as ClF3, XeF4 and SF6 that distance geometry cannot embed or shapes wrongly: the VSEPR template for the shape the graph and electron count give, placed with published bond lengths and angles each recorded with its source; it reports built, recognised-but-unsupported and not-applicable apart, so a recognised molecule with no measured geometry fails with a reason instead of falling back to a wrong embedding; pure, no energy) and `vsepr_graft.py` (a hypervalent centre WITH organic or hydrogen ligands, such as a phosphorane with phenyl or methyl groups: the core is placed from `vsepr_geometry`'s measured table, each substituent is cut out as its own small molecule with a hydrogen cap in the centre's place, embedded by the ordinary route and put back on its ligand at the angle with the fewest clashes, so no force field has to price the five-bond centre; a molecule with no row for its core, or one RDKit cannot read, is left to the ordinary path as before; no energy) and `projection_geometry.py` (shape from the van der Waals surface: volume, area, extent), with the layers under it: `disc_union.py` (the EXACT area of a union of discs, which is what a molecule's shadow is -- exact because a minimum found over orientations needs an area that is smooth in the direction, and a grid's error is not), `projection_search.py` (the smallest and largest shadow over every orientation, the circle round it and the molecule's size along it; the area at each orientation is exact and the extreme is searched, and it says how many orientations it looked at) and `sasa.py` (accessible surface area by Shrake-Rupley on a deterministic point set, 0.3% from a dense reference; it replaced `rdFreeSASA`, which was given zero radii by its own classifier and read half the true area -- see `surface_analysis.py`'s docstring) and `vdw_radii.py` (Bondi's own radii, extended by Mantina et al.: the one table behind the accessible surface, van der Waals volume, projections, Geometry and steric bulk; RDKit's table, which is Batsanov's and not Bondi's, is only the fallback for elements neither covers -- `VDW_RADII_ASSESSMENT.md`). `hbond_sites.py` (the hydrogen-bond site table: RDKit's donor and acceptor definitions written out as patterns, because RDKit exposes a count and no atoms, held to that count by a test over a corpus in two forms -- the acceptor pattern is RDKit's own with the aromatic nitrogen restricted to two connections, which the corpus forced -- and, at a pH, each role carried back to its drawing atom through `pka_providers.heavy_correspondence`), `torsions.py` (the torsion table: which bonds the Rotatable Bonds count counts, written out as a pattern because RDKit exposes no list, held to that count by a test over a corpus, and the dihedral about each) and `ionisable_sites.py` (acid or base from the charge of pkasolver's own proton-holding state, and the Henderson-Hasselbalch fraction ionised for one site; it reads the predictions `pKa` keeps and asks the sidecar for nothing more) sit with the calculators they serve, as does `geometry_options.py` (the Geometry calculator's options, declared once: energy unit, conformer policy, optimise-before, the limit, the radius scale -- stored as codes, never labels) and `geometry_preparation.py` (a relaxed COPY of a geometry, and the lowest-energy of several seeded candidates, built on the conformer provider's own optimiser and levels so nothing here can disagree with it). Also `rescoring.py` (a SECOND score for a pose already found, under Docking) and `orca_led.py` (ORCA's Local Energy Decomposition, parsed from what it actually prints) under Quantum. The `nmr_*` family named above is `nmr_database.py` (a local index of assigned experimental shifts keyed by HOSE code), `hose_codes.py`, `nmr_scaling.py`, `nmr_reference.py`, `nmr_hybrid.py` (combining predictions from different methods, per atom) and `nmr_correlation.py`. **Regulatory** — the `regulatory/` subpackage: `types.py` (the legal-source / machine-interpretation split), `predicates.py` (the rule language), `engine.py`, `loader.py`, `calculator.py`. It is a subpackage rather than flat modules because it is the only part of `chem` with its own data format, build step and on-disk rulesets. || `openchem.services` | `DescriptorService`, `ConformerService`, `MeasurementService`, `ImportService`, `ExportService`, `ProjectService`, `DockingService`, `QuantumChemistryService`, plus `ProgressHandle` for cancellable/progress-reporting long operations. All but `QuantumChemistryService` own `QThreadPool` execution and publish events — `QuantumChemistryService` is the one exception (see design decisions below). **Set-of-molecules services:** `BatchService` (runs chosen descriptors/calculators across a whole project as ONE pooled task, so "molecule 47 of 200" is reportable and one cancel flag stops it), `ScreeningService` (queues N ligands through `DockingService` one at a time rather than starting N Vina processes; it advances by *listening* for each job's terminal event, so no thread blocks), `SpatialOverlayService` (recomputes a result's geometry for the conformer a viewer is actually showing — one atomic job per cell, per-cell tokens, latest-wins bounded at one running plus one pending; it recomputes rather than transforming a stored annotation, so no display-alignment matrix can be applied backwards), and `TableExportService` (`BatchTable` -> CSV/Markdown; deliberately not folded into `ExportService`, which is constructed with a `ChemistryEngine` and dispatches by chemical format — there is no chemical format whose subject is a table), and `SynthesisPlanningService` (a planning request for ONE molecule: the regulatory gate runs first in its one `request_plan` method and a refusal or an inability to screen starts no process; the target and the planner setting are captured before the worker starts; one slot per molecule and one search at a time on a pool of its own; cancel and application quit kill the planner child; the finished `RouteSet` is stored per molecule for the session and read back bound to the structure it was made for), with the planner run as a child process in a separate Python (`chem/aizynth_planner.py`; `services/aizynth_setup.py` builds that sidecar, or Browse points at one already installed). |
| `openchem.services` | `DescriptorService`, `ConformerService`, `MeasurementService`, `ImportService`, `ExportService`, `ProjectService`, `DockingService`, `QuantumChemistryService`, plus `ProgressHandle` for cancellable/progress-reporting long operations. All but `QuantumChemistryService` own `QThreadPool` execution and publish events — `QuantumChemistryService` is the one exception (see design decisions below). **Set-of-molecules services:** `BatchService` (runs chosen descriptors/calculators across a whole project as ONE pooled task, so "molecule 47 of 200" is reportable and one cancel flag stops it), `ScreeningService` (queues N ligands through `DockingService` one at a time rather than starting N Vina processes; it advances by *listening* for each job's terminal event, so no thread blocks), `SpatialOverlayService` (recomputes a result's geometry for the conformer a viewer is actually showing — one atomic job per cell, per-cell tokens, latest-wins bounded at one running plus one pending; it recomputes rather than transforming a stored annotation, so no display-alignment matrix can be applied backwards), and `TableExportService` (`BatchTable` -> CSV/Markdown; deliberately not folded into `ExportService`, which is constructed with a `ChemistryEngine` and dispatches by chemical format — there is no chemical format whose subject is a table), and `SynthesisPlanningService` (a planning request for ONE molecule: the regulatory gate runs first in its one `request_plan` method and a refusal or an inability to screen starts no process; the target and the planner setting are captured before the worker starts; one slot per molecule and one search at a time on a pool of its own; cancel and application quit kill the planner child; the finished `RouteSet` is stored per molecule for the session and read back bound to the structure it was made for), with the planner run as a child process in a separate Python (`chem/aizynth_planner.py`; `services/aizynth_setup.py` builds that sidecar, or Browse points at one already installed). |
| `openchem.commands` | `QUndoCommand` subclasses wrapping service calls, giving undo/redo for structure edits, conformer generation, docking results, quantum-chemistry conformers, and project operations from day one. |
| `openchem.plugins` | `interfaces.py` (`Plugin`, `DescriptorProvider`, `ConformerProvider`, `DockingProvider`, `QuantumEngineProvider`, `FactProvider`, `PanelProvider`, `MenuProvider`, `Importer`, `Exporter`), `manifest.py` (`PluginManifest` + dependency topological sort), `context.py` (`PluginContext`, including the `context.secrets` namespace backed by the OS keychain via `keyring`, and `context.molecules`/`context.docking`/`context.quantum_chemistry`), `ui_registry.py` (`UIRegistry` protocol), `manager.py` (`PluginManager` — discovery, transactional load/unload/reload, hot-reload watcher). See `PLUGIN_SDK.md`. |
| `openchem.app` | Composition: `MainWindow`, typed `Settings`, `SessionManager`, structured logging setup. `MainWindow` implements the `UIRegistry` protocol and constructs `PluginManager` at the end of `__init__`. `inspector_dump.py`, `nmr_dump.py`, `results_dump.py` and `registry_walk.py` are the read-only JSON dumps used by the drive `inspect_report`, `nmr_panes`, `results` and `inspect_walk` steps. |
| `openchem.ui` | Widgets and dock panels. `EditorBackend`/`KetcherEditorBackend` (2D, `resources/ketcher/dist/`), `ViewerBackend`/`Mol3DViewerBackend` (3D small molecules, `resources/viewer3d/`, 3Dmol.js), and `ViewerBackend`/`MolStarViewerBackend` (macromolecules/crystallography, `resources/molstar/`, Mol*) are interface + implementation pairs — new content types get a sibling implementation, or a new optional capability method on the shared `ViewerBackend` base, without touching chemistry, services, or commands. `panels/docking_panel.py` and `panels/quantum_chemistry_panel.py` are core (not plugin) panels, same tier as `PropertyPanel`. Four widgets **compute nothing and are handed already-decided data**, which is what keeps `ui/` free of the chemistry layer: `widgets/atom_diagram.py` (shell rings with a p/n nucleus, and orbital boxes with spin arrows, drawn from `chem/electron_shells.py`'s triples) and `widgets/zoomable_svg_view.py` (an SVG at its own size in a scroll area, shared by the Lewis dialog and the decay chart -- extracted rather than copied, with the dialog keeping its whole surface as delegations so the extraction is behaviour-neutral by construction) and `widgets/substance_card.py` (the Properties panel's identity header, whose shape follows what the structure IS — a salt shows its formula unit and its ions, a complex its metal and two named counts) and `widgets/stick_chart_widget.py` (a declared `ChartAnnotation`, drawn and never edited: it refuses a malformed annotation rather than repairing one, and renormalises, reorders and relabels nothing — the axis mechanics live in `widgets/plot_axis.py`, extracted for it rather than generalised out of the NMR and IR spectrum widgets, which know three chemistries between them and are deliberately left alone). `widgets/results_view.py` is the results reader, and it is a WIDGET rather than a window so that one class serves both formats it appears in: a dock in the `analysis` group that follows the selection, and the pop-out window `PopOutHost` MOVES it into. It replaced a per-molecule dialog, which could not follow a selection because a dialog is opened, read and closed; every "Details..." button reaches this one surface, focused by `report_id`, rather than a second implementation of it. **The help-contract layer lives here too and knows no chemistry**: `widgets/help_tooltip.py` is the metadata (a `HelpTooltip` is constructible with no `QApplication`, which is what makes it unit-testable), `widgets/tooltip_inventory.py` is the ONE definition of which controls owe the user an explanation, and `app/menu_help.py` carries the menu bar's contracts so `main_window.py` keeps only the job of building menus. `tests/test_tooltip_coverage.py` and `tools/list_tooltips.py` both consume `iter_documentable_controls` and neither walks the tree itself — two implementations of "all interactive controls" would drift, which this repository has paid for four times. |
| `openchem.cli` | **The headless command line** (`openchem-cli`, or `python -m openchem.cli`): the registry's calculators asked from a script or an agent, with **no window, no event loop and no Qt**. `calculation.py` is the Qt-free caller of `services/calculation_run.py` -- the same resolve, compute, stamp steps the application's `_CalculationTask` runs -- mapping a `CalculationRefusal` to an `Outcome`, minus the events and the thread pool; `serialise.py` writes any result as plain data generically, so no field is dropped by a per-type writer; `commands.py` is the command table, the parser and `main`. Four commands, all `pure_read`: `commands --json` (the manifest, flags read from the parser), `calculators` (every registered calculator with its parameters, stage and whether this tool can run it), `calculate --smiles S --calculator ID [--param NAME=VALUE]... [--conformer]` and `profile --smiles S [--category C] [--results] [--conformer]` (both also take `--interpreter NAME=PATH`) (every runnable calculator on one structure with its defaults, as a status table; the calculators this tool will not run are listed apart with the reason, and the exit code is 0 because the profile ran, whatever its rows say). **Status is `status_of`'s word, never "it did not raise":** with no sidecar configured `admet_ml` returns an `AlertResult` and `pka` a `ReportResult`, both saying "not configured", and `needs_input` exits 2, `needs_setup` exits 3, a limit or fault exits 1. The command line does not read or write the settings store (`QSettings` is the Windows registry), so the sidecar calculators run unconfigured and say so. See "The command line" below. |
| `openchem.vendor` | Third-party code owned in-tree rather than depended on. Two entries: `iupac_namer`, a deterministic IUPAC nomenclature engine (structure -> name), reached only through `chem/naming_providers.py`; and `chembl_structure_pipeline`, ChEMBL's GetParent rule and its salt and solvent lists, verbatim, reached only through `chem/components.py`. Nothing else imports either. See below and `vendor/VENDORING.md`. |
| `plugins/ai_assistant` | Bundled first-party plugin (loads by default, unlike `examples/`). `providers.py` (`AIProvider` ABC, `AnthropicProvider`, `OpenAICompatibleProvider` covering OpenAI + local Ollama, `ClaudeCLIProvider` driving a locally-logged-in `claude` CLI headless for claude.ai subscription users with no separate API key), `context_builder.py` (`MoleculeContextCache` — accumulates molecule identity/descriptors purely from subscribed events, same pattern as `PropertyPanel`), `panel.py` (chat UI), `plugin.py` (registers the panel + two menu-driven canned prompts). Kept out of core `openchem` so the `anthropic`/`openai` SDKs stay optional (`pyproject.toml`'s `ai` extra) — `ClaudeCLIProvider` needs neither, just `claude` on PATH. |
| `plugins/database_search` | Bundled plugin: `DatabaseSearchProvider` ABC (`PubChemProvider`, `ChEMBLProvider`), search results import as a new molecule via `context.molecules.add(...)`. `requests` stays optional (`network` extra). |
| `plugins/synthesis_planner` | Bundled plugin (the fourth): the synthesis panel (`panel.py`), the words it shows (`route_text.py`, pure, tested without Qt) and a Plan Synthesis menu entry. It reaches the planner only through `context.synthesis` (read the selected molecule and a plan, ask what the planner's configuration offers, draw a step) and `context.synthesis_requests` (start, cancel, choose the policy, stock or filter), two objects over one window-side host (`app/synthesis_host.py`) so a tool can be handed the reading one alone; every start goes through `SynthesisPlanningService.request_plan`, where the regulatory gate runs first. The planner's configuration is read on a worker when the panel is shown, never on the GUI thread. See `docs/SYNTHESIS_HELPER_DESIGN.md`. |
| `plugins/reaction_prediction` | Bundled plugin: `ReactionPredictor` ABC (`RDKitTemplateProvider` — deterministic, zero-config; `RemoteReactionAPIProvider` — optional, configured via `context.settings`/`context.secrets`). |

All three bundled plugins share the same `QRunnable`+`Signal` off-GUI-thread pattern for network/provider calls, extracted into `openchem.plugins.async_task.run_async` after the third one made the duplication obvious — see `PLUGIN_SDK.md`.

`tools/ketcher-host/` is a small separate Node/Vite project (not part of the
Python package) that builds the static Ketcher bundle vendored into
`src/openchem/resources/ketcher/dist/`. Rebuild it with
`npm install && npm run build` in that directory after bumping the
`ketcher-react`/`ketcher-standalone` versions in its `package.json`. See the
comments in `tools/ketcher-host/vite.config.js` for why the config looks the
way it does — bundling Ketcher under Vite requires specific
`commonjsOptions`/`define` workarounds (raw `require`/`global` references
inside `ketcher-core`'s bundled Raphael.js — see
[epam/ketcher#5565](https://github.com/epam/ketcher/issues/5565)) and
minification must stay off (it reintroduces a temporal-dead-zone bug from
`ketcher-core`'s circular imports once variable names are mangled).

`src/openchem/resources/viewer3d/` (the 3D viewer) has no equivalent build
step — `3Dmol-min.js` is vendored directly as a single dependency-free
browser file (from the `3dmol` npm package's `build/` output, BSD-3-Clause),
paired with a small hand-written static `viewer.html`. No Node/npm involved
at all for this one.

`src/openchem/resources/molstar/` (the macromolecule viewer) follows the
same no-build-step pattern as `viewer3d/`, not Ketcher's: `molstar.js`/
`.css` are the `molstar` npm package's own prebuilt `build/viewer/` output
(MIT-licensed, `LICENSE` included), paired with a custom `viewer.html`
adapted from Mol*'s own `build/viewer/embedded.html` example (its default
`index.html` is a full demo UI, not what's wanted here).

### `src/openchem/vendor/` — the IUPAC nomenclature engine

The one vendored **Python** library, and unlike the browser assets above it
is not a build artifact of somebody else's release: it is a 63,000-line
structure-to-name engine (`iupac_namer`, MIT) implementing the 2013 IUPAC
Blue Book, plus ~36,000 lines of nomenclature tables in `vendor/data/`.

It is vendored rather than depended on because **upstream is abandoned** —
created and last pushed the same day, three commits, one author, never
published to PyPI. With no upstream to track, depending on it and owning it
are the same act. `vendor/VENDORING.md` records the pinned commit, the
licence, and the single mechanical change made (302 imports re-homed).

Two traps for anyone editing it:

- `vendor/data/` is a **sibling** of `vendor/iupac_namer/`, not inside it,
  because data files are resolved from several different module depths.
  Moving it into the package requires patching every resolver and breaks on
  the second one.
- Its ~3,200 own tests live in `tests/vendor/` and are **excluded from the
  default run** (`norecursedirs`) — they take ~10 minutes. Run them after any
  change under `vendor/`, with Java on PATH. See `CLAUDE.md`.

`spikes/` holds **throwaway learning kept for its findings**, not shipped
code — nothing under `src/` imports it and pytest collects nothing there.
A spike goes in when the cost of re-deriving what it measured would exceed
the cost of keeping it. Currently one entry, `spikes/crystallography/`:
the probe that established what the vendored 3Dmol will and will not do
with a CIF, its `FINDINGS.md`, and `render_reproducibility.ps1`.

**Run `render_reproducibility.ps1` after any change to `viewer.html`'s
draw paths.** It launches the app N times, performs the same import, and
counts the drawn pixels. That matters because the viewer failed to render
about 2 launches in 5 for an unrelated scheduling reason, so a single
screenshot could not tell a fix from luck — and several conclusions
reached that way were wrong.

`benchmarks/naming/` is the arbiter for naming quality: 187 molecules scored
by OPSIN round-trip rather than string equality. It has twice overturned a
conclusion reached without it, and it is what justified adopting this engine
over a 1.1 GB ML alternative that scored 26 points lower.

## The structure-file pipeline, and the invariant that runs through it

A macromolecule takes a longer path than any other data in this app, and
the same class of bug has been found on it five times. Recorded as a
pipeline because the individual steps each look correct alone — the bugs
all lived in the seams.

```
file on disk / RCSB
   |  structure_io.read_structure_file   — sniffs CONTENT, gunzips
   |  binarycif.to_mmcif                 — BinaryCIF decoded HERE, at the boundary
   v
MacromoleculeModel.structure_text  (always TEXT: "pdb" or "mmcif")
   |
   +-- structure_summary.summarize_structure   chains, sequences, ligands, waters
   +-- structure_assembly.parse_assembly       what the depositor says is biological
   +-- binding_site.box_from_ligand            a search box from a bound ligand
   |
   v  receptor_prep_options  { ph, strip_waters, strip_cofactors, keep_chains }
   |
   +-- docking_providers._convert_receptor_to_pdbqt  -> what VINA sees
   +-- pose_analysis.receptor_atoms_from_structure   -> what the ANALYSIS sees
```

**THE INVARIANT: those last two must describe the same receptor.** They
are separate code paths over separate libraries, and every time they have
drifted the result was not a crash but a confident wrong answer:

- Waters/cofactors stripped for docking but not for analysis — 195
  reported clashes against atoms deleted before Vina ran.
- Altlocs filtered for PDB only — an mmCIF receptor docked with doubled
  atoms.
- Residues keyed without a chain — a homotetramer's subunits merged, 34
  rings instead of 121.
- Open Babel's unit-cell expansion — 6WGT reached Vina as 73,707 atoms
  for an 8,100-atom deposit, eight overlapping copies.
- A search box left pointing where no receptor remained.

The structural answer is that **every filter is one shared predicate,
consulted by both paths**, and that the options controlling them travel
in one dict the service hands to both: `is_stripped_residue`,
`filter_altlocs`, `is_symmetry_generated`, `is_excluded_chain`. A new
filter belongs there too, not in one path. `_require_receptor_in_box`
then reads the PREPARED pdbqt rather than the source, so the last check
before Vina is against the exact atoms Vina gets.

BinaryCIF is decoded at the boundary rather than carried inward for the
same reason: Open Babel reads neither `bcif` nor `mmtf` (measured), so a
binary-carrying model would have been viewable and un-dockable.

## Vendored library maintenance

Confirm this against the actual installed package version before
finalizing, rather than assuming an API from memory or documentation —
`chem/vina_engine.py`'s `PythonVinaEngine` and `resources/molstar/viewer.html`
were both written after reading (respectively) the real cached `vina`
package source and a real Mol* spike, specifically because guessing from
memory would have been wrong in small but real ways (e.g. Mol*'s click
`BehaviorSubject` emits an initial value synchronously to a new subscriber,
which reads as a false "click" unless the handler defensively checks for
it).

## Design decisions worth remembering

- **A report is an assembly, never a calculation.** `AtomReport`,
  `BondReport` and `MoleculeReport` (in `domain/report.py`, built by
  `chem/atom_report.py`, `chem/bond_report.py`, `chem/molecule_report.py`)
  answer "tell me everything already known about this subject" by gathering
  results other things computed. **Nothing in a collector starts work** --
  opening the inspector, clicking an atom and switching molecules are all
  free, and a property that has not been run is ABSENT rather than zero. An
  inspector that launched ORCA on a click would be a calculator launcher,
  and people stop trusting those.
- **The report vocabulary says nothing about atoms, and that was the point.**
  `Fact`, `FactCategory` and `FactLink` describe a FINDING. `AtomReport` was
  written that way on the bet that bonds and molecules would want the same
  shape; when they arrived the types moved to `domain/report.py` UNCHANGED
  and only the identity fields differed. Facts group by CATEGORY (Electronic,
  Topology) rather than by producing module, because grouping by producer
  puts four consecutive "Lewis" headings on screen -- an implementation
  detail leaking into the UI.
- **A collector that raises is skipped, not fatal.** One analysis that
  dislikes an exotic structure, or one plugin `FactProvider`, costs its own
  facts and no others.
- **Reports are cached per `(molecule_uuid, structure_version, subject,
  index)`.** The version is `StructureCheckService.current_version()` -- the
  counter that already exists and already increments on every structure
  change -- so a report cannot outlive the structure it describes and there
  is one such mechanism rather than two. Keying on a version rather than a
  timestamp also leaves diffing two reports of one subject as a comparison
  rather than a new subsystem.
- **Descriptors are not cached on the molecule.** `DescriptorValue` records
  (id, name, units, category, provider, value, timestamp, cache_state) live
  in the descriptor service/providers, so a future plugin-provided descriptor
  is indistinguishable in shape from a built-in RDKit one.
- **Descriptor computation is async even though it's currently fast.**
  `DescriptorService` tracks each value through `Queued -> Running ->
  Completed|Failed` on a `QThreadPool`, so slow future providers (docking,
  ORCA, AI) don't need a different code path.
- **Projects never serialize an RDKit `Mol` object.** `MoleculeModel` stores
  a molblock plus canonical SMILES/InChI/InChIKey and metadata; RDKit
  reconstructs the `Mol` on demand via `ChemistryEngine`.
- **Open Babel is a fallback, not a foundation.** `chem/io_backends.py` tries
  the RDKit importer/exporter first for every format and only instantiates
  (and imports) `openbabel` when RDKit lacks support for that format.
- **Naming reports every source separately, never one merged answer.**
  A PubChem record is a curated fact; a generated name is a derivation. They
  differ in authority and collapsing them into one string would erase that,
  so `compute_iupac_name` returns each labelled with `source` and `kind`
  (`exact` / `derived` / `parsed`).
- **A generated name is withheld unless it round-trips.** `derived_name_for_
  structure` feeds its own output back through OPSIN and requires the same
  structure out. A rule engine cannot be fluently wrong the way a language
  model can, but it can still be wrong, and a wrong systematic name looks
  exactly as authoritative as a right one. No parser available means the
  name is flagged unverified, not silently trusted. `MISMATCH` and
  `STEREO_CONTRADICTED` are withheld; `TAUTOMER` and `STEREO_OMITTED` are
  shown with a note. The MATCH compare is on implicit-H graphs: Ketcher
  stereo hydrogens used to look like a tautomer (`#611`).
- **Every outbound HTTP request goes through `openchem/net.py`.** It exists
  because Adoptium sits behind Cloudflare, which rejects Python's default
  `Python-urllib/3.x` User-Agent with a 403 whose body says only
  `error code: 1010` — the Java installer failed on exactly this and reported
  it as a download failure. Identifying the client is also what NCBI's usage
  policy asks of PubChem callers. It sits at the package root, like
  `paths.py`, because callers span layers: `chem/naming_providers.py` reaches
  PubChem and `chem/` must not import from `services/`. A test fails the
  build if any module opens a URL directly.
- **`ProjectModel` carries `project_version` / `application_version` /
  `schema_version`** from the start so a future format change is a migration
  in `ProjectService`, not a breaking change. `MoleculeModel.conformers` was
  added as a plain additive field (default `[]`) with no schema bump needed —
  old project files without a `"conformers"` key still load.
- **Conformer generation follows the same "service never mutates the model"
  rule as descriptors.** `ConformerService` publishes results as data
  (`ConformersReady`), and only `SetConformersCommand` (pushed by
  `MainWindow`, mirroring how `EditStructureCommand` is pushed from Ketcher's
  async result) actually writes to `MoleculeModel.conformers` — keeping that
  mutation on the GUI thread and undoable.
- **`PluginManager` depends on the `UIRegistry` protocol, never on
  `MainWindow` directly.** `plugins/ui_registry.py` is a `typing.Protocol`;
  `MainWindow` satisfies it structurally (matching method names/signatures)
  without inheriting from it at runtime — avoids the QObject/ABCMeta
  metaclass conflict documented in `ui/editor_backend.py`, and means a
  headless mode or a second window later needs its own `UIRegistry`, not a
  `PluginManager` change.
- **Plugin metadata lives in `manifest.toml`, never on the `Plugin` object.**
  The loader reads `plugin_id`/`api_version`/`dependencies` without ever
  importing `plugin.py` — listing, dependency-ordering, and enabling/
  disabling plugins never executes arbitrary plugin code.
- **Every `PluginContext` registration is tracked for rollback.** The same
  tracked-unregister list that makes `PluginManager.unload()` correct also
  makes plugin activation transactional: if `Plugin.activate()` raises
  partway through, the loader replays that list immediately so a
  half-failed plugin never leaves partial registrations behind.
- **Multi-file plugins are supported via synthetic namespace packages.**
  `PluginManager._import_plugin_module` sets `module.__path__ = [plugin_dir]`
  and `module.__package__ = module_name` on the `ModuleType` it `exec()`s
  `plugin.py` into, so `from . import sibling` in a plugin resolves against
  its own directory through Python's normal path-based finder. `plugin.py`
  itself is still read and `exec()`d directly (see the docstring on that
  function for why — bytecode-cache staleness during hot reload), but
  sibling-module imports go through ordinary import machinery, which writes
  `__pycache__/*.pyc` — since the hot-reload watcher recurses into a
  plugin's whole directory tree, that write would otherwise look like a
  filesystem change and trigger a spurious self-reload a few hundred ms
  after every load. `sys.dont_write_bytecode = True` at the top of
  `manager.py` disables that caching outright (undesirable for plugins
  anyway, for the same staleness reason).
- **Plugin credentials live in `context.secrets`, never in `Settings`.**
  `_PluginSecrets` (in `context.py`) wraps `keyring.get_password`/
  `set_password`/`delete_password`, namespaced per-plugin via service name
  `f"openchem-plugin-{plugin_id}"` so one plugin can never read another's
  stored key. Not tracked in the rollback list — like `context.settings`, a
  stored credential is meant to survive reload/unload.
- **`MoleculeSnapshotUpdated` gives plugins molecule identity without
  exposing `SessionManager`/`ProjectModel`.** `MoleculeSelected`/
  `MoleculeChanged` only carry a `molecule_uuid`; this additive event
  (`events/events.py`) carries display name, canonical SMILES/InChI/InChIKey,
  and conformer summary data, published by `MainWindow` from the same
  handlers that already resolve the real `MoleculeModel`. Any plugin needing
  molecule identity (not just `ai_assistant`) subscribes to this instead of
  requesting deeper access.
- **`UIRegistry.add_menu_action`'s `callback` contract is genuinely
  zero-argument, enforced at the `MainWindow` boundary.** `QAction.triggered`
  emits `triggered(checked: bool)`; connecting it directly to a callback
  would silently pass that bool as the callback's first positional argument
  — including clobbering a lambda default like
  `lambda aid=action_id: ...` (Python allows overriding a default via a
  positional argument, so the emitted bool overwrites `aid` instead of being
  rejected). `MainWindow.add_menu_action` connects through
  `lambda checked=False: callback()` so every `UIRegistry` caller genuinely
  only ever needs to handle the zero-argument case the protocol promises.
- **`context.molecules.add(molecule)`** lets a plugin add a molecule to the
  project through the same undoable path `MainWindow._new_molecule()` uses
  — added when `database_search` needed to turn a search result into a real
  project molecule and discovered `PluginContext` had no such path at all.
- **A fire-and-forget async call must keep its own strong reference to
  the in-flight task.** `openchem.plugins.async_task.run_async` (used by
  all three bundled plugins) keeps a module-level `set` of in-flight
  `PluginAsyncTask`s until each one's `finished`/`failed` signal fires —
  confirmed directly that without this, `QThreadPool.start()`'s C++-side
  ownership does not reliably protect a `QRunnable`'s Python wrapper (and
  its child `QObject` signals) from CPython's own refcounting when no
  caller holds the returned task, which every fire-and-forget button
  handler here does.
- **`Provenance`** (`domain/common.py`) — a shared `created_by`/`method`/
  `parameters`/`timestamp` shape — was used on new Phase 6 models
  (`DockingResultModel`) first, then retrofitted onto `ConformerModel`/
  `DescriptorValue` in Phase 9.5 as an additive optional field (`None` for
  anything round-tripped from before it existed) — their own pre-existing
  `.method`/`.timestamp`/`.provider` fields were left as they are, not
  replaced. `MacromoleculeModel` stayed out of scope: it's imported user
  data, not a provider-computed result.
- **`MacromoleculeModel` is deliberately not RDKit-Mol-backed.** Full
  proteins don't fit V2000 molblock assumptions well and aren't edited or
  conformer-generated the way small molecules are — it stores raw
  `structure_text`/`source_format` (matching Mol*'s own `"pdb"`/`"mmcif"`
  vocabulary directly, no translation layer) instead.
- **`DockingProvider` (which algorithm) is a different axis from
  `VinaEngine` (how Vina itself runs).** The `vina` PyPI package has no
  prebuilt Windows wheel (confirmed directly — building it needs Boost +
  MSVC); rather than block on that, `chem/vina_engine.py` adds
  `PythonVinaEngine` and `ExecutableVinaEngine` behind one interface,
  auto-selected by `select_vina_engine()` (Python binding preferred, then a
  configured/found executable, else a clear "no backend" error) — this also
  sets up cleanly for smina/gnina/QuickVina later, a real anticipated need,
  not speculative generality. The executable path (`docking/vina_executable_path`,
  set via the docking panel's "Configure Vina..." dialog) is resolved fresh
  on every `dock()` call, not cached at construction time — same reasoning
  as `QuantumChemistryService`'s executable-path resolution, so a path
  configured mid-session takes effect without restarting the app.
  `VinaDockingProvider` itself never imports `Settings` directly (`chem/`
  stays decoupled from `app/`) — it takes a plain `Callable[[], str]`
  resolver, and `DockingService` (which is allowed to depend on `Settings`)
  supplies a closure over the real settings object.
- **`QuantumEngineProvider` has three pure methods
  (`build_input`/`command_args`/`parse_output`), not one blocking `run()`.**
  `QuantumChemistryService` owns the actual `QProcess` lifecycle entirely;
  the provider never touches a subprocess, keeping input-building and
  output-parsing trivially unit-testable without any process involved.
- **`QuantumChemistryService` runs `QProcess` on the GUI thread — the one
  deliberate exception to "async services use `QRunnable`/`QThreadPool`."**
  `QProcess` is only safely usable from the thread that constructs it, and
  ORCA jobs need real, immediate cancellation (`kill()` from a live Cancel
  button, not "the next time a worker thread checks in") plus live-streamed
  stdout — both fit `QProcess`/GUI-thread naturally, unlike a blocking
  worker-thread subprocess call. Confirmed directly that killing a running
  `QProcess` also fires `errorOccurred` (not just `finished`) — both
  handlers pop the same job from the same dict, so both must check the
  `cancelled` flag or a real cancellation gets misreported as a generic
  crash.
- **ORCA scratch directories are never derived from the project path.**
  This project's own working directory contains a space
  (`...\OpenChem Studio\`), which ORCA's documentation warns against —
  every job's scratch directory is created under
  `paths.space_free_cache_root()` instead, and cleanup is called from a
  `try`/`finally` covering success, cancellation, crash, and
  parse-failure alike.

  **Two things this used to say more strongly than it could.** It named
  `platformdirs.user_cache_dir(...)`, which is only where that root lands
  when nothing is configured — it follows the CONFIGURABLE data root, and
  relocates to the drive anchor when that contains a space, which is the
  whole reason `space_free_cache_root()` exists. And it said cleanup was
  "guaranteed" by the `finally`: the `finally` guarantees the CALL, never
  the removal. The call was `shutil.rmtree(..., ignore_errors=True)`,
  which cannot raise and therefore could fail silently — on Windows it
  reliably did, because the directory is the killed process's working
  directory and the OS holds it for about ten milliseconds after
  `kill()`. `_cleanup_scratch` retries, and its last attempt drops the
  flag so a genuine failure is logged rather than swallowed.
- **`AddConformerCommand` exists because `SetConformersCommand` replaces
  the whole list.** ORCA (6.5) needs to add one optimized-geometry
  conformer without wiping out whatever RDKit-generated conformers already
  exist — `SetConformersCommand`'s wholesale-replace semantics would do
  exactly that if reused as-is. It is now the fallback: a landing whose
  source conformer cannot be found (a Boltzmann run's lowest conformer, or
  conformers regenerated while the job ran) is appended and shown.
- **An ORCA optimization lands through `ReplaceConformerCommand`, in the slot
  of the conformer it started from.** The window finds the source by its
  `GEOMETRY` fingerprint (`find_source_conformer`), so 7 of 20 stays 7 of 20,
  and `ConformersChanged.show_conformer_id` makes the 3D viewer land on it.
  The command records whether redo replaced or appended, because undo must
  reverse what was done. Regenerating conformers keeps the quantum-optimized
  ones unless Settings > Conformers says otherwise
  (`with_kept_quantum_optimized`).
- **The Quantum Chemistry panel's Conformer box is the one place a single job's conformer is held**, and the 3D
  viewer's "ORCA optimize" button and Tools > ORCA Geometry Optimization... only POINT it there
  (`QuantumChemistryPanel.prepare_optimization`, reached through `MainWindow._on_orca_optimize_requested`) and start
  nothing. A Run on a chosen conformer goes through `resolve_conformer_input`, so it is validated and fingerprinted
  like the canonical one, and the landing machinery below needs no change: the source is found by that fingerprint.
  **The box applies to every single calculation**, and a result computed on a conformer that is not the canonical one
  is filed under THAT conformer's fingerprint: `ResultStoreService.replay` publishes only results whose input is still
  the canonical conformer, so such a result is live in Properties until the molecule is selected again and stays in the
  panel's run history (`_chosen_conformer_note` says so when it lands). Replaying results by the conformer they were
  computed on is not designed.
  The ORCA badges (`quantum_optimized_note`) are read off the conformers on demand, never stored.
- **Generating conformers can start that optimization** (`ConformersReady.optimize_lowest`, carried by
  `ConformerService.request_conformers(optimize_lowest=)` from the Generate Conformers window's checkbox, so the
  answer travels with the set it belongs to). `MainWindow._optimize_lowest_generated` picks the lowest FORCE-FIELD
  energy of the JUST GENERATED set, never `canonical_conformer`, which prefers an ORCA geometry kept from before, and
  calls `QuantumChemistryPanel.start_optimization`: `prepare_optimization` plus the panel's own Run handler, so the
  checks, the structure identity and the slot are a pressed Run's. What stops it comes back as text for the status
  bar, and the conformers are installed either way. The window learns what its checkbox can promise from
  `MainWindow._orca_generation_offer` through `MoleculeViewer3DWidget.set_orca_offer_provider` (a lookup each time the
  window opens, never a copy taken at start-up), and the dialog gets it as an `OrcaGenerationOffer`.
- **A quantum job that finishes after its molecule's structure was edited
  installs nothing and shows nothing as current.** The panel stamps the
  molecule's canonical SMILES on the submission, the service carries it on
  `QuantumChemistryResultReady.structure_identity`, and the window compares it
  at landing with `chem.isotopes.same_structure` (fails closed; an isotope
  label and a moved atom are the same structure, the editor's own rule).
  It is deliberately NOT a subscription to `ConformersInvalidated`, which is
  only published when there are conformers to clear.
- **Quantum-chemistry descriptor results reuse the existing
  `DescriptorComputed` event, not a new display mechanism.** Descriptors
  were never cached on the molecule to begin with (see above) — ORCA's
  values are just another provider's `DescriptorValue`s, and `PropertyPanel`
  already displays whatever it's given.

### The presentation layer (Phases 0-4)

- **One renderer for every report.** `ui/widgets/fact_view.py` takes
  anything with `facts`/`by_category()`/`find()` and draws it: grouped
  sections, search, a depth filter, per-fact basis and evidence, a
  uniform Copy/Export/Compare/Open-in-window menu, and a detached window.
  It knows no chemistry. The Atom Inspector was its first consumer and
  kept only navigation; the Property panel opens reports in it through
  "Details...". Hyperlinks, copy formatting, units and filtering are one
  widget to change rather than eight panels.

- **Two ways to open something in its own window, and they are opposite.**
  `FactView.open_in_window` builds a SECOND `FactView` on the same
  report; `ui/widgets/pop_out_host.py` MOVES the existing widget into a
  window and back. Both are right. A report is cheap to re-render and two
  side by side is the use case, so copying is correct there. A 3D view is
  stateful -- the camera angle the user has just set is the whole reason
  they want it bigger -- so copying would hand them a default camera and
  a second QtWebEngine process set, and moving is correct there.

  The distinction is easy to lose, and losing it is silent: an agent
  meeting `open_in_window()` will assume the `FactView` pattern. So the
  rule is that for a stateful visualisation, the documentation and the
  help contract must SAY which one it is -- `workspace.pop_out_view`'s
  text is explicit that the view moves -- and it must never be inferred
  from the button label. Re-parenting a `QWebEngineView` was measured
  before any of it was built; `pop_out_host.py`'s docstring carries the
  table.

- **`ReportResult` replaced `AlertResult` for reports, not for alerts.**
  `AlertResult.matched` is a `list[str]` and had become the generic line
  carrier: 25 `alert_id`s, only four of them real catalogs, so four
  fifths of the app's output rendered as warnings. A `Fact` carries
  units, basis, evidence, limitations, which atoms it is about and how
  specialist it is -- all of which was already computed and flattened
  away. `AlertResult` stays for PAINS/BRENK and for the plugin API;
  `chem/report_adapter.py` converts one to facts permanently, not as a
  shim.

- **The batch table shows what flattening cost.** `_reduce_alert` has to
  PARSE `"Randic index: 9.52"` back apart, and refused 25 of 98 lines
  when measured. `_reduce_report` has nothing to recover. Column ids are
  byte-identical across the change, so saved tables and exports survive.

- **Colour means one thing.** Red is failed, dangerous or invalid;
  amber is "look at this"; green is a verdict only a catalog may give;
  everything else is neutral. Each carries a glyph as well, so the
  meaning survives colour-blindness and a plain-text paste -- and the
  glyphs are stripped at every exit, because non-ASCII in a Windows
  cp1252 stream raises.

- **Navigation is a rail, not a tab bar.** Twelve tabified panels give Qt
  one `QTabBar` needing 1992 px in about 920, so every label elided.
  `tabifyDockWidget` is what creates that bar, so the panels are no
  longer tabified: one right-hand dock is visible at a time and
  `ui/widgets/panel_rail.py` chooses which. `_LAYOUT_VERSION` in
  `app/main_window.py` discards a saved layout from before the change,
  because `restoreState` restores tabification.
  The rail has three labelled groups -- Analyze, Compute, Compare and
  Extend -- stacked above the panel list (so the labels cost no width), and
  `BUILTIN_PANELS` is the one table that files every built-in panel and
  sets its place; plugins are listed after them, A to Z, whatever order they
  loaded in. A test compares that table with the docks the window builds.
  Every dock has the same title bar (`ui/widgets/dock_title_bar.py`) with a
  layout menu (move, expand, show alongside, lock, float, return to default
  side) and room for a panel's own buttons; the measurements behind Expand and
  the reasons for the rest are `docs/DOCK_LAYOUT_DESIGN.md`.

- **Goals are task groups, and a goal run is a value.** `src/openchem/domain/calculator_goals.py` holds
  the curated sets (a goal's id is its task group's id, so a heading's "Run recommended"
  and the wizard's goal of that name are one set) and `GoalRun`, the immutable run made
  when Run is pressed. `validate_goals` checks every recommendation against the registry
  (exists, runs from Properties, visible by default, has no input only the person has,
  overrides inside the declared range). `PropertyPanel.run_goal` is the one door: it reads
  "this molecule" when it runs, builds the shared `ExecutionPlan`, and hands it to
  `_start_single_run` or `_start_project_run`, the same two routes "Run selected" uses; it
  changes no tick, preset or scope. `src/openchem/ui/dialogs/goal_wizard_dialog.py` is only the asking:
  `MainWindow.show_goal_wizard` keeps one instance, and the window passes the run back to
  Properties and returns the outcome to the wizard.

- **A workflow is ONE widget with two homes: its own tab, or a Properties section.**
  `PropertyPanel.add_workflow()` puts a collapsed section under a "Workflows"
  heading above the calculators, found by Find on its keywords. It is a different
  kind of section from a calculator category: no tick box, not part of "Run
  selected", its own inputs and Run. Its body (`ui/widgets/workflow_body.py`) holds
  the workflow's widget while it is HERE and says where it went while it is in its
  tab; the window owns the rail and does the moving (`MainWindow._move_workflow`),
  taking the widget out of one container before putting it into the other, so it is
  the same object with everything it holds. The home is a setting
  (`workflows/<id>/home`); a rail click on a workflow that lives in Properties goes to
  its section (`_reveal_if_in_properties`). Docking and 3D Alignment are the two so
  far; Quantum Chemistry is not one and is expected to stay in its tab. The docking
  search box follows the home (`_active_docking_panel`). Inside a workflow, a group is
  a `CollapsibleSection` with a one-line summary shown while it is closed.
  **A workflow in the Properties list is hosted in a `HeightStatingHost`**, which
  states the child's real height at its real width and answers `hasHeightForWidth`
  with False: without it the list squeezed the section to half the height it asked for.

- **The command palette reads, never registers.** `Ctrl+Shift+P` builds
  its list from the rail's panels, `CalculatorRegistry` and the live
  `QMenuBar` -- 113 commands with nothing registering itself, so a new
  calculator or menu item is present because it exists. `score()` in
  `ui/dialogs/command_palette.py` is a pure function so the ranking is
  testable without a dialog.

- **Comparison is a destination and a lens.** `chem/comparison.py`'s
  `compare_values`/`differing_rows` put molecules in columns and
  properties in rows, from values other panels have already published;
  `ui/panels/comparison_panel.py` is the surface and "Compare with..." on
  any report is the way in. The panel never computes -- a blank cell means
  that calculator has not run. Absence counts as a difference, rows keep
  producer order, and "everything agrees" is reported as a result rather
  than an empty table.

- **Empty states are derived, never registered.** Every surface answers
  "what do you show when you have nothing", and the guard asks the panel
  rather than reading a list beside it -- so a tab that shows nothing
  fails whichever mechanism it was meant to use.

### Perception interprets, QuickFix suggests, only the user changes the structure

Three layers, kept distinct in the code and on screen:

    Structure as drawn        the user's graph, never silently altered
            |
    Perceived chemistry       what it represents, with the evidence
            |
    Suggested representation  an OFFER, applied only on request

"This molecule contains a dative bond" and "the user's graph contains a
dative bond" are different statements, and conflating them is how a
program starts rewriting people's structures. `chem/substance.py`
perceives; `chem/quick_fixes.py` offers; nothing between them writes.

The Amavadin case is the worked example. Its vanadium is held by nitrogen
and oxygen donors, which drawn with plain single bonds over-counts the
metal's valence. The coordination is *reported* from the structure as
drawn, and the dative reading is offered as `metal_bonds_to_dative`
through the existing `QuickFix` mechanism — opt-in and undoable, with no
new machinery.

### Four relationships, deliberately not one

    Bond          an actual graph edge: covalent, dative, aromatic
    Association   component <-> component, e.g. Na+ <-> Cl-. NO edge
    Coordination  a PERCEIVED metal-ligand relationship, which may or may
                  not be represented by explicit graph edges
    Hapticity     one ligand bound through a SET of atoms (eta-5)

`[Na+].[Cl-]` has no RDKit bond and **must never grow a fake one**.

**An `Association` carries no number, and must not acquire one.** It is
qualitative — "ionic, evidenced by opposite formal charges". A distance
between two ions is a *contact* measurement, needs a real 3D structure,
and belongs to whatever reports contacts. That discipline is what keeps
the model coherent if crystal structures are ever added, where the same
pair has many distances and no single bond at all.

### Classification is not naming

`chem/substance.py` says what KIND of thing a structure is; the vendored
namer says what it is called. They are read from independent sources and
the name never decides the classification, so a bizarre organometallic
nothing can name still gets its identity header:

    Classification: Organometallic     <- from perception
    Name:           (not named)        <- from the namer
    Formula:        C10H10Fe

which is worth far more than collapsing the card to "unknown" because one
of the two came up empty.

### A feature is detected once, and every view is a projection of it

Structural features (functional groups, named motifs, charged centres) are
five different things that used to be one: a chemical FEATURE, a
nomenclature principal characteristic group, a display LABEL, a COUNT, and
an oracle's CATEGORY. Vocabulary v2 keeps them apart (107 features since v3,
2026-09-20; `EXCLUDED_CLASSES` lists what was considered and refused, with why),
and fixes one route through them:

    structure (as drawn, pH-selected upstream)
      -> perception                     patterns + the naming engine's groups + ring systems
      -> canonical StructuralFeature set  every detection, suppressed ones included
      -> relation resolution            SUPPRESSES / CONTAINS / OVERLAPS, declared
      -> projections                    Functional Groups, Fragment Counts, Atom Inspector

`chem/feature_vocabulary.py` is the ontology, and it holds no SMARTS: each
feature's definition, cited to the IUPAC Gold Book by page, its atom roles,
its charge states and their labels, the relations between features, and how
each projection reads each relation (a lactam is SHOWN beside its amide in
Functional Groups but COUNTED only as a lactam). The naming engine's group
types are a second vocabulary; they reach this one only through
`ENGINE_GROUP_MAP`, which must name every engine type.

**The contract: no consumer runs its own SMARTS or RDKit query to detect a
feature** -- the Atom Inspector included. A view that re-detects is a second
definition, and two definitions of "amide" is how Fragment Counts came to
call an imine a tertiary amine while Functional Groups said nothing at all.

### A crystal is not a molecule, in either direction

`domain/crystal.py` does not inherit from `MoleculeModel` and
`MoleculeModel` does not inherit from it. The overlap is "both have a list
of atoms", and sharing on that basis buys one attribute and then obliges
every molecular calculator to decide what it means for an infinite
periodic structure. Most of them mean nothing for one.

A crystal has no molecular weight, no bonds and no logP; a molecule has no
lattice, no space group and no occupancy. `chem/crystal_report.py`
therefore names the calculators that do not apply — derived from the live
`CALCULATOR_DEFINITIONS`, so one added tomorrow is covered without anybody
remembering this file — rather than leaving a reader to wonder why the
Properties panel looks empty.

Two consequences worth knowing before extending it:

- **Fractional coordinates are the state; Cartesian is an output.** That is
  what symmetry operates on, what wraps, and what a CIF stores. Storing
  Cartesian would also silently pick a cell orientation; the convention is
  fixed and stated (a along x, b in the xy plane) because any other choice
  is equally valid crystallography and will not match anybody else.
- **Expansion wraps, and 3Dmol's does not.** Measured on halite, the
  viewer's own symmetry expansion left 3 of the 4 chlorides at or outside
  the cell — the right set of atoms, the wrong representatives. So Python
  expands and the viewer draws what it is given, which also means the
  picture and the density are computed from the same atoms.

### A vendored module is not an API

`chem/organometallic_adapter.py` is the only place that reaches into
`vendor/iupac_namer/perception/organometallic.py`, and it deliberately
touches private, underscore-prefixed functions of a file this project does
not own. One adapter is one place to repair when the vendored namer
changes; without it, `substance`, `oxidation_states` and `bond_report`
each grow their own coupling. Everything there fails soft — a namer that
cannot classify something must not take a calculator down with it.

The same move `chem/structure_annotation.py` already made for that
engine's ring and functional-group perception.

### Calculation results persist, and a partial restore is not a cache hit

Every result is retained for the session (`services/result_store_service.py`
over `domain/result_store.py`) and written into the `.ocsproj` as a
`calculation_results` block that `ProjectService` owns beside
`ProjectModel.to_dict()`. The document model itself is unchanged. Five
decisions carry the design:

- **Identity comes from the dispatcher.** No result type carries its
  calculator, parameters or input. `DescriptorService` publishes
  `ResultRecorded(StoredResult)` beside each result event, with an identity
  built only by `services/result_identity.make_identity`.
- **The key is the input fingerprint**, produced by
  `chem/calculation_input.resolve_calculation_input`, the same branches that
  pick the molecule. A geometry calculator's key includes the conformer id
  and molblock, and a fallback to the drawing gets the drawing's key. The
  checker's `structure_version` is a per-session counter and cannot key
  anything in a file; replayed reports are re-stamped with the current one,
  which the fingerprint match makes true.
- **Completeness is a manifest.** Each producer of the always-on set (every
  descriptor provider, plus `substance_analysis`) publishes
  `AutomaticPartFinished` with the ids it produced. A part replays only if
  every one of those results is held, for this fingerprint, from this build.
  Only missing parts rerun. One undecodable entry therefore reruns its part
  instead of leaving a gap that reads as complete.
- **The codec is versioned and allowlisted** (`domain/result_codec.py`): a
  `__type__`/`__version__` per dataclass, construction only from
  `openchem.domain` classes, never pickle. `unknown_type`,
  `unsupported_version` and `malformed` are counted separately.
- **Failures.** A raised part is retried next session and never written. A
  failed result inside a sound part is the producer's own answer ("Needs a
  3D conformer") and is written. Without that, every molecule without a
  conformer reran the whole set on each reopen.

The store belongs to one project and keeps the last eight revisions of each
calculation input per molecule (the "Revisions kept" setting), so an undo
replays rather than recomputes. The drawing and its conformers are counted
separately: each conformer search is a new GEOMETRY fingerprint, and one
shared list let a run of searches evict the results of a drawing still on
screen.
Save writes through `services/atomic_write.py`: a temporary file beside the
target, flushed, then renamed over it, so the file on disk is the old one or
the new one and never part of each.

`services/recovery_service.py` writes the same text Save writes to
`<data root>/recovery/`. A generation counter drops a write that was queued
before a Save. Recovery is off in `MainWindow` unless `main.py` enables it,
because the suite does not isolate the data root.

### What a per-atom index means, and what a unit is

Four decisions from one session (2026-09-13), recorded together because they
are the same idea: a value is only meaningful beside what it refers to, and a
view may choose how to read a result but never recompute or reinterpret it.

- **A protonated species is in the drawing's atom order.**
  `pka_providers.dominant_microspecies` renumbers Dimorphite's answer back
  onto the input's atoms by element and adjacency
  (`restore_heavy_atom_order`), preferring the correspondence whose changes are
  all proton events and refusing when equivalent sites genuinely differ. Every
  per-atom consumer (charges, Hückel density, Lewis sites) inherits it.
- **Structure-bound events carry their input's identity.**
  `PerAtomDataComputed` and `SpectrumComputed` have `input_fingerprint` and
  `calculation_input`, stamped by `descriptor_service` and restored on replay,
  and by `QuantumChemistryService` from each job's submission snapshot. The
  Atom Inspector compares them with `chem.calculation_input.input_fingerprint`
  and withholds anything stale or unverifiable, naming it. Three input kinds:
  DRAWING, GEOMETRY, and ENSEMBLE -- a conformer SET, which only a Boltzmann
  average uses and no calculator definition may declare. An unknown kind
  cannot be fingerprinted at all, so it can never compare equal to anything.
- **A unit is a declared rendering, not a parameter.** `ReportResult.renderings`,
  `Fact.rendering` and `LineChartAnnotation.renderings` let a producer state one
  quantity several ways; `rendering_state` decides whether a reader may offer the
  switch; `FactView` shows a filtered copy so rows, charts, Copy and export all
  follow it. `merge_reports` keeps each report's default rendering.
- **A chart readout is a sample.** `line_chart_widget.nearest_sampled_x` snaps to
  a declared point (ties to the lower x, clamped at the ends) and a click keeps
  it. LogD samples the chosen pH, so the kept reading there is the scalar.

Added 2026-09-15 by the charge-consumer work (round 3, Track 2):

- **A 3D per-atom value is placed when it is shown.** `chem/atom_identity.py`
  projects a conformer-keyed dataset onto drawn atoms at display time. See the
  settled Known TODO below for why display time, and for the policy order.
- **Three kinds of sameness,** named so code says which it means:
  - **byte equality:** `input_fingerprint` is exact stored text, and a
    projection trusts a recorded map only on it;
  - **structural equivalence:** a graph correspondence under a named policy
    (`atom_identity.graph_correspondences`);
  - **scientific equivalence:** method-specific, e.g. two charge requests
    whose effective structure and charges agree.
- **One producer of charges for consumers** (`chem/charge_evaluation.py`).
  - The dipole and the ESP comparison take a charge model by stable code.
  - Each model declares its own input requirement: Gasteiger DRAWING, EEM
    and QEq GEOMETRY.
  - A model's refusal comes back as that refusal; the module has no path to
    another model's charges.
  - **The result store does not partition by parameters** (measured):
    `parameters_key` is saved and read by nothing, so a later run under
    another model replaces the earlier one, as a pH or method change already
    did. What protects a reader is that every result names its model.

### Docking: the rail manages panels, the user places them

`_show_only_right_dock` gives the chosen right-hand panel the column by
hiding the others, and it skips three kinds of dock:

- a floating dock;
- a dock in a different area from the chosen one;
- a user-placed dock. `_on_dock_moved` marks one when `dockLocationChanged` or
  `topLevelChanged` fires outside the window's own `_arranging` guard and the
  dock has landed away from its starting area or beside a visible docked
  panel.

Placement is saved with the window state. `AllowNestedDocks | AllowTabbedDocks`
lets a drop land beside, under or on a panel. `reset_panel_layout` re-adds
every dock to the area `_add_dock` recorded for it. The area rule is not
redundant with placement: a layout saved before placement was tracked has
moved docks with no record, and only the area rule keeps them on screen.

With the "choosing a panel hides the others" setting off, the rail hides
nothing and each panel closes from its own title bar. The window's own
arranging (construction, Reset Panel Layout) runs under `_arranging` and still
shows one panel.

### Preferences: one contract, read where they act

`app/settings.py` declares each preference once, as a `Preference` (key, type,
default, bounds) in `PREFERENCES`. The Settings window
(`ui/dialogs/settings_dialog.py`) and every consumer read it through
`Settings.preference`. That call parses the stored value, because an INI
backend returns strings, and falls back to the default, with a log line,
when a value is absent or damaged. Every default is the behaviour that
shipped before the setting existed.

| Key | Type, default | Read by, and when |
|---|---|---|
| `ui/rail_hides_panels` | bool, on | `MainWindow._show_only_right_dock`, on every choice |
| `recovery/enabled` | bool, on | `MainWindow._schedule_recovery` and `_write_recovery`, so turning it off also stops a queued write |
| `recovery/delay_seconds` | int 1–600, 5 | `MainWindow._schedule_recovery`, from the next change |
| `results/max_revisions` | int 1–64, 8 | `ResultStoreService`, at construction, on `set_project`, and on `SettingsChanged`, which trims at once |

Two rules keep the window honest:

- **Everything applies as it changes.** The External Tools tabs already did,
  and a Close that silently dropped half the changes would be worse. The one
  change that asks first is lowering the revisions kept. It counts what it
  would remove (`SessionResultStore.revisions_beyond`) before storing
  anything.
- **External Tools is a section, not a second window.** `ExternalToolsPages`
  is the old dialog's tabs as a widget. Tools ▸ External Tools… and the
  Docking and Quantum Chemistry Configure buttons open the Settings window
  at that section, on their own tool's tab.

Results across an update is not a preference yet. Its states act on which
build computed a result, and nothing displays that; see ROADMAP, "A
Settings page".

### The command line

`openchem-cli` (or `python -m openchem.cli`) runs one registered calculator on one structure and
prints **one JSON envelope on stdout**, with no window, no event loop and no Qt. It follows the
TokenSave Manager's agent-tool contract (the envelope, the exit codes, a side-effect class per
command); this tool is self-scoped, so there is no `--project`.

**It shares the service task's steps (`CalculationRun`), and a test still compares the two.**
`DescriptorService`'s `_CalculationTask` is a `QRunnable` that publishes events, so it cannot be
imported without Qt; the steps around `registry.compute` are `CalculationRun` in
`src/openchem/services/calculation_run.py`, which the task and `cli/calculation.py` both call.
`tests/test_cli.py` still runs the real task beside the command line, on the same model, for
(molecule, calculator) cases covering every status and four result shapes, and compares the
result whole (timestamps aside) or, for a refusal, the status the application reads back and its
code -- the discipline `tools/calculator_census.py` states as "through the service, not by
import". (Until 2026-12-24 the command line carried its own copy of the steps and had drifted
from the task's non-finite guard.)

**A returned value is not a pass.** Status is `domain.result_status.status_of`, the application's
own word, and `needs_input` (exit 2) and `needs_setup` (exit 3) are neither failures nor
successes. Measured on aspirin with a conformer, over all 58 runnable calculators: 47 ready, 5
needs_setup, 4 needs_input, 2 inapplicable, **0 failed**, 1.3 s in total. The 16 `failed` results
an earlier bare-SMILES survey showed were all one sentence -- "the available conformer is 2D" --
which is why `--conformer` exists.

**`pure_read` is measured, and one calculator is refused because of it.** Every runnable
calculator was run with Python-level file writes, subprocesses, sockets and temp files recorded:
exactly one touched anything. `iupac_name` reached the network, started Java twice and wrote two
temp files, so it is refused by name (`EXTERNAL_EFFECT_CALCULATORS`), and
`test_no_other_calculator_has_a_side_effect` repeats the measurement, so a calculator that gains
a side effect fails there instead of silently breaking the promise. It cannot see a C extension
that writes on its own, and says so.

**The settings store is never opened.** The sidecar calculators (pKa, ADMET) read their
interpreter path through `_bind_settings`, which reads `QSettings` -- on Windows, the registry --
so the command line registers the definitions unbound and those calculators refuse as
`needs_setup`, which is the true state of a process that was not told an interpreter.

**Other decisions worth knowing before changing it:**

- `--conformer` generates one **seeded, unoptimised** embedding (`RDKitConformerProvider`'s own
  default seed is `None`, i.e. the global RNG, which is right for a random search and wrong for a
  tool whose answers are meant to repeat), and a geometry result computed on it says so in
  `warnings`. `ready` says the calculator ran, not that the geometry was good.
- A `--param` name no parameter declares is **refused**: the registry passes undeclared keys
  straight through ("callers may hand a calculator internal settings"), so a misspelling would
  otherwise be a silently different calculation. Values are coerced to the declared kind and
  checked against its range and choices.
- The molecule's uuid and the conformer's id are fixed, because both are `uuid4()` by default and
  both end up inside every result's provenance. Measured over twelve runs, the output then differs
  only in the result's two timestamps (and `payload_bytes`, which moves by a byte because a
  timestamp's decimal form varies in length).
- A result over `--max-bytes` is **withheld whole**, with its size and a warning, never cut: half
  a per-atom table that parses is a plausible wrong answer. A calculator is a synchronous call
  that cannot be interrupted from inside, so `--timeout` ends the process -- after writing the one
  envelope, whichever of the run and the deadline gets there first.
- stdout is the envelope's alone: `sys.stdout` is pointed at stderr while a command runs, so a
  calculator that prints cannot corrupt it.

### Scores, recipes and the assistant's bridge sit beside the calculators, not among them

Three features added in October 2026 read the calculators' results without being calculators, and each keeps a boundary worth
knowing before touching it. Their design records are `docs/DERIVED_SCORES_DESIGN.md`, `docs/RECIPES_DESIGN.md` and
`docs/AI_CALCULATION_BRIDGE.md`.

- **A derived score is a projection, not a result.** It is a formula a person wrote over an approved output (`domain/score_outputs.py`),
  parsed by a hand-written parser that runs nothing (`domain/score_formula.py`), and evaluated every time it is shown against the molecule's
  CURRENT results, never stored (`services/score_service.py` makes, edits and reads; it never starts a calculation). It is not a registry
  calculator, so it is absent from the calculator list, the goals and the assistant's calculator search, by decision. The project table
  computes a score column from the table's own cells, so a score there is only as current as the run that filled them. **An approved output is read
  from one input its entry names** (`ApprovedOutput.input`): the drawing for nearly all, and for the ten shape descriptors, eight of Geometry Analysis's sizes, HOMA's two extremes, the dipole's magnitude and five surface numbers the geometry of
  `canonical_conformer`, current only while its fingerprint is that conformer's now. A geometry run records which conformer it measured
  and how many fragments it is (`geometry_provenance`), and a project saved with a shape descriptor in an earlier unit has that copy dropped on open
  (`DescriptorService.is_obsolete_result`) and measured again. A Geometry Analysis size is declined (`score_value.not_applicable_reason`, state `not_applicable`) when the calculator measured another
  geometry than the stored conformer or scaled its radii (its own record says), or when the structure it measured as a whole is several fragments. HOMA's two extremes read bond lengths, so `ApprovedOutput.needs_quantum_geometry` makes the reader decline a result whose conformer was not
  optimised by a quantum calculation (`input_conformer_method`, stamped by `geometry_provenance`), and the evidence names the level of theory (`input_level_of_theory`). The dipole's magnitude and five Molecular Surface Area (3D) numbers are `whole_structure` outputs too,
  and `ApprovedOutput.run_with` makes the reader decline a result made at other settings than the number is read at (a charge model other than Gasteiger's, a species with a net charge, a probe other than 1.4 Å for the accessible areas, the major microspecies), from the result's own provenance (`score_value._settings_reason`).
- **A recipe is a plan whose steps read each other's typed outputs, and a recipe run is its own record** (`domain/recipe.py`,
  `domain/recipe_run.py`, a `recipe_runs` block in the project file, one write path in `ResultStoreService`). Staleness is derived when it
  is read and never flagged when it is written, and evaluating a recipe starts no calculation (`services/recipe_service.py`).
- **The assistant reaches the calculators through a narrow handle, never the service container** (`plugins/calculation_access.py`, with the
  window's side in `app/calculation_host.py`). A tool is given a turn frozen when the message was sent (`domain/turn_snapshot.py`) and a
  handle with no way to approve anything; a person's approval is a separate handle the tools never hold, and what may run unattended is a
  measured property of each calculator (`domain/execution_policy.py`).

## Known TODOs

**Every item carries a verdict**, because this list had become half
changelog: three of its eight entries described finished work while
sitting under a heading that says TODO, and a reader could not tell open
from closed at a glance. The detail under a settled item is kept rather
than deleted -- most of it is measurements that cost real time -- but the
label says what it is.

    OPEN        not built, and nobody has decided not to
    DECISION    looked at, deliberately not built, reason recorded
    SETTLED     done; the text below is the record of how

`tests/test_docs_are_current.py` guards the mechanical half of this: no
document may cite a file or a test that does not exist.


- **SETTLED** (2026-12-24) -- the command line no longer reproduces `_CalculationTask._run`'s steps.
  They are `src/openchem/services/calculation_run.py`'s `CalculationRun`, which the task and `src/openchem/cli/calculation.py`
  both call; each keeps only what is its own (events and the result store, or an `Outcome`).
  The copies had drifted: the command line never applied the non-finite guard, so it could print a
  NaN the application refuses, and never granted the hypervalent allowance
  (`HYPERVALENT_VERIFIED_CALCULATORS`), which a SMILES cannot reach today (RDKit refuses ClF3, so
  `build_model` fails first) but a future molblock input would. `test_the_cli_path_agrees_with_the_application_path`
  stays as the proof the two agree.

- **SETTLED** (2026-12-24) -- the command line can name a sidecar interpreter for one run:
  `--interpreter pkasolver=PATH` / `admet=PATH` on `calculate` and `profile` (`chem/sidecar_binding.py`
  is the table and the wrapper `bootstrap` shares). Each path is refused unless it is a Python 3 that
  starts; the pKa warm worker is switched off for the run so no child outlives it; the settings store
  is still never opened.

- **OPEN** -- what the command line does not do yet: the service-run entries (Docking, ORCA), which
  are not registry calculators; and `iupac_name`, which needs a
  decision about whether a command may start Java and reach the network.

- **SETTLED** (2026-09-14) -- ORCA spectra carry an exact input identity.
  They used to carry none, so the Atom Inspector showed a QM shift computed
  for an earlier conformer as current. The Quantum Chemistry panel now
  resolves what it submits through `chem.calculation_input`, and the service
  stamps every spectrum from the job's submission snapshot:
  - a single run carries its conformer's GEOMETRY fingerprint, and the
    panel refuses outright when the resolver says it fell back to the
    drawing (`ResolvedInput.used`);
  - a Boltzmann run carries an ENSEMBLE fingerprint over exactly the
    conformers it submitted -- membership, ids, geometry and order -- frozen
    when the job starts, because the conformer list can change while ORCA
    runs.

  The inspector applies one freshness rule to spectra and per-atom data, and
  names what moved on ("an earlier conformer", "an earlier conformer set").
  Building it found a second defect the old gap had hidden: the inspector's
  report cache was keyed on the DRAWING alone, so a new conformer search kept
  serving the old report. It now keys on every held input's current
  fingerprint and rebuilds on `ConformersChanged`.

  The fingerprint says which structure's atoms; run parameters (method,
  charge, multiplicity, provider) go into provenance, because these spectra
  are never stored or replayed. **If ORCA spectra ever enter the result
  store, their identity must add a parameters key built from those fields.**
  Checked live against a real ORCA NMR run on methanol
  (`benchmarks/visual/qm_shift_identity.json`): fresh with the submitted
  identity, then stale against a new search with that identity unchanged.

- **DECISION** -- two protonation authorities disagree on some molecules,
  and the disagreement is surfaced, not reconciled. pkasolver (behind logD
  and solubility) and Dimorphite-DL (behind the pH-dependent charges and
  every "major microspecies" option) are separate models; measured on
  O1OCN1 at pH 7.4, pkasolver's basic pKa 3.20 says neutral and Dimorphite
  protonates the nitrogen. Since 2026-09-14 the charges and logD run
  `pka_providers.ionization_model_cross_check` and name each disagreeing
  site, changing no number (asserted in `tests/test_ionization_cross_check.py`).
  - The pkasolver runner now sends each site's own protonated and
    deprotonated microstates, so the comparison uses what the prediction
    encodes rather than a guessed polarity.
  - A site is compared over its skeleton symmetry orbit, because
    `map_site_atom` places a carboxylate's site on either oxygen.
  - pkasolver answers are kept per structure (measured deterministic,
    about 3 s a call).

  Building it found and fixed a defect: a drawing's atom-map numbers
  reached Dimorphite, which then refused a mapped imidazole outright.
  Making one model the authority is deliberately not done. It waits on the
  pre-registered benchmark in ROADMAP, "Measure, then unify protonation".

- **SETTLED** (2026-09-14) -- a very short Results dock no longer scrolls.
  Docked across the top at 190 px, the height it was reported at, the host
  needed 234 px and its viewport gave about 162. `reader_layout_report` now
  logs every chrome row (`reader_chrome`), and the 72 px came from:

      a row holding only the pop-out button   26   -> the dock's title bar
      a bold title repeating "Showing"        22   -> not drawn (text kept)
      9 px margins above and below            18   -> dropped when short
      6 px between rows                       16   -> 2 px when short

  After: 152 needed against 162 given, `clipped=False`, and the beside-
  Properties layout unchanged (normal margins, no dock overlaps). Compact
  mode is height-driven with its threshold above the reader's ordinary
  minimum, which is what keeps it from oscillating. Magnifying the first
  fix's shot found a defect the numbers did not show: with 10 px to spare
  the notes took heights between whole lines and drew their second line cut
  in half, so `ClampedLabel` now masks off a partial line.

- **SETTLED** (2026-09-14) -- a wrapped value row in the Results reader is as
  tall as its text. It used to be about twice that: fentanyl's six-line charges
  Finding sat in a row roughly 270 px tall, O1OCN1's eight lines in one roughly
  340 px, blank down to the next row. The leading hypothesis, a height stated
  for a narrower width before the section was laid out, was half of it. The new
  `fact_rows_report` step measured each row against what its text needs at the
  row's own width, with Results docked at its default 420 px:

      row        width  held              text needs       held = need at
      Finding      251  272 px, 17 lines  96 px, 6 lines   100 px
      Keyed to     251   48 px,  3 lines  16 px, 1 line    106 px

  `ExplicitHeightLabel` first measures at Qt's 100 px default width for a child
  widget; its `width <= 0` guard never fires. It stated that height with
  `setFixedHeight`, then asked `heightForWidth` again at every real width, and
  `QLabel` never answers that below the label's own minimum height. So a
  stated height could grow and never shrink, and narrowing then widening a
  dock stuck the same way. The label now states its height as its size hint
  under its `Fixed` policy and holds no explicit minimum; a layout binds that
  exactly as it bound the fixed height. After, the same run: 96 for 96, 16 for
  16, and O1OCN1's eight lines in 128 px. At 300 px and then 700 px every row
  matched its text, and nothing is cut at 3x. The two Properties section hints
  use the same class and carried the same slack: 64 px of blank under the NMR
  hint, now gone.

  Guards: `test_a_value_row_is_as_tall_as_its_text_and_no_taller` and
  `test_a_value_row_comes_back_down_when_the_reader_widens`, both red before the
  fix. A fix that only corrected the first layout pass passes the first and
  fails the second. `benchmarks/visual/results_wrapped_row_height.json` re-drives
  it. docs/LESSONS.md compares the three repairs measured and records the
  mutation run.

- **SETTLED 2026-09-15** -- GEOMETRY per-atom datasets assumed heavy atoms
  come first. `atom_sasa` and `geometry_partial_charge` key their values by
  the conformer's own atoms, and the Atom Inspector read them by the
  drawing's.
  - **It was not latent.** This entry called it reachable only through
    plugins, which was wrong. `EditStructureCommand` keeps conformers
    through any edit that preserves canonical SMILES, so an erase-and-redraw
    reorders the drawing under a kept conformer. Measured in the running app:
    ethanol's oxygen showed carbon C1's EEM 3D charge while the result read
    fresh.
  - **The fix is `chem/atom_identity.py`,** which projects at DISPLAY time:
    1. a map recorded when the conformer was made
       (`ConformerModel.drawing_atom_ids`), trusted only while the drawing is
       byte-identical to that one;
    2. otherwise a graph correspondence respecting isotopes and any stereo
       the drawing states;
    3. symmetry-equivalent atoms accepted only when their values print alike;
    4. otherwise refused, with the reason shown on the atom.
  - A dataset's atom space comes from the `input_source` and
    `input_conformer_id` every GEOMETRY result already records, so saved
    projects' results project too.
  - The resolver-side check this entry once proposed was not built: a value
    has to be placed when it is SHOWN, because the drawing can change after
    the result is computed while the result stays fresh.
  - The record is `benchmarks/charges/consumers/preregistration.md` (E1).

- **SETTLED** (2026-10-05) -- the External Tools pages carry help contracts.
  Each control's contract is built from the descriptor that built the control
  (`src/openchem/ui/dialogs/external_tools_help.py`), with per-tool ids such as
  `external_tools.vina_remove`, because the guard allows one id one text. A
  button a tab hides (ORCA's Set Up and Remove) is still walked by the
  inventory, so it carries a contract saying it is not offered. The skip for
  `ExternalToolsPages` in `tests/test_settings_window.py` is gone: the walk
  covers the whole Settings window.


- **SETTLED** (2026-10-25) -- a drawing with no single ChEMBL parent is
  computed on its LARGEST component, re-neutralised, and labelled. Round 5
  scoped every calculator (`CalculatorScope`, `chem/components.py`) and a
  compound property is computed on ChEMBL's parent, which does not exist when
  every component is a listed salt (sodium acetate, trisodium citrate) or none
  is (choline salicylate); those used to refuse with
  `MULTICOMPONENT_UNSUPPORTED`. `components._largest_component` now hands the
  calculator the largest component by heavy atoms (re-neutralised the way
  ChEMBL's own parent is), and `Selection.note` travels with every result as its
  `caveat`, its first limitation and `component_choice` / `components_left_out`
  in its record (a calculator with a coverage hook also reads "With limits"
  before it is run; none of the sixteen has one yet). It is a guess at the
  species meant and says so, loudest when the runner-up is within half its
  size. Still refused: components of one size that are different species (NaCl),
  and ChEMBL's metal exclusion. Not built: naming the component in the window.
  See SCIENTIFIC_LIMITATIONS, "Salts, hydrates and mixtures".

- **SETTLED** -- a hydrate is no longer refused by the pure-component methods
  (2026-12-07). Solubility, Joback and Hansen stay `REFUSE_MULTICOMPONENT`
  for a salt (a salt is a different substance from its parent). Listed
  solvents (ChEMBL's `solvents.smi`, the same list GetParent uses) are
  stripped first, so caffeine hydrate is computed on caffeine and the result
  says the solvents were left out. A salt hydrate is still a salt after the
  water is gone. The person's "Compute on:" choice still overrides the refusal.

- **OPEN** -- a parent-scoped per-atom calculator cannot add hydrogens.
  `components.read_back` maps a parent's heavy atoms back onto the drawing,
  but a hydrogen the calculator added has no drawing atom once
  neutralisation has changed the count, so the result is refused rather
  than mapped wrongly. No shipped calculator hits it: the two that add
  hydrogens (Crippen and additive-polarizability per-atom) are scoped per component instead.

- **DECISION** -- the 3D alignment overlay has ONE pane with a colour
  mode, not the vendor's two side-by-side views. Requested from a
  The reference editor's 3D viewer screenshot on 2026-08-25, showing the same overlay twice --
  once per-molecule-coloured and once by element.

  **A second pane means a second 3Dmol viewer**, and `createViewerGrid`
  throws outright under `QT_QPA_PLATFORM=offscreen`, which is the whole
  suite's platform -- CLAUDE.md records the ladder that established it,
  including that every capability underneath works and only that call
  does not. A feature the suite cannot exercise on the machine it runs on
  is a feature with no guard.

  `AlignmentPanel`'s `Colour:` combo shows either reading in the one
  pane, which is what the request was for; what is deferred is seeing
  both at once. It becomes buildable the day the grid works headlessly,
  or the day the overlay stops needing 3Dmol.

- **SETTLED** -- a subatomic-particle editor: quark content, the quantum
  numbers it adds up to, and identification against the PDG summary
  tables. Asked for alongside the nuclear-chemistry work on 2026-08-18,
  recorded here as a DECISION against building it, and **built anyway on
  2026-08-27 because it was wanted.**

  **THIS IS A REVERSAL ON PRODUCT GROUNDS, NOT A GAP CLOSED, AND THE
  DIFFERENCE IS THE WHOLE REASON THIS PARAGRAPH IS LONGER THAN THE ENTRY
  IT REPLACES.** The DECISION's stated expiry was "the day something
  downstream can read a baryon". **That day has not come and this does
  not bring it**: `chem/`, `domain/`'s molecular types, the calculator
  registry and every file format are still built on atoms as the smallest
  unit, nothing consumes a particle, and `domain/particle.py` reaches
  none of them. The original reasoning was not refuted; it was overruled.

  Writing this up as though the condition had been met would make the
  DECISION vocabulary worthless to the next reader -- a marker that can
  be retired by doing the thing anyway records nothing. The honest shape
  is: the reason still holds, and it was outweighed.

  What that buys is a hard scope boundary rather than an apology. The
  editor is a LEAF: `tests/test_particle.py` asserts that
  `domain/particle.py` imports nothing from `openchem.chem`, that no
  particle is reachable from `ProjectModel`, and that a particle is never
  serialised as a molecule, a crystal or a formulation. The day something
  downstream really can read a baryon, that guard is what will have to be
  changed on purpose rather than eroded.

- **SETTLED** -- the periodic table answers nuclear questions, and an
  isotope reaches the canvas. Merged 2026-08-19 as #38.

  **THIS ENTRY EXISTS BECAUSE THE POINTER ABOVE WAS DANGLING.** It read
  "see the branch-2 note in the periodic-table entry below" and there was
  no such note anywhere in this file -- `tests/test_docs_are_current.py`
  checks that a cited FILE or TEST exists, never that a prose
  cross-reference resolves, so nothing could have caught it. Found by
  reading, which is what a documentation sweep is for.

  Four defects in the reference data, each of which the application
  displayed confidently:

      OrbitalBoxes truncated at the widget height    Po lost 22 of 84 e-
      34 of 118 elements drew no nucleus at all      no natural isotope
      "typical valences" was RDKit's implicit-H model Br said 1, not 1/3/5/7
      a 32-electron shell drew as a solid band       0.5 px between dots

  The first is the one worth remembering: the configuration STRING above
  the picture printed `[Xe] 4f14 5d10 6s2 6p4` in full while the picture
  stopped at `5s`. **The string and the picture disagreed and the picture
  lost quietly**, which is the failure mode a reference table must not
  have.

  **THE CRC OVERTURNED THE REASON IT WAS OPENED.** The plan said bromine
  was missing +3 and +7 from its oxidation states. Read off the Handbook
  at 10x magnification, bromine matches the CRC exactly and the group
  asymmetry is the source's own; what differs is CHLORINE, where this
  project ships a +3 the CRC does not. ClF3 is real, so that is the CRC
  being conservative rather than us being wrong. Nothing was changed.

  NUBASE2020 ships as a committed snapshot -- 5,684 nuclear states, an
  Isotopes tab, two radioactivity colour modes, an isotope write that
  keeps your conformers, and decay chains on the chart of the nuclides.
  What it CANNOT tell you is in `docs/SCIENTIFIC_LIMITATIONS.md`, and the
  short version is that NUBASE names no daughter STATE, so every drawn
  edge except an isomeric transition from the first metastable state is
  this application choosing the ground state -- and saying so with a
  dash.

  Three things #37 listed as not delivered are delivered here: a
  right-click menu on an atom (Ketcher exposes no context-menu hook, so
  ours intercepts the gesture at capture phase), a dialog that fits a
  1366x768 laptop, and isomers.

  **A `QTabWidget` TAKES THE MAXIMUM OVER ITS PAGES**, which is what put
  the dialog's action row 105 px below the bottom of the screen: one
  tab's comfortable 520x360 floor set the minimum for all four, and a
  minimum larger than the screen cannot be rescued by resizing because
  `resize()` is clamped to it. Sibling of the horizontal-row finding the
  `flow_layout` entry records.

- **SETTLED** -- Two regressions reported in the running app on
  2026-08-10, at `6c52492`. Both are diagnosed and fixed, and **neither
  was what any of the three recorded leads guessed** -- which is the
  reason the leads were labelled as leads.

      "major problems with all the calculators"
      "the periodic table no longer shows all the atom drawing,
       it's reverted to vanilla"

  **The chemistry was never at fault.** Running all 49 registry
  calculators on aspirin and caffeine: 44 compute correctly, 4 fail with
  a reason naming what to supply, and `stereocenters` is legitimately
  empty for aspirin. The Properties panel was discarding the output, in
  four separate ways:

      facts[:6]                7 calculators, 50 of 126 facts (40%)
                               never rendered; topology showed 6 of 27
      _summarise field names   9 calculators rendered as the bare word
                               "Ready" -- it probed for `structures` and
                               `points`, which no result type has ever
                               had (`entries`, `ph_values`)
      TrajectoryComputed       published since Phase 30 with NO
                               subscriber; molecular_dynamics produced
                               101 frames and no row at all
      empty payload            "Ready", where "None found." was the answer

  **The periodic table was never broken.** Measured in the real dialog:
  118 coloured cells, the shell diagram painting 1139 -> 1770 ink pixels
  for C -> Fe, all 7 of iron's subshells drawn at every dialog height.
  The reporter had clicked **Ketcher's** periodic table on the editor
  toolbar, which is a different, plainer table. There were two, and that
  was the whole defect. The editor's button is intercepted now and
  answered with this application's dialog, which gained "Insert into
  drawing" in the same move -- see `docs/NAVIGATION_AUDIT.md`.

  **NONE OF IT NEEDED `painted()` / `ink()`, and the instinct to reach
  for them was wrong.** This entry previously advised exactly that, on
  the strength of "a drawing regression can hide". The panel was building
  the wrong STRING; `label.text()` catches all four, and a pixel helper
  would have measured a perfectly-painted wrong answer. The pixel helpers
  were the right tool for the periodic table, where they proved a
  NEGATIVE -- that nothing was wrong.

  **Nothing in 3613 tests published a `ReportComputed` into
  `PropertyPanel`.** `_on_report_computed` had zero coverage, which is
  why four defects shipped green. `tests/test_property_panel_result_rows.py`
  covers it now, mutation-tested against all four.

  **CORRECTION, 2026-09-10: the four claims moved with the rows.** Stage
  2c makes Properties a launcher, so `_on_report_computed` builds no rows
  and the file named above holds only what the PANEL can still be wrong
  about. The four are guarded one surface along --
  `tests/test_result_summaries.py` for the per-kind projections and
  `tests/test_property_panel_reader.py` for the wiring that carries a
  result to the reader at all -- and both were mutation-tested at the
  move. The sentence above is kept because how the defects were FOUND is
  the durable part.

  The three leads recorded here, for the record of how leads mislead:
  the report-row truncation fix (wrong -- it was the earlier
  `ReportResult` migration, `f8a3cdc`); the `PeriodicTableDialog` lambda
  replacement (impossible -- `b37b3ee` PREDATES the atom drawing it was
  accused of removing, which one `git log` on the file settles); and the
  mmCIF fixes (irrelevant -- the chemistry was correct throughout).

- **SETTLED** -- Three more reported against the 3D viewer on 2026-08-10,
  after the conformer round trip shipped:

      "the structure is not in a *literal* 3d shape, which is the
       entire point of what I'm trying to do"
      "It is extremely difficult to compare different conformers"
      "Generating conformers in our system is still very, very bad"

  The first two are fixed; the third is a separate phase.

  **Comparison had a cause nobody had looked for.** `EmbedMolecule`
  leaves every conformer in its own arbitrary frame, and
  `rdMolAlign.GetBestRMS` -- already called during de-duplication --
  computes the optimal superposition and *discards the transform*, the
  same shape as `CoordinationShell` throwing away positions it already
  held. `chem/alignment.py::align_conformers_for_display` recomputes it
  for display only; `ConformerModel.molblock` is never touched. Camera
  retention keys on `(molecule uuid, conformer timestamps)` -- never on
  the molblock or the model object.

  **"Literal 3D" meant the previous fix aimed at the wrong target.**
  `drawing_from_conformer` deliberately AVOIDED the projection, on the
  grounds that a projection overlaps. But crossing bonds are what a
  projection of a real geometry looks like -- the reference editor draws
  buckminsterfullerene that way. It now rotates the conformer by the
  viewer's camera and writes a **3D** molblock, which Ketcher holds
  through subsequent edits (gated first, `7966951`: one uniform 3D
  scale, z preserved, verified through a real Delete).

  Two things measured on the way that contradict what reading suggests:

      $3Dmol.Vector3.applyQuaternion returns the CONJUGATE rotation, so
      it cannot be used to settle the transform's direction. Settled
      against viewer.modelToScreen instead.

      "Perceive stereo before RemoveHs" is NOT load-bearing --
      MolFromMolBlock assigns from 3D at parse time, and both orders
      give (1, 'R') on alanine with the tags wiped first.

  And one defect found rather than reported: a drawing derived from a
  conformer wrote **chiral flag 0**, which Ketcher renders as "AND
  Enantiomer" rather than "ABS" -- so a resolved molecule quietly stopped
  claiming which enantiomer it was while its SMILES kept the `@`.
  Pre-existing in the flat path.

- **SETTLED** -- Packaging. `build.ps1` freezes the app with **PyInstaller**
  into a ~650 MB one-directory `dist\OpenChemStudio\`, driven by
  `packaging\openchem.spec`. PyInstaller over Nuitka deliberately: nearly
  every packaging failure here is a missing data file that produces a
  silently blank window rather than a build error, so the build/launch/
  see-what-is-blank cycle gets run repeatedly, and PyInstaller's is minutes
  where Nuitka's is tens of minutes. Startup speed is not the bottleneck.

  The spec carries a comment per bundled item; the four that matter, all of
  which fail silently:
  - **QtWebEngine** needs `QtWebEngineProcess.exe`, `resources/`, and at
    least one `qtwebengine_locales/*.pak` adjacent at runtime. Qt's `.qm`
    translations are trimmed (the app has no translations); the Chromium
    locale packs are *not* — dropping them all is one way to get three blank
    web views. `build.ps1` asserts these exist post-build.
  - **`vendor/data/` must stay a sibling of `vendor/iupac_namer/`**, since
    data is resolved from two different module depths. Verified by naming a
    molecule in the built app, not by a file listing.
  - **`sascorer`** (`rdkit/Contrib/SA_Score`) is source imported by name off
    `sys.path`, which `collect_data_files` skips by default. Missing, it took
    down *every* Physicochemical property, not just its own descriptor.
  - **`sys.stdout` is `None`** in a windowed PyInstaller build. py2opsin reads
    `sys.stdout.encoding`, so naming died with a `TypeError` from py2opsin's
    own broken error handler, naming neither stdout nor the real fault. The
    frozen entry point (`packaging\openchem_launcher.py`) attaches real
    devnull streams before the app starts.

  **The in-app help is not a loose file in a release.** The four
  `help.HELP_DOCUMENTS` are compressed into a generated module,
  `openchem/_help_bundle.py` (`tools/build_help_bundle.py`, written and removed
  by `build.ps1` like the build stamp), which lands in the exe's archive. The
  mode is decided by `sys.frozen` alone: a checkout always reads `docs/*.md`
  (and ignores any stray bundle); a frozen build requires the bundle and never
  falls back to disk, so a broken release fails loudly instead of hiding behind
  a loose file. The Help window's Open file button opens a read-only temporary
  copy, because the file it used to open could be saved over. The bundle detects
  accidental damage only (a digest over the canonical bytes); it is not an
  authenticity check. `docs\` is still staged beside the exe for people to read;
  the application never reads that copy.

  **The release checks its own data files.** `packaging/openchem.spec` builds a
  manifest (installed path, sha256, size) from its own `datas` list, restricted
  to entries under `src/openchem` and honouring the same drop list as its `_keep`
  filter, and writes it as the generated `openchem/_integrity.py` (in the exe's
  archive; `build.ps1` removes it afterwards). `build.ps1` proves it against the
  built `_internal` tree with `tools/verify_install_tree.py`. At startup
  `app/install_monitor.py` runs `install_check.check_installed()` once on a worker
  thread and records the answer for About; a finding also goes to the status bar.
  Out of scope on purpose: third-party packages, `plugins/` (editable by design),
  the human `docs\` copy, and the user's own data. It detects accidental change
  and reports it; it does not repair, block, or claim tamper-resistance (the
  hashes ride in the same unsigned exe), and a signature is what would.

  **The build runs what it built.** After the file checks, `build.ps1` launches the
  exe on `benchmarks/visual/frozen_smoke.json` through `tools/frozen_smoke.py`
  (Python, so a hung run cannot hang the build and only its own process tree is
  killed). The judge fails closed: exit status 0, a report written after the
  launch, verdict PASS, every required assertion present and ok (`help_report`:
  source is the bundle, every panel key resolves; `install_report`: `verified`;
  `expect_clean`), nothing dropped from the error ledger, the whole script run.
  This is what would have caught the seventeen missing data files, which
  crashed the app at import and which no file-list check could see. Still
  manual: the 2D editor draws, both 3D viewers render, a molecule gets named.
  `build.ps1` refuses a tree with uncommitted changes (`-AllowDirty` for local
  experiments, recorded in the stamp), and `-Release` refuses one outright.
  `-Release` (`tools/make_release_zip.py`) writes a versioned-folder zip as
  `.partial`, validates its inventory, smoke-tests the EXTRACTED copy in a path
  with a space, and only then promotes the zip and `SHA256SUMS.txt` (a
  transit-corruption checksum, not a signature).

  **The installer** (`packaging/openchem.iss`, `build.ps1 -Installer`). Per-user or
  all-users, chosen by the person at install. An upgrade is in place under one AppId
  and deletes the previous `_internal` first so no stale file survives; `plugins\`
  is left alone. Uninstall removes what the installer put down, then asks (two
  unticked boxes) whether to also remove the settings registry key and the default
  data folder; a data folder the person moved elsewhere (recorded in `data_root.txt`)
  is only reported, and removal is confined to a folder named for the application.
  `build.ps1` installs it for real (per-user, silent), smoke-tests the installed app,
  upgrades, uninstalls and checks what is kept; the removal options are driven against a
  sandbox TEST build (`tools/drive_installer.py --removal`). The interactive form and the
  all-users path (which needs an elevation prompt) are checked by hand. Unsigned.

  `plugins/` ships as source **beside** the exe rather than inside the
  payload, so a user can add one without a Python install;
  `PluginManager` looks there when `sys.frozen` is set. Sidecars (pkasolver,
  ADMET, Temurin, ORCA, Vina) are not bundled and are still found in the
  configurable data directory — confirmed in the frozen build, which located
  a real Vina 1.2.7 and a managed Temurin JRE.
- **SETTLED** -- similarity. This entry read "**OPEN** -- `SimilarityService`
  doesn't exist yet; belongs to a later roadmap phase and would currently have
  no callers", and both halves were already false: `chem/clustering.py` and
  `chem/engine.py` compute Tanimoto similarity, and
  `ui/dialogs/batch_analysis_dialog.py` consumes it. Closed CONSCIOUSLY rather
  than deleted, so a reader does not have to wonder whether it was dropped by
  accident. What never appeared is a *service* wrapper, and nothing wants one:
  the capability is reached from the layer that has it.
- **SETTLED** -- the right-hand dock opens at a computed starting width.
  `MainWindow._set_initial_right_dock_width` calls `resizeDocks` on a
  FRESH layout only; `initial_right_dock_width` is the arithmetic, pure
  so it can be tested without a window.

  **It was OPEN for about an hour**, and the entry is kept because the
  reason it was open is the reason the number is what it is. Nothing set
  a width, so every panel opened at its own minimum -- `PropertyPanel`
  declares 280 and Qt handed it exactly that, for good, until somebody
  dragged it. That is why the caption clipping was reachable at all.

  **420 is the panels' own number.** Measured in the running app, every
  right-hand dock displayed at 280 while its `sizeHint` asked for more:

        Quantum Chemistry 576   Docking        466
        Interactions      546   Atom Inspector 417
        3D Alignment      518   Batch          413
        Structure Check   467   Jobs           264

  420 clears Atom Inspector, Batch and Jobs outright and comes within
  10% of Docking and Structure Check. The three above it want 518-576,
  a quarter of a 1920 px screen for one panel; those scroll.

  **Capped at a quarter of the SCREEN**, which is what keeps it safe on a
  laptop -- a flat 420 is 31% of a 1366 px display before the rail and
  the project tree. So 1920 gives 420, 1366 gives 341, and anything
  below about 1120 keeps the old behaviour exactly because the panel's
  own minimum wins.

  **The screen, not the window.** During construction `self.width()` is
  Qt's pre-show default rather than the geometry about to be restored --
  capping against it produced 350, a quarter of a window that never
  exists.

  A saved layout is never overridden: `_restore_window_state` reports
  whether it restored one, and the width is only applied when it did
  not. `tests/test_right_dock_width.py` guards the arithmetic, the
  floor, the cap, the gate, and that the method resizes anything at all.
  The one case no test can reach is the call being deleted from
  `__init__`, because under `offscreen`'s 800 px screen the computed
  width IS the dock's minimum and applying it changes nothing -- that
  one was verified by driving the real app.
- **SETTLED** -- regulatory screening is date-aware.
  `RegulatoryEngine.screen(..., as_of: date | None = None)` withholds rules
  that take effect after `as_of`, `ScreeningReport` says which date it
  screened and what it withheld, and `benchmarks/regulatory/`'s `historical`
  corpus is populated for the first time.

  **It had been assumed to exist and did not**, which is kept because the
  assumption survived being written into a plan. That fourth corpus -- "for
  structures whose status CHANGED, the only way to test that effective-date
  resolution works" -- was empty for the life of the project, described as
  waiting for a superseding ruleset. When the CWC 2019 additions were encoded
  it looked as though they would fill it: entries A.13 to A.16 entered force
  on 7 June 2020 and the rules carry that date. They could not, because
  `LegalSource.effective_date` was recorded provenance that nothing screened
  against, so there was no before-and-after to assert.

  **The shipped data, by resolved date, is what makes each decision
  load-bearing rather than theoretical:**

        1997-04-29   40 rules   the Convention's own commencement
        2020-06-07    4 rules   A.13-A.16, the only rules dating themselves
        undated      47 rules   the entire DEA list, at rule and ruleset level

  So an undated rule is **not date-filtered** -- narrower than "applies at
  every date", which is a claim about history no undated ruleset can support,
  and the wording is enforced down to the test names. The opposite default
  would silently empty a majority of the file while looking exactly like a
  substance that is not listed.

  Four things that were decided rather than fallen into:

  1. **A withheld rule produces no NEAR MISS either**, so the skip lives in
     the screening loop rather than in `_apply`. A near miss naming a rule
     that did not yet exist would disclose future law while claiming to
     describe the past.
  2. **A user's unreadable date REFUSES the screen** (`CacheState.FAILED`, no
     findings) rather than falling back to an undated run with a warning
     attached. A malformed date inside a *ruleset file* does the opposite --
     that rule is screened as undated and reported -- because there it is one
     entry that is broken, and here it is the question.
  3. **`as_of=None`, never `date.today()`.** Every shipped rule is dated in
     the past, so today's date would give identical answers on all shipped
     data and on all four corpora; it diverges only on a rule dated in the
     future, which is what the guard for it uses.
  4. **`rule_applies_at`, not `is_in_force`.** The engine knows an inclusive
     start date and nothing else.

  Seven mutations, each caught, and two by exactly one test: deleting the
  ruleset-level date fallback is invisible to every shipped ruleset (the
  build already writes that date onto each undated rule, so only a synthetic
  user-shaped fixture reaches the runtime branch), and defaulting `as_of` to
  today is invisible to everything except a rule dated in the future.

  **What a dated screen still does not establish** is in
  `SCIENTIFIC_LIMITATIONS.md`; the sharpest is that no ruleset records repeal
  or expiry, so this answers when a rule STARTED applying and would report
  one since removed as though it still did.
- **SETTLED** -- the solubility predictor answers for 92 solvents, by
  LOOKUP on both sides. Requested as "solubility in other substances than
  water... similar to how NMR tables can use different solvents", and the
  analogy turned out to be the design: `RESIDUAL_SOLVENT_PEAKS` in
  `src/openchem/chem/nmr_signals.py` is a solvent-keyed table of published
  values, and `src/openchem/chem/abraham.py` is the same shape.

  `log Ss = log Sw + c + eE + sS + aA + bB + vV`. The solvent coefficients
  and the solute descriptors are BOTH measured values, fetched by
  `tools/build_abraham_tables.py` into `chem/data/abraham_solvents.json`
  (92 solvents) and `abraham_solutes.json` (2193 compounds), both CC BY 4.0
  and both carrying their attribution in the shipped file.

  **THIS ENTRY PREVIOUSLY DEFERRED THE FEATURE, AND TWO OF ITS THREE
  REASONS WERE WRONG.** They are kept here rather than edited away,
  because "why was this not done sooner" is the question a reader will
  have:

  - *"`E` is derivable from Crippen molar refractivity."* False, and
    measured: hexane's Crippen-derived value is 0.805 against a defined
    `E` of 0.000. `E` is an excess over the n-alkane reference, which is
    the part MR does not carry.
  - *"Ethanol is structurally unreachable because it is miscible with
    water."* False. No two-phase partition coefficient exists for it, and
    the UFZ LSER database omits it for exactly that reason -- but
    Abraham's own coefficients come from SOLUBILITY RATIOS, so neat
    ethanol is in the measured table.
  - *"`S`, `A` and `B` need the Platts fragment scheme, which this project
    does not have."* True, and no longer binding: the descriptors are
    LOOKED UP rather than predicted, so the ~480 coefficients and 132
    SMARTS patterns are not needed at all.

  The price is coverage rather than accuracy: a compound nobody has
  measured is refused by name, and two literature sources that disagree by
  more than a factor of ten in the answer are refused rather than averaged.
  Full assessment, including the Hansen alternative declined for answering
  a different question, in `docs/SOLVENT_SOLUBILITY_ASSESSMENT.md`.

  pH, the ICH M9 screen and the solubility-versus-pH curve remain scoped to
  water, deliberately -- Henderson-Hasselbalch, the pKa values behind it
  and the regulatory window are all defined on aqueous media.

- **DECISION** -- plugin loading has no async/background state, no `ToolbarProvider`/
  `ContextMenuProvider`, no numeric provider priority, and no declared
  permissions, and no `RemoteServicePlugin` base class exists for the
  network/async/settings/secrets boilerplate common to
  `ai_assistant`/`database_search`/`reaction_prediction` (only `run_async`
  was extracted) — all deliberately deferred. The recorded trigger was a
  fourth plugin whose real requirements would show what these abstractions
  should look like, and the fourth now exists (`synthesis_planner`, Stage 1
  slice 8 of the synthesis helper). It is evidence AGAINST the boilerplate
  base class, not for it: it needed `run_async` and one purpose-built handle
  (`context.synthesis`, a read face and a separate face that acts), and
  nothing on this list: no secrets, no remote service, no settings of its
  own. The three network plugins are still the only ones with that
  boilerplate, and `ToolbarProvider`, `ContextMenuProvider`, numeric priority
  and declared permissions have still had no plugin ask for them. See the
  "Explicitly deferred" reasoning preserved in `PLUGIN_SDK.md`'s "Known
  limitations" section.
- **OPEN (partly)** -- `MacromoleculeModel` only stores raw PDB/mmCIF text. Chains and residues
  are no longer unreachable, though — `chem/structure_summary.py` derives
  them on demand, and the Docking panel's "Contents..." both shows them and
  lets chains be excluded from the receptor. Derived rather than stored
  deliberately: the summary is a view of `structure_text`, and caching it
  on the model would give the model a second copy of the truth that goes
  stale the moment the text is replaced.

  **BIOLOGICAL ASSEMBLY is built now**, from PDB, and docking can be
  aimed at it. It is not the same question as the symmetry copies
  `is_symmetry_generated` discards -- those are junk Open Babel invents
  when it cannot parse a space group, while an assembly
  (`pdbx_struct_assembly`/`pdbx_struct_oper_list`, or `REMARK 350`) is
  curated depositor annotation.

  **The VIEWER shows the deposited model rather than the assembly, and
  that is an invariant rather than a preference**: the structure
  DISPLAYED, the structure the search box is derived from and the
  structure docking runs against must be the same coordinates and the
  same copy. Mol*'s default preset builds assembly 1, which on a
  multi-copy deposit is a different chain from the boxed one -- measured
  on 6WGT at about 43 A apart, with the box drawn nowhere near anything
  on screen -- so `viewer.html` resets the `structure-from-model`
  transform after every load. Building the assembly for DOCKING is
  untouched by this and remains an opt-in in the Contents dialog.

  `chem/structure_assembly.py` parses the
  matrices, composes operator expressions right-to-left, and
  `build_assembly` returns an `AssemblyBuildResult` in which partial
  output is not representable. `DockingJob` builds ONCE and hands the
  identical text to both `dock()` and `receptor_atoms_from_structure`;
  the opt-in is in the Contents dialog, off by default, and a build that
  fails **fails the job** rather than quietly docking the asymmetric unit.

  Three things that were wrong before this landed, each found by writing
  a test rather than by reading:

  - `_loop_rows` dropped any CIF row that WRAPPED across lines, so 1A34's
    60-operator list read as zero operators, silently.
  - PDB operator ids are scoped per `BIOMOLECULE:`, and reading them
    globally put 4EA3's second chain 42 A from where the depositor put it.
  - Every matrix in the catalogue is axis-aligned, so a TRANSPOSED
    implementation passes all 49 deposits. That is why the gate needs a
    general rotation (2OMF's 3-fold) and why the composition test uses
    non-commuting operators.

  **The RCSB gate has landed and the builder passes it**,
  `benchmarks/assembly/`: fetch, build and score against the assemblies
  RCSB generates from the mmCIF `_pdbx_struct_oper_list` where we build
  from `REMARK 350`. 4DKL, 4EA3 and 5I6X match **every atom to the
  written digit**; 1A34 is refused at 208,440 atoms, which RCSB's own
  file confirms to the atom. 2OMF differs on 115 of 8,481 atoms by
  exactly 0.001 A, and that is the deposit rather than either builder:
  the PDB states the matrix to six decimals (`-0.866025`) where the mmCIF
  carries ten (`-0.8660254038`), which moves only atoms sitting within
  ~3e-5 A of a rounding boundary.

  The gate has been shown to FAIL, which is the half that makes it
  evidence. `build.py --mutate transpose` is caught **only by 2OMF**
  (118.5 A) -- 4DKL, 4EA3 and 5I6X pass transposed, for the same reason
  all 49 catalogue deposits do. `tests/test_assembly_gate.py` guards that
  offline: it requires a corpus entry declaring it catches a transpose,
  and then checks the declaration against the real matrix rather than
  trusting the flag.

  **Docked for real, both directions, against a live Vina 1.2.7.** The
  control and the demonstration are separate structures and they separate
  by an order of magnitude:

      4DKL, pocket INSIDE the monomer, same box
          deposited vs built   dRMSD 0.33-0.54 A   dScore 0.008-0.014
          same receptor twice  dRMSD 0.24-0.41 A   dScore 0.005-0.008

      1HHP, HIV-1 protease, site ON the dimer 2-fold, same box
          monomer vs dimer     dRMSD 2.64-9.10 A   dimer better by
                                                   0.92-1.33 kcal/mol

  So building moves 4DKL's pose no more than the search moves against
  itself, and changes 1HHP's binding mode outright while scoring better
  on every seed. 1HHP deposits ONE chain and annotates a dimer, and its
  two catalytic Asp25 come out 5.36 A apart in a clean 2-fold once built,
  which is a check on the build as well as the docking.

  **The seed has to be pinned for any of that to mean anything** -- an
  unpinned run draws a fresh seed, so the same receptor already differs
  run to run. The unpinned spread above is what makes the pinned numbers
  readable.

  (The wording here used to be "`VinaDockingProvider` passes `seed=None`",
  which had the mechanism backwards: the provider RECEIVES a seed and,
  handed None, chooses one itself and reports it back. The conclusion was
  right and is unchanged. Since the replicate work the scatter can also be
  MEASURED rather than only pinned around -- see route 1 in ROADMAP.md.)

  **mmCIF builds too**, and it removed the 0.001 exactly as predicted.
  `_build_mmcif` shares `_resolve_placements` with the PDB path, so the
  composition order, the operator-missing refusal and the rigid-body
  validation are one implementation checked by one gate; the two differ
  only in what the format can express. PDB refuses a 63rd chain name or a
  100,000th atom serial and mmCIF has neither limit, which is the whole
  reason for the second path. Scored built-from-mmCIF, **all four
  buildable entries match RCSB on every atom to the written digit**, with
  2OMF's transform error settling at 0.000500 -- the half-unit of RCSB's
  own write rounding, which cannot go lower.

  Its generated chains follow RCSB's convention, `A-2` being chain A
  under operator 2 (measured: 2OMF's one chain under operators 1, 2, 3 is
  `A`, `A-2`, `A-3` in their file). One deliberate divergence: a chain
  placed only under a non-identity operator keeps its bare deposited name
  where RCSB suffixes it, because `keep_chains` addresses chains by name
  and the same receptor must exclude the same chains whichever format it
  was imported from.

  **A product expression is in the corpus now**: 1A34 assembly 6,
  `(X0)(1-10,21-25)` -- two groups, the second carrying a range and a
  comma list, 15 placements over 8 chains, mmCIF-only because `REMARK
  350` has no expression syntax at all. It is scored as a SUBSET of
  assembly 1, since RCSB pre-generates only assembly 1 for that entry and
  those 15 operators are among its 60; all 52,110 of our atoms appear
  among their 208,440, exactly.

  Still open, and now DECLARED rather than merely absent: **composition
  order has no external witness.** Measured -- `--mutate
  reverse-composition` passes the whole corpus, because 1A34 defines X0
  as the exact identity and composing the identity is order-independent.
  Nothing better is reachable: every product whose outer group is
  non-identity (1M4X assembly 7 `(P)(61-88)`, 1AL0 assembly 6, 1NOV
  assembly 6) sits in an assembly RCSB does not pre-generate, and the one
  served product, 1M4X assembly 1 `(1-60)(61-88)`, is 16,284,240 atoms.
  `tests/test_assembly_gate.py` DERIVES that conclusion from the
  deposit's own X0 matrix rather than trusting a flag, so claiming the
  coverage without adding a better entry fails. `--mutate union-product`
  -- reading `(A)(B)` as A and B rather than A after B -- IS caught, at
  81.7 A.

  BinaryCIF is no longer: `chem/binarycif.py` decodes it and
  `chem/structure_io.py` routes files by content (and gunzips) at import.
  The `structure_text`/`source_format` split did prove sufficient, though
  for a different reason than it was written for — decoding happens at the
  boundary, so `structure_text` stays a `str` rather than growing a bytes
  variant. That is also the correct call and not just the convenient one:
  Open Babel prepares every docking receptor and reads neither BinaryCIF
  nor MMTF, so a binary-carrying model would have been viewable and
  un-dockable.

  **MMTF is refused rather than deferred** — `mmtf.rcsb.org` no longer
  resolves and the vendored Mol* bundle has no MMTF reader, so there is
  neither a source nor a viewer for it.
- **SETTLED** -- `RDKitTemplateProvider` now has THREE template sources, not two: the
  bundled file, the user's app-data file, and `context.reactions`, so a
  plugin can contribute reaction SMARTS. The registry lives in core
  (`services/reaction_template_service.py`) rather than in the reaction
  plugin, because a plugin must not have to import another plugin to
  extend it. Templates are read LIVE rather than snapshotted at
  construction, so load order is not something a template author has to
  reason about.
- **DECISION** -- docking receptor prep (`VinaDockingProvider`) has no missing-residue
  repair, and after a spike that is a DECISION rather than a gap. The
  dependency objection turned out to be obsolete — PDBFixer is three
  packages and 125 MB with cp313 Windows wheels — but the gaps are not
  near binding sites (zero of 49 curated receptors have a chain break
  within 10 Å of their site; only 3 of 48 have incomplete side chains
  there), and the repair is a template-built prediction that lands a
  median 2.3 Å from atoms actually observed in sister chains of the same
  receptor. See `chem/docking_providers.py`'s class docstring for the
  numbers. Revisit if a method reports per-atom confidence.
- **SETTLED** -- a CIF's ion charges are read and used. `chem/cif.py`'s
  `charge_of` parses `_atom_site_type_symbol` (`Na+`, `O2-`) onto
  `Site.charge`, and `crystal_analysis.ionic_formula_unit` reduces a cell
  to `[(count, charge)]` so `volume_based_lattice_energy` can answer.
  **`None` means "the file did not say", never "neutral"** -- the two are
  different claims, and most depositions are silent (halite's own carries
  bare `Na` and `Cl`), so a crystal without stated charges gets no
  lattice-energy fact at all rather than a guessed one. The volume comes
  from the cell, so no ionic radius is involved and a complex ion works
  as readily as a monatomic one.
- **SETTLED** -- every calculator computed on the 2D DRAWING, never on a
  generated conformer. `ChemistryEngine.mol_from_model` reads
  `model.molblock` and never `model.conformers`, so the Properties panel
  reported "The available conformer is 2D" while the 3D viewer showed
  "Conformer 3/3".

  **The design question was already answered six times over.**
  `io_backends.mol_for_export` plus five inline copies
  (`main_window`, `property_panel`, `docking_panel`,
  `quantum_chemistry_panel`, `batch_service`) all did
  `conformers[0] if conformers else the drawing`. That is now one pure
  function, `chem/calculation_input.select_calculation_input`, and the
  six call it -- six copies is not six bugs today, it is one bug the day
  the policy changes to "the conformer the user is looking at".

  **The blanket swap would have been a regression, and the numbers say
  so.** A conformer molblock carries EXPLICIT HYDROGENS: ethylmorphine is
  23 atoms as drawn and 46 as a conformer. Measured across all 49
  registered calculators, run on the drawing and on a conformer with
  timestamps normalised, plus a third run with hydrogens folded back to
  implicit to separate the causes:

        unchanged                            30
        changed ONLY by explicit hydrogens    8   <- the regression risk
        changed by the geometry              11   <- the point of the fix

  The eight are topological -- a Wiener index over 46 atoms is a
  different number from one over 23, and neither is wrong for its input.
  So `CalculatorDefinition.calculation_input` declares `DRAWING`
  (the default, today's behaviour) or `GEOMETRY`, exactly as `applies_to`
  declares structure kinds and for the same reason.

  **Four of the eleven candidates were rejected**, and re-checking them
  found the first recorded reason ("they only echo coordinates into their
  own output") was far too weak. A conformer does not merely fail to help
  the structure generators, it **breaks** them. Measured on alanine drawn
  with its stereocentre left undefined:

        stereoisomers   drawing 2 forms   conformer 1     feature stops working
        tautomers       drawing 4 forms   conformer 10    garbage forms

  `stereoisomers` collapses because a conformer carries stereo PERCEIVED
  FROM ITS COORDINATES, so `onlyUnassigned=True` finds nothing left to
  vary and returns whichever configuration the embedder happened to
  produce -- "what are the stereoisomers of what I drew" is the question,
  and only the drawing can answer it. `tautomers` is corrupted by the
  explicit hydrogens, emitting `[H]O=C(O)...` and `[CH]([H])...`, which
  are not tautomers of anything.

  A third, separate reason: `structure_generators._entry` computes 2D
  coordinates only when the molecule has NO conformer, so a 3D input
  propagates into the structure grid -- which that module's own docstring
  says renders as "a pile". `structural_frameworks` is immune (it calls
  `Compute2DCoords` unconditionally) and is topological besides. Seven
  declare `GEOMETRY`.

  **`GEOMETRY` means prefer, not require**, and the refusal stays where
  it already worked -- `geometry_analysis._require_conformer` and
  `descriptor_providers._compute_shape_descriptors` check `Is3D()` and
  say what to do about it. Duplicating that into the routing policy would
  give two places to drift apart.

  Verified by logging what each calculator RECEIVES, not what it
  returns -- output can look plausible when the wrong molecule went in:

        topology_analysis     drawing    23 atoms   0 H   Is3D False
        geometry_analysis     geometry   46 atoms  23 H   Is3D True    conf 33be70ce, 109.52 kcal/mol

  Before the change, `geometry_analysis`, `surface_analysis`,
  `dipole_moment` and `atom_sasa` returned FAILED ("The available
  conformer is 2D") on every molecule however many conformers it had.
  **`steric_analysis` was worse: it returned COMPLETED**, computing a
  cone angle and %Vbur on a flat structure and reporting a plausible
  number -- correct arithmetic on the wrong object, the same shape as the
  40619 kcal/mol interaction energy.

  Each result now records `input_source`, `input_conformer_id` and
  `input_conformer_index`. The ID, not only the index: index 0 today is
  index 3 after the next regeneration, so a result citing a position
  cannot be traced back to a geometry.

  **The `input_` prefix is a collision fix, not a style choice.** These
  keys merge into a provenance the CALCULATOR also writes, and the two
  describe different things in the same words -- this layer records what
  a calculator was HANDED, the calculator records what it DID.
  Unprefixed, two of the 49 collided silently, the calculator's value
  winning and the routing layer's simply vanishing:

        steric_analysis     geometry_source = "free_ligand_mmff"
        molecular_dynamics  force_field     = "MMFF94"

  Neither is wrong; both wanted the same words for a different thing.
  Only the first was found by reading the code -- the second came out of
  a sweep over every calculator, which is why
  `test_no_calculator_provenance_key_collides_with_the_routing_layer`
  iterates the whole registry rather than the names anybody noticed.
- **SETTLED** -- the Properties panel CLIPPED long result values.

  **TWO CLAIMS BELOW WERE TRUE WHEN WRITTEN AND ARE NOT NOW.** Read this
  correction first; the account after it is kept because its measurements
  cost real time, not because it describes today's code.

  1. *"There is no height clipping ... a font-metrics probe finds none at
     any width."* The probe measures HEIGHT, at the label's own width. It
     cannot see a label laid out WIDER than the viewport it is drawn in,
     and that is what the panel was doing -- content 272 px against a
     256 px viewport, every row 14 px past the right edge, every visual
     line losing its last character. Fixed by `_ElidingLabel`;
     `property_panel.rendered_overflow` is the oracle that can see it.
     "No clipping of the kind I measured" is not "no clipping".
  2. *"`WrapLongRows` on the section's form layout, a 200 px minimum on
     multi-line values."* Both are gone, and the first is now documented
     as the CAUSE rather than the cure --
     `collapsible_section.py` sets `DontWrapRows` and explains that
     `WrapLongRows` is height-for-width whatever its children are, which
     is what truncated report rows through eight attempted fixes. The
     200 px minimum went with `_add_wide_row`, which removed it along
     with the sideways scroll it caused.

  What the panel did in the state described below was STARVE the value --
  the label column sizes to the widest label, so at the 170 px the dock
  gave it, a six-line result rendered as 24 lines. Measured then:

        arm                       170   240   300   360
        as shipped then            24L   12L   10L    6L
        value>=140, no panel min   10L    6L   10L    6L
        value>=200, panel>=280      6L    6L    6L    6L

  `WrapAllRows` also fixed that one and was measured at +75% section
  height, because this panel is mostly short scalars. The 280 px panel
  minimum survives all of it and is still `_PANEL_MIN_WIDTH`.

  **THE REPORT ROW IS FIXED. It took NINE attempts and three published
  diagnoses, all of which blamed the field, and the field was never the
  problem.** The account below is kept in full because every wrong turn
  in it was expensive and several of them look reasonable.

  **The fix, in three parts, all of which are required:**

  1. `ExplicitHeightLabel` -- a wrapped label that states a fixed height
     and reports NO height-for-width, used for every long value inside a
     `CollapsibleSection` (property panel alerts, results, reports and
     hints; `fact_view`'s `_FactRow`, which had the identical latent
     bug).

     **THAT "NO HEIGHT-FOR-WIDTH" HELD ONLY UNTIL THE NEXT STYLE
     CHANGE**, and defending it in `setText` and `resizeEvent` was not
     enough -- `QLabel::changeEvent` re-derives the flag for
     `StyleChange` and `FontChange` too, so a style sheet set on any
     ancestor re-armed it on every such label and put the whole
     substitution back. It starved the Lipophilicity section to 145 px
     against the 192 it asked for and overlapped its three calculator
     buttons (15/15/14 px against a 26 px minimum). The class answers
     `changeEvent` as well now; see its docstring for the measurement.
  2. `DontWrapRows` on the section's form, because `WrapLongRows` is
     height-for-width whatever its children are.
  3. `PropertyPanel._add_wide_row` -- a genuine spanning row, which is
     what gives a long value the full width now that the wrap policy no
     longer does. It also removed the minimum-width hack, and with it the
     sideways scroll that hack caused.

     **THAT LAST SENTENCE WAS TRUE OF ONE CAUSE AND READ AS A GUARANTEE.**
     The hack was removed and the sideways scroll came back anyway, from
     the row CAPTIONS: a `QLabel` with word wrap off reports its whole
     text as its minimum, `QFormLayout` sizes the label column to the
     widest of them, and the content is sized to `max(viewport,
     minimum)`. Measured in the running app, ADMET expanded at the 280 px
     panel minimum: section minimum 272 against a 256 px viewport, every
     widget laid out 14 px past the right edge, every visual line losing
     its last character. `_add_wide_row`'s own docstring carried the same
     over-claim -- "nothing needs to be forced wide now, so nothing can
     overflow".

  4. `_ElidingLabel` -- a form-row label that may be narrower than its
     text, for the form's label column, `_add_wide_row`'s caption and
     (since the FAILED-descriptor work) the VALUE column too. Word wrap stays OFF (a wrapped caption would be
     height-for-width and would undo parts 1 to 3); only the width
     DEMAND is capped, and the cap is derived from the room available so
     a wide panel still shows the full string.

     `property_panel.rendered_overflow` is the oracle for it.
     **`horizontalScrollBar().maximum() == 0` is not** -- that assertion
     was in the suite throughout, on every platform, and passed while the
     app clipped.

  Measured in the running app, Identity section with one report row,
  panel at 280 px:

        level                  before        after
        report row container   14 of 144     172 ok
        section content        94 of 206     249 ok
        CollapsibleSection    113 of 225     268 ok
        the value's WIDTH      152 px        238 px  (full width)

  Verified on screen as well as in the numbers: six lines, nothing
  truncated, the Naming section below it rather than through it. Suite
  3504 passed.

  **The old account follows. Read it before touching this again.**

  Measured IN THE RUNNING APP with `OPENCHEM_INSTRUMENT_PANEL=1`
  (`property_panel._dump_panel_metrics`), which is the only measurement
  here that describes the panel a user sees:

        row                       width  height  sizeHint  minSizeH  hasHfW  hfw
        Elemental Analysis (row)    238      14        96       144    True  112
            inside -> QLabel        152      14        96       112    True  112
        mol_wt -> QLabel            173      16        16        16   False   -1

  **THE STARVATION IS AT THE SECTION, NOT THE FIELD.** Every number in
  that table is correct and none of it is the bug. One level up:

        section          height  minSizeH  content h  content m  form min
        identity            113       225         94        206       166
        physicochemical     109       109         90         90        82

  The Identity section is given 113 px while asking 225, its content 94
  of the 206 it asks for, and the form then shares that shortfall out
  among its rows. `form min` 166 is exactly right -- `formula` 16 +
  report row 144 + spacing 6 -- and is simply not honoured.

  **The tell had been sitting in the log for a session.** In the dump
  taken BEFORE the report row exists, `formula` is 16 px tall; in the one
  after, it is 14. Nothing about a report row can shorten an unrelated
  scalar row -- only a container short of space can, by shrinking
  everything inside it. Compare the two dumps before theorising about the
  field.

  **The mechanism: a vertical `QBoxLayout` holding a height-for-width
  item uses that item's `heightForWidth` IN PLACE OF its minimum**, and
  one `WrappedLabel` anywhere inside makes every ancestor layout
  height-for-width carrying. Asked directly, the container's own layout
  item says so:

        item CollapsibleSection  geom_h=113  minSize=225  hfw=75

  225 is right and unused. 75 is the height the section needed BEFORE the
  report row's text arrived. `physicochemical` is fine for the reason
  this predicts -- it holds only plain labels, so its minimum and its
  `heightForWidth` agree at 109 and there is nothing to substitute.

  **THREE DIAGNOSES HAVE BEEN PUBLISHED HERE AND ALL THREE WERE WRONG.**
  First "the height-for-width chain does not survive the container" -- it
  survives. Then "the cause is width, not height" -- that came from an
  out-of-app harness and the app contradicts it. Then "`QFormLayout`
  ignores the field's minimum" -- it does not; the form never had the
  space to give.

  **Six fixes, each falsified by measurement rather than by argument:**

  1. Delegating height-for-width from the container. No change.
  2. Removing the container, button on its own row. Rows overlapped.
  3. "Details..." as a link in rich text. Still one line.
  4. Moving the button into the label column. The harness showed full
     parity with an alert row; the app still truncated.
  5. `heightForWidth` on `CollapsibleSection`. Never consulted --
     `QWidgetItem.heightForWidth` routes through the widget's LAYOUT and
     only falls back to the widget's own virtual when it has none.
     Measured: the item answered 75 while the widget answered 215.
  6. `heightForWidth` on the section's layout, floored at
     `minimumSize()`. It IS consulted, and it cannot help. Traced at the
     deciding call: `natural=75 floor=75`. The layout's cached geometry
     is stale during the pass that assigns the height and fresh
     immediately afterwards, so a floor read from it is stale in exactly
     the same way.

  **A relayout is NOT the answer, and this was tested properly.**
  Invalidating every layout in the panel, pumping the queue to
  completion and calling `activate()` on each leaves the section at 113.
  An earlier version of that probe pumped `processEvents()` once, which
  cannot tell "the relayout does not help" from "the relayout never
  finished" -- do not accept a single pump as an arm.

  **ONE LEVER WORKS AND IT IS NOT SUFFICIENT.** An explicit
  `setMinimumHeight` on the section survives the substitution, and fixes
  every number: section 225/225, report row 14 px -> 112, `formula`
  14 -> 16. But the parent layout still positions the SIBLINGS from the
  stale 75, so the section paints straight over the Naming, Charge and
  LogP headers below it. Confirmed by forcing a repaint and
  re-screenshotting -- it is a real overlap, not stale paint, and it is
  the same failure mode as fix 2 above. An overlap is worse than a
  truncation, so this was reverted rather than shipped.

  Two further fixes were built on that lever and BOTH still overlap:

  7. explicit minimum + `parent.layout().invalidate()`;
  8. the same plus an immediate `parent.layout().activate()`.

  **SO THE MINIMUM CAN NEVER WIN, AND THAT IS THE ANSWER TO "WHY IS THE
  HEIGHT-FOR-WIDTH STALE".** `QBoxLayout::setGeometry` assigns
  `a[i].sizeHint = a[i].minimumSize = item->heightForWidth(width)` for
  every height-for-width item before it distributes space. The minimum is
  not consulted, ignored or lost -- it is OVERWRITTEN. An explicit
  `minimumHeight` changes the widget's own size (which is why the rows
  render) without changing its ALLOCATION, and a widget larger than its
  allocation is exactly an overlap. No amount of invalidating,
  activating or re-pumping changes that, because nothing there is stale
  in the sense that a refresh would fix.

  **`physicochemical` is the control that proves it.** It holds only
  plain labels, so nothing in it is height-for-width, no substitution
  happens, its minimum is used, and it has never once misrendered.

  So a fix has to make `heightForWidth` itself correct at the moment the
  parent lays out, or take the report row out of the height-for-width
  chain so the section behaves like `physicochemical`. The root of the
  inconsistency is that **`WrappedLabel.minimumSizeHint()` computes a
  height from `self.width()` -- a layout OUTPUT used as a layout INPUT**,
  so every cached minimum in the chain is a function of whatever width a
  previous pass happened to assign. It is wrong in both directions at
  once, measured in the same dump: at the ROW, `minSizeH` 144 is the
  stale one and `hfw` 112 is right (112 is what the row rendered at when
  it worked); at the SECTION, `minSize` 225 is right and `hfw` 75 is
  stale.

  **THE CAUSE IS NOW PROVEN, BY REMOVING IT.** That candidate was built
  -- `ExplicitHeightLabel`, a wrapped label that states a fixed height
  and clears its height-for-width flag -- and it was not enough on its
  own, because **`QFormLayout`'s `WrapLongRows` policy makes the FORM
  height-for-width carrying whatever its children are.** Whether a row
  wraps depends on the width, so the form's height does too. With both
  the label and that policy changed, nothing in the chain offers a
  height-for-width, and every level comes right at once:

        level                 with WrapLongRows      without
        report row container    3 of 144 px          144 ok
        section content        56 of 206             206 ok
        CollapsibleSection     75 of 225             225 ok
        sections container    990 ok                 990 ok

  Confirmed on screen as well as in the numbers: the value renders in
  full and the Naming section sits below it rather than through it.

  **IT IS NOT SHIPPED, AND THE REASON IS A TRADE ALEX SHOULD MAKE.**
  Turning off `WrapLongRows` takes the full-width treatment away from
  every long value in the panel -- Elemental Analysis renders in 9 lines
  where 6 would fit -- and it fails five guards in
  `tests/test_property_panel_long_values.py`, one of them substantively:
  at 170 px the panel scrolls SIDEWAYS, which this file already calls
  worse than the wrapping it replaced. So it swaps one documented
  behaviour for another rather than fixing both.

  **CORRECTION, 2026-09-10: those five guards no longer exist.** Stage 2c
  removed the spanning row they were written against, so the trade above
  cannot be re-run as stated. The question it was about did not go away --
  it moved to the results reader, which is now the only surface in the
  application that renders a long value, and
  `tests/test_results_dock.py::test_a_long_reason_in_the_reader_does_not_widen_the_window`
  is what holds it there. Measured at the move: a 275-character refusal
  leaves the window minimum at 1024 and the Results dock minimum at 182,
  identical to empty.

  Three options were weighed and the third was built -- it is the one
  described at the top of this entry. The other two are recorded because
  each is a trap that looks like a fix:

  1. Leave it. Long values get the full width; report rows truncate.
  2. `ExplicitHeightLabel` + `DontWrapRows` ALONE. Nothing truncates, and
     long values lose the full width because nothing replaces the wrap --
     they render in 9 lines where 6 fit, and the panel scrolls sideways
     below ~200 px. Five guards fail. This is option 3 with its third
     part missing, and it is why `_add_wide_row` exists.

  **A `WrappedLabel` ANYWHERE in a section puts the height-for-width
  back and the substitution with it**, so the migration had to include
  alert rows, result rows, the hint labels and `fact_view`'s `_FactRow`.
  Half a migration leaves any section that mixes the two broken exactly
  as before. `test_no_layout_in_a_section_offers_a_height_for_width`
  walks every expanded section's three layers and is the guard on that;
  it fails if a `WrappedLabel` comes back.

  One Qt fact worth keeping regardless, which cost a run on its own:
  **`QLabelPrivate::updateLabel()` re-derives the size policy's
  height-for-width flag from the word-wrap flag on every label update**,
  so clearing it in `__init__` is undone by the first `setText`:

        after __init__ sequence   False
        after setText             True

  Clearing it once made things WORSE than not trying -- the label held a
  correct fixed height while the chain stayed height-for-width carrying,
  so the section collapsed to 75 px and crushed its rows to 3 px each,
  against 14 before.

  **DO NOT TRUST AN OUT-OF-APP HARNESS FOR THIS PANEL.** It said there
  was no clipping while the app clipped, no horizontal scrollbar while
  the app had one, and a full-width label while the app truncated. Use
  the env var.

  Two measurement traps paid for here, both general:

  - **A scroll area's content gets its VIEWPORT width, not the widget's.**
    The panel minimum was first derived against a section short enough
    not to scroll; the real panel always has a vertical scrollbar, which
    takes 24 px. Shipped at 240 it produced exactly the horizontal
    scrollbar the constant exists to prevent -- a panel that scrolls
    sideways being worse than one that wraps.
  - **The suite's `QT_QPA_PLATFORM=offscreen` uses a different font.** The
    same line needs 187 px on the platform a user sees and 420 px
    offscreen, so a "renders in six lines" assertion measures the test
    environment. `tests/test_property_panel_long_values.py` asserted the
    WRAP instead, which is font-independent. Note it did NOT catch the
    240 px case -- the live check did, and that gap is why the panel
    minimum needs re-checking in the app rather than in the suite.
    (2026-09-10: the wrap assertions went with the spanning row in 2c; the
    font-independence REASONING is what survives, and the converted
    reader test sizes from the viewport for exactly this reason.)

  The in-process probe that once said "ok" was CIRCULAR and must not be
  repeated: it compared each label's `height()` against its own
  `minimumSizeHint()`, which `WrappedLabel` computes FROM its width, so
  an under-reporting hint passes while the text is cut off.

  Four more traps paid for while measuring this, all general:

  - **ASK THE LAYOUT ITEM, NOT THE WIDGET.** A layout consults
    `QLayoutItem`, and the two disagree here: the item answered
    `heightForWidth` 75 where the widget answered 215. Every recorded
    measurement before this one printed the widget's numbers, which is
    why the field looked guilty for three diagnoses running.
  - **An unparented widget is a WINDOW, so `QWidgetItem` treats it as
    empty** and answers `hasHeightForWidth() == False` and
    `heightForWidth() == -1` whatever the widget overrides. One probe
    "proved" the virtual is never called purely because of this. Parent
    the widget before asking a layout question about it.
  - **`awk`-ing the log for "the second dump" reads across SESSIONS.**
    The log is append-only and holds every run, so a naive filter
    silently mixed a fixed session with an old broken one and produced
    one wrong verdict about a fix. Cut from the last
    `session started` banner every time.
  - **A screenshot is not a repaint.** The first look at the working
    lever showed text over the sections below it, which could equally
    have been stale paint. Scrolling the panel and re-capturing is what
    made it a finding.

  The Details buttons are NOT implicated: the app shows one per report
  row, correctly bound, exactly as the code intends.
- **SETTLED** -- conformer generation returned implausibly few. A morphine
  derivative (C19H23NO3) gave "Kept 2 distinct conformer(s) of 10
  embedded", and 3 on an earlier run. `benchmarks/conformers/` is the
  regression check that did not exist; the same molecule now returns
  10-14 across five seeds against a reference lower bound of 12.

  **The de-duplication threshold was the suspect and was not the
  cause.** 0.5 Å was calibrated on butane, whose pairwise RMSDs are
  genuinely bimodal -- "below 0.5 or at 0.66, nothing between". That
  bimodality is a property of butane. Ethylmorphine's are a continuum,
  so no threshold works: 0.35 saves cyclohexane's twist-boat (which 0.5
  merges, calling a textbook two-conformer molecule rigid) and breaks
  ethanol and butane. **Every purely geometric criterion tested failed
  the validation set**, all-atom RMSD included.

  **Both geometric measures are blind to what these molecules do.** On a
  fused polycyclic a ring puckers through >100 degrees while the heavy
  atoms barely move -- 100 of 108 vetoed pairs had a torsion beyond 60
  degrees while sitting under both cut-offs (RMSD 0.207-0.496, TFD
  0.008-0.072 against a literature cut of 0.2). An energy term breaks
  the tie, strictly as a **merge veto**: it declines to merge on
  insufficient evidence and never claims two structures ARE different
  conformers. Below 0.15 Å it is not consulted at all, because ~2% of
  2H-azirine embeddings converge to a distorted minimum 10.7 kcal/mol up
  (C=N stretched to 1.339 Å) and an energy gap must not promote a
  bond-length artefact to a conformer. An energy CEILING was measured as
  the alternative and cannot work -- that artefact sits inside
  ethylmorphine's genuine 17.9 kcal/mol span.

  Two secondary defects fixed alongside: `MMFFOptimizeMolecule` ran at
  RDKit's default 200 iterations with its return code discarded (1 in 10
  embeddings did not converge and sat 3.67 kcal/mol high while being
  ranked as "lowest in energy"), and the dialog's "Number of conformers"
  was passed to the EMBEDDER, so 10 requested meant 10 random attempts.

  **This is not solved, and `SCIENTIFIC_LIMITATIONS.md` says so.** It is
  the best-performing heuristic on eleven molecules, half of whose
  references are computational lower bounds.
- **SETTLED** -- the ADMET calculator "produced nothing". **It produced
  everything, off the bottom of the screen.** This entry used to say the
  first question was whether the sidecar was being found; it was found,
  and asking that first is what kept the answer hidden.

  Checked in order, each measured rather than assumed:

        the sidecar interpreter is configured      yes
        running admet_runner.py by hand            exit 0, 104 columns
        the tier filter matches the columns        10/10, 17/17, 39/39
        the interpreter path reaches the calculator yes -- bootstrap
                                                   binds it per call
        the calculator through the REAL registry   COMPLETED, 12 lines
        the app log after a run in the GUI         nothing at all

  That last line is the one that misleads: only a FAILURE logs, so an
  empty log means "no exception", not "never ran". Sampling for the
  subprocess DURING a run showed it spawning normally. The row was there
  the whole time -- scrolling the panel down found
  `hERG blockade: 0.82` sitting in the ADMET section (then headed
  "ADMET / Toxicity", and one of twenty-six -- both since changed, see
  `docs/NAVIGATION_AUDIT.md`), collapsed by default and near the bottom
  of a ~1000 px content area behind a 372 px viewport.

  **The real defect is an asymmetry in how results announce
  themselves.** Four of the six result shapes already answer a button
  press unmissably -- a per-atom dataset, a spectrum, a structure set and
  a pH curve each open a dialog when they match
  `_pending_calculator_id`. The two that render INLINE, an alert and a
  report, had no such handling, so the more a result had to say the
  better it was hidden. `PropertyPanel._reveal` expands the section and
  scrolls the row to the top of the viewport; a result nobody asked for
  (a batch run leaves `_pending_calculator_id` unset, deliberately) does
  not move the view.

  Two things measured while fixing it, both worth keeping:

  - **`ensureWidgetVisible` moves BOTH axes.** A row a little wider than
    the viewport made the panel scroll sideways, leaving every label
    clipped on its left edge ("bb_permeant", "unctional Groups") --
    the failure this file already calls worse than the one being fixed.
    Setting the vertical bar alone cannot do that.
  - **It also scrolls the MINIMUM distance, against a height that is not
    settled.** An `ExplicitHeightLabel` fixes its height from its width
    during the layout pass, so just after a row is added it is still
    short, and the caption arrived flush against the bottom edge with the
    values below the fold -- the same invisibility, one step smaller.
    Anchoring the row's TOP does not depend on its final height, so it is
    right whenever it runs.

  Guards: `test_an_explicitly_run_calculator_is_FOCUSED_in_the_reader` and
  `test_a_result_nobody_asked_for_does_not_move_the_reader`. Both
  mutation-tested, including against the `ensureWidgetVisible` version.

  **2026-09-10: the scroll became a focus.** 2c leaves the two inline
  kinds with no row to scroll to, so the request is answered where the
  result now is -- the reader, focused by `report_id`, which also records
  the position so a reader opened afterwards is already on it. It
  deliberately does NOT reveal the reader: whether Results is on screen is
  a layout question, and a press in one panel is not consent to rearrange
  another.
- **DECISION** -- a derived IUPAC name that fails its OPSIN round trip
  stays WITHHELD. This was open as "worth deciding whether to show the
  withheld name marked as unverified rather than nothing at all", on the
  strength of a morphine derivative reporting "A name was derived but did
  not parse back to this structure, so it is being withheld". Measured
  before deciding, and both halves of the measurement mattered.

  **The reported symptom reproduces on the drawing path, not on SMILES.**
  Morphine, codeine and ethylmorphine from `MolFromSmiles` return
  `RoundTrip.MATCH`. The same structures through `ChemistryEngine.mol_from_model`
  (Ketcher molblock, `removeHs=False`) used to return `TAUTOMER`: the drawing
  carries explicit hydrogen atoms on stereo carbons, OPSIN's parse does not,
  canonical SMILES differ, and equal InChI was read as a tautomer. Measured
  2026-11-14 on 6-monoacetylmorphine (27 atoms vs 24) and 6-monoethylmorphine
  (26 vs 23); `RemoveHs` makes the SMILES equal. The compare now strips
  explicit H before MATCH / skeleton, so those drawings are MATCH; metformin
  is still TAUTOMER. The earlier write-up that "ethylmorphine all return MATCH"
  was the SMILES path only.

  **`MISMATCH` fires once in 181 molecules and that once is real.** Over
  `benchmarks/naming/corpus.json`: 180 MATCH, 1 MISMATCH, and the one is
  metformin -- already carried in ROADMAP.md as a known
  `gate_disagreement` where the canonical SMILES and the InChIKey disagree
  over a tautomer. That is exactly the case withholding exists for, so the
  behaviour is correct as built.

  The near miss is worth keeping: `verify_name_round_trip` reaches
  `MISMATCH` from THREE places and only one of them is evidence against
  the name -- OPSIN failing to parse our name, and RDKit failing to build
  OPSIN's SMILES, are both the CHECKER failing rather than the name being
  wrong, and the enum already draws that line one case over (`UNVERIFIED`
  is commented "Honestly different from a failure"). Splitting them was
  designed and then NOT built, because the corpus scan showed **zero**
  molecules reach either checker-failed path: it would have been a branch
  shipped, documented, and never once run. The conflation is recorded on
  the function and its three paths are held apart by tests using
  controlled dependency failures, so the split stays cheap if a real case
  ever appears. **It did, on 2026-09-19** (naming round 5): the book's
  "N1,N2-bis(cyanomethyl)oxamide (PIN)" is a name OPSIN cannot parse, and it
  was withheld as wrong. Both checker-failed paths now return
  `RoundTrip.PARSER_FAILED`, shown with an "unverified" note; only a real
  skeleton disagreement is `MISMATCH` and withheld.

  **AMENDED 2026-09-21 (naming round 8): a disagreement that is ONLY a
  tautomer is no longer `MISMATCH`.** The paragraph above called metformin
  "exactly the case withholding exists for". That was measured on the one
  corpus row, and it undercounted what a tautomer disagreement costs: every
  biguanide drawn with the double bond into the bridging nitrogen (PubChem's
  own metformin, `CN(C)C(=N)N=C(N)N`, and proguanil) got the RIGHT PIN and no
  name at all, because the PIN reads back as the other tautomer. IUPAC names do
  not fix amidine, guanidine or amide/imidic-acid hydrogens, and standard
  InChI, whose mobile-hydrogen layer is what "the same compound" means across
  tautomers, calls the pair equal. `RoundTrip.TAUTOMER` is that case, SHOWN
  with a note, the way `STEREO_OMITTED` is. Everything else is unchanged:
  a different skeleton, charge or protonation state, or stereo layer gives a
  different InChI and stays `MISMATCH` (four controls in
  `tests/test_naming_providers.py`), and a structure InChI cannot write is
  never called the same. The decision that a real mismatch stays withheld
  stands, and the source-text guard for it is untouched.

  IUPAC Locants on the same molecule DOES work (18 of 23 atoms numbered,
  rendered in the Calculator Inspector with both depictions).
- **DECISION** -- a calculation cannot be ADDRESSED to a crystal.
  `CalculationRequest` carries a `molecule_uuid` and nothing else, which
  makes the mistake unrepresentable rather than merely discouraged;
  `CalculatorDefinition.applies_to` describes the intent alongside it. If
  that field ever becomes a `structure_uuid`, every calculator's
  declaration becomes load-bearing at runtime and
  `test_a_calculation_cannot_even_be_ADDRESSED_to_a_crystal` is the place
  that says so.
  - **AND IT HELD THE FIRST TIME SOMETHING NEEDED IT (2026-09-16).** EQeq
    partial charges are a real calculation about a periodic solid, and the
    pre-registration for them expected to register a calculator declaring
    `CRYSTAL`. It could not: this decision is why. So they ship as a section of
    `chem/crystal_report.py`, where the powder pattern already lives, and the
    inapplicable list is unchanged -- now asserted rather than assumed. The
    decision was a constraint that pointed at the right design, not an
    obstacle: see amendment 4-A2 of
    `benchmarks/charges/periodic/calculator_preregistration.md`.
- **SETTLED** -- `examples/plugins/reaction_templates_plugin/` registers
  templates through `context.reactions`. This was OPEN as "the namespace
  and its rollback are covered by tests including an end-to-end one, but
  the third-party story would be more convincing with an `examples/`
  plugin that actually registers a template."

  **CHOOSING THE TEMPLATES WAS THE INTERESTING PART.** The obvious three
  were Fischer esterification, amide formation and an oxidation -- and
  `reaction_templates.json` already ships the first two. That is wrong
  twice: a plugin re-registering chemistry the app already has
  demonstrates nothing worth copying, and `RDKitTemplateProvider`
  de-duplicates products across templates in file-then-registered order,
  so the bundled rule reaches the answer first and the example's own
  template never appears in the output. The test caught it as "the
  product is not attributed to reaction_templates_plugin" -- an example
  whose contribution is invisible is not one. It ships alcohol oxidation,
  nitro reduction and a Williamson ether synthesis instead, none of them
  bundled.

  The guard applies every template to a declared substrate through the
  real `RDKitTemplateProvider` and asserts the product, because a SMARTS
  that parses cleanly and matches NOTHING would pass a registration-only
  check while being a worked example of failure.
- **OPEN, cause unknown** -- the 3D viewer rendered a black half-height
  canvas in 3 of 5 and then 4 of 5 cold launches, then went 9 of 9 and 5
  of 5 clean with no relevant change. **No cause was established and the
  sizing fixes are not claimed to be one.** Recorded here rather than
  quietly forgotten: if it returns, `spikes/crystallography/`
  `render_reproducibility.ps1` is the harness, and CLAUDE.md carries the
  measurement trap that made the first attempt worthless (a black canvas
  scores as heavily INKED, so a failed render read as a success).
- **SETTLED** -- `DockingPoseModel.metadata` carries SEVEN interaction
  types, not two. This entry read "**OPEN** ... a heavy-atom-distance
  heuristic only — pharmacophore/hydrophobic contact detection is a real
  gap" while `chem/pose_analysis.py`'s `extended_interactions` was already
  returning hydrophobic contacts, salt bridges, pi-stacking, cation-pi and
  metal coordination alongside the original H-bonds and clashes.

  It was stale in a way worth recording: ROADMAP.md had ALREADY corrected
  the identical claim ("hydrophobic/pi-stacking/cation-pi/salt-bridge/metal
  contact detection all shipped (seven interaction types now)"), so the two
  documents contradicted each other outright, and the one a reader is more
  likely to trust for implementation detail was the wrong one.

  The H-bond geometry is still deliberately a heavy-atom-distance
  heuristic rather than a donor-H...acceptor angle -- the receptor has no
  experimental hydrogen positions to compute a real angle from, which is a
  DECISION recorded in `pose_analysis.py` and not a gap.
- **SETTLED** -- Vina and ORCA execution are verified against real installed
  backends** (issue #2): a real `vina_1.2.7_win.exe` and a real ORCA 6.1.1
  install were pointed at end-to-end through `DockingPanel`/
  `QuantumChemistryPanel` — real docking poses, and real single-point/
  geometry-optimization/opt+freq ORCA results including thermochemistry.
  `PythonVinaEngine`'s exact method sequence is still unverified (no `vina`
  Python wheel on Windows; `ExecutableVinaEngine` is what actually ran and
  is confirmed correct). Three real bugs surfaced only by this live testing,
  all fixed:
  - `ChemistryEngine.mol_from_molblock` used RDKit's default `removeHs=True`,
    which silently discards a conformer's explicit hydrogen *positions* on
    every round-trip (folded into implicit H-count on the heavy atom) — for
    water this sent ORCA a bare oxygen atom instead of H2O, computing a
    plausible-looking but chemically wrong energy with no error at all. Now
    `removeHs=False`.
  - `QuantumChemistryPanel._on_run_clicked` accepted a molecule with no 3D
    conformer, falling back to its 2D-editor molblock — which, combined with
    the bug above, is how the wrong-energy case above was reached in the
    first place. Now refuses ("Generate a 3D conformer first") without one,
    mirroring `DockingPanel`'s equivalent guard.
  - `QuantumChemistryService._on_finished` could read `job.stdout_chunks`
    before Qt delivered the QProcess's last `readyReadStandardOutput` signal
    for output written right as the process exited — intermittently missing
    a long job's final result block even though the identical input
    completed correctly when run directly. Now drains any remaining
    buffered bytes before parsing.
  - Not a code bug, but worth recording: ORCA fails at startup
    ("aborting the run") if its own *install* directory contains a space —
    it spawns sibling helper binaries (`orca_startup`, etc.) with an
    unquoted path internally. Distinct from the scratch/working directory
    space requirement already noted above, which was already handled
    correctly.

- **SETTLED** -- `benchmarks/uvvis/`'s reference data is fully sourced, and
  the number that was in doubt turned out to be the one already there.

  This was OPEN as "two values nobody has sourced, and one of them decides
  that benchmark's own verdict" -- benzene's ¹E₁ᵤ oscillator strength
  (ROADMAP carried ≈0.9 with no citation; a web summary attributed **1.25**
  to the CASPT2 benzene study) and pyridine's transition energies.

  **THE 1.25 WAS NEVER IN THAT PAPER.** Reading Lorentzon, Malmqvist,
  Fülscher and Roos (Theor. Chim. Acta 91 (1995) 91-108,
  doi:10.1007/BF01113865), the string does not occur: it says the
  experimental values are "scattered in the range 0.6-1.05", that its own
  graphical integration gives **0.80**, and that the 0.80 *includes the
  A₂ᵤ Rydberg band*. Declining to write 1.25 into the reference on a search
  summary is the only reason this did not become a wrong number with a
  citation attached to it -- which is worse than an unsourced one, because
  it stops looking like a question.

  **Bolovinos et al.** (J. Mol. Spectrosc. 103 (1984) 240-256,
  doi:10.1016/0022-2852(84)90051-1) supplies the direct absolute
  measurements, and everything now scores:

      benzene   1B2u  f = 0.0013     1B1u  f = 0.090   1E1u  f = 0.90
      pyridine  n->pi* 4.59 eV f = 0.003     B2u-like 4.99 eV f = 0.029
                B1u-like 6.38 eV f = 0.085   E1u-like 7.22 eV f = 0.90

  So **ROADMAP's uncited ≈0.9 was right all along**, and benzene's ¹E₁ᵤ
  intensity is a real FAIL at 2.13-2.23x rather than an unscorable.

  Three things the papers settled that were previously decided on reasoning
  alone, all of which held:

  - **Summing the split components is right.** Bolovinos reports pyridine's
    E₁ᵤ-derived bands "do not show any splitting due to the lifting of the
    ¹E₁ᵤ degeneracy" -- experiment sees ONE band where the computation
    resolves two, which is exactly what `require_degenerate: false` encodes.
  - **Pyridine's strong band is 7.22 eV, not the ~7.0 that was guessed.**
    That moved its error from +1.04..+1.27 to +0.82..+1.05, i.e. onto
    benzene's +0.84..+1.10 rather than merely near it.
  - **1B1u is measured at f = 0.090 and the computation is still right to
    return 0.** It is forbidden in D6h and borrows intensity vibronically,
    which a vertical calculation cannot produce; the criterion stays "must
    come back dark" and the measurement is recorded beside it rather than
    scored against.

  The one band the computation gets too WEAK is pyridine's B1u-like, at
  0.26-0.36x of measured. Everything else it overestimates.

- **SETTLED (2026-10-05)** -- the Windows dispose-crash fix was measured twice and the effect is
  inconclusive; nothing further is planned. The WINDOWS suite crashed (access violation, no FAILED
  lines) on about half of master's pushes. Classified from the 17 crashed Windows runs of
  2026-09-26..10-04, nine died at `conftest.dispose`'s flush and the last four on master and PRs
  died on `test_result_presentation.py::test_one_dataset_renders_at_one_precision_everywhere`
  (shard 2, 82-83%), disposing a `CalculatorInspectorDialog` whose 3D viewer is a `QWebEngineView`
  still loading; `dispose` now stops, deletes and flushes every web view under the widget first
  (#197, `tests/test_dispose_helper.py`). `windows-crash-rate.yml` samples one shard N times per
  arm with no retry against the same tree with the fix reverted, and `benchmarks/windows_crash/`
  holds the records: **run 2 (shard 2, pre-registered, n=15 per arm) was inconclusive** (0/15
  crashed with the fix, 2/15 without, one of them at the fix's own target; Fisher p = 0.48), so a
  difference of that size was not detectable and the fix is neither shown to work nor shown not to.
  What the runs did show is a larger, unrelated problem: about half of shard 1's legs crash at 4-8%
  of the run (about 80 s in) with no frame outside pytest, which #197 does not touch. **That crash was
  then bisected and identified** (`benchmarks/windows_crash/`): it needs `test_calculator_inspector_structure.py`
  to run after a few earlier files (about 14% of attempts on that window, 0 alone), is not GPU/GL related,
  and is a null read in `shiboken6`'s `BindingManager::releaseWrapper` that **depends on the PySide6 version**
  (pre-registered confirmation: 6.9.3 1/100, locked 6.11.1 8/100, p = 0.035; present from 6.10.0). The
  locked version has not been changed, and **a downgrade is not a fix**: a full-suite check on 6.9.3 crashed
  in 8 of 8 whole-shard legs (the locked version 2 of 8), at other places, inside the application's own
  `eventFilter` overrides (the same stale-wrapper family, seen far more often on that version). This is the
  WINDOWS suite, so the Linux decision below does not apply to it.
- **DECISION** -- the Linux CI suite crashes part-way through, and the
  investigation is CLOSED rather than solved. Measured 2026-09-12 from
  each leg's own `leg.json` rather than from annotations: **8 of the last
  8 legs crashed**, across four victim files, at these depths of 7844:

      6621, 6628, 6642          84.4-84.7%   test_rotation_transaction.py
      4422, 4426, 4429, 4430    56.4-56.5%   test_nmr_view_dialog.py
      408                        5.2%        test_batch_panel.py

  **The 5.2% leg is a mode, not an outlier to smooth away.** PR #92's own
  Linux leg died at 444 tests (5.6%) in the same file, so it has been
  observed twice. This entry's first draft called the range "56-84%" and
  dropped it -- the tightening-past-the-data this repository already has
  an entry about, committed into the one condition below meant to prevent
  an over-reaction, where it would have made a 5% leg read as TRIPPING
  condition 3 and triggered a false reopen. The precise wording is *a known Linux CI
  test-harness failure, currently accepted because this application ships
  Windows-only and a dozen-plus sessions produced no fix* -- it is **not**
  a claim that the crash has been shown harmless, and the crash frame
  having moved into `gc.collect()` does not establish the harness as the
  cause. What the chase produced: one null (`4edbd46`, 40 legs, the
  disposal flush is not the cause) and three of its own claims refuted
  (`4e36903`, `4d38238`, `502ecd3`).
  **The job itself STAYS**, because it earned its place: it found three
  tests that were testing nothing (`cdb923e`), a file leaking all 26 of
  its panels (`12aff89`), and a Windows-only Open Babel data-dir defect
  where Linux was the correct platform (`9e302e4`, `a4af90e`). It also
  runs concurrently with the Windows job, so it adds no wall clock to a PR.
  **Three conditions reopen it, and curiosity is not one:** (1) the same
  failure mode in the **Windows** suite under its SHIPPED configuration --
  an experimental arm does not count, and `tests/conftest.py`'s collect
  arms crash it deliberately; (2) a real Linux **application** failure
  reproduced, as opposed to a test-harness one; (3) the depth
  distribution above shifting materially DOWNWARD -- a new mode below the
  ~5% one, or the 56% and 84% clusters collapsing towards it -- which is
  the point at which the job stops giving the cross-platform signal it
  exists for. A leg landing in any of the three recorded modes is not
  that, however early the lowest of them looks.

- Bond gestures: **built** (2026-09-24 and 2026-09-25). Hover and press 1/2/3 (`interceptBondOrderKeys`, `ChemistryEngine.edit_bond`,
  `benchmarks/visual/bond_order_keys.json`) and click-to-cycle (`interceptBondClick`, `benchmarks/visual/bond_click_cycle.json`), both in
  `tools/ketcher-host/src/main.jsx` and both ending in the same page -> bridge -> `edit_bond` -> `EditStructureCommand` chain, so a click is
  one undo entry with the number keys' refusals (aromatic, query, wedge, a broken valence). Ketcher has no handler for a number over a bond
  (measured, `benchmarks/visual/ketcher_hover_keys.json`), so neither gesture was native. **Click-to-cycle is OFF by default** (Settings >
  Drawing): in the Select tool a click on a bond SELECTS it and cycling takes that away. It acts in the Select tool and in ANY atom tool (matched by
  class-name prefix; added 2026-10-05 because the point of the gesture is to keep an element armed and fix bonds without going back to the
  toolbar), on a left click that did not move, with no modifier, on a bond with no atom under the pointer; a bond that is not single, double
  or triple is left alone. In an atom tool the press is WITHHELD from Ketcher (and its release and click): measured, with the
  atom tool armed a click on a bond is not inert, and without withholding it the bond edit does not stick. A hover can be produced from automation (`editor.hover(editor.findItem(...))`), which is what makes both
  gestures regression-testable through `OPENCHEM_DRIVE`.

- **DECISION** -- a coordinate-only edit recomputes every result, because the drawing's fingerprint hashes the
  raw molblock. Dragging an atom therefore recomputes results that cannot have changed. The plan gated a
  constitution fingerprint (calculators that ignore coordinates keyed on the structure, not its layout) on the
  profiler showing coordinate-only edits to be a large share of the cost, and it does not: after the pause a
  whole burst is ONE fan-out of about 50 results, and the longest the event loop is blocked is 93 ms
  (`benchmarks/visual/README.md`, "after" rows), so a drag costs one background recomputation, not one per
  mouse-move. Building it would also need a canonicalisation that still moves with stereo (a wedge drag
  changes the structure), which is the risk the saving does not pay for. Revisit if a slow provider becomes
  automatic.

- **DECISION** -- recomputation is not demand-driven: every automatic provider runs after each pause whether or
  not a panel is showing its result. The plan sketched a provider-to-consumer registry, with a consumer's
  visibility change as its own trigger. The same measurements answer it: one fan-out per pause and a 93 ms
  worst block leave nothing to save that a user could feel, and the registry would put a second source of
  truth for "who reads this" beside the panels. Revisit when an automatic provider is slow enough to matter
  (the Solubility AqSolDB comparison, about 5 minutes, is a manual calculator and does not count).

- **SETTLED 2026-10-05** -- the Thermophysical chip says a structure is outside Joback's groups before it is run, through
  `CalculatorDefinition.preflight` (see the end of this entry). Original statement:
  the Thermophysical chip cannot say a structure is outside Joback's groups before it is run.
  Joback refuses any molecule with an atom no group covers (`UNCOVERED_ATOM`: a ring tertiary amine is one),
  which is why it refuses RDX, HMX and dinitrodiazetidine while running TNT, PETN and aspirin. It is hidden by
  default now, so the surprise of a "Not applicable" after running is confined to someone who turned it on.
  A pre-flight would call the same `fragment()` when the row is built and show the LIMIT chip, naming the
  atom, before any run. It needs a decision the code does not make for itself: a calculator would have to
  declare a cheap pre-flight hook, only one calculator has one, and the chip vocabulary is deliberately
  closed. Coverage would be worded with its denominator, never as a percentage of molecules.
  Decided: the hook exists and the vocabulary did not grow. A calculator declares `preflight(mol) -> reason`,
  which must be the code the calculator refuses with (Joback's is `fragment()` itself); the registry applies the
  calculator's scope first, so it sees the component a run would, and any exception means no claim. The chip uses
  the existing "Not applicable" word, disabled (there is no result to open), with the reason in its tooltip, and
  only while nothing has been run: a result always outranks it. Only Joback declares one.
- **SETTLED 2026-10-05** -- a result filed under another name had no chip (`nmr_database` files `nmr_13c`).
  `ResultRecorded` carries the producer, which no result does; the panel attributes by it
  (`_produced_results`), returns the filed SUMMARY (the raw result has no structure revision, and `status_of`
  would read it as Stale) and only while that entry is still this producer's result.
