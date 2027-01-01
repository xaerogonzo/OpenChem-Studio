from __future__ import annotations

import inspect
import logging
import time
from dataclasses import replace

import rdkit
from PySide6.QtCore import QRunnable, QThreadPool

from openchem.chem.conformer_providers import (
    DEFAULT_ENERGY_WINDOW,
    DEFAULT_RMS_THRESHOLD,
    DEFAULT_SEARCH_SEED,
    STOP_USER_FINISHED,
    GenerationOptions,
    GeometryUnsupportedError,
    RDKitConformerProvider,
    SearchProgress,
    distinct_conformers,
    search_conformers,
    select_for_return,
)
from openchem.chem.alignment import align_conformers_for_display
from openchem.chem.atom_identity import recorded_drawing_ids, tag_drawing_atoms
from openchem.chem.calculation_input import input_fingerprint
from openchem.chem.engine import ChemistryEngine
from openchem.domain.calculator import DRAWING
from openchem.domain.common import CacheState, Provenance
from openchem.domain.conformer import ConformerModel
from openchem.domain.molecule import MoleculeModel
from openchem.events.base import EventBus
from openchem.events.events import ConformerJobStateChanged, ConformersReady
from openchem.plugins.interfaces import ConformerProvider
from openchem.services.job_manager import JobManager
from openchem.services.progress import ProgressHandle

_JOB_KIND = "conformer"


def _accepts_options(provider) -> bool:
    """Does this provider's `generate_conformer_batch` take `options`?"""
    try:
        return "options" in inspect.signature(provider.generate_conformer_batch).parameters
    except (TypeError, ValueError):  # builtins and C callables have no signature
        return False

logger = logging.getLogger("openchem.chemistry")


def format_search_progress(done: int, total: int, state: SearchProgress | None) -> str:
    """The readout for a running search: what is being counted, what has been found, and whether it is still changing.

    `done`/`total` are embeddings tried against the ceiling, so the line says "shapes", never "conformers" (a run
    that read "933/1000 conformers" and returned 30 looked like a defect). The rest comes from the last batch's
    `SearchProgress`, so it moves in steps of a batch and says nothing before the first one ends. "Lowest N" is the N
    the run will hand back; it is only reported once the archive holds that many, because before that the set is
    still filling and "unchanged" would mean nothing.
    """
    text = f"Sampling shapes {done}/{total}"
    if state is None:
        return text
    text += f" - {state.shapes} found so far"
    if state.keep > 0 and state.shapes >= state.keep:
        if state.unchanged_for > 0:
            text += f" - lowest {state.keep} unchanged for {state.unchanged_for}"
        else:
            text += f" - lowest {state.keep} still changing"
    return text


