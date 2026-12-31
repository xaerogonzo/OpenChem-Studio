from __future__ import annotations

from dataclasses import dataclass

from openchem.domain.alignment import EnsembleEntry
from openchem.domain.appearance import EffectiveAppearance
from openchem.domain.common import CacheState
from openchem.domain.conformer import ConformerModel
from openchem.domain.descriptor import DescriptorValue
from openchem.domain.docking import DockingResultModel
from openchem.domain.nmr import ScalingFactors
from openchem.domain.opt_progress import OptProgress
from openchem.domain.quantum_chemistry_run import QuantumChemistryRun
from openchem.domain.report import ReportResult
from openchem.domain.result_store import BundlePart, StoredResult
from openchem.domain.scientific_result import (
    AlertResult,
    PerAtomDataset,
    PhCurveResult,
    SpectrumResult,
    StructureSetResult,
    TautomerNmrResult,
    TrajectoryResult,
)
from openchem.domain.structure_issue import CheckerResult
from openchem.domain.synthesis_route import RouteSet
from openchem.events.base import Event


#: The drawing's chemistry changed: connectivity, bond order, formal charge,
#: stereochemistry, or isotope labels. This is the only kind that advances the
#: structure version.
CHANGE_STRUCTURE = "structure"

#: What a calculator is handed changed without the drawing's chemistry changing.
#: Choosing which piece of a salt to compute on is this kind.
CHANGE_CALCULATION_INPUT = "calculation_input"

#: A name or other label. The project is dirty; the chemistry is not.
CHANGE_IDENTITY = "identity"

#: 2D coordinates moved and the chemical graph did not. Saved with the drawing.
#: It does not advance the structure version and does not rerun descriptors.
CHANGE_LAYOUT = "layout"

#: The four kinds a `MoleculeChanged` may name. A typo is refused at construction.
CHANGE_KINDS = frozenset({
    CHANGE_STRUCTURE,
    CHANGE_CALCULATION_INPUT,
    CHANGE_IDENTITY,
    CHANGE_LAYOUT,
})


@dataclass(frozen=True)
class MoleculeChanged(Event):
    """A molecule changed, and `kind` says which sort of change it was.

    `during_edit` is True for a CANVAS EDIT in progress -- the person is drawing and
    more edits may follow within moments -- and only for that. Everything that wants
    to recompute because of a STRUCTURE change waits for `RecalculationDue` instead of
    acting on this event; everything that only has to KNOW the structure moved (the
    version bump, the explorer's label, the results going stale) acts on it at once.
    An undo, a redo, an import and a conformer command are deliberate single actions
    and publish `during_edit` False.

    **A RENAME IS `identity`.** It still publishes, because the explorer, the snapshot
    and every open name listen to this event. It does not advance the structure version
    and it does not start a calculation. `layout` is the same for a 2D move.
    `calculation_input` still asks for the calculations that read that choice again.
    The default kind is `structure`, so a publisher that has not been classified keeps
    the old meaning rather than silently becoming a rename.
    """

    molecule_uuid: str
    during_edit: bool = False
    kind: str = CHANGE_STRUCTURE

    def __post_init__(self) -> None:
        if self.kind not in CHANGE_KINDS:
            raise ValueError(f"unknown molecule change kind {self.kind!r}")


@dataclass(frozen=True)
class RecalculationDue(Event):
    """The quiet period after a canvas edit has passed: recompute `molecule_uuid` now.

    Published by `RecalcScheduler`, and by its "recalculate now" for a person who asked
    for results only on request. It names the molecule and nothing else: a consumer
    reads the CURRENT structure when it runs, so a run that fires after a further edit
    or an undo is redundant rather than wrong.
    """

    molecule_uuid: str


@dataclass(frozen=True)
class MoleculeSelected(Event):
    molecule_uuid: str | None


@dataclass(frozen=True)
class CrystalSelected(Event):
    """A crystal was picked in the project tree.

    **Its own event, not `MoleculeSelected` with a crystal's uuid.** A
    crystal is not a molecule (see `domain/crystal.py`), and every panel
    that subscribes to `MoleculeSelected` would look the uuid up in
    `project.molecules`, find nothing, and quietly show the previous
    molecule's results beside a crystal's name. That is the same
    index-space confusion a crystal click in the 3D viewer already had.
    """

    crystal_uuid: str | None


