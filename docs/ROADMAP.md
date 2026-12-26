# Roadmap

## Phase 1 — Application shell (in progress)
- [x] PySide6 `QMainWindow`, menu system, dockable panel layout
- [x] Project system (`ProjectModel` + `ProjectService`, `.ocsproj` JSON)
- [x] Settings (typed `QSettings` wrapper)
- [x] Session manager

## Phase 2 — Molecule editor + RDKit integration (in progress)
- [x] Embedded 2D editor (Ketcher, via `QWebEngineView`/`QWebChannel`, behind an `EditorBackend` interface)
- [x] RDKit integration (`ChemistryEngine`, canonicalization)
- [x] Live property panel (async `DescriptorService`, no manual refresh)
- [x] File import/export (MOL, MOL2, SDF, PDB, XYZ, CML, SMILES, InChI — RDKit first, Open Babel fallback)

## Phase 3 — 3D visualization
- [x] Conformer generation, geometry optimization (`ConformerService`, RDKit ETKDGv3 + MMFF94/UFF)
- [x] 3D viewer (3Dmol.js, via `QWebEngineView`/`QWebChannel`, behind a `ViewerBackend` interface)
- [x] Measurement tools (click two atoms for a distance readout, via `MeasurementService`)

## Phase 4 — Plugin architecture
- [x] Plugin interfaces (`openchem.plugins.interfaces`) — `Plugin`, `DescriptorProvider`,
      `ConformerProvider`, `PanelProvider`, `MenuProvider`, `Importer`, `Exporter`
- [x] Plugin discovery + loader (`PluginManager`, manifest-based metadata, dependency
      topological sort, transactional activate/rollback, decoupled from `MainWindow`
      via the `UIRegistry` protocol)
- [x] Plugin SDK docs (`PLUGIN_SDK.md`, plus a worked example at
      `examples/plugins/hello_plugin/`)
- [x] Hot loading (recursive `QFileSystemWatcher` + debounce, per-plugin enable/disable
      persisted in Settings)

## Phase 5 — AI assistant
- [x] Context-aware chemistry explanations (bundled `plugins/ai_assistant/` plugin,
      multi-provider — Anthropic, OpenAI, local/Ollama, plus a `ClaudeCLIProvider`
      added in Phase 7 for claude.ai subscription users (Pro/Max) with no separate
      Anthropic API key, driving a locally-logged-in `claude` CLI headless (`claude
      -p`, all tools disabled) — via a small `AIProvider` abstraction; context built
      purely from events, same pattern as `PropertyPanel`)
- [x] Workflow assistance via canned, pre-filled prompts ("Explain Selected Molecule",
      "Generate Molecule Report") — user still clicks Send, nothing fires over the
      network on its own
- [x] Documentation generation (the "report" prompt above, over the same chat pipeline)
- [x] Credential storage via a new `context.secrets` namespace (`PluginContext`), backed
      by the OS keychain (`keyring`), namespaced per-plugin
- [x] Constrained tool-calling loop (the assistant requesting safe read operations like
      SMARTS validation itself) — built in Phase 9.6, for `AnthropicProvider`/
      `OpenAICompatibleProvider` only (see there)
- [x] Response streaming — built in Phase 9.6, for `AnthropicProvider`/
      `OpenAICompatibleProvider`; `ClaudeCLIProvider` still shows a complete reply at
      once (its CLI invocation has no incremental-output mode this app uses)

## Phase 6 — Scientific extensions
Five largely independent sub-phases, built and verified in order (6.1-6.5).

- [x] 6.1 — PubChem / ChEMBL search (bundled `plugins/database_search/` plugin,
      `DatabaseSearchProvider` ABC generic over "a chemical database with a REST
      API" — `PubChemProvider`/`ChEMBLProvider` today, room for PDB/DrugBank/
      BindingDB/local later). Search results import as a new molecule via
      `context.molecules.add(...)`.
- [x] 6.2 — Reaction prediction (bundled `plugins/reaction_prediction/` plugin):
      `RDKitTemplateProvider` (deterministic, zero-config, bundled + user-data-dir
      reaction-SMARTS templates) and an optional `RemoteReactionAPIProvider`
      (documented default target: IBM RXN for Chemistry, kept genuinely
      configurable, not hardcoded — its exact request/response contract was not
      verified against a live account).
- [x] 6.3 — Mol*-based macromolecule/crystallography viewer: `MolStarViewerBackend`,
      a second `ViewerBackend` implementation (`src/openchem/ui/viewer_backend.py`)
      added as a sibling to 3Dmol.js's `Mol3DViewerBackend`, not a replacement —
      right tool for large biomolecular/PDB/crystal structures. New
      `MacromoleculeModel` domain type (deliberately not RDKit-Mol-backed) and
      "Import Macromolecule..." action.
- [x] 6.4 — Molecular docking via AutoDock Vina: `DockingProvider` ABC +
      `VinaDockingProvider`, receptor from a `MacromoleculeModel` (6.3), results
      rendered in the Mol* viewer alongside the receptor. Vina itself runs through
      a `VinaEngine` abstraction (`PythonVinaEngine` / `ExecutableVinaEngine`,
      auto-selected) after the `vina` PyPI package turned out to have no
      prebuilt Windows wheel.
- [x] 6.5 — ORCA quantum chemistry integration (single-point energy, geometry
      optimization, opt+freq thermochemistry): `QuantumEngineProvider` ABC +
      `OrcaQuantumEngineProvider`, run via `QuantumChemistryService` — the one
      service in this codebase using `QProcess` on the GUI thread instead of
      `QRunnable`/`QThreadPool`, for real cancellation and live-streamed output.
- [x] Receptor preparation for docking (pH-correct protonation, water/cofactor
      stripping, alternate-location filtering) — built in Phase 9.3, plus
      symmetry-copy removal and chain exclusion later.
- [x] **Missing-residue repair: spiked, measured, NOT shipped.** Carried for
      many phases as "the one docking gap, blocked on a dependency". All
      three assumptions were tested and only one held. The dependency is
      trivial now (PDBFixer: 3 packages, 125 MB, cp313 Windows wheels, no
      compiler). The gaps are not near binding sites — zero of 49 curated
      receptors have a chain break within 10 Å of their site, median 30.6 Å,
      and only 3 of 48 have incomplete side chains there. And the repair is
      a template-built prediction: rebuilding 4DAJ's missing side chains and
      comparing 374 atoms against the same residues observed in its sister
      chains gave a median deviation of 2.30 Å, 58% beyond 2.0 Å, worst
      8.9 Å on the LYS/ARG atoms that form salt bridges. Too loose to put
      in a pocket. See `chem/docking_providers.py`'s class docstring.
- [x] A shared `JobManager` across `ConformerService`/`DockingService`/
      `QuantumChemistryService` — built in Phase 9.2, scoped to a registry +
      single-flight guard rather than a full scheduling rewrite (each service
      keeps its own QRunnable/QProcess mechanics; see there for why).
- [x] Per-pose docking interaction analysis (H-bonds/clashes) — built in Phase 9.4.
      Pharmacophore contacts stay deferred (less standardized, meaningfully more
      work).
- [x] Retrofitting `Provenance` onto `ConformerModel`/`DescriptorValue` — built in
      Phase 9.5. `MacromoleculeModel` stays out of scope (imported user data, not a
      provider-computed result).
- [x] BinaryCIF ingestion — `chem/binarycif.py` decodes it to mmCIF text at the
      import boundary (all seven encodings), and `chem/structure_io.py` routes
      files by CONTENT rather than extension and transparently gunzips. Decoding
      rather than carrying the binary inward is deliberate: Open Babel, which
      preps every docking receptor, reads neither `bcif` nor `mmtf` (measured),
      so binary would have produced a receptor you could view and not dock.
      Validated against RCSB's own text mmCIF for the same entry — all 21
      `_atom_site` columns across 3,518 rows, from two independent encoders
      (RCSB's `python-mmcif` and Mol*'s `cif2bcif`, the latter exercising
      `FixedPoint`), worst coordinate deviation 0.000000 Å; and the whole
      downstream chain (receptor prep, pose analysis, ligand detection,
      binding-site box) is identical from either source.
- [ ] **MMTF: refused, not deferred.** `mmtf.rcsb.org` no longer resolves
      (`getaddrinfo failed`, in a run where `files.rcsb.org` and
      `models.rcsb.org` both resolved), and the vendored Mol* bundle contains
      zero occurrences of "mmtf" — the viewer dropped it too. An importer would
      read files nobody can obtain and display them in nothing.