class _ConformerGenerationTask(QRunnable):
    """Runs one provider's `generate_conformers()` off the GUI thread.

    Publishes RUNNING progress via ConformerJobStateChanged and, on success,
    the results as data via ConformersReady — it never mutates MoleculeModel
    itself. Applying the results to the model is a command's job (see
    commands/conformer_commands.py), the same separation DescriptorService
    keeps for descriptor values.
    """

    def __init__(
        self,
        provider: ConformerProvider,
        engine: ChemistryEngine,
        model: MoleculeModel,
        num_conformers: int,
        optimize: bool,
        event_bus: EventBus,
        job_manager: JobManager,
        progress: ProgressHandle,
        num_embeddings: int | None = None,
        options: GenerationOptions | None = None,
        optimize_lowest: bool = False,
        optimize_provider: str = "orca",
    ) -> None:
        super().__init__()
        self._provider = provider
        self._optimize_lowest = bool(optimize_lowest)
        self._optimize_provider = optimize_provider
        self._engine = engine
        self._model = model
        # Two different numbers, and conflating them is what made the UI
        # ask for "10 conformers" and hand 10 to the EMBEDDER. Even at a
        # perfect threshold, 10 embeddings of ethylmorphine found at most
        # 6 distinct geometries against a reference lower bound of 12.
        self._num_conformers = num_conformers
        # **A TOTAL BUDGET, NOT A BATCH SIZE.** `num_embeddings` has meant
        # the total to try since it was split from `num_conformers`, and it
        # still does -- it is the deprecated spelling of
        # `GenerationOptions.max_embeddings`. Quietly turning it into the
        # per-batch step would be an API change hidden inside a bug fix.
        self._num_embeddings = num_embeddings if num_embeddings is not None else num_conformers
        self._options = options or GenerationOptions()
        if self._num_embeddings:
            self._options = replace(self._options, max_embeddings=self._num_embeddings)
        self._optimize = optimize
        self._event_bus = event_bus
        self._job_manager = job_manager
        # Constructed by ConformerService BEFORE this task is scheduled
        # (see request_conformers), same reasoning as DockingService's
        # equivalent: its cancel() must be registered with JobManager
        # ahead of scheduling, not from inside run() on the worker thread.
        self._progress = progress
        #: The last per-batch snapshot from the search, for the readout. None until the first batch ends.
        self._search_state: SearchProgress | None = None

    def _on_search_state(self, state: SearchProgress) -> None:
        self._search_state = state

    def _finish_requested(self) -> bool:
        """The user pressed Finish now, and did not also cancel (a cancel wins: it discards)."""
        return self._progress.is_finish_requested() and not self._progress.is_cancelled()

    def run(self) -> None:
        self._event_bus.publish(
            ConformerJobStateChanged(molecule_uuid=self._model.uuid, state=CacheState.RUNNING)
        )
        if not self._model.molblock:
            # A molecule nothing has been drawn in yet has no molblock at all (File > New Molecule, then Send to 3D
            # Viewer Tab): a state, not a fault, so no ERROR and no traceback.
            logger.info("No conformer built for molecule %s: it has no structure", self._model.uuid)
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=self._model.uuid, state=CacheState.FAILED, message="molecule has no atoms"
                )
            )
            self._job_manager.finish(_JOB_KIND, self._model.uuid)
            return
        try:
            mol = self._engine.mol_from_model(self._model, allow_hypervalent=True)
            # WHICH DRAWING ATOM EACH CONFORMER ATOM IS, recorded at creation
            # against the drawing as it is NOW. See
            # `ConformerModel.drawing_atom_ids` for why the map carries its
            # fingerprint: conformers outlive some edits that reorder atoms.
            if mol.GetNumAtoms() == 0:
                # An empty drawing is a state, not a fault: said once without a traceback (it used to log an ERROR
                # from deep inside the embedder, seen by clicking Send to 3D Viewer Tab on a blank molecule).
                logger.info("No conformer built for molecule %s: it has no atoms", self._model.uuid)
                self._event_bus.publish(
                    ConformerJobStateChanged(
                        molecule_uuid=self._model.uuid, state=CacheState.FAILED, message="molecule has no atoms"
                    )
                )
                self._job_manager.finish(_JOB_KIND, self._model.uuid)
                return
            tag_drawing_atoms(mol)
            drawing_fingerprint = input_fingerprint(self._engine, self._model, DRAWING)
            # **ASKED, NOT ASSUMED.** `options` is new on the provider
            # interface and `ConformerProvider` is a published plugin API,
            # so a provider written against the earlier signature is
            # called without it. Checked with `inspect` rather than by
            # catching TypeError, which would also swallow a real one
            # raised from inside the provider.
            # **A SEARCH, NOT ONE DRAW.** It embeds in batches and stops when
            # a few in a row add nothing unmatched -- see `search_conformers`
            # for why the survivor COUNT cannot be the signal. One unseeded
            # draw of 100 gave the reported molecule 6, then 9, then 8, then
            # 7; this gives 9 from either of two seeds, stopping on a plateau.
            outcome = search_conformers(
                self._provider,
                mol,
                self._optimize,
                self._options,
                on_progress=self._on_progress,
                accepts_options=_accepts_options(self._provider),
                keep=self._num_conformers,
                on_state=self._on_search_state,
                finish_requested=self._finish_requested,
            )
            batch = outcome
            results = outcome.pool
        except GeometryUnsupportedError as exc:
            # An anticipated refusal (a hypervalent structure with no measured geometry), not a fault: said once,
            # without a traceback, and the job fails with the sentence that explains it.
            logger.warning("No conformer built for molecule %s: %s", self._model.uuid, exc)
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=self._model.uuid, state=CacheState.FAILED, message=str(exc)
                )
            )
            self._job_manager.finish(_JOB_KIND, self._model.uuid)
            return
        except Exception as exc:  # noqa: BLE001 - report failure, never crash the pool
            logger.exception("Conformer generation failed for molecule %s", self._model.uuid)
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=self._model.uuid, state=CacheState.FAILED, message=str(exc)
                )
            )
            self._job_manager.finish(_JOB_KIND, self._model.uuid)
            return

        if self._progress.is_cancelled():
            # generate_conformers() returns whatever partial results it had
            # accumulated when on_progress told it to stop (best-effort,
            # checked between conformers) -- discarded here rather than
            # reported as a successful (if short) batch, matching
            # Docking/QuantumChemistry's convention that a cancelled job
            # reports FAILED("Cancelled by user"), not a partial COMPLETED.
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=self._model.uuid, state=CacheState.FAILED, message="Cancelled by user"
                )
            )
            self._job_manager.finish(_JOB_KIND, self._model.uuid)
            return

        if outcome.stop_reason == STOP_USER_FINISHED and not results:
            # Finish now before a single conformer converged: there is nothing to keep, and publishing an empty set
            # would replace whatever the molecule already had with nothing.
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=self._model.uuid,
                    state=CacheState.FAILED,
                    message="Stopped before any conformer had been found",
                )
            )
            self._job_manager.finish(_JOB_KIND, self._model.uuid)
            return

        # Embedding is random, so N requests for a molecule with fewer than
        # N shapes returns copies. Applied here rather than in the provider
        # so a plugin-supplied provider gets it too, and reported here
        # because this is where every count is known.
        converged = len(results)
        results = distinct_conformers(results, rms_threshold=self._options.diversity_rmsd)
        distinct = len(results)
        # Sorted ascending by energy, so truncating to the requested count
        # keeps the lowest-energy members rather than an arbitrary slice.
        results = select_for_return(results, self._num_conformers)
        # **RECORDED HERE, immediately after the slice and before anything
        # downstream touches the list.** Every other stage count was being
        # stored and this one was not, so provenance could say 12 distinct
        # conformers were found and never say how many the user actually
        # got -- which is the difference this whole diagnostic is about,
        # and the one a flexible molecule hits every time at the default
        # cap of 10. Unconditional, including the zero cases: a stage count
        # that only exists on the happy path cannot be read as a stage.
        returned = len(results)
        # **IT SAYS WHY THE SEARCH ENDED, and that is the difference between
        # a count that reads as loss and one that reads as an answer.** "Kept
        # 8 of 100" invites the question the report could not answer; "8
        # distinct, search plateau after 4 batches" is a statement about the
        # sampling. NOT the word "converged" for the stop: a plateau means no
        # new candidate in the last few batches, never that the space is
        # enumerated.
        logger.info(
            "%d distinct conformer(s) from %d embedding(s) in %d batch(es) -- %s -- for molecule %s",
            distinct,
            outcome.attempted,
            outcome.batches,
            outcome.stop_reason,
            self._model.uuid,
        )

        # A geometry built from a template was never force-field minimised, whatever was asked for: the label,
        # the energy window and the force field recorded below must say so (`outcome.unoptimised`).
        templated = bool(outcome.geometry_method)
        optimised = self._optimize and not templated
        method = (
            outcome.geometry_method
            if templated
            else (f"{self._provider.provider_id}+MMFF94/UFF" if self._optimize else self._provider.provider_id)
        )
        now = time.time()
        provenance = Provenance(
            created_by="core",
            method=self._provider.provider_id,
            parameters={
                "num_conformers": self._num_conformers,
                "num_embeddings": self._num_embeddings,
                "optimize": self._optimize,
                # EVERY count, because "3 conformers" means something
                # different when 3 were asked for than when 25 were and 22
                # were the same shape -- the latter says the molecule is
                # rigid, which is a result about the molecule. And an
                # embedding failure is not a convergence failure: one
                # "13 disappeared" figure has two different answers, so
                # both are recorded even though the UI shows neither.
                "conformers_attempted": batch.attempted,
                "conformers_embedded": batch.embedded,
                "conformers_converged": batch.converged,
                "embedding_failures": batch.embedding_failures,
                "convergence_failures": batch.convergence_failures,
                "conformers_distinct": distinct,
                # What the user actually received. `conformers_distinct`
                # minus this is what the `num_conformers` cap removed.
                #
                # **TODAY THIS EQUALS `min(distinct, num_conformers)`
                # EXACTLY**, since the truncation is the one operation
                # between them -- so it is recorded for two reasons that
                # are not "it cannot be derived". First, a reader should
                # not have to know that in order to trust the arithmetic.
                # Second, the derivation is only valid for as long as
                # nothing else sits in that gap: add one more filter and
                # `min(...)` silently starts describing a pipeline that no
                # longer exists, while a recorded count cannot.
                #
                # A record written BEFORE this field must still not have it
                # back-filled by that formula -- not because the formula is
                # wrong, but because nothing says which version of this
                # method produced that record.
                "conformers_returned": returned,
                # **THE ONE GENUINELY MISSING FIELD, and about to be the most
                # load-bearing.** Everything else about the protocol was
                # already here; without the seed a stored result cannot say
                # which search produced it, and the search is seeded now.
                # Read off the provider rather than assumed, like
                # `use_small_ring_torsions` below: a plugin that never heard
                # of seeds records None ("not declared"), never a guess.
                "random_seed": getattr(self._provider, "random_seed", None),
                "seed_offset_policy": "global_embedding_index",
                "embedding_batch_size": self._options.embedding_batch_size,
                "max_embeddings": self._options.max_embeddings,
                "plateau_batches_required": self._options.plateau_batches_required,
                # WHICH evidence made a batch quiet: the experimental kept-set rule and the default stop on different
                # things, and the stop reason alone would not say which setting was on.
                "stop_rule": self._options.stop_rule,
                # Recorded rather than derived from the setting above: the
                # threshold is a setting and a stored record must not start
                # describing itself with today's value.
                "batches": outcome.batches,
                "batches_without_new_candidates": outcome.batches_without_new_candidates,
                "stop_reason": outcome.stop_reason,
                "rms_threshold": self._options.diversity_rmsd,
                "optimisation_level": self._options.optimisation,
                "time_limit_seconds": self._options.time_limit_seconds,
                # **NEVER "hyperfine".** the reference editor's hyperfine is short
                # molecular dynamics followed by strict optimisation;
                # this is a second minimisation pass and nothing more.
                # A stored property outlives every UI that wrote it,
                # so the name has to be honest here above all.
                "refinement_method": (
                    "enhanced_optimization" if self._options.enhanced_refinement else "none"
                ),
                # A merge VETO, never a claim that two structures with
                # different energies are different conformers. See
                # DEFAULT_ENERGY_WINDOW.
                "energy_window": DEFAULT_ENERGY_WINDOW if optimised else None,
                "force_field": "MMFF94/UFF" if optimised else None,
                "geometry_method": outcome.geometry_method or None,
                "conformers_unoptimised": outcome.unoptimised,
                # An RDKit upgrade can move every number above; without
                # this there is nothing to say whether the toolkit or the
                # algorithm changed.
                "rdkit_version": rdkit.__version__,
                # The ACTUAL sampling setting of the provider that ran,
                # read from the provider rather than assumed -- a plugin
                # provider that never declared it records None ("not
                # declared"), never a guessed default. Recorded for the
                # same reason rdkit_version is: it changes every count
                # above (measured: ethylmorphine's discoverable union is
                # 17 without it and 25 with it), so a stored record must
                # say which sampling produced it.
                "use_small_ring_torsions": getattr(
                    self._provider, "use_small_ring_torsions", None
                ),
            },
            timestamp=now,
        )
        conformers = []
        for conf_mol, energy in results:
            ids = recorded_drawing_ids(conf_mol)
            conformers.append(
                ConformerModel(
                    molblock=self._engine.mol_to_molblock(conf_mol),
                    energy=energy,
                    method=method,
                    timestamp=now,
                    provenance=provenance,
                    drawing_atom_ids=ids,
                    drawing_fingerprint=drawing_fingerprint if ids is not None else None,
                )
            )
        self._event_bus.publish(
            ConformersReady(
                molecule_uuid=self._model.uuid, conformers=conformers, optimize_lowest=self._optimize_lowest,
                optimize_provider=self._optimize_provider,
            )
        )
        # Say so when fewer came back than were asked for, rather than
        # leaving the user to notice "Conformer 1/1" after requesting ten
        # and conclude something failed. Fewer is the correct answer for a
        # rigid molecule, and it reads as a bug unless it is stated.
        #
        # NEVER phrased as "different conformers because their energies
        # differ" -- the energy term declines to merge on insufficient
        # evidence, it does not classify. See DEFAULT_ENERGY_WINDOW.
        message = self._completion_message(batch, distinct, len(conformers))
        if outcome.geometry_note:
            message = f"{len(conformers)} conformer(s) - {outcome.geometry_note}"
        self._event_bus.publish(
            ConformerJobStateChanged(
                molecule_uuid=self._model.uuid, state=CacheState.COMPLETED, message=message
            )
        )
        self._job_manager.finish(_JOB_KIND, self._model.uuid)

    def _completion_message(self, batch, distinct: int, returned: int) -> str:
        """What the status line says. Three numbers, not one.

        "100 -> 23" cannot distinguish 77 duplicates from 77 failures, and
        those call for completely different responses from the user --
        nothing, versus a structure that will not embed.
        """
        parts = [f"{returned} conformer(s)"]
        if distinct > returned:
            parts.append(f"{distinct} distinct found, showing the {returned} lowest in energy")
        elif distinct < batch.converged:
            parts.append(
                f"from {batch.converged} converged - the rest were the same shape "
                f"(within {DEFAULT_RMS_THRESHOLD} A and {DEFAULT_ENERGY_WINDOW} kcal/mol)"
            )
        failures = []
        if batch.embedding_failures:
            failures.append(f"{batch.embedding_failures} failed to embed")
        if batch.convergence_failures:
            failures.append(f"{batch.convergence_failures} failed to converge")
        if failures:
            parts.append("; ".join(failures))
        if batch.stop_reason == STOP_USER_FINISHED:
            # Said outright: a run the user ended is not the answer a full search would have given.
            parts.append(f"finished early after {batch.attempted} of up to {self._options.max_embeddings} embeddings")
        return " - ".join(parts)

    def _on_progress(self, done: int, total: int) -> bool | None:
        # `done` counts EMBEDDINGS TRIED and `total` is the search's ceiling, not a number of conformers: a run that reads "933/1000
        # conformers" and ends with 30 looks like a defect (reported 2026-09-25). The search stops early when nothing new turns up,
        # so the ceiling is said to be a ceiling.
        message = format_search_progress(done, total, self._search_state)
        self._job_manager.update_message(_JOB_KIND, self._model.uuid, message)
        self._event_bus.publish(
            ConformerJobStateChanged(
                molecule_uuid=self._model.uuid,
                state=CacheState.RUNNING,
                message=message,
            )
        )
        # False stops the embedding loop after the current one, for a cancel AND for Finish now; the search tells them
        # apart afterwards through `_finish_requested`.
        return not (self._progress.is_cancelled() or self._progress.is_finish_requested())