@dataclass(frozen=True)
class CrystalChanged(Event):
    """A crystal was renamed, added or removed.

    Its own event rather than `MoleculeChanged`, on the same reasoning as
    `CrystalSelected`: a panel refreshing on a molecule change should not
    be woken by a crystal, and a crystal uuid must never be looked up in
    `project.molecules`.
    """

    crystal_uuid: str | None


@dataclass(frozen=True)
class FormulationSelected(Event):
    """An energetic formulation was picked in the project tree.

    **Its own event, on exactly the reasoning `CrystalSelected` records.**
    A formulation is not a molecule (see `domain/formulation.py`), so
    every panel subscribing to `MoleculeSelected` would look this uuid up
    in `project.molecules`, find nothing, and go on showing the previous
    molecule's results beside a mixture's name. That is the same
    index-space confusion twice already paid for here.
    """

    formulation_uuid: str | None


@dataclass(frozen=True)
class FormulationChanged(Event):
    """A formulation was added, edited or removed.

    Its own event rather than `MoleculeChanged`, on the same reasoning as
    `FormulationSelected`: a panel refreshing on a molecule change should
    not be woken by a recipe, and a formulation uuid must never be looked
    up in `project.molecules`.
    """

    formulation_uuid: str | None


@dataclass(frozen=True)
class ReactionSelected(Event):
    """A reaction table was picked in the project tree. Never `MoleculeSelected`."""

    reaction_uuid: str | None


@dataclass(frozen=True)
class SolutionSelected(Event):
    """A saved solution was picked in the project tree. Never `MoleculeSelected`."""

    solution_uuid: str | None


@dataclass(frozen=True)
class SolutionChanged(Event):
    """A saved solution was added, edited or deleted."""

    solution_uuid: str | None


@dataclass(frozen=True)
class SeriesSelected(Event):
    """A saved series was picked in the project tree. Never `MoleculeSelected`."""

    series_uuid: str | None


@dataclass(frozen=True)
class SeriesChanged(Event):
    """A saved series was added, edited or deleted."""

    series_uuid: str | None


@dataclass(frozen=True)
class ReactionChanged(Event):
    """A reaction table was added, edited or removed.

    Its own event for `FormulationChanged`'s reason: a reaction uuid must never
    be looked up in `project.molecules`.
    """

    reaction_uuid: str | None


@dataclass(frozen=True)
class MoleculeSnapshotUpdated(Event):
    """A lightweight, read-only snapshot of a molecule's identity fields.

    Plugins have no access to SessionManager/ProjectModel (that would break
    the same UI decoupling `UIRegistry` was built to preserve), so this is
    the one place they can learn a molecule's canonical SMILES/InChI/name —
    MoleculeSelected/MoleculeChanged only carry a UUID, and DescriptorComputed
    only carries numeric values, not identity fields.
    """

    molecule_uuid: str
    display_name: str
    canonical_smiles: str | None
    inchi: str | None
    inchikey: str | None
    conformer_count: int
    lowest_conformer_energy: float | None


@dataclass(frozen=True)
class ProjectLoaded(Event):
    project_uuid: str


@dataclass(frozen=True)
class ProjectClosed(Event):
    project_uuid: str


@dataclass(frozen=True)
class DescriptorInvalidated(Event):
    molecule_uuid: str
    descriptor_id: str


@dataclass(frozen=True)
class DescriptorComputed(Event):
    """One descriptor's state changed (queued, running, completed or failed).

    `structure_version` is the version the run was dispatched against, for the reason
    `AlertComputed.structure_version` gives. None means the producer did not say (a
    replayed result, an ORCA-derived value, a test double).
    """

    descriptor: DescriptorValue
    structure_version: int | None = None


@dataclass(frozen=True)
class AlertComputed(Event):
    """An alert catalogue finished.

    `structure_version` is the version the run was DISPATCHED against, read on the
    calling thread before the worker started. An `AlertResult` has no field to carry it,
    so it travels here; a consumer that stamped arrival time instead made an alert
    computed for structure A read as current for B whenever an edit landed mid-run --
    which a pause-then-refresh recompute makes routine. None means the producer did not
    say (a replayed result, a test double), and the consumer falls back to the version
    now.
    """

    alert: AlertResult
    structure_version: int | None = None