- [x] Plugin-provided reaction templates — a formal
      `context.reactions.register([...])` namespace
      (`plugins/context.py`'s `_ReactionTemplateRegistrar`), taking a LIST
      because a reaction-SMARTS library is data that grows and registering
      thirty rules should be one call and one rollback. It also reads:
      the bundled reaction plugin has to APPLY what others registered, so a
      write-only namespace would be unusable by the one plugin that needs
      it. Worked example at `examples/plugins/reaction_templates_plugin/`.

## Phase 7 — Stabilization (real-world usage fixes)

First hands-on use of the built app (a real installed Vina executable, a
real window on a real screen) surfaced problems Phase 6's scripted/mocked
verification never exercised.

- [x] 7.1 — GUI layout: the six right-side dock panels (Properties, Docking,
      Quantum Chemistry, plus every plugin panel) all landed in the same
      `RightDockWidgetArea` with no tabbing, so they visually overlapped at
      anything less than a very tall window. Now `tabifyDockWidget`'d into
      one tab group. `Settings.window_geometry`/`window_state` (present
      since an earlier phase but never called) are now actually wired to
      `MainWindow.closeEvent`/init, so window size and dock layout persist
      across restarts.
- [x] 7.2 — Empty-state bugs: a brand-new/loaded-empty project now
      auto-creates and selects a blank molecule (previously nothing was
      selected, so the 2D editor's target stayed `None` and every edit was
      silently discarded until the user did File > New Molecule by hand).
      Added `EditorBackend.clear()` so switching to no-molecule/no-structure
      actually empties the canvas instead of leaving a stale drawing behind.
      `DescriptorService` now skips computation entirely for a molecule with
      no structure yet, instead of publishing a permanent "failed" row.
- [x] 7.3 — Real Vina correctness, found via testing against an actual
      installed `vina_1.2.7_win.exe`: receptor PDBQT conversion now passes
      Open Babel's rigid-receptor option (`opt={"r": None}`) — the default
      was emitting `ROOT`/`BRANCH`/`TORSDOF` records as if the whole
      receptor were one flexible ligand. `DockingPanel` now prefers a
      molecule's stored 3D conformer over its raw (possibly 2D, all-zero-z)
      molblock for the ligand, mirroring `QuantumChemistryPanel`'s existing
      pattern.
- [x] 7.4 — External Tools manager (`ExternalToolsDialog`, replacing the
      separate Vina/ORCA "Configure..." dialogs): AutoDock Vina gets a real
      Download/Update button against its public, Apache-2.0-licensed GitHub
      releases, with the exact URL/version/size shown for confirmation
      before anything downloads. ORCA is registration/EULA-gated with no
      public direct-download URL, so it only ever gets a Browse button plus
      a link to the official download page.
- [x] 7.6 — Vina and ORCA verified end-to-end against real installed
      backends (closes issue #2): real docking through `DockingPanel` and
      real single-point/geometry-optimization/opt+freq ORCA runs (with
      correct thermochemistry) through `QuantumChemistryPanel`. Surfaced —
      and fixed — three real bugs no mock/fake engine could have caught:
      `ChemistryEngine.mol_from_molblock` was silently discarding a
      conformer's explicit-hydrogen *positions* on every round-trip
      (RDKit's `removeHs=True` default), `QuantumChemistryPanel` accepted a
      molecule with no 3D conformer at all, and
      `QuantumChemistryService._on_finished` could read a QProcess's output
      before Qt delivered its last buffered chunk. See ARCHITECTURE.md's
      "Known TODOs" for the full detail on each.

## Phase 8 — Interactivity fixes (real-world usage, round 2)

More real usage after Phase 7 landed, surfacing bugs specifically about
things not *responding* to clicks, distinct from Phase 7's layout/backend
issues.

- [x] 8.1 — `DockingPanel`'s receptor/ligand combos and
      `QuantumChemistryPanel`'s molecule combo were only populated when
      `set_project()` ran (project open/new) — a molecule or macromolecule
      added afterward (File > New Molecule, an import, a plugin search
      result, or Phase 7.2's empty-project auto-create) never appeared in
      either dropdown, making them look permanently unusable. `add_molecule`/
      `_import_molecule`/`add_macromolecule` now explicitly refresh both
      panels, the same way they already refreshed the project explorer.
- [x] 8.2 — All three bundled plugins' menu actions ("Explain Selected
      Molecule", "Search Chemical Databases", "Predict Reaction Products")
      only called panel-internal focus/prefill methods, invisible whenever
      that panel was hidden behind another tab in its tabified dock group —
      confirmed live as "clicking the menu item does nothing." Added
      `UIRegistry.reveal_panel()` / `context.panels.reveal()` and wired it
      into all three plugins.
- [x] 8.3 — Small UX fixes found in the same pass: `QuantumChemistryPanel`'s
      "generate a conformer first" message referenced a nonexistent
      "Conformers panel" (it's the 3D Viewer tab's "Generate Conformers..."
      button) — fixed the wording. The AI Assistant's provider Model field
      was a plain text box requiring the exact model id typed from memory —
      now an editable combo box with current per-provider presets.

## Phase 9 — Hardening, gaps, and consolidation

Cleared the deferred backlog logged in Phase 5/6 plus ARCHITECTURE.md's "Known
TODOs" before starting new feature work — correctness gaps first, then
docking/quantum-chemistry hardening, then service consolidation, then the AI
assistant's deferred items. Packaging (`build.ps1`/`build.bat`) stayed
explicitly out of scope.

- [x] 9.1 — Conformer invalidation: `EditStructureCommand`
      (`commands/molecule_commands.py`) now clears a molecule's conformers on
      structure edit (they described the old structure) and restores them on
      undo — previously they silently kept describing a structure that no
      longer existed until the user manually regenerated them. New
      `ConformersInvalidated` event, published alongside the existing
      `ConformersChanged` (whose 3D-viewer listener already handled an empty
      conformer list correctly, so no UI changes were needed there).
- [x] 9.2 — `JobManager` (`services/job_manager.py`): a shared registry +
      single-flight guard for `ConformerService`/`DockingService`/
      `QuantumChemistryService` — deliberately not a scheduling rewrite (each
      service keeps its own `QRunnable`/`QProcess` mechanics untouched).
      Fixed two real duplicate-job bugs this surfaced:
      `MoleculeViewer3DWidget`'s "Generate Conformers..." button had no
      re-entrancy guard, and `QuantumChemistryService.request_calculation`
      wrote `self._active_jobs[molecule_uuid] = job` with no check first, so
      a second call before the first finished silently orphaned the running
      `QProcess`.
- [x] 9.3 — Docking receptor preparation
      (`VinaDockingProvider._convert_receptor_to_pdbqt`): real pH-correct
      protonation, water stripping, and cofactor stripping via Open Babel
      (`receptor_prep_options`, exposed in `DockingPanel`'s new "Receptor
      preparation" group), plus alternate-location filtering
      (`_filter_pdb_altlocs`) — confirmed live that Open Babel's own PDB
      reader does NOT dedupe altlocs on its own (a two-altloc atom came back
      as two full atoms at two positions). Missing-residue repair stays
      deferred (needs a dedicated structure-repair library, a different
      dependency). The mmCIF-format docking bug originally suspected here
      turned out not to exist on investigation — confirmed live that Open
      Babel already registers `"mmcif"` as a receptor format and round-trips
      it correctly; no fix was needed.
- [x] 9.4 — Per-pose docking interaction analysis (`chem/pose_analysis.py`):
      H-bond and steric-clash detection populate `DockingPoseModel.metadata`
      — a heavy-atom-distance heuristic, deliberately not a donor-H...acceptor
      angle check (the receptor has no experimental hydrogen positions to
      compute a real angle from), via Open Babel for receptor atoms
      (format-agnostic across PDB/mmCIF, unlike RDKit's PDB-only
      `MolFromPDBBlock` — confirmed the installed RDKit has no mmCIF block
      reader) and RDKit for the ligand pose. Pharmacophore contacts stay
      deferred — less standardized, meaningfully more work.
- [x] 9.5 — `Provenance` retrofit onto `ConformerModel`/`DescriptorValue`
      (not `MacromoleculeModel` — imported user data, not a
      provider-computed result): populated at construction in
      `RDKitDescriptorProvider.compute()`, `ConformerService`'s
      `_ConformerGenerationTask`, and `OrcaQuantumEngineProvider.parse_output()`
      (one shared `Provenance` instance per ORCA run, so every descriptor/
      conformer it produces carries an identical timestamp).
- [x] 9.6 — AI assistant tool-calling loop + streaming
      (`plugins/ai_assistant/`), scoped to `AnthropicProvider`/
      `OpenAICompatibleProvider` (both SDKs support both natively) —
      `ClaudeCLIProvider` keeps single-shot replies via `AIProvider.stream()`'s
      base-class fallback, not a special case. First tool: `validate_smarts`
      (`ai_assistant/tools.py`), executed locally against a fixed registry,
      never handed to the model directly. `AIAssistantPanel._run_completion`
      runs a bounded (`MAX_TOOL_ITERATIONS = 5`) request/tool-result loop via
      `provider.stream()` for every turn — including intermediate tool-use
      turns, since `stream()` surfaces `tool_calls` exactly like `complete()`
      does.
- [ ] *Deferred, explicitly*: the plugin-system extras
      (`ToolbarProvider`/`ContextMenuProvider`, a `RemoteServicePlugin` base
      class, numeric provider priority, declared permissions) — flagged in
      the code itself as "revisit if a fourth plugin needs the same shape,"
      and the fourth plugin (`synthesis_planner`) did not: it needed `run_async`
      and a purpose-built handle, and none of these.

      **No longer deferred**, corrected because this list had gone stale:
      hydrophobic/pi-stacking/cation-pi/salt-bridge/metal contact
      detection all shipped (seven interaction types now); contour
      rendering for the 2D NMR correlation plots shipped; every registered
      calculator has options; hERG/CYP/Ames prediction shipped via the
      ADMET sidecar; and packaging is done with PyInstaller, not Nuitka.

      **And it went stale again in the same paragraph.** Plugin-provided
      reaction-template registration was listed here as deferred while
      `context.reactions` was already shipped and tested — a correction
      notice sitting directly above a claim needing the same correction.
      That is the argument for `tests/test_docs_are_current.py`'s
      staleness guard rather than another hand sweep: this list has now
      been corrected by hand twice and drifted both times.

## After Phase 9 — by capability, not by phase

Work past Phase 9 stopped fitting a numbered checklist: it arrived as
several long parallel threads (calculators, NMR, ADMET, naming, docking)
rather than sequential phases. The detailed per-phase record lives in the
plan file; what follows is what EXISTS, grouped by capability, so this
document answers "what does the app do" without being a diary.

### Structure template library

Shipped as an OpenChem-owned catalog of about **2000 named complete molecules** (rings,
cycloalkanes, heterocycles, solvents, alkaloids, flavonoids, vitamins,
allotropes, reactive species, free L-amino acids plus glycine, nucleic acids,
named sugar anomers, Fmoc/Boc building blocks, cisplatin, transplatin,
carboplatin, oxaliplatin, and cis-[PtCl2(en)] as connected square-planar
drawings), a Template Library dialog, and a normalized
user library under `data_root()/structure_templates`.
The dialog nests shipped catalogs under headings. Insert uses Ketcher
`addFragment` with a 2.0 Å right-side placement and one undo
step. Ketcher's T-button library and polymer mode stay. Design:
`docs/STRUCTURE_TEMPLATE_LIBRARY_DESIGN.md`.

**Peptide sequence** (shipped): Structure ▸ Peptide Sequence expands
`Ala-Glu-Gly` / `AEG` into one connected atomistic L-peptide and inserts it
through `insert_template_molblock`. Not these free amino acids, and not
Ketcher polymer-monomer mode.

True fragment attachment consumes one dummy at the selected atom
(`fuse_fragment`; Ketcher `addFragment` still leaves `*`). User fragments
are a sidecar, not a `library.json` bump. A shipped **Functional group
fragments** category attaches the same way; complete-molecule Functional
groups stay.
A Qt pinned shipped-category toolbar is
shipped (pins stored under the user data root, visible on the 2D Editor tab).
Polymer S-groups ship as two propane fixtures
under `polymers`: `addFragment` still drops `M  STY` (measured 2026-11-14);
Insert of those molblocks loads a combined document with `setMolecule`
(measured 2026-11-30).
Coordination: `setMolecule` keeps connected cisplatin, transplatin,
carboplatin, oxaliplatin, cis-[PtCl2(en)], ferrocene, ruthenocene, cobaltocene,
nickelocene, and ferrocenecarboxylic acid; `addFragment`
keeps the five square-planar Pt drawings and empties haptic sandwiches
(measured 2026-11-15, 2026-11-21, and 2026-12-02). Insert of a haptic sandwich loads a combined
document with `setMolecule` (measured 2026-12-01). Those five Pt drawings
and the connected sandwiches ship under `coordination_complexes`.

### Batch mode and the analytics over it

The app was single-molecule end to end: `ProjectModel.molecules` was
already a list and nothing could act on it as a set. `BatchService` runs
any chosen set of descriptors, alert catalogs and calculators across every
molecule in a project through the existing `JobManager` single-flight
machinery, publishing a partial table as it fills.

**A calculator that reports several numbers becomes several columns.**
Measured when batch mode was built, at 50 registered calculators -- the
registry holds 59 today, so every figure in this paragraph is a snapshot of
that tree rather than a current count. It is left whole rather than
part-updated, because bumping one number in a measurement makes the other
five describe a tree that no longer exists. Of
the 50 registered calculators none returns a scalar; 17 return an
`AlertResult` that is really a report, whose lines (`"Randic index: 9.52"`)
are parsed rather than counted. Measured over the 16 report calculators on
one molecule: **73 numeric columns extracted, 25 lines refused** —
formulas, prose caveats, value lists, and lines carrying two numbers where
neither is obviously the value. The parser is strict because a wrong column
survives being looked at and a missing one does not. Scale: **181 molecules
× 63 columns = 9,780 cells in 1.7 s.**

Cells carry their `Provenance` and their empirical/ab-initio label, so the
labelling the single-molecule views do is not lost in a table of 200 rows.
CSV and Markdown-report export are a **second** path, separate from
`ExportService`'s single-molecule chemical-format export.

Over a finished table: **correlation** (Pearson, Spearman, n, and a ranking
of every column against a chosen one), **PCA chemical space**
(standardised, deterministic, with explained variance and loadings),
**Butina clustering** over Morgan fingerprints, and **per-column
distributions**. Each is checked against an independent implementation
rather than a recorded value — `numpy.corrcoef`, `numpy.polyfit`, a
separate rank transform, an eigendecomposition of the correlation matrix.

The correlation view is a methodological tool, not a chart: it is the
in-app form of the check that overturned this project's hERG result, where
apparent separation turned out to be molecular size at r = +0.98. Measured
on the 181-molecule corpus, molecular weight against Labute surface area
comes out at **r = +0.984** — the same magnitude — so the instrument does
resolve confounds at the scale that matters.

**UMAP and t-SNE were not added.** PCA covers the requirement, needs no
dependency, and gives one picture of a project rather than a different one
per run.

**Virtual screening** (`ScreeningService`) docks N ligands into one
receptor by queueing them through the existing `DockingService` one at a
time — handing it N at once would start N Vina processes — and ranks them.
The queue advances on the terminal job-state event rather than on the
result, so a ligand Vina refuses does not wedge it.

It is **configurable and reproducible** as of 2026-09-06: exhaustiveness,
scoring function, rescore and seed reach the search through
`request_screen(search_options=...)`, from the same
`ui/widgets/search_options.py` controls the Docking panel builds. Before
that a screen ran at whatever the provider defaulted to and could not pin a
seed even in principle -- so the one operation this application offers for
RANKING was the one that was not reproducible, while a single dock was.

Every screen carries a `ScreeningProtocol` recording how it ran, and it
keeps **what was asked** apart from **what the run used**: a requested value
of None means nothing was asked, never that the default was asked for. The
performed engine, version, scoring function and exhaustiveness are filled in
from the provider's own answer, because a stored result naming settings it
did not use is worse than one naming none.

### Calculators

Around 40 registry-executed calculators, all discoverable through
`CalculatorRegistry` and rendered generically by the Property panel from
`CalculatorDefinition` metadata — a new one is a registration, not a UI
change. Physicochemical and medicinal-chemistry scalars, PAINS/BRENK
alerts, per-atom datasets (Crippen contributions, partial charges,
polarizability, Hückel π density, SASA), topology and geometry indices,
elemental analysis, substructure search, structure generators
(stereoisomers, tautomers, resonance, Markush), pH-dependent charge/logD/
microspecies with curve output, vacuum molecular dynamics, and Hückel
orbitals. Every one carries its options; none is unlabelled as to whether
it is measured, empirical or ab initio.

Several things were deliberately NOT shipped after measurement — TSEI,
HLB, Miller polarizability, the π-charge iteration — and that is recorded
in the modules themselves rather than left as silence. The first three
have since shipped, on re-reading their reasons rather than their
verdicts; the fourth was measured against a printed oracle and refused,
which is the outcome that list exists to hold.

**Partial-charge methods: Gasteiger and MMFF94 ship; EEM and QEq are
deferred, not refused (2026-09-13).** The pH-dependent charge calculator
takes a `method`. MMFF94 was checked against the charges and atom types that
Halgren part II Table V prints for 20 molecules and ions, and RDKit
reproduces 19 of them exactly (`tests/test_mmff94_charges.py`). Open Babel's
EEM and QEq were asked for at the same time and left for later, for three
reasons that are each checkable:

- Open Babel is an optional extra, and on Windows, where this ships, its
  data files are missing (see the lesson "OPEN BABEL HAS NO DATA FILES ON
  WINDOWS"). A method that exists only on some installs needs its absence
  handled as a refusal, not a crash.
- Each needs its OWN printed reference. EEM depends on which parameter set
  (Bultinck 2002 and others differ), and Open Babel's QEq is its own
  implementation. Table V's QEq column is Cerius 3.2 on MP2 geometries, so it
  is not an oracle for either.
- Neither is a drop-in: EEM and QEq equalize electronegativity over the whole
  molecule, so they respond to the protonated species differently from bond
  increments, and that difference would need a measurement before a user is
  offered all four as interchangeable.

**Picked up 2026-09-14, and the first reason turned out worse than written.**
Measured that day on this machine's venv: Open Babel 3.1.0 registers every
charge model (`eem`, the six `eem2015` sets, `qeq`, `qtpie`), and **none of
them computes on Windows**.
- The wheel's `__init__` resets `BABEL_DATADIR` to a directory holding one
  image, so `qeq.txt` and `eem.txt` cannot be opened.
- With the variable pointed at the real data directory, `eem.txt` opens and
  the run still fails ("No parameters found for: C 1"), with every charge
  returned as 0.0.
- A POSIX-style path segfaulted the interpreter.
- `eem.txt` gives the same parameter pair to thirteen elements from lithium to
  zinc. That is suspicious and unchecked until it is compared with Bultinck's
  table.

The route Alex chose: repair the Open Babel path, measure first, and run the
methods on the **stored conformer** as a separate calculator that declares
GEOMETRY. They need coordinates, and a pinned-seed embedding labelled as the
drawing would hide a real input. See "Next up" below for the stop rule and the
coordinate gate.

**Measured properly later the same day, two of the four bullets above were
wrong, and QEq is stopped.** The method, the tables and the scripts are in
[benchmarks/charges/](../benchmarks/charges/README.md).
- **Correction to the second bullet.** Pointed at the real data directory
  from Python after `import openbabel`, both methods compute. A value set in
  the shell is overwritten by the wheel's own import, and then `eem.txt` does
  not open at all. "No parameters found for: C 1" follows from that: an
  empty parameter table, not a file that opened and failed.
- **Correction to the third bullet.** The crash is QEq's, and it happens
  whenever `qeq.txt` cannot be opened, whatever the path style. EEM never
  crashed.
- **The fourth bullet, checked.** Twelve elements besides carbon carry
  carbon's exact pair, and the file's `* *` row computes any unlisted element
  as hydrogen. Against Bultinck 2002 part II Table 2, H, N and F match and C
  and O do not. Part I is not held.
- **EEM's implementation is exact**: within 3e-15 e of an independent solve of
  the paper's equation on the identical input, over 13 molecules. The same
  holds for all six `eem2015` sets, within 7e-14 e.
- **QEq's charges have the wrong sign.** On every neutral molecule they are the
  negative of the solve of the energy `qeq.cpp` documents, to 4e-6 e:
  `+chi` stands where `-chi` belongs. On charged molecules they miss by up to
  8 e. That is the stop rule's second condition, fixed at 1e-4 e before the
  solve ran. Upstream master computes the same thing.

### Spectroscopy

NMR via three routes that share one result shape: an offline HOSE-code
database lookup, ORCA ab initio shielding with cached TMS referencing,
and a hybrid that selects per atom on measured expected error. Plus
signal grouping with diastereotopic splitting, 1D peak spectra, and
HSQC/HMBC/COSY correlation with contour rendering. The benchmark
(`benchmarks/nmr/`) is the arbiter and has overturned conclusions twice.

IR from the same `opt_freq` ORCA job that already produced the
thermochemistry — harmonic frequencies, IR intensities, per-mode
stretch/bend/torsion classification, normal-mode animation, and an
imaginary-frequency warning that says the thermochemistry from the same
job is invalid. Benchmarked in `benchmarks/ir/` (MAE 27.6 cm⁻¹ scaled,
fitted factor 0.9666).

NMR viewer and tautomer distribution, shipped 2026-10 (PRs #172-#185):
first-order multi-group splitting from the real coupling groups, Hz/ppm,
a measured JCAMP-DX reference overlay and JCAMP-DX export, overlapping-
signal cycling, table views and palettes; an IR viewer with zoom, pan and a
readout; a right-click picture menu on every chart and CSV copy/export on
every result table. The ORCA tautomer distribution enumerates stereoisomers
per tautomer and is stamped by a versioned model policy. **Its percentages
are withheld**: the preregistered gate (`docs/VALIDATION.md`, PBE0
def2-TZVP) was run once and recorded `attempted_failed`, so results stay
`unvalidated` and show electronic-energy differences only.

#### TD-DFT / UV-Vis — SCOPED AND MEASURED, DELIBERATELY NOT SHIPPED

Timed and checked against experiment on the installed ORCA 6.1.1 build
(B3LYP/def2-SVP, `%tddft nroots 8`), 2026-08-05, while the IR parser work
was fresh. **The cost is trivial. The science is not turnkey, and that is
why this is a note rather than a feature.**

Cost, wall clock on the reference machine — TD-DFT is a small addition on
top of the ground-state optimisation it needs:

| | ground-state Opt | TD-DFT single point |
|---|---|---|
| formaldehyde (4 atoms) | 20 s | **8 s** |
| acetone (10 atoms) | 83 s | **13 s** |
| benzene (12 atoms) | 43 s | **19 s** |

Accuracy is excellent where the transition is a valence n→π\* and poor
where it is not:

| transition | computed | experiment | error |
|---|---|---|---|
| formaldehyde n→π\* | 4.078 eV (304 nm) | 4.07 eV | **+0.01 eV** |
| acetone n→π\* | 4.444 eV (279 nm) | ~4.48 eV | **−0.04 eV** |
| benzene ¹B₂ᵤ | 5.494 eV (226 nm) | 4.90 eV (253 nm) | **+0.59 eV** |

Both carbonyl n→π\* bands also came back with essentially zero oscillator
strength, which is correct — they are symmetry-forbidden — so the
intensity column is being read right as well.

Benzene is the reason this is not shipped. The error is more than half an
electron-volt, and the spectrum a user would be shown has its strongest
band missing from the first 8 roots. Shipping that would mean shipping a
UV-Vis feature whose default settings are wrong for aromatics, which is
most of medicinal chemistry.

##### The diffuse-basis retry — run, and it does NOT rescue this

The paragraph above used to continue "**def2-SVP has no diffuse functions,
so the π→π\* and Rydberg states are misplaced**", naming that as the cause
of the missing band. **That diagnosis was wrong**, and re-running it is what
showed so. Measured 2026-08-05 on the same optimised geometries, B3LYP,
`%tddft nroots 15`:

| | ¹B₂ᵤ (exp 4.90, f≈0) | ¹B₁ᵤ (exp 6.20, f≈0) | strongest band (exp ¹E₁ᵤ 6.94, f≈0.9) |
|---|---|---|---|
| def2-SVP | 5.49 | 6.47 | **7.918 eV, f = 0.9607** |
| def2-SVPD | 5.40 | 6.31 | **7.430 eV, f = 0.0832** |

**The ¹E₁ᵤ band was never missing because of the basis set. It was missing
because `nroots 8` was too few.** At def2-SVP with 15 roots it is right
there, at 7.918 eV carrying f = 0.9607.

**THAT NUMBER WAS COMPARED AGAINST A SINGLE COMPONENT, and the sentence
here used to read "against an experimental ≈0.9 — the intensity is
essentially correct and always was."** ¹E₁ᵤ is **doubly degenerate** and
ORCA reports each component as its own root: 0.9606 and 0.9607, summing to
**1.9212**. An experimental oscillator strength integrates ONE absorption
band and degenerate components cannot be separated in that integral, so the
comparable computed quantity is the sum.

**SOURCED, AND THE ORIGINAL NUMBER WAS RIGHT.** The ≈0.9 had no citation
anywhere in this repository, and a web summary attributed **1.25** to the
CASPT2 benzene study — a figure that would have flipped the verdict. That
paper does not contain it: Lorentzon, Malmqvist, Fülscher and Roos
(*Theor. Chim. Acta* **91** (1995) 91–108, doi:10.1007/BF01113865) say the
experimental values are "scattered in the range 0.6–1.05", give their own
graphical integration as 0.80, and note that the 0.80 includes the A₂ᵤ
Rydberg band. Bolovinos et al. (*J. Mol. Spectrosc.* **103** (1984)
240–256, doi:10.1016/0022-2852(84)90051-1) then supply the direct absolute
measurement: **f = 0.90** at ε_max 6.96 eV.

So the ≈0.9 was correct all along and is now cited, and comparing a single
component against it was the error. TD-DFT overestimates this band by
**2.13–2.23×** across the three arms.

**The relative conclusions in this section are unaffected**, because every
arm was measured the same way: the def2-SVPD collapse below is still an
order of magnitude, per component or summed. What was wrong was the
absolute "essentially correct" claim, which rested on mixing conventions.
`score.py` prints components and their sum side by side so the two can
never be silently mixed again.

Diffuse functions do improve every *position*: ¹B₂ᵤ +0.59 → +0.50 eV, ¹B₁ᵤ
+0.27 → +0.11, and the allowed band +0.98 → +0.49. **And they destroy the
intensity**, collapsing f from 0.96 to 0.083, an order of magnitude too
weak. This is the textbook diffuse-basis failure: the added functions
introduce low-lying Rydberg states that mix with the valence π→π\* and
fragment its oscillator strength across several near-degenerate roots.

So the trade is a halved energy error for a tenfold intensity error, and
for a UV-Vis spectrum that is the wrong way round — the question a spectrum
answers is *which band is strongest*, and def2-SVPD gets that wrong while
def2-SVP gets it right. Acetone's n→π\* is unmoved by the change (4.45 vs
4.44 eV, f≈0 in both), so nothing is gained there either.

**The refusal therefore stands, but the reason has changed.** It is not
"the basis set is inadequate"; it is that the two error modes cannot be
minimised by the same basis, so any shipped default is wrong for one of
them, and picking per molecule is exactly the expertise a turnkey feature
is supposed to remove. Raising `nroots` is free and correct and should be
part of whatever ships — but on its own it fixes only the band's presence,
not the +0.98 eV where def2-SVP puts it.

One more thing measured rather than assumed: **`! ... Opt` together with a
`%tddft` block does not run "optimise then compute the spectrum".** It
requests an EXCITED-STATE geometry optimisation, which needs the third
functional derivative of B88 and which this ORCA build refuses with
"not available natively with ORCA. Please, use the LibXC version." The
ground-state optimisation and the TD-DFT single point have to be two
jobs.

What shipping this would actually need: basis-set guidance per transition
type — **not** "a default with diffuse functions", which this line used to
suggest and which the retry above measured and ruled out — a root count
chosen from the molecule rather than fixed at 8, and a benchmark of its
own against experimental λ_max the way `benchmarks/ir/` was done. A
functional better suited to charge-transfer and π→π\* states (a
range-separated hybrid such as ωB97X-D) is the more promising lead than
any basis change.
None of that is blocked — the `SpectrumResult` family was shaped so a
`UvVisSpectrumResult` is an addition rather than a refactor, which is
precisely what makes deferring it safe.

##### ωB97X-D3 HAS NOW BEEN TRIED, AND IT MOVES BENZENE THE WRONG WAY

**The functional actually run is ωB97X-D3, not ωB97X-D.** The ORCA header is `wB97X-D3` and ORCA reports applying `WB97X-D3` with range separation μ = 0.25 and an atom-pairwise dispersion correction. The two differ in their dispersion treatment and are not the same functional; this section said "ωB97X-D" for a while and was wrong. The conclusion is unaffected — the blue shift is a property of range separation, which both share — but the label has to match what ran.

The line above used to end "and has not been tried". It has been, on
ORCA 6.1.1 with pre-registered acceptance criteria, and the full method,
table and two open questions are in
[benchmarks/uvvis/README.md](../benchmarks/uvvis/README.md). The refusal
stands and the reason is now measured rather than predicted.

A range-separated hybrid blue-shifts valence π→π\* **further**, which is
the opposite of what was wanted. Errors against experiment:

| benzene band | B3LYP/SVP | ωB97X-D3/SVP | ωB97X-D3/SVPD |
|---|---|---|---|
| ¹B₂ᵤ 4.90 | +0.59 | **+0.73** | +0.64 |
| ¹B₁ᵤ 6.20 | +0.27 | **+0.40** | +0.26 |
| ¹E₁ᵤ 6.94 | +0.98 | **+1.10** | +0.84 |

The carbonyls were never the problem and stay excellent everywhere —
formaldehyde and acetone land within 0.05 eV in all three arms, both
correctly dark.

**The one genuinely new finding is that ωB97X-D3 fixes what diffuse
functions broke.** The recorded intensity collapse at def2-SVPD — *f*
0.96 → 0.083, Rydberg states fragmenting the valence π→π\* — is a
**B3LYP** failure, not a basis-set one. With ωB97X-D3/def2-SVPD the
oscillator strength survives at 0.993 per component and the strongest
band is still identified correctly, at the cost of a worse position
(+0.84 against B3LYP/def2-SVPD's +0.49). So the two error modes still
cannot be minimised by one setting, which is the existing conclusion —
now confirmed against the functional that was supposed to resolve it
rather than only against basis sets.

###### TRIPLE ZETA HELPS SUBSTANTIALLY, AND STILL DOES NOT REACH IT

Everything above is **double-zeta**. The untried axis was valence basis
QUALITY rather than diffuseness, and it turns out to carry a large part of
the error — just not all of it. Measured on the same shared geometries at
`nroots 30`:

| benzene band | B3LYP/SVP | B3LYP/TZVP | B3LYP/TZVPD |
|---|---|---|---|
| ¹B₂ᵤ 4.90 | +0.59 | +0.50 | **+0.48** |
| ¹B₁ᵤ 6.20 | +0.27 | +0.08 | **+0.04** |
| ¹E₁ᵤ 6.94 | +0.98 | +0.66 | **+0.57** |

¹B₁ᵤ was almost entirely basis-limited (+0.27 → +0.04), and pyridine's
analogue behaves the same way (+0.32 → +0.10). But the best arm still fails
benzene's ¹B₂ᵤ at +0.48 and ¹E₁ᵤ at +0.57 against a 0.30 eV criterion.
**Six arms, no candidate.** The carbonyls stay excellent everywhere and
strongest-band identity passes everywhere; it is valence π→π\* in aromatics,
and only that, at every basis tried.

**The ωB97X-D3 conclusion is not a basis artefact**, which needed checking
because it was drawn at def2-SVP alone. At def2-TZVP it is +0.80 against
B3LYP's +0.66 — a 0.14 eV gap where SVP gave 0.12. The range-separated
hybrid really does blue-shift valence π→π\* further, independently of basis.

**A single fitted scaling factor cannot rescue it either**, and that needed
no new run: the carbonyls need a factor of 1.00 and the aromatics 0.88, so
the best single factor leaves 3 of 9 bands outside tolerance *and breaks the
carbonyls that were already right*. `benchmarks/ir/`'s approach does not
transfer.

So the refusal now rests on the basis axis being tested rather than assumed,
and what remains open is whether a wavefunction method reaches it at all —
`benchmarks/uvvis/README.md` carries the full tables.

**A benchmark exists for this now**, which is the durable part:
`benchmarks/uvvis/` is scoreable and runnable, with a B3LYP control that
reproduces this document's own recorded figures to four decimals, and an
identification rule that refuses to score a transition it cannot locate
rather than taking the nearest root — the direct guard against the
`nroots 8` failure recorded above.

### ADMET

hERG, CYP and Ames prediction through an out-of-process ADMET-AI sidecar,
alongside the rule-based hERG risk-factor checklist that needs no
sidecar. Benchmarked rather than assumed: hERG's apparent separation
turned out to be molecular size (r = +0.98), CYP survived the same check
and is genuinely isoform-specific, Ames is cleanest and ties the free
structural-alert alternative while failing on different compounds.

### Structure handling and docking correctness

A curated 49-receptor library with binding-site boxes validated by
redocking; BinaryCIF and gzip ingestion; chain/residue/sequence
summaries; deposited biological-assembly annotation; chain exclusion; and
a guard refusing a search box that contains no receptor. See
ARCHITECTURE.md's structure-file pipeline section for the invariant these
share and the five bugs that motivated it — the most serious being Open
Babel's silent unit-cell expansion, which handed Vina eight overlapping
copies of one protein.

### Ranking affinities — the gap is measured

**Route 1 is SHIPPED, route 2's axis is shipped AND ITS RANKING POWER IS NOW
MEASURED, and route 3 has been spiked but ships nothing.** All three are
written down because the 2026-08-31 docking work turned "the docking has a lot
to be desired" into a specific, sourced statement about *which* ability is
weak, and they differ by **four** orders of magnitude in cost -- minutes for
route 1 against months of GPU for route 3 at corpus scale, which is priced
below rather than left as an adjective.

    1  an interval, not a number    SHIPPED
    2  rescore with a second
       function                     the AXIS is SHIPPED, and ranking power is
                                    MEASURED: a NULL over 77 within-assay
                                    ChEMBL series on TWELVE targets, 4998 real
                                    Vina searches. Vinardo's median delta is
                                    exactly +0.000
    3  relative binding free
       energy                       SPIKED, and its GATE IS NOW SATISFIED --
                                    route 1 exists and the 56-series corpus is
                                    the oracle it was missing. It still ships
                                    nothing, and what stops it is now a COST
                                    NUMBER rather than a missing prerequisite.
                                    `git diff src/` is empty for all of it

**UPDATE 2026-11-10.** Route 2's cheap second-function and learned-scorer
attempts on this catalog are **closed as product paths**. Vinardo Δρ +0.000
(77 series). Engine-pilot smina **HARMFUL** (no engine seam). PLECscore
**HARMFUL**. gnina CNN rescore of Vina's poses **NULL**; gnina default dock
**NULL**; default-ensemble CNNaffinity ranking **HARMFUL** (35 deciding
series, median Δρ −0.130, #564). Pose copy stays PR 508. Owner 2026-11-09:
stop this line; a later affinity *number* is a new program (MM-GBSA, RBFE,
or a generator), not a gnina continuation. Those catalog docks were
hours-to-days on a local GPU; see `docs/LESSONS.md` (per-ligand agent
notify) and `benchmarks/docking/README.md`.

**WHAT THE NULL DID TO THIS LIST.** It closed route 2's open question, it
handed route 3 the acceptance oracle it was waiting for, and it moved "more
exhaustiveness" from a citation refusal to a local measurement. It did not
make any route cheaper. The three sections below are written in that order.

**THE GAP, MEASURED RATHER THAN ASSERTED.** CASF-2016 evaluates four
separate abilities and puts Vina on opposite sides of two of them
([source:su2019]): strong at **docking power** (right pose, success "close
to 90%") and among the *"not-so-good scoring functions in the
scoring/ranking power tests"*. Measured locally on 5C1M at exhaustiveness
25, which is the same finding arriving as a number:

    one molecule, three seeds       -8.79 / -8.79 / -8.73   spread 0.06
    three different analogues       -8.88 / -8.79 / -8.75   spread 0.13

The difference between three different molecules was about **twice** what
one molecule shows against nothing but a seed change. Nothing about pose
quality touches that — it is the scoring function, which is why
[source:agboola2026] found doubling exhaustiveness left *"six of eight gross
misplacements unresolved"* and why more search effort is not on this list.

**AND THE CEILING IS LOW EVEN IF ALL OF THIS IS BUILT.** [source:su2019]:
*"even the top-ranked scoring functions (except for ΔVinaRF20) produce only
modest correlation coefficients around 0.6"*. Three analogues differing by
one CH2 are below what any of these methods resolves. Route 1 is the only
one that helps with *that* case; routes 2 and 3 help with wider series.

#### 1. Report an interval, not a number — SHIPPED

**THE HEADING KEEPS ITS ORIGINAL WORDING AND THE SHIPPED NAME DIFFERS.** What
is computed is the sample RANGE of the runs performed, and every user-facing
string says "range" — "interval" invites the confidence-interval reading the
feature exists to prevent, so the domain type is `AffinityRange` in
`domain/affinity_range.py`. This heading is left as it was written, as the
record of what was asked for.

The pose table showed `-8.88` as though it were a measurement. It is one draw
from a distribution whose width is now known.

**What shipped**

    Docking panel      a Replicates control (1..25, default 1) and a label
                       reading "Score range over 3 runs: -8.85 to -8.73
                       (median -8.79). Poses are from the median run
                       (seed 1990277, protocol seed 4712)."
    the run itself     `_DockingTask` loops N times; the poses kept are the
                       MEDIAN replicate's, and every run's seed and best
                       affinity are stored
    virtual screening  the same control, and a DOMINANCE RANK where ligands
                       whose ranges overlap share a rank
    the refusal        `compare()` returns SEPARATED / NOT_SEPARATED /
                       NOT_ASSESSED, and NOT_ASSESSED is what a
                       single-replicate screen gets for every pair

**Three answers this design reached and then had to reverse**, recorded
because each reads as reasonable and will be re-proposed:

- **"Mean ± spread" is the wrong summary, and this document asked for it.**
  The sentence above originally read "running N seeds and reporting a mean
  with its spread". A per-replicate best is a minimum over Vina's own internal
  runs *and* over the poses of each — skewed and extreme-value-shaped — so a
  mean with a standard deviation invites a Gaussian reading of a min
  statistic. It ships as **range + median + n**. The rank-based refusal is
  unaffected because it is distribution-free, which is why it is the rule.
- **The representative replicate is the MEDIAN, not the best.** Best-of-N is a
  max selection, so the headline affinity would drift more negative purely as
  the replicate count rose — the reported number becoming a function of how
  many times it was run, which is this feature's own harm reintroduced in the
  first number a reader sees.
- **The p-value is two-sided, so the minimum useful count is 4, not 3.**
  `1/comb(2n,n)` is the one-sided rate and holds only when the direction is
  fixed in advance; the panel reports an ordering in either direction. At 3
  runs each the real rate is 0.100, not 0.050.

**The default is 1, and the harm is still fixed at zero runtime cost.**
Anything higher would multiply every existing user's wall clock and every
screening budget with no announcement. At N = 1 the fix is behavioural: the
panel prints "1 run (seed …) — no spread measured" instead of a bare `-8.88`,
and a screening table stops numbering an ordering it cannot support.

**Acceptance was met, and the acceptance criterion is worth re-reading**: the
spread is measured and never assumed, and the shipped gate takes two replicate
COUNTS and nothing else — so there is no threshold in kcal/mol for anyone to
tune. `test_no_kcal_literal_lives_in_the_module` fails if one appears under
any name, and `test_the_decision_is_invariant_under_positive_scaling` fails
behaviourally if one is smuggled in as arithmetic.

`benchmarks/docking/seed_spread.py` characterises the rule against real Vina
and states in its own docstring that it must NOT be read as supplying a
threshold.

    cost         N x runtime; 5 seeds at exhaustiveness 25 is ~2 minutes
    dependency   none -- the seed is already settable and recorded
    risk         low; it changes presentation, not chemistry

**Acceptance: the reported spread must be MEASURED, never assumed.** A
hardcoded "±0.06" would be this project's own recorded failure — a constant
fitted to one molecule on one receptor, presented as a property of the
method. It must come from the runs actually performed, and the count must be
visible, because a spread over 3 seeds and over 30 says different things.

The natural shape is the refusal work's: when the spread across two ligands
overlaps, the panel should decline to imply an ordering rather than printing
one and hoping the user reads the caveat.

#### 2. Rescore the pose with a different function — THE AXIS IS SHIPPED

Docking power is already good, so the pose is worth keeping; what needs
replacing is the number attached to it. A rescoring provider slots in after
the search, consuming the PDBQT that already exists.

**What shipped**

    domain           `PoseScore` — function, protocol, value, units, engine,
                     and the sha256 of BOTH files it scored
    the interface    `PoseRescorer` + `RescoreRequest` in
                     `plugins/interfaces.py`, carrying the ORIGINALS beside
                     the prepared PDBQTs so a non-AutoDock rescorer is not
                     locked out
    the first one    `chem/rescoring.py`'s `VinaPoseRescorer` — Vinardo (or
                     Vina) through `--score_only`, needing NO new install
    the UI           a "Rescore with:" combo defaulting to Off, a column
                     hidden until one is requested, and the scale warning
                     printed under the table rather than left in a tooltip

**Vinardo first rather than X-Score, and that was a de-risking choice**: the
Vina 1.2.7 binary already installed supports `--score_only`, `--local_only`
and `--scoring vinardo`, so the whole axis could be built and proved before
anything had to be registered for or compiled.

**FOUR THINGS MEASURED WHILE BUILDING IT**, each of which would have shipped
a wrong number:

- **`--local_only`'s output PDBQT lies about which function ran.** Its
  `REMARK VINA RESULT` is a passthrough of the INPUT pose's value — measured
  identical (-8.758) under two functions whose stdout answers were 3.2
  kcal/mol apart. Both modes are read from stdout; see
  `chem/vina_engine.py`'s `parse_vina_score_output`.
- **Vina refuses a `MODEL`-wrapped single-pose ligand**, which is exactly the
  wrapper `_raw_pose_to_model` adds for Open Babel. Two consumers of one
  pose, opposite requirements.
- **Rescoring with `vina` reproduces the dock's affinity for the TOP POSE
  ONLY.** A docking run uses one shared unbound reference for every pose it
  reports (measured -0.861, spread 0.013 over five poses, equal to pose 0's
  own internal energy) while `--score_only` uses each pose's own. The
  difference is `(U − intra_i)/D`, reproduced to a worst residual of 0.005
  kcal/mol. So even the SAME function is not on the same reference — a third
  reason the two columns must not be compared.
- **Vina's built-in vinardo IS the published one.** Table 1's weights
  (-0.045, 0.000, 0.800, -0.035, -0.600) match `--weight_vinardo_*` exactly.
  The radii are not exposed by the CLI and stay unverified from outside.

**Still not measured, and the column says so:** whether Vinardo ranks better.
Driven live on 5C1M, the two functions disagreed about which pose was best —
Vina's top pose rescored worst of the first three. Nothing re-ranks on it.

**RANKING POWER IS MEASURED NOW, AND THE ANSWER IS A NULL.** The section below
survives as the record of what was closed and why; its conclusion — that this
is unmeasurable here — was overturned on 2026-09-05 by the route the paragraph
after it names. **ChEMBL is reachable with no account**, and it carries
`assay_chembl_id`, which is the one thing `rcsb_binding_affinity` lacked: a
series confined to a single assay is a real ordering where a 4000-fold
cross-assay spread is not.

**The full record is `docs/DOCKING_RANKING_BENCHMARK.md`**, including the
per-series table for all 56 series; the raw JSONL is gitignored.

`benchmarks/docking/chembl_corpus.py` builds it — 1586 single-assay series
over twelve catalogued receptors — and `rank_power.py` /
`rank_report.py` measure it. **Seventy-seven series, 833 ligands, 4998 real
Vina searches, 18.8 hours of search time**:

    median rho(-vina, pChEMBL)      +0.046   95% series bootstrap [-0.027, +0.122]
    series with rho > 0             43/77    sign test p = 0.362, two-sided
    median rho(Vinardo) - rho(Vina) +0.000   95% [-0.053, +0.073]
    beating every trivial baseline  13/77
    above TWICE its own random floor 1/77
    SEARCH REPEATABILITY            median +1.000, 75/77 at or above +0.95
                                    77 of 4346 ligand pairs swapped (1.8%)

**WIDENED BY TARGET on 2026-09-07, and it did not change the answer.** The
first endpoint was 56 series on eight receptors, five of them aminergic GPCRs
sharing an orthosteric site; four distinct folds were added (MAO-B, estrogen
receptor alpha, acetylcholinesterase, sigma-1) and the median moved +0.082 ->
+0.046. The frozen 56 survive unchanged as a nested control.

**THE HYPOTHESIS THAT MOTIVATED THE WIDENING IS REFUTED, AND BACKWARDS.** It
existed to separate "docking cannot rank" from "docking cannot rank in
shallow aminergic GPCR pockets". Aminergic GPCRs: 32 series, median +0.205.
Everything else: 45 series, median -0.010 -- on groups matched for median
ligand count, span and random floor. The aminergic pockets are where the
method does relatively BEST. **That split is post hoc**, since the
pre-registered quantity was the aggregate, so it is a hypothesis for a future
test rather than a result of this one -- but it does remove pocket family as
an explanation for the null.

**The repeatability row is where the information is.** The search orders these
ligands almost identically across independent replicate halves — 1.7% of pairs
swap — so the disagreement with measured potency is **not sampling**, and more
exhaustiveness cannot address it. It is the scoring function, which is
[source:su2019]'s finding arriving as a local measurement instead of a
citation. That is **N5** on this section's own list of nulls: reproducible
search, and the score still does not order.

Vinardo does not improve on it — the delta's median is exactly +0.000 and 38 of
77 is a coin (**N2**). And **64 of 77 series are ordered at least as well by a
trivial physicochemical descriptor as by docking**, which is **N1**, the
outcome this section calls the most valuable, at 83%.

**THE INTERIM P-VALUES CROSSED 0.05 AND CAME BACK.** 15 series p = 0.118, 28
series 0.087, 37 series **0.047**, 56 series **0.350**, 77 series **0.362**. A p-value
inspected repeatedly as data accumulates is not a p-value; the pre-committed
endpoint was the whole frozen selection and that is the row above. The
widening to twelve targets was itself pre-committed before the corpus was
rebuilt, in `benchmarks/docking/README.md`. `rank_report.py` prints a
PARTIAL banner short of it.

**Stated as narrowly as the data allows**: this is *no ranking ability
detectable across within-assay congeneric series at this n*, on **twelve
targets spanning six structural classes**, with Vina at exhaustiveness 25 —
not *docking cannot rank*. Two series reach
+0.75 and +0.79. The oracle's own reproducibility is unmeasurable, since ChEMBL
carries no per-row uncertainty, so rho is bounded above by a quantity nobody
can measure while the docking's own repeatability is measured and is
essentially 1.

**WHAT THIS CLOSES FOR ROUTE 3.** RBFE was to be justified by docking's ranking
being inadequate. It is now measured as inadequate rather than assumed to be,
and the same corpus is the acceptance oracle a free-energy method would have to
beat — the benchmark outlives the null it produced.

**THE HISTORICAL RECORD BELOW IS SUPERSEDED AND KEPT.** It says ranking power
is unmeasurable here, which was true of every route it surveyed and false of
the one it did not — ChEMBL's `assay_chembl_id`. Kept rather than deleted
because the WAY it was wrong is the durable part: it enumerated the closed
doors carefully and read that as a closed question.
`benchmarks/docking/rescore_power.py`.

Route 2's acceptance criterion needs measured affinities. Measured
2026-09-03, every route to a set carrying them is closed from here: the
PDBbind hosts do not connect or 403, including the plain-`wget` CASF-2016
tarball URL that published evaluations still use; PDBbind+ is a JavaScript
app behind an account; Binding MOAD's domain now serves a commercial antibody
catalogue; Zenodo and figshare carry only other people's preprocessed
derivatives. RCSB's own `rcsb_binding_affinity` is present but sparse and
assay-heterogeneous — zero records for 1HSG, 3EML and 2RH1, and 104 for 4EY7
spanning Kd 8 nM to IC50 7120 nM for ONE ligand. **A 4000-fold spread across
assays is not a ranking oracle.**

So the split that shipped is not the 2A/2B this section first planned. What
IS measurable needs no external data at all, because every catalogued
receptor is deposited with its own ligand:

    MEASURED      docking power -- CASF's own protocol, crystal pose as truth
    MEASURED      how much the rescore REORDERS the same poses, no oracle
    NOT MEASURED  ranking power -- one ligand against another

**And the docking-power arm is a NULL RESULT, which ships.**
[source:quiroga2016] reports Vinardo improving docking on the authors' data;
across eight receptors it changes nothing detectable here — 6/8 within 3 Å
either way, mean displacement 1.45 against 1.46 Å. Eight targets cannot
separate functions differing by less than about one target, so that is "no
difference visible at this n", not equivalence.

**The ceiling row is where the information is:** the search found a pose
within 3 Å on 8 of 8, so both misses are SCORING failures rather than search
failures. 3EML's search reached 2.50 Å while the two scores picked 3.77 and
4.22; 8EF5's reached 0.52 Å while both picked ~4.4.

The reordering arm is what the shipped UI's refusal rests on: Spearman
between the two orderings of the same poses is mean +0.71, range +0.07 to
+1.00. On 3EML and 1HSG they order the poses almost independently.

Leakage **for this ranking-power / CASF-affinity question** is recorded as
`TRAINING_PROVENANCE_UNRESOLVED`, three-valued rather than clean/contaminated:
the CASF affinity tables are still the same closure as CASF-2016. The
pose-ranking engine prereg is a different question: as of 2026-11-04 the
catalog PDB-id overlap on PDBbind 2007 refined, Core 2013 official 195, and
BindingDB CSAR is empty (`benchmarks/docking/engine_core.py`).

**THE "WHAT WOULD REOPEN RANKING POWER" LIST THAT STOOD HERE IS DELETED, and
what it said is why.** It named two options in preference order: a CASF-2016
copy through a PDBbind+ account, or *"a curated affinity set assembled from
BindingDB/ChEMBL for targets already in the library, which is its own branch
with its own curation decisions and its own leakage analysis, and whose numbers
would not be comparable to any published table."*

**The second option is exactly what shipped**, down to the branch, the curation
decisions, the leakage analysis and the not-comparable-to-CASF warning the
report now prints itself. It was written as the fallback and it was the answer.
The list is deleted rather than kept because, unlike the survey around it, it
is a live *instruction* — a reader reaching it today would be told to go and do
a thing that is already done.

**CORRECTION, 2026-09-03: X-Score IS NO LONGER THE CANDIDATE, and the
paragraph below is kept because its reasoning about ΔVinaRF20 still
stands.** Two facts found while shipping the axis moved it. First,
[source:quiroga2016] §1: *"Vina uses an empirical scoring function which is
inspired by the X-score function"* — so X-Score is Vina's own ancestor and a
weaker independent second opinion than assumed here. Second, obtainability:
its public release is v1.2, ANSI C++ "tested on UNIX and LINUX", behind a
licence agreement, a registration and a server login.

**[source:neudert2011]'s DSX replaced it** on the science: knowledge-based
rather than Vina-derived, with an abstract reporting *"superior performance
with respect to docking- and ranking power"* and a statement that it is
*"freely available to the scientific community"*.

**BOTH OBTAINABILITY SPIKES ARE RUN NOW, 2026-09-07, AND THEY SPLIT.**

    smina   OBTAINABLE on Windows. conda-forge ships win-64, three
            artifacts, the newest REBUILT 2025-07-15 -- so the version is
            pinned at 2020.12.10 and the feedstock is live. That an
            artifact exists is not yet that a binary runs
    DSX     NOT OBTAINABLE. www.agklebe.de redirects to a live Klebe group
            page that still LINKS to a download area, a registration/login
            and DSX-Online -- and /download/, /register/, /login and
            /drugscore are ALL 404. No conda-forge package under three
            plausible names; zero GitHub repositories

**THE SPLIT IS AWKWARD, AND SAYING SO IS THE POINT.** DSX was the better
SCIENTIFIC candidate and is the unobtainable one; smina is obtainable and is
**Vina-derived**, so it cannot be the independent second opinion this axis
needs. Its default scoring *is* Vina's, and `dkoes_scoring` is a linear
regression -- fitted, by [source:koes2013]'s own account, on CSAR-NRC HiQ 2010
with CSAR 2012 held out as a test set, though [source:quiroga2016] names both
as training data. (This sentence said "fitted against CSAR 2012" until the
smina spike read the primary source.) Vinardo already failed to improve ranking
and Vinardo is Vina-family; adding a third Vina-family function tests the
`PoseRescorer` ABSTRACTION -- which is worth something, smina being both engine
and rescorer -- and does not retest the FAMILY question.

**So the rescoring axis has no obtainable independent second opinion today.**
That is a finding, not a gap to be filled by lowering the standard.
[source:mcnutt2021] (GNINA) and [source:ballester2010] (RF-Score) remain
registered as later candidates: the first's published gain is docking power
rather than ranking, which is the wrong ability for the question that is left,
and the second is an ML model trained on PDBbind, so the leakage rule applies
before it is fitted rather than after.

**X-Score was the candidate to start with**, not the benchmark leader.
CASF-2016's leader is **ΔVinaRF20**, a random-forest correction on top of
Vina — and the paper flags its own problem: it was *"calibrated on over 3300
protein−ligand complexes selected from the PDBbind"*, the authors
*"speculate that this overlap contributes to [its] outstanding
performance"*, and its results *"should be interpreted with care"*. That is
a training/test leakage warning from the benchmark's own authors, and this
project has already been bitten once by exactly that class (ESOL inside
AqSolDB). X-Score also beats Vina at ranking, is not an ML model, and raises
no such question.

    cost         a provider plus an external binary, in the shape
                 `DockingProvider` and `VinaEngine` already have
    dependency   external, user-installed, same treatment as Vina and ORCA
    risk         moderate -- a second score on a different scale, which is
                 the "one name, two quantities" trap this project has
                 recorded four times. It must be labelled and stored, never
                 mixed into one ranking.

**Acceptance: its own benchmark, and the leakage question asked first.**
Rank correlation against measured affinities on a set whose overlap with the
rescorer's training data has been checked — not assumed absent. The
redocking harness is the model: a number nobody can reproduce is not
evidence, and `benchmarks/docking/` already has the shape.

#### 3. Relative binding free energy — the correct tool, and the expensive one

For a congeneric series — same scaffold, one substituent differing — the
method designed for the question is relative binding free energy (FEP or
thermodynamic integration), not docking. It is what would actually rank
three fentanyl analogues.

    cost         hours of GPU per ligand PAIR, plus setup that is itself
                 a skill: parameterisation, solvation, equilibration,
                 lambda scheduling, convergence checking
    dependency   OpenMM, which this project has already measured as
                 installable -- 8.5.2 publishes cp313 Windows wheels, no
                 compiler and no conda (recorded in the missing-residue
                 spike)
    risk         high, and mostly of the silent kind: an unconverged
                 FEP returns a confident number

**Acceptance is the hard part and is why this is third.** A wrong FEP looks
exactly like a right one, so it needs convergence diagnostics reported
rather than a bare ΔΔG, and a published congeneric series reproduced before
any answer of ours is believed.

**THE GATE IS SATISFIED, AND IT IS NOT WHAT STOPS THIS ANY MORE.** This
paragraph read *"Do not start this before route 1 exists: without a measured
spread there is nothing to judge whether an FEP number is an improvement on the
docking score it replaces."* Route 1 shipped, and the 56-series benchmark went
further than the gate asked — it is not merely a spread but a **measured
inadequacy on a named corpus**, so a free-energy method now has something
specific to beat rather than a bar to clear in the abstract.

**WHAT STOPS IT IS A COST NUMBER, AND HERE IT IS.** Priced from the committed
per-series table (56 series, n = 5..14, median 12) against this section's own
5–12 GPU-hours per ligand pair:

    design                        edges   GPU-hours    continuous
    whole corpus, spanning path     582   2910- 6984   121-291 days
    whole corpus, cycle closure     962   4810-11544   200-481 days
    ONE median series (n = 12)       11     55-  132   2.3-5.5 days
    one smallest series (n = 5)       4     20-   48   ~1-2 days

**So route 3 at corpus scale is refused on cost, and route 3 on ONE SERIES is a
long weekend.** Those are not the same project at two sizes. The corpus-scale
version would be the comparison that settles whether free energy beats docking
here; the single-series version is one ΔΔG ladder, which is a demonstration
that the pipeline produces a defensible number on a case whose docking answer
is already measured. Only the second is reachable, and it should be written up
as the second rather than presented as a small first.

**And the corpus tells you which series NOT to pick.** `5I6X_CHEMBL1645847`
(ρ = +0.79) and `5I6X_CHEMBL808864` (+0.75) are the two docking already orders
well, so beating them proves least; the informative pick is a series with a
strong *negative* ρ and a wide potency span, where docking is confidently
wrong and there is real signal to recover.

**A single-series RBFE needs its own pre-registration before it starts** —
which series, which edges, convergence reported rather than a bare ΔΔG, and a
published congeneric series reproduced first. This benchmark has already
recorded what happens without one: an interim p-value that crossed 0.05 and
came back.

**SPIKED, AND THE PREDICTION ABOVE WAS EXACTLY RIGHT -- FOR THE WRONG
REASON.** `benchmarks/free_energy/` builds hydration free energies with
OpenMM and openmmtools and checks them against FreeSolv's published column.
Its first run failed that check on 3 of 5 compounds while **every leg
reported itself converged**, which is the "a wrong FEP looks exactly like a
right one" risk arriving on schedule. The cause was not convergence at all:
the run used the newest installed GAFF while the reference column is GAFF1,
and nothing in the stored result recorded which. So the diagnostics were
correct and the comparison was not, and no amount of convergence checking
could have found it -- only the external oracle did. Pinned and recorded
now, the acceptance test reproduces.

Measured feasibility, since the estimate above was a guess: **251 ns/day**
on Windows OpenCL and 266 on WSL CUDA for a 27k-atom system, putting an
RBFE pair at 5-12 hours and confirming the cost line. `git diff src/` is
empty for the whole spike.

#### What is deliberately NOT on this list

**Each of the three is refused on a LOCAL measurement now, where two of them
used to be refused on a citation.** That is the substantive change the null
made to this list: the arguments are the same and the evidence behind them is
this application's own.

- **More exhaustiveness.** **Refused on local evidence.** Across independent
  replicate halves the search orders the same ligands at a median ρ of
  **+0.990**, with only **60 of 3462 ligand pairs (1.7%)** swapping. A search
  that is very nearly deterministic in its ordering cannot be made to order
  better by running it harder — the disagreement with measured potency is not
  sampling, so it is the scoring function. [source:agarwal2022]'s convergence
  at 25 and [source:agboola2026]'s finding that doubling leaves *"six of eight
  gross misplacements unresolved"* are now corroboration rather than the
  argument.
- **Consensus scoring.** **Refused on local evidence.** Vinardo's median
  Δρ against Vina is exactly **+0.000** (95% [−0.104, +0.082]) while
  individual series swing by ±0.4 — `3HS4_CHEMBL2045715` goes +0.33 → +0.70
  and `5I6X_CHEMBL5042437` −0.07 → −0.75. So the second column buys ordering
  *diversity* and not accuracy, and averaging the two would be averaging a
  coin. CASF-2016's limited-gains finding stands behind that, and the "one
  name, two quantities" trap — recorded four times in this project — stands in
  front of it.
- **A general ML affinity predictor trained on PDBbind.** Unchanged, and the
  leakage rule that governs it is now demonstrated rather than asserted: this
  corpus's own bound was closed at zero compute cost and the null survived it
  (613 of 624 compounds ABSENT, ABSENT-only median +0.073 against +0.082).
  **Ask leakage of every model** — before it is fitted, not after. The
  similarity-bias literature is damning, CASF-2016's own reference list cites
  two papers on it, and CASF-2016's leader ΔVinaRF20 carries the warning from
  its own authors.

**AND ONE THING WAS NEWLY NOT-REFUSED, AND IS NOW SPIKED: smina.**
([source:koes2013]) It is the only candidate that is both an engine and a
rescorer, so it is the arm that tests whether `PoseRescorer` is a real
abstraction or a Vina-shaped hole -- **and nothing more: it is a Vina 1.1.2
fork, not an independent second opinion.** Spiked 2026-09-12 with every
comparison pre-registered before it ran; the record is
`benchmarks/docking/smina_oracles.json`, `smina_seam_ledger.json` and
`smina_docking_power.json`, and `git diff src/` is empty. Decided afterwards:
**stop at findings.** smina is not added to the application.

    binary              conda-forge win-64 build RUNS, no PATH change
    default vs Vina     AGREE, max 0.004 kcal/mol over 9 poses
    vinardo vs Vina     NOT ONE QUANTITY: smina 1.53-2.10 kcal/mol more
                        negative on every pose, see below
    reproducibility     same-seed re-docks byte-identical, both engines
    refinement          --minimize and Vina --local_only are different
                        operations (refined poses 0.126 A apart)
    docking power       6/8 in every arm at exhaustiveness 25, with the
                        shipped path reproducing the recorded table on all
                        eight rows first; n = 8 cannot separate them
    seam ledger         2 held, 3 adapter workaround, 3 interface change

**THE ABSTRACTION HALF-HOLDS, AND WHERE IT DOES NOT IS SILENT.** The shipped
`VinaDockingProvider`, with only its engine swapped, ran smina end to end --
once the adapter translated smina's output into the `REMARK VINA RESULT`
format `VinaEngine.dock` promises, using only numbers smina itself reported.
But `_attach_rescores` builds `VinaPoseRescorer` around whichever engine it
holds, so the rescore requested as "vinardo" was **silently computed by
smina's Vinardo**; a rescorer from a different engine than the search, or a
function outside `("vina", "vinardo")`, cannot be requested at all; and the
pose table names the column by function alone. The persisted `PoseScore`
keeps the engine id, so the stored record stays honest where the screen
does not. The three `interface_change_required` seams -- an injected rescorer,
an engine-qualified rescore id, per-engine function vocabularies -- are the
work any second engine would have to start with.

**THE VINARDO THIS APPLICATION SHIPS IS NOT THE PAPER'S IMPLEMENTATION.** smina
is [source:quiroga2016]'s own code. Vina 1.2.7 divides its Vinardo by exactly
1.3507 on every pose -- `--weight_vinardo_rot` defaults to Vina's N_rot weight
-- where smina weights that term 0; zeroing it in Vina leaves a residual of
-0.28 to +0.62 kcal/mol that is **unexplained**. The paper's text cannot say
which is intended: its Eq 1 sits in the section describing Vina and writes the
normalisation for neither function. None of this touches ranking -- Vinardo is
already a null there -- but it is why a "Vinardo" number from another program
must not be compared with this one.

**`dkoes_scoring` IS koes2013's published function, and it is not in kcal/mol.**
Its printed weights are Table 3's docked-trained coefficients, negated, to
every digit, and that table was fitted to pK. smina prints "(kcal/mol)" beside
it regardless.

### Mass spectrometry

**Shipped: the isotope envelope, deterministically.** `chem/mass_spectrum.py`
convolves an ion's composition against RDKit's own natural-abundance table.
Two callers, one engine: Elemental Analysis draws the molecular ion's
envelope beside its percentages — the picture the reference editor's own window
shows, reproduced to every digit it prints for 2,3-dibromobenzoic acid — and
a **Mass Spectrum** calculator carries the ionisation modes.

**The ion is a COMPOSITION, not a mass delta**, and that decides everything
downstream. A scalar expresses `[M+H]+` and cannot express `[M+Cl]-`:
chlorine is 3:1, so a chloride adduct brings its own envelope. Protonation
adds a proton and so is `1H` by definition; a potassium adduct is potassium
and carries its own 6.7% `41K` satellite whatever the molecule is. Eight
ions ship, `[M+2H]2+` among them, and **charge comes from the chosen ion
rather than a control of its own**.

Three things stated rather than assumed. Nominal binning divides the isotope
shift by the CHARGE — a +1 shift moves a 1+ ion by 1.0 m/z and a 2+ ion by
0.5 — and never rounds the exact m/z, because mass defect is
composition-dependent. Pruning touches the reported peaks and nothing else,
so no summary mass moves with a display threshold; at threshold 0 the result
is the *unpruned theoretical* distribution, which is still not "exact"
([source:snider2007] states the trade in the same terms). And a theoretical
distribution is not an observed one: ion sampling, detector response and
centroiding all move a measurement ([source:claesen2023]), which is why
`SpectrumBasis` distinguishes MEASURED / CALCULATED / PREDICTED and why the
chart says CALCULATED on its face.

Method context for the algorithm itself: [source:dittwald2014] and
[source:alves2014]. Neither supplies a number used here.

#### EI fragmentation — the gate, and why it is not open

A real EI spectrum is mostly fragments, and predicting them is a model
rather than arithmetic. It ships as `SpectrumBasis.PREDICTED`, visually
distinct from a calculated envelope, and only after:

- a documented cleavage model, named and sourceable rather than assembled
  from plausible bond-breaking rules;
- its source data;
- a validation corpus, with held-out evaluation on **untrained** compounds;
- stated limitations.

The literature spine: CFM-EI [source:allen2016] as the
directly applicable forward-prediction method; an excited-state molecular
dynamics treatment [source:wang2022], which is the argument that
EI is a real physical model and not bond-cutting; and a rapid subset-based
predictor [source:zhu2023]. Each is read before it is
registered, per `docs/sources.toml`'s own rule.

**Nothing about the current model solves this.** The engine can carry the
peaks; `MassPeak.label` is a string and a string is not a fragment
hierarchy.

#### MS/MS — a future extension point, not a near miss

Tandem spectra need concepts this model does not represent: a precursor ion,
a fragment-to-precursor relationship, isolation and activation conditions,
and a collision energy. References for when it is attempted: CFM-ID
[source:allen2014], CFM-ID 4.0 [source:wang2021],
MetFrag relaunched [source:ruttkies2016] as an architectural
contrast rather than an EI justification, and a benchmark on untrained
tandem spectra [source:bremer2022] — which aligns exactly with this
project's rule that plausible output is not validation.

#### Fine structure — what a peak cannot currently say

Isotopologues sharing a mass-number shift are collapsed into one nominal
bin, so a peak knows its shift and not its composition: whether 278.943 is
`81Br` or `13C + 79Br` is a question the current engine deliberately cannot
answer. Retaining isotopologue identity per peak is the extension;
[source:ipsen2014] is the route.

#### GC retention indices — a separate calculation

Not folded into the MS engine because both happen to use molecular
descriptors. A Kovats retention index is a predictive model, not element
masses, and it needs a sourced parameter table or model, a training/test
split, and a stated error against measured RI.

### Charts on calculator results

`ReportResult.charts` is a producer-declared presentation channel built to
the `spatial` precedent: a closed set of kinds, a validator that checks
STRUCTURE and fails closed, and a renderer that refuses a malformed
annotation rather than repairing it. `FactView` draws them above the facts,
inside its scroll area, so every surface that renders a report gets them.

**THREE KINDS NOW, and the field's name is broader than it reads.**
`StickChartAnnotation` (a line spectrum), `LineChartAnnotation` (a
quantity sampled across a range) and `DepictionAnnotation` (a picture
drawn ON the structure). The third is not a chart, so `charts` means
*producer-declared presentation annotations*; the shipped field keeps its
name because renaming one is churn, and `visualizations` is the migration
if it is ever wanted. Dispatch is by `isinstance` in one factory, so a
fourth kind costs a `|` on the union and an entry there.

**A KIND WITH NO WIDGET GETS A VISIBLE DIAGNOSTIC.** Refusing with only a
log line leaves an empty section, which is indistinguishable from
`charts == ()` -- the producer saying it has no picture. Those are
opposite facts, and the two failures are reported differently: a
malformed annotation is refused by the widget it reaches, while a valid
kind this build cannot draw says so on screen.

**Generic, and deliberately not mass-spectral.** The validator accepts m/z
of 1e6, intensities that sum to anything, sticks out of order and negative
heights — the moment it refuses one of those it has become a mass-spectrum
validator, and the diagrams below are not spectra. A chart is never derived
from the facts: elemental analysis emits "C: 55.34%" as facts, and a view
that parsed those into bars would have invented a picture the producer never
claimed.

**Lewis-site diagrams SHIPPED**, and the estimate above was right for a
reason worth keeping: it was a producer declaring what it found rather
than new machinery. `compute_lewis_sites` emits a `DepictionAnnotation`
colouring donor, acceptor and ambiphilic sites onto the 2D depiction —
ambiphilic in its own colour, because an atom that donates and accepts is
one fact rather than two.

What it did need was the render context. An annotation carries atom
indices and no geometry, so `FactView.set_structure_resolver` is how a
host that has a project supplies the molecule; a host without one draws a
sentence saying so rather than an empty frame.

And `VisualizationLayer` MOVED to `domain/` rather than being copied: it
had been "atom index → colour and label, renderer-independent" since
Phase 11 and is what the 3D viewer already consumes, so a second per-atom
map would have been the drift this project has paid for five times.
`ui/visualization.py` re-exports it, so none of the twenty-two modules
naming it changed.

Still waiting on that channel:

- **Electron-flow arrows and synthesis routes**, into
  `plugins/reaction_prediction`. An arrow claims a mechanism, so it needs a
  mechanism model — the same gate as EI fragmentation, for the same reason.

### Ready to build, with no science gate

Deterministic, small, and deselected from the branch above rather than
blocked by anything:

- ~~**The Lewis adduct partner-picker.**~~ **SHIPPED, both halves.** The
  settings dialog offers the project's own molecules through a `"smiles"`
  parameter kind, and `resolve_roles` works the orientation out.

  **IT ADDS NO NEW CHEMISTRY**: rule 1 is the Drago table's own published
  acid/base pairings, rule 2 is the `analyse` site check `predict` already
  makes, and there is deliberately no rule 3 — a tie is not broken on
  hardness, because `_hsab_line`'s own docstring records that a single
  point on the η axis gets BH₃/BF₃ against CO backwards.

  **It is structural ADMISSIBILITY, never an acid/base assignment.**
  Surviving `analyse` says the acid has somewhere to accept and the base
  something to donate — a precondition, not a thermodynamic determination,
  and every user-facing string says *orientation*.

  When both ways round are admissible — **the common case**, since
  ambiphilic sites make any pair of ordinary organics work either way —
  both orientations are reported and neither is ranked, which is the
  refusal `_hsab_line` already makes. When neither works, both specific
  reasons survive rather than collapsing to "partner invalid".

  Provenance carries three axes, not one role: what was **requested**,
  which **orientation** was used, and **how** it was decided. Five states
  come out pairwise distinct, and the fifth is why — `auto → acid` and an
  explicit `acid` produce the same orientation and must still be tellable
  apart.
- ~~**Per-molecule selection in Batch.**~~ **SHIPPED.** A collapsible
  "Molecules" section above the property filter, ticked by uuid, everything
  ticked by default — so a project nobody narrows behaves exactly as it did.

  **THE PLUMBING WAS ALREADY RIGHT AND THE PANEL WAS THE OFFENDER.**
  `batch_service.py` has carried *"THE REQUEST IS THE AUTHORITY ON SCOPE"*
  since batch mode was rebuilt; `_run` rebuilt the project's molecule list
  **three** times — for the cost estimate, as `molecule_uuids`, and as the
  payload. One resolved, frozen `selected_molecules()` feeds all three now,
  with the uuids DERIVED from that list rather than read a second time.

  **AN EMPTY SCOPE IS REFUSED AT THE PANEL, and that is the whole trap.**
  `batch_service` reads an empty `molecule_uuids` as *"everything given"* —
  a deliberate contract with its own tests — so unticking every molecule and
  pressing Fill table would have run the WHOLE PROJECT, a bug that looks
  like correct behaviour. The service keeps its convention; the panel
  refuses, mirroring "Tick at least one property first."

  That contract is also what makes the CONTROL test's vacuity the crux: a
  scope control that does nothing sends an empty list and is
  indistinguishable by outcome from the correct default, so the guard
  asserts the widget's own ticks as well as the request.

  **"Select all" / "Clear selection" still mean PROPERTIES**, forced by a
  help contract rather than by preference: `batch.select_all`'s declared
  text is specific to properties and to the filter, and rewriting it under
  the same `help_id` would be reusing an id for a different concept. The
  molecule list has its own explicitly-named "All molecules" / "No
  molecules" pair.

  Not remembered between launches: a property id names a definition that is
  the same in every project, while a molecule uuid belongs to one project
  file. Five mutation arms, five caught — including the request widening
  ALONE, which reddens exactly one test, because the service clamps the
  payload by the request and either half alone is otherwise equivalent.
- ~~**A Batch / Compare organisation pass.**~~ **MEASURED, and it was one
  specific defect rather than an organisation problem.** This bullet was
  bare — written before Batch was rebuilt on the Properties model, and
  naming no observation. `benchmarks/visual/batch_and_compare_organisation.json`
  drives both panels; what it found is below.

  **The width work holds.** At the dock's 420 px default, Batch reports
  `minHint=109` and Compare `minHint=128` against the 280 px floor, with
  `viewport=416` against `content minHint=159` — so neither panel forces a
  width no dock can satisfy, and the horizontal scrollbar this file records
  on the Batch panel is gone. Squeezing the window to 1100 px changes
  nothing. `visual_check` reports **0 findings** on both surfaces, at the
  default width and squeezed.

  **THE ONE DEFECT WAS A CLIPPED COLUMN HEADER, AND THE ORACLE COULD NOT
  SEE IT.** `_render_table` never sized its columns, so each stayed at Qt's
  default section width — and **a `QHeaderView` OVERFLOWS rather than
  eliding**, with centre alignment costing both ends: "Substance
  classification" rendered as `ostance classificat`. Every test in
  `tests/test_batch_panel.py` was green and `visual_check` reported nothing,
  because a header is painted by the VIEW and the geometric oracle walks
  CHILD WIDGETS. Fixed by sizing the columns once per rebuild, and guarded
  by `test_every_results_column_is_wide_enough_for_its_own_header`, which
  measures each section against its own header's font metrics and asserts
  its own setup first.

  **The honest limit this exposed**: `visual_check` reaches 12–13 painted
  items on Batch and 5 on Compare, against 40 on Properties. Both panels are
  mostly item views, whose contents are not child widgets — so a clean
  result there is a much weaker statement than the same result on a
  form-shaped panel, and this defect class needs a guard of its own kind.

### Recipes, derived scores and the assistant's bridge (2026-10-12, updated 2026-10-30)

Phase 1 (the assistant reads and runs calculators, and asks before anything heavy) is merged: `docs/AI_CALCULATION_BRIDGE.md`. **Phase 2 is
built** (on 2026-10-12 it was designed and not built; the slices merged between 2026-10-13 and 2026-10-16): the recipe model, the run record, the
Lewis pairing, its window and the kept answer in Results, and the preregistered BH3/CO gate, PASSED on 2026-10-13 (`docs/RECIPES_DESIGN.md`); and derived
scores, slices 1 to 4 and their follow-ups, including scores over 3D numbers (`docs/DERIVED_SCORES_DESIGN.md`).

**Phase 3** (ORCA calculators, each behind a preregistered benchmark): proton affinity and gas basicity passed their benchmark (#398) and the calculator is LIMITED and shown by default since 2026-10-23 (`docs/PROTON_AFFINITY_DESIGN.md`); X-H bond dissociation enthalpy's benchmark was PARTIAL on 2026-10-21, its held-out arm PASSED on 2026-10-23, and the calculator is LIMITED and shown since 2026-10-25, with the restart protocols and what they found in `benchmarks/restart_v2/` and `benchmarks/restart_v3/`; Fukui functions (built 2026-10-18) failed two preregistered gates, the first by 0.0014 on one quantity and the second, on De Proft et al.'s tables, with 33 of 47 numbers within 0.02, so they are offered as experimental and not validated (`benchmarks/fukui_gate/PREREGISTRATION.md` and `benchmarks/fukui_gate_2/PREREGISTRATION.md`).

**Phase 4** (the synthesis helper, `docs/SYNTHESIS_HELPER_DESIGN.md`): Stage 1 is built, plans are saved in the project file, and the planner's quality was measured three times. Protocol 2 (2026-10-22) put the patent route among the first 10 shown for 41.7% of 300 patent targets, and slice 3 ranks and caps the routes as it measured; protocol 3 (2026-10-24), on 51 routes from journal papers newer than the model's training data, read lower, 13 of 51 (0.255), and that figure is quoted beside the patent one in every plan. **Set Up Automatically** on the AiZynthFinder External tools tab builds the sidecar environment (#572, 2026-11-10); the planner is still never imported into OpenChem's interpreter.

**Built 2026-10-30:** the assistant can read the ORCA runs a person made (`read_quantum_runs`), and can ASK for a single ORCA job (`run_calculator` on `orca.sp`, `opt`, `opt_freq`, `nmr`, `nmr_coupling`, `delta_scf` or `led`): a card with the settings and the cost, and ORCA starts only if the person approves it, by the Quantum Chemistry panel's own Run rules (`docs/AI_CALCULATION_BRIDGE.md`, sections 15 to 17). Proton affinity followed the same day (a fixed protocol: the card states the base, the job count and whether it was measured; section 18), then bond dissociation (the same, with the bonds it would compute listed and the ones it leaves out named; section 19) and the tautomer distribution (the three settings and the job count its enumeration gives, the default conformer search; section 20). A bond card past six classes keeps an O-H, N-H or S-H before a C-H, and an approved job has a **Stop job** button on the assistant's panel (section 21, 2026-11-01). NMR on the tautomers of a finished distribution followed (`orca.tautomer_nmr`, a card bound to the stored run; section 22), then Fukui functions (`orca.fukui`: a card that counts the jobs and states the experimental stage; section 23). **Still not built:** a card for particular bonds chosen on it (Fukui followed, and the live provider runs: see the handoff below). `docs/WHATS_NEW.md` is a tour of all of it.

**Handoff, 2026-11-03 (the assistant track).** *Built since:* the live provider runs and the three provider routes (section 24 to 28 of `docs/AI_CALCULATION_BRIDGE.md`): a local Ollama model, the Claude CLI and the Cursor CLI all take the assistant's tools, each run once live through the real panel; a bound and a retry for a local model's runaway and empty replies; and `plugins/ai_assistant/reply_check.py`, which says under a reply when it claims a waiting approval that is not showing or states a number the model was never shown. Nothing the assistant does ever starts a job without a person's Approve, and no live run has found otherwise. **Open, roughly in the order worth doing:**

1. **DONE 2026-12-03: the repeated six-question run on both CLIs** (`docs/AI_CALCULATION_BRIDGE.md` section 29). Cursor with Grok 4.5 Low and with `cursor-grok-4.6-low`: 17 of 17 (the Cursor default is now pinned to `cursor-grok-4.6-low`, because a blank model follows the person's own Cursor setting, which can be a far costlier tier); `composer-2.5` 16 of 17. The Claude CLI failed the same question both times it was run (it never called `run_calculator` for the proton affinity): 16 of 17 twice, so a Claude CLI recommendation waits on a model that does not, or on a nudge in the written protocol.
2. **The Anthropic and OpenAI API providers have never had a live run.** They need a key from Alex; the other three routes were chosen so that a key is not required, and the API stays selectable.
3. **DONE 2026-12-03: the approval path on a live model.** Cursor and the Claude CLI each passed 6 of 6 (card, Approve, real ORCA on water, then "What did it give?"): both read the run with `read_quantum_runs` and stated no unread number; the reply check flagged nothing.
4. **The reply check's gaps**: a model that says "let's try again" and stops; a claim that a job is running or finished (the application knows both); a derived number the model computes honestly is flagged as unshown. Each is a state or a pattern the application could check; none is built. One false positive was found and fixed on 2026-12-03: an OFFER ("which would create a preview card on your screen") read as a claim, so a sentence with would, could, can, might or if no longer counts as one.
5. **`qwen2.5:14b` is not reliable enough for the tool loop** (about 4 cards in 10 action prompts, empty replies, false claims, a 41% CPU split on an 8 GB card). Another local model, or a documented recommendation, is open.
6. **Cursor isolation is one measured deny rule.** Its agent cannot have its own tools switched off; only the Read rule in the scratch folder's permissions file was shown to matter (a control run without it reads the file). Run `tools/check_cursor_cli_isolation.py` (and its `--without-permissions` control) after every Cursor update, and stop using `cursor_cli` if read GOT THROUGH. The shell, write, web and MCP rules were never shown to do anything on this machine. Re-run 2026-12-03 on Cursor 2026.10.22: read, shell and write blocked with the file, read GOT THROUGH without it (the control), as before.
7. **Smaller:** the Configure dialog's model lists for the CLIs are a best guess, not read from the accounts; a card for particular bonds chosen on it, conformer averaging and solvent for Fukui and the ORCA jobs are still not card settings; the merged `claude/ai-*` branches are still on the remote.

*How to run a live check:* Ollama running with the model pulled, then `OPENCHEM_DRIVE=benchmarks/visual/<script>.json uv run --no-sync python -m openchem.main`; `docs/WORKTREE_AND_TOOLING_NOTES.md` (`reference-live-provider-runs-and-background-jobs`) has the traps (waiting on a background run, killing one, heredocs, a runaway model). The scripts that assert what a good model would do report what THAT model did: a failure of one is the measurement, not a broken script.

### Visualization

Per-atom colouring on 2D and 3D from one shared `ColorScale`; molecular
surfaces (vdW/SAS/MS/SES); surfaces coloured by a continuous scalar field
(point-charge electrostatic potential, verified by correlating rendered
vertex colours against the supplied field, r = −0.96); a continuous 2D
property heat map; residue colouring driven by real docking interaction
data; and structure grids for multi-structure results.

### Explaining itself

Every interactive control carries a declared *help contract* — what it
means, at what tier of care, and the source behind any external claim — of
which the tooltip is one rendering. The guard checks the STRUCTURE of that
declaration and never the prose, because a check for "has a non-empty
string" degenerates into `tooltip = "Options."`, and it is guarded from
both sides: a contract may not be a degenerate string, and a well-formed
but uninformative one must be accepted rather than graded.

**Complete: 355 of 355 controls, 219 distinct concepts, 53 of them
interpretation-sensitive.** The staged-migration fixtures are deleted and
the invariant is now a single assertion, so a control added without a
contract is a failing test rather than an entry in a backlog.
`tools/list_tooltips.py --help-id <id> --context` prints the authoring
brief for one control: its label, tier, docs anchor, source provenance and
the standing prohibitions.

### Calculator explainers, and finding the paper behind them (2026-10-11)

**Built:** the mechanism and the partial-charge family (`docs/explainers/`, `tools/calculator_explainers.py`,
`tests/test_calculator_explainers.py`). A calculator's reference entry now says what it DOES, not only what it
needs and refuses, and each stored method code is decoded (`eem_bultinck2002_part1` is EEM with Bultinck et al.
2002 part I's parameters). 68 calculators are still in `EXPLAINER_DEBT`; the order is by user value: Shape and
surface, Solubility and pKa, Drug-likeness, Topology and stereo, Identity and naming, Spectra and energy,
Structure generation, then the rest of the charge group. Wherever one calculator offers several methods that
differ in what they were built from (polarizability, alignment, the pKa predictors), the same side-by-side
table the guide now has for the charge models is owed.

**Deferred: a "Find in my library" action on each reference in Help, through Knowledge Vista.** The Help window
now prints each source as a citation plus its DOI as plain text, and that is the first screen in OpenChem that
shows a paper's identity, which is the thing `services/knowledge_vista.py` said it was waiting for. The shape:
with Knowledge Vista configured (Settings > External tools), a DOI in Help gets an action that runs
`kv --json search doi:<doi>`, then `kv locate` and `kv open` at a page, and with it absent or the paper not in
that person's library the action is simply not offered (or offers to copy the DOI). **It never ships or links a
paper**: each person's library is their own, so what it finds differs per person, and the documentation must
stand on its DOIs and search keywords alone for everyone else. Two rules carry over from the explainers: no URL
in authored text (a DOI is built to outlive a site, a link is not), and Knowledge Vista stays optional.

**Decided: which van der Waals radii (2026-10-11, updated 2026-10-12).** Bondi's own list (`chem/vdw_radii.py`) is now the one
table behind Ligand Steric Bulk (`steric-v2`), the accessible surface and van der Waals volume (`surface-v3`) and the
projections and Geometry (`geometry-v3`); results saved by the earlier methods are kept and labelled. Hydrogen 1.10 was not
adopted (it errs 7.7% on Bondi's own published volumes). An older Geometry result's "Bondi" line loads with a reader's note.
Still open: what to do about the docking table's metal radii. Alvarez 2013 puts iron at 2.44 angstrom against the table's
untraced 1.56, and measuring the pose analysis showed the real defect: a ligand donor bonded to a metal is also reported as a
steric clash, whatever the radius (a fix is on its own branch). `docs/VDW_RADII_ASSESSMENT.md` has the evidence.

**Deferred, maintainer side:** replace the filename in `sources.toml`'s `local` field (a locator that drifts, and
the subject of the deferred Sci Downloads naming round) with a `kv` lookup by DOI or hash, and add a coverage
report of which registered sources the maintainer's library lacks, which is the list of papers to fetch before
the next explainer family is written.

### The paper library: move it off D:, and make its location one setting (recorded 2026-10-19)

**Decided (Alex, 2026-10-19):** the whole `Sci Downloads` folder moves to `E:\My Area\Documents` (so it becomes `E:\My Area\Documents\Sci Downloads`), on the 8 TB drive, because the library keeps growing. **Not today**; this records the plan and what it touches, so that
it is not rediscovered.

**What was measured (2026-10-19).** The library is 2.41 GB in 1,965 files in 53 folders (838 PDFs make 2.03 GB; the rest is text, structure files and spreadsheets), plus `Sci Downloads.index.sqlite`, 334 MB, beside it (the full-text index of
`tools/library_index.py`). E: has 5.3 TB free and the target folder does not exist yet. **So the copy is minutes; the cost is the path references.** No environment variable and no OpenChem setting names the library today (checked in the user and machine
environment and in the application's registry settings). The PDF tools (`tools/library_index.py`, `tools/index_literature.py`, `tools/index_pdf_library.py`) already read `OPENCHEM_PDF_LIBRARY` before falling back to a hard-coded default, so they
need only the variable set. What does not read any variable: `tools/build_hansen_tables.py`, five benchmark scripts that read a supplement folder or a PDF there (`ionescu2013_benchmark.py`, `ionescu_eem_check.py`, `eqeq_check.py`, `nistor_extract.py`,
`mathieu_eem_check.py`) and `tests/test_periodic_charges.py` (seven places); the Schindler check reads a variable of its own name, `OPENCHEM_SCI_DOWNLOADS`; and fourteen `local =` entries in `docs/sources.toml` hold an absolute path although the field
is documented as a filename. The Vina executable, ORCA and the `.ocsproj` project files live elsewhere and are not part of this move.

**Order of work.**
1. **Make the location one setting, before moving anything.** `OPENCHEM_PDF_LIBRARY` is the name the tools already use: the seven places above read it (falling back to today's path), the Schindler check accepts it as well as its own name, and the fourteen
   absolute `local =` paths become filenames. That can be done today without moving a file, and makes the move a one-line environment change.
2. **The move.** Close whatever holds the folder (Claude sessions, a PDF reader). Copy with `robocopy /E /COPY:DAT /DCOPY:DAT`, compare the file count and a sha256 manifest (`OPENCHEM_PDF_LIBRARY=<new folder> python tools/index_literature.py --check` already verifies every held
   file against its hash), copy the index beside it (or rebuild it with `tools/library_index.py update` if it keys files by path), set `OPENCHEM_PDF_LIBRARY` at user scope, rename the old
   folder `Sci Downloads.OLD`, and delete it only after a week of normal use.
3. **Point the assistant's sessions at the new folder.** The additional working directory is agent-control configuration, so it gets its own show-the-diff-and-approve step.
4. **Keep a second copy.** One big disk is one failure. The library is small enough to mirror (`robocopy /MIR`) to another drive after the move; the sha256 manifest of step 2 is what makes a restore checkable.

### Naming, and the annotation engine underneath it

Structure-to-name offline and deterministically via the vendored IUPAC
engine, plus PubChem lookup and OPSIN parsing, each result labelled with
its source and exactness. See the section below — this one was overturned
three times in a day.

The engine also works out ring systems, functional groups, stereocentres
and atom numbering on the way to a name, and all of that used to be
discarded with the tree. `chem/structure_annotation.py` keeps it: four
registered calculators colour those onto the 2D and 3D depictions,
`name_fragment()` names a selected substructure as a substituent, and
`name_derivation()` returns the parse tree a name was built from. An
`explain_naming` tool hands the AI assistant that record so "why is this
carbon numbered 4?" is answered from the engine rather than from
recollection.

Coverage was measured BEFORE any of it was built on, and the numbers
decided the build order: ring systems reach 45.3% of heavy atoms and
functional groups 19.7%, both on every molecule, while IUPAC locants reach
34.8% and **76 of 181 corpus molecules get none at all** — a retained name
carries no derived numbering. The three that work everywhere shipped
first, and the locant view states its coverage rather than rendering a
blank.

### Regulatory intelligence

Which frameworks have something to say about a structure — deliberately
NOT whether it is legal. `chem/regulatory/` holds a rule language, a
screening engine, an OPSIN-backed build step and the rulesets it produces.

The shape worth knowing: a rule separates the regulation's **verbatim
text** from our **machine reading** of it, carrying the assumptions made
and limitations accepted, because clauses like "except", "other than" and
"and its salts, isomers, and salts of isomers" become implementation
decisions the moment they are turned into a pattern. Confidence is capped
mechanically by whether the quote is present, so a rule cannot claim to be
verified against a statute nobody pasted.

Ships all three CWC schedules, the US DEA listed chemicals and OSHA's
Table Z-1 permissible exposure limits. Every other domain — controlled
substances, export controls, transport, environmental and the rest —
registers EMPTY and says so in the coverage report, because an absent
domain is invisible and reads as "nothing applies". **Nine of the twelve
domains are still empty.** Adding one is a JSON file and a build run, not
a code change — **for an IDENTITY or STRUCTURAL-FAMILY domain.** The
qualification is not pedantry, and occupational exposure is the measured
counter-example: a QUANTITATIVE domain carries limits, units, averaging
periods and footnotes that `Rule` had nowhere to put, so it needed a model
extension before any JSON was worth writing. That extension is two value
objects (`SourceLimitFact`, `QuantitativeLimit`), two enums, a
`SourceSnapshot`, and one additive field — and the four rulesets that
predate it load byte-identically, which is the compatibility boundary that
had to be guarded rather than assumed.

| ruleset | domain | entries | encoded | shape |
|---|---|---|---|---|
| CWC Schedule 1 | chemical weapons | 16 | 14 | structural families, four precursors, the 2019 additions |
| CWC Schedule 2 | chemical weapons | 14 | 14 | eight identities, six generic families, three exemptions |
| CWC Schedule 3 | chemical weapons | 17 | 16 | identities and precursors, all industrial chemicals |
| 21 CFR 1310.02 | drug precursors | 49 | 47 | identities, two salts by expression |
| 29 CFR 1910.1000 Table Z-1 | occupational exposure | 390 | 236 | identities by NAME, each carrying its printed limit |

**An identity comes from the CAS the statute prints, never from the
chemical's name — AND TABLE Z-1 IS THE REGULATION THAT SAYS OTHERWISE.**
Its footnote (c) reads "The CAS number is for information only.
Enforcement is based on the substance name", and 176 of its 610 rows print
no CAS at all, so an identity anchored on the CAS there would rest on
something the regulation itself calls informational and would drop a
quarter of the table. Neither rule is wrong: the CWC Annex treats the CAS
as part of the listing and Z-1 prints one as a convenience. **The rule is
to anchor on whatever the regulation treats as the identifier, and to let
the regulation say which that is.** The measurement below is the CWC case.

Measured over Schedule 2 and 3's 27 named chemicals:
the statute's CAS resolved for all 27, a name resolver agreed with it for
26, and asking only "does the name resolve" would have shipped two wrong
structures — sulfur monochloride (both resolvers give a one-chlorine
species where the entry lists Cl2S2) and dimethyl phosphite (OPSIN returns
an anion for a neutral substance). `sources/README.md` carries the rule
and the numbers.

**NOT EVERY STATUTE PRINTS AN IDENTIFIER, and the drug-precursor ruleset
is anchored differently because of it.** Three were checked and only one
does: the CWC Annex gives a CAS beside every named chemical, while 21 CFR
1310.02 uses DEA chemical codes, the EU precursor annex uses CN codes, and
the UN 1988 Convention Tables give names only. So each DEA identity rests
on two independent structure derivations agreeing instead — OPSIN and
PubChem resolving the name alike, or, where OPSIN cannot parse the name
(most trivial names), PubChem's own systematic name for the structure
parsing back through OPSIN to the same structure. Measured over 49
entries: 32 by direct agreement, 14 by that round trip, 1 on connectivity
alone, 2 refused. Each rule records which route it took.

**The five unencoded entries are visible and countable**, not quietly
absent: saxitoxin and ricin, where a structural rule for a protein toxin
is meaningless; Schedule 3's diethyl phosphite, where PubChem's record for
the CAS the entry prints is a cation and OPSIN returns an anion, so
neither resolver reaches the neutral substance listed; and red and white
phosphorus, which are allotropes — the same element in different solid
forms, listed as separate entries, and not distinguishable by structure at
all. A hand-typed structure would not be traceable to the statute.

**Where the rules over-report, they say so on the finding.** Schedule 2's
entry B.4 opens "except for those listed in Schedule 1" and nothing can
exclude another ruleset's members, so a Schedule 1 organophosphorus agent
matches both; Schedule 3 carries no "and corresponding salts" wording
while the engine strips counter-ions anyway. Both are declared rather than
silently applied.

Licensing shaped the data model and is recorded in
`chem/data/regulatory/sources/README.md`: no CAS Registry (proprietary to
ACS), no DrugBank (CC BY-NC, incompatible with GPL), no ACGIH TLVs (OSHA
PELs are public instead), no IATA DGR (UN Model Regulations instead).

### A Settings page — deferred, and what it would hold

**SHIPPED (2026-09-14)** as one window, **Edit ▸ Settings…** (Ctrl+,), that
also holds the External Tools tabs. Three of the four behaviours below became
settings. The fourth, results across an update, is deferred: see its
correction below. "Next up" below says what changed from the plan and why.
The rest of this section is the record of why the page waited.

**Deferred by decision (2026-09-13), not blocked by anything technical.**
The application has preferences scattered across dialogs (External Tools,
the data root, per-dialog directories) and no single page for them. Several
behaviours built in the results-persistence and docking work are fixed
choices that a person could reasonably want different. Alex asked for them
to be written down rather than turned into settings before a page exists to
hold them, because a setting with no discoverable home is worse than none.

What a Settings page would expose, each with today's fixed behaviour:

- **How the rail treats panels.** Today: one managed panel at a time in its
  area, and a panel the user placed stays on screen. The alternative is "the
  rail never hides anything", with tabs as the only grouping. *Shipped as the
  first half:* with the setting off nothing is hidden, and each panel closes
  from its own title bar. Panels are not tabbed automatically; a drop onto
  another panel still makes a tab.
- **Recovery copies.** Today: on, written 5 s after a change, under
  `<data root>/recovery`. A setting would cover on/off and the delay.
  *Shipped as written.*
- **Saved results across an update.** Today: the always-on set is
  recomputed once after an update, and results run by hand are kept. The
  alternative is to also mark hand-run results stale after an update, or to
  keep the always-on set too. *Not shipped.*
  - **Correction (2026-09-14).** This entry said hand-run results were kept
    "and labelled with their build". They are not labelled. The store records
    each result's application version (`StoredResult.application_version`),
    but nothing on screen reads it; checked by searching `ui/` and `app/`
    for any reader.
  - So a setting that marks results stale or historical by build would act
    on a distinction the user cannot see. **The label comes first:** Results
    and the Atom Inspector must show which build computed a restored result.
    That label is the unblocking condition for the setting.
- **Revisions kept per molecule** (`MAX_REVISIONS`, today 8), which trades
  memory for undo without recomputing. *Shipped, counted per calculation
  input*: see "Next up" for the defect that counting them together had.

Unblocking condition: the page itself, with a place for each existing
preference, so that these arrive as entries on it rather than as the reason
it was built.

### The fresh, frozen naming sample (drawn and scored once, 2026-10-10)

The census's 98.35% exact (2026-10-10) is a TUNING score: every round since 12 took its targets from the census's failing rows, so the engine was fixed against it. `fresh_v1` is
the honest number: 2,000 unenriched PubChem molecules (CIDs 1000*k + 875, the census's filter, minus every other population and the census), drawn before anything was known about
them, registered frozen, and scored once with `naming_stage_artifact.py --final-evaluation --only fresh_v1` on the engine of commit `a5c2468` (naming round 38 included).

**Result, aggregates only (no row was read):** 1,951 of 2,000 (97.55%) name the molecule (336 exact, 1,614 equivalent, 1 tautomer); 17 (0.85%) name another molecule; 16 (0.8%)
are unreadable by OPSIN; 6 (0.3%) keep the skeleton and lose stereochemistry; 10 (0.5%) are rows where the canonical-SMILES and InChIKey gates disagree. The census, on its own
(different, tuned-on) scale, reads 98.4% exact, 0.3% wrong molecule, 0.35% unreadable: the unseen sample's wrong-molecule rate is about three times the census's. The two reports
define their classes a little differently, so compare the pattern and not the last digit.

**The rules for it:** no fix is made to a row of this sample; it is not a candidate list. Round 39 and later check it only with `naming_stage_artifact.py --frozen-impact r49-fresh-v1,r50-final-evaluation,r38-final-evaluation` (each frozen set is compared with the first listed stage that sealed it; round 40 re-scored fresh_v1 once, 1950 -> 1951 of 2000 reading back, round 41 again, 1951 -> 1956, round 42, 1956 -> 1961, round 43, 1961 -> 1962, and round 44, 1962 -> 1964)
(counts only) and say so when a change moves it. When a future round has spent it as a measurement, it draws the next one, at a new unused offset.

**What drawing it taught (so the next draw does not repeat it).** The first version asked for one CID per request at 4 a second and was answered `429 Too Many Requests` after about
400 answers, for over an hour. The shared `naming_census_build._fetch` reads any status but 500/503 as "no such compound", so a 429 silently became absence and the draw would have
selected a sample shaped by when the throttle began. `naming_fresh_draw.fetch_batch` asks for 100 CIDs per request, waits out a 429 (`Retry-After`, else 60 s doubling), records a
CID as absent only on an actual answer, and stops with a resumable error if throttling persists; the same draw then ran in four minutes. On Windows `pkill` does not exist, so the
first process kept running for 15 minutes after I thought it was stopped: stop a background draw with `Stop-Process` and confirm it is gone.

## Naming — resolved, and how

Structure-to-name went through three answers in one day. Recorded because
each one was overturned by measurement, and the record is what makes the
next reassessment cheap.

**What the naming engine still gets wrong, and the order to work on it,** is
[`NAMING_LIMITATIONS_PLAN.md`](NAMING_LIMITATIONS_PLAN.md): one inventory of
every open item from rounds 3 to 89 with a class, a priority and a closure
criterion, so that a naming round starts from a justified target.

**STOUT is dead, and has now been REMOVED from the codebase.** The address
compiled into `STOUT-pypi` 2.0.5 returns 404, the whole storage bucket 404s
on a listing, and the upstream repository no longer exists on GitHub. Not
recoverable from here, and re-checked since.

It is gone rather than merely disabled because it is also OBSOLETE: the
vendored nomenclature engine names structures offline, deterministically,
and scores 181/181 on `benchmarks/naming` — where STOUT was a neural model
that produced a fluent, confident name for any input including a wrong one.
Keeping a tab whose only button could never succeed, plus a sidecar
installer for weights that do not exist, cost clarity for no capability.

Deleted: `chem/stout_providers.py`, `chem/stout_runner.py`,
`services/stout_setup.py`, the External Tools tab and its tests. Java STAYS
— OPSIN (name-to-structure) is a Java library and is the surviving consumer.
A cleanup-only entry remains in `services/sidecar_inventory.py` so anyone
who installed the ~1.5 GB environment before the removal can still reclaim
the disk from the Storage tab; it offers no reinstall, because there is
nothing left to install.

**Do not re-add it** unless upstream republishes weights AND it can be shown
to beat the vendored engine on `benchmarks/naming`. The second condition is
the harder one.

**The ML replacement was rejected on evidence.** `SMILES2IUPAC-canonical-base`
scored 71% against the benchmark below — but split by whether PubChem already
had an answer, it was 87/118 where a lookup already worked and **1/6 where it
did not**. It had learned the distribution of known compounds, not the naming
rules, and 1.1 GB of torch to be right one time in six on the only cases that
matter is a bad trade. It also crashed on every stereochemical input.

**What shipped is deterministic.** A vendored Blue Book engine
(`src/openchem/vendor/`, see ARCHITECTURE.md) scores 181/181 with
stereochemistry 11/11, needs nothing beyond RDKit, and runs in ~12 ms.
The stack is PubChem first (exact, curated), then the engine (derived,
verified by OPSIN round-trip), with OPSIN also serving name-to-structure.

`benchmarks/naming/` is the permanent regression check — 181 molecules
scored by round-trip, not string equality, with failures classified so that
"99% correct" cannot hide *which* 1%. Adding an engine means producing a
predictions file and running one command. Do that before believing any
future claim that something is better.

**Still open:** metformin is a `gate_disagreement` (canonical SMILES and
InChIKey disagree over a tautomer, surfaced rather than scored as wrong).
Solvent-dependent and 2D-correlation naming remain out of scope.

## Future extension point — ML Calculator Plugins

Not a phase, not built — a documented starting point so this doesn't get
rediscovered from scratch later. hERG inhibition, CYP inhibition, Ames
mutagenicity, and similar endpoints genuinely need a trained model; no
lightweight rule or SMARTS catalog substitutes for one honestly (see the
calculator-expansion phases' own deferred lists — every attempt at a
verified lightweight hERG/CYP path came up empty, most recently checked
for a redistributable ONNX model with the same result).

The extension point for this already exists, no new core code needed:
`CalculatorRegistry.register()` (`services/calculator_registry.py`)
accepts any `Callable[[Chem.Mol, str, dict], ScientificResult]` — a
plugin (via the existing `plugins/` loader) can register a PyTorch-,
ONNX Runtime-, or other framework-backed calculator today. Model
version, confidence, and applicability domain don't need new fields
either: `Provenance.parameters` (a free `dict[str, Any]`, already carried
on every `ScientificResult`) is where a plugin should report them, e.g.
`Provenance(created_by="my_herg_plugin", method="hergpred-v1.2",
parameters={"confidence": 0.87, "applicability_domain": "in"})`.

### ML NMR shift prediction — trained locally, measured, not adopted

**This section previously read "NO-GO on Windows" and that framing was
wrong.** Windows was the wall the first spike happened to hit; it was
never the binding constraint. Two things have since been established, and
both outrank it.

**First, every pretrained option is licence-blocked, which would have
blocked on Linux too** (verified 2026-08-03):

- `thejonaslab/respredict` — the repository is now a **404**.
- `thejonaslab/fullsspruce-public` — **no licence file of any kind**.
  This document previously recorded it as MIT; that was simply wrong, and
  it is the correction that matters most here. No licence means all
  rights reserved: it cannot be vendored, shipped, or redistributed, on
  any platform.
- `stefhk3/nmr-respredict-docker` — likewise declares no licence, and
  ships only a 13C model.
- Hugging Face carries **no NMR shift model at all** (searched four
  ways).

So WSL and Docker, offered above as the "real routes", would not have
helped. They solve a compiler problem this project did not actually have.

For the record, the Windows finding still stands on its own terms and is
worth keeping: FullSSPrUCe's dependencies pip-install cleanly except
**`tinygraph`** (`thejonaslab/tinygraph`), which has a mandatory C++
Cython extension, no wheel anywhere, a single GitHub release carrying
zero assets, and a `setup.py` passing GCC/Clang flags (`-O3`, `-fPIC`,
`-fno-omit-frame-pointer`, `-g3`) that MSVC rejects — so even with Build
Tools installed it would not build as written. The `tinygraph` on PyPI is
an unrelated project by a different author and would silently supply the
wrong library.

**Second, licensing was sidestepped by training locally, and the trained
model then lost on merit.** Training on the user's own nmrshiftdb2
download, on their own machine, redistributes nothing — the same posture
the shift index already has. That was done: a HistGradientBoostingRegressor
over the lookup's per-sphere statistics plus cheap RDKit atom descriptors,
on the identical held-out split. Held-out MAE, carbon: lookup **2.91**,
model **3.32**, best hybrid **2.91** — a tie. On hydrogen the hybrid gains
0.01 ppm. The full table, four ablations and a paired bootstrap are in
[benchmarks/nmr/README.md](../benchmarks/nmr/README.md), and the summary is
in `chem/nmr_database.py`'s docstring beside the lookup's own numbers.

The diagnosis is the useful part: with leakage left in, the model's
optimum is to *copy* the lookup, and it reaches it in 49 of 400
iterations. Every atom descriptor scores at or below 0.01 ppm on
permutation importance. Boosted trees over per-atom descriptors have
nothing to add to a HOSE lookup — the environment code already contains
what they encode.

**What would actually be needed** is a model that learns structure-to-shift
rather than correcting a lookup, i.e. a message-passing GNN — which means
torch (~490 MB) and a training run in a different league from the 59
seconds this took. That is a deliberate decision about the dependency
story, not an incremental step, and it should not be taken on the strength
of this result.

**The cheap fix found alongside it is the one that shipped.** 34.3% of
nmrshiftdb2's records carry explicit hydrogens, and `hose_code` walks
them, so that third spoke a code vocabulary the other two thirds could not
match — and a molecule drawn in this application, having no explicit
hydrogens, could only ever reach the 65.7%. It was a live bug on the query
side too: toluene's methyl read 8.89 ppm from `Chem.AddHs(...)` against a
literature 21.4. Normalising both sides through `heavy_atom_view` (index
format 2) takes held-out carbon from 2.91 to **2.85 ppm**, paired delta
−0.092 with a 95% CI of [−0.122, −0.064], and moves 555 atoms into the
`good` band.

That is roughly five times the ML model's only statistically real effect,
across every atom rather than one band, for a normalisation instead of
130 MB of dependencies — which is the honest summary of this whole
episode.

ONNX Runtime remains worth preferring over a full PyTorch/torch-geometric
chain if a redistributable pretrained model ever appears — lighter, pure
pip, no compiler. Revisit when one exists to point at, not before.

## Next up (2026-09-14)

The next round of work, in the order it lands. The first three close items
#96 left open (tracked in ARCHITECTURE.md's Known TODOs). The rest are new, or
were waiting on a decision that has now been made. As each one ships it is
struck through and marked SHIPPED here, never deleted.

- ~~**ORCA spectra carry an exact input identity.**~~ **SHIPPED 2026-09-14
  (#97)**, as planned. It was checked live against real ORCA
  (`benchmarks/visual/qm_shift_identity.json`), and writing it found the Atom
  Inspector's report cache keyed on the drawing alone. The plan as it stood:
  before it, the Atom Inspector
  shows QM shifts unchecked, because `QuantumChemistryService` publishes them
  with no fingerprint. The fix stamps each spectrum at submission:
  - a single run carries the conformer's GEOMETRY fingerprint;
  - a Boltzmann run carries an ENSEMBLE fingerprint over exactly the
    conformers it submitted (membership, ids, geometry and order);
  - both are frozen when the job starts, because the conformer set can change
    while ORCA runs.
  Run parameters go into provenance rather than a cache key, because these
  spectra are never stored or replayed. If that ever changes, their identity
  must grow a parameters key.
- ~~**A short top-docked Results dock stops scrolling.**~~ **SHIPPED 2026-09-14
  (#97), by a different fix than the one planned.** Measuring each row showed
  folding the pop-out control would win back too little. What shipped: the
  pop-out button moved into the dock's title bar, the reader's duplicate title
  was dropped, and a short reader goes compact. It needs 152 px of the 162
  available. The plan as it stood: at 190 px the reader's minimum was about
  208 px, all of it the reader's own chrome. Measure each row first, then fold
  the pop-out control into the Showing row below a height threshold, the way
  the filter already folds by width.
- ~~**An ionization-model cross-check, surfaced and not reconciled.**~~
  **SHIPPED 2026-09-14 (#97).** Both preconditions below were done first. A
  pkasolver call cost 2.9–3.1 s, over the 2 s gate, so answers are cached per
  structure. The plan as it stood: pkasolver
  and Dimorphite-DL can disagree on the same site (O1OCN1 at pH 7.4). Each
  pH-dependent result will say, per site, which state each model gives and how
  far the pH is from the pKa. **No number changes**, and a regression test
  holds that. Two preconditions, both found while planning it:
  - **A drawing that carries atom-map numbers breaks the microspecies.**
    Measured 2026-09-14: a mapped imidazole comes back with no state at all,
    where the unmapped one gives the anion, and every output atom loses its
    map. Caller metadata will be stripped before the library sees it, and
    restored afterwards.
  - **The correspondence tests cannot tell a wrong automorphism from the right
    one**: element plus adjacency is satisfied by both. A known-correspondence
    oracle comes first, built by editing atoms in place so the answer is known
    without the scoring rule.

  pkasolver does not report acid or base per site, so its runner will send
  each site's protonated and deprotonated microstates, and the comparison uses
  what the prediction encodes.
- ~~**The Settings page**~~ **SHIPPED 2026-09-14** (the section above). Before
  any UI, a preferences table (`app/settings.PREFERENCES`) fixed each key,
  type, default and bound. Every default equals today's behaviour, and a
  stored value is a stable key, never a label. What changed from the plan:
  - **Results after an update was deferred.** Its plan rested on hand-run
    results already being "labelled with their build", and they are not (see
    the correction in the section above). The label is now the prerequisite.
    The three states planned for it still stand as its design: rebuild the
    always-on set (today); also mark hand-run results stale; keep everything,
    labelled as historical. What "this build" means is written in the store:
    the result's recorded application version equals the running one.
  - **Revisions kept is counted per calculation input**, not per molecule.
    Every conformer change reruns the descriptors on GEOMETRY, so each search
    is a new fingerprint while the drawing's stays put. With one list for
    both, measured 2026-09-14, the results of a drawing still on screen
    (hand-run ones included) were gone after 8 searches at the default. At a
    limit of 1, which the window would have offered, one search did it.
    Lowering the limit asks first, with the count of result sets and
    molecules it removes.
  - **External Tools moved in as a section.** Tools ▸ External Tools… and the
    Docking and Quantum Chemistry Configure buttons open the window there.
- **EEM and QEq, through Open Babel, on the stored conformer** (see
  "Partial-charge methods" above for what was measured).
  - **First measure:** why each failure happens; whether each parameter file
    matches its paper (Bultinck 2002, Ionescu 2015, Rappé–Goddard 1991); and
    how to isolate Open Babel, a subprocess by default, because one attempt
    segfaulted.
  - **The stop rule is fixed before measuring.** A method is dropped and
    brought back for a decision if Open Babel cannot compute it on Windows
    without changing its other behaviour, or if its charges miss an
    independent solve of the same equations, on the identical serialized
    input, by more than 1e-4 e (EEM; QEq's tolerance is written down before its
    oracle runs).
  - **Coordinate gate:** protonation must not move the conformer's heavy
    atoms. Today it would lose them entirely: the species is rebuilt from
    SMILES with no conformer. Every heavy atom's identity is carried through
    recorded drawing and conformer maps that are verified rather than
    graph-searched, because an automorphism tie that is harmless for a
    protonation state puts one atom's coordinates on its equivalent.
  - **STOPPED after measuring (2026-09-14), with decisions waiting.** Nothing
    was built; see [benchmarks/charges/](../benchmarks/charges/README.md).
    - **QEq hit the stop rule.** Open Babel's charges have the wrong sign
      (+chi where -chi belongs), and upstream is unchanged. The decision:
      implement Rappé–Goddard here (Slater integrals and hydrogen's charge
      dependence, checked against their Table IV), or leave QEq out.
    - **EEM passed it, and its labelling did not.** The arithmetic is exact,
      and a child process that sets the data directory runs it without
      touching Open Babel anywhere else. But the file labelled "Bultinck"
      matches his part II Table 2 for H, N and F and not for C or O. Checking
      C and O needs part I (J. Phys. Chem. A 2002, 106, 7887). Offering an
      `eem2015` set needs its source paper, which the commit adding them does
      not name. Any EEM that ships refuses an element with no parameters of
      its own, rather than taking the file's `* *` row, which is hydrogen's.
  - **DECIDED (2026-09-14): both are implemented here, and Open Babel becomes
    a compatibility benchmark only.** Nothing is built from its files.
    - **QEq** is Rappé–Goddard 1991 as the paper states it: exact ns Slater
      Coulomb integrals, the charge bounds re-solved rather than clipped, and
      hydrogen's charge-dependent exponent iterated to self-consistency. It
      ships only after it reproduces the paper's Tables II, III and IV at
      their cited experimental geometries. The polyatomic rows need Harmony et
      al. 1979 (J. Phys. Chem. Ref. Data 8, 619), which is not held yet, so
      QEq does not ship before that paper does.
    - **EEM** uses Bultinck part I's own Table 1 (H, C, N, O, F) and refuses
      every other element. Read from part I's text layer, Open Babel's C and O
      values appear in none of its tables; the rendered pages confirm or
      correct that before anything is labelled.
    - **As drawn first:** the stored conformer's own atoms and hydrogens, and
      the drawing's net charge. The pH variant is its own item below.
    - The plan pre-registers every tolerance, both readings of what the paper
      leaves open, and how the hydrogen iteration and the bounds combine,
      before any solve runs.
  - **EEM SHIPPED** as Charge ▸ Partial Charge (3D, EEM). It passed its gate:
    eq 3's closed form, the matrix entry by entry, and Open Babel's arithmetic
    on the same Table 1 numbers. The rendered part I confirms the read of the
    text layer: Open Babel's C and O are in none of its tables.
  - **QEq STOPPED at its pre-registered gate, twice, with decisions waiting.**
    Everything is in
    [benchmarks/charges/rappe_goddard/](../benchmarks/charges/rappe_goddard/README.md).
    - Table II's 20 halides reproduce to 0.0005 e in both λ columns, so the
      integrals, the system and the heavy-atom parameters are right.
    - Table III's HF misses under every reading of the hydrogen treatment, and
      LiH converges under none. Near its printed charge the 2×2 denominator is
      0.28 eV where 1.98 would be needed.
    - The paper's never-release bound fixing misses the constrained optimum in
      28 of 200 synthetic systems.
    - Decisions: which hydrogen treatment, if any; keep the paper's bound
      procedure or use a true constrained minimum labelled as a departure.
    - **Harmony et al. 1979 arrived, and the polyatomic rows point at one
      reading.** Against Tables III and IV at its geometries, the
      pre-registered reading misses 39 of 76 cells and the λ = ½ reading
      (eq 17′, which the text says the authors adopted) misses 10. SiH₄ fails
      under every reading. Ethane, which Harmony lacks, runs at Iijima 1973's
      structure from the 1998 Landolt–Börnstein digest.
    - **DECIDED 2026-09-14: λ = ½ adopted** (amendment A6), recorded as
      chosen after the tables were seen; the pre-registered reading stays
      reproducible. Ethane passes at every structure the digest prints, so
      Landolt–Börnstein II/7 is not needed. Still open: LiH, SiH₄, the
      HF-fitted hydrogen column, the bound procedure, and speed.
    - **Diagnosed (amendment A7, 2026-09-14), not repaired.**
      - LiH has one self-consistent charge, −0.974, and the printed −0.767 is
        not one; damped iteration reaches −0.974, never the printed value.
      - SiH₄'s sign is contradicted by Rappé's group's own 1996 QEq charges
        for O(SiH₃)₂, which are negative. At Almenningen 1963's structure
        this solver (λ = ½, Table I silicon) reproduces that 1996 table to
        0.002 e in one of the two C2v conformations (post hoc), and the
        pre-registered λ reading cannot.
      - Bakowies & Thiel 1996 confirm the transcriptions.
      - The bound procedure and speed are deferred to their own plans.
    - **QEq SHIPPED under a revised scope (amendment A8, 2026-09-14)**, as the
      QEq method of Charge ▸ Partial Charge (3D). The original gate failed and
      stays on record; A8 ships λ = ½ with the experimental hydrogen set.
      Speed is solved: the Slater integrals are exact in closed form, and a
      76-atom drug takes 0.4 s (was 130–200 s) with charges unchanged to
      1e-13 e.
    - **QEq is incomplete over the domain where the final solution needs an
      active charge bound; the calculator deliberately refuses it pending
      O9**, whose study is next and separate.
    - **O9 studied (amendment A9, 2026-09-14).** On 174 corpus molecules the
      paper's bound procedure is the true constrained minimum on every
      converged one. The single molecule with an active bound
      (propane-1,3-diide) is the only one whose QEq energy is not convex, so
      bounds bind where the model has no minimum, and the answer is
      unphysical. The refusal stays, and replacing the procedure is not
      recommended on this evidence.
- **Further charge models: triage, not implementation (2026-09-14).** Each
  model becomes a calculator only after a numeric oracle is in hand and a
  plan is pre-registered, the way EEM and QEq were.
  [benchmarks/charges/models/TRIAGE.md](../benchmarks/charges/models/TRIAGE.md)
  holds the per-model records.
  - Split-charge equilibration (Nistor 2006) is held on geometry. Its
    supplement prints charges for 41 molecules, but every table has lost a
    hydrogen's coordinates. Neither the publisher's supplementary download
    nor the Internet Archive holds the original geometry files.
  - Mathieu 2007's SQE (check 2.4) is held too. Built from its energy
    expression (its printed linear system has a sign error), it reproduces 7
    of Table I's 12 SQE correlations, and the parameters' printed rounding
    cannot explain the misses.
  - Mathieu's deposited structures give the shipped EEM an external check. It
    reproduces all six equilibrium correlations and five of six on
    transition states, where fluorine has five atoms.
  - QTPIE, PQEq and Oda–Hirono are held on missing oracles. ACKS2 is not
    pursued as a molecular calculator.
  - **Correction (2026-09-16): three of the lines above predate round 3 and are
    stale.** They are kept as written; what the checks since found is below,
    and TRIAGE is the record.
    - **Nistor is no longer only "held on geometry".** Six of the 41 molecules'
      geometry was recovered by a one-row rotation (check 2.7). On those six,
      no method and reading reproduces a single molecule (0 of 56 atoms under
      the split-charge methods, 2 under method i), so the verdict is PARTIAL
      and no calculator follows. TRIAGE 3.7.
    - **Mathieu's misses are no longer "unexplained" in the same sense.** The
      named-cause study (check 2.6) found that the printed parameters are not
      where this implementation's error is minimised, and that the Hessian
      there is indefinite. It ruled out the numerics, the Coulomb kernel and
      model B's parameters alone, and narrowed the cause to the C term and
      something models B and C share. Its verdict is INCONCLUSIVE, not a
      cause. TRIAGE 3.5 and 3.6.
    - **Ionescu 2013 was missing from this list.** All 12 of its E-typing EEM
      models reproduce the paper's own charges on its protein fragments and
      two test proteins, 36 of 36 rows with r in ångström (check 2.8). The EX
      models are blocked on bond-order typing. Whether and how any of them
      ships is recorded in TRIAGE 3.8.
  - **2026-09-17: what would unblock each failure** is inventoried in TRIAGE section 5
    and `benchmarks/charges/models/unblock_inventory.csv`. No verdict changed. Two
    drug-like candidates were verified (Schindler 2021 SQE, Geidl 2015 EEM), and a
    second, labelled family of drug-like models is now a stated goal.
- **Periodic charge equilibration. EQeq SHIPPED 2026-09-16**, as a section of
  the crystal report (`chem/periodic_charges.py`), reproducing all 3,452 atoms
  of Wilmer 2012's twelve MOFs; the entry below is kept for the methods still
  deferred and for the requirements this one had to meet.
  - **What shipping it settled**, none of it guessed in advance:
    - it is **not a registered calculator**, because `CalculationRequest`
      carries a `molecule_uuid` and nothing else, so a crystal cannot be
      addressed to one at all. Crystal-side science goes where the powder
      pattern goes;
    - the truncated direct sum is **conditionally convergent and not
      invariant to moving one atom by a lattice vector**, so a published
      charge can depend on representatives a CIF does not carry. Amendment
      4-A1 of `benchmarks/charges/periodic/calculator_preregistration.md`
      measures it;
    - **disorder, not size or elements, is what stops this on real files**:
      four of the six committed CIF fixtures refuse for partial occupancy.
      `expand()` still has no disorder-resolution rule, and the calculator
      refuses rather than choosing one.
- **The rest of it (deferred).** Recorded so the requirements are not
  rediscovered. Charges for crystals and frameworks, read through the existing
  `chem/cif.py` path.
  - **Candidate electrostatic treatments:** Ewald summation, or a damped
    shifted-force (Wolf-type) sum, each with Slater or Gaussian shielding.
    They differ in convergence and boundary semantics, so choosing one is a
    scientific decision, not an implementation detail.
  - **A result's identity must include more than the atoms:** lattice
    vectors, periodicity, total cell charge, the summation method and its
    parameters (cutoffs, Ewald splitting and k-space), and the boundary
    convention. The molecular result store's identity must not be reused
    as is.
  - **Methods, each with its own oracle:**
    - EQeq (Wilmer 2012). **DONE -- see above.** Feasibility was checked
      2026-09-15 in `benchmarks/charges/periodic/FEASIBILITY.md`; it
      transcribes EQeq's electrostatics and the identity fields below, and its
      outcome was **FEASIBLE with one named substitution** (section 8): the 12 MOF
      structures and their per-atom EQeq, REPEAT, ChelpG and AMS Qeq charges
      are held, with cells, atom counts matching the paper's Table 1 and
      neutral charge sums -- an exact oracle -- but the ionisation table is
      not, so it would have to be rebuilt from Andersen 1999 and Moore 1970
      and labelled a reconstruction. Two printed conventions stay unresolved
      (the 2pi convention at eta = 50 A, and the reciprocal sum's pair-vector
      form), and `expand()` still has no disorder-resolution rule for any
      other corpus.
    - PQEq (Naserifar 2017). Its supplement's parameter files cover the whole
      periodic table.
    - Periodic EQeq is kept separate from any molecular EQeq, which would
      need a molecular oracle of its own.
    - SQE for charged frameworks (Krykunov 2017, `krykunov2017`). The
      original split-charge formulation cannot hold a net charge, and this
      paper recasts it in an atomic-charge basis. The held copy is the
      accepted manuscript, and its supporting information is not held.
  - **External reference data, not a QEq oracle:** the Materials Cloud
    archive cited by Ongari et al. 2019 holds DDEC charges for MOFs. DDEC is
    a different partitioning.
    - The archive has not been opened, so it is not registered.
    - The DOI the paper prints, which has no version suffix, does not resolve
      (checked 2026-09-14). The `/v1` and `/v2` records do.
  - **Why deferred:** no calculator handles periodic boundaries, and this is
    a different product surface from molecular charges.
- **Getting a CIF into the app without leaving it.** Today the only route is
  `File > Import Crystal Structure...` and a file the user found and
  downloaded by hand. Three things were **measured 2026-09-16 before any of
  this was scoped**, and the third inverts the obvious order of work.
  - **An RCSB fetcher with a disk cache already exists** and is not the
    blocker: `services/receptor_library_service.py` fetches
    `files.rcsb.org/download/{id}.pdb` with a `.cif` fallback, writes to a
    cache directory, and `ui/dialogs/receptor_library_dialog.py` already
    drives it. 49 structures are cached on the development machine.
  - **`read_cif` REFUSES a real RCSB mmCIF, and it was tried rather than
    assumed.** On the mmCIF the receptor cache holds for RCSB entry 7B6W:
    *"no usable unit cell:
    `_cell_length_a`/b/c are missing or non-positive"*. mmCIF spells its tags
    with a dot -- `_cell.length_a` -- and the reader looks for the classic
    underscore form. Past that it would refuse again, by name, because
    coordinates arrive as `_atom_site.Cartn_x` and it wants
    `_atom_site_fract_x`. The file DOES carry
    `_atom_sites.fract_transf_matrix`, so the conversion is recoverable. So
    the RCSB route is **two reader features**, not a download button.
  - **COD has no client at all, and its files are the dialect the reader
    already reads.** All six committed CIF fixtures came from COD: classic
    underscore tags, fractional coordinates, a symmetry-operation loop. The
    parse chain is already validated against them, including each one's own
    stated volume and density.
  - **So COD first.** In order, each shippable on its own:
    1. **Fetch a COD entry by its ID.** A number the user pastes, a cached
       file, the existing import path, and the report they already get. The
       download URL pattern must be CONFIRMED against the live service before
       it is written down -- it is not recorded here from memory.
    2. **Search COD by formula or name**, which needs its query interface
       read first, and a decision about what a result row can honestly show
       before the file is fetched.
    3. **RCSB into the crystal path**, which is the two reader features
       above -- and **the weakest of the three**, for a reason worth stating
       so it is not re-argued. RCSB structures already enter this app through
       a different door: Import Macromolecule and the receptor library fetch
       them and show them in the Mol* viewer, as `MacromoleculeModel`, not as
       `Crystal`. So this item is not "let PDB files in"; it is "read one AS
       A PERIODIC SOLID" -- cell, symmetry expansion, powder pattern, EQeq
       charges. The PDB is overwhelmingly proteins, where the cell and
       symmetry are real (it is how they were solved) but every downstream
       crystal feature here is aimed at small-molecule and inorganic
       structures: a protein unit cell is far past the charge budget, and a
       coordination shell is not what anybody opens a PDB entry for. Two
       reader features for a use case that mostly is not there.
  - **DECIDED 2026-09-16, with Alex:** roadmap only for now, and the order
    above stands. **Fetch-by-ID alone was judged not worth shipping** --
    "having to know the COD number kind of defeats the purpose of casual
    importing" -- so the first thing built here should be **1 and 2
    together**, search included, or nothing. The network approach is settled
    in advance so it is not re-litigated: through `net.py`, cached to disk
    like the receptor library, and no test on the network.
  - **Constraints that apply to all three:**
    - every outbound request goes through `net.py`, so it identifies the app
      -- a missing User-Agent is a 403 on some hosts;
    - **no test may reach the network.** The receptor library's own tests are
      the pattern to copy;
    - a fetched file is cached and the cache is what later runs read, for the
      reason the receptor cache exists: a diagnostic that depends on a
      third-party service being up is not a diagnostic;
    - a structure that arrives is still only as good as its deposition, and
      nothing here refines it.
- **Building a crystal in the app, and what that can honestly mean.** Asked
  for directly, and worth splitting because one half is impossible and the
  other half is ordinary.
  - **NOT from a drawing or a SMILES.** That is crystal structure prediction:
    an open research problem where real polymorphs sit under 1 kJ/mol apart,
    below the error of the methods ranking them. `docs/SCIENTIFIC_LIMITATIONS.md`
    leads its crystal section with this, and nothing here should erode it.
  - **But entering a measured structure by hand is data entry, not
    prediction**, and everything downstream already exists -- `expand()`, the
    report, the powder pattern, EQeq charges. A builder taking a cell, a
    space group and a few site coordinates would reach all of it, and is the
    honest form of "I want to make one myself".
  - **And a prototype library is the same thing with the packing supplied:**
    rock salt, fluorite, wurtzite, perovskite, each with its sites fixed and
    the element and lattice parameter chosen by the user. That is how simple
    inorganics are actually built by hand. It is **not** a prediction, and a
    result built this way must say which prototype it came from, because the
    answer is only as right as the assumption that the compound takes that
    structure.
  - **Either one needs a refusal it cannot be talked out of:** a structure
    the user typed is not a measured one, and every number derived from it
    inherits that. The provenance has to travel with it, the way a
    reconstruction label travels with the EQeq parameter table.
- ~~**Geometry-dependent charges at a pH.** Not started.~~ **SHIPPED**
  (PR #115): `chem/protonation_geometry.py` plus `compute_geometry_charges_at_ph`,
  under its own calculator id rather than new parameters on
  `geometry_partial_charge` -- adding them there would have orphaned every saved
  result, which a pinned-key test caught.
  - **The coordinate gate held**, which was the condition recorded here:
    heavy atoms and retained hydrogens are bit-identical after protonation, and
    only the newly added hydrogens move under an H-only MMFF94 minimisation.
  - Two things it cost: prochiral CH2 hydrogens are judged equivalent by
    canonical ranking AND by isotope labelling, so `FindPotentialStereo` is what
    separates them; and **the driven app found `result_report` returning `{}`**
    because both calculators emitted one `property_id`. Both are pinned.
- **Measure, then unify protonation.** Not started. A pre-registered benchmark
  of both models against measured pKa values is the only thing that may make
  one of them the authority, and it is what the cross-check's DECISION waits
  on.
- **Particles in the 2D editor.** Alex's idea from the particle editor's
  branch, still unstarted. It needs a design pass first, and the four isolation
  guards in `tests/test_particle.py` must be retired on purpose rather than
  quietly deleted: they are what currently makes "nothing consumes a particle"
  true.
- **The broader Open Babel data-directory repair** (space groups, MMFF setup,
  symmetry expansion). It stays separate from the charge work, because the
  lesson "OPEN BABEL HAS NO DATA FILES ON WINDOWS" records that repairing the
  variable reverses a shipped test result. It becomes a candidate only if the
  charge work produces a per-installation data-directory resolver worth
  reusing.
- ~~**A long wrapped value in Results takes about twice its height.**~~
  **SHIPPED.** The row held the height its text needs at 100 px, Qt's width for
  a child widget before any layout pass, because `QLabel` never measures below
  the label's own fixed height. The label now states its height as a size hint
  and holds no fixed height, so rows follow the dock both ways. The two
  Properties section hints had the same slack. Known TODOs has the record.
- **GEOMETRY per-atom datasets assume heavy atoms come first.** `atom_sasa`
  keys its values by the conformer's own atom indices, while the Atom Inspector
  reads by drawing index. They agree only because `AddHs` appends hydrogens.
  Measured 2026-09-14, both first-party routes that create a conformer keep
  that order (generation, and ORCA's optimized geometry, which copies it), so
  the defect is reachable only through a plugin conformer provider or a project
  file written elsewhere. Latent, and tracked in Known TODOs.

## What is left, and why each one is left

Nothing here is simply unstarted — each is blocked on something nameable,
and three were checked again recently rather than taken on trust.

- **Salt composition engine (recorded 2026-11-10; slices 1–5 plus Mode A
  workflow 3).** Slice 1 shipped `balance_two` and Mode B drawing analysis;
  slice 2 Mode A for two molecular neutrals; slice 3 fully specified ionization,
  a small cited ion catalog, and `pka_compatible` as named-step evidence; slice
  4 Mode C enumeration of one two-component pair; slice 5 Tools > Salt
  Composition (Analyze / two neutrals / two ions / enumerate; never a crystal).
  Workflow 3 adds metal-hydroxide neutralization (`M(OH)_n` plus one molecular
  acid, water as a product, `compose_hydroxide_neutralization` separate from
  two-neutral `compose_mode_a`). Drawn ordinary water is counted separately
  (`drawn_water_count`) and   a cited hydrate catalog annotates listed n
  for common binary pairs; it never invents water or a crystal formula.
  Charge-valid two-ion stoichiometry from identified ionic species, with
  proton-transfer conservation and independent evidence (`charge_valid` is
  not an isolable salt). Analyze also lists bounded primitive many-ion count
  vectors (`balance_many`; not a pairing, ranking, or crystal). `substance.py`
  is an adapter, not the engine; COD search, ion-pair 3D, first-class crystal
  hydrates / non-water solvates and pharmaceutical acceptability stay out.
  Contract: `docs/SALT_COMPOSITION_DESIGN.md`.

- **Peptide sequence building and polymer S-groups (recorded 2026-11-10; S-group probe 2026-11-14; peptide expander 2026-11-22).** The
  structure template library ships complete molecules only. Expanding
  `Ala-Glu-Gly` / `AEG` into an atomistic peptide is Structure ▸ Peptide
  Sequence (`chem/peptide_sequence.py`, RDKit `MolFromSequence` on 2025.09.6).
  Polymer S-groups: Ketcher `setMolecule` then `getMolfile`
  keeps SRU and SUP; `addFragment` drops every `M  STY`
  line (`tests/test_ketcher_sgroup_roundtrip.py`). Insert of those molblocks
  combines the canvas in RDKit and loads the document with `setMolecule`
  (`combine_to_the_right`). The two propane fixtures ship under `polymers`.
  Ketcher's own polymer mode stays. Coordination drawings: `setMolecule` keeps connected cisplatin,
  transplatin, carboplatin, oxaliplatin, cis-[PtCl2(en)], ferrocene, cobaltocene, and nickelocene;
  `addFragment` keeps the five square-planar Pt drawings and returns an empty
  molfile for haptic sandwiches (`tests/test_ketcher_coordination_roundtrip.py`).
  Those five Pt drawings and the three unsubstituted sandwiches ship under `coordination_complexes`
  (haptic Insert uses `combine_to_the_right` then `setMolecule`). Ruthenocene
  and substituted sandwiches stay out. See `docs/STRUCTURE_TEMPLATE_LIBRARY_DESIGN.md`.

- **Refusals that still need work (recorded 2026-10-23).** The rule since then (Alex): a calculator refuses only what it **cannot compute**; the edge of what a
  source or a benchmark measured is a **warning**, the number computed and labelled an estimate (proton affinity and bond dissociation, #447; Hansen below three
  carbons and solubility's intrinsic estimate for an ampholyte, the change that recorded this). An audit of every refusal the calculator census panel produces
  (29 molecules, 30 of 63 calculators refusing something) left these, in order of how much work each needs:
  1. **Oxygen balance beyond C/H/N/O: done for S, Cl, F, Br, I, B, Si, P and twenty-one metals; the rest stays refused.** Meyer, Koehler & Homburg's *Explosives*
     (7th ed.) names the products (CO2, H2O, SO2, Al2O3; chlorine to HCl; alkaline earths to their oxides) and prints 41 balances beyond C/H/N/O, 38 of
     which one valence per element reproduces; Conkling & Mocella's *Chemistry of Pyrotechnics* (3rd ed.) states that valence per element (Table 2.5, the
     "pyro valence") and adds B, F, Mg, Ti, Si, Zr, P (P2O5, also Shimizu's *Fireworks*), Mo (MoO3, its worked exercise) and W (WO3); US 6,599,380 and Persson, Holmberg & Lee's *Rock Blasting and Explosives Engineering* (Eq. 4.43, run term for
     term against the calculator for Al, B, C, Ca, Cl, F, H, K, N, Na and O) state boron to B2O3. Tested against 35 of Meyer's balances, Conkling's printed net valences, worked mixtures and its grams-of-fuel-per-gram-of-oxygen
     columns, Klapoetke's two borates, the patent's boron igniter, seven of He/Hooper/Shreeve's iodine-rich salts (iodine left as I2, their formula being the CO basis)
     and three rows of Akhavan's Table 5.2. Accepted: S, Cl, F and Br (by hydrogen or a metal, which gives the same number), I (as I2, no hydrogen), B, Si, P, Al, Li, Na, K, Mg, Ca, Sr, Ba, Ti, Zr, Cr, Mo, W, Co, Zn, Pb, and Hg and Ag left as the metal (Akhavan burns
     mercury to HgO; the result prints that figure too). CO2 basis only. Si, Zr, P and W rest on a source's statement and its numeric column, with no
     printed balance. Jain's 1987 paper (the method's origin) covers C, H, O, N and Cl only. **Chlorine is the one convention the sources split on**: Klapoetke's *Encyclopedia* leaves it as
     Cl2 where Meyer, Conkling and Jain use HCl (three entries differ by 5 to 6 points), so the result prints the Cl2 figure beside the HCl one. Read and
     no help for bromine: Shancita 2020, Davis 1943 and AMCP 706-187 state none. **Iron and copper** burn to the oxide of their DRAWN CHARGE (Fe(II) FeO, Fe(III)
     Fe2O3, Cu(I) Cu2O, Cu(II) CuO), a rule no source states but every printed value follows: Meyer's ferrocene -223.6 and iron acetylacetonate 163.1 (its
     sign lost) to the digit, Conkling's 7.94 and 3.97 g of Cu per g of O; another charge, or none, is refused and the other oxide's figure printed beside
     the answer. **Bromine goes to HBr**, found after a long search in Tsang & Domalski's NBS report (NBSIR 74-551, 1974: the formula and propargyl bromide -94.1) and Lease et al. 2023 (three brominated PETN derivatives, -21.6/-32.0/-41.4 to 0.3) and Wang et al. 2024 (bromo-trinitroanisoles -35.3/-42.2, to the digit); the many sources read first (Meyer, Conkling, Persson, Cooper (C/H/N/O only), Akhavan, Klapoetke's Encyclopedia in three volumes, the brominated-TNT preprint, all 68 Klapoetke-group LMU dissertations, Shanley & Melhem 1995) print none. A metal bromide is not printed by either source and follows the chlorides, said in the result. **What remains**: every other element, and halogen beyond what hydrogen and metals can take (CCl4, Teflon); each needs a source that states a
     product. Formulations still refuse a non-C/H/N/O component. **Kamlet-Jacobs detonation**: read, and not extendable from these
     sources -- all four Kamlet papers and Meyer's entry state it for C-H-N-O explosives; its oxygen-window refusal stands too.
  2. **A drawing of several disconnected pieces with no single parent: done for the 16 compound-property calculators (2026-10-25).** They are handed the
     largest component, re-neutralised, with the choice in the result's first limitation and caveat (`docs/SCIENTIFIC_LIMITATIONS.md`, "Salts, hydrates and
     mixtures"). What is left: components of one size that are different species (NaCl, two small organics) and ChEMBL's metal exclusion still refuse, because
     there is no one species to hand over. **Hydrates of listed solvents (2026-12-07):** solubility, Joback and Hansen strip ChEMBL's solvent list first, so caffeine hydrate is computed on caffeine; a salt is still refused. **The guess can now be corrected (2026-10-30):** Properties shows a "Compute on:" row for a drawing
     with two different components, the pick is an undoable command saved with the molecule as the component's SMILES (`MoleculeModel.component_choice`), it
     overrides ChEMBL's rule and the largest-component rule (a metal complex still refuses), and equal-sized different species (NaCl) are now chosen rather than refused.
  3. **Parameters missing for an element**: the additive atomic polarizability (no Na, Fe, Pt ...; **the table was refitted on 2026-11-05 and the Jensen label removed, `benchmarks/polarizability/RESULT.md`; a second refit the same day added the CRC Handbook's small molecules and a per-molecule constant (water 28 % low -> about 6 % low; P and Si now fitted to few molecules; only B and Se remain unfitted), and no published additive value for a metal inside a molecule has been found**), Bultinck's EEM charges (no Cl, B, S: **Cl and S now have two NEW EEM models, not an extension -- NEEMP 2016 Ccd2016 (NPA, offered as a method of the 3D partial-charge calculator) and Jiroušková 2009 (Merz-Kollman, offered since 2026-11-05 for molecules with Cl, Br or S only, because its general rule still fails) -- plan and every measurement in `benchmarks/charges/models/eem_second_models_preregistration.md`; no held paper parameterises boron, and a one-type extension failed its registered rule, so boron stays refused**), TSEI (no Pt covalent
     radius in Lange's table; **DONE 2026-11-05: Pt now uses Cordero 2008's 1.36 Å (uncertainty 5 in the last digit), with a warning on the result that it is on another scale; no other element was added**), molecular dynamics (no MMFF or UFF type). Each is a parameter-table extension from a source, measured against that source; none
     can be a warning, because there is no number to label.
  4. **Group coverage**: Joback has no group for a ring tertiary nitrogen and stops at divalent sulfur (**Stein–Brown 1994 shipped 2026-12-08 as a separate Tb-only calculator**, 85 groups including `>Nr-` and `>SO`/`>SO2`; Joback’s eleven properties stay the 1987 table). Hansen (Stefanis-Panayiotou) none for silicon and
     some N and O environments. A later group-contribution table (or the same authors' extensions) would have to be read first.
  5. **Solubility of an ampholyte: species-weighted profile (2026-12-07).** The independent-site Henderson-Hasselbalch product is not used (it treats the uncharged tautomer as the solid). With numeric pKa values the pH profile, the value at a pH and the BCS screen are S(pH) = Σ α_j S0_j, each S0_j the same baseline model on Dimorphite-DL's structure for that macroscopic species; the ICH window is scanned because the curve is not monotone. Without pKa the intrinsic estimate is still shown and the profile is withheld. ESOL/AqSolDB on ions remains an extrapolation, named on the result. Solubility as a whole also still carries its measured base bias, reported and not corrected.
  6. **Benchmarks that would widen a LIMITED scope**: proton affinity beyond ten heavy atoms (**held-out set FROZEN 2026-11-24**, six Hunter-Lias bases of 11 to 20 heavy atoms, `benchmarks/proton_affinity/PREREGISTRATION_HELDOUT.md`; ORCA started 2026-12-08, 11/46 accepted as of 2026-12-15 pause, resume from `artifacts_heldout/` — `docs/ORCA_CAMPAIGNS.md`), bond dissociation beyond nine
     and for S-H (thiyl radicals keep an imaginary mode), Si-H and P-H classes. Until then those run with the warning. **Restart protocol v3** (preregistered and FROZEN 2026-10-28 in
     `benchmarks/restart_v3/`) has now been run, and none of it widened a scope: Arm C (six F/Cl C-H bonds) PASSED (mean absolute 0.94 kcal/mol), and Arm D (four S-H bonds, the one
     that decides S-H) was PARTIAL (mean absolute 1.78 and mean signed -1.78 against a limit of 1.5, largest 2.90; `RESULT_D.md`). Arms D-Ph and C-Br were reported only and claim nothing.
     The numerical-frequency step fired for the first time in Arm D. Open from it: the largest error (1-propanethiol, -2.90) is the one bond whose radical stayed analytic, but a
     follow-up numerical job on that radical moved it only +0.34, to -2.56 (the arm is still PARTIAL, 1.69), so about 1.2 kcal/mol of it is unexplained (the reference's +-0.62, the
     conformers or the method). Extending the numerical job to radicals with no imaginary mode would be a separate preregistered amendment with its own held-out check, and is not done;
     the calculator is unchanged and S-H keeps its warning.
  7. **Numerical-versus-analytic calibration of radicals of 10 to 14 atoms** (recorded 2026-10-28; an overnight run, roughly a day of compute with three jobs at a time). Protocol v3 gives the
     numerical frequency job to a radical of any size and labels it above 12 atoms, but its calibration (`benchmarks/restart_v3/PREREGISTRATION.md` section 5) measured radicals of at most 9
     atoms. The **15 radicals of 10 to 14 atoms** the calibration's selection rule left out (the secondary and tertiary alkyl, n-propyl and n-butyl, the propoxyls and tert-butoxyl, phenyl, benzyl,
     phenoxyl, benzoyloxyl and tert-butylperoxyl radicals) get the same pair of jobs, analytic and numerical, at their recorded final geometries (`benchmarks/thiyl_probe/calibrate.py` extended; a
     numerical job is 1 to 2 hours at 12 to 14 atoms). It decides nothing and is spent data like Arm A; its answer is how often the analytic enthalpy is wrong at those sizes (and so whether the
     label above 12 atoms can be dropped or must stay), and it would put a first measured claim behind the S-H of larger thiols. Independent of every arm and of the freeze.

  **Refused by definition, and staying refused**: Griffin's HLB without a polyoxyethylene chain, the aromaticity indices with no ring, Hueckel with no pi
  system, the isoelectric point and microspecies with no ionisable centre, the steric (ligand) measures with no donor atom. There is nothing to compute.

- **Re-screening a saved synthesis plan (recorded 2026-10-21; BUILT 2026-11-01 as the first of the two ways, the panel's Re-screen button, `SynthesisPlanningService.request_rescreen`; the worker that fills it in after opening is not built and is not needed while a button exists).** A plan saved in the project file comes back with the regulatory alerts it had on the day it
  was made, shown with that date and a sentence saying they were not repeated on opening, because screening takes 0.9 to 3.7 s a plan (about 0.1 s a
  molecule, measured on 13 real planner outputs) and opening a project of 30 plans would take about a minute. So a ruleset added or changed since then is not
  reflected until the molecule is planned again. Two ways to close it: a "re-screen" action on the Synthesis panel, or a worker that fills the screening in
  after opening (which gives every surface a "screening" state to read). Blocked on nothing but need: build one if the stale date is felt
  (`docs/SYNTHESIS_HELPER_DESIGN.md`, slice 11).
- **Plugin-system extras** (`ToolbarProvider`/`ContextMenuProvider`, a
  `RemoteServicePlugin` base, numeric priority, declared permissions). The
  recorded trigger was "a fourth plugin whose real requirements tell us the
  shape". The fourth, `synthesis_planner`, has none of the boilerplate the base
  class would hold (no secrets, no remote service), so it argues against that
  class rather than for it; the other extras have still had no plugin ask for
  them.

  **Plugin-provided reaction templates are NO LONGER on this list**, and
  this entry claimed otherwise in three places for longer than it should
  have. `context.reactions.register([...])` exists
  (`plugins/context.py`'s `_ReactionTemplateRegistrar`), takes a list so a
  library is one call and one rollback, and is covered end to end. See
  ARCHITECTURE.md, which stated the real remaining gap correctly the whole
  time — that no *shipped* plugin called it — and which is now closed too
  by `examples/plugins/reaction_templates_plugin/`.
- **ChemSpider naming provider** — the RSC API returns 403 without a
  registered developer key. `naming_providers.py` is provider-shaped so
  it is a drop-in when a key exists.
- **Missing-residue repair** — spiked and declined on evidence, not
  blocked. See Phase 6's entry: the dependency turned out trivial, the
  gaps are not near binding sites, and the rebuild lands a median 2.3 Å
  from atoms actually observed.
- **MMTF import** — refused; the service no longer resolves and the
  vendored viewer dropped it.
- **The π-charge ITERATION** — what is left of an entry that used to read
  "σ/π charge separation" and named the whole thing.

  **The π COMPONENT shipped 2026-08-26.**
  `compute_orbital_electronegativity` takes a `component` parameter now,
  and the π branch is Marsili & Gasteiger's own Table I on their eq (7)
  [source:marsili1980] — a different parameter set, not the σ value
  relabelled, which is what the old entry rightly refused. Benzene's six
  carbons come out identical, phenol runs ipso > ortho > meta > para, and
  pyridine's nitrogen lands *below* its carbons because its own σ charge
  screens it, which is the mechanism the parameters exist to carry.

  **What is NOT shipped is the iteration that would make those values
  self-consistent**, and with it a π-charge calculator and a σ+π dipole.
  Three reconstructions were measured against the 15-molecule dipole table
  of [source:gasteiger1985]; the best scored 0.693 D against the paper's
  own 0.164 D, and the printed SD-POE equations came out at 0.834 D —
  **worse than no π term at all**. The papers specify the weighting and
  not the resonance-structure enumeration, so closing that gap means
  tuning an unspecified enumeration until 15 numbers agree. That is
  fitting, not reconstructing. docs/VALIDATION.md carries the table.

  So the shipped values are the paper's *starting POE* and say so, in the
  calculator's description, its provenance note and its docstring.

  **TSEI, HLB and Miller polarizability are NO LONGER on this list, and all
  three shipped.** They are `tsei_projection`, `griffin_hlb` and
  `polarizability` in the live registry. Each was deferred for reasons that
  expired without anyone re-reading them — "the parameters are unpublished"
  was a claim about the vendor's documentation rather than the literature, and
  "no reference value to gate against" was true when written and false by
  2004. **A deferral's reasons rot independently of its verdict**, which is
  why the corrected accounts are kept in `docs/sources.toml` under the
  original keys rather than deleted. See docs/VALIDATION.md for the
  measurements.
- **Detonation's condensed-phase enthalpy, and the PETN decision (recorded
  2026-10-05, on Alex's instruction to decide; reversible).** The Kamlet-Jacobs
  calculator needs two numbers it cannot estimate: a loading density and a
  condensed-phase enthalpy of formation, so it is `NEEDS_INPUT` and hidden
  (specialist). The survey's candidate for supplying the enthalpy is the ORCA
  atom-equivalent route (`benchmarks/thermophysical/orca_atom_equivalents.py`),
  plus a sublimation term. After the first-cycle-energy parser bug was found and
  both retracted gates were re-run on the converged energies, the standing result
  is: at PBE0/def2-TZVP a 9-compound fit puts RDX at 9.15 and HMX at 3.02
  kJ/mol from measurement, and PETN still misses by about 63 kJ/mol, as it did
  at every fit and every level of theory tried. The cause that survived every
  test is structural -- a quaternary carbon carrying FOUR nitrate-ester arms --
  and the one near neighbour found (metriol trinitrate, three arms) is predicted
  well (9.7 kJ/mol). No calibrant with that topology exists in the literature
  held or searched.

  **DECISION: the route does NOT become an automatic Detonation input.** It is
  validated for nitramines of the RDX/HMX kind and refused by evidence for the
  PETN topology; a calculator that quietly produced a 60 kJ/mol error for the
  second family would be the plausible-looking wrong answer this project
  refuses to ship, and the route needs a full DFT geometry optimisation of the
  molecule besides. Detonation stays `NEEDS_INPUT`: the person supplies the
  enthalpy, with the sensitivity note (docs/research/SENSITIVITY.md) saying how
  much it matters. **What would reverse this:** a four-arm quaternary-carbon
  calibrant with a measured gas-phase enthalpy (then the PETN miss is testable
  as a calibration gap rather than assumed to be one), or a held-out set of
  nitramines large enough to ship the route scoped to that family alone with
  the PETN class refused by a coded limit. The measured crystal densities that
  a density method can be compared on are now recorded
  (`benchmarks/thermophysical/kim2008_crystal_densities.py`, 41 rows); a matching
  table of measured detonation velocities and pressures is NOT built (the
  Kamlet-Jacobs 1968 Table III values are in `tests/test_energetics.py`, but
  they validate the calculator's equations, not a density or enthalpy method).
- **Tautomer work: what is left after it shipped.** Percentages shipped for the
  one model that passed its preregistered gate (M062X def2-TZVP, revision 5,
  2026-10-04), and ONLY that model; the validation-record lookup this entry
  used to list as unbuilt IS built (`validation_branch_for`, called from
  `quantum_chemistry_service._finish_tautomer_distribution` and covered by
  `tests/test_tautomer_validation_record.py`). The per-tautomer NMR job, the
  fast-exchange average and the overlay on the NMR spectrum shipped too
  (docs/TAUTOMER_NMR_DESIGN.md). What remains: a new model gets its own
  preregistered run, never a re-tuned tolerance; and the held-out set is narrow.
  (Zoom for the histogram and stick charts, listed here until 2026-10-30, shipped
  in #206 and #212 through the shared `XZoomable`; `tests/test_x_zoomable_charts.py`.)
- ~~**Boltzmann-run descriptors beyond the lowest-energy conformer.**~~
  **DECIDED AND SHIPPED (2026-10-05).** A Boltzmann-averaged QC run publishes
  the lowest-energy conformer's descriptors, as before, PLUS the SCF energy
  averaged over the conformers as its own labelled descriptor
  (`<provider>.boltzmann_average_scf_energy`, "SCF Energy (Boltzmann-averaged)"):
  two numbers, side by side, never one replacing the other. SCF energy is the
  one exception because the weights are computed FROM it -- the same weights
  `boltzmann_average_spectrum` uses -- so its average is unambiguous. **Every
  other scalar (HOMO/LUMO gap, dipole, ...) stays the lowest conformer's**: an
  average of those would be a convention this application invented, offered for
  every descriptor at once, which is the "UI infers scientific meaning from a
  dataset's shape" mistake `CLAUDE.md`'s lessons index records. A run of one
  conformer adds no companion (its average is its own number). Revisit only if a
  second scalar acquires an unambiguous average.
**Removed from this list because it had SHIPPED**: ensemble alignment
across a project. This entry read "`alignment.py` aligns onto a reference
SMILES; aligning a whole project needs its own panel, and nothing is
pushing on it" — while `services/alignment_service.py` was running
`_EnsembleAlignmentTask` against a reference molecule, `bootstrap.py`
was constructing it, and the panel it said was needed was sitting in
`ui/panels/alignment_panel.py`. Kept as a note rather than silently
deleted, because a deferral list that quietly loses entries is as hard to
trust as one that keeps stale ones, and `tests/test_docs_are_current.py`
now fails if this happens again.

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the codebase is structured so
this has stayed additive — new content types get a sibling backend, new
calculators get a registration, and neither requires a rewrite.

## Continuous integration — built, and honest about its reach

The benchmarks are the arbiter for every scientific claim this project
makes. They used to be run entirely by hand; the cheap ones now gate every
pull request.

**`.github/workflows/tests.yml`** runs on every PR and every push to master:
the full suite, the naming benchmark, the regulatory benchmark, and
`--check` validation of the shipped regulatory rulesets. All four need only
Python, RDKit and OPSIN.

**`.github/workflows/vendor-tests.yml`** runs the vendored namer's own suite
behind a path filter on `src/openchem/vendor/**` — exactly when CLAUDE.md
says to run it — so its ~15 minutes land on the PRs that can break it and
on no others.

**Windows gates; Linux reports.** This application ships Windows-only, and
the suite is webview-heavy, so a green tick on the Windows job means green
on the platform users run. Linux is now wired as a **NON-BLOCKING** second
runner — it surfaces hidden environment assumptions without letting a
platform nobody ships block a merge.

**Non-blocking had to be made loud, or it would be decorative.**
`continue-on-error` on its own produces a green run page hiding thirty
Linux failures, which is the same failure mode as "a red suite silently
disables every gate behind it". The Linux job therefore writes a full
fingerprint to the run summary under `if: always()` —
collected/passed/failed/skipped/deselected/xfailed/xpassed plus the first
failing test names — reports the suite's real exit status rather than
inferring health from parsed output, and distinguishes **"tests failed"**
from **"the suite could not start"**. A parser that turned empty output
into `0 failed` would be the same decorative control one level down, so
that path is an explicit INFRASTRUCTURE FAILURE instead. Verified against
four inputs — clean, failures, empty, and output with no summary line.

Expect environment-only failures to arrive **one at a time**, each
unblocking the next; that is what this file already records happening
three times in a row on exactly this kind of move. The reasoning is in the
workflow header as well, where whoever revisits it will be looking.

### What CI still cannot do, and why it is not a gap to close cheaply

Six benchmarks stay off the HOSTED runners, because each needs a tool
that cannot be installed there. They are not hand-run any more — all six
are wired into the self-hosted workflow below — but no PR can gate on
them:

| benchmark | blocked on |
|---|---|
| `ir/`, `esp/` | ORCA — registration-gated, no public direct download |
| `nmr/` | the 152 MB nmrshiftdb2 index, built |
| `docking/` | AutoDock Vina plus RCSB receptor downloads |
| `admet/` | the ~1 GB ADMET-AI sidecar environment |
| `pka/` | the pkasolver sidecar environment |

**The `nmr/` row used to read "ORCA plus the 152 MB index" and that was
over-broad for the script the workflow runs.** `run_delta50.py` reads the
COMMITTED shieldings and says so in its own docstring; what it needs is
the built index, because its `lookup` rows come from
`nmr_database.predict_spectrum`. Other scripts in that directory
(`run_shieldings.py`) do need ORCA, which is where the confusion came
from — the constraint is per script, not per directory.

The workflow lists these by name so a green tick is not mistaken for full
coverage, and `docs/VALIDATION.md` carries their measured results with the
method and sample size behind each.

### The self-hosted phase — all six wired

`benchmarks-selfhosted.yml` runs these on a machine that has the tools and
publishes the results as artefacts, which is what closes the gap between
"measured once" and "still true".

**`workflow_dispatch` only, and that is a safety requirement rather than a
preference.** This repository is public and a self-hosted runner executes
with no sandbox, as whatever user started it, so a `pull_request` trigger
would hand shell access on that machine to anybody with a GitHub account —
a fork's PR brings its own workflow file. Dispatch and schedule run the
file from the default branch and cannot be fired by a fork. The reasoning,
and the two settings that shrink the remaining exposure to near zero, are
in [SELF_HOSTED_RUNNER.md](SELF_HOSTED_RUNNER.md).

**All six are wired now.** This entry read "IR, ESP and docking are wired
up. NMR, ADMET and pKa are not" until 2026-08-26; the last three joined by
the same route the first three did — one verified hand-run on the runner
machine, then encoding exactly what worked. A step that always fails is
worse than an absent one, because it trains people to ignore red.

The hand-runs, and what each settled that a guess would have got wrong:

| benchmark | hand-run result | what it found |
|---|---|---|
| NMR | 47 compounds, 13 held out; lookup MAE 13.51 ppm against ORCA's 2.51 | it needs **no ORCA**, and its reports must not go to their default directory |
| pKa | 24 of 24 compounds, MAE 0.29, median 0.14, 22/24 within 1.0 unit | a **hardcoded interpreter path** `_config.py` exists to remove |
| ADMET | 22 endpoints, 13,816 test and 9,179 train molecules, mean train/test gap +0.002 | the recorded TDC 403 **did not reproduce** |

**NMR's default output directory would have published nothing.** With no
second argument `run_delta50.py` writes into `benchmarks/nmr/reports/`,
and the workflow's artifact step uploads `bench-out/` and nothing else —
so the benchmark would have run every time and its reports would never
have left the machine. Those 24 files are also TRACKED. On this machine
the run reproduces them byte for byte and leaves the tree clean, so the
contamination is latent rather than live; it becomes live on any runner
whose nmrshiftdb2 index differs, and that index grows (~4% in three days,
per `benchmarks/nmr/README.md`). The script takes an output directory
now, defaulting to the old behaviour so a deliberate refresh still works.

**pKa's interpreter was a literal absolute path**, which is exactly what
`benchmarks/docking/_config.py` was written to remove — its docstring
says a hardcoded path "lets a benchmark drift away from the install it
claims to characterise", and this one had been missed. `_config` gained a
`pka_interpreter()` beside `vina_executable()` and `admet_interpreter()`,
reading the same `pka/pkasolver_python_path` setting the application does.

**ADMET's recorded failure mode did not reproduce, and that is recorded
rather than assumed.** CLAUDE.md notes TDC's Dataverse returning 403 with
PyTDC caching the zero-byte failure as a "local copy"; measured
2026-08-26 the download succeeded — 22 datasets, 46 files. The workflow
comment names the failure and its cure (delete `tdc_data/` before
retrying, because a bare retry reads the poisoned cache and reads as a
code bug) so the next person is not starting from nothing.

Docking joined by that route: `benchmarks/docking/redock.py` was run by
hand against real Vina 1.2.7 first (exit 0, seven targets, six landing in
the crystallographic pocket and 3EML nearby — 1HSG 0.17 Å, 4DKL 0.89,
3EML 3.92, 2RH1 0.33, 8ZYO 0.56, 1ERE 0.47, 4EY7 0.41), and only then
encoded. Two things the hand-run settled that a guess would have got
wrong: it must run from **its own directory**, because it imports a
sibling `_config`, and it must create `bench-out/` itself, because that
directory is otherwise made only by the IR/ESP generators — which are
skipped in exactly the case somebody dispatches the workflow with
`only: docking`.

**It is deliberately not gated on a distance threshold.**
`VinaDockingProvider` passes `seed=None`, so the shipped app runs Vina
with a random seed and the same-receptor spread is already 0.24–0.41 Å. A
numeric gate would fail on the search wandering rather than on a
regression. The step checks the pipeline RUNS and publishes its table; a
human reads the shifts. (This run's 3EML at 3.92 Å against a 2.59 Å figure
recorded elsewhere is that scatter, not a change — pinning the seed is
what any real A/B here needs.)

Wiring IR up found a real gap: `score.py` could SCORE a directory of ORCA
outputs but nothing could GENERATE them, so the benchmark was scoreable
and not runnable. `benchmarks/ir/generate.py` is the missing half, and
regenerating from scratch reproduced the published figures exactly — MAE
64.7 → 27.6 cm⁻¹, fitted factor 0.9666 — which is the first confirmation
those numbers have had from anything other than the run that produced
them.

**EVERY STEP IS `continue-on-error`, SO THE JOB'S TICK MEANT NOTHING.**
That is the decorative-control failure this file already describes one
section up, in the workflow written to avoid it — and the self-hosted job
had no fingerprint at all until 2026-08-26, so the verdict lived entirely
in whether a human opened the run page and read eight step outcomes. A
`Fingerprint - what actually ran` step now writes a table to
`$GITHUB_STEP_SUMMARY` and emits a `::error` annotation per failure, which
is the only half a machine can read.

**It distinguishes FOUR states, because two pairs of them are
indistinguishable from a tick:**

    ran and passed      ran and FAILED
    COULD NOT RUN       skipped by `only:`

GitHub separates success / failure / skipped by itself. It cannot tell a
missing ORCA from a benchmark that ran and came out wrong — both are a
non-zero exit — so the discriminator is whether the step left its OUTPUT
in `bench-out/`. Exercised against all four states before it shipped,
rather than reasoned about.

### What standing it up cost, recorded because it was not free

The first run went green, including the Qt and QtWebEngine tests on a
Windows runner. Three bugs were found by RUNNING the naming gate rather
than reading it — it created a scratch directory beside the repository,
left an untracked predictions file, and churned a tracked `results.json` by
using a different run label. None would have failed CI; all three would have
annoyed a developer.

CI then disproved a figure in CLAUDE.md on its first run. The vendored
suite was documented as `3193 passed, 16 skipped`; it is `3209 passed, 0
skipped`. 3193 + 16 = 3209, and those 16 are guarded by an ImportError on
`py2opsin` — a declared dependency — so the old number came from an
environment where the sync had not been done, and it contradicted the
Java-on-PATH instruction two lines above it.
