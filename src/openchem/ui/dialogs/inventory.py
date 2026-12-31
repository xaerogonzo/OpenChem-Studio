"""How to build every dialog for INSPECTION, in one place.

WHY THIS EXISTS, and it is the same argument as `tooltip_inventory`'s.
Two things need to construct every dialog in this application: the
`OPENCHEM_DRIVE` harness, which opens one so a screenshot can be taken of
it, and the help-contract guard, which walks one to ask whether its
controls are documented. Left to themselves those would become two
separate ideas of "the dialogs and what each needs", and the one that
falls out of step is always the one nobody remembers to update -- which
is exactly how `inapplicable_calculators` rotted into 27 wrong entries.

**IT KNOWS NO CHEMISTRY.** `tests/test_layering.py` forbids a `ui/`
module importing RDKit, and that rule is right here rather than
inconvenient: what a dialog needs is a MoleculeModel or a report, not the
means of computing one. `DialogContext` carries whatever the caller
already has, so this module only records which dialog takes what.

**A DIALOG THAT CANNOT BE BUILT IS REPORTED, NEVER SKIPPED.** Six of
these need a computed result -- a batch table, a per-atom calculator
result, an NMR spectrum -- and a context that has none of those must
yield "not available" rather than silently shrinking the universe. An
inventory that quietly omits what it could not construct reports full
coverage of a smaller world, which is the failure mode the whole
contract layer is written against.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Any


@dataclass
class DialogContext:
    """Whatever the caller already has, for builders to draw on.

    Every field is optional and defaults to None. A builder that needs one
    it has not been given raises `DialogUnavailable`, which the caller
    reports -- see the module docstring for why that is not a skip.
    """

    services: Any = None
    settings: Any = None
    molecule: Any = None
    project: Any = None
    #: A 3D molblock for the dialogs that draw one.
    conformer_molblock: str | None = None
    #: Producer-supplied results, keyed by the dialog that wants one, so a
    #: caller can supply only the ones it can afford to compute.
    results: dict[str, Any] = field(default_factory=dict)


class DialogUnavailable(RuntimeError):
    """This dialog needs something the context does not carry."""


@dataclass(frozen=True)
class DialogFixture:
    """One dialog, and how to build it."""

    #: The class name, which is also the `instance_path` prefix the walk
    #: is given -- so a control's path reads `PeriodicTableDialog/...`
    #: exactly as a panel's reads `MainWindow/Batch/...`.
    name: str
    build: Callable[[DialogContext], Any]
    #: What it needs beyond a bare context, in prose, for the report.
    needs: str = ""


def _require(context: DialogContext, *names: str) -> None:
    missing = [n for n in names if getattr(context, n, None) is None]
    if missing:
        raise DialogUnavailable(f"context carries no {', '.join(missing)}")


def _result(context: DialogContext, key: str) -> Any:
    value = context.results.get(key)
    if value is None:
        raise DialogUnavailable(f"context carries no {key!r} result")
    return value


def iter_dialog_fixtures() -> Iterator[DialogFixture]:
    """Every dialog this application can open, in a stable order.

    Imports live inside the builders so that importing this module costs
    nothing -- several of these pull in a web engine view.
    """

    def about(_context: DialogContext):
        from openchem.ui.dialogs.about_dialog import AboutDialog

        return AboutDialog()

    def conformer_options(_context: DialogContext):
        from openchem.ui.dialogs.conformer_options_dialog import ConformerOptionsDialog

        return ConformerOptionsDialog()

    def formulation(_context: DialogContext):
        from openchem.ui.dialogs.formulation_dialog import FormulationDialog

        # Needs nothing: an empty recipe is a valid starting state, and
        # the component picker degrades to disabled without a project.
        # That is what puts it in the bare-context half, so the help
        # guard covers every one of its controls for free.
        return FormulationDialog()

    def reaction_table(_context: DialogContext):
        from openchem.domain.reaction_math import evaluate
        from openchem.ui.dialogs.reaction_dialog import ReactionDialog

        # No chemistry: an empty table needs none, and this list has no engine.
        return ReactionDialog(calculate=lambda reaction: evaluate(reaction, [None] * len(reaction.rows)))

    def series_analysis(_context: DialogContext):
        from openchem.domain.series import SeriesAnalysis, SeriesMember
        from openchem.ui.dialogs.series_dialog import SeriesDialog

        return SeriesDialog(
            prepare=lambda uuid: SeriesMember(uuid, "molecule"),
            suggest_core=lambda smiles: None,
            analyse=lambda members, core: SeriesAnalysis(core, (), ()),
            group_svg=lambda smiles: "",
        )

    def solution_calculator(_context: DialogContext):
        from openchem.domain.reaction_math import RowProperties
        from openchem.ui.dialogs.solution_dialog import SolutionDialog

        return SolutionDialog(describe=lambda _smiles: RowProperties(problem="no engine here"))

    def goal_wizard(context: DialogContext):
        from openchem.domain.calculator_goals import SCOPE_THIS
        from openchem.ui.dialogs.goal_wizard_dialog import GoalWizardDialog

        _require(context, "services")
        return GoalWizardDialog(
            context.services.calculator_registry.get,
            lambda: list(context.project.molecules) if context.project is not None else [],
            lambda: None,
            lambda: (SCOPE_THIS, set()),
        )

    def lewis_pairing(context: DialogContext):
        from openchem.ui.dialogs.lewis_pairing_dialog import LewisPairingDialog, PairingContext, PairingHost

        _require(context, "services")
        molecules = list(context.project.molecules) if context.project is not None else []
        return LewisPairingDialog(PairingHost(
            molecules=lambda: [(m.display_name, m.uuid) for m in molecules],
            selected_uuid=lambda: None,
            evaluate=context.services.recipe_service.evaluate_lewis_pairing,
            context=lambda: PairingContext({}, {}, {}, False),
            keep=lambda run: False,
        ))

    def salt_composition(_context: DialogContext):
        from openchem.domain.salt_preview import MODE_ANALYZE, make_preview
        from openchem.ui.dialogs.salt_composition_dialog import SaltCompositionDialog, SaltHost

        return SaltCompositionDialog(SaltHost(
            molecules=lambda: [],
            selected_uuid=lambda: None,
            evaluate=lambda mode, first, second: make_preview(mode or MODE_ANALYZE, "No project."),
        ))

    def derived_scores(_context: DialogContext):
        from openchem.domain.score_editor import ConstantRow, Draft, InputRow
        from openchem.ui.dialogs.score_dialog import ScoreDialog, ScoreHost

        # Needs nothing: a host with no project is a valid state (the window says so), so it lands in the bare-context half and the help-contract
        # guard covers every control. One row of each kind is added, because the rows are controls too and a dialog opened with none would hide them.
        dialog = ScoreDialog(ScoreHost(
            has_project=lambda: True, scores=lambda: [], kept=lambda: [], reserved_names=lambda: [], molecule=lambda: None,
            preview=lambda definition, uuid: None, create=lambda **fields: None, update=lambda score_id, **fields: None, remove=lambda score_id: False,
        ))
        dialog.set_draft(Draft(inputs=(InputRow("psa", "descriptor:tpsa"),), constants=(ConstantRow("hi", "140", "\u00c5^2"),)))
        return dialog

    def peptide_sequence(_context: DialogContext):
        from openchem.ui.dialogs.peptide_sequence_dialog import PeptideSequenceDialog, PeptideSequenceHost

        return PeptideSequenceDialog(PeptideSequenceHost(
            expand=lambda text: "",
            insert_molblock=lambda molblock, callback: callback(None),
        ))

    def template_library(_context: DialogContext):
        from openchem.chem.engine import ChemistryEngine
        from openchem.domain.structure_template_store import StructureTemplateStore
        from openchem.ui.dialogs.template_library_dialog import TemplateLibraryDialog

        class _StubEditor:
            _molecule = None

            def get_molblock(self, callback):
                callback("")

            def insert_template_molblock(self, molblock, callback):
                callback(None)

        # A throwaway store so the help-contract walk never writes the user's library.
        from pathlib import Path
        import tempfile

        store = StructureTemplateStore(Path(tempfile.mkdtemp(prefix="openchem-templates-")))
        return TemplateLibraryDialog(_StubEditor(), ChemistryEngine(), store=store)

    def particle(_context: DialogContext):
        from openchem.ui.dialogs.particle_dialog import ParticleDialog

        # Needs nothing: it opens on a proton and composes from there, so
        # it lands in the bare-context half and the help-contract guard
        # covers every one of its controls for free.
        return ParticleDialog()

    def help_window(_context: DialogContext):
        from openchem.ui.dialogs.help_dialog import HelpDialog

        return HelpDialog()

    def periodic_table(_context: DialogContext):
        from openchem.ui.dialogs.periodic_table_dialog import PeriodicTableDialog

        return PeriodicTableDialog()

    def receptor_library(_context: DialogContext):
        from openchem.ui.dialogs.receptor_library_dialog import ReceptorLibraryDialog

        return ReceptorLibraryDialog()

    def settings_window(context: DialogContext):
        from openchem.ui.dialogs.settings_dialog import SettingsDialog

        # External Tools is a section of this window now, so this one
        # fixture covers both -- there is no second dialog to register.
        _require(context, "settings")
        services = context.services
        if services is not None:
            registry = services.calculator_registry
            definitions = [d for category in registry.categories() for d in registry.by_category(category)]
        else:
            # A SYNTHETIC classified calculator when there are no services, so
            # the Calculators page has a row for the guard to walk. Without one
            # its per-row controls would sit outside the guard's universe, the
            # way `calculator_settings` once did behind a `_require`.
            from openchem.domain.calculator import CalculatorDefinition, RegistryExecution
            from openchem.domain.calculator_support import (
                CalculatorSupport,
                SupportStage,
                Visibility,
            )

            definitions = [CalculatorDefinition(
                calculator_id="synthetic_limited", display_name="A limited calculator",
                category="test", description="A stand-in with a declared support level.",
                execution=RegistryExecution(compute=lambda mol, uuid, params: None),
                support=CalculatorSupport(
                    SupportStage.LIMITED, Visibility.HIDDEN, support_reason="a stand-in reason",
                    scope_note="nothing",
                ),
            )]
        # LIKEWISE A SYNTHETIC REGISTRY, so the Keyboard page has a row -- an edit box and a
        # Reset button -- for the guard to walk. Empty, its per-row controls would sit outside the
        # guard's universe, the way the Calculators page's did before it got a stand-in.
        from PySide6.QtGui import QAction

        from openchem.app.shortcut_registry import ShortcutRegistry

        shortcuts = ShortcutRegistry(context.settings)
        stand_in = QAction("A stand-in command")
        stand_in.setShortcut("Ctrl+Alt+Shift+F12")
        shortcuts.track("synthetic_command", stand_in)
        shortcuts.apply()
        return SettingsDialog(
            context.settings,
            result_store_service=services.result_store_service if services is not None else None,
            calculator_definitions=definitions,
            shortcut_registry=shortcuts,
        )

    def compare_results(_context: DialogContext):
        from openchem.domain.common import Provenance
        from openchem.domain.compare import ComparedResult, compare
        from openchem.domain.scientific_result import PerAtomDataset
        from openchem.ui.dialogs.compare_results_dialog import CompareResultsDialog

        # SYNTHETIC, so the help-contract guard reaches this window with a bare context: two
        # invented methods on a three-atom molecule. Nothing here is chemistry.
        def column(method: str, values: dict[int, float]) -> ComparedResult:
            return ComparedResult(PerAtomDataset(
                timestamp=0.0, property_id="partial_charge", name=f"Partial Charge ({method})",
                units="e", method=method, molecule_uuid="synthetic", values=values,
                provenance=Provenance(created_by="core", method=method, parameters={}),
            ))

        outcome = compare([column("method A", {0: -0.4, 1: 0.1, 2: 0.3}), column("method B", {0: -0.5, 1: 0.1, 2: 0.4})])
        return CompareResultsDialog(outcome, {0: "O", 1: "C", 2: "H"}, "a synthetic molecule")

    def command_palette(_context: DialogContext):
        from openchem.ui.dialogs.command_palette import CommandPalette

        return CommandPalette([])

    def structure_lookup(context: DialogContext):
        from openchem.ui.dialogs.structure_lookup_dialog import StructureLookupDialog

        _require(context, "molecule")
        return StructureLookupDialog(
            context.molecule.canonical_smiles or "",
            context.molecule.inchikey or "",
        )

    def calculator_settings(context: DialogContext):
        from openchem.ui.dialogs.calculator_settings_dialog import CalculatorSettingsDialog

        _require(context, "services")
        registry = context.services.calculator_registry
        categories = registry.categories()
        if not categories:
            raise DialogUnavailable("no calculator is registered")
        return CalculatorSettingsDialog(registry.by_category(categories[0])[0])

    def calculator_settings_all_kinds(_context: DialogContext):
        """Every parameter kind at once, from a SYNTHETIC definition.

        **THE FIXTURE ABOVE IS SKIPPED BY THE HELP-CONTRACT GUARD, and has
        been for as long as it has existed.** It calls `_require(context,
        "services")`, while `test_dialog_help_contracts` walks with a bare
        `DialogContext()` -- so it raises `DialogUnavailable` and every one
        of the settings dialog's parameter widgets goes unguarded. Found
        while adding a sixth kind, which would have shipped unguarded
        exactly as the five before it did.

        Synthetic rather than "the first registered calculator", so the
        coverage does not depend on which calculator happens to sort first
        and cannot quietly shrink when a registration changes. The two
        molecules are SMILES LITERALS -- data, not chemistry -- so this
        module's own "it knows no chemistry" rule is intact.
        """
        from openchem.domain.calculator import (
            PARAMETER_KINDS,
            CalculatorDefinition,
            CalculatorParameter,
            RegistryExecution,
        )
        from openchem.ui.dialogs.calculator_settings_dialog import (
            CalculatorSettingsDialog,
            MoleculeChoice,
        )

        extras = {
            "float": {"minimum": 0.0, "maximum": 1.0},
            "int": {"minimum": 0, "maximum": 10},
            "choice": {"choices": ["a", "b"], "choice_labels": ["A", "B"]},
        }
        defaults = {"float": 0.5, "int": 1, "bool": True, "choice": "a"}
        definition = CalculatorDefinition(
            calculator_id="every_parameter_kind",
            display_name="Every parameter kind",
            category="probe",
            description="A synthetic definition covering every parameter kind.",
            execution=RegistryExecution(compute=lambda *a, **k: None),
            parameters=[
                CalculatorParameter(
                    name=kind,
                    label=kind.title(),
                    kind=kind,
                    default=defaults.get(kind, ""),
                    **extras.get(kind, {}),
                )
                # DERIVED FROM THE VOCABULARY, never a hand-kept list: a
                # seventh kind is then walked without anybody remembering
                # to add it here.
                for kind in sorted(PARAMETER_KINDS)
            ],
        )
        return CalculatorSettingsDialog(
            definition,
            molecules=[MoleculeChoice("Ammonia", "N"), MoleculeChoice("Water", "O")],
        )

    def lewis(context: DialogContext):
        from openchem.ui.dialogs.lewis_diagram_dialog import LewisDiagramDialog

        _require(context, "molecule")
        return LewisDiagramDialog(context.molecule.molblock)

    def conformer_details(context: DialogContext):
        from openchem.ui.dialogs.conformer_details_dialog import ConformerDetailsDialog

        return ConformerDetailsDialog(_result(context, "conformer"))

    def virtual_screening(context: DialogContext):
        from openchem.ui.dialogs.virtual_screening_dialog import VirtualScreeningDialog

        _require(context, "services", "project")
        return VirtualScreeningDialog(
            context.services.screening_service,
            context.services.event_bus,
            context.project,
        )

    def structure_contents(context: DialogContext):
        from openchem.ui.dialogs.structure_contents_dialog import StructureContentsDialog

        return StructureContentsDialog("Receptor", _result(context, "structure_summary"))

    def batch_analysis(context: DialogContext):
        from openchem.ui.dialogs.batch_analysis_dialog import BatchAnalysisDialog

        _require(context, "services")
        return BatchAnalysisDialog(
            _result(context, "batch_table"), context.services.chemistry_engine
        )

    def calculator_inspector(context: DialogContext):
        from openchem.ui.dialogs.calculator_inspector_dialog import CalculatorInspectorDialog

        _require(context, "services", "molecule")
        return CalculatorInspectorDialog(
            context.services.chemistry_engine,
            context.molecule,
            _result(context, "per_atom"),
            context.conformer_molblock,
        )

    def nmr_view(context: DialogContext):
        from openchem.ui.dialogs.nmr_view_dialog import NmrViewDialog

        _require(context, "services", "molecule")
        return NmrViewDialog(
            context.services.chemistry_engine,
            context.molecule,
            _result(context, "nmr_spectrum"),
            context.conformer_molblock,
        )

    def pka_view(context: DialogContext):
        from openchem.ui.dialogs.pka_view_dialog import PkaViewDialog

        _require(context, "services", "molecule")
        dialog = PkaViewDialog(context.services.chemistry_engine, context.molecule)
        dialog.set_payload(context.molecule, context.results.get("pka"), context.results.get("pka_microspecies"))
        return dialog

    def spatial_result(context: DialogContext):
        from openchem.ui.dialogs.spatial_result_dialog import SpatialResultDialog

        return SpatialResultDialog(
            _result(context, "spatial_report"), context.conformer_molblock or ""
        )

    def pop_out_window(_context: DialogContext):
        from PySide6.QtWidgets import QLabel

        from openchem.ui.widgets.pop_out_host import PopOutHost

        # THE CONTENT IS A BARE LABEL ON PURPOSE. This window is a generic
        # container: it defines exactly ONE control of its own, the Return
        # to panel button, and what it happens to be wrapped around cannot
        # change that. Every real content widget is already walked in the
        # panel that owns it.
        #
        # It is registered at all because it owns that button. An earlier
        # draft argued a pure container needed no fixture, which stopped
        # being true the moment it gained a control -- and an unregistered
        # dialog's contracts are exactly what this guard exists to catch.
        return PopOutHost(QLabel("content"), title="Pop-out").pop_out()

    yield DialogFixture("AboutDialog", about)
    yield DialogFixture("ConformerOptionsDialog", conformer_options)
    yield DialogFixture("FormulationDialog", formulation)
    yield DialogFixture("ReactionDialog", reaction_table)
    yield DialogFixture("SeriesDialog", series_analysis)
    yield DialogFixture("SolutionDialog", solution_calculator)

    yield DialogFixture("ParticleDialog", particle)
    yield DialogFixture("HelpDialog", help_window)
    yield DialogFixture("PeriodicTableDialog", periodic_table)
    yield DialogFixture("ReceptorLibraryDialog", receptor_library)
    yield DialogFixture("CommandPalette", command_palette)
    yield DialogFixture("CompareResultsDialog", compare_results)
    yield DialogFixture("SettingsDialog", settings_window, needs="settings")
    yield DialogFixture("StructureLookupDialog", structure_lookup, needs="a molecule")
    yield DialogFixture("CalculatorSettingsDialog", calculator_settings, needs="the registry")
    yield DialogFixture(
        "CalculatorSettingsDialogAllKinds",
        calculator_settings_all_kinds,
        needs="nothing -- it is synthetic, so the guard actually walks it",
    )
    yield DialogFixture("LewisDiagramDialog", lewis, needs="a molecule")
    yield DialogFixture("VirtualScreeningDialog", virtual_screening, needs="a project")
    yield DialogFixture("GoalWizardDialog", goal_wizard, needs="the service container")
    yield DialogFixture("LewisPairingDialog", lewis_pairing, needs="the service container")
    yield DialogFixture("SaltCompositionDialog", salt_composition)
    yield DialogFixture("ScoreDialog", derived_scores)
    yield DialogFixture("PeptideSequenceDialog", peptide_sequence)
    yield DialogFixture("TemplateLibraryDialog", template_library)
    yield DialogFixture("ConformerDetailsDialog", conformer_details, needs="a conformer")
    yield DialogFixture(
        "StructureContentsDialog", structure_contents, needs="a parsed structure summary"
    )
    yield DialogFixture("BatchAnalysisDialog", batch_analysis, needs="a computed batch table")
    yield DialogFixture(
        "CalculatorInspectorDialog", calculator_inspector, needs="a per-atom result"
    )
    yield DialogFixture("NmrViewDialog", nmr_view, needs="an NMR spectrum")
    yield DialogFixture("PkaViewDialog", pka_view, needs="a molecule")
    yield DialogFixture("SpatialResultDialog", spatial_result, needs="a report carrying shapes")
    yield DialogFixture("PopOutWindow", pop_out_window)


def dialog_names() -> list[str]:
    """Every fixture name, for a caller that wants to offer a choice."""
    return [fixture.name for fixture in iter_dialog_fixtures()]