@dataclass(frozen=True)
class SpatialAnnotationsReady(Event):
    """Shape-valued geometry recomputed for ONE displayed conformer.

    Carries everything needed to decide whether it is still wanted:
    `token` is the requesting cell's own counter, and `structure_key` and
    `conformer_index` say which geometry it describes. A consumer checks
    all of it before drawing -- the producers cannot be interrupted, so a
    superseded job still finishes and still publishes, and rejecting it
    on arrival is what stops one conformer's geometry appearing on
    another.

    `diagnostics` says what could NOT be drawn and why (an unresolvable
    calculator, missing recorded parameters, a producer that declined
    this conformer), because an arrow silently absent and an arrow that
    was never possible are different states.
    """

    molecule_uuid: str
    structure_key: str
    conformer_index: int
    cell_index: int
    token: int
    annotations: tuple = ()
    diagnostics: tuple = ()


@dataclass(frozen=True)
class ReportComputed(Event):
    """A calculator produced a fact-based report.

    Separate from `AlertComputed` rather than replacing it: an alert
    catalog and a report are different claims, and one event carrying both
    would put the distinction back into a field that consumers have to
    remember to read. See `domain/report.ReportResult`.
    """

    report: ReportResult


@dataclass(frozen=True)
class PerAtomDataComputed(Event):
    """A per-atom dataset, and WHICH INPUT its atom indices describe.

    **THE DISPATCHER KNOWS THE INPUT; THE DATASET DOES NOT.** A dataset is a
    dict of atom index -> value, and an index means nothing without the
    structure it indexes. The Atom Inspector used to hold these by property
    id alone and lay them over whatever was drawn NOW, so after an edit it
    showed an earlier structure's charges beside the current atoms.

    `input_fingerprint` is `chem.calculation_input`'s fingerprint of the
    exact input the calculator was handed, set by the code that resolved it
    (`descriptor_service`) or restored from the stored identity on replay.
    Empty means nobody said, and a structure-bound consumer must treat that
    as unverifiable rather than as current.
    """

    dataset: PerAtomDataset
    input_fingerprint: str = ""
    #: `domain.calculator.DRAWING` or `GEOMETRY` -- which input the
    #: fingerprint is OF, so a consumer can ask for the current one to
    #: compare with. Empty exactly when the fingerprint is.
    calculation_input: str = ""


@dataclass(frozen=True)
class ConformerJobStateChanged(Event):
    molecule_uuid: str
    state: CacheState
    message: str = ""


@dataclass(frozen=True)
class ConformersReady(Event):
    molecule_uuid: str
    conformers: list[ConformerModel]
    #: The person asked, in the Generate Conformers window, for the lowest-energy conformer of THIS generation to be
    #: ORCA-optimized as soon as the set is installed. It travels with the set it belongs to (rather than being a
    #: window setting read later) so the answer cannot change between asking and the conformers arriving.
    optimize_lowest: bool = False
    #: Which engine that optimization is to run on (`QuantumEngineProvider.provider_id`), chosen in the same window and
    #: carried with the set for the same reason: the answer cannot change between asking and the conformers arriving.
    optimize_provider: str = "orca"


@dataclass(frozen=True)
class ConformersChanged(Event):
    molecule_uuid: str
    #: The `conformer_id` the 3D viewer should land on, when the change is about ONE conformer (an
    #: ORCA-optimized geometry arriving, or an undo restoring the one it replaced). Empty = no
    #: preference, and the viewer returns to the first conformer as it always did, so every other
    #: publisher is unchanged.
    show_conformer_id: str = ""


@dataclass(frozen=True)
class ConformersInvalidated(Event):
    """A molecule's conformers were cleared because its 2D structure
    changed underneath them -- distinct from ConformersChanged (which also
    fires on a legitimate regeneration/undo) so a future consumer can react
    specifically to "these are gone because they're stale," not just "the
    list changed." Always accompanied by a ConformersChanged for the same
    molecule_uuid, published immediately after this one.
    """

    molecule_uuid: str


@dataclass(frozen=True)
class ConformerSelected(Event):
    molecule_uuid: str
    conformer_id: str | None