class ConformerService:
    """Schedules conformer generation (+ optional geometry optimization) on a
    QThreadPool, moving each request through Queued -> Running ->
    Completed|Failed, same contract as DescriptorService.

    Supports multiple registered providers (keyed by `provider_id`) for
    plugin extensibility, even though only the built-in "rdkit" one is
    exposed through the UI today — the "Generate Conformers" dialog picking
    a provider is a fast-follow, not part of this phase.
    """

    def __init__(
        self,
        event_bus: EventBus,
        engine: ChemistryEngine,
        providers: dict[str, ConformerProvider] | None = None,
        job_manager: JobManager | None = None,
    ) -> None:
        self._event_bus = event_bus
        self._engine = engine
        # **SEEDED, so a run repeats.** See `DEFAULT_SEARCH_SEED`: unseeded
        # is ETKDG's own default and is what made the same molecule report 6,
        # then 9, then 8, then 7 distinct conformers.
        default_provider = RDKitConformerProvider(random_seed=DEFAULT_SEARCH_SEED)
        self._providers: dict[str, ConformerProvider] = (
            providers if providers is not None else {default_provider.provider_id: default_provider}
        )
        self._pool = QThreadPool.globalInstance()
        self._job_manager = job_manager if job_manager is not None else JobManager()
        #: (molecule uuid, conformer molblocks) -> display-aligned copies.
        self._display_cache: dict[tuple, list[str]] = {}

    def register_provider(self, provider: ConformerProvider) -> None:
        self._providers[provider.provider_id] = provider

    def unregister_provider(self, provider_id: str) -> None:
        self._providers.pop(provider_id, None)

    def request_conformers(
        self,
        model: MoleculeModel,
        num_conformers: int,
        optimize: bool,
        provider_id: str = "rdkit",
        num_embeddings: int | None = None,
        options: GenerationOptions | None = None,
        optimize_lowest: bool = False,
        optimize_provider: str = "orca",
    ) -> None:
        """`num_conformers` is how many distinct conformers to KEEP;
        `num_embeddings` is how many random embeddings to try in order to
        find them.

        They are separate because a random search finds fewer distinct
        shapes than it takes samples -- 10 embeddings of a drug-like
        molecule found at most 6 distinct geometries against a reference
        lower bound of 12. `None` means "try exactly as many as asked
        for", which is what this method did when it had one number, so an
        existing caller keeps its behaviour.
        """
        provider = self._providers.get(provider_id)
        if provider is None:
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=model.uuid,
                    state=CacheState.FAILED,
                    message=f"Unknown conformer provider: {provider_id}",
                )
            )
            return
        # Constructed here (main thread, before scheduling) so its
        # cancel() can be registered with JobManager up front -- same
        # reasoning as DockingService's equivalent.
        progress = ProgressHandle()
        if not self._job_manager.try_start(
            _JOB_KIND, model.uuid, cancel_callback=progress.cancel, finish_callback=progress.finish_early
        ):
            self._event_bus.publish(
                ConformerJobStateChanged(
                    molecule_uuid=model.uuid,
                    state=CacheState.FAILED,
                    message="A conformer generation job is already running for this molecule.",
                )
            )
            return
        self._event_bus.publish(
            ConformerJobStateChanged(molecule_uuid=model.uuid, state=CacheState.QUEUED)
        )
        self._pool.start(
            _ConformerGenerationTask(
                provider,
                self._engine,
                model,
                num_conformers,
                optimize,
                self._event_bus,
                self._job_manager,
                progress,
                num_embeddings=num_embeddings,
                options=options,
                optimize_lowest=optimize_lowest,
                optimize_provider=optimize_provider,
            )
        )

    def finish_early(self, model: MoleculeModel) -> bool:
        """Stop this molecule's search now and KEEP what it has found. False when nothing is running for it.

        Not `JobManager.cancel`, which discards the run; the search ends after the embedding in progress and the
        conformers so far go through the ordinary de-duplication and are published as the result.
        """
        return self._job_manager.finish_early(_JOB_KIND, model.uuid)

    def display_molblocks(self, model: MoleculeModel) -> list[str]:
        """This molecule's conformers, superimposed for viewing.

        **The viewer cannot do this itself.** `tests/test_layering.py`
        forbids a `ui/` module importing RDKit, and a rigid superposition is
        chemistry-layer work; this is the seam the widget already has to
        reach it through.

        **Recomputed, never stored.** `ConformerModel.molblock` keeps the
        coordinates the generator produced. See
        `chem/alignment.py::align_conformers_for_display` for why the
        alternative -- a transform carried on the model -- was rejected.

        Cached against the identity of the conformer set rather than
        recomputed per frame, because the viewer asks on every navigation
        and a superposition of a large set is not free. The key is the list
        of molblocks itself, so a regenerated set misses and an unchanged
        one hits.
        """
        molblocks = [conformer.molblock for conformer in model.conformers if conformer.molblock]
        if not molblocks:
            return []
        key = (model.uuid, tuple(molblocks))
        cached = self._display_cache.get(key)
        if cached is None:
            cached = align_conformers_for_display(molblocks)
            # One entry: the viewer looks at one molecule at a time, and an
            # unbounded cache of molblock lists is a real amount of memory.
            self._display_cache = {key: cached}
        return cached