@dataclass(frozen=True)
class PluginLoaded(Event):
    plugin_id: str


@dataclass(frozen=True)
class PluginUnloaded(Event):
    plugin_id: str


@dataclass(frozen=True)
class PluginLoadFailed(Event):
    plugin_id: str
    error: str


@dataclass(frozen=True)
class SettingsChanged(Event):
    key: str


@dataclass(frozen=True)
class AppearanceChanged(Event):
    """The look of the window settled on `effective` (light or dark), after Qt applied the palette.

    Not the stored choice: with "follow the system" chosen this fires when Windows changes, and
    never for a change of choice that leaves the look as it was.
    """

    effective: EffectiveAppearance


@dataclass(frozen=True)
class DockingJobStateChanged(Event):
    ligand_molecule_uuid: str
    receptor_macromolecule_uuid: str
    state: CacheState
    message: str = ""


@dataclass(frozen=True)
class DockingResultReady(Event):
    result: DockingResultModel


@dataclass(frozen=True)
class QuantumChemistryJobStateChanged(Event):
    molecule_uuid: str
    state: CacheState
    message: str = ""


@dataclass(frozen=True)
class QuantumChemistryOutput(Event):
    """A piece of a running quantum-chemistry job's own output, whole and in order (a chunk can end mid-line)."""

    molecule_uuid: str
    text: str


@dataclass(frozen=True)
class QuantumChemistryProgress(Event):
    """Where a running ORCA geometry optimization is. Published only when the snapshot changed."""

    molecule_uuid: str
    progress: OptProgress


@dataclass(frozen=True)
class QuantumChemistryResultReady(Event):
    molecule_uuid: str
    descriptors: list[DescriptorValue]
    conformer: ConformerModel | None
    #: The `GEOMETRY` fingerprint of the conformer the job was submitted on, so the window can find it and
    #: carry its drawing-atom map onto `conformer` (`chem.calculation_input.with_source_atom_map`). Empty
    #: for a result with no single source (a Boltzmann sequence).
    input_fingerprint: str = ""
    #: The molecule's canonical SMILES AT SUBMISSION. The window compares it with the molecule's
    #: current one before it installs the geometry or shows the numbers as current
    #: (`chem.isotopes.same_structure`), because a job can finish after the structure it ran on was
    #: edited. Empty = unverifiable, and an unverifiable landing is withheld, never assumed current.
    structure_identity: str = ""
    #: The ONE-BASED slot of the conformer the job was submitted on, AS IT STOOD WHEN RUN WAS PRESSED. 0 = not
    #: known (a Boltzmann run has no single source). Carried here and not re-derived at landing because a
    #: regeneration that keeps ORCA conformers can move the source while the job runs; the geometry's provenance
    #: must say what the calculation actually started from.
    source_slot: int = 0


@dataclass(frozen=True)
class QuantumChemistryRunCompleted(Event):
    """A `QuantumChemistryRun` that reached a terminal status -- the one
    envelope `ResultStoreService` records into its durable `qc_runs`
    collection (never `ResultRecorded`, which feeds the bounded revision
    cache that collection is deliberately kept separate from; see
    `domain/quantum_chemistry_run.py`). Published beside, not instead of,
    `SpectrumComputed`/`QuantumChemistryResultReady`/`QuantumChemistryJobStateChanged`
    -- the live-rendering path for the panel's in-session view is
    unaffected by this event existing.
    """

    run: QuantumChemistryRun


@dataclass(frozen=True)
class QuantumChemistryRunDeleted(Event):
    """A `QuantumChemistryRun` was removed from the project's history.

    Published by `ResultStoreService.delete_quantum_chemistry_run`, the one way a run goes. It exists for the readers of
    what a run supported: a kept recipe answer that consumed it is stale from this moment (`recipe_run.assess`), and
    nothing else would tell the Results reader or the pairing window to look again.
    """

    run_id: str
    molecule_uuid: str


@dataclass(frozen=True)
class PropertyExecutionDeleted(Event):
    """A `PropertyExecution` was removed from the project's history.

    Published by `ResultStoreService.delete_property_execution`. The cache
    and automatic bundle manifests are not edited.
    """

    execution_id: str
    molecule_uuid: str


@dataclass(frozen=True)
class RecipeRunRecorded(Event):
    """A `RecipeRun` was kept in the project (`ResultStoreService.record_recipe_run`).

    Carries the molecules that took part, because the Results reader shows a kept answer under each of them and only
    refreshes for the one it is showing.
    """

    run_id: str
    molecule_uuids: tuple[str, ...]


@dataclass(frozen=True)
class ScoreDefinitionsChanged(Event):
    """A derived score was made, edited or removed (`ScoreService`).

    A definition is never also a result, so nothing else tells the session it has something unsaved; the window turns this into exactly that. The Results reader
    refreshes for it too, because a score's value is read, not stored.
    """

    project_uuid: str
    score_ids: tuple[str, ...]


@dataclass(frozen=True)
class TautomerNmrResultReady(Event):
    """The NMR of every tautomer of a distribution, published once when the whole run ends (never per
    tautomer), including a run in which some tautomers failed. It is NOT a `SpectrumComputed`: its atom
    indices belong to the candidates' structures, so it must never reach anything that reads the user's own
    molecule's spectrum."""

    molecule_uuid: str
    run_id: str
    result: TautomerNmrResult


@dataclass(frozen=True)
class TautomerDistributionResultReady(Event):
    """The combined result of a tautomer-distribution operation --
    published once, after every candidate has either succeeded or
    failed, never per candidate (see `services/quantum_chemistry_service
    .py`'s `request_tautomer_distribution`). `result` is a real
    `StructureSetResult`, the same shape/renderer `enumerate_tautomers`'s
    own result already uses, with every deduplicated candidate present as
    its own entry whether it succeeded or failed -- see `chem/
    tautomer_distribution.build_structure_set_result`."""

    molecule_uuid: str
    run_id: str
    result: StructureSetResult


@dataclass(frozen=True)
class SpectrumComputed(Event):
    """A spectrum, with the identity of the input its atom indices describe.

    Same two fields as `PerAtomDataComputed`. Both producers stamp them: the
    descriptor service from the resolved calculation input, and the QC
    service from what each job was SUBMITTED with -- GEOMETRY for a single
    conformer, ENSEMBLE for a Boltzmann average over a conformer set. An
    empty identity therefore means a producer that could not vouch for its
    indices, and the Atom Inspector withholds it rather than assuming it
    current.
    """

    spectrum: SpectrumResult
    input_fingerprint: str = ""
    calculation_input: str = ""


@dataclass(frozen=True)
class PhCurveComputed(Event):
    """Published when a calculator produces a property-vs-pH curve
    (Phase 28) -- pKa speciation, isoelectric point, logD, H-bonding."""

    curve: PhCurveResult


@dataclass(frozen=True)
class TrajectoryComputed(Event):
    """Published when a calculator produces a time-ordered set of
    frames (Phase 30) -- molecular dynamics today."""

    trajectory: TrajectoryResult


@dataclass(frozen=True)
class CalculationFinished(Event):
    """A dispatched calculator has stopped running, whatever it produced.

    **Carries the CALCULATOR's id, which no result event can.** A result
    is named after itself and the two are not always the same:
    `nmr_database` publishes a spectrum called `nmr_13c`, and
    `gasteiger_charge_at_ph` publishes `gasteiger_charge`. Anything
    tracking "what did I dispatch, and is it still going" therefore
    cannot use the result's id, which is why `_finish_batch_run` in the
    Properties panel had to describe itself as best-effort.

    Published in a `finally`, so it fires for a calculator that failed,
    raised, or returned an unpublishable type -- those are exactly the
    runs whose indicator would otherwise stick on screen forever.
    """

    calculator_id: str
    molecule_uuid: str
    request_id: str = ""


@dataclass(frozen=True)
class StructureSetComputed(Event):
    """Published when a calculator produces a SET of structures (Phase 27)
    -- stereoisomers, tautomers, resonance forms, a Markush library."""

    structure_set: StructureSetResult


@dataclass(frozen=True)
class QmSurfaceComputed(Event):
    """Published when `orca_plot` has produced a QM volumetric surface --
    an ab initio ESP, electron density, spin density or molecular orbital.

    Carries the failure inline (`field is None` with `error` set) rather
    than as a separate event type, because every consumer that shows the
    surface is also the one that must show why it is missing, and the two
    arrive on the same subscription.
    """

    molecule_uuid: str
    surface_id: str
    field: object | None
    error: str = ""


@dataclass(frozen=True)
class NmrReferenceCalibrated(Event):
    """Published when a TMS reference-shielding calibration job
    (`QuantumChemistryService.request_reference_calibration`, Phase 22)
    finishes — `values` maps element symbol ("H"/"C") to its averaged
    reference shielding, empty with `error` set on failure/cancellation.
    """

    method_basis: str
    provider_id: str
    values: dict[str, float]
    error: str | None = None


@dataclass(frozen=True)
class AlignmentJobStateChanged(Event):
    """Progress for an ensemble 3D-alignment run (`AlignmentService`).

    Keyed on the REFERENCE molecule's uuid, since that is what identifies
    the run -- an ensemble alignment has no single subject molecule the
    way conformer generation or docking does.
    """

    reference_uuid: str
    state: CacheState
    message: str = ""


@dataclass(frozen=True)
class EnsembleAlignmentReady(Event):
    """One finished ensemble alignment: the reference first, then every
    probe in the order requested. Entries that could not be aligned carry
    an `error` instead of scores, so a single bad structure is reported
    rather than discarding the rest of the run."""

    reference_uuid: str
    entries: list[EnsembleEntry]
    method: str
    accuracy: str


@dataclass(frozen=True)
class SynthesisJobStateChanged(Event):
    """Progress of one synthesis-planning request (`SynthesisPlanningService`), keyed on the molecule it is for.

    A request the gate refused, or that never started a process, goes straight to COMPLETED or FAILED without passing
    through RUNNING: nothing ran.
    """

    molecule_uuid: str
    state: CacheState
    message: str = ""


@dataclass(frozen=True)
class SynthesisRouteReady(Event):
    """One finished planning request, whatever its status: routes, no route within the limits, refused by the gate, unscreened, unavailable, failed or cancelled.

    The `RouteSet` carries the `TargetIdentity` captured BEFORE the planner started, so a consumer shows it against that
    structure and not against whatever is selected when it arrives (`SynthesisPlanningService.result_for` does the comparison).
    """

    molecule_uuid: str
    route_set: RouteSet


@dataclass(frozen=True)
class NmrScalingCalibrated(Event):
    """Published when an empirical shift-scaling calibration
    (`QuantumChemistryService.request_scaling_calibration`) finishes.

    `factors` maps element symbol to its fitted line; empty with `error`
    set on failure, cancellation, or a fit too poor to trust. An element
    whose fit was refused is simply absent rather than present with a bad
    slope -- a partial calibration is a real, usable outcome (carbon often
    fits when hydrogen does not, and vice versa).
    """

    method_basis: str
    provider_id: str
    factors: dict[str, ScalingFactors]
    error: str | None = None


@dataclass(frozen=True)
class StructureChecked(Event):
    """A structure-analysis pass finished for one molecule.

    Carries the whole `CheckerResult` rather than a summary, so the panel,
    the status-bar indicator and any plugin listening all read the same
    object instead of three consumers re-deriving counts from each other.

    `result.structure_version` is what makes this safe to act on: a
    listener that has since seen a newer edit must discard this rather than
    display it. Editing is faster than checking, and a highlight pointing
    at the previous structure is at its most confusing exactly while
    somebody is drawing.
    """

    result: CheckerResult


@dataclass(frozen=True)
class ResultRecorded(Event):
    """A result, WITH the identity only its dispatcher knew.

    **AN ENVELOPE, PUBLISHED BESIDE THE RESULT EVENTS AND NOT INSTEAD OF
    THEM.** `ReportComputed`, `PerAtomDataComputed` and the rest carry the
    result alone, and no result says which calculator made it or which
    structure it was computed on. Rather than teach a store to reconstruct
    that per result type, the one place that knows it says so once.

    Renderers keep listening to the result events; only the result store
    listens to this.
    """

    stored: StoredResult


@dataclass(frozen=True)
class AutomaticPartFinished(Event):
    """One producer of the always-on set has finished, and what it made.

    The manifest half of `ResultRecorded`: without it a lost result is an
    absence nobody can see. See `domain/result_store.BundlePart`.
    """

    molecule_uuid: str
    part: BundlePart
