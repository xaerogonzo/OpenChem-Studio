from __future__ import annotations

from dataclasses import dataclass, replace
from functools import partial

import logging
import time
import weakref
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QPoint, QUrl, Qt
from PySide6.QtCore import QTimer
from PySide6.QtGui import (
    QAction,
    QActionGroup,
    QCloseEvent,
    QDesktopServices,
    QGuiApplication,
    QUndoStack,
)
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDockWidget,
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from openchem.app.session import SessionManager
from openchem.app.menu_help import MENU_HELP
from openchem.app import menu_layout
from openchem.ui import menu_icons
from openchem.app.shortcut_registry import ShortcutRegistry
from openchem.app.settings import (
    CONFORMER_KEEP_OPTIMIZED,
    APPEARANCE,
    DRAWING_BOND_CLICK,
    DRAWING_BOND_KEYS,
    RAIL_HIDES_PANELS,
    RECOVERY_DELAY_SECONDS,
    RECOVERY_ENABLED,
    Settings,
    dialog_start_directory,
    remember_chosen_path,
    suggested_save_path,
)
from openchem.chem.calculation_input import (
    canonical_conformer,
    find_source_conformer,
    with_kept_quantum_optimized,
    with_optimization_origin,
    with_source_atom_map,
)
from openchem.chem.engine import StructureEditError
from openchem.chem.identifiers import identifier_for_molblock
from openchem.chem.isotopes import IsotopeError, element_at, same_structure, set_isotope
from openchem.chem.stereochemistry import StereochemistryConflict
from openchem.chem.structure_clipboard import parse_structure_text
from openchem.commands.conformer_commands import (
    AdoptConformerCommand,
    AddConformerCommand,
    RedrawFlatCommand,
    ReplaceConformerCommand,
    SetConformersCommand,
)
from openchem.commands.docking_commands import SetDockingResultCommand
from openchem.commands.import_export_commands import ExportMoleculeCommand, ImportMoleculeCommand
from openchem.commands.macromolecule_commands import AddMacromoleculeCommand
from openchem.commands.molecule_commands import (
    AddMoleculeCommand,
    ChooseComponentCommand,
    SetMultiplicityCommand,
    EditStructureCommand,
    RenameMoleculeCommand,
)
from openchem.domain.appearance import Appearance, appearance_from_stored
from openchem.domain.crystal import CrystalModel
from openchem.domain.macromolecule import MacromoleculeModel
from openchem.domain.molecule import MoleculeModel
from openchem.domain.calculator import GEOMETRY, RegistryExecution
from openchem.domain.project import ProjectModel
from openchem.domain.property_execution import PropertyExecutionStore
from openchem.domain.quantum_chemistry_run import QuantumChemistryRunStore
from openchem.domain.recipe_run import RecipeRunStore
from openchem.domain.result_store import SessionResultStore, result_id_of
from openchem.domain.score_definition_store import ScoreDefinitionStore
from openchem.domain.synthesis_plan_store import SynthesisPlanStore
from openchem.domain.synthesis_route import RouteStatus
from openchem.events.events import (
    CrystalSelected,
    ConformersChanged,
    ConformersReady,
    DescriptorComputed,
    DockingResultReady,
    FormulationSelected,
    MoleculeChanged,
    MoleculeSelected,
    RecalculationDue,
    SettingsChanged,
    StructureChecked,
    MoleculeSnapshotUpdated,
    PluginLoaded,
    PluginUnloaded,
    QuantumChemistryJobStateChanged,
    QuantumChemistryResultReady,
    QuantumChemistryRunCompleted,
    QuantumChemistryRunDeleted,
    ResultRecorded,
    ScoreDefinitionsChanged,
    SynthesisRouteReady,
)
from openchem.app.calculation_host import CalculationHost
from openchem.app.synthesis_host import SynthesisHost
from openchem.plugins.manager import PluginManager
from openchem.services.container import ServiceContainer
from openchem.services.result_store_service import SUBSTANCE_PART
from openchem.ui.widgets.help_tooltip import apply_help_tooltip
from openchem.ui.dialogs.about_dialog import AboutDialog
from openchem.ui.dialogs.settings_dialog import EXTERNAL_TOOLS, PANELS, SettingsDialog
from openchem.ui.dialogs.conformer_options_dialog import OrcaGenerationOffer
from openchem.ui.dialogs.help_dialog import HelpDialog
from openchem.ui.dialogs.periodic_table_dialog import PeriodicTableDialog
from openchem.ui.dialogs.structure_lookup_dialog import StructureLookupDialog
from openchem.ui.panels.console_panel import ConsolePanel
from openchem.ui.panels.alignment_panel import AlignmentPanel
from openchem.ui.panels.atom_inspector_panel import AtomInspectorPanel
from openchem.ui.panels.interactions_panel import InteractionsPanel
from openchem.ui.panels.batch_panel import BatchPanel
from openchem.ui.dialogs.calculator_settings_dialog import plain_label
from openchem.ui.dialogs.goal_wizard_dialog import GoalWizardDialog
from openchem.ui.dialogs.lewis_pairing_dialog import LewisPairingDialog, PairingContext, PairingHost
from openchem.ui.dialogs.salt_composition_dialog import SaltCompositionDialog, SaltHost
from openchem.ui.dialogs.score_dialog import ScoreDialog, ScoreHost
from openchem.ui.dialogs.peptide_sequence_dialog import PeptideSequenceDialog, PeptideSequenceHost
from openchem.domain.pinned_category_store import PinnedCategoryStore
from openchem.ui.dialogs.template_library_dialog import TemplateLibraryDialog
from openchem.ui.widgets.pinned_category_toolbar import PinnedCategoryToolbar
from openchem.ui.panels.docking_panel import DockingPanel
from openchem.ui.panels.jobs_panel import CANCEL_ALL_BUTTON, JobsPanel
from openchem.ui.panels.project_explorer_panel import ProjectExplorerPanel
from openchem.ui.panels.property_panel import PropertyPanel
from openchem.ui.panels.quantum_chemistry_panel import QuantumChemistryPanel
from openchem.ui.visualization import build_interaction_layers
from openchem.ui.panels.structure_check_panel import RECHECK_BUTTON, StructureCheckPanel
from openchem.ui.widgets.checker_status_indicator import CheckerStatusIndicator
from openchem.app import dock_expansion
from openchem.app.dock_expansion import ExpandState
from openchem.ui.widgets.dock_layout_menu import SIDE_AREAS, DockMenuState, populate_layout_menu, side_of
from openchem.ui.widgets.dock_title_bar import DockTitleBar
from openchem.ui.panels.comparison_panel import ComparisonPanel
from openchem.ui.reader_entries import entries_for_molecule
from openchem.ui.widgets.compare_readers import CompareReaders
from openchem.ui.fact_link_router import FactLinkRouter
from openchem.ui.widgets.panel_rail import (
    DEFAULT_GROUP,
    PanelRail,
    builtin_group_of,
    builtin_order_of,
)
from openchem.ui.widgets.pop_out_host import PopOutHost
from openchem.ui.widgets.workflow_body import HOME_PROPERTIES, HOME_TAB, WorkflowPlaceholder
from openchem.ui.widgets.results_view import ResultsView
from openchem.ui.widgets.results_workspace import REPORT_MENU, ResultsWorkspace
from openchem.ui.widgets.molecule_editor_widget import MoleculeEditorWidget
from openchem.ui.widgets.molecule_viewer3d_widget import MoleculeViewer3DWidget
from openchem.ui.widgets.molstar_viewer_backend import MolStarViewerBackend

logger = logging.getLogger("openchem.ui")

#: Dock objectName -> help topic key. Keyed on objectName rather than the
#: dock title because the title is user-visible text and a rename would
#: silently unwire the help; objectName is already load-bearing for Qt's
#: own state save/restore.
#:
#: Every key here is checked against the documents by tests/test_help.py,
#: so a topic anchor deleted during a documentation sweep fails the suite
#: rather than producing an empty help window.
#: Bumped whenever the dock ARRANGEMENT changes in a way a saved layout
#: cannot express. A stored state from an older arrangement is discarded
#: rather than migrated: `QMainWindow.saveState` is an opaque blob with no
#: readable structure, so there is nothing to migrate -- the only honest
#: options are "restore it" and "do not".
#:
#: "2" is the rail: the right-hand panels stopped being tabified.
def _bind(method, argument):
    """A no-argument callable for the palette.

    `functools.partial` over a bound method, which DOES hold the window
    strongly -- and is fine here, unlike in a `connect()`. The difference
    is lifetime: a connected callable is held by PySide for as long as the
    sender exists, which is what rooted a whole window once. These live on
    a `Command` inside one modal dialog and die with it.
    """
    return partial(method, argument)


#: Set on a menu action so the palette can say which menu it came
#: from. A Qt property rather than a dict keyed by the action, for
#: the reason `empty_state.py` records at length.
_MENU_SOURCE_PROPERTY = "openchem_menu_source"

#: Menu label -> other words that should find it in the command palette.
#:
#: **THE FILE FORMATS ARE THE POINT.** Somebody arrives holding a `.cif`
#: and types "cif"; before this the palette answered "Scientific
#: Limitations" and "Open Project Plugins Folder", because its only index
#: was the display name and the subsequence tier will match almost
#: anything. Measured against the real ranker: `sdf`, `xyz`, `mmcif`,
#: `protein`, `lattice` and `unit cell` returned NOTHING, and `pdb`
#: returned "Periodic Table...".
#:
#: Calculators need no entry here -- they carry `tags`, which the palette
#: now reads. This map exists only because a `QAction` has nowhere to put
#: one, and it is deliberately small: format names and the domain word
#: for features whose label is a different word entirely.
#:
#: A HAND-WRITTEN MAP KEYED ON A LABEL IS THE SHAPE THAT ROTS -- it is
#: how `inapplicable_calculators` went 22-of-49 correct -- so
#: `test_every_menu_keyword_names_a_live_action` fails if a key stops
#: matching a real menu item, naming the stale key.
_MENU_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Import Molecule...": ("molfile", "sdf", "sdfile", "xyz", "smi", "open structure"),
    "Export Molecule...": ("molfile", "sdf", "xyz", "save structure"),
    "Export Project as SDF...": ("sdfile", "all molecules", "library", "save all"),
    "Import Macromolecule...": ("pdb", "mmcif", "protein", "receptor", "biomolecule"),
    "Import Crystal Structure...": ("cif", "mmcif", "lattice", "unit cell", "solid", "xrd"),
    # `explosive`, `detonation` and `mixture` point here and nowhere else:
    # the single-substance calculators refuse every classic formulation
    # ingredient on its own, so "how do I get a detonation pressure for
    # ANFO" has one answer and this is it.
    # NOT "formulation": that is already a word of the label, so the
    # palette finds it by label and the keyword would only make the map
    # look bigger than it is.
    "Energetic Formulation...": (
        "mixture", "explosive", "detonation", "anfo", "blend",
    ),
    "Receptor Library...": ("pdb", "protein", "target", "docking"),
    "Series Analysis...": ("r-group", "scaffold", "core", "sar", "analogues", "substituents", "table"),
    "Solution Calculator...": ("molarity", "dilution", "c1v1", "concentration", "weigh", "stock"),
    "Reaction Table...": ("stoichiometry", "yield", "limiting reagent", "equivalents", "atom economy"),
    "Run Calculators by Goal...": ("wizard", "guided", "recommended", "charge", "solubility", "shape", "drug-likeness"),
    # NOT "orca", "geometry" or "optimization": words of the label, which the palette finds directly.
    "ORCA Geometry Optimization...": ("optimize", "optimise", "relax", "minimize", "quantum", "conformer"),
    "Periodic Table...": ("element", "isotope", "atomic number", "electron configuration"),
    # NOT "quark" or "hadron": both are words of the label, so the palette
    # finds them directly and a keyword would only pad the map.
    "Quarks and Hadrons...": (
        "particle", "baryon", "meson", "proton", "strangeness", "isospin",
    ),
    "Identify Structure Online...": ("pubchem", "lookup", "search online", "name"),
    "External Tools...": ("orca", "vina", "sidecar", "executable", "path"),
    "Settings...": ("preferences", "recovery", "autosave", "revisions"),
    "Check Structure...": ("valence", "sanitise", "sanitize", "validate", "problems"),
    "Template Library...": ("templates", "amino acids", "rings", "my templates"),
    # NOT "peptide" or "sequence": words of the label, which the palette finds directly.
    "Peptide Sequence...": ("AEG", "amino acids"),
    # `crystal`, `cif` and `smiles` deliberately point HERE as well as at
    # the importer. "How do I turn a SMILES into a crystal structure" is a
    # question with a real answer -- you cannot, it has to be measured --
    # and that answer now opens this document rather than living nowhere.
    # The importer still wins the ranking, because its LABEL matches and a
    # keyword never outranks a label.
    "Scientific Limitations": (
        "cannot", "caveat", "accuracy", "trust", "limits",
        "crystal", "cif", "smiles", "lattice", "polymorph", "prediction",
    ),
}

def _descriptor_names() -> list[tuple[str, str]]:
    """(descriptor_id, display name) for every computed property.

    Both spec tables, because the providers publish from both and a
    reader looking for "Radius of Gyration" does not know or care that
    the shape descriptors live in a second list.

    Imported here rather than at module scope: `tests/test_layering.py`
    forbids a `ui/` module importing RDKit, and `descriptor_providers`
    pulls it in at import time. `app/` is not `ui/`, but keeping the
    chemistry import inside the function is the same courtesy and costs
    nothing -- this runs once per palette open.
    """
    from openchem.chem.descriptor_providers import (
        _DESCRIPTOR_SPECS,
        _SHAPE_DESCRIPTOR_SPECS,
    )

    return [(spec[0], spec[1]) for spec in _DESCRIPTOR_SPECS] + [
        (spec[0], spec[1]) for spec in _SHAPE_DESCRIPTOR_SPECS
    ]


#: What the right-hand dock opens at on a fresh layout, before the
#: quarter-of-the-window cap in `_set_initial_right_dock_width` applies.
#: Measured from the panels themselves -- see that method for the table.
_INITIAL_RIGHT_DOCK_WIDTH = 420


def initial_right_dock_width(available_width: int, dock_minimum: int) -> int:
    """How wide the right-hand dock opens on a fresh layout.

    A pure function so the table below is testable without a window, for
    the reason the command palette's `score()` is one: **the suite's
    `offscreen` platform reports an 800 px screen**, so the cap always
    bites there and the end-to-end effect is invisible. A test asserting
    the resulting dock width would pass at 280 on every machine while
    proving nothing about what a user with a real display sees.

        available   dock_minimum   ->  result
             1920            280        420   the desired width
             1366            280        341   capped at a quarter
             1024            280        280   capped below the floor
              800            280        280   the test platform

    See `MainWindow._set_initial_right_dock_width` for where the 420 and
    the quarter come from. Verified end to end by driving the real app on
    a 1920 px display: 280 before, 420 after, captions no longer eliding.
    """
    return max(dock_minimum, min(_INITIAL_RIGHT_DOCK_WIDTH, available_width // 4))


_LAYOUT_VERSION = "4"
_LAYOUT_VERSION_KEY = "ui/layout_version"
#: Docks the user has placed, which the rail leaves on screen. Saved beside
#: the window state, and read only when that state is restored.
_USER_PLACED_KEY = "ui/user_placed_docks"
_RAIL_COLLAPSED_KEY = "ui/rail_collapsed"

#: What the central editor is never squeezed below, in pixels.
#:
#: Chosen from measurement rather than taste, and bounded on both sides:
#: the window's non-centre chrome is 567 px on a real desktop and 854 under
#: Qt's `offscreen`, so 400 puts the window minimum at 967 and 1254 against
#: the 1366 this product supports. 640 would put `offscreen` at 1494 and
#: redden `test_the_window_can_be_made_narrower_than_a_small_laptop`.
CENTRAL_FLOOR = 400


def _as_bool(value: object) -> bool:
    """QSettings hands back whatever the backend stored.

    An INI file -- which is what the suite's `isolated_settings` uses --
    returns the STRING "false", and `bool("false")` is True. The registry
    returns a real bool. A setting that round-trips on one backend and
    inverts on the other is the shape `QSettings.setDefaultFormat` already
    cost this project once.
    """
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes")
    return bool(value)

#: The elements the atom menu offers under "Change X to": the ones drawn most, in the editor's own
#: order. Anything else is one Edit... away (its Atom Properties dialog takes any symbol).
_ATOM_MENU_ELEMENTS = ("C", "N", "O", "S", "P", "F", "Cl", "Br", "I", "H")


def _history_compare_label(item) -> str:
    from openchem.domain.history_compare import history_compare_label

    return history_compare_label(item)

HELP_TOPIC_BY_DOCK = {
    "Project_Explorer": "projects",
    "Properties": "properties",
    "Results": "results",
    "Docking": "docking",
    "Quantum_Chemistry": "quantum-chemistry",
    "Batch": "batch",
    "Compare": "compare",
    "Structure_Check": "structure-check",
    "3D_Alignment": "alignment",
    "Atom_Inspector": "atom-inspector",
    "Interactions": "interactions",
    "Jobs": "jobs",
    "Console": "jobs",
}

#: A PLUGIN panel's dock (named by the panel id the plugin registered, spaces as underscores) -> topic. Kept apart from `HELP_TOPIC_BY_DOCK` because that map is read against the docks
#: the window builds with no plugin loaded: a plugin's dock is absent from those windows, and a guard that expects every key to be on screen would fail for it.
HELP_TOPIC_BY_PLUGIN_DOCK = {
    "AI_Assistant": "plugin-ai-assistant",
    "Database_Search": "plugin-database-search",
    "Reaction_Prediction": "plugin-reaction-prediction",
    "Synthesis": "synthesis",
}


def help_topic_of_dock(object_name: str) -> str | None:
    """The topic a dock opens, whether the window builds the dock itself or a plugin supplies it; None when nothing is written about it."""
    return HELP_TOPIC_BY_DOCK.get(object_name) or HELP_TOPIC_BY_PLUGIN_DOCK.get(object_name)


#: Centre tab label -> topic, for when no panel with help is in front.
HELP_TOPIC_BY_CENTRE_TAB = {
    "2D Editor": "centre-tabs",
    "3D Viewer": "centre-tabs",
    "Macromolecule Viewer": "docking",
}


#: The rail panel id of each workflow that can live in Properties.
_DOCK_BY_WORKFLOW = {"docking": "Docking", "alignment": "3D_Alignment"}

#: The same table the other way round: a rail click names a dock, and this says which workflow it is.
_WORKFLOW_BY_DOCK = {dock: workflow for workflow, dock in _DOCK_BY_WORKFLOW.items()}

#: The Qt property that carries a workflow's id on the note its tab shows, so one bound
#: method serves every workflow (a lambda capturing `self` would root the window).
_WORKFLOW_ID_PROPERTY = "openchem_workflow_id"
#: Molecule UUID on a pKa window, read from `sender()` when it is destroyed.
_PKA_VIEW_UUID_PROPERTY = "openchem_pka_view_uuid"


@dataclass
class _WorkflowHome:
    """Where one workflow's pieces are, so it can be moved without being rebuilt."""

    panel: QWidget
    title: str
    scroll: QScrollArea | None = None
    placeholder: QWidget | None = None


class MainWindow(QMainWindow):
    """QMainWindow: menu bar, dock layout, owns the QUndoStack.

    Panels are constructed with the injected ServiceContainer/EventBus and
    never touch `chem/` directly — this class is the composition point
    where UI meets services/commands.
    """

    def __init__(self, services: ServiceContainer, settings: Settings, session: SessionManager) -> None:
        super().__init__()
        self._services = services
        self._settings = settings
        self._session = session
        # Before the first `_document`, which registers each action's shortcut with it; the
        # overrides are put in force once every menu exists (`_shortcuts.apply()`).
        self._shortcuts = ShortcutRegistry(settings)
        self._undo_stack = QUndoStack(self)
        # Docking state, before any dock exists -- see `_on_dock_moved`.
        # `_arranging` starts True and is cleared at the END of construction:
        # every dock this constructor adds, and the saved layout it restores,
        # fires the same signals a user's drop does.
        self._arranging = True
        self._user_placed_docks: set[str] = set()
        self._default_dock_areas: dict[str, Qt.DockWidgetArea] = {}
        self._docks_to_classify: set[QDockWidget] = set()
        self._classify_timer = QTimer(self)
        self._classify_timer.setSingleShot(True)
        self._classify_timer.setInterval(0)
        self._classify_timer.timeout.connect(self._classify_moved_docks)
        #: The one Expand panel in force, if any (see `app/dock_expansion.py`), and a flag that keeps the window's own
        #: resizing from being taken for the user's change of layout. A window resize re-applies it after a pause.
        self._expand_state: ExpandState | None = None
        self._expand_busy = False
        self._expand_timer = QTimer(self)
        self._expand_timer.setSingleShot(True)
        self._expand_timer.setInterval(80)
        self._expand_timer.timeout.connect(self._reapply_expansion)
        self._plugin_panels: dict[str, QDockWidget] = {}
        self._plugin_menu_actions: dict[str, list[QAction]] = {}
        #: Whether a docked pose is currently drawn into the
        #: macromolecule viewer, and which receptor it went into.
        self._showed_a_pose = False
        self._last_pose_receptor_uuid: str | None = None

        self.setWindowTitle("OpenChem Studio")
        self.resize(1280, 800)

        self._editor = MoleculeEditorWidget(
            services.chemistry_engine, services.event_bus, self._undo_stack, parent=self
        )
        self._viewer3d = MoleculeViewer3DWidget(
            services.conformer_service,
            services.measurement_service,
            services.event_bus,
            parent=self,
            spatial_overlay_service=getattr(services, "spatial_overlay_service", None),
            settings=settings,
        )
        # The imported unit cell, retained so a click on it can be
        # answered. Deliberately NOT in the project tree -- see
        # `_import_crystal` for why a crystal is not a molecule.
        self._crystal = None
        self._crystal_scene: dict | None = None
        #: Which CrystalModel the viewer is currently showing.
        self._crystal_uuid: str | None = None
        #: The one site-environment dialog, reused across clicks.
        self._site_dialog: tuple[QDialog, object] | None = None
        # Sibling to Mol3DViewerBackend (small molecules) — Mol* is for
        # macromolecular/crystallographic structures (MacromoleculeModel),
        # a genuinely different content shape, so it gets its own tab
        # rather than being squeezed into the existing 3D Viewer widget.
        self._macromolecule_viewer = MolStarViewerBackend(parent=self)
        self._center_tabs = QTabWidget(self)
        self._center_tabs.addTab(self._editor, "2D Editor")
        self._center_tabs.addTab(self._viewer3d, "3D Viewer")
        self._center_tabs.addTab(self._macromolecule_viewer.widget(), "Macromolecule Viewer")
        # A DELIBERATE FLOOR FOR THE EDITOR, rather than one that emerges.
        #
        # Nothing enforced a central minimum, so it was whatever the widest
        # control in the widest tab happened to leave behind -- measured in
        # the running app at 149 px, below even the 200 the tests reasoned
        # about. `CENTRAL_FLOOR` in tests/test_right_dock_width.py has always
        # been a test-only notion; this is what makes it true of the product.
        #
        # ON THE `QTabWidget`, not on a page and not on the window. A
        # `QTabWidget` takes the MAXIMUM over its pages, so a floor set on
        # the 2D editor would guarantee nothing for the 3D and Macromolecule
        # viewers and would evaporate the moment that page was restructured;
        # a floor on the WINDOW is the 1877-2055 px bug the flow layout was
        # written to remove. This is also the object
        # `test_the_centre_does_not_force_the_window_wide` measures, so the
        # ceiling and the floor are bounds on ONE quantity rather than two.
        #
        # 400 clears the arithmetic at the narrowest width the product
        # claims: 567 px of non-centre chrome measured on the real desktop
        # puts the window minimum at 967, against a 1366 laptop.
        self._center_tabs.setMinimumWidth(CENTRAL_FLOOR)
        self.setCentralWidget(self._center_tabs)

        self._project_explorer = ProjectExplorerPanel(
            services.event_bus,
            self._undo_stack,
            self,
            on_duplicate=self._duplicate_molecule,
            on_identify=self._identify_structure,
            on_check=self._show_structure_check_panel,
            on_edit_formulation=self._edit_formulation,
            on_edit_reaction=self._edit_reaction,
            on_edit_solution=self._edit_solution,
            on_edit_series=self._edit_series,
            on_new_molecule=self._new_molecule,
        )
        self._property_panel = PropertyPanel(
            services.event_bus,
            services.calculator_registry,
            services.descriptor_service,
            services.chemistry_engine,
            self,
            on_add_structure=self._add_generated_structure,
            # The SAME counter DescriptorService stamps every result with,
            # so the merged results window's "stale" marks compare like
            # with like rather than two notions of a version.
            structure_version_of=services.structure_check_service.current_version,
            substance_perception_needed=self._substance_perception_needed,
            settings=self._settings,
            # So "Run selected" can also run on several molecules, into the project table.
            batch_service=services.batch_service,
        )
        # The footer's "N calculators hidden" link: the window owns the dialogs.
        self._property_panel.settings_requested.connect(self.show_settings)
        # A Properties row for a calculator run from another panel: show that panel.
        self._property_panel.service_panel_requested.connect(self._on_service_panel_requested)
        # A "Needs setup" chip: the External Tools tab that configures that calculator.
        self._property_panel.tool_setup_requested.connect(self._show_tool_setup)
        # "About this calculator" on a launcher row: the window owns the help window.
        self._property_panel.help_requested.connect(self._show_help)
        # The row that picks which piece of a salt or mixture to compute on: a command, so it undoes.
        self._property_panel.component_choice_requested.connect(self._on_component_choice_requested)
        if services.result_store_service is not None:
            # A retained result is unsaved work: the user asked for results
            # to live in the project file, so one that is not there yet is
            # exactly what the unsaved-changes prompt is for.
            services.result_store_service.add_recorded_listener(self._on_result_retained)
        if services.recipe_service is not None:
            # The answers kept in the project (Tools > Lewis Acid-Base Pairing > Keep) are read in Results, under each
            # molecule that took part, and read stale when the project has moved on from them.
            self._property_panel.attach_recipe_answers(services.recipe_service.answers_for)
        if services.score_service is not None:
            # The scores a person defined are read in Results beside everything else, evaluated against the molecule's current results each time.
            self._property_panel.attach_score_answers(services.score_service.answers_for)
            # And the Presets menu can tick what they read, so a project run gives each of them a column.
            self._property_panel.attach_score_definitions(self._score_definitions)
        self._console_panel = ConsolePanel(self)
        self._docking_panel = DockingPanel(
            services.docking_service,
            services.chemistry_engine,
            self._settings,
            services.event_bus,
            self,
            result_store_service=services.result_store_service,
        )
        # A BOUND METHOD, never a lambda capturing self -- PySide6 holds a
        # connected plain callable strongly, which leaked whole windows
        # (tests/test_qt_object_disposal.py). Covers the derive, receptor
        # change and spinbox-edit transitions in one connection, because all
        # three go through the panel's own box writer.
        self._docking_panel.box_changed.connect(self._sync_docking_box_overlay)
        self._quantum_chemistry_panel = QuantumChemistryPanel(
            services.quantum_chemistry_service,
            services.chemistry_engine,
            self._settings,
            services.event_bus,
            self,
            qm_surface_service=services.qm_surface_service,
            result_store_service=services.result_store_service,
        )
        self._quantum_chemistry_panel.multiplicity_requested.connect(self._on_multiplicity_requested)
        self._alignment_panel = AlignmentPanel(services.alignment_service, services.event_bus, self, settings=settings)
        # EACH WORKFLOW IS ONE PANEL WITH TWO HOMES: its own tab (what it always had) or a section
        # of Properties. The panel is never built twice, so its inputs, result and 3D view are one
        # wherever it is; `_move_workflow` moves it and `_workflow_homes` records where each lives.
        self._workflow_homes: dict[str, _WorkflowHome] = {}
        for workflow_id, title, panel, keywords in (
            (
                "alignment",
                "Align several molecules",
                self._alignment_panel,
                "3D alignment superimpose overlay reference rmsd ensemble multiple molecules",
            ),
            (
                "docking",
                "Dock a molecule into a receptor",
                self._docking_panel,
                "docking autodock vina receptor ligand pose binding affinity search box rescore screening",
            ),
        ):
            home = self._stored_workflow_home(workflow_id)
            self._property_panel.add_workflow(
                workflow_id, title, keywords, home, panel if home == HOME_PROPERTIES else None
            )
            self._workflow_homes[workflow_id] = _WorkflowHome(panel=panel, title=title)
        # The search box is drawn on the structure while the docking workflow is OPEN where it
        # lives; opening or closing its section changes that.
        self._property_panel.workflow_section("docking").expansion_changed.connect(
            self._sync_docking_box_overlay
        )
        self._property_panel.workflow_move_requested.connect(self._on_workflow_move_requested)
        # THE GOAL WIZARD: one, built when first asked for and raised after that.
        self._goal_wizard: GoalWizardDialog | None = None
        self._property_panel.goal_wizard_requested.connect(self._on_goal_wizard_action)
        # THE LEWIS PAIRING WINDOW: one, built when first asked for and raised after that.
        self._lewis_pairing: LewisPairingDialog | None = None
        self._salt_composition: SaltCompositionDialog | None = None
        self._score_dialog: ScoreDialog | None = None
        self._template_library: TemplateLibraryDialog | None = None
        self._peptide_sequence: PeptideSequenceDialog | None = None
        self._property_panel.workflow_tab_requested.connect(self._on_workflow_tab_requested)
        self._interactions_panel = InteractionsPanel(
            services.chemistry_engine, services.event_bus, self
        )
        self._atom_inspector_panel = AtomInspectorPanel(
            services.chemistry_engine,
            services.event_bus,
            atom_fact_service=services.atom_fact_service,
            structure_check_service=services.structure_check_service,
            parent=self,
        )
        self._fact_link_router = self._build_fact_link_router()
        self._atom_inspector_panel.link_activated.connect(self._on_atom_fact_link)
        # THE SAME ROUTER FOR THE RESULTS READER. Its requests are the
        # same three outcomes -- opened, unavailable, unknown target --
        # and a second dispatch would be a second place for a target to
        # go unrouted, which is the dead-button defect 0g removed.
        self._property_panel.link_activated.connect(self._on_atom_fact_link)
        self._atom_inspector_panel.atoms_highlighted.connect(self._on_facts_highlighted)
        self._atom_inspector_panel._facts.compare_requested.connect(self._on_compare_requested)
        # The 3D viewer already reports clicks -- it has since the distance
        # measurement was built -- so this is a connection, not new
        # integration. The atom TABLE stays the primary navigation: a
        # molecule just drawn has no conformer, which is exactly when
        # somebody wants to inspect an atom.
        self._viewer3d.atom_clicked.connect(self._atom_inspector_panel.select_atom)
        # A crystal click goes somewhere else entirely, and deliberately
        # NOT to `select_atom`: a crystal atom and a molecular atom that
        # share index 7 are not the same object. The inspector only
        # survived crystal clicks before this because `_atom_is_in_report`
        # happens to refuse out-of-range indices.
        self._viewer3d.crystal_site_clicked.connect(self._on_crystal_site_clicked)
        # Selecting a crystal in the tree redraws it. Its OWN event: a
        # crystal uuid published as `MoleculeSelected` would be looked up
        # in `project.molecules` by every subscriber, found missing, and
        # leave each panel showing the previous molecule beside a
        # crystal's name.
        services.event_bus.subscribe(CrystalSelected, self._on_crystal_selected)
        # Selecting a formulation shows its report. Its OWN event too, on
        # the identical reasoning -- see `FormulationSelected`.
        services.event_bus.subscribe(
            FormulationSelected, self._on_formulation_selected
        )
        # And the 2D canvas, which turned out to be possible after all --
        # Ketcher's editor carries a `selectionChange` event even though
        # its public `subscribe()` facade does not accept that name.
        # Which atom the 2D editor last reported, as a MOLFILE POSITION --
        # `main.jsx` translates Ketcher's pool id before it crosses the
        # bridge, so this indexes the molblock the model holds.
        self._selected_atom_index: int | None = None
        self._editor.atom_selected.connect(self._on_editor_atom_selected)
        # AND BACK THE OTHER WAY. `atom_selected` was emitted by the
        # inspector and connected to nothing -- its own docstring said
        # "so viewers can highlight it" and no viewer ever heard it, so
        # picking a row named an atom you then had to find by eye.
        self._atom_inspector_panel.atom_selected.connect(
            self._on_inspector_atom_selected
        )
        self._editor.atom_context_menu.connect(self._show_atom_context_menu)
        self._editor.bond_order_key_pressed.connect(self._on_bond_order_key)
        # The page swallows the key BEFORE the editor sees it, so the setting has to be known
        # there: pushed at startup and whenever it changes, never read at the moment of the key.
        self._editor.set_bond_keys_enabled(bool(settings.preference(DRAWING_BOND_KEYS)))
        self._editor.set_bond_click_enabled(bool(settings.preference(DRAWING_BOND_CLICK)))
        services.event_bus.subscribe(SettingsChanged, self._on_drawing_setting_changed)
        self._atom_inspector_panel.isotopes_requested.connect(
            self._show_isotopes_for_selection
        )
        # And bonds, through the same Ketcher event. `select_bond` had no
        # caller until this line existed; the 3D viewer cannot supply one,
        # because 3Dmol's setClickable resolves a click to an ATOM and has
        # no bond picking at all.
        self._editor.bond_selected.connect(self._atom_inspector_panel.select_bond)
        # Every control on the editor's own toolbar that this application
        # already provides is answered HERE -- the Ketcher host swallows
        # the click so the engine's version never appears. See
        # `tools/ketcher-host/src/main.jsx` for the list and for what is
        # deliberately left alone.
        self._editor.editor_action_requested.connect(self._on_editor_action)
        self._editor.geometry_requested.connect(self._on_geometry_requested)
        self._editor.electron_status.connect(self._on_electron_status)
        self._editor.atom_number_status.connect(self._on_atom_number_status)
        self._editor.edit_rejected.connect(self._on_edit_rejected)
        # The way back from the 3D viewer -- see `_adopt_conformer`.
        self._viewer3d.conformer_adopted.connect(self._adopt_conformer)
        # The way to ORCA from the conformers -- see `_on_orca_optimize_requested`.
        self._viewer3d.orca_optimize_requested.connect(self._on_orca_optimize_requested)
        # The same door for the other engines, from the viewer's engine menu; the menu asks the service what is set up each time it opens.
        self._viewer3d.optimize_requested.connect(self._on_optimize_requested)
        self._viewer3d.set_engine_choices(self._services.quantum_chemistry_service.optimization_choices)
        # What "also ORCA-optimize the lowest-energy conformer" would run with, asked when the Generate window opens.
        self._viewer3d.set_orca_offer_provider(self._orca_generation_offer)
        self._jobs_panel = JobsPanel(services.job_manager, self)
        self._structure_check_panel = StructureCheckPanel(
            services.structure_check_service,
            services.chemistry_engine,
            services.event_bus,
            self,
            on_apply_fix=self._apply_structure_fix,
            on_recheck=self._check_current_structure,
            settings=settings,
        )
        self._batch_panel = BatchPanel(
            services.batch_service,
            services.calculator_registry,
            services.table_export_service,
            services.event_bus,
            services.chemistry_engine,
            self,
            on_analyse=self._show_batch_analysis,
            on_screen=self._show_virtual_screening,
            # The SAME counter the Atom Inspector's report cache and
            # `StructureReport.structure_version` already use. Without it
            # every retained batch result is keyed at version 0 and an
            # edited molecule goes on serving the old structure's numbers,
            # which is exactly the failure `ResultCache` documents for a
            # uuid-only key.
            structure_check_service=services.structure_check_service,
            # So a batch selection is not reassembled from 91 check boxes
            # every launch. IDS are stored, never tree positions.
            settings=settings,
            # The same lookup the Results dock's project table gets, so a score is a column of this table too.
            score_definitions=self._score_definitions,
        )

        # Connected after the panels exist, since the handler reads them.
        self._undo_stack.indexChanged.connect(self._on_undo_index_changed)

        # The rail lives in a TOOLBAR, not a dock. A toolbar area is the
        # one place in a QMainWindow that is not part of the dock system,
        # so navigation cannot end up as one of the things it navigates --
        # and it saves and restores with the window state for free.
        self._panel_rail = PanelRail(self)
        self._panel_rail.panel_chosen.connect(self._on_panel_chosen)
        self._panel_rail.favourite_toggled.connect(self._on_favourite_toggled)
        self._panel_rail.panel_chosen_alongside.connect(self._on_panel_chosen_alongside)
        self._panel_rail.panel_lock_toggled.connect(self._on_panel_lock_toggled)
        self._panel_rail.list_visibility_changed.connect(self._on_rail_fold_changed)
        rail_bar = QToolBar("Panels", self)
        # The RAIL's own show/hide, which is not a panel's -- hiding it
        # removes the navigation rather than a panel, so it gets its own
        # contract rather than sharing `view.panel_visibility`.
        self._document(rail_bar.toggleViewAction(), "panel_rail_visibility", label="Panel rail (show or hide)")
        rail_bar.setObjectName("Panel_Rail")
        rail_bar.setMovable(False)
        rail_bar.setFloatable(False)
        rail_bar.addWidget(self._panel_rail)
        self.addToolBar(Qt.ToolBarArea.RightToolBarArea, rail_bar)

        self._pinned_categories = PinnedCategoryStore()
        self._pinned_toolbar = PinnedCategoryToolbar(
            self,
            self._pinned_categories,
            self._editor,
            services.chemistry_engine,
            on_status=self._on_pinned_template_status,
        )
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self._pinned_toolbar)
        self._center_tabs.currentChanged.connect(self._sync_pinned_toolbar)
        self._sync_pinned_toolbar()

        self._add_dock("Project Explorer", self._project_explorer, Qt.DockWidgetArea.LeftDockWidgetArea)
        self._properties_dock = self._add_dock(
            "Properties", self._property_panel, Qt.DockWidgetArea.RightDockWidgetArea
        )
        self._add_dock("Console", self._console_panel, Qt.DockWidgetArea.BottomDockWidgetArea)
        docking_dock = self._add_dock(
            "Docking", self._workflow_dock_content("docking"), Qt.DockWidgetArea.RightDockWidgetArea
        )
        quantum_chemistry_dock = self._add_dock(
            "Quantum Chemistry",
            self._wrap_scrollable(self._quantum_chemistry_panel),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )
        alignment_dock = self._add_dock(
            "3D Alignment",
            self._workflow_dock_content("alignment"),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )
        atom_inspector_dock = self._add_dock(
            "Atom Inspector",
            self._wrap_scrollable(self._atom_inspector_panel),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )
        interactions_dock = self._add_dock(
            "Interactions",
            self._wrap_scrollable(self._interactions_panel),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )
        jobs_dock = self._add_dock("Jobs", self._jobs_panel, Qt.DockWidgetArea.RightDockWidgetArea)
        batch_dock = self._add_dock(
            "Batch", self._wrap_scrollable(self._batch_panel), Qt.DockWidgetArea.RightDockWidgetArea
        )
        batch_dock.setWindowTitle("Project table")
        self._comparison_panel = ComparisonPanel(services.event_bus, self)
        self._comparison_panel.set_stored_reader(self._stored_reports_for_compare)
        self._comparison_panel.attach_settings(settings)
        self._compare_readers: CompareReaders | None = None
        self._pka_views: dict[str, weakref.ref] = {}
        self._comparison_panel.readers_requested.connect(self._open_compare_readers)
        self._comparison_panel.chosen_changed.connect(self._on_compare_chosen_changed)
        services.event_bus.subscribe(ResultRecorded, self._on_result_recorded_for_readers)
        services.event_bus.subscribe(MoleculeChanged, self._on_molecule_changed_for_pka)
        self._comparison_panel.fact_activated.connect(self._on_compare_fact_activated)
        self._comparison_panel.calculate_requested.connect(self._on_compare_calculate_requested)
        compare_dock = self._add_dock(
            "Compare",
            self._wrap_scrollable(self._comparison_panel),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )
        self._structure_check_dock = self._add_dock(
            "Structure Check",
            self._wrap_scrollable(self._structure_check_panel),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )

        # **THE READER, AS A PANEL.** Properties is where a calculation is
        # STARTED; this is where one is READ. It follows the selection, so
        # unlike the per-molecule window it is never closed -- which is the
        # whole reason the reading moved out of `MergedResultsDialog` into a
        # widget in the first place.
        #
        # **IN A `PopOutHost`, AND THAT IS LOAD-BEARING RATHER THAN A
        # FLOURISH.** One right-hand panel is visible at a time, so choosing
        # Results REPLACES Properties -- and reading results while starting
        # more calculations is the exact workflow the merged reader exists
        # for. `_show_only_right_dock` already records the answer in its own
        # docstring ("a dock the user has floated is left alone: they have
        # deliberately pulled it out to see it alongside something else");
        # the pop-out is that, with the position and filter travelling
        # because the widget MOVES rather than being copied.
        #
        # **`_wrap_scrollable`, FOR THE REASON THE ATOM INSPECTOR IS**, and
        # the first attempt without it is what measured the reason.
        # `FactView` scrolls its own FACTS, and its own control row --
        # search box, depth combo, format combo, Copy report -- is a
        # `QHBoxLayout`, whose minimum width is the SUM of its children:
        # 150 + 150 + 146 + the box, i.e. **482 px under `offscreen`**.
        # Unwrapped that reaches the window, which went to **1474 px**
        # against the 1366 this product supports, and four width guards
        # said so. The Atom Inspector holds the same `FactView` and sits at
        # 266 precisely because it is wrapped.
        self._results_view = ResultsView(
            display_order_of=services.calculator_registry.display_order
        )
        # The reader and the project table share this dock as two pages; the
        # switch between them only appears once a project run has made a table.
        # Bound methods for the lookups, never lambdas closing over `self`.
        self._results_workspace = ResultsWorkspace(
            self._results_view,
            services.calculator_registry,
            services.table_export_service,
            services.event_bus,
            services.chemistry_engine,
            project_of=self._project_for_results,
            structure_version_of=services.structure_check_service.current_version,
            on_analyse=self._show_batch_analysis,
            on_screen=self._show_virtual_screening,
            batch_service=services.batch_service,
            score_definitions=self._score_definitions,
        )
        self._batch_panel.set_fill_runner(self._property_panel.run_selected_on_project)
        self._property_panel.project_run_started.connect(self._on_project_run_started)
        self._results_workspace.project_table_requested.connect(self.reveal_project_table)
        self._results_host = PopOutHost(
            self._results_workspace,
            title="Results",
            settings_id="results",
            settings=settings,
            button_in_header=False,
        )
        results_dock = self._add_dock(
            "Results",
            self._wrap_scrollable(self._results_host),
            Qt.DockWidgetArea.RightDockWidgetArea,
        )
        self._results_dock = results_dock
        # **THE POP-OUT BUTTON LIVES IN THE DOCK'S TITLE BAR**, beside float
        # and close, rather than on a row of its own inside the host. That row
        # held nothing else and cost 26 px -- measured at 190 px docked across
        # the top, where the reader needed 234 and was given about 162. The
        # title bar is outside the content, so the button still does not move
        # into the window it opens.
        title_bar = results_dock.titleBarWidget()
        if not isinstance(title_bar, DockTitleBar):
            raise RuntimeError("The Results dock has no title bar to hold its pop-out button")
        title_bar.add_control(self._results_host.pop_out_button())
        self._register_panel_buttons()
        # The panel owns the results and the reading position; the reader
        # renders them. Attached rather than constructed there, because the
        # dock belongs to the window and the panel must work without one --
        # and the panel is handed a way to REVEAL the reader rather than a
        # reference to the dock, because where the reader lives is this
        # window's business and not the panel's.
        self._property_panel.attach_reader(
            self._results_view, reveal=self.reveal_results
        )
        self._results_view.compare_requested.connect(self._on_compare_requested)
        self._results_view.delete_requested.connect(self._on_history_delete_requested)
        if services.result_store_service is not None:
            self._property_panel.attach_history_sources(self._history_reader_entries)

        # THE RIGHT-HAND PANELS ARE NO LONGER TABIFIED, and the tab bar is
        # gone with them.
        #
        # They were tabified because six-plus docks sharing one column left
        # each a sliver too short to render its own controls. Tabbing fixed
        # that and created a worse problem: Qt gives a tabified group ONE
        # `QTabBar`, and by the time there were twelve panels that bar
        # **needed 1992 px and had about 920**, so every label elided to
        # two or three characters -- "Qu...", "J...", "B...". Widening the
        # dock cannot fix it; a bar wide enough for twelve labels is wider
        # than the window.
        #
        # Hiding Qt's bar was tried and does not stick: `setVisible(False)`
        # on the live one reads back True after the next relayout, because
        # the dock area re-shows it. Removing the cause beats fighting it,
        # and showing ONE panel at a time also answers the original
        # complaint -- the visible panel gets the whole column, which is
        # exactly what tabifying was working around.
        self._right_docks: list[QDockWidget] = [
            self._properties_dock,
            results_dock,
            atom_inspector_dock,
            interactions_dock,
            self._structure_check_dock,
            quantum_chemistry_dock,
            docking_dock,
            alignment_dock,
            jobs_dock,
            batch_dock,
            compare_dock,
        ]
        # Each built-in panel's group and place come from ONE table
        # (`panel_rail.BUILTIN_PANELS`). A dock missing from it is a
        # development error -- it is filed under the default group so it is
        # still reachable, and said so loudly; `tests/test_panel_rail.py`
        # fails the build before it can ship.
        for dock in self._right_docks:
            panel_id = dock.objectName()
            group = builtin_group_of(panel_id)
            if group is None:
                logger.warning("panel %r is not in BUILTIN_PANELS; filed under %r", panel_id, DEFAULT_GROUP)
                group = DEFAULT_GROUP
            self._panel_rail.register(panel_id, dock.windowTitle(), group, builtin_order_of(panel_id))
        # NESTED AND TABBED DROPS, so a panel can be dropped BESIDE or UNDER
        # another in the same column, or onto it as a tab. Without
        # `AllowNestedDocks` a column is one stack and "Properties with Results
        # below it" is not a place a drop can land -- which is most of why
        # docking felt loose. Tabs here are the user's choice for one pair,
        # not the twelve-tab bar the rail replaced.
        self.setDockOptions(
            QMainWindow.DockOption.AnimatedDocks
            | QMainWindow.DockOption.AllowNestedDocks
            | QMainWindow.DockOption.AllowTabbedDocks
        )
        self._show_only_right_dock(self._properties_dock)

        # A structure-check light in the corner, following the reference editor's. The
        # panel is only useful to someone who opens it; this is how you
        # find out there is something to open it for.
        self._checker_indicator = CheckerStatusIndicator(self)
        self._checker_indicator.clicked.connect(self._show_structure_check_panel)
        self.statusBar().addPermanentWidget(self._checker_indicator)
        services.event_bus.subscribe(StructureChecked, self._on_structure_checked)

        # Focus the report search from anywhere. A power user should not
        # have to find the box with the mouse first.
        search_facts = self._document(QAction("Search facts", self), "search_facts")
        search_facts.setShortcut("Ctrl+Shift+F")
        search_facts.triggered.connect(self._focus_fact_search)
        self.addAction(search_facts)

        palette = self._document(QAction("Command Palette", self), "command_palette")
        palette.setShortcut("Ctrl+Shift+P")
        palette.triggered.connect(self._show_command_palette)
        self.addAction(palette)

        self._build_menus()
        # Every menu action exists with the shortcut the code gave it: capture those as the
        # defaults, then put the person's own choices in force.
        self._shortcuts.apply()
        if not self._restore_window_state():
            self._set_initial_right_dock_width()
        self._restore_pinned_panels()
        self._restore_rail_fold()
        self._sync_rail_to_the_restored_panel()

        services.event_bus.subscribe(MoleculeSelected, self._on_molecule_selected)
        services.event_bus.subscribe(QuantumChemistryJobStateChanged, self._on_quantum_job_state)
        services.event_bus.subscribe(MoleculeChanged, self._on_molecule_changed)
        services.event_bus.subscribe(RecalculationDue, self._on_recalculation_due)
        self._recalc_hint_shown = False
        #: True between a canvas edit's `MoleculeChanged` and the undo-stack index change
        #: its push causes. See `_on_undo_index_changed`.
        self._canvas_edit_pending = False
        if services.recalc_scheduler is not None:
            services.recalc_scheduler.pending_changed.connect(self._on_recalc_pending_changed)
        services.event_bus.subscribe(ConformersReady, self._on_conformers_ready)
        services.event_bus.subscribe(ConformersChanged, self._on_conformers_changed)
        services.event_bus.subscribe(DockingResultReady, self._on_docking_result_ready)
        services.event_bus.subscribe(QuantumChemistryResultReady, self._on_quantum_chemistry_result_ready)
        # The pairing window evaluates over stored runs, so it follows everything that changes what they
        # describe: a run finishing, a structure edited, a geometry added.
        services.event_bus.subscribe(QuantumChemistryRunCompleted, self._refresh_lewis_pairing)
        services.event_bus.subscribe(QuantumChemistryRunDeleted, self._refresh_lewis_pairing)
        # A definition is never also a result, so nothing else would tell the session it has something unsaved.
        services.event_bus.subscribe(ScoreDefinitionsChanged, self._on_score_definitions_changed)
        # A synthesis plan that found routes (or none) is kept in the project file, and a search can take minutes: finishing one is an unsaved change.
        services.event_bus.subscribe(SynthesisRouteReady, self._on_synthesis_route_ready)
        for event_type in (MoleculeSelected, MoleculeChanged, ResultRecorded):
            services.event_bus.subscribe(event_type, self._refresh_scores_preview)
        services.event_bus.subscribe(MoleculeChanged, self._refresh_lewis_pairing)
        services.event_bus.subscribe(MoleculeChanged, self._refresh_salt_composition)
        services.event_bus.subscribe(ConformersChanged, self._refresh_lewis_pairing)
        services.event_bus.subscribe(PluginLoaded, self._on_plugins_state_changed)
        services.event_bus.subscribe(PluginUnloaded, self._on_plugins_state_changed)

        self._new_project()
        self._arranging = False

        # Constructed last: PluginManager depends only on the UIRegistry
        # protocol (add_panel/remove_panel/add_menu_action/remove_menu_actions
        # below), not on MainWindow itself — see plugins/ui_registry.py.
        # The calculator bridge a plugin (the AI assistant) reaches through `context.calculations`.
        # Held here: the bus keeps only weak references to its handlers.
        self._calculation_host = CalculationHost(services, session)
        # What a person's Approve on the assistant's card for an ORCA job starts: the Quantum Chemistry panel, by the Run button's own rules.
        self._calculation_host.set_quantum_starter(self._quantum_chemistry_panel)
        # The same for the synthesis planner (`context.synthesis`): the selected molecule, the planning service and the planner's setting.
        self._synthesis_host = SynthesisHost(services, session, settings)
        self._plugin_manager = PluginManager(services, self, settings, self._calculation_host, self._synthesis_host)
        self._plugin_manager.load_all()
        self._refresh_installed_plugins_menu()

    def _add_dock(self, title: str, widget: QWidget, area: Qt.DockWidgetArea) -> QDockWidget:
        dock = QDockWidget(title, self)
        dock.setObjectName(title.replace(" ", "_"))
        dock.setWidget(widget)
        self.addDockWidget(area, dock)
        # Where it STARTS, for Reset Panel Layout -- recorded rather than
        # re-derived, so a reset cannot disagree with construction.
        self._default_dock_areas[dock.objectName()] = area
        # A drop by the user. Bound methods, never lambdas: PySide6 holds a
        # plain callable strongly and this window has paid for that.
        dock.dockLocationChanged.connect(self._on_dock_moved)
        dock.topLevelChanged.connect(self._on_dock_moved)

        # A "?" in the title bar, for the panels that have a help topic.
        # F1 already does this, but a keyboard shortcut is only useful to
        # someone who knows it exists -- which is the same discoverability
        # problem that made Copy SMILES look missing when it was there all
        # along, just on a context menu.
        #
        # Only for docks WITH a topic: a "?" that opened the wrong section
        # would be worse than none, and Console and Jobs have nothing
        # written about them. EVERY dock gets the title bar, though, because
        # the layout menu is for all of them; a dock with no topic just has
        # no "?".
        topic = help_topic_of_dock(dock.objectName())
        # The topic travels on the title bar and comes back through the
        # signal. A `lambda topic=topic: self._show_help(topic)` here
        # leaked this window permanently -- PySide6 holds a connected
        # plain callable strongly, so the closure's captured `self`
        # survives refcounting AND the cyclic collector. The layout menu
        # follows the same rule: one bound method for the whole menu, the
        # action carrying which dock and what to do.
        title_bar = DockTitleBar(dock, show_help=topic is not None, help_topic=topic or "")
        if topic is not None:
            title_bar.help_requested.connect(self._show_help)
        title_bar.layout_menu_requested.connect(self._on_dock_layout_menu_requested)
        title_bar.layout_menu().triggered.connect(self._on_dock_menu_triggered)
        dock.setTitleBarWidget(title_bar)
        # A dock shown, hidden or moved by anything else (the View menu, a drag, a plugin) ends an expansion, so a
        # saved snapshot never describes a layout that has since changed under it.
        dock.visibilityChanged.connect(self._on_layout_changed_while_expanded)
        dock.dockLocationChanged.connect(self._on_layout_changed_while_expanded)
        dock.topLevelChanged.connect(self._on_layout_changed_while_expanded)
        return dock

    # --- the layout menu on every panel's title bar ---------------------------

    def _register_panel_buttons(self) -> None:
        """Each panel's own buttons, in its dock's title bar (see `ui/widgets/dock_panel_actions.py`).

        Done here, once every dock exists, because the dock's widget is usually a scroll area around the panel and
        the panel cannot reach its own title bar. Each button starts in the panel's CURRENT state and is then kept
        current by a signal; every slot is a bound method of a QObject, never a lambda over this window.
        """
        workspace = self._results_workspace
        results_bar = self._results_dock.titleBarWidget()
        report = results_bar.add_menu_button(
            replace(REPORT_MENU, enabled=workspace.report_actions_available()),
            {"copy": workspace.copy_report, "export": workspace.export_report},
        )
        workspace.report_actions_available_changed.connect(report.set_enabled)

        check_bar = self._structure_check_dock.titleBarWidget()
        check_bar.add_button(RECHECK_BUTTON, self._structure_check_panel.recheck)

        jobs_bar = self._dock_named("Jobs").titleBarWidget()
        self._cancel_all_handle = jobs_bar.add_button(
            replace(CANCEL_ALL_BUTTON, enabled=self._jobs_panel.cancellable_count() > 0),
            self._jobs_panel.cancel_all_jobs,
        )
        self._jobs_panel.cancellable_count_changed.connect(self._on_cancellable_jobs_changed)
        self._jobs_panel.status_message.connect(self._on_jobs_status_message)

    def _on_cancellable_jobs_changed(self, count: int) -> None:
        self._cancel_all_handle.set_enabled(count > 0)

    def _on_jobs_status_message(self, message: str) -> None:
        self.statusBar().showMessage(message, 12000)

    def _dock_named(self, name: str) -> QDockWidget | None:
        for dock in self.findChildren(QDockWidget):
            if dock.parent() is self and dock.objectName() == name:
                return dock
        return None

    def _dock_menu_state(self, dock: QDockWidget) -> DockMenuState:
        """What the layout menu needs to know about `dock`, read at the moment the menu opens."""
        name = dock.objectName()
        allowed = tuple(side for side, area in SIDE_AREAS.items() if dock.allowedAreas() & area)
        features = dock.features()
        floating = dock.isFloating()
        side = "none" if floating else side_of(self.dockWidgetArea(dock))
        default_side = side_of(self._default_dock_areas.get(name, Qt.DockWidgetArea.RightDockWidgetArea))
        placed = name in self._user_placed_docks
        companions = [
            other for other in self.findChildren(QDockWidget)
            if other is not dock and other.parent() is self
            and not other.isHidden() and not other.isFloating()
            and self.dockWidgetArea(other) == self.dockWidgetArea(dock)
        ] if not floating else []
        in_rail = name in self._panel_rail.panel_ids()
        targets = tuple(
            (panel_id, self._panel_rail.title_of(panel_id))
            for panel_id in self._panel_rail.panel_ids()
            if panel_id != name and self._dock_by_panel_id(panel_id) is not None
        )
        needs_nothing = (not floating) and side == default_side and not placed and not companions
        expand, expand_enabled, expand_reason = "", True, ""
        if self._expand_state is not None and self._expand_state.dock == name:
            expand = "restore"
        elif not floating and side != "none":
            expand = "expand"
            expand_enabled, expand_reason = dock_expansion.can_expand(self, dock)
        return DockMenuState(
            expand=expand,
            expand_enabled=expand_enabled,
            expand_reason=expand_reason,
            dock=name,
            floating=floating,
            side=side,
            movable=bool(features & QDockWidget.DockWidgetFeature.DockWidgetMovable),
            floatable=bool(features & QDockWidget.DockWidgetFeature.DockWidgetFloatable),
            allowed=allowed,
            targets=targets,
            locked=(placed if in_rail else None),
            default_side=default_side,
            default_side_legal=default_side in allowed,
            return_enabled=not needs_nothing,
            return_reason="It is already on its starting side, alone and unlocked." if needs_nothing else "",
        )

    def _on_dock_layout_menu_requested(self, dock: QDockWidget, menu) -> None:
        populate_layout_menu(menu, self._dock_menu_state(dock))

    def _on_dock_menu_triggered(self, action) -> None:
        """Every entry of every panel's layout menu comes here; the action says which dock and what to do."""
        data = action.data()
        if not (isinstance(data, tuple) and len(data) == 3):
            return
        kind, name, argument = data
        dock = self._dock_named(name)
        if dock is None:
            return
        if kind == "move":
            self.move_dock_to(dock, SIDE_AREAS[argument])
        elif kind == "float":
            self._resolve_expansion()
            dock.setFloating(True)
        elif kind == "dock_back":
            self._resolve_expansion()
            dock.setFloating(False)
        elif kind == "expand":
            self.expand_dock(dock)
        elif kind == "restore":
            self._resolve_expansion()
        elif kind == "alongside":
            self._on_panel_chosen_alongside(argument)
        elif kind == "lock":
            self._on_panel_lock_toggled(name)
        elif kind == "return":
            self.return_dock_to_default_side(dock)

    def _redock(self, dock: QDockWidget, area: Qt.DockWidgetArea) -> None:
        """Put `dock` in `area`, keeping it shown or hidden exactly as it was.

        `removeDockWidget` HIDES the dock (Qt documents it), so a visible one has to be shown again on purpose,
        and a floating one -- which `addDockWidget` docks -- counts as visible. Runs outside `_arranging`, so the
        window sees it as the user's own move, and queues the classification itself rather than counting on the
        signals `addDockWidget` happens to emit.
        """
        self._resolve_expansion()
        shown = not dock.isHidden()
        if dock.isFloating():
            dock.setFloating(False)
        self.removeDockWidget(dock)
        self.addDockWidget(area, dock)
        dock.setVisible(shown)
        self._docks_to_classify.add(dock)
        self._classify_timer.start()

    def move_dock_to(self, dock: QDockWidget, area: Qt.DockWidgetArea) -> None:
        """Layout menu > Move to: dock `dock` on the side `area`, if it may go there."""
        if not (dock.features() & QDockWidget.DockWidgetFeature.DockWidgetMovable):
            return
        if not (dock.allowedAreas() & area):
            return
        self._redock(dock, area)

    def return_dock_to_default_side(self, dock: QDockWidget) -> None:
        """Layout menu > Return to default side: re-dock on the side it started on, and nothing more.

        `_default_dock_areas` records a side only -- not a split, a size or the panels beside it -- so this does
        not claim to restore the original arrangement. The panel's placed flag is cleared and the classifier
        decides it again, exactly as for a drag: alone on its side it is rail-managed once more, beside another
        visible panel it is placed. No other panel's flag is touched.
        """
        name = dock.objectName()
        area = self._default_dock_areas.get(name)
        if area is None or not (dock.allowedAreas() & area):
            return
        self._docks_to_classify.discard(dock)
        self._user_placed_docks.discard(name)
        self._redock(dock, area)
        self._sync_rail_locks()

    # --- Expand panel / Restore size (the mechanics are in `app/dock_expansion.py`) ---------

    def expand_dock(self, dock: QDockWidget) -> None:
        """Layout menu > Expand panel. One expansion at a time: a second restores the first before it begins."""
        self._resolve_expansion()
        self._expand_busy = True
        try:
            state = dock_expansion.expand(self, dock)
        finally:
            self._expand_busy = False
        if state is None:
            self.statusBar().showMessage(
                "Nothing to expand into: the editor and the other panels are already at their smallest at this "
                "window size.",
                8000,
            )
            return
        self._expand_state = state

    def _resolve_expansion(self) -> None:
        """End any expansion, putting every dock back first. Safe to call at any time; a no-op with none."""
        state = self._expand_state
        if state is None:
            return
        self._expand_state = None
        self._expand_timer.stop()
        self._expand_busy = True
        try:
            dock_expansion.restore(self, state)
        finally:
            self._expand_busy = False

    def _reapply_expansion(self) -> None:
        """After the window changed size Qt has let the panel shrink back; expand it again, so the menu, the
        state and what is on screen keep agreeing."""
        state = self._expand_state
        if state is None:
            return
        self._expand_busy = True
        try:
            still = dock_expansion.reapply(self, state)
        finally:
            self._expand_busy = False
        if not still:
            self._expand_state = None

    def _on_layout_changed_while_expanded(self, *_args) -> None:
        """Any dock shown, hidden, floated or moved by something other than the expansion ends it."""
        if self._expand_state is None or self._expand_busy or self._arranging or self.isMinimized():
            return
        self._resolve_expansion()

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().resizeEvent(event)
        if self._expand_state is not None and not self._expand_busy:
            self._expand_timer.start()

    # --- which right-hand panel is in front ----------------------------------

    def _ensure_in_layout(self, dock: QDockWidget) -> None:
        """Put a docked panel that has no place in the layout back in its starting area.

        **A PLUGIN PANEL CAN COME OUT OF THE FIRST `show()` WITH NO PLACE IN THE LAYOUT.** Plugin panels are
        added at the end of construction, after `restoreState`, and hidden at once. Measured on the Windows
        platform with a real saved layout (which lists no plugin panel): `dockWidgetArea` said Right when the
        panel was added and when it was hidden, and `NoDockWidgetArea` once the window had been shown and the
        first events had run. Revealing it then showed it as a bare child at the window's top-left corner
        (256 x 240, over the Project Explorer and the menu bar) instead of in the right-hand column, and left
        Properties on screen beside it, because `_show_only_right_dock` hides only docks in the chosen
        dock's area. A window with no saved layout, or the offscreen platform the suite runs on, does not do
        this, which is why only driving the real window found it. Putting the dock back BEFORE the window has
        settled does not hold (a repair queued from `showEvent` was undone by the first layout pass), so this
        runs when a panel is about to be shown rather than when the window is.

        Floating panels are left alone: they were never in the layout. Hidden stays hidden: re-adding a dock is
        not a request to show it, and the caller decides that.
        """
        if dock.isFloating() or self.dockWidgetArea(dock) != Qt.DockWidgetArea.NoDockWidgetArea:
            return
        was_hidden = dock.isHidden()
        previous, self._arranging = self._arranging, True  # the window's own move, not a drop by the user
        try:
            self.addDockWidget(
                self._default_dock_areas.get(dock.objectName(), Qt.DockWidgetArea.RightDockWidgetArea), dock
            )
        finally:
            self._arranging = previous
        if was_hidden:
            dock.setVisible(False)

    def _show_only_right_dock(self, chosen: QDockWidget, alongside: bool = False) -> None:
        """Exactly one right-hand panel visible, and it is `chosen`.

        This replaces `raise_()` on a tabified group. Hiding the rest is
        what gives the visible one the whole column -- the thing tabifying
        was for -- and is why no tab bar exists to elide anything.

        A dock the user has floated is left alone: they have deliberately
        pulled it out to see it alongside something else, and yanking it
        back would undo that.

        **AND SO IS ONE THEY HAVE PUT SOMEWHERE -- THE SAME RULE, WHICH
        ONLY COVERED FLOATING.** Reported: Results dragged to the top of the
        window vanished the moment Properties was picked, because this hid
        every non-floating dock in `_right_docks` wherever it now lived.
        Measured with `dock_report` before the fix: Results at the top,
        choose Properties, Results hidden. So a dock is hidden only if it is
        still where the rail manages panels -- the chosen dock's area -- and
        the user has not placed it (`_on_dock_moved`).

        **WITH "CHOOSING A PANEL HIDES THE OTHERS" OFF, NOTHING IS HIDDEN**
        (`RAIL_HIDES_PANELS`): the chosen panel is shown beside whatever is
        already open, and a panel leaves the screen only through the close
        button on its own title bar. The window's OWN arranging still shows
        exactly one -- construction and Reset Panel Layout run under
        `_arranging` -- or the setting would open eleven panels at launch.
        """
        self._ensure_in_layout(chosen)
        if not self._arranging and (alongside or not self._settings.preference(RAIL_HIDES_PANELS)):
            chosen.setVisible(True)
            if not chosen.isFloating():
                chosen.raise_()
            self._sync_docking_box_overlay()
            return
        placed = self._user_placed_docks
        chosen_area = self.dockWidgetArea(chosen)
        for dock in self._right_docks:
            if dock is chosen:
                dock.setVisible(True)
                continue
            if dock.isFloating() or dock.objectName() in placed:
                continue
            if chosen.objectName() in placed or chosen.isFloating():
                # Choosing a placed panel shows it where the user put it and
                # takes nothing else off screen.
                continue
            if self.dockWidgetArea(dock) != chosen_area:
                continue
            dock.setVisible(False)
        if not chosen.isFloating():
            chosen.raise_()
        self._sync_docking_box_overlay()

    def _on_dock_moved(self, *_args) -> None:
        """Record that the user put a dock somewhere, once Qt has settled.

        **WHAT "USER-PLACED" MEANS, EXACTLY.** A dock the user dropped into a
        different area from the one it started in, or into a split or tab
        group beside another visible docked panel. It stays placed -- the
        rail will not hide it -- until it is dropped back on its own into
        its starting area, or View > Reset Panel Layout runs. It is
        saved with the window layout, so the rail behaves the same after a
        restart as before one.

        The window's OWN arranging (construction, restoring a saved layout,
        a reset) moves docks too and fires the same signals, so those run
        under `_arranging` and are ignored here.

        Deferred a turn, because `dockLocationChanged` fires before the dock
        area has laid out and "is it alone" cannot be answered yet.
        """
        if self._arranging:
            return
        dock = self.sender()
        if isinstance(dock, QDockWidget):
            self._docks_to_classify.add(dock)
            self._classify_timer.start()

    def _classify_moved_docks(self) -> None:
        for dock in list(self._docks_to_classify):
            if dock.isFloating():
                continue  # already exempt; placement is decided when it lands
            name = dock.objectName()
            area = self.dockWidgetArea(dock)
            started = self._default_dock_areas.get(name, Qt.DockWidgetArea.RightDockWidgetArea)
            companions = [
                other for other in self.findChildren(QDockWidget)
                if other is not dock and other.parent() is self
                and not other.isHidden() and not other.isFloating()
                and self.dockWidgetArea(other) == area
            ]
            if area != started or companions:
                self._user_placed_docks.add(name)
            else:
                self._user_placed_docks.discard(name)
        self._docks_to_classify.clear()
        self._sync_rail_locks()

    def reset_panel_layout(self) -> None:
        """View > Reset Panel Layout: every dock back where it starts.

        An application-level reset rather than deleting a settings key and
        hoping Qt sorts it out: every floating dock is docked, every dock is
        removed and re-added to its starting area (which is also what
        undoes a tab group or a split), the placed set is emptied, and the
        rail is put back on Properties -- the same arrangement construction
        produces.
        """
        # A classification queued by an earlier move would otherwise fire AFTER this reset and mark a dock
        # that was just put back as placed again; drop it first, so nothing older can undo the reset.
        self._classify_timer.stop()
        self._docks_to_classify.clear()
        # An expansion is dropped, not restored: the reset rebuilds the whole layout and restoring first would only
        # resize docks that are about to be taken out and put back.
        self._expand_timer.stop()
        self._expand_state = None
        self._arranging = True
        try:
            for dock in self.findChildren(QDockWidget):
                if dock.parent() is not self:
                    continue
                area = self._default_dock_areas.get(dock.objectName())
                if area is None:
                    continue
                dock.setFloating(False)
                self.removeDockWidget(dock)
                self.addDockWidget(area, dock)
                dock.show()
            self._user_placed_docks.clear()
            self._sync_rail_locks()
            self._show_only_right_dock(self._properties_dock)
            self._set_initial_right_dock_width()
        finally:
            self._arranging = False
        self._panel_rail.select_panel(self._properties_dock.objectName())

    def dock_layout_report(self) -> dict:
        """Where every dock is, and which visible docked ones overlap.

        Plain data for the drive harness and for tests: `isHidden()` rather
        than `isVisible()` for the reason recorded throughout this file, and
        rectangles in WINDOW coordinates so two docks can be compared.
        """
        area_names = {
            Qt.DockWidgetArea.LeftDockWidgetArea: "left",
            Qt.DockWidgetArea.RightDockWidgetArea: "right",
            Qt.DockWidgetArea.TopDockWidgetArea: "top",
            Qt.DockWidgetArea.BottomDockWidgetArea: "bottom",
        }
        docks = []
        for dock in self.findChildren(QDockWidget):
            if dock.parent() is not self:
                continue
            top_left = dock.mapTo(self, QPoint(0, 0)) if not dock.isFloating() else dock.pos()
            docks.append({
                "id": dock.objectName(),
                "area": area_names.get(self.dockWidgetArea(dock), "none"),
                "floating": dock.isFloating(),
                "hidden": dock.isHidden(),
                "tabified_with": sorted(d.objectName() for d in self.tabifiedDockWidgets(dock)),
                "user_placed": dock.objectName() in getattr(self, "_user_placed_docks", set()),
                "rect": [top_left.x(), top_left.y(), dock.width(), dock.height()],
            })
        shown = [d for d in docks if not d["hidden"] and not d["floating"]]
        overlaps = []
        for index, first in enumerate(shown):
            for second in shown[index + 1:]:
                if first["tabified_with"] and second["id"] in first["tabified_with"]:
                    continue  # a tab group shares one rectangle by design
                ax, ay, aw, ah = first["rect"]
                bx, by, bw, bh = second["rect"]
                width = min(ax + aw, bx + bw) - max(ax, bx)
                height = min(ay + ah, by + bh) - max(ay, by)
                if width > 0 and height > 0:
                    overlaps.append([first["id"], second["id"], width, height])
        return {
            "docks": docks,
            "overlaps": overlaps,
            "window_minimum": [self.minimumSizeHint().width(), self.minimumSizeHint().height()],
            "expanded": self._expand_state.dock if self._expand_state is not None else None,
        }

    def _active_docking_panel(self):
        """The Docking panel, if its search box belongs on the structure right now.

        There is ONE panel, so there is one box. It is drawn while the panel is on screen where
        it lives: its own dock showing, or -- if it has moved into Properties -- Properties
        showing with its section open (and not hidden by Find). Otherwise no box.
        """
        panel = getattr(self, "_docking_panel", None)
        if panel is None or panel.selected_receptor_uuid() is None:
            return None
        if self._property_panel.workflow_home("docking") == HOME_PROPERTIES:
            section = self._property_panel.workflow_section("docking")
            properties_dock = self._dock_by_panel_id("Properties")
            shown = (
                section is not None
                and not section.isHidden()
                and section.is_expanded()
                and properties_dock is not None
                and not properties_dock.isHidden()
            )
            return panel if shown else None
        dock = self._dock_by_panel_id("Docking")
        return panel if dock is not None and not dock.isHidden() else None

    def _sync_docking_box_overlay(self, *_args) -> None:
        """Draw the docking search box while, and only while, Docking shows.

        THE ONE AUTHORITY. Every route that can change the answer calls this
        and none re-implements the decision -- otherwise `isHidden()` checks
        end up spread across several window paths that can disagree, which is
        the divergence class this codebase keeps paying for.

        Visible only with the Docking panel because the box is a
        docking-workflow object: interaction analysis and structure checking
        put the same receptor on screen, and a search region painted over it
        there is clutter describing a job the user is not doing. That needs
        no setting and no menu item.

        **`isHidden()`, never `isVisible()`.** The latter is False for every
        child of a window that has not been shown, so a check written with it
        would draw nothing under a test harness while looking correct in the
        running app -- already on record here twice.
        """
        if self._dock_by_panel_id("Docking") is None or getattr(self, "_docking_panel", None) is None:
            return
        panel = self._active_docking_panel()
        if panel is None:
            self._macromolecule_viewer.clear_search_box()
            return
        box = panel.displayed_box()
        self._macromolecule_viewer.show_search_box(box.center, box.size)

    def _dock_by_panel_id(self, panel_id: str) -> QDockWidget | None:
        for dock in self._right_docks:
            if dock.objectName() == panel_id:
                return dock
        return self._plugin_panels.get(panel_id)

    def _on_panel_chosen(self, panel_id: str) -> None:
        self._resolve_expansion()
        if self._reveal_if_in_properties(panel_id):
            return
        dock = self._dock_by_panel_id(panel_id)
        if dock is None:
            return
        self._show_only_right_dock(dock)
        dock.setFocus()
        # Keep the rail agreeing with the screen. Reached from a rail
        # click this is a no-op; reached from anywhere ELSE -- "Compare
        # with...", a plugin revealing its panel, the command palette --
        # it is what stops the rail highlighting one group while a panel
        # from another is on screen. `select_panel` does not re-emit, so
        # this cannot loop.
        self._panel_rail.select_panel(panel_id)

    def _persist_user_placed(self) -> None:
        self._settings.set(_USER_PLACED_KEY, ",".join(sorted(self._user_placed_docks)))
        self._sync_rail_locks()

    def _booked_tab_anchor(self, area) -> QDockWidget | None:
        """A visible user-placed dock that already shares a tab bar in `area`.

        A split is not a tab group. A floating panel is not one. Two visible
        panels that merely happen to sit on the right are not one either.
        """
        if area == Qt.DockWidgetArea.NoDockWidgetArea:
            return None
        for dock in self.findChildren(QDockWidget):
            if dock.parent() is not self or dock.isFloating() or dock.isHidden():
                continue
            if self.dockWidgetArea(dock) != area:
                continue
            if dock.objectName() not in self._user_placed_docks:
                continue
            others = [
                other
                for other in self.tabifiedDockWidgets(dock)
                if other.parent() is self and not other.isHidden() and not other.isFloating()
            ]
            if others:
                return dock
        return None

    def _on_panel_chosen_alongside(self, panel_id: str) -> None:
        """Shift+click or Open beside: show the panel and hide nothing.

        If a visible user-placed tab group already exists in that area, the
        panel joins that group. Otherwise it is the old split: shown beside
        whatever is open, with no new tab bar. Tabify marks the panel placed
        immediately; a later drag-classifier is not required.
        """
        self._resolve_expansion()
        if self._reveal_if_in_properties(panel_id):
            return
        dock = self._dock_by_panel_id(panel_id)
        if dock is None:
            return
        self._ensure_in_layout(dock)
        if not dock.isFloating():
            area = self.dockWidgetArea(dock)
            if area == Qt.DockWidgetArea.NoDockWidgetArea:
                area = Qt.DockWidgetArea.RightDockWidgetArea
            anchor = self._booked_tab_anchor(area)
            if anchor is not None and anchor is not dock:
                already = dock in self.tabifiedDockWidgets(anchor) or anchor in self.tabifiedDockWidgets(dock)
                if not already:
                    self.tabifyDockWidget(anchor, dock)
                self._user_placed_docks.add(dock.objectName())
                self._persist_user_placed()
        self._show_only_right_dock(dock, alongside=True)
        dock.setFocus()
        self._panel_rail.select_panel(panel_id)

    def _untabify_to_rail_column(self, dock: QDockWidget) -> None:
        """Take `dock` out of a user-created tab group and put it on its default side.

        Qt has no `untabifyDockWidget`. `removeDockWidget` hides; this puts the
        panel back and leaves the remaining tab members grouped. Floating docks
        and ordinary splits are left where they are.
        """
        if dock.isFloating():
            return
        others = [
            other
            for other in self.tabifiedDockWidgets(dock)
            if other.parent() is self
        ]
        if not others:
            return
        name = dock.objectName()
        default = self._default_dock_areas.get(name, Qt.DockWidgetArea.RightDockWidgetArea)
        previous, self._arranging = self._arranging, True
        try:
            self.removeDockWidget(dock)
            self.addDockWidget(default, dock)
            dock.show()
        finally:
            self._arranging = previous

    def _on_panel_lock_toggled(self, panel_id: str) -> None:
        """Lock a panel so a rail click leaves it on screen, or release it.

        "Locked" IS the window's existing notion of a placed panel (`_user_placed_docks`).
        Unlock of a tabbed panel also leaves the tab group and returns it to the
        rail-managed column. A floating panel is not pulled back. A split or a
        panel on another side keeps its geometry. Locking a hidden panel shows
        it first, because the action's name says it will be open.
        """
        dock = self._dock_by_panel_id(panel_id)
        if panel_id in self._user_placed_docks:
            if dock is not None:
                self._untabify_to_rail_column(dock)
            self._user_placed_docks.discard(panel_id)
        else:
            if dock is not None and dock.isHidden() and not dock.isFloating():
                self._ensure_in_layout(dock)
                dock.setVisible(True)
                dock.raise_()
            self._user_placed_docks.add(panel_id)
        self._persist_user_placed()

    def _sync_rail_locks(self) -> None:
        """Tell the rail which panels are locked, so its list shows a lock on each."""
        self._panel_rail.set_locked_panels(self._user_placed_docks)

    def _on_favourite_toggled(self, _panel_id: str = "", _pinned: bool = False) -> None:
        self._settings.set("ui/pinned_panels", ",".join(self._panel_rail.favourites()))

    def _restore_pinned_panels(self) -> None:
        stored = self._settings.get("ui/pinned_panels", "")
        if stored:
            self._panel_rail.set_favourites([p for p in str(stored).split(",") if p])

    def _on_rail_fold_changed(self, visible: bool) -> None:
        self._settings.set(_RAIL_COLLAPSED_KEY, not visible)

    def _sync_rail_to_the_restored_panel(self) -> None:
        """Make the rail agree with whichever panel `restoreState` showed.

        `restoreState` puts the saved dock back on screen and tells the
        rail nothing, so a window restored with the Compare panel visible
        came up highlighting Analysis -- navigation describing one thing
        while the screen shows another, which is the disagreement
        `select_panel` was added to prevent. Every OTHER route into a
        panel calls it; this one was missed because no test built a second
        window from a saved state and then asked the rail what it thought.

        `select_panel`, not `_on_panel_chosen`: the dock is already
        visible and correct, and only the navigation needs to catch up.
        """
        for dock in self._right_docks:
            if not dock.isHidden():
                self._panel_rail.select_panel(dock.objectName())
                return

    def _restore_rail_fold(self) -> None:
        """Put the rail back the way it was left.

        Folding it hands 230 px of a 270 px rail back to the panels, which
        is 12% of a 1920 screen and 17% of a 1366 laptop -- worth enough
        that having to redo it on every launch is the difference between a
        feature somebody uses and one they try once.

        AFTER `_restore_window_state`, deliberately. This runs during
        construction, and reading or applying a layout value before the
        geometry Qt is about to restore describes a window that never
        exists -- the same trap `initial_right_dock_width` records for
        `self.width()`.

        Absent means expanded, which is what every existing install gets
        and what the rail already does.
        """
        self._panel_rail.set_list_visible(
            not _as_bool(self._settings.get(_RAIL_COLLAPSED_KEY, False))
        )

    # --- the command palette -------------------------------------------------

    def _collect_commands(self) -> list:
        """Everything the app can do, read off the three indexes it has.

        **Nothing registers itself here.** A fourth list would be a fourth
        thing to keep in step, and the one that falls out of step is
        always the one nobody remembers to update. A new calculator or
        menu item appears in the palette because it exists, not because
        somebody added it twice.

        Order matters and is preserved through ties: panels first, then
        calculators, then menu actions. Typing "batch" should land on the
        Batch panel rather than on File > Export Batch.
        """
        from openchem.ui.dialogs.command_palette import Command

        commands: list[Command] = []

        for panel_id in self._panel_rail.panel_ids():
            dock = self._dock_by_panel_id(panel_id)
            title = dock.windowTitle() if dock is not None else panel_id
            commands.append(
                Command(
                    label=title,
                    source="Panel",
                    run=_bind(self._on_panel_chosen, panel_id),
                )
            )

        for category in self._services.calculator_registry.categories():
            for definition in self._services.calculator_registry.by_category(category):
                if not isinstance(definition.execution, RegistryExecution):
                    # ServiceExecution-backed ones run from their own
                    # panel, not from a settings dialog -- offering them
                    # here would produce a click that raises.
                    continue
                commands.append(
                    Command(
                        label=definition.display_name,
                        source="Calculator",
                        run=_bind(self._run_calculator_by_id, definition.calculator_id),
                        # FREE, AND WAS BEING THROWN AWAY. 45 of the 58
                        # calculators already carry tags -- 94 distinct
                        # ones, including `energy`, `screening`,
                        # `database`, `experimental` -- and the palette
                        # searched display names only, so none of that
                        # vocabulary reached anybody. Derived from the
                        # registry, so a new calculator's tags are
                        # searchable the moment it registers.
                        keywords=tuple(definition.tags or ()),
                    )
                )

        # PROPERTIES, WHICH CANNOT BE RUN AND SO HAD NO COMMANDS AT ALL.
        #
        # The palette's three indexes are all things you DO, and a
        # descriptor is not one -- the 36 of them are computed as a batch
        # when a molecule is selected. So the palette knew nothing about
        # Aqueous Solubility, QED, Lipinski, Veber, Ghose, Egan, Pfizer
        # 3/75 or GSK 4/400, and searching "solubility" returned nothing.
        # Recorded as the open remainder of finding 4 in
        # `docs/NAVIGATION_AUDIT.md`; this closes it.
        #
        # The action is to REVEAL the row, which is exactly what a palette
        # is for -- the value is already on screen somewhere, possibly a
        # thousand pixels down inside a collapsed section. Nothing is
        # computed: an entry that silently started work would be the
        # surprise this panel refuses elsewhere.
        #
        # Read from the same two spec tables the providers publish from,
        # so a new descriptor is searchable the moment it exists.
        for descriptor_id, name in _descriptor_names():
            commands.append(
                Command(
                    label=name,
                    source="Property",
                    run=_bind(self._reveal_descriptor, descriptor_id),
                    # The id, because it is the short handle people carry:
                    # "esol", "qed", "bbb", "npr1". The display name covers
                    # the long form.
                    keywords=(descriptor_id,),
                )
            )

        # A dock's `toggleViewAction` sits in the View menu under the same
        # name as its panel, so every panel would appear twice. The panel
        # command is strictly the better one -- it SHOWS the panel, where
        # the toggle can just as easily hide it, which from a palette is a
        # surprising thing to have asked for.
        #
        # Only exact duplicates are dropped: Console is a dock with a
        # toggle and no rail entry, so its View item is the only way to
        # reach it and must survive.
        panel_labels = {c.label for c in commands if c.source == "Panel"}
        for label, source, action in self._menu_actions():
            if label in panel_labels:
                continue
            commands.append(
                Command(
                    label=label,
                    source=source,
                    run=action.trigger,
                    keywords=_MENU_KEYWORDS.get(label, ()),
                )
            )
        return commands

    def _reveal_descriptor(self, descriptor_id: str) -> None:
        """Put one computed value in front of somebody.

        Routed through the window rather than the palette reaching into
        the panel, for the reason `_on_atom_fact_link` gives: the panel
        should not have to know how to reveal itself, and the rail has to
        be told too or navigation claims one thing while the screen shows
        another.

        **IT USED TO SHOW PROPERTIES, AND THE VALUE IS NOT THERE ANY
        MORE.** 2c makes Properties a launcher; the descriptors are read in
        the Results panel, as one aggregate entry. The panel reveals the
        reader itself on the way -- `_show_in_reader` asks this window
        through the callback `attach_reader` was given -- so there is
        nothing to show here on the happy path.

        **THE FAILURE PATH IS WHY PROPERTIES IS STILL NAMED.** Both
        refusals -- nothing selected, and not computed for this molecule --
        are written into the Properties panel's status line, which is
        invisible if the rail is left on Results. Showing it is how the
        answer reaches the person who asked; a silent no-op is the thing
        0g exists to forbid.
        """
        if not self._property_panel.reveal_descriptor(descriptor_id):
            self._on_panel_chosen("Properties")

    def _menu_actions(self) -> list[tuple[str, str, object]]:
        """Every leaf action on the live menu bar, as (label, menu, action).

        Walked off the real `QMenuBar` rather than recorded while building
        it: `_build_menus` is not the only thing that adds actions --
        plugins add their own through `add_menu_action`, and the View menu
        grows a toggle per dock. Reading the bar catches all of them.

        Separators and submenu headers are skipped; a disabled action is
        skipped too, since offering something that cannot run is worse
        than not offering it.
        """
        found: list = []
        for top in self.menuBar().actions():
            menu = top.menu()
            if menu is None:
                continue
            self._collect_menu_actions(menu, top.text().replace("&", ""), found)
        return found

    def _collect_menu_actions(self, menu, title: str, found: list, depth: int = 0) -> None:
        """One menu's leaf actions, recursing into submenus.

        **Walks `menuBar().actions()` rather than `findChildren(QMenu)`.**
        The latter is recursive over the whole object tree and returns
        wrappers for menus whose C++ side Qt has already freed -- reading
        `.title()` off one raises `Internal C++ object already deleted`,
        which is how this was found. Going through the actions only ever
        yields menus that are still attached.

        Depth-limited because a submenu chain is a tree and nothing here
        should be able to loop.
        """
        import shiboken6

        if depth > 2 or not shiboken6.isValid(menu):
            return
        for action in menu.actions():
            # A menu can hold wrappers for actions whose C++ side Qt has
            # already freed -- `add_menu_action`/`remove_menu_actions`
            # churn them on every plugin reload, and reading `.text()` off
            # a dead one raises `Internal C++ object already deleted`.
            # Asked rather than assumed; that is how this was found.
            if not shiboken6.isValid(action) or action.isSeparator():
                continue
            submenu = action.menu()
            if submenu is not None:
                self._collect_menu_actions(
                    submenu, f"{title} > {action.text()}".replace("&", ""), found, depth + 1
                )
                continue
            if not action.text() or not action.isEnabled():
                continue
            # Text captured HERE, where the wrapper has just been checked
            # -- not read back later. One was observed dying between the
            # walk and the read, and a label is cheaper to keep than a
            # second validity check at every use.
            found.append((action.text().replace("&", ""), title, action))

    def _run_calculator_by_id(self, calculator_id: str) -> None:
        definition = self._services.calculator_registry.get(calculator_id)
        if definition is not None:
            self._on_panel_chosen("Properties")
            self._property_panel._open_calculator(definition)

    def _show_command_palette(self, _checked: bool = False) -> None:
        from openchem.ui.dialogs.command_palette import CommandPalette

        CommandPalette(self._collect_commands(), self).exec()

    def _focus_fact_search(self, _checked: bool = False) -> None:
        """Ctrl+Shift+F: show the inspector and put the cursor in its filter
        box. Shows the panel first, because focusing a box on a hidden
        panel is indistinguishable from the shortcut not working."""
        self._on_panel_chosen("Atom_Inspector")
        self._atom_inspector_panel.focus_search()

    def _on_compare_requested(self, report) -> None:
        """"Compare with..." on a report opens Compare, already loaded.

        The lens half of the hybrid: comparison is a destination of its
        own AND something you reach from whatever you are already looking
        at. Pre-ticking the report's molecule plus the selected one means
        the table is populated on arrival rather than an empty grid to
        reconstruct -- which is the difference between a feature people
        use and one they find once.

        Falls back to just the report's own molecule when there is nothing
        obvious to pair it with; the panel then says what to tick.
        """
        if getattr(report, "history_kind", ""):
            self._on_history_compare_requested(report)
            return
        uuid = getattr(report, "molecule_uuid", "")
        chosen = [uuid] if uuid else []
        selected = self._session.selected_molecule_uuid
        if selected and selected != uuid:
            chosen.append(selected)
        self._comparison_panel.compare_with(chosen)
        self._on_panel_chosen("Compare")

    def _on_history_delete_requested(self, report) -> None:
        service = self._services.result_store_service
        if service is None:
            return
        kind = str(getattr(report, "history_kind", "") or "")
        history_id = str(getattr(report, "history_id", "") or "")
        name = str(getattr(report, "name", "") or history_id)
        if kind == "execution":
            message = (
                f"Delete \"{name}\" from this project's history?\n\n"
                "This execution and every output belonging to it go. Other methods "
                "for the same quantity stay. Nothing is rerun, and automatic "
                "calculation bundles are not edited."
            )
            title = "Delete calculation"
        elif kind == "quantum":
            message = (
                f"Delete \"{name}\" from this project's history?\n\n"
                "This only removes the project record. Optimized geometries already "
                "on the molecule stay, and a reusable wavefunction in the Quantum "
                "cache is not purged."
            )
            title = "Delete run"
        else:
            return
        choice = QMessageBox.question(
            self,
            title,
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if choice != QMessageBox.StandardButton.Yes:
            return
        if kind == "execution":
            service.delete_property_execution(history_id)
        else:
            service.delete_quantum_chemistry_run(history_id)

    def _on_history_compare_requested(self, report) -> None:
        from openchem.domain.history_compare import (
            MixedHistoryMatch,
            history_compare_choice_map,
            match_mixed_history,
            named_row_from_mixed_match,
            other_history_entries,
            property_executions_comparable,
            quantum_runs_comparable,
        )
        from openchem.domain.property_execution import PropertyExecution
        from openchem.domain.quantum_chemistry_run import QuantumChemistryRun

        service = self._services.result_store_service
        if service is None:
            return
        kind = str(getattr(report, "history_kind", "") or "")
        history_id = str(getattr(report, "history_id", "") or "")
        if kind == "execution":
            left = service.property_executions.get(history_id)
        elif kind == "quantum":
            left = service.qc_runs.get(history_id)
        else:
            return
        if left is None:
            QMessageBox.information(self, "Cannot compare", "That history entry is no longer in the project.")
            return
        pool = other_history_entries(
            service.property_executions.all_executions(),
            service.qc_runs.all_runs(),
            left,
        )
        if not pool:
            QMessageBox.information(
                self, "Cannot compare", "There is no other retained history entry to compare against."
            )
            return
        choices = history_compare_choice_map(pool)
        labels = list(choices)
        choice, ok = QInputDialog.getItem(
            self, "Compare history", "Compare against:", labels, 0, False
        )
        if not ok:
            return
        right = choices[choice]
        if isinstance(left, PropertyExecution) and isinstance(right, PropertyExecution):
            refusal = property_executions_comparable(left, right)
            if refusal:
                QMessageBox.information(self, "Cannot compare", refusal)
                return
            self._show_ordinary_history_compare(left, right)
            return
        if isinstance(left, QuantumChemistryRun) and isinstance(right, QuantumChemistryRun):
            refusal = quantum_runs_comparable(left, right)
            if refusal:
                QMessageBox.information(self, "Cannot compare", refusal)
                return
            self._show_quantum_history_compare(left, right)
            return
        if isinstance(left, PropertyExecution) and isinstance(right, QuantumChemistryRun):
            execution, run, ordinary_on_left = left, right, True
        elif isinstance(left, QuantumChemistryRun) and isinstance(right, PropertyExecution):
            execution, run, ordinary_on_left = right, left, False
        else:
            return
        outcome = match_mixed_history(execution, run)
        if not isinstance(outcome, MixedHistoryMatch):
            QMessageBox.information(self, "Cannot compare", outcome)
            return
        rows = [named_row_from_mixed_match(outcome, ordinary_on_left=ordinary_on_left)]
        self._show_named_history_compare(rows, left, right)

    def _show_quantum_history_compare(self, left, right) -> None:
        from openchem.domain.compare import ComparedResult, CompareRefusal, compare
        from openchem.domain.history_compare import QUANTUM_FAMILY_EMPTY, quantum_family_rows
        from openchem.domain.scientific_result import PerAtomDataset

        spectrum_a = left.results.get("spectrum")
        spectrum_b = right.results.get("spectrum")
        if spectrum_a is not None and spectrum_b is not None:
            compared = []
            for run, spectrum in ((left, spectrum_a), (right, spectrum_b)):
                dataset = PerAtomDataset(
                    property_id="nmr_shift",
                    name=f"NMR shift ({run.method_basis}, {run.provider})",
                    units=getattr(spectrum, "units", ""),
                    method=run.method_basis,
                    molecule_uuid=run.molecule_uuid,
                    values=dict(spectrum.values),
                )
                compared.append(ComparedResult(dataset, run.input_fingerprint, run.calculation_input))
            outcome = compare(compared)
            if isinstance(outcome, CompareRefusal):
                QMessageBox.information(self, "Cannot compare", outcome.message)
                return
            symbols = dict(getattr(spectrum_a, "elements", {}) or {})
            self._show_atom_history_compare(outcome, symbols, left.molecule_uuid)
            return
        rows = quantum_family_rows(
            left,
            right,
            com_referenced_dipoles=self._com_referenced_dipoles_for_runs(left, right),
        )
        self._show_named_history_compare(rows, left, right, empty_message=QUANTUM_FAMILY_EMPTY)

    def _com_referenced_dipoles_for_runs(self, *runs) -> dict[str, float | None]:
        from openchem.chem.qc_dipole import com_referenced_dipole_debye, run_geometry_molblock

        project = self._session.project
        mapping: dict[str, float | None] = {}
        for run in runs:
            molecule = project.find_molecule(run.molecule_uuid) if project is not None else None
            molblock = run_geometry_molblock(run, molecule)
            mapping[run.run_id] = com_referenced_dipole_debye(run, molblock)
        return mapping

    def _show_ordinary_history_compare(self, left, right) -> None:
        from openchem.domain.compare import ComparedResult, CompareRefusal, compare
        from openchem.domain.history_compare import named_compare_rows, named_values_from_execution
        from openchem.domain.scientific_result import PerAtomDataset

        datasets = []
        for execution in (left, right):
            for stored in execution.outputs:
                result = stored.result
                if isinstance(result, PerAtomDataset):
                    datasets.append(
                        ComparedResult(
                            result,
                            execution.input_fingerprint,
                            execution.calculation_input,
                        )
                    )
                    break
        if len(datasets) >= 2:
            outcome = compare(datasets[:2])
            if isinstance(outcome, CompareRefusal):
                QMessageBox.information(self, "Cannot compare", outcome.message)
                return
            self._show_atom_history_compare(outcome, {}, left.molecule_uuid)
            return
        rows = named_compare_rows(
            named_values_from_execution(left),
            named_values_from_execution(right),
        )
        self._show_named_history_compare(rows, left, right)

    def _history_compare_column_label(self, item, other) -> str:
        label = _history_compare_label(item)
        if getattr(item, "molecule_uuid", "") != getattr(other, "molecule_uuid", ""):
            return f"{label} · {self._history_molecule_name(item.molecule_uuid)}"
        return label

    def _history_molecule_name(self, molecule_uuid: str) -> str:
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        return molecule.display_name if molecule is not None else molecule_uuid

    def _show_atom_history_compare(self, outcome, symbols: dict, molecule_uuid: str) -> None:
        from openchem.ui.dialogs.compare_results_dialog import CompareResultsDialog

        dialog = CompareResultsDialog(
            outcome, symbols, self._history_molecule_name(molecule_uuid), parent=self
        )
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.show()

    def _show_named_history_compare(
        self, rows, left, right, empty_message: str | None = None
    ) -> None:
        from openchem.ui.dialogs.compare_results_dialog import NamedValueCompareDialog

        if not rows:
            detail = empty_message or (
                "Those runs are compatible, but neither holds named numbers to tabulate."
            )
            QMessageBox.information(
                self,
                "Compared",
                (
                    f"{_history_compare_label(left)}\n"
                    f"{_history_compare_label(right)}\n\n"
                    f"{detail}"
                ),
            )
            return
        left_label = self._history_compare_column_label(left, right)
        right_label = self._history_compare_column_label(right, left)
        left_name = self._history_molecule_name(getattr(left, "molecule_uuid", ""))
        right_name = self._history_molecule_name(getattr(right, "molecule_uuid", ""))
        title = left_name if left_name == right_name else f"{left_name} vs {right_name}"
        dialog = NamedValueCompareDialog(
            rows,
            left_label,
            right_label,
            title,
            parent=self,
        )
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.show()

    def _on_facts_highlighted(self, atom_indices: tuple) -> None:
        """Paint the atoms a hovered fact is about.

        Hover "Charge -0.42" and that atom lights up; hover "Ring system"
        and the ring does. The indices arrive already bounds-checked
        against the report -- see
        `AtomInspectorPanel._on_highlight_requested` for why that matters.
        """
        self._viewer3d.highlight_atoms(atom_indices)

    def _show_help(self, topic_key: str = "") -> None:
        """Open the help window, on `topic_key` or on whatever is in front.

        One window, reused. A help dialog that stacks up a new copy per
        press of F1 is its own small annoyance, and this one is
        deliberately non-modal so it can be read while working.
        """
        if not isinstance(topic_key, str) or not topic_key:
            topic_key = self._help_topic_for_visible_panel()
        existing = getattr(self, "_help_dialog", None)
        if existing is None:
            existing = HelpDialog(self)
            self._help_dialog = existing
        existing.show_topic(topic_key)
        existing.show()
        existing.raise_()
        existing.activateWindow()

    def _help_topic_for_visible_panel(self) -> str:
        """The topic for whatever the user is currently working in.

        KEYBOARD FOCUS FIRST, not "the first visible dock". Several docks
        are visible at once -- Project Explorer on the left and Console at
        the bottom are always up, alongside whichever right-hand tab is
        in front -- so scanning `findChildren` for the first visible one
        returns whichever happened to be constructed first. Measured: it
        answered "docking" while the Project Explorer was in front, and
        "properties" while Docking was.

        Falling back to the front tab of the right-hand group, and then to
        the centre tab, means F1 always answers a question rather than
        opening an index.
        """
        widget = QApplication.focusWidget()
        # A calculator's own button or tick box carries which calculator it is:
        # F1 there opens THAT calculator's section, not the panel's.
        calculator_id = widget.property("openchem_calculator_id") if widget is not None else None
        if calculator_id:
            from openchem.domain.calculator_support import help_anchor_for

            return help_anchor_for(str(calculator_id))
        while widget is not None:
            if isinstance(widget, QDockWidget) and help_topic_of_dock(widget.objectName()) is not None:
                return help_topic_of_dock(widget.objectName())
            if widget is self._center_tabs:
                # Reached the editor/viewer without passing through a dock.
                # Checked HERE rather than as a last resort: the right-hand
                # panels are on screen too, so a plain "which dock is
                # visible" scan answers "Properties" to someone who pressed
                # F1 while drawing a structure.
                return HELP_TOPIC_BY_CENTRE_TAB.get(
                    self._center_tabs.tabText(self._center_tabs.currentIndex()), "centre-tabs"
                )
            widget = widget.parentWidget()

        # Exactly one right-hand dock is visible now that they are no
        # longer tabified, so `isVisible()` means precisely "the panel the
        # user is looking at" -- which is what this needed all along and
        # had to approximate with `tabifiedDockWidgets` before.
        # `isHidden()` rather than `isVisible()`: the latter is False for
        # every child of a window that has not been shown, which makes this
        # answer nothing at all under a test harness while looking correct
        # in the running app.
        for dock in self._right_docks:
            if not dock.isHidden() and help_topic_of_dock(dock.objectName()) is not None:
                return help_topic_of_dock(dock.objectName())

        return HELP_TOPIC_BY_CENTRE_TAB.get(
            self._center_tabs.tabText(self._center_tabs.currentIndex()), "projects"
        )

    def _project_for_results(self):
        return self._session.project

    def _on_project_run_started(self, plan) -> None:
        """A project run was submitted: the Batch dock's table adopts it, and that dock is shown."""
        self._batch_panel.begin_project_run(plan)
        self.reveal_project_table()

    def reveal_project_table(self) -> None:
        """Show the one project table (the Batch dock)."""
        self._on_panel_chosen("Batch")

    #: What Compare says when a value it was asked to open cannot be shown, by the code
    #: `PropertyPanel.reveal_report_fact` returns.
    _COMPARE_REVEAL_PROBLEMS = {
        "no_molecule": "Select a molecule to see its results.",
        "no_reader": "Open the Results panel to read it.",
        "no_report": "That molecule has no stored result for it any more. Run the calculator again to see it.",
        "no_fact": "The result is there, but that value is not in it.",
    }

    def _stored_result(self, molecule_uuid: str, report_id: str):
        """The fresh stored result with this id, for the molecule the link named.

        None when it is gone. The caller refuses rather than opening another molecule's result.
        """
        from openchem.domain.result_store import result_id_of

        project = self._session.project
        service = self._services.result_store_service
        if project is None or service is None:
            return None
        molecule = project.find_molecule(molecule_uuid)
        if molecule is None:
            return None
        for stored in service.store.fresh_results(molecule_uuid, service.fingerprints_for(molecule)):
            try:
                found = result_id_of(stored.result)
            except TypeError:
                continue
            if found == report_id:
                return stored.result
        return None

    def _stored_reports_for_compare(self, molecule_uuid: str) -> list:
        """Fresh stored reports for Compare, the same ones the side-by-side readers use."""
        entries, _version = self.reader_entries_for(molecule_uuid)
        return entries

    def reader_entries_for(self, molecule_uuid: str) -> tuple[list, int]:
        """What a Results reader pinned to ANY molecule of the project should show, and its version.

        Built from the molecule's stored results without selecting it and without publishing
        anything (`ui.reader_entries`), plus the recipe and score answers the panel is handed.
        Empty for a molecule that is gone or a window with no result store.
        """
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        services = self._services
        store_service = services.result_store_service
        if molecule is None or store_service is None:
            return [], 0
        registry = services.calculator_registry

        def category_of(calculator_id: str) -> str:
            definition = registry.get(calculator_id)
            return definition.category if definition is not None else "other"

        projections = [
            service.answers_for
            for service in (services.recipe_service, services.score_service)
            if service is not None
        ]
        version = services.structure_check_service.current_version(molecule_uuid)
        entries, version = entries_for_molecule(
            molecule_uuid,
            fresh_results=lambda: store_service.store.fresh_results(
                molecule_uuid, store_service.fingerprints_for(molecule)
            ),
            structure_version=version,
            category_of=category_of,
            projections=projections,
        )
        live_ids = {str(getattr(entry, "report_id", "") or "") for entry in entries}
        entries.extend(
            self._history_reader_entries(molecule_uuid, version, live_ids)
        )
        return entries, version

    def _history_reader_entries(self, molecule_uuid: str, version: int, live_ids: set[str]) -> list:
        from openchem.ui.history_entries import history_reader_entries

        service = self._services.result_store_service
        project = self._session.project
        if service is None or project is None:
            return []
        molecule = project.find_molecule(molecule_uuid)
        fingerprints = service.fingerprints_for(molecule) if molecule is not None else {}
        return history_reader_entries(
            service.property_executions.executions_for(molecule_uuid),
            service.qc_runs.runs_for(molecule_uuid),
            fingerprints=fingerprints,
            structure_version=version,
            live_result_ids=live_ids,
            molecule=molecule,
        )

    def _open_compare_readers(self, uuids: list) -> None:
        """Compare's "Open side by side": one linked Results reader per ticked molecule, in a window of
        their own. One window at a time: pressing it again re-points the open one at the new group."""
        project = self._session.project
        if project is None:
            return
        if self._compare_readers is None:
            readers = CompareReaders(
                feed=self.reader_entries_for,
                names=self._compare_name_of,
                display_order_of=self._services.calculator_registry.display_order,
                parent=self,
            )
            readers.closed.connect(self._on_compare_readers_closed)
            readers.link_activated.connect(self._on_atom_fact_link)
            self._compare_readers = readers
        self._compare_readers.set_molecules(list(uuids))
        self._compare_readers.show()
        self._compare_readers.raise_()

    def _compare_name_of(self, molecule_uuid: str) -> str:
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        return molecule.display_name if molecule is not None else molecule_uuid

    def _on_compare_readers_closed(self) -> None:
        readers, self._compare_readers = self._compare_readers, None
        if readers is not None:
            readers.deleteLater()

    def _on_compare_chosen_changed(self, uuids: list) -> None:
        """The ticks in Compare moved: an open set of readers follows them (fewer than two closes none)."""
        if self._compare_readers is not None and len(uuids) >= 2:
            self._compare_readers.set_molecules(list(uuids))

    def _on_result_recorded_for_readers(self, event) -> None:
        readers = self._compare_readers
        if readers is not None and event.stored.identity.molecule_uuid in readers.uuids():
            readers.request_refresh()
        self._refresh_pka_view(event.stored.identity.molecule_uuid)

    def _on_compare_calculate_requested(self, uuids: list) -> None:
        """Compare's "Calculate basic properties": the always-on properties of each ticked molecule.

        The same replay-or-compute a selection does (`_restore_or_compute`), so what is already
        held is reused and only the rest is calculated, through the descriptor service's own
        worker. One molecule that cannot be started does not stop the others.
        """
        project = self._session.project
        skipped: list[str] = []
        for uuid in uuids:
            molecule = project.find_molecule(uuid) if project is not None else None
            if molecule is None or not (molecule.molblock or molecule.conformers):
                skipped.append(uuid)
                continue
            try:
                self._restore_or_compute(molecule)
            except Exception:  # noqa: BLE001 - one molecule must not stop the others
                logger.exception("Could not calculate basic properties for %s", uuid)
                skipped.append(uuid)
        if skipped:
            self._comparison_panel.calculation_skipped(skipped)

    def _on_compare_fact_activated(self, molecule_uuid: str, report_id: str, label: str) -> None:
        """A Compare cell was double-clicked: open that value, for that molecule, in Results.

        The same route the command palette takes for a descriptor (`_reveal_descriptor`): select
        the molecule, let the panel feed and reveal the reader, narrow it to the fact. Nothing is
        computed, and Compare's own ticks do not move with the selection.
        """
        panel = self._comparison_panel
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        if molecule is None:
            panel.set_notice("That molecule is no longer in the project.")
            return
        if self._compare_readers is not None:
            # A request for the whole comparison: every pane goes to the value, whatever Link says.
            self._compare_readers.show_target(report_id, label)
        self._services.event_bus.publish(MoleculeSelected(molecule_uuid=molecule_uuid))
        problem = self._property_panel.reveal_report_fact(report_id, label)
        if problem:
            panel.set_notice(self._COMPARE_REVEAL_PROBLEMS.get(problem, "Could not show that value."))
        else:
            panel.set_notice(f"Showing {label} for {molecule.display_name} in Results.")

    def reveal_results(self) -> None:
        """Put the results reader somewhere it can be read.

        **THREE STATES, AND THE RULE NEVER OVERRIDES AN ARRANGEMENT
        SOMEBODY HAS ALREADY MADE.**

            already detached   raise that window
            the visible panel  do nothing -- it is already on screen
            hidden             detach it, so Properties stays put

        The last row is what makes "Details..." behave as it always has:
        the button opened a live window beside the panel, and one right-hand
        panel is visible at a time, so revealing the DOCK would take
        Properties off screen -- hiding the calculator buttons at the moment
        somebody is working through them. `_show_only_right_dock`'s own
        docstring records the same reasoning from the other side.

        The middle row is the half that keeps it honest: somebody who has
        deliberately chosen Results in the rail gets the report focused
        where they put it, not yanked into a window.
        """
        if self._results_host.is_popped_out():
            # Idempotent: this raises the existing window rather than
            # building a second one driving the same view.
            self._results_host.pop_out()
            return
        # `isHidden`, never `isVisible` -- this repository has paid twice
        # for `isVisible()` being False for every child of a window that
        # has not been shown, which is every window under test.
        if not self._results_dock.isHidden():
            return
        self._results_host.pop_out()

    # --- the goal wizard ----------------------------------------------------------------------

    def _on_goal_wizard_action(self, _checked: bool = False) -> None:
        self.show_goal_wizard()

    def show_goal_wizard(self, goal_id: str | None = None) -> GoalWizardDialog:
        """Open the goal wizard, or raise the one that is open. There is never a second.

        It starts from the scope Properties has and a goal if one was named; an open wizard is
        brought forward as it is, with whatever the person had chosen in it, rather than reset.
        """
        if self._goal_wizard is None:
            wizard = GoalWizardDialog(
                self._services.calculator_registry.get,
                self._wizard_molecules,
                self._property_panel.selected_molecule_uuid,
                self._property_panel.current_scope,
                self,
                on_generate_conformers=self._generate_conformers,
                structure_version_of=self._services.structure_check_service.current_version,
                plain_label=plain_label,
                settings=self._settings,
            )
            wizard.run_requested.connect(self._on_goal_run_requested)
            wizard.all_recommended_requested.connect(self._property_panel.run_recommended_batch)
            wizard.ticks_applied.connect(self._on_goal_ticks_applied)
            wizard.quantum_action_requested.connect(self._on_quantum_action_requested)
            self._goal_wizard = wizard
        else:
            wizard = self._goal_wizard
        if goal_id:
            wizard.select_goal(goal_id)
        wizard.show()
        wizard.raise_()
        wizard.activateWindow()
        return wizard

    # --- the Lewis pairing window ------------------------------------------------------------------

    def _on_lewis_pairing_action(self, _checked: bool = False) -> None:
        self.show_lewis_pairing()

    def _on_solution_calculator_action(self, _checked: bool = False) -> None:
        self._edit_solution(None)

    def _edit_solution(self, solution) -> None:
        """The one route in and out of the calculator, new or saved."""
        from openchem.commands.solution_commands import SaveSolutionCommand

        dialog = self._solution_dialog(solution)
        project = self._session.project
        if dialog.exec() != QDialog.DialogCode.Accepted or project is None:
            return
        self._undo_stack.push(SaveSolutionCommand(project, dialog.solution_record(), self._services.event_bus))
        self._project_explorer.refresh()

    def _on_series_action(self, _checked: bool = False) -> None:
        self._edit_series(None)

    def _edit_series(self, series) -> None:
        """The one route in and out of the series window, new or saved."""
        from openchem.commands.series_commands import SaveSeriesCommand

        dialog = self._series_dialog(series)
        project = self._session.project
        if dialog.exec() != QDialog.DialogCode.Accepted or project is None:
            return
        self._undo_stack.push(SaveSeriesCommand(project, dialog.series(), self._services.event_bus))
        self._project_explorer.refresh()

    def _series_dialog(self, series) -> QDialog:
        """The window, built and not shown."""
        from openchem.chem import series_analysis
        from openchem.chem.identifiers import identifier_for_molblock
        from openchem.ui.dialogs.series_dialog import SeriesDialog

        project = self._session.project
        engine = self._services.chemistry_engine

        def prepare(molecule_uuid: str):
            return series_analysis.prepare_member(engine, project.find_molecule(molecule_uuid))

        def current_structure(molecule_uuid: str):
            molecule = project.find_molecule(molecule_uuid) if project is not None else None
            if molecule is None:
                return None
            try:
                return series_analysis.prepare_member(engine, molecule).structure_smiles
            except Exception:  # noqa: BLE001 - a molecule that cannot be read has no structure to compare
                return ""

        def read_properties(members):
            from openchem.services.series_properties import read_series_properties

            service = self._services.result_store_service
            if project is None or service is None:
                return (), {}

            def species_of(molecule):
                member = series_analysis.prepare_member(engine, molecule)
                return member.structure_smiles, member.decomposition_smiles

            return read_series_properties(
                members,
                find_molecule=project.find_molecule,
                species_of=species_of,
                fresh_results=lambda molecule: service.store.fresh_results(molecule.uuid, service.fingerprints_for(molecule)),
            )

        molecules = tuple((m.uuid, m.display_name) for m in project.molecules) if project is not None else ()
        return SeriesDialog(
            series,
            molecules=molecules,
            prepare=prepare,
            suggest_core=series_analysis.suggest_core,
            analyse=series_analysis.analyse,
            group_svg=series_analysis.group_svg,
            current_structure=current_structure,
            ask_csv_path=self._ask_series_csv_path,
            read_properties=read_properties,
            calculate_properties=self._on_compare_calculate_requested,
            ask_sdf_path=self._ask_series_sdf_path,
            sdf_text=series_analysis.sdf_text,
            can_save=project is not None,
            parent=self,
        )

    def _ask_series_csv_path(self, name: str) -> str:
        path_str, _ = QFileDialog.getSaveFileName(
            self, "Save Series Table", suggested_save_path(self._settings, "series", name, ".csv"), filter="CSV (*.csv)"
        )
        if path_str:
            remember_chosen_path(self._settings, "series", path_str)
        return path_str

    def _ask_series_sdf_path(self, name: str) -> str:
        path_str, _ = QFileDialog.getSaveFileName(
            self, "Save Series as SDF", suggested_save_path(self._settings, "series", name, ".sdf"), filter="SDF (*.sdf)"
        )
        if path_str:
            if not path_str.lower().endswith(".sdf"):
                path_str += ".sdf"
            remember_chosen_path(self._settings, "series", path_str)
        return path_str

    def _solution_dialog(self, solution) -> QDialog:
        """The window, built and not shown."""
        from openchem.chem.reaction_components import describe
        from openchem.ui.dialogs.solution_dialog import SolutionDialog

        return SolutionDialog(
            solution,
            describe=partial(describe, self._services.chemistry_engine),
            molecules=self._project_component_choices(),
            can_save=self._session.project is not None,
            parent=self,
        )

    def _on_salt_composition_action(self, _checked: bool = False) -> None:
        self.show_salt_composition()

    def show_salt_composition(
        self, first_uuid: str | None = None, second_uuid: str | None = None
    ) -> SaltCompositionDialog:
        """Open the salt-composition window, or raise the one that is open. There is never a second."""
        if self._salt_composition is None:
            dialog = SaltCompositionDialog(self._salt_composition_host(), self)
            self._salt_composition = dialog
        else:
            dialog = self._salt_composition
            dialog.refresh()
        if first_uuid or second_uuid:
            dialog.select_molecules(first_uuid, second_uuid)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()
        return dialog

    def _salt_composition_host(self) -> SaltHost:
        engine = self._services.chemistry_engine

        def evaluate(mode: str, first: str | None, second: str | None):
            from openchem.chem.salt_compose import compose

            project = self._session.project

            def mol_of(uuid: str | None):
                if project is None or uuid is None:
                    return None
                model = project.find_molecule(uuid)
                if model is None:
                    return None
                try:
                    return engine.mol_from_model(model)
                except Exception:  # noqa: BLE001 - a molecule with no readable structure is a missing pick
                    return None

            return compose(mode, mol_of(first), mol_of(second))

        return SaltHost(
            molecules=lambda: [(m.display_name, m.uuid) for m in self._wizard_molecules()],
            selected_uuid=self._property_panel.selected_molecule_uuid,
            evaluate=evaluate,
        )

    def _refresh_salt_composition(self, _event=None) -> None:
        dialog = self._salt_composition
        if dialog is not None and not dialog.isHidden():
            dialog.refresh()

    def show_lewis_pairing(
        self, first_uuid: str | None = None, second_uuid: str | None = None
    ) -> LewisPairingDialog:
        """Open the Lewis pairing window, or raise the one that is open. There is never a second.

        An open window is brought forward as it is, with the pair and the level of theory the person had chosen,
        and re-reads the project. A caller that already knows the pair may name it.
        """
        if self._lewis_pairing is None:
            dialog = LewisPairingDialog(self._lewis_pairing_host(), self)
            dialog.job_requested.connect(self._on_pairing_job_requested)
            self._lewis_pairing = dialog
        else:
            dialog = self._lewis_pairing
            dialog.refresh()
        if first_uuid or second_uuid:
            dialog.select_molecules(first_uuid, second_uuid)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()
        return dialog

    def _lewis_pairing_host(self) -> PairingHost:
        return PairingHost(
            molecules=lambda: [(m.display_name, m.uuid) for m in self._wizard_molecules()],
            selected_uuid=self._property_panel.selected_molecule_uuid,
            evaluate=self._services.recipe_service.evaluate_lewis_pairing,
            context=self._lewis_pairing_context,
            keep=self._services.result_store_service.record_recipe_run,
        )

    def _lewis_pairing_context(self) -> PairingContext:
        """What the window needs to describe a job still to do, read from the application as it is NOW."""
        engine = self._services.chemistry_engine
        names, charges, conformers = {}, {}, {}
        for molecule in self._wizard_molecules():
            names[molecule.uuid] = molecule.display_name
            conformers[molecule.uuid] = len(molecule.conformers)
            try:
                charges[molecule.uuid] = engine.formal_charge(molecule)
            except Exception:  # noqa: BLE001 - a molecule with no readable structure has no charge to show
                charges[molecule.uuid] = 0
        return PairingContext(
            names=names,
            formal_charges=charges,
            conformer_counts=conformers,
            orca_configured=self._services.quantum_chemistry_service.orca_executable() is not None,
        )

    def _on_pairing_job_requested(self, molecule_uuid: str, calc_type: str) -> None:
        """A job row asked for its panel: show the Quantum Chemistry panel with that molecule and that
        calculation chosen, at the level of theory the pairing is set to. Choosing is all it does."""
        self._services.event_bus.publish(MoleculeSelected(molecule_uuid=molecule_uuid))
        self._on_panel_chosen("Quantum_Chemistry")
        panel = self._quantum_chemistry_panel
        panel.select_calculation_type(calc_type)
        if self._lewis_pairing is not None:
            snapshot = self._lewis_pairing.snapshot()
            panel.select_level_of_theory(snapshot["method_basis"], snapshot["solvent"])

    def _refresh_lewis_pairing(self, _event=None) -> None:
        """Re-evaluate the open pairing window, if there is one showing. Cheap, and never opens one."""
        dialog = self._lewis_pairing
        if dialog is not None and not dialog.isHidden():
            dialog.refresh()

    def _wizard_molecules(self) -> list:
        project = self._session.project
        return list(project.molecules) if project is not None else []

    def _on_goal_ticks_applied(self, run) -> None:
        """Customise applied a goal's ticks to Properties without starting a job."""
        self._property_panel.apply_goal_ticks(list(run.calculator_ids), dict(run.parameters))

    def _on_quantum_action_requested(self, action_id: str, start: bool = False) -> None:
        """Stage a Quantum action on the QC panel; start only when `start` is True."""
        from openchem.domain.quantum_goal_action import action_of, decide_stage

        action = action_of(action_id)
        if action is None:
            text = f"Unknown Quantum action {action_id!r}. Nothing started."
            self._property_panel.report_status(text)
            if self._goal_wizard is not None:
                self._goal_wizard.show_outcome(text)
            return
        wizard = self._goal_wizard
        if wizard is None:
            return
        mode, _chosen = wizard.current_scope()
        molecules = wizard.scope_molecules()
        selected = bool(molecules)
        molecule_count = len(molecules)
        available = {
            p.provider_id for p in self._services.quantum_chemistry_service.available_engines()
        }
        decision = decide_stage(
            action,
            available_engines=available,
            scope_mode=mode,
            molecule_count=molecule_count,
            selected=bool(selected),
        )
        if not decision.ok:
            self._property_panel.report_status(decision.message)
            if self._goal_wizard is not None:
                self._goal_wizard.show_outcome(decision.message)
            return
        wizard_uuid = molecules[0].uuid if molecules else None
        panel = self._quantum_chemistry_panel
        if start:
            busy = panel.busy_run_message(wizard_uuid)
            if busy:
                self._property_panel.report_status(busy)
                wizard.show_outcome(busy)
                return
        if wizard_uuid is None or not panel.select_molecule_uuid(wizard_uuid):
            text = "That molecule is not on the Quantum Chemistry panel. Nothing was started."
            self._property_panel.report_status(text)
            wizard.show_outcome(text)
            return
        self._on_panel_chosen("Quantum_Chemistry")
        note = (
            decision.limitation
            if start
            else decision.limitation + " Inspect, then press Run. Nothing has started."
        )
        staged = panel.stage_run_choice(
            calc_type=decision.calc_type,
            provider_id=decision.provider_id,
            method_basis=decision.method_basis,
            note=note,
        )
        if not staged:
            text = "Could not stage that calculation on the Quantum Chemistry panel. Nothing started."
            self._property_panel.report_status(text)
            wizard.show_outcome(text)
            return
        if start:
            text = panel.run_current_choice(parent=wizard, molecule_uuid=wizard_uuid)
        else:
            text = (
                decision.limitation
                + " Inspect Quantum Chemistry, then press Run. Nothing started."
            )
        self._property_panel.report_status(text)
        wizard.show_outcome(text)

    def _on_goal_run_requested(self, run) -> None:
        """The wizard asked for a run. Properties runs it and the wizard says what happened."""
        text = self._property_panel.run_goal(run)
        if self._goal_wizard is not None:
            self._goal_wizard.show_outcome(text)

    # --- workflows that move between their tab and Properties ----------------------------------

    def _stored_workflow_home(self, workflow_id: str) -> str:
        """Where this workflow was left. Its own tab until somebody moves it."""
        stored = str(self._settings.get(f"workflows/{workflow_id}/home", HOME_TAB) or HOME_TAB)
        return stored if stored in (HOME_TAB, HOME_PROPERTIES) else HOME_TAB

    def _workflow_dock_content(self, workflow_id: str) -> QScrollArea:
        """The contents of a workflow's dock: the workflow, or a note saying where it went.

        Built with the dock, after `add_workflow` has said which home the workflow starts in.
        The scroll area is kept: moving the workflow in and out of the tab is
        `takeWidget`/`setWidget` on it, and the note is kept too so it is not deleted when
        the workflow takes its place.
        """
        spec = self._workflow_homes[workflow_id]
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        spec.scroll = scroll
        spec.placeholder = WorkflowPlaceholder(spec.title)
        spec.placeholder.setProperty(_WORKFLOW_ID_PROPERTY, workflow_id)
        spec.placeholder.show_requested.connect(self._on_workflow_show_requested)
        spec.placeholder.move_back_requested.connect(self._on_workflow_move_back_requested)
        in_properties = self._property_panel.workflow_home(workflow_id) == HOME_PROPERTIES
        scroll.setWidget(spec.placeholder if in_properties else spec.panel)
        return scroll

    def _dock_name_of(self, workflow_id: str) -> str:
        return _DOCK_BY_WORKFLOW[workflow_id]

    def _reveal_if_in_properties(self, panel_id: str) -> bool:
        """A rail click on a workflow that lives in Properties goes to its section instead.

        The rail entry stays where it always was, so the habit of clicking it still works; it
        just takes you to where the workflow is now. Returns True when it did.
        """
        workflow_id = _WORKFLOW_BY_DOCK.get(panel_id)
        if workflow_id is None or not hasattr(self, "_workflow_homes"):
            return False
        if self._property_panel.workflow_home(workflow_id) != HOME_PROPERTIES:
            return False
        self._reveal_workflow(workflow_id)
        return True

    def _reveal_workflow(self, workflow_id: str) -> None:
        self._on_panel_chosen("Properties")
        self._property_panel.reveal_workflow(workflow_id)
        self._sync_docking_box_overlay()

    def _on_workflow_move_requested(self, workflow_id: str, home: str) -> None:
        self._move_workflow(workflow_id, home)

    def _on_workflow_tab_requested(self, workflow_id: str) -> None:
        self._on_panel_chosen(self._dock_name_of(workflow_id))

    def _on_workflow_show_requested(self) -> None:
        workflow_id = self.sender().property(_WORKFLOW_ID_PROPERTY)
        if workflow_id:
            self._reveal_workflow(str(workflow_id))

    def _on_workflow_move_back_requested(self) -> None:
        workflow_id = self.sender().property(_WORKFLOW_ID_PROPERTY)
        if workflow_id:
            self._move_workflow(str(workflow_id), HOME_TAB)

    def _move_workflow(self, workflow_id: str, home: str) -> None:
        """Move a workflow between its own tab and Properties. THE SAME WIDGET, both ways.

        Nothing is rebuilt, so every value the person set, the receptor and box, a result on
        screen, and the 3D view all arrive with it. The order is the careful part: the widget is
        taken OUT of its old container before it is put into the new one (a widget has one
        parent), and the note a tab shows is kept by reference, because `QScrollArea.setWidget`
        deletes whatever it replaces.
        """
        spec = self._workflow_homes[workflow_id]
        if self._property_panel.workflow_home(workflow_id) == home:
            return
        if home == HOME_PROPERTIES:
            spec.scroll.takeWidget()  # the panel; `spec.panel` still holds it
            spec.scroll.setWidget(spec.placeholder)
            self._property_panel.adopt_workflow(workflow_id, spec.panel)
        else:
            self._property_panel.release_workflow(workflow_id)
            spec.scroll.takeWidget()  # the note; `spec.placeholder` still holds it
            spec.scroll.setWidget(spec.panel)
        self._settings.set(f"workflows/{workflow_id}/home", home)
        if home == HOME_PROPERTIES:
            self._reveal_workflow(workflow_id)
        else:
            self._on_panel_chosen(self._dock_name_of(workflow_id))
        self._sync_docking_box_overlay()

    def _wrap_scrollable(self, widget: QWidget) -> QScrollArea:
        """Defensive floor for form-heavy panels (Docking, Quantum Chemistry):
        if a dock genuinely ends up too short even after tabifying, content
        scrolls instead of overlapping/truncating."""
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setWidget(widget)
        return scroll

    def _restore_window_state(self) -> None:
        """Mirror image of closeEvent()'s save -- both go through the same
        Settings.window_geometry/window_state keys, which existed since an
        earlier phase but were never actually wired up until now.

        **A layout saved before the rail is DISCARDED, and that is not
        optional.** `QMainWindow.restoreState` restores tabification as
        well as sizes, so an existing install would come back with the
        nine right-hand panels tabified again -- rebuilding the very
        `QTabBar` this phase removed, on top of a rail that then disagrees
        with the screen. Caught by probing a real install rather than a
        test: the elided nine-tab bar was still there after every
        `tabifyDockWidget` call had gone.

        The geometry (window size and position) is kept either way. It
        carries no dock arrangement, and throwing away somebody's window
        size to fix their panel layout would be a gratuitous second
        change.

        Returns whether a DOCK LAYOUT was restored. The caller gives the
        right-hand dock a starting width when one was not, and must not
        when one was -- overriding a width somebody dragged to where they
        wanted it would be the same class of rudeness as discarding their
        window size above.
        """
        geometry = self._settings.window_geometry()
        if geometry:
            self.restoreGeometry(geometry)
        if str(self._settings.get(_LAYOUT_VERSION_KEY, "")) != _LAYOUT_VERSION:
            return False
        state = self._settings.window_state()
        if not state:
            return False
        self.restoreState(state)
        # Placement is part of the layout: without it a panel restored at the
        # top of the window would be hidden by the first rail click, which
        # is the reported bug returning on every launch.
        stored = str(self._settings.get(_USER_PLACED_KEY, "") or "")
        known = set(self._default_dock_areas)
        self._user_placed_docks = {name for name in stored.split(",") if name in known}
        self._sync_rail_locks()
        return True

    def _set_initial_right_dock_width(self) -> None:
        """Give the right-hand dock a starting width on a FRESH layout.

        **Nothing used to set one, so every panel opened at its own
        minimum.** `PropertyPanel` declares a 280 px floor and Qt hands the
        dock exactly that, for good, until somebody drags it. Measured in
        the running app -- every right-hand dock displayed at 280 while
        asking for far more:

            Quantum Chemistry 576   Docking        466
            Interactions      546   Atom Inspector 417
            3D Alignment      518   Batch          413
            Structure Check   467   Jobs           264

        That is why the Properties panel's caption clipping was reachable
        at all: the panel spends its whole life at the narrowest width it
        is legally allowed to be.

        **420 IS THE PANELS' OWN NUMBER, not a taste.** It clears the
        preferred width of Atom Inspector, Batch and Jobs outright and
        comes within 10% of Docking and Structure Check. The three above it
        (Quantum Chemistry, Interactions, 3D Alignment) want 518-576, which
        is a quarter of a 1920 screen for one panel -- they scroll, which
        is what a scroll area is for.

        **The cap is a QUARTER OF THE SCREEN, and it is what makes this
        safe on a laptop.** A fixed 420 is 31% of a 1366 px display before
        the rail and the project tree are counted. Proportional:

            screen 1920   ->  420 (the desired width, cap 480)
            screen 1366   ->  341 (capped)
            screen 1024   ->  280 (capped to the floor, i.e. unchanged)

        So a small display keeps today's behaviour exactly and a large one
        stops wasting the space it has.

        **THE SCREEN, NOT `self.width()`, AND THAT WAS MEASURED THE HARD
        WAY.** This runs during construction, before the window is shown,
        where `self.width()` is Qt's pre-show default rather than the
        geometry `restoreGeometry` is about to apply -- about 1400 px on a
        1920 px display. Capping against it produced 350 instead of 420,
        which looks like a plausible answer and is a quarter of a window
        that never exists. The screen is known and stable at construction,
        and it is what the cap is actually about.

        The floor is the DOCK'S OWN minimum rather than a second constant.
        Below it the panel cannot be drawn without clipping, and asking the
        dock means this cannot drift when a panel's minimum changes -- which
        it just did, when `_ElidingCaptionLabel` took the Properties
        section minimum from 272 to 182.

        **`isHidden`, not `isVisible`.** This runs during construction on a
        window nobody has shown yet, where `isVisible()` is False for every
        child -- a trap this project has already paid for twice, in
        `_help_topic_for_visible_panel` and in the one-dock-at-a-time
        guard.
        """
        dock = next((c for c in self._right_docks if not c.isHidden()), None)
        if dock is None:
            return
        screen = self.screen()
        available = screen.availableGeometry().width() if screen is not None else self.width()
        width = initial_right_dock_width(available, dock.minimumSizeHint().width())
        self.resizeDocks([dock], [width], Qt.Orientation.Horizontal)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt override
        # Only ask a user who can see the question. A window that was never
        # shown is being torn down by code -- a test fixture, or a headless
        # run -- and a modal dialog there blocks forever with nobody to
        # answer it. Measured: adding this guard without the visibility
        # check hung the suite on the first fixture that closed a window
        # with unsaved changes, and six test files close one.
        #
        # It does not weaken the real case. A minimised window still
        # reports visible in Qt, so anyone actually quitting the
        # application gets asked.
        if self.isVisible() and not self._confirm_discarding_unsaved_changes():
            event.ignore()
            return
        # An expansion is a temporary arrangement; saving the window state while one is in force would make it the
        # layout of the next launch, with nothing to say it is one.
        self._resolve_expansion()
        self._settings.set_window_geometry(self.saveGeometry())
        self._settings.set_window_state(self.saveState())
        self._settings.set(_LAYOUT_VERSION_KEY, _LAYOUT_VERSION)
        self._settings.set(_USER_PLACED_KEY, ",".join(sorted(self._user_placed_docks)))
        # EMPTY THE UNDO STACK BEFORE THE WINDOW GOES.
        #
        # Destroying a MainWindow whose stack still holds commands faults.
        # Bisected against the real window: suppress `_new_molecule` (so
        # nothing is ever pushed) and it destroys cleanly 3/3; clear the
        # stack first and it destroys cleanly 5/5; drop it as-is and it
        # segfaults 5/5. `close()` alone is NOT enough -- the stack has to
        # be emptied -- which is why this line is here and not left to Qt.
        #
        # The mechanism is NOT understood, and that is worth writing down:
        # a synthetic QUndoCommand on a QUndoStack destroys fine, and so
        # does the real `AddMoleculeCommand` in a minimal harness. It takes
        # the whole window, so the commands are necessary but not
        # sufficient. See CLAUDE.md before building on this.
        self._undo_stack.clear()
        super().closeEvent(event)

    def _build_menus(self) -> None:
        """The menu bar, one builder per menu.

        Split from a single 362-line method. The boundaries are the seven
        `menuBar().addMenu(...)` calls and nothing else moved: each
        section's lines are verbatim, at the indent they already had, so
        every comment explaining WHY an action is wired the way it is --
        why the crystal importer is its own entry rather than an extension
        of the molecule importer, why Paste Structure is not Ctrl+V, why a
        handler is wrapped in a lambda because `triggered` emits `checked`
        -- still sits against the action it explains.

        **BUILDING STAYS IN THE WINDOW, deliberately.** `app/menu_help.py`
        already records the split this project made: the window's job is to
        BUILD the menus, and what an entry MEANS is a separate statement
        living in that module. These are seven private methods rather than
        seven modules so that division is unchanged; the 362 lines were the
        problem, not where they lived.

        Checked before splitting: no local assigned in one section is read
        in another, so the cut needs no parameter and no attribute and is a
        move rather than a behaviour change.
        """
        self._build_file_menu()
        self._build_edit_menu()
        self._build_structure_menu()
        self._build_view_menu()
        self._build_tools_menu()
        self._build_plugins_menu()
        self._build_help_menu()
        self._arrange_menus()

    def _add_top_menu(self, title: str) -> QMenu:
        """A menu-bar menu the window OWNS.

        `menuBar().addMenu(title)` returns a Python-owned wrapper, so a builder that did not keep it (File,
        Edit, Tools, Help) left its menu, and every action created on it, to be destroyed whenever the
        wrapper was collected. Measured with the layout pass off: the File menu read "already deleted" after
        construction. Created WITH its parent and then added, as `_add_theme_menu` does for the same reason.
        """
        menu = QMenu(title, self.menuBar())
        self.menuBar().addMenu(menu)
        return menu

    def _arrange_menus(self) -> None:
        """Put every menu in the order `app/menu_layout.MENU_SPECS` states, then tell the shortcut registry.

        After all seven builders, not inside them: an action offered from two menus (the CIP toggle) exists
        once both are built, and the Keyboard page's groups are read from the finished bar.
        """
        self._panels_menu: QMenu | None = None
        panels = [dock.toggleViewAction() for dock in self.findChildren(QDockWidget)]
        #: Held from the moment each is made: `arrange` returns the group submenus it built and the loop below used
        #: to drop all but View's, so every other menu's submenus were unheld until `_menu_wrappers` was assigned
        #: after the loop, and a collection in that gap destroyed their entries ("QAction already deleted" in
        #: `ShortcutRegistry.apply`; seen as a once-in-a-shard flake in test_right_dock_width and others).
        self._arranged_submenus: list[QMenu] = []
        for top in self.menuBar().actions():
            title = menu_layout.label_of(top)
            spec = menu_layout.MENU_SPECS.get(title)
            if spec is None:
                continue
            made = menu_layout.arrange(
                top.menu(), spec, {"Panels": panels} if title == "View" else None
            )
            self._arranged_submenus.extend(made.values())
            if title == "View":
                #: Where a plugin panel's toggle is added later, in its place A-Z.
                self._panels_menu = made.get("Panels")
        self._shortcuts.set_menu_order(menu_layout.walk(self.menuBar()))
        #: Every menu of the bar, held by the window. `QMenu(title, parent)` and `addMenu` hand back wrappers the
        #: builders drop, and a submenu whose wrapper is collected takes its entries with it (measured: after one
        #: garbage collection every grouped submenu, Theme and 2D Structure Display were gone from the bar).
        self._menu_wrappers = menu_layout.menus_of(self.menuBar())
        self._apply_menu_icons()
        self._show_tooltips_in_menus()

    def _apply_menu_icons(self) -> None:
        """Give the listed commands their drawn icons (`ui/menu_icons.py`). Decoration only."""
        walked = menu_layout.walk(self.menuBar())
        menu_icons.apply_to_actions((menu_layout.label_of(action), action) for _path, action in walked)

    def _build_file_menu(self) -> None:
        """The File menu."""
        file_menu = self._add_top_menu("&File")
        self._document(file_menu.addAction("New Project", self._new_project), "new_project")
        self._document(
            file_menu.addAction("Open Project...", self._open_project), "open_project"
        )
        save_action = self._document(
            file_menu.addAction("Save Project", self._save_project), "save_project"
        )
        save_action.setShortcut("Ctrl+S")
        save_as_action = self._document(
            file_menu.addAction("Save Project As...", self._save_project_as), "save_project_as"
        )
        save_as_action.setShortcut("Ctrl+Shift+S")
        file_menu.addSeparator()
        self._document(
            file_menu.addAction("New Molecule", self._new_molecule), "new_molecule"
        )
        self._document(
            file_menu.addAction("Import Molecule...", self._import_molecule),
            "import_molecule",
        )
        self._document(
            file_menu.addAction("Export Molecule...", self._export_molecule),
            "export_molecule",
        )
        self._document(
            file_menu.addAction("Export Project as SDF...", self._export_project_sdf),
            "export_project_sdf",
        )
        file_menu.addSeparator()
        self._document(
            file_menu.addAction("Import Macromolecule...", self._import_macromolecule),
            "import_macromolecule",
        )
        # Its OWN action rather than another extension on "Import
        # Molecule". A CIF does not become a molecule -- it has no
        # bonds and no molecular weight -- so routing it through the
        # molecule importer would put a periodic solid into the
        # project tree as something every molecular calculator would
        # then try to answer about.
        self._document(
            file_menu.addAction("Import Crystal Structure...", self._import_crystal),
            "import_crystal",
        )
        # Its OWN action for the same reason the crystal importer is one:
        # a formulation is not a molecule. It is a NEW rather than an
        # Import because a recipe is stated, not read from a file -- and
        # the three numbers it needs (mass fractions, each component's
        # enthalpy of formation, the loading density) are exactly the
        # ones no file format carries and no estimate is allowed to
        # supply.
        self._document(
            file_menu.addAction("Energetic Formulation...", self._new_formulation),
            "new_formulation",
        )
        self._document(
            file_menu.addAction("Reaction Table...", self._new_reaction),
            "new_reaction",
        )
        self._document(
            file_menu.addAction("Receptor Library...", self._open_receptor_library),
            "receptor_library",
        )
        file_menu.addSeparator()
        self._document(file_menu.addAction("Exit", self.close), "exit")


    def _build_edit_menu(self) -> None:
        """The Edit menu."""
        edit_menu = self._add_top_menu("&Edit")
        undo_action = self._undo_stack.createUndoAction(self, "Undo")
        undo_action.setShortcut("Ctrl+Z")
        redo_action = self._undo_stack.createRedoAction(self, "Redo")
        redo_action.setShortcut("Ctrl+Y")
        edit_menu.addAction(self._document(undo_action, "undo"))
        edit_menu.addAction(self._document(redo_action, "redo"))
        # Copying an identifier and renaming already existed, but ONLY on
        # the Project Explorer's right-click menu, where they were reported
        # as missing entirely -- a narrow dock with two entries gives you
        # very little to right-click, and `itemAt()` returns nothing for the
        # empty space below the list, so the menu simply never appeared.
        # Duplicated here rather than moved: the context menu is the faster
        # route once you know it exists, and the menu bar is how you find
        # out it does.
        edit_menu.addSeparator()
        #: Held on the window at once: `addMenu(title)` returns a Python-owned wrapper, and with only a local the
        #: submenu and its four commands were destroyed by any collection before `_menu_wrappers` existed (found by
        #: naming the dead entries when `ShortcutRegistry.apply` raised "QAction already deleted").
        structure_menu = self._copy_structure_menu = edit_menu.addMenu("Copy Structure As")
        for label, kind, help_key in (
            ("SMILES", "smiles", "copy_smiles"),
            ("InChI", "inchi", "copy_inchi"),
            ("InChIKey", "inchikey", "copy_inchikey"),
            ("Molfile (MDL molblock)", "molfile", "copy_molfile"),
        ):
            action = structure_menu.addAction(label, self._copy_structure_as_action)
            action.setData(kind)
            self._document(action, help_key)

        paste_action = self._document(
            edit_menu.addAction("Paste Structure", self._paste_structure),
            "paste_structure",
        )
        # NOT Ctrl+V. Ketcher owns that inside the drawing canvas for
        # pasting fragments, and stealing it would break in-canvas editing
        # to serve the rarer whole-structure case.
        paste_action.setShortcut("Ctrl+Shift+V")

        edit_menu.addSeparator()
        # Wrapped in a lambda, not passed directly: QAction.triggered emits
        # `checked` (False), which would arrive as the `molecule` argument
        # and read as "a molecule was supplied" everywhere except an
        # `is None` check.
        self._document(
            edit_menu.addAction("Duplicate Molecule", self._duplicate_molecule),
            "duplicate_molecule",
        )
        self._document(
            edit_menu.addAction("Rename Molecule...", self._rename_molecule),
            "rename_molecule",
        )

        edit_menu.addSeparator()
        # Ctrl+, is the preferences key on every platform that has one, and
        # nothing here holds it: no QAction, and none of Ketcher's own
        # hotkeys in the bundled editor (searched, 2026-09-14). Pressed with
        # the focus in the canvas in a driven run, it opened this window
        # (`benchmarks/visual/settings_window.json`).
        settings_action = self._document(
            edit_menu.addAction("Settings...", self._show_settings), "settings"
        )
        settings_action.setShortcut("Ctrl+,")

        # --- Structure -------------------------------------------------------
        #
        # Its own menu, following the reference editor, which separates editing the
        # DOCUMENT (undo, clipboard, which molecule) from operating on the
        # STRUCTURE. These all lived under Edit, where six Ketcher bridges
        # sat between "Redo" and "Copy Structure As" and neither group was
        # easy to find.
        #
        # Every one of these is a real Ketcher toolbar action reached by its
        # stable `data-testid` -- there is no public API for them. Ketcher
        # reports the resulting change through its own `change` event, which
        # already flows back through EditorBackend.edited ->
        # EditStructureCommand -> the undo stack, so no separate command is
        # needed and Ctrl+Z works on all of them.

    def _build_structure_menu(self) -> None:
        """The Structure menu."""
        self._structure_menu = self._add_top_menu("&Structure")
        for label, test_id, help_key in (
            ("Aromatize", "Aromatize button", "aromatize"),
            ("Dearomatize", "Dearomatize button", "dearomatize"),
        ):
            self._add_editor_action(self._structure_menu, label, test_id, help_key)
        self._structure_menu.addSeparator()
        for label, test_id, help_key in (
            ("Layout (Recalculate Coordinates)", "Layout button", "layout"),
            ("Clean Up", "Clean Up button", "clean_up"),
        ):
            self._add_editor_action(self._structure_menu, label, test_id, help_key)
        # **NOT ONE OF KETCHER'S**, which is the whole point and the
        # reason it sits beside them rather than among them. The way back
        # from a drawing adopted out of the 3D viewer has to read the
        # STRUCTURE: Clean Up keeps the projected positions (measured: the
        # z column zeroes and the picture stays an overlapping mess, 7
        # structure warnings) and Layout re-reads the picture, which on
        # that same drawing turned [C@@] into [C@]. See
        # `ChemistryEngine.flat_drawing`.
        self._redraw_flat_action = self._document(
            QAction("Redraw in 2D", self), "redraw_flat"
        )
        self._redraw_flat_action.triggered.connect(self._on_redraw_flat)
        self._structure_menu.addAction(self._redraw_flat_action)
        self._structure_menu.addSeparator()
        self._add_editor_action(
            self._structure_menu,
            "Add/Remove Explicit Hydrogens",
            "Add/Remove explicit hydrogens button",
            "explicit_hydrogens",
        )
        # **ONE QAction, TWO MENUS.** It is also offered under View ▸ 2D
        # Structure Display, which is where it was looked for ("make sure
        # we can see (R/S) (E/Z) in the 2d editor as well... it should at
        # least be on the dropdown view tab"). The same object, so the
        # label, the shortcut and the enabled state cannot drift -- the
        # rule Generate Conformers already follows.
        #
        # **CHECKABLE, and it used to be a one-shot toolbar action.** That
        # is the whole of the reported bug: "if a molecule is changed while
        # the label is turned on, it won't update ... it will only update
        # once the R/S option is clicked again". It reads as a display
        # toggle, so it is one -- see `MoleculeEditorWidget.set_cip_labels`.
        self._cip_action = QAction("Show CIP Stereo Descriptors (R/S, E/Z)", self)
        self._cip_action.setCheckable(True)
        self._document(self._cip_action, "cip_labels")
        self._cip_action.toggled.connect(self._on_cip_labels_toggled)
        self._structure_menu.addAction(self._cip_action)
        self._structure_menu.addSeparator()
        # **CONFORMERS ARE A STRUCTURE OPERATION, not a 3D-viewer one.**
        # Generation lived behind one button inside the 3D viewer, and
        # four separate messages elsewhere told people to go there for it.
        # Here it is where people already look -- and the command palette
        # reads the live QMenuBar, so this QAction IS the palette entry
        # rather than a second route that can drift from it.
        self._document(
            self._structure_menu.addAction(
                "Generate Conformers...", self._generate_conformers
            ),
            "generate_conformers",
        )
        # **THE APPLICATION'S OWN DOOR TO THE NUCLIDE TABLE.** The plan
        # for this branch proposed a Ketcher context-menu entry too; the
        # spike came back negative and the isotope feature must not DEPEND
        # on that injection working, so this exists, needs no change to
        # the editor bundle, and is what the guard checks.
        # **ROTATE 3D HAD NO MENU ENTRY AND NO SHORTCUT.** It existed only
        # as a button on the editor's own bar, so it was reachable only
        # while the 2D Editor tab was showing and discoverable only by
        # noticing it. F7 is the key the reference editor uses for the same gesture.
        #
        # **CHECKABLE, AND MIRRORING THE BUTTON RATHER THAN DUPLICATING
        # IT.** The mode is a state, so an entry that could not show it
        # would be worse than none; but two controls each deciding the
        # state is the drift this file keeps refusing. So the button
        # decides and this follows: `triggered` clicks the button, and the
        # button's own `toggled` sets this. A REFUSAL follows too -- a flat
        # drawing sets the button back and the tick comes back off with it.
        self._rotate_action = QAction("Rotate 3D", self)
        self._rotate_action.setCheckable(True)
        self._rotate_action.setShortcut("F7")
        self._document(self._rotate_action, "rotate_in_3d")
        self._rotate_action.triggered.connect(self._on_rotate_action)
        self._editor.rotation_mode_changed.connect(self._rotate_action.setChecked)
        self._structure_menu.addAction(self._rotate_action)
        self._document(
            self._structure_menu.addAction(
                "Isotopes...", self._show_isotopes_for_selection
            ),
            "isotopes",
        )
        self._structure_menu.addSeparator()
        check_action = self._document(
            self._structure_menu.addAction(
                "Check Structure...", self._show_structure_check_panel
            ),
            "check_structure",
        )
        check_action.setShortcut("Ctrl+Shift+K")
        # Ketcher's own checker, kept and clearly relabelled. It is Indigo's
        # opinion -- the one the CANVAS draws in red -- so it is worth being
        # able to read, and it must not be confused with ours, which
        # disagrees with it deliberately on iron oxides and hypervalent
        # iodine.
        self._add_editor_action(
            self._structure_menu,
            "Check Structure in the Editor (Indigo)...",
            "Check Structure button",
            "check_structure_indigo",
        )
        self._document(
            self._structure_menu.addAction(
                "Peptide Sequence...", self._on_peptide_sequence_action
            ),
            "peptide_sequence",
        )
        library_action = self._document(
            self._structure_menu.addAction(
                "Template Library...", self._on_template_library_action
            ),
            "template_library",
        )
        # Ctrl+T is Ketcher's own template-library gesture while the canvas
        # has focus. Ctrl+Shift+T is free in the application menus.
        library_action.setShortcut("Ctrl+Shift+T")


    def _build_view_menu(self) -> None:
        """The View menu."""
        self._view_menu = self._add_top_menu("&View")
        for dock in self.findChildren(QDockWidget):
            # ONE contract across every dock: "show or hide this panel" is
            # one concept and WHICH panel differs, so `instance_path` is
            # what tells the renderings apart.
            action = dock.toggleViewAction()
            # Batch's visible title is "Project table"; keep the stored shortcut id
            # `panel_visibility:Batch` so a saved binding does not vanish.
            label = "Batch" if dock.objectName() == "Batch" else None
            self._view_menu.addAction(self._document(action, "panel_visibility", label=label))
        self._view_menu.addSeparator()
        reset_layout = self._document(QAction("Reset Panel Layout", self), "reset_panel_layout")
        reset_layout.triggered.connect(self.reset_panel_layout)
        self._view_menu.addAction(reset_layout)
        self._view_menu.addSeparator()
        self._add_theme_menu(self._view_menu)
        self._view_menu.addSeparator()
        structure_display_menu = self._structure_display_menu = self._view_menu.addMenu("2D Structure Display")
        self._add_structure_display_toggle(
            structure_display_menu,
            "Show Carbon Labels",
            "carbonExplicitly",
            True,
            False,
            "show_carbon_labels",
        )
        self._add_structure_display_toggle(
            structure_display_menu,
            "Show Valence (abnormal valence only)",
            "showValence",
            True,
            False,
            "show_valence",
        )
        structure_display_menu.addSeparator()
        self._add_stereo_display_items(structure_display_menu)
        self._add_electron_display_items(structure_display_menu)
        self._add_atom_number_items(structure_display_menu)
        structure_display_menu.addSeparator()
        # These two are real Ketcher toolbar buttons, not render options --
        # "explicit hydrogens" actually adds/removes atoms (confirmed live:
        # ethanol's 3-heavy-atom structure gained 6 real H atoms), and "3D
        # Viewer" opens Ketcher's own Miew dialog for the CURRENT structure
        # (confirmed live, not just for inserted 3D templates) -- see
        # KetcherEditorBackend.trigger_toolbar_action for why these go
        # through Ketcher's own button rather than `set_render_option`
        # (there's no public API for either).
        # The SAME concept as Structure > Add/Remove Explicit Hydrogens,
        # offered here under a second label, so it shares that contract.
        self._add_editor_action(
            structure_display_menu,
            "Toggle Explicit Hydrogens",
            "Add/Remove explicit hydrogens button",
            "explicit_hydrogens",
        )
        self._add_editor_action(
            structure_display_menu,
            "Open 3D Viewer (Miew)...",
            "3D Viewer button",
            "open_3d_viewer_miew",
        )
        self._document(
            structure_display_menu.addAction(
                "Send to 3D Viewer Tab", self._send_to_3d_viewer
            ),
            "send_to_3d_viewer_tab",
        )
        structure_display_menu.addSeparator()
        # NOT a Ketcher render option, unlike the toggles above: the canvas
        # is Ketcher's and cannot be annotated, so this overlays the states
        # on the app's own depiction in the Structure Check panel. Kept in
        # this menu anyway, beside the other structure-display toggles,
        # because that is where somebody looks for it -- the same
        # redundancy Copy SMILES needed.
        oxidation_action = QAction("Show Oxidation States", self)
        oxidation_action.setCheckable(True)
        self._document(oxidation_action, "show_oxidation_states")
        oxidation_action.toggled.connect(self._toggle_oxidation_states)
        structure_display_menu.addAction(oxidation_action)
        self._oxidation_states_action = oxidation_action


    #: The Theme submenu's entries, in the order shown: the stored choice and its words.
    _THEME_CHOICES = (
        (Appearance.SYSTEM, "Follow the System"),
        (Appearance.LIGHT, "Light"),
        (Appearance.DARK, "Dark"),
    )

    def _add_theme_menu(self, menu: QMenu) -> None:
        """View > Theme: the colour scheme, the SAME stored choice as Settings > Appearance.

        The checked entry is the CHOICE, not the look: with "Follow the System" chosen it stays checked
        whether Windows is light or dark. It follows the stored value (`_show_theme_choice`), so a change
        made in Settings moves it, and choosing here moves Settings' combo through the same write.
        """
        # Created WITH its parent and then added, not `menu.addMenu(title)`: that wrapper is Python-owned, so
        # when this returns the submenu's C++ object goes and a caller reading the menu meets "already deleted".
        theme_menu = self._held_submenu(QMenu("Theme", menu))
        menu.addMenu(theme_menu)
        group = self._exclusive_group()
        self._theme_actions: dict[int, QAction] = {}
        for mode, words in self._THEME_CHOICES:
            action = QAction(words, self)
            action.setCheckable(True)
            action.setData(int(mode))
            group.addAction(action)
            self._document(action, "theme_choice", label=f"Theme: {words}")
            # `triggered`, not `toggled`: only a person's choice writes. Setting the check from the stored
            # value (below) fires `toggled` and would write the value straight back.
            action.triggered.connect(self._on_theme_chosen)
            theme_menu.addAction(action)
            self._theme_actions[int(mode)] = action
        self._show_theme_choice()

    def _show_theme_choice(self) -> None:
        """Check the entry for the stored choice, writing nothing."""
        mode = appearance_from_stored(self._settings.preference(APPEARANCE))
        self._theme_actions[int(mode)].setChecked(True)

    def _on_theme_chosen(self, _checked: bool = False) -> None:
        action = self.sender()
        if action is None:
            return
        self._settings.set_preference(APPEARANCE, int(action.data()))

    def _build_tools_menu(self) -> None:
        """The Tools menu."""
        tools_menu = self._add_top_menu("&Tools")
        # The way to ask, in any mode, and the only way in "only when I ask". Enabled
        # while an edit is waiting to be recalculated (`RecalcScheduler.pending_changed`).
        self._recalculate_action = tools_menu.addAction("Recalculate Now", self._on_recalculate_now)
        self._recalculate_action.setShortcut("F5")
        self._recalculate_action.setEnabled(False)
        self._document(self._recalculate_action, "recalculate_now")
        tools_menu.addSeparator()
        # Before the reference tools: this is the way into the calculators for somebody who
        # knows the question and not the section, which makes it the one a newcomer wants.
        self._document(
            tools_menu.addAction("Run Calculators by Goal...", self._on_goal_wizard_action),
            "goal_wizard",
        )
        self._document(
            tools_menu.addAction("Lewis Acid-Base Pairing...", self._on_lewis_pairing_action),
            "lewis_pairing",
        )
        self._document(
            tools_menu.addAction("Salt Composition...", self._on_salt_composition_action),
            "salt_composition",
        )
        self._document(
            tools_menu.addAction("Solution Calculator...", self._on_solution_calculator_action),
            "solution_calculator",
        )
        self._document(
            tools_menu.addAction("Series Analysis...", self._on_series_action),
            "series_analysis",
        )
        self._document(
            tools_menu.addAction("Derived Scores...", self._on_scores_action),
            "derived_scores",
        )
        # The same door as the 3D viewer's "ORCA optimize" button, from the menu: an ORCA optimization used to be
        # reachable from the Quantum Chemistry panel alone, which is the kind of one-place-only option that goes
        # unfound. It sets the panel up and starts nothing.
        self._document(
            tools_menu.addAction("ORCA Geometry Optimization...", self._on_orca_optimize_action),
            "orca_optimize",
        )
        self._document(
            tools_menu.addAction("Periodic Table...", self._show_periodic_table),
            "periodic_table",
        )
        # Beside the periodic table because that is where somebody goes
        # asking what a thing is MADE of. It is deliberately a leaf: no
        # composed particle reaches a molecule, a property or a report --
        # see `domain/particle.py` for why that is stated rather than
        # apologised for.
        self._document(
            tools_menu.addAction("Quarks and Hadrons...", self._show_particle_editor),
            "particle_editor",
        )
        self._document(
            tools_menu.addAction(
                "Identify Structure Online...", self._identify_structure
            ),
            "identify_structure",
        )
        # THE ONLY DOOR THIS FEATURE HAS OTHERWISE IS A BUTTON INSIDE THE
        # BATCH PANEL, which means it is in no menu and therefore in no
        # palette either -- the palette indexes panels, calculators and
        # the menu bar, and this is none of the three. Measured before
        # this line existed: searching "screening" or "virtual" returned
        # NOTHING, so a whole feature was reachable only by knowing where
        # it already was. `_show_virtual_screening` opens the same dialog
        # the Batch panel's button does; the button stays, because that is
        # where somebody with a table in front of them will reach for it.
        self._document(
            tools_menu.addAction("Virtual Screening...", self._show_virtual_screening),
            "virtual_screening",
        )
        self._document(
            tools_menu.addAction(
                "External Tools...", self._show_external_tools_dialog
            ),
            "external_tools",
        )


    def _build_plugins_menu(self) -> None:
        """The Plugins menu."""
        self._plugins_menu = self._add_top_menu("&Plugins")
        self._document(
            self._plugins_menu.addAction("Reload Plugins", self._reload_plugins),
            "reload_plugins",
        )
        self._document(
            self._plugins_menu.addAction(
                "Open Project Plugins Folder", self._open_project_plugins_folder
            ),
            "open_project_plugins_folder",
        )
        self._document(
            self._plugins_menu.addAction(
                "Open User Plugins Folder", self._open_user_plugins_folder
            ),
            "open_user_plugins_folder",
        )
        self._plugins_menu.addSeparator()
        self._installed_plugins_menu = self._plugins_menu.addMenu("Installed Plugins")
        self._plugins_menu.addSeparator()
        # Plugin-contributed menu entries (via context.menus.register(...))
        # are appended directly to this menu, below the separator above.


    def _build_help_menu(self) -> None:
        """The Help menu."""
        help_menu = self._add_top_menu("&Help")
        # F1 is the conventional key, and it opens help for whichever panel
        # is in front rather than a table of contents -- the question being
        # asked is almost always about the thing currently on screen.
        contents_action = self._document(
            help_menu.addAction("Help for the Current Panel", self._show_help),
            "help_current_panel",
        )
        contents_action.setShortcut("F1")
        for label, key in (
            ("User Guide", "projects"),
            ("Getting Started", "where-data-lives"),
            ("Scientific Limitations", "limits-nmr"),
        ):
            # ONE contract for the three: "open the manual at this topic"
            # is one concept and WHICH topic differs.
            topic_action = help_menu.addAction(label, self._show_help_action)
            topic_action.setData(key)
            self._document(topic_action, "help_topic")
        help_menu.addSeparator()
        self._document(
            help_menu.addAction("Open Log Folder", self._open_log_folder),
            "open_log_folder",
        )
        self._document(
            help_menu.addAction("About OpenChem Studio", self._show_about), "about"
        )

        self._show_tooltips_in_menus()

    def _show_tooltips_in_menus(self) -> None:
        """Let a menu entry's help contract actually reach the user.

        **`QMenu.toolTipsVisible()` IS FALSE BY DEFAULT**, so a `QAction`
        can carry a perfectly good tooltip that Qt never shows. Measured
        on the real window when the menu contracts landed: all seven
        top-level menus answered False, which would have made 71 freshly
        written contracts invisible to anybody hovering an entry --
        documented, queryable through `tools/list_tooltips.py`, passing
        the coverage guard, and dead on the screen.

        The contract layer's whole claim is that a tooltip is one
        RENDERING of a declared meaning. A rendering that never renders
        does not honour it.

        Walked from the menu bar rather than set at each `addMenu` call:
        submenus are created in several places, a plugin can contribute
        one, and a rule applied at one call site is a rule the next
        author has to remember.
        """
        for menu in self.menuBar().findChildren(QMenu):
            menu.setToolTipsVisible(True)

    # --- menu plumbing -------------------------------------------------------
    #
    # EVERY MENU ACTION CONNECTS A BOUND METHOD, NEVER A LAMBDA THAT
    # CAPTURES `self`. PySide6 holds a connected plain callable strongly and
    # a QObject's bound method weakly, so the lambda form rooted this window
    # for the life of the process -- past refcounting and past the cyclic
    # collector. Whatever the action needs to know travels on the QAction
    # itself, via `setData`, and comes back through `sender()`.
    #
    # Two facts worth having, both measured here rather than assumed,
    # because the file used to say the opposite of the first one:
    #
    #   menu.addAction(label, callable)   calls it with NO arguments,
    #                                     whatever its signature
    #   action.triggered.connect(callable) passes `checked`
    #
    # So a handler reached through `addAction` keeps its own defaults --
    # `_duplicate_molecule(molecule=None)` really does receive None -- and
    # only the `toggled`/`triggered` connections below have to take the bool.

    def _document(self, action: QAction, key: str, label: str | None = None) -> QAction:
        """Attach the menu contract named by `key` and return the action.

        `label` names the command on the Keyboard page where the action's own text is too bare.

        Returns it so a caller can keep chaining -- `setData`, a shortcut,
        or offering the SAME action from a second menu.

        Also where a command becomes rebindable: the key that documents an action is the
        stable name the Keyboard page and the stored shortcut use, so registering it here
        means a menu entry cannot exist without being one.
        """
        apply_help_tooltip(action, MENU_HELP[key])
        self._shortcuts.track(key, action, label)
        return action

    def _add_editor_action(
        self, menu: QMenu, label: str, test_id: str, help_key: str
    ) -> QAction:
        """One of Ketcher's own toolbar buttons, by its stable `data-testid`.

        There is no public API for these; `trigger_toolbar_action` clicks
        the real button. Ketcher reports the resulting change through its
        normal `change` event, which already reaches the undo stack.

        Returns the action so a caller can offer the SAME one from a
        second menu -- one identity rather than two routes that can drift.
        """
        action = menu.addAction(label, self._trigger_editor_action)
        action.setData(test_id)
        return self._document(action, help_key)

    def _trigger_editor_action(self) -> None:
        action = self.sender()
        if action is not None:
            self._editor.trigger_toolbar_action(action.data())

    def _copy_structure_as_action(self) -> None:
        action = self.sender()
        if action is not None:
            self._copy_structure_as(action.data())

    def _show_help_action(self) -> None:
        action = self.sender()
        if action is not None:
            self._show_help(action.data())

    def _open_project_plugins_folder(self) -> None:
        self._open_plugins_folder(project=True)

    def _open_user_plugins_folder(self) -> None:
        self._open_plugins_folder(project=False)

    def _on_render_option_toggled(self, checked: bool) -> None:
        """`toggled` DOES pass the bool, unlike `addAction`."""
        action = self.sender()
        if action is None:
            return
        option_name, checked_value, unchecked_value = action.data()
        self._editor.set_render_option(option_name, checked_value if checked else unchecked_value)

    def _on_plugin_enabled_toggled(self, checked: bool) -> None:
        action = self.sender()
        if action is not None:
            self._plugin_manager.set_enabled(action.data(), checked)

    #: What each `stereoLabelStyle` value does, measured against the real
    #: vendored bundle rather than read off the enum name. On a molecule
    #: with one ABS group and one AND group, showing the per-centre tags:
    #:
    #:     Off       nothing
    #:     On        abs, &1
    #:     Classic   abs, &1        -- but NOTHING when there is one group
    #:     Iupac     &1             -- drops the tag the ABS flag repeats
    #:
    #: So the four are genuinely distinct and each is offered. Ketcher's
    #: own Settings dialog names them "IUPAC style / Classic / On / Off";
    #: the names here keep that word so the two agree, and add what it
    #: does so the choice is not a guess.
    _STEREO_LABEL_STYLES = (
        ("IUPAC style — only when it adds information", "Iupac",
         "stereo_label_style_iupac"),
        ("Classic — hidden when the molecule has one group", "Classic",
         "stereo_label_style_classic"),
        ("On — always", "On", "stereo_label_style_on"),
        ("Off — never", "Off", "stereo_label_style_off"),
    )

    def _add_stereo_display_items(self, menu: QMenu) -> None:
        """Stereochemistry on the canvas, as three separate things.

        **THEY ARE NOT ONE FEATURE, and the plan for this assumed they
        were.** It expected `showStereoFlags` and `stereoLabelStyle` to
        display R/S and E/Z. Measured against the real bundle across a
        matrix of an R centre, an S centre, an unspecified centre, E, Z,
        an unspecified alkene and a molecule with both: **no value of
        either option renders a single R, S, E or Z.** They govern
        enhanced-stereo GROUPS -- the `ABS` / `AND Enantiomer` / `Mixed`
        caption and the per-centre `abs` / `&1` / `or1` tags.

        R/S and E/Z come from a CIP calculation instead, and appear as
        `(R)`, `(S)`, `(E)`, `(Z)` -- identically under all four label
        styles. An unspecified centre gets no label under any combination,
        which is the important negative: nothing invents an assignment.

        So this offers three separate things rather than one "show stereo
        labels" toggle that would have driven the wrong setting.

        **The descriptors are a TOGGLE and the other two are render
        options, which is not the same kind of control.** A render option
        is Ketcher's and re-renders itself; the descriptors are calculated
        annotation state and something has to recompute them when the
        structure changes. That is what `set_cip_labels` is for, and its
        absence is what made them go stale after every edit.
        """
        # The same QAction the Structure menu carries, not a copy.
        menu.addAction(self._cip_action)
        self._cip_action.setStatusTip(
            "Label stereocentres (R/S) and double bonds (E/Z) on the canvas. "
            "Recomputed whenever the structure changes; turning it off "
            "clears the labels."
        )
        self._add_structure_display_toggle(
            menu,
            "Show Stereo Flags (ABS / AND / Mixed)",
            "showStereoFlags",
            True,
            False,
            "show_stereo_flags",
        )
        #: Held on the window: `addMenu` returns a Python-owned wrapper, and
        #: a local is collected (with the four style actions) before
        #: `_menu_wrappers` exists — the same leak as Copy Structure As.
        style_menu = self._stereo_group_labels_menu = menu.addMenu(
            "Stereo Group Labels (abs, &&1, or1)"
        )
        group = QActionGroup(self)
        group.setExclusive(True)
        for label, value, help_key in self._STEREO_LABEL_STYLES:
            action = self._document(QAction(label, self), help_key)
            action.setCheckable(True)
            action.setData(value)
            # Ketcher's own default, read from the bundle's settings
            # schema -- so the menu opens agreeing with the canvas
            # instead of claiming a setting nobody applied.
            action.setChecked(value == "Iupac")
            action.triggered.connect(self._on_stereo_label_style_chosen)
            group.addAction(action)
            style_menu.addAction(action)

    #: The Electron Display modes: what the CANVAS overlay can be set to.
    #:
    #: **This was three, and Full Lewis was the disabled third.** It is now
    #: a live feature and has left this table, because it is not a canvas
    #: mode at all -- it opens its own window. Keeping it here would have
    #: meant a radio item that checks itself, opens a dialog and then has
    #: to un-check itself, which is a control lying about what kind of
    #: thing it is. See `_show_lewis_diagram` below.
    _ELECTRON_MODES = (
        ("Off", "off", "electron_display_off"),
        ("Lone pairs", "pairs", "electron_display_lone_pairs"),
    )

    def _add_electron_display_items(self, menu: QMenu) -> None:
        """Lone pairs on the canvas, which Ketcher itself cannot draw.

        `lonePair` appears ZERO times in the vendored bundle, and its only
        annotation surfaces -- text objects and data S-groups -- are
        written into the molfile, so either would make the dots part of
        the molecule. These are drawn in an overlay OpenChem owns; see
        `tools/ketcher-host/src/main.jsx`.

        **There is no formal-charge entry**, because Ketcher already draws
        the charge into the atom label -- measured, `C[NH3+]` renders
        `C H 3 N H 3 +`. A second charge beside its own would be the "two
        of everything" failure this project keeps removing.
        """
        electron_menu = self._electron_display_menu = menu.addMenu("Electron Display")
        group = QActionGroup(self)
        group.setExclusive(True)
        for label, mode, help_key in self._ELECTRON_MODES:
            action = self._document(QAction(label, self), help_key)
            action.setCheckable(True)
            action.setData(mode)
            action.setChecked(mode == "off")
            action.triggered.connect(self._on_electron_mode_chosen)
            group.addAction(action)
            electron_menu.addAction(action)

        # **NOT IN THAT RADIO GROUP, and the restructure is deliberate.**
        # Full Lewis shipped as a third, disabled mode when it was going
        # to be a third way of drawing on the canvas. It is not: Ketcher
        # cannot hide its bond lines, so a true electron-dot structure
        # needs its own renderer and its own window. A radio item that
        # opens a dialog and then un-checks itself is a control that lies
        # about what kind of thing it is.
        lewis = self._document(
            menu.addAction("Full Lewis Structure...", self._show_lewis_diagram),
            "full_lewis",
        )
        lewis.setStatusTip(
            "Every electron pair as dots, with explicit hydrogens, in its own window."
        )

    #: The Atom Numbers modes, taken from `chem.atom_numbering`, so the
    #: menu cannot offer a mode the computation does not implement.
    _ATOM_NUMBER_MODES = (
        ("Off", "off", "atom_numbers_off"),
        ("Drawing atom numbers", "index", "atom_numbers_index"),
        ("IUPAC locants", "locants", "atom_numbers_locants"),
    )

    def _add_atom_number_items(self, menu: QMenu) -> None:
        """Numbers beside the atoms, which Ketcher itself cannot draw usefully.

        Its `showAtomIds` debug option draws POOL IDS -- 0-based, and a
        different index space from the one every other part of this
        application speaks, so a number from it does not match the Atom
        Inspector's row. These are drawn in the overlay OpenChem owns, from
        labels Python computes.

        TWO MODES BECAUSE THEY ARE TWO CLAIMS. "Drawing atom numbers" is the
        atom's position in the drawing (what the reference editor shows, and what a
        chemist counts along a chain with); "IUPAC locants" is the naming
        engine's numbering, which is a chemical claim and covers only the
        atoms it can name -- the status bar says how many. The first is
        deliberately not called an index: it follows the molfile, so it is
        not a stable id.
        """
        number_menu = self._held_submenu(QMenu("Atom Numbers", menu))  # parented, then added, and held: see `_held_submenu`
        menu.addMenu(number_menu)
        group = self._exclusive_group()
        for label, mode, help_key in self._ATOM_NUMBER_MODES:
            action = self._document(QAction(label, self), help_key)
            action.setCheckable(True)
            action.setData(mode)
            action.setChecked(mode == "off")
            action.triggered.connect(self._on_atom_number_mode_chosen)
            group.addAction(action)
            number_menu.addAction(action)

    def _on_atom_number_mode_chosen(self, checked: bool) -> None:
        action = self.sender()
        if action is None or not checked:
            return
        self._editor.set_atom_number_mode(action.data())

    def _on_atom_number_status(self, message: str) -> None:
        """What the numbering covers, in the status bar.

        Shown rather than swallowed because two of its states draw NOTHING
        on the canvas and mean different things: a structure the engine
        numbers no atom of (a retained name) and a structure it could not
        read at all.
        """
        if message:
            self.statusBar().showMessage(message, 15000)

    def _on_electron_mode_chosen(self, checked: bool) -> None:
        action = self.sender()
        if action is None or not checked:
            return
        self._editor.set_electron_mode(action.data())

    def _show_lewis_diagram(self) -> None:
        """Open a Lewis structure for the selected molecule.

        A SNAPSHOT: the dialog is handed the molblock as it is now and
        never follows the editor afterwards. That is why the structure
        revision goes with it -- so the window can say what it is of.
        """
        from openchem.ui.dialogs.lewis_diagram_dialog import LewisDiagramDialog

        molecule = self._current_molecule()
        if molecule is None:
            QMessageBox.information(
                self, "Full Lewis Structure", "Select a molecule first."
            )
            return
        dialog = LewisDiagramDialog(
            molecule.molblock,
            display_name=molecule.display_name,
            structure_revision=self._services.structure_check_service.current_version(
                molecule.uuid
            ),
            parent=self,
        )
        dialog.exec()

    def _on_edit_rejected(self, message: str) -> None:
        """Say that the drawing on the canvas is not the molecule's structure, and keep saying it.

        **NO TIMEOUT, on purpose:** a reason that fades leaves a canvas and a model that disagree with
        nothing to explain it. It is replaced by the next message and taken down (an empty string)
        when a drawing is applied again. Also logged, so it is in the console after the bar moves on.
        """
        if message:
            logger.warning("Canvas drawing not applied: %s", message)
            self.statusBar().showMessage(message)
        else:
            self.statusBar().clearMessage()

    def _on_electron_status(self, message: str) -> None:
        """Say what the dots cannot.

        **Two states draw nothing and mean different things.** An ammonium
        nitrogen has no lone pair, which is an answer; ferrocene's
        analysis declined, which is not. Silence for the second would
        report it as the first. Nothing is said when there ARE dots -- they
        are on screen, and prose repeating them is noise.
        """
        if message:
            self.statusBar().showMessage(message, 15000)

    def _on_cip_labels_toggled(self, checked: bool) -> None:
        """The descriptors are the EDITOR's state, not the window's.

        Held there so every route into a new structure recomputes them
        without this window having to notice -- the same split
        `_on_electron_mode_chosen` already makes.

        **The app owns `atom.cip` / `bond.cip` while this is on**, and
        switching it off clears them. Nothing supplies CIP on import today
        (a V2000 molfile carries none), but a `.ket` import would, and the
        ownership should not be left ambiguous.
        """
        self._editor.set_cip_labels(checked)

    def _on_stereo_label_style_chosen(self, checked: bool) -> None:
        action = self.sender()
        if action is not None and checked:
            self._editor.set_render_option("stereoLabelStyle", action.data())

    def _add_structure_display_toggle(
        self,
        menu: QMenu,
        label: str,
        option_name: str,
        checked_value: object,
        unchecked_value: object,
        help_key: str,
    ) -> None:
        """Proxies one of Ketcher's own confirmed-live render options
        (`ketcher.editor.render.options` -- see KetcherEditorBackend.
        set_render_option) into a checkable View menu action, so it's
        reachable from the app's own menu chrome instead of only Ketcher's
        in-canvas UI. Fire-and-forget like the rest of the editor bridge --
        Ketcher applies the option and re-renders immediately, no
        confirmation round-trip.
        """
        action = QAction(label, self)
        action.setCheckable(True)
        action.setData((option_name, checked_value, unchecked_value))
        self._document(action, help_key)
        action.toggled.connect(self._on_render_option_toggled)
        menu.addAction(action)

    # --- project lifecycle --------------------------------------------------

    def _confirm_discarding_unsaved_changes(self) -> bool:
        """True if it is safe to throw away the current project.

        New Project, Open Project and quitting all replaced or dropped the
        session with no prompt at all, so unsaved work went silently. The
        session has tracked a dirty flag the whole time; nothing asked it.

        Save routes through the normal Save Project path, which prompts for
        a location and can itself be cancelled -- so its result is what
        decides, not the fact that the button was pressed.
        """
        if self._session.project is None or not self._session.is_dirty:
            return True
        choice = QMessageBox.warning(
            self,
            "Unsaved changes",
            f"'{self._session.project.name}' has unsaved changes.",
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )
        if choice == QMessageBox.StandardButton.Discard:
            # Deliberately thrown away, so there is nothing to recover.
            self._settle_recovery()
            return True
        if choice == QMessageBox.StandardButton.Save:
            return self._save_project()
        return False

    def _new_project(self) -> None:
        if not self._confirm_discarding_unsaved_changes():
            return
        self._set_project(ProjectModel(name="Untitled project"))

    def _set_project(
        self,
        project: ProjectModel,
        results: SessionResultStore | None = None,
        qc_runs: QuantumChemistryRunStore | None = None,
        recipe_runs: RecipeRunStore | None = None,
        derived_scores: ScoreDefinitionStore | None = None,
        synthesis_plans: SynthesisPlanStore | None = None,
        property_executions: PropertyExecutionStore | None = None,
    ) -> None:
        # THE UNDO STACK BELONGS TO THE DOCUMENT, and every command holds a
        # direct reference to the project it was built against. Without
        # this, opening a second project left the first one's commands
        # undoable: measured, three Ctrl+Z presses after File > New Project
        # walked back into the PREVIOUS project and emptied it, from
        # ['New molecule', 'A-one', 'A-two'] to [], while the Project
        # Explorer showed the new one and nothing appeared to happen.
        self._undo_stack.clear()
        # A different document has no file yet; Open and recovery set it again right after this call.
        self._project_path = ""
        self._session.set_project(project)
        # THE RESULT STORE BELONGS TO THE DOCUMENT TOO, for the same reason,
        # and it is replaced BEFORE any panel is told: a panel may select a
        # molecule, and that selection has to find this project's results.
        if self._services.result_store_service is not None:
            self._services.result_store_service.set_project(
                project, results, qc_runs, recipe_runs, property_executions,
            )
        # The score definitions are swapped on the same call, for the same reason.
        if self._services.score_service is not None:
            self._services.score_service.set_project(project, derived_scores)
        # The synthesis plans the same: the planning service holds one project's plans at a time, and a plan read from a file is checked before it is shown.
        if self._services.synthesis_planning_service is not None:
            self._services.synthesis_planning_service.set_project(project, synthesis_plans)
        self._project_explorer.set_project(project)
        self._docking_panel.set_project(project)
        self._quantum_chemistry_panel.set_project(project)
        self._property_panel.set_project(project)
        self._alignment_panel.set_project(project)
        self._interactions_panel.set_project(project)
        self._atom_inspector_panel.set_project(project)
        self._comparison_panel.set_project(project)
        self._batch_panel.set_project(project)
        self.setWindowTitle(f"OpenChem Studio - {project.name}")
        if not project.molecules:
            # A brand-new (or loaded-but-empty) project has nothing selected,
            # so the 2D editor's target molecule stays None and every edit is
            # silently discarded (MoleculeEditorWidget._on_editor_edited bails
            # when self._molecule is None) until the user does File > New
            # Molecule by hand. Auto-create one so drawing works immediately.
            self._new_molecule()
        # Cleared AFTER the auto-create, which itself marks the session
        # dirty. A project the user has not touched yet must not prompt
        # "you have unsaved changes" the moment they open the next one.
        if self._lewis_pairing is not None:
            self._lewis_pairing.refresh()
        if self._salt_composition is not None:
            self._salt_composition.refresh()
        self._refresh_scores_dialog()
        self._session.mark_clean()
        # After panels have the project and after the clean mark: a cap that
        # drops history from the loaded file can then leave the session dirty.
        if self._services.result_store_service is not None:
            self._services.result_store_service.trim_historical_property_executions()

    def _open_project(self) -> None:
        if not self._confirm_discarding_unsaved_changes():
            return
        path_str, _ = QFileDialog.getOpenFileName(
            self,
            "Open Project",
            dialog_start_directory(self._settings, "project"),
            filter="OpenChem Project (*.ocsproj)",
        )
        if not path_str:
            return
        remember_chosen_path(self._settings, "project", path_str)
        self.open_project_file(Path(path_str))

    def open_project_file(self, path: Path) -> None:
        """Open a project from a path already chosen: the file dialog's answer, or one handed to
        the program on its command line (double-clicking a `.ocsproj`). The caller has dealt with
        unsaved changes; a freshly started program has none."""
        try:
            document = self._services.project_service.load_document(path)
        except Exception as exc:  # noqa: BLE001 - any unreadable file is reported, and the open project stays
            logger.exception("Could not open %s", path)
            QMessageBox.critical(self, "Could not open the project", f"{path}\n\n{exc}")
            return
        self._set_project(
            document.project, document.results, document.qc_runs, document.recipe_runs, document.derived_scores,
            document.synthesis_plans, document.property_executions,
        )
        self._project_path = str(path)

    def _save_project(self) -> bool:
        """Save to the file this project already has; ask for one only when it has none.

        A project has a file once it was opened from one or saved to one (`_project_path`, cleared by
        `_set_project`, so a new project never inherits the last one's). If that file's folder is gone
        the person is asked where to put it rather than shown an error.

        True when the project reached disk. Reports its outcome because
        `_confirm_discarding_unsaved_changes` offers Save as the way out of
        losing work, and a save the user cancelled at the file dialog must NOT
        then be treated as permission to discard.
        """
        if self._session.project is None:
            return False
        known = getattr(self, "_project_path", "")
        if known and Path(known).parent.is_dir():
            return self._save_or_report(Path(known))
        return self._save_project_as()

    def _save_project_as(self) -> bool:
        """Always ask where to save, offering the current file's name and folder first.

        True when the project reached disk (False if the person cancelled or the write failed)."""
        if self._session.project is None:
            return False
        known = getattr(self, "_project_path", "")
        # The file's own name, in the remembered project folder (which Save and Save As both record, so
        # it is the current file's folder unless something else moved it).
        name = Path(known).stem if known else self._session.project.name
        path_str, _ = QFileDialog.getSaveFileName(
            self,
            "Save Project As",
            suggested_save_path(self._settings, "project", name, ".ocsproj"),
            filter="OpenChem Project (*.ocsproj)",
        )
        if not path_str:
            return False
        remember_chosen_path(self._settings, "project", path_str)
        if not path_str.endswith(".ocsproj"):
            path_str += ".ocsproj"
        return self._save_or_report(Path(path_str))

    def _save_or_report(self, path: Path) -> bool:
        """`save_project_to` for a person: a failure is shown, and answered as False, so that close,
        New and Open do not go on over work that is not on disk."""
        try:
            self.save_project_to(path)
        except Exception as exc:  # noqa: BLE001 - whatever stopped the write, the work must be kept
            logger.exception("Could not save the project to %s", path)
            QMessageBox.critical(
                self,
                "Project not saved",
                f"The project was not saved to\n{path}\n\n{exc}\n\nIt is still open and unsaved. "
                "Try Save Project As with another folder.",
            )
            return False
        return True

    def save_project_to(self, path: Path) -> None:
        """Write the project, with its retained results, to `path`.

        Everything Save does after the file dialog, so a scripted run saves
        with the same results the menu does.

        **Raises when the write fails, and changes nothing then.** It is not a
        `QUndoCommand`: PySide prints an exception raised in `redo()` and
        carries on, so a failed write was marked clean and its recovery copy
        deleted. A push also discarded the redo history.
        """
        results, fingerprints, qc_runs, recipe_runs = self._current_results()
        self._services.project_service.save(
            self._session.project, path, results, fingerprints, qc_runs, recipe_runs, self._current_scores(),
            self._current_plans(), self._current_property_executions(),
        )
        self._session.mark_clean()
        self._project_path = str(path)
        self._settle_recovery()

    # --- recovery -------------------------------------------------------------

    def enable_recovery(self, recovery_service, delay_ms: int | None = None) -> None:
        """Keep a recovery copy of unsaved work. OFF unless this is called.

        **OFF BY DEFAULT, AND THAT IS A SAFETY PROPERTY.** The copy is written
        under the configured data root, and the test suite does not isolate
        that root -- so a window that wrote recovery files on its own would
        fill a developer's real data directory from every test that marks a
        session dirty, and a later launch would offer to "recover" them.
        `main.py` turns it on for the real application only.

        Debounced: every change restarts the timer, so a burst of edits is
        one write. The generation is read when the write FIRES, and the
        service drops it if a Save or Discard advanced it in between.

        Whether copies are written, and how long after a change, are the
        Recovery settings, read when a write is scheduled and again when it
        fires -- so a change applies from the next edit, and turning copies
        off also stops one already queued. An explicit `delay_ms` fixes the
        delay instead, for a test that cannot wait seconds.
        """
        self._recovery_service = recovery_service
        self._recovery_delay_ms = delay_ms
        self._recovery_timer = QTimer(self)
        self._recovery_timer.setSingleShot(True)
        self._recovery_timer.setInterval(
            delay_ms if delay_ms is not None else self._settings.preference(RECOVERY_DELAY_SECONDS) * 1000
        )
        self._recovery_timer.timeout.connect(self._write_recovery)
        self._undo_stack.indexChanged.connect(self._schedule_recovery)

    def _schedule_recovery(self, *_args) -> None:
        service = getattr(self, "_recovery_service", None)
        if service is None:
            return
        if not self._settings.preference(RECOVERY_ENABLED):
            self._recovery_timer.stop()
            return
        if self._recovery_delay_ms is None:
            self._recovery_timer.setInterval(self._settings.preference(RECOVERY_DELAY_SECONDS) * 1000)
        self._recovery_generation = service.generation
        self._recovery_timer.start()

    def _write_recovery(self) -> None:
        service = getattr(self, "_recovery_service", None)
        project = self._session.project
        if service is None or project is None or not self._session.is_dirty:
            return
        if not self._settings.preference(RECOVERY_ENABLED):
            return
        results, fingerprints, qc_runs, recipe_runs = self._current_results()
        try:
            service.write(
                project, results, fingerprints,
                getattr(self, "_recovery_generation", service.generation),
                source_path=getattr(self, "_project_path", ""),
                qc_runs=qc_runs,
                recipe_runs=recipe_runs,
                derived_scores=self._current_scores(),
                synthesis_plans=self._current_plans(),
                property_executions=self._current_property_executions(),
            )
        except Exception:  # noqa: BLE001 - a recovery copy must never interrupt work
            logger.exception("Could not write a recovery copy of %s", project.uuid)

    def _settle_recovery(self) -> None:
        service = getattr(self, "_recovery_service", None)
        if service is None or self._session.project is None:
            return
        if getattr(self, "_recovery_timer", None) is not None:
            self._recovery_timer.stop()
        try:
            service.settle(self._session.project.uuid)
        except OSError:
            logger.exception("Could not remove the recovery copy of %s", self._session.project.uuid)

    def offer_recovery(self) -> bool:
        """At launch, offer the newest recovery copy. True if one was taken.

        Called by `main.py` once the window is on screen, never from the
        constructor: it asks a modal question, and a window being built by a
        test or a drive script must not stop to ask anybody anything.
        """
        service = getattr(self, "_recovery_service", None)
        if service is None:
            return False
        candidates = service.candidates()
        if not candidates:
            return False
        newest = candidates[0]
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(newest.written_at))
        where = f"\nLast saved to: {newest.source_path}" if newest.source_path else "\nNever saved."
        choice = QMessageBox.question(
            self,
            "Recover unsaved work",
            f"'{newest.project_name}' ({newest.molecule_count} molecule(s)) has unsaved work "
            f"from {when}, including any calculation results.{where}\n\nRecover it?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if choice != QMessageBox.StandardButton.Yes:
            service.discard(newest)
            return False
        document = service.load(newest)
        self._set_project(
            document.project, document.results, document.qc_runs, document.recipe_runs, document.derived_scores,
            document.synthesis_plans, document.property_executions,
        )
        self._project_path = newest.source_path
        # Recovered work is unsaved by definition; keep the copy until it is.
        self._session.mark_dirty()
        return True

    # --- molecule lifecycle --------------------------------------------------

    def _new_molecule(self) -> None:
        project = self._session.project
        name = project.unique_molecule_name("New molecule") if project is not None else "New molecule"
        self.add_molecule(MoleculeModel(display_name=name))

    def add_molecule(self, molecule: MoleculeModel) -> None:
        if self._session.project is None:
            logger.warning("add_molecule called with no project open; ignoring")
            return
        command = AddMoleculeCommand(self._session.project, molecule, self._services.event_bus)
        self._undo_stack.push(command)
        self._project_explorer.refresh()
        self._refresh_molecule_combos()
        self._services.event_bus.publish(MoleculeSelected(molecule_uuid=molecule.uuid))

    def _add_generated_structure(self, molblock: str, label: str) -> None:
        """Take a structure a calculator generated -- a chosen
        stereoisomer, tautomer or resonance form -- into the project as a
        real molecule.

        Routed through `add_molecule` so it lands on the undo stack and
        selects the new molecule, exactly like importing one. The label
        the generator gave the entry becomes the display name, since
        "Isomer 3 (S,R)" is more use in the explorer than "Molecule 7".
        """
        molecule = MoleculeModel(display_name=label or "Generated structure")
        try:
            self._services.chemistry_engine.set_structure_from_molblock(molecule, molblock)
        except Exception:  # noqa: BLE001 - report, never crash the dialog that called in
            logger.exception("Could not add generated structure %r to the project", label)
            return
        self.add_molecule(molecule)
        # **SHOWN, NOT MERELY SELECTED.** `add_molecule` publishes
        # `MoleculeSelected`, which loads the canvas -- but leaves whoever
        # pressed the button on whatever tab they were on, which for a
        # control now labelled "Send to 2D Editor" would be the
        # navigation-claims-one-thing problem the panel rail exists to
        # avoid. Same reason `_adopt_conformer` reveals it.
        self._center_tabs.setCurrentWidget(self._editor)

    def _import_molecule(self) -> None:
        if self._session.project is None:
            return
        path_str, _ = QFileDialog.getOpenFileName(
            self,
            "Import Molecule",
            dialog_start_directory(self._settings, "molecule"),
            filter="Molecule files (*.mol *.sdf *.smi *.smiles *.inchi *.mol2 *.pdb *.xyz *.cml)",
        )
        if not path_str:
            return
        remember_chosen_path(self._settings, "molecule", path_str)
        try:
            command = ImportMoleculeCommand(
                self._services.import_service, self._session.project, Path(path_str), self._services.event_bus
            )
            self._undo_stack.push(command)
        except Exception as exc:  # noqa: BLE001 - surface to the user, don't crash the app
            logger.exception("Import failed")
            QMessageBox.critical(self, "Import failed", str(exc))
        self._project_explorer.refresh()
        self._refresh_molecule_combos()

    def _import_crystal(self) -> None:
        """Read a CIF, draw its unit cell, report it, and KEEP it.

        It joins the project as a `CrystalModel` in `project.crystals` --
        its own list, never `molecules`, because everything that iterates
        that list is a molecular calculator and would be handed something
        it cannot honestly answer about. Applicability is declared per
        calculator now (`CalculatorDefinition.applies_to`) rather than
        depending on a crystal simply never being reachable.
        """
        from openchem.chem.cif import CifError, read_cif
        from openchem.chem.crystal_analysis import scene_for
        from openchem.chem.crystal_report import build_crystal_report

        path_str, _ = QFileDialog.getOpenFileName(
            self,
            "Import Crystal Structure",
            dialog_start_directory(self._settings, "macromolecule"),
            filter="Crystallographic Information File (*.cif)",
        )
        if not path_str:
            return
        remember_chosen_path(self._settings, "macromolecule", path_str)
        try:
            # errors="replace" because a deposited CIF may carry a stray
            # byte in an author name or a comment, and refusing to show a
            # structure over one character in the metadata would be a
            # worse failure than the mojibake.
            text = Path(path_str).read_text(encoding="utf-8", errors="replace")
            crystal = read_cif(text)
            scene = scene_for(crystal)
        except CifError as exc:
            QMessageBox.warning(self, "Cannot read this CIF", str(exc))
            return
        except Exception as exc:  # noqa: BLE001 - surface it, do not crash
            logger.exception("CIF import failed")
            QMessageBox.critical(self, "Import failed", str(exc))
            return

        # **Show the tab, let Qt lay it out, and only then draw.**
        #
        # 3Dmol reads its canvas size from the container when it draws, and
        # a QTabWidget page that has just been made current has not been
        # resized yet -- `setCurrentWidget` schedules that, it does not do
        # it. Drawing immediately fitted the whole unit cell into a 40 px
        # corner; forcing a resize first instead made it vanish, because
        # the zero got committed.
        #
        # Measured in isolation: the same scene in a bare, shown
        # QWebEngineView renders correctly (8 atoms, 12 shapes, canvas
        # 1800x1400), so the drawing code was never the problem and a
        # deferred load is the honest fix rather than more JS gymnastics.
        self._center_tabs.setCurrentWidget(self._viewer3d)
        # Retained so a click on the picture can be answered. The SCENE
        # alone is not enough -- it holds positions but not the lattice,
        # and a coordination shell needs the periodic images.
        self._crystal = crystal
        self._crystal_scene = scene

        # And kept, as a document. The CIF TEXT rather than the parse --
        # see `CrystalModel` for why, the short version being that a
        # reader improvement then reaches projects already saved.
        project = self._session.project
        if project is not None:
            model = CrystalModel(
                display_name=crystal.name or Path(path_str).stem,
                cif_text=text,
                source_name=Path(path_str).name,
            )
            project.crystals.append(model)
            self._crystal_uuid = model.uuid
            self._project_explorer.refresh()
        # Deferred by one event-loop turn so the tab is current before
        # the draw. A longer delay was tried and changed nothing, which
        # is what established that the container size was never the
        # problem -- see `drawCrystal` in viewer.html for what was.
        QTimer.singleShot(0, self, self._show_crystal_scene)
        self._show_crystal_report(build_crystal_report(crystal), Path(path_str).name)
        self.statusBar().showMessage(
            "Click an atom in the unit cell to see its coordination environment.", 15000
        )

    def _on_crystal_selected(self, event) -> None:
        """Show a crystal picked from the project tree.

        Reparses the stored CIF rather than keeping a parsed structure
        beside it -- see `CrystalModel`, which deliberately has no parse
        method because `domain/` may not import `openchem.chem`. A CIF
        that no longer parses is reported and does not take the window
        down with it.
        """
        from openchem.chem.cif import CifError, read_cif
        from openchem.chem.crystal_analysis import scene_for
        from openchem.chem.crystal_report import build_crystal_report

        project = self._session.project
        if project is None or event.crystal_uuid is None:
            return
        model = project.find_crystal(event.crystal_uuid)
        if model is None:
            return
        try:
            crystal = read_cif(model.cif_text)
            scene = scene_for(crystal)
        except CifError as exc:
            self.statusBar().showMessage(f"{model.display_name}: {exc}", 15000)
            return
        self._crystal = crystal
        self._crystal_scene = scene
        self._crystal_uuid = model.uuid
        self._center_tabs.setCurrentWidget(self._viewer3d)
        # Same one-turn deferral as the import path above, and the same
        # context-object binding -- see `_show_crystal_scene`.
        QTimer.singleShot(0, self, self._show_crystal_scene)
        self.statusBar().showMessage(
            f"{model.display_name} - click an atom to see its coordination environment.",
            15000,
        )

    def _show_crystal_scene(self) -> None:
        """Draw the crystal held right now, one turn after it was set.

        **`self` IS THE CONTEXT OBJECT AT BOTH CALL SITES, AND THE
        PAYLOAD IS READ HERE RATHER THAN CAPTURED THERE.** Both were
        `QTimer.singleShot(0, lambda: self._viewer3d.show_crystal(scene))`,
        which is wrong twice over:

        A bare single shot is tied to nothing, so a window destroyed
        inside the deferral leaves the shot pending and it fires against
        a freed `_viewer3d` -- `RuntimeError: libshiboken: Internal C++
        object ... already deleted`, raised from inside Qt's dispatch in
        whatever is running at the time. That is the defect this method
        exists to remove, and it is the same one fixed in
        `PropertyPanel._reveal_pending_result`. A context object cancels
        the shot instead.

        And a lambda capturing `self` is held STRONGLY by PySide6, which
        this project has already paid for once (see CLAUDE.md and
        `tests/test_qt_object_disposal.py`). A bound method is held
        weakly.

        Reading `self._crystal_scene` rather than a captured `scene` is
        not merely equivalent. Two selections delivered in one turn would
        otherwise draw the superseded scene first, and in that window the
        viewer shows one scene while `_on_crystal_site_clicked` answers
        clicks against `_crystal_scene`, which is the other -- the
        index-space mismatch this project has been bitten by more than
        once. `Mol3DViewerBackend` already applies the same discipline in
        the other direction, cancelling a queued payload rather than
        letting it be replayed after the thing that superseded it.

        The None check cannot fire from either call site, both of which
        assign `_crystal_scene` immediately before scheduling. It is here
        because this is a named slot rather than an inline lambda, and
        `show_crystal(None)` would raise from inside a signal handler.
        `_on_crystal_site_clicked` guards the same attribute the same way.
        """
        if self._crystal_scene is None:
            return
        self._viewer3d.show_crystal(self._crystal_scene)

    def _on_crystal_site_clicked(self, scene_index: int) -> None:
        """Answer a click on the unit cell.

        The index addresses `scene["atoms"]` directly -- verified against
        the real vendored 3Dmol bundle rather than assumed, on all 60
        atoms of COD 1504676 by element AND coordinate. `scene_as_xyz`
        writes the atoms in scene order and 3Dmol preserves it. The
        Ketcher work is why that was checked instead of taken on trust.
        """
        from openchem.chem.crystal_analysis import CrystalAnalysisError, describe_site

        if self._crystal is None or self._crystal_scene is None:
            return
        atoms = self._crystal_scene["atoms"]
        if not 0 <= scene_index < len(atoms):
            # Out of range means the picture and the scene have diverged;
            # say so rather than raising inside a Qt signal handler.
            logger.warning("crystal click index %d outside a %d-atom scene",
                           scene_index, len(atoms))
            return
        site_label = atoms[scene_index]["site"]
        try:
            environment = describe_site(self._crystal, site_label)
        except CrystalAnalysisError as exc:
            self.statusBar().showMessage(f"{site_label}: {exc}", 10000)
            return
        self.statusBar().showMessage(environment.summary, 20000)
        self._show_site_environment(environment)

    def _show_site_environment(self, environment) -> None:
        """The clicked site's neighbours, in the same FactView as
        everything else.

        **One dialog, updated in place.** A new window per click would
        bury the screen after five atoms, and comparing two sites is the
        normal reason to click a second one -- so the title carries which
        site is showing and the content is replaced.
        """
        from openchem.chem.crystal_report import build_site_report
        from openchem.ui.widgets.fact_view import FactView

        if self._site_dialog is None:
            dialog = QDialog(self)
            dialog.resize(520, 560)
            view = FactView(dialog)
            layout = QVBoxLayout(dialog)
            layout.addWidget(view)
            close = QPushButton("Close", dialog)
            close.clicked.connect(dialog.close)
            layout.addWidget(close)
            self._site_dialog = (dialog, view)
        dialog, view = self._site_dialog
        report = build_site_report(environment)
        dialog.setWindowTitle(f"Site {environment.site_label} - {environment.element}")
        view.set_report(report, title=report.name)
        dialog.show()
        dialog.raise_()

    def crystal_report_dialog(self, report, filename: str) -> QDialog:
        """The report, in the same FactView every other report uses, UNSHOWN.

        Reusing the view is the point: a crystal's facts are Facts, and
        somebody who has learned the report surface once should not learn
        a second one because the subject is periodic.

        **BUILT AND NOT SHOWN, so it can be driven and photographed.** A
        method that built and `exec()`d in one step spins its own event
        loop inside the handler, and an unattended run stalls on a modal
        window with nobody to close it -- 42 minutes, the last time this
        project paid for it. Same split as `build_atom_context_menu`.
        """
        from openchem.ui.widgets.fact_view import FactView

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Crystal Structure - {filename}")
        dialog.resize(560, 620)
        view = FactView(dialog)
        view.set_report(report, title=report.name)
        layout = QVBoxLayout(dialog)
        layout.addWidget(view)
        close = QPushButton("Close", dialog)
        close.clicked.connect(dialog.close)
        layout.addWidget(close)
        return dialog

    def _show_crystal_report(self, report, filename: str) -> None:
        self.crystal_report_dialog(report, filename).exec()

    # --- energetic formulations ---------------------------------------------

    def _project_component_choices(self) -> tuple[tuple[str, str], ...]:
        """`(name, SMILES)` for every molecule in the project that has one.

        The dialog offers these in its picker and knows no chemistry, so
        the SMILES is derived here. A molecule whose structure does not
        yield one is omitted rather than offered with a blank: a
        component with no SMILES contributes no element counts, and the
        composite formula would quietly be missing a term.
        """
        from openchem.chem.identifiers import identifier_for_molblock

        project = self._session.project
        if project is None:
            return ()
        choices: list[tuple[str, str]] = []
        for molecule in project.molecules:
            smiles = identifier_for_molblock(molecule.molblock, "smiles")
            if smiles:
                choices.append((molecule.display_name, smiles))
        return tuple(choices)

    def _new_formulation(self) -> None:
        """State a mixture, then show what it would do."""
        self._edit_formulation(None)

    def _edit_formulation(self, formulation) -> None:
        """The one route in and out of the formulation editor.

        `_new_formulation` and the project tree's "Edit..." are the same
        operation with and without a subject, which is what stops an edit
        and an add drifting into two ideas of what a formulation needs.
        The save command is add-or-replace keyed on the uuid, so the
        distinction never has to be made twice.
        """
        from openchem.commands.formulation_commands import SaveFormulationCommand
        from openchem.ui.dialogs.formulation_dialog import FormulationDialog

        project = self._session.project
        if project is None:
            return
        dialog = FormulationDialog(
            formulation, molecules=self._project_component_choices(), parent=self
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        stated = dialog.formulation()
        self._undo_stack.push(
            SaveFormulationCommand(project, stated, self._services.event_bus)
        )
        self._project_explorer.refresh()
        self._show_formulation_report(stated)

    def _on_formulation_selected(self, event) -> None:
        """Show the report for a formulation picked in the project tree."""
        project = self._session.project
        if project is None or event.formulation_uuid is None:
            return
        formulation = project.find_formulation(event.formulation_uuid)
        if formulation is None:
            return
        self._show_formulation_report(formulation)

    def _formulation_report_dialog(self, formulation) -> QDialog:
        """The report, built and NOT shown.

        **The split is what makes this testable at all.** A method that
        built and `exec()`d in one step spins its own event loop inside
        the handler, so a test reaches an invisible modal window with
        nobody to close it -- 42 minutes, on the last occasion this
        project paid for it. `build_atom_context_menu` is the same shape
        for the same reason.

        **AND THIS IS THE CALL THAT MAKES THE REPORT REACHABLE.**
        `build_formulation_report` was reached by nothing but its own
        test file until this line existed, while every module-level
        reachability guard stayed green -- see
        `test_every_report_builder_is_called_by_the_application`.
        """
        from openchem.chem.energetics import build_formulation_report
        from openchem.ui.widgets.fact_view import FactView

        report = build_formulation_report(formulation)
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Formulation - {formulation.display_name}")
        dialog.resize(560, 620)
        view = FactView(dialog)
        # EVERY category this report carries starts open, which for a
        # six-fact report is all of them. `DEFAULT_EXPANDED` holds
        # IDENTITY and ELECTRONIC, and every number here -- the composite
        # formula, the pressure, the velocity, the heat of detonation --
        # is STRUCTURE, so the default folded the entire answer away and
        # opened the window on a name and a component list. Found by
        # driving the app and looking at the shot; no test asserts a
        # section's initial state.
        view.set_report(
            report,
            title=report.name,
            expanded={fact.category for fact in report.facts},
        )
        layout = QVBoxLayout(dialog)
        layout.addWidget(view)
        close = QPushButton("Close", dialog)
        close.clicked.connect(dialog.close)
        layout.addWidget(close)
        return dialog

    def _show_formulation_report(self, formulation) -> None:
        self._formulation_report_dialog(formulation).exec()

    # --- reaction tables ----------------------------------------------------

    def _new_reaction(self) -> None:
        self._edit_reaction(None)

    def _reaction_dialog(self, reaction) -> QDialog:
        """The window, built and not shown."""
        from openchem.chem.reaction_components import evaluate_reaction
        from openchem.ui.dialogs.reaction_dialog import ReactionDialog

        return ReactionDialog(
            reaction,
            calculate=partial(evaluate_reaction, self._services.chemistry_engine),
            molecules=self._project_component_choices(),
            ask_csv_path=self._ask_reaction_csv_path,
            parent=self,
        )

    def _ask_reaction_csv_path(self, name: str) -> str:
        path_str, _ = QFileDialog.getSaveFileName(
            self,
            "Save Reaction Table",
            suggested_save_path(self._settings, "reaction", name, ".csv"),
            filter="CSV (*.csv)",
        )
        if path_str:
            remember_chosen_path(self._settings, "reaction", path_str)
        return path_str

    def _edit_reaction(self, reaction) -> None:
        """The one route in and out of the reaction table, new or existing."""
        from openchem.commands.reaction_commands import SaveReactionCommand

        project = self._session.project
        if project is None:
            return
        dialog = self._reaction_dialog(reaction)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self._undo_stack.push(SaveReactionCommand(project, dialog.reaction(), self._services.event_bus))
        self._project_explorer.refresh()

    def _export_project_sdf(self) -> None:
        project = self._session.project
        if project is None or not project.molecules:
            QMessageBox.information(self, "Export Project as SDF", "The project has no molecules to export.")
            return
        path_str, _ = QFileDialog.getSaveFileName(
            self,
            "Export Project as SDF",
            suggested_save_path(self._settings, "molecule", project.name, ".sdf"),
            filter="SDF (*.sdf)",
        )
        if not path_str:
            return
        path = Path(path_str)
        if path.suffix.lower() != ".sdf":
            path = path.with_name(path.name + ".sdf")
        remember_chosen_path(self._settings, "molecule", str(path))
        fields = self._computed_sdf_fields(project.molecules)
        if fields and not self._ask_include_properties(len(fields), len(project.molecules)):
            fields = {}
        try:
            written, skipped = self._services.export_service.export_project_sdf(
                list(project.molecules), path, fields
            )
        except Exception as exc:  # noqa: BLE001 - surface to the user, don't crash the app
            logger.exception("Export failed")
            QMessageBox.critical(self, "Export failed", str(exc))
            return
        if skipped:
            left_out = "\n".join(f"{name}: {why}" for name, why in skipped)
            QMessageBox.information(
                self,
                "Export Project as SDF",
                f"Wrote {written} of {written + len(skipped)} molecules. Left out:\n\n{left_out}",
            )
        else:
            self.statusBar().showMessage(f"Wrote {written} molecules to {path.name}", 8000)

    def _computed_sdf_fields(self, molecules) -> dict[str, dict[str, str]]:
        """The values already computed for each molecule's current structure. Computes nothing."""
        from openchem.services.export_service import sdf_fields

        service = self._services.result_store_service
        if service is None:
            return {}
        found = {}
        for molecule in molecules:
            stored = service.store.fresh_results(molecule.uuid, service.fingerprints_for(molecule))
            fields = sdf_fields(item.result for item in stored)
            if fields:
                found[molecule.uuid] = fields
        return found

    def _ask_include_properties(self, have: int, total: int) -> bool:
        answer = QMessageBox.question(
            self,
            "Export Project as SDF",
            f"Include computed properties as extra fields?\n\n{have} of {total} molecules have values for "
            "their current structure. Nothing is calculated now.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        return answer == QMessageBox.StandardButton.Yes

    def _export_molecule(self) -> None:
        molecule = self._current_molecule()
        if molecule is None:
            QMessageBox.information(self, "Export Molecule", "Select a molecule first.")
            return
        path_str, _ = QFileDialog.getSaveFileName(
            self,
            "Export Molecule",
            suggested_save_path(
                self._settings, "molecule", molecule.display_name, ".mol"
            ),
            filter="MOL (*.mol);;SDF (*.sdf);;SMILES (*.smi)",
        )
        if not path_str:
            return
        remember_chosen_path(self._settings, "molecule", path_str)
        try:
            command = ExportMoleculeCommand(self._services.export_service, molecule, Path(path_str))
            self._undo_stack.push(command)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Export failed")
            QMessageBox.critical(self, "Export failed", str(exc))

    # --- macromolecule lifecycle -------------------------------------------------

    def _import_macromolecule(self) -> None:
        if self._session.project is None:
            return
        from openchem.chem.structure_io import STRUCTURE_FILE_FILTER, read_structure_file

        path_str, _ = QFileDialog.getOpenFileName(
            self,
            "Import Macromolecule",
            dialog_start_directory(self._settings, "macromolecule"),
            filter=STRUCTURE_FILE_FILTER,
        )
        if not path_str:
            return
        remember_chosen_path(self._settings, "macromolecule", path_str)
        path = Path(path_str)
        # BinaryCIF and gzip are unpacked here rather than carried inward:
        # `read_structure_file` returns Mol*'s own format vocabulary (see
        # MacromoleculeModel's docstring), so there is still no naming
        # scheme to translate between and no consumer learns a new format.
        try:
            structure_text, source_format = read_structure_file(path)
        except (OSError, ValueError) as exc:
            logger.exception("Failed to read macromolecule file")
            QMessageBox.critical(self, "Import failed", str(exc))
            return
        macromolecule = MacromoleculeModel(
            display_name=path.stem, structure_text=structure_text, source_format=source_format
        )
        self.add_macromolecule(macromolecule)

    def _open_receptor_library(self) -> None:
        """Browse the curated catalogue, then download and import a target.

        The download happens HERE rather than in the dialog, so the dialog
        stays a pure chooser and the import path is the same one
        `_import_macromolecule` already uses. The structure is fetched only
        after the user accepts -- browsing costs nothing.
        """
        if self._session.project is None:
            return
        from openchem.services.receptor_library_service import entry_metadata, fetch_structure
        from openchem.ui.dialogs.receptor_library_dialog import ReceptorLibraryDialog

        dialog = ReceptorLibraryDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        entry = dialog.selected_entry()
        if entry is None:
            return

        # A first download of a large cryo-EM structure is a few seconds on
        # a slow link, and it blocks the GUI thread. A busy cursor is the
        # honest minimum; a JobManager job would be the right answer if
        # this ever grew to fetching several at once.
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            structure_text, source_format = fetch_structure(entry.pdb_id)
        except Exception as exc:  # noqa: BLE001 - reported, never crashes the window
            logger.exception("Receptor library download failed for %s", entry.pdb_id)
            QMessageBox.critical(self, "Download failed", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()

        self.add_macromolecule(
            MacromoleculeModel(
                display_name=f"{entry.target} ({entry.pdb_id})",
                structure_text=structure_text,
                source_format=source_format,
                # Carries `ligand_code`, which is what lets the docking
                # panel place the search box without asking the user to
                # remember which component defined the site.
                metadata=entry_metadata(entry),
            )
        )

    def add_macromolecule(self, macromolecule: MacromoleculeModel) -> None:
        if self._session.project is None:
            logger.warning("add_macromolecule called with no project open; ignoring")
            return
        command = AddMacromoleculeCommand(self._session.project, macromolecule)
        self._undo_stack.push(command)
        self._macromolecule_viewer.load_macromolecule(
            macromolecule.structure_text, macromolecule.source_format
        )
        self._center_tabs.setCurrentWidget(self._macromolecule_viewer.widget())
        self._refresh_molecule_combos()
        # The panel may have derived a box for this receptor during that
        # refresh. Re-asked rather than assumed, because the box drawn must
        # belong to the structure now on screen -- the page restores whatever
        # it was last told, and "last told" is about the PREVIOUS receptor
        # until this runs.
        self._sync_docking_box_overlay()

    def _on_undo_index_changed(self, _index: int) -> None:
        """Re-read the project into every dropdown after an undo or a redo.

        The panels are refreshed imperatively by whichever method pushed a
        command -- `add_molecule`, `add_macromolecule` and the import paths
        all call `_refresh_molecule_combos` themselves. Undo and redo do
        not go through any of those, so nothing told the panels the project
        had changed back.

        Measured: importing a receptor and pressing Ctrl+Z removed it from
        the project and LEFT IT IN the Docking panel's receptor list, where
        it could still be selected and docked against. `AddMacromoleculeCommand`
        publishes no event at all -- unlike its molecule counterpart -- so
        there was nothing to subscribe to.

        Hooked to the stack rather than fixing that one command, because
        this is a whole class: any command that changes what a dropdown
        lists has the same hole, and `repopulate` restores the current
        selection by uuid so a spurious refresh costs nothing.
        """
        # A canvas edit changes the structure, not which molecules exist, so the one
        # panel that rebuilds a per-atom table from it can wait for the pause; the
        # dropdowns cost about a millisecond between them and stay immediate.
        edit_in_progress, self._canvas_edit_pending = self._canvas_edit_pending, False
        self._refresh_molecule_combos(defer_atom_table=edit_in_progress)
        # The pose table is not a dropdown and is not rebuilt from the
        # project, so it needs telling separately.
        self._docking_panel.sync_with_project(self._session.project)
        self._clear_stale_pose_overlay()

    def _clear_stale_pose_overlay(self) -> None:
        """Drop the docked ligand and its binding-site colouring when the
        result they came from has been undone.

        The receptor itself is left loaded: it is still in the project, and
        reloading it would throw away the camera position for no reason.
        What must go is the pose drawn into it and the interaction layers
        painted from that pose -- a ligand shown sitting in a binding site
        is a claim, and it should not outlive the result that made it.
        """
        project = self._session.project
        if project is None or project.docking_results:
            return
        if not self._showed_a_pose:
            return
        self._showed_a_pose = False
        receptor_uuid = self._last_pose_receptor_uuid
        receptor = project.find_macromolecule(receptor_uuid) if receptor_uuid else None
        if receptor is not None:
            self._macromolecule_viewer.load_macromolecule(
                receptor.structure_text, receptor.source_format
            )
        else:
            self._macromolecule_viewer.clear()
        self._macromolecule_viewer.apply_visualizations([])

    def _refresh_molecule_combos(self, defer_atom_table: bool = False) -> None:
        """DockingPanel's receptor/ligand combos and QuantumChemistryPanel's
        molecule combo are only populated when `set_project` runs (project
        open/new) -- confirmed live: a molecule or macromolecule added
        afterward (File > New Molecule, an import, a plugin search result,
        or the empty-project auto-create in `_set_project`) never appeared
        in either dropdown, making them look permanently broken/unusable.
        `set_project` just re-reads the current project's lists, so calling
        it again here is a cheap, correct refresh -- same project object,
        no re-selection side effects beyond what a combo repopulate implies.
        """
        self._docking_panel.set_project(self._session.project)
        self._quantum_chemistry_panel.set_project(self._session.project)
        self._alignment_panel.set_project(self._session.project)
        self._interactions_panel.set_project(self._session.project)
        if not defer_atom_table:
            self._atom_inspector_panel.set_project(self._session.project)
        self._batch_panel.set_project(self._session.project)

    # --- event handlers --------------------------------------------------------

    def _on_molecule_selected(self, event: MoleculeSelected) -> None:
        self._session.select_molecule(event.molecule_uuid)
        molecule = self._current_molecule()
        self._editor.set_molecule(molecule)
        self._viewer3d.set_molecule(molecule)
        if molecule is not None:
            self._restore_or_compute(molecule)
            self._publish_molecule_snapshot(molecule)
        self._check_current_structure()

    def _on_molecule_changed(self, event: MoleculeChanged) -> None:
        from openchem.events.events import CHANGE_CALCULATION_INPUT, CHANGE_STRUCTURE

        self._session.mark_dirty()
        # A rename and a 2D move are saved. They are not a new structure, so they
        # do not replay or recompute, and they do not ask the structure checkers.
        chemistry = event.kind in (CHANGE_STRUCTURE, CHANGE_CALCULATION_INPUT)
        # Remembered for `_on_undo_index_changed`, which runs right after the push that
        # published this: a canvas edit's atom-table rebuild waits for the pause too.
        self._canvas_edit_pending = (
            event.during_edit and chemistry and self._services.recalc_scheduler is not None
        )
        molecule = self._current_molecule()
        if molecule is not None and molecule.uuid == event.molecule_uuid:
            # A CANVAS EDIT IN PROGRESS waits for the scheduler (`RecalculationDue`):
            # the person is drawing, and recomputing fifty results for a structure they
            # are about to change cost a median 1.1 s an edit. The version has already
            # been bumped by the structure checker, so what is on screen reads stale.
            # Without a scheduler (a container built without one) there is nothing to
            # wait for, so it recomputes as it always did.
            waits_for_scheduler = (
                event.during_edit and chemistry and self._services.recalc_scheduler is not None
            )
            if chemistry and not waits_for_scheduler:
                # The same decision as a selection: an undo back to a structure
                # whose results are held replays them rather than recomputing.
                self._restore_or_compute(molecule)
            self._publish_molecule_snapshot(molecule)
        if not chemistry:
            return
        # After the snapshot, not before: the service bumps this molecule's
        # version from its own MoleculeChanged subscription, and checking
        # against the version it had a moment ago would produce a result
        # that is stale the instant it is published.
        self._check_current_structure()

    def _on_recalculation_due(self, event: RecalculationDue) -> None:
        """The quiet period after a canvas edit has passed: recompute what is on screen.

        Reads the CURRENT structure, so a run that fires after a further edit or an undo
        recomputes what is there now rather than what triggered it.
        """
        molecule = self._current_molecule()
        if molecule is not None and molecule.uuid == event.molecule_uuid:
            # The atom table was NOT rebuilt per edit (`_on_undo_index_changed`): it names
            # every atom with IUPAC locants, which cost ~90 ms an edit and was most of what
            # an edit still cost once the descriptor fan-out waited. It catches up here.
            self._atom_inspector_panel.set_project(self._session.project)
            self._restore_or_compute(molecule)

    def _on_recalc_pending_changed(self, pending: bool) -> None:
        """Enable Recalculate Now while something waits, and say so when it waits for a person."""
        self._recalculate_action.setEnabled(pending)
        if pending and self._settings.recalc_policy().delay_ms() is None:
            self.statusBar().showMessage(
                "Results are out of date after your edit. Tools > Recalculate Now (F5) updates them.", 0
            )
            self._recalc_hint_shown = True
        elif not pending and self._recalc_hint_shown:
            # Only the message THIS put up: clearing the bar unconditionally would wipe
            # an unrelated one on every recompute in the modes that wait a moment.
            self._recalc_hint_shown = False
            self.statusBar().clearMessage()

    def _on_recalculate_now(self) -> None:
        scheduler = self._services.recalc_scheduler
        if scheduler is None or not scheduler.recalculate_now():
            self.statusBar().showMessage("Nothing to recalculate: the results are current.", 5000)

    # --- retained results -------------------------------------------------------

    def _expected_automatic_parts(self) -> set[str]:
        """Every producer of the always-on set, as this build has it now.

        Read live rather than fixed, so a plugin registering a provider makes
        every older manifest incomplete -- and the new provider runs -- instead
        of an old manifest vouching for a set that has since grown.
        """
        parts = set(self._services.descriptor_service.provider_ids())
        if self._services.calculator_registry.get(SUBSTANCE_PART) is not None:
            parts.add(SUBSTANCE_PART)
        return parts

    def _missing_automatic_parts(self, molecule: MoleculeModel) -> set[str] | None:
        """The always-on producers that must run for `molecule`, or None.

        None means there is no result store at all, which is "run
        everything, exactly as before".
        """
        store_service = self._services.result_store_service
        if store_service is None:
            return None
        try:
            _state, missing = store_service.automatic_state(molecule, self._expected_automatic_parts())
        except Exception:  # noqa: BLE001 - a store problem must never cost a computation
            logger.exception("Could not read retained results for %s; recomputing", molecule.uuid)
            return None
        return missing

    def _substance_perception_needed(self, molecule_uuid: str) -> bool:
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        if molecule is None:
            return True
        missing = self._missing_automatic_parts(molecule)
        return missing is None or SUBSTANCE_PART in missing

    def _restore_or_compute(self, molecule: MoleculeModel) -> None:
        """Replay what is held for this structure, and compute only the rest.

        **A PARTIAL RESTORE IS NOT A CACHE HIT.** `missing` comes from the
        manifest, so a provider whose results did not all come back is rerun
        even when most of them did. What was restored stays on screen and is
        replaced as the rerun arrives.
        """
        missing = self._missing_automatic_parts(molecule)
        if missing is None:
            self._services.descriptor_service.request_descriptors(molecule)
            return
        store_service = self._services.result_store_service
        try:
            # One reader rebuild for the whole replay, not one per stored result: 50
            # calculators on two molecules cost 398 rebuilds and 2-4 s a switch.
            with self._property_panel.batched_reader_refresh():
                replayed = store_service.replay(
                    molecule,
                    self._services.structure_check_service.current_version(molecule.uuid),
                )
        except Exception:  # noqa: BLE001 - see _missing_automatic_parts
            logger.exception("Could not replay retained results for %s; recomputing", molecule.uuid)
            self._services.descriptor_service.request_descriptors(molecule)
            return
        providers = missing - {SUBSTANCE_PART}
        if providers:
            self._services.descriptor_service.request_descriptors(molecule, only_providers=providers)
        # **A COMPLETE RESTORE IS NOT AN ANSWER FOR THE SHAPE DESCRIPTORS.** The manifest is keyed on
        # the drawing, whose answer for them is "Needs a 3D conformer", so a molecule that already
        # holds a conformer (an older project, another build's set, an import) would show all ten
        # FAILED until its conformers next changed -- the only place a geometry request was made.
        # A provider re-run above already carried its own geometry run.
        self._services.descriptor_service.request_missing_geometric_descriptors(
            molecule, replayed, skip_providers=providers
        )

    def _on_result_retained(self, molecule_uuid: str) -> None:
        self._session.mark_dirty()
        self._schedule_recovery()

    def _current_results(self):
        """The store, fingerprints, QC run history and recipe runs a save writes, or
        (None, None, None, None)."""
        store_service = self._services.result_store_service
        if store_service is None:
            return None, None, None, None
        return (
            store_service.store,
            store_service.project_fingerprints(),
            store_service.qc_runs,
            store_service.recipe_runs,
        )

    def _current_property_executions(self):
        store_service = self._services.result_store_service
        if store_service is None:
            return None
        return store_service.property_executions

    def _current_scores(self) -> ScoreDefinitionStore | None:
        """The project's score definitions as a save writes them, or None without a score service."""
        service = self._services.score_service
        return service.store if service is not None else None

    def _current_plans(self) -> SynthesisPlanStore | None:
        """The synthesis plans of the open project as a save writes them, or None without a planning service."""
        service = self._services.synthesis_planning_service
        project = self._session.project
        return service.plan_store(project) if service is not None and project is not None else None

    def _on_synthesis_route_ready(self, event: SynthesisRouteReady) -> None:
        """A plan worth keeping arrived for a molecule of this project: there is now something unsaved. Refusals, failures and cancellations are not kept, so they change nothing."""
        project = self._session.project
        if project is None or event.route_set.status not in (RouteStatus.FOUND, RouteStatus.NO_ROUTE):
            return
        if project.find_molecule(event.molecule_uuid) is None:
            return
        self._session.mark_dirty()
        self._schedule_recovery()

    def _score_definitions(self):
        """The project's score definitions as they are now, for the project table's score columns."""
        service = self._services.score_service
        return service.store.definitions() if service is not None else ()

    def _on_score_definitions_changed(self, _event) -> None:
        self._session.mark_dirty()
        self._refresh_scores_dialog()

    # --- the Derived Scores window ------------------------------------------------------------------

    def _on_peptide_sequence_action(self, _checked: bool = False) -> None:
        self.show_peptide_sequence()

    def show_peptide_sequence(self, *, activate: bool = True) -> PeptideSequenceDialog:
        """Open Peptide Sequence, or raise the one that is open."""
        if self._peptide_sequence is None:
            self._peptide_sequence = PeptideSequenceDialog(self._peptide_sequence_host(), self)
            if not activate:
                self._peptide_sequence.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self._peptide_sequence.show()
        if activate:
            self._peptide_sequence.raise_()
            self._peptide_sequence.activateWindow()
        return self._peptide_sequence

    def _peptide_sequence_host(self) -> PeptideSequenceHost:
        from openchem.chem.peptide_sequence import molblock_from_sequence

        def expand(text: str) -> str:
            return molblock_from_sequence(text).molblock

        def insert(molblock: str, callback) -> None:
            self._editor.insert_template_molblock(molblock, callback)

        return PeptideSequenceHost(expand=expand, insert_molblock=insert)

    def _on_pinned_template_status(self, error: str | None) -> None:
        self.statusBar().showMessage(error or "Inserted.", 5000)

    def _sync_pinned_toolbar(self, _index: int | None = None) -> None:
        editor_tab = self._center_tabs.currentIndex() == 0
        self._pinned_toolbar.setVisible(editor_tab and self._pinned_toolbar.has_buttons())

    def _on_pins_changed(self) -> None:
        self._pinned_toolbar.rebuild()
        self._sync_pinned_toolbar()

    def _on_template_library_action(self, _checked: bool = False) -> None:
        self.show_template_library()

    def show_template_library(self, *, activate: bool = True) -> TemplateLibraryDialog:
        """Open the Template Library, or raise the one that is open."""
        if self._template_library is None:
            self._template_library = TemplateLibraryDialog(
                self._editor,
                self._services.chemistry_engine,
                self,
                pins=self._pinned_categories,
                on_pins_changed=self._on_pins_changed,
            )
            if not activate:
                self._template_library.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        else:
            self._template_library.refresh()
        self._template_library.show()
        if activate:
            self._template_library.raise_()
            self._template_library.activateWindow()
        return self._template_library

    def _on_scores_action(self, _checked: bool = False) -> None:
        self.show_scores()

    def show_scores(self, *, activate: bool = True) -> ScoreDialog:
        """Open the Derived Scores window, or raise the one that is open. There is never a second.

        `activate=False` is for a driven run (`OPENCHEM_DRIVE`): it shows the window without taking the keyboard from whatever the person is typing in. A person who asked for the window
        wants it in front and focused, so that is the default; a script that opens it on a timer must not, because the keys that person types next land in its Name field
        (measured: 2 of 15 driven saves ended with a stray letter in the label and an "unsaved" form, which is also the cause of the one unexplained `score_dialog.json` failure).
        """
        if self._score_dialog is None:
            self._score_dialog = ScoreDialog(self._score_host(), self)
            if not activate:
                self._score_dialog.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        else:
            self._score_dialog.refresh()
        self._score_dialog.show()
        if activate:
            self._score_dialog.raise_()
            self._score_dialog.activateWindow()
        return self._score_dialog

    def _score_host(self) -> ScoreHost:
        service = self._services.score_service

        def molecule() -> tuple[str, str] | None:
            uuid = self._property_panel.selected_molecule_uuid()
            project = self._session.project
            found = project.find_molecule(uuid) if project is not None and uuid else None
            return (found.display_name, found.uuid) if found is not None else None

        def preview(definition, uuid):
            project = self._session.project
            found = project.find_molecule(uuid) if project is not None else None
            return service.preview(definition, found) if found is not None else None

        return ScoreHost(
            has_project=lambda: self._session.project is not None and service.project is not None,
            scores=lambda: service.store.definitions(),
            kept=lambda: service.store.kept(),
            reserved_names=service.reserved_names,
            molecule=molecule,
            preview=preview,
            create=service.create,
            update=service.update,
            remove=service.remove,
        )

    def _refresh_scores_dialog(self, _event=None) -> None:
        """Re-read the open Derived Scores window: the project's scores changed, or another project is open. Cheap, and never opens one."""
        dialog = self._score_dialog
        if dialog is not None and not dialog.isHidden():
            dialog.refresh()

    def _refresh_scores_preview(self, _event=None) -> None:
        """The selected molecule or its results changed: the open window's preview reads them again, and nothing else of it moves."""
        dialog = self._score_dialog
        if dialog is not None and not dialog.isHidden():
            dialog.refresh_preview()

    # --- structure checking ----------------------------------------------------

    def _check_current_structure(self) -> None:
        """Analyse the selected molecule, or clear the indicator.

        Called on selection and on every edit. Cheap enough to run on both
        -- the alternative, a button somebody has to remember to press,
        is a checker that reports on the structure you had five edits ago.
        """
        molecule = self._current_molecule()
        if molecule is None or not molecule.molblock:
            self._structure_check_panel.set_molblock("")
            self._checker_indicator.set_disabled()
            return
        self._structure_check_panel.set_molblock(molecule.molblock)
        self._services.structure_check_service.check(molecule.uuid, molecule.molblock)

    def _on_structure_checked(self, event: StructureChecked) -> None:
        """Update the corner light.

        Guarded on the version like the panel is: a result that arrives
        after the next edit describes a structure that is no longer on
        screen, and a stale "3 errors" is worse than no light at all.
        """
        if not self._services.structure_check_service.is_current(event.result):
            return
        molecule = self._current_molecule()
        if molecule is None or molecule.uuid != event.result.molecule_uuid:
            return
        self._checker_indicator.show_result(event.result)

    def _show_periodic_table(self) -> None:
        """THE periodic table -- the only one the product has.

        One window, reused and non-modal, like the help window: it is
        something to read WHILE working, and a modal table you had to
        dismiss before drawing would be useless for the thing it is for.

        Reached from Tools, from an atom fact's cross-link, and from the
        2D editor's own `PT` button, which the Ketcher host intercepts and
        forwards here. Every door leads to the same table, which is the
        whole point -- two tables that looked alike and knew different
        things is what got reported as "the periodic table reverted to
        vanilla".
        """
        existing = getattr(self, "_periodic_table_dialog", None)
        if existing is None:
            existing = PeriodicTableDialog(self)
            existing.insert_requested.connect(self._insert_element_into_drawing)
            existing.element_armed.connect(self._arm_element)
            existing.isotope_requested.connect(self._apply_isotope)
            existing.nuclide_insert_requested.connect(self._insert_nuclide_into_drawing)
            self._periodic_table_dialog = existing
        # Pushed on every open, not only on the first: the table is
        # non-modal and long-lived, so a selection made while it was
        # closed would otherwise never reach it.
        self._push_selected_atom_to_periodic_table()
        existing.show()
        existing.raise_()
        existing.activateWindow()

    def _show_particle_editor(self) -> None:
        """The quark editor, non-modal and reused like the periodic table.

        **DELIBERATELY A LEAF.** Nothing it composes reaches a molecule, a
        property or a report, and it takes no molecule in -- so it needs no
        selection pushed to it and no event subscription, which is the
        whole shape `docs/ARCHITECTURE.md` records this as being.
        """
        from openchem.ui.dialogs.particle_dialog import ParticleDialog

        existing = getattr(self, "_particle_dialog", None)
        if existing is None:
            existing = ParticleDialog(self)
            self._particle_dialog = existing
        existing.show()
        existing.raise_()
        existing.activateWindow()

    def _on_editor_atom_selected(self, index: int) -> None:
        """One click, two readers -- the inspector and the isotope picker.

        The picker needs an ELEMENT as well as an index, and only this
        layer holds both the selection and the molecule to read it from.
        """
        # **BEFORE `select_atom`, AND THE ORDER IS THE WHOLE GUARD.**
        # `select_atom` selects the table row synchronously, which emits
        # `atom_selected` straight back into `_on_inspector_atom_selected`
        # -- so recording what the editor reported after that call means
        # the echo arrives while this still reads `None` and gets pushed
        # to the canvas as though the user had picked it.
        #
        # Measured: erasing an atom (which selects it before pressing
        # Delete, as a user does) left an unrelated carbon selected on the
        # canvas, because the position the page had reported was sent back
        # after the atom at it was gone. Assigning first makes the echo
        # compare equal and stop here.
        self._selected_atom_index = index
        self._atom_inspector_panel.select_atom(index)
        self._push_selected_atom_to_periodic_table()

    def _on_inspector_atom_selected(self, index: int) -> None:
        """Picked a row in the Atom Inspector -- show which atom that is.

        **THE ECHO IS THE WHOLE DESIGN PROBLEM.** `Editor.selection()`
        dispatches `selectionChange` unconditionally (read from Ketcher's
        own TypeScript source), so every selection sent from here comes
        straight back through `atomSelected` and into `select_atom`, which
        re-selects the row, which emits again. A re-entrancy flag cannot
        close that loop: the return trip is asynchronous through the web
        channel and the flag is long since cleared by the time it lands.

        Comparing the indices does close it, because the two directions
        agree on one index space. `_selected_atom_index` is what the
        editor last reported, so an inbound selection matching it IS our
        own echo and is not sent back. That makes the loop terminate by
        construction rather than by relying on Qt declining to emit a
        selection signal for a row that was already selected -- which is
        true, and is not a property this should be resting on.
        """
        if index == self._selected_atom_index:
            return
        self._selected_atom_index = index
        self._editor.select_atoms([index])

    def _selected_atom_element(self) -> str | None:
        """The element of the atom selected in the 2D editor, or None.

        `element_at` does the bounds check, for the reason
        `_atom_is_in_report` does one: an index from the editor can
        outrun the structure the model holds.
        """
        molecule = self._current_molecule()
        if self._selected_atom_index is None or molecule is None:
            return None
        return element_at(molecule.molblock, self._selected_atom_index)

    def _push_selected_atom_to_periodic_table(self) -> None:
        dialog = getattr(self, "_periodic_table_dialog", None)
        if dialog is None:
            return
        dialog.set_selected_atom(
            self._selected_atom_element(),
            -1 if self._selected_atom_index is None else self._selected_atom_index,
        )

    def _apply_isotope(self, symbol: str, mass_number: int, all_of_element: bool) -> None:
        """Write a mass number onto the drawing, through the undo stack.

        `symbol` is used to CHECK the selection, never to choose the
        target: `set_isotope` derives the element from the atom index, so
        a table showing one element and a canvas holding another cannot
        combine into a write. The dialog refuses that pairing too; this is
        the second of the two, and the one a drive script or a plugin
        would meet.
        """
        molecule = self._current_molecule()
        index = self._selected_atom_index
        if molecule is None or index is None or not molecule.molblock:
            self.statusBar().showMessage("Select an atom in the 2D editor first.", 4000)
            return
        if self._selected_atom_element() != symbol:
            self.statusBar().showMessage(
                f"The selected atom is not {symbol}. Choose it again.", 5000
            )
            return
        try:
            labelled = set_isotope(
                molecule.molblock, index, mass_number, all_of_element=all_of_element
            )
        except IsotopeError as exc:
            self.statusBar().showMessage(f"That isotope was refused: {exc}", 6000)
            return
        self._undo_stack.push(
            EditStructureCommand(
                self._services.chemistry_engine, molecule, labelled, self._services.event_bus
            )
        )
        # The editor compares canonical SMILES and ignores a
        # coordinates-only change, so the canvas is reloaded explicitly --
        # the same reason `_apply_structure_fix` does it.
        self._editor.set_molecule(molecule)
        scope = f"every {symbol}" if all_of_element else "the selected atom"
        self.statusBar().showMessage(
            f"Set {symbol}-{mass_number} on {scope}. {self._undo_hint()}", 5000
        )

    def _on_editor_action(self, action: str) -> None:
        """Answer a control the user pressed on the editor's own toolbar.

        A dict rather than an if-chain so the whole set is readable at
        once, and so an action arriving with no handler is a logged
        no-op rather than a silent one -- a swallowed click that answers
        nothing is worse than the duplicate it replaced.

        **UNDO AND REDO ARE NOT COSMETIC.** Measured before this existed:
        Ketcher's undo does not unwind this window's `QUndoStack` -- it
        edits the canvas, which fires `change`, which pushes a NEW
        `EditStructureCommand`. The stack GREW from 3 to 4 on an undo.
        Worse, undoing past our own `setMolecule` empties the canvas and
        the project model follows it to zero atoms. Routing both here
        means there is one history, and Ctrl+Z means the same thing
        whether the canvas has focus or not.
        """
        handlers = {
            "periodic_table": self._show_periodic_table,
            "import": self._import_molecule,
            "export": self._export_molecule,
            "about": self._show_about,
            "help": self._show_help,
            "viewer_3d": self._send_to_3d_viewer,
            "undo": self._undo_stack.undo,
            "redo": self._undo_stack.redo,
        }
        handler = handlers.get(action)
        if handler is None:
            logger.warning("No handler for editor action %r", action)
            return
        handler()

    def _on_geometry_requested(self) -> None:
        """The editor was asked to rotate a molecule with no 3D geometry.

        Two different situations, and conflating them was a real defect:

            conformers exist    bring one into the drawing, then rotate
            none exist          ASK, and stop there

        **GENERATING CONFORMERS DOES NOT MAKE THE DRAWING 3D.** They live
        beside it, so a version of this that only ever offered to generate
        asked the same question again on the next press, forever -- the
        molecule had geometry and the drawing still did not.

        **Generating one is a chemical operation and rotating is not**, so
        one click must not do both. Adopting a conformer is neither: it
        changes coordinates and nothing else, `AdoptConformerCommand`
        checks that it changed no stereochemistry, and it is one undo step
        the user can reverse -- so that half needs no question. The
        asynchronous, structure-defining half keeps one.

        Which conformer, so the editor adds no fourth notion beside
        retained / display-aligned / selected: **the one on screen in the
        3D viewer if it is showing this molecule**, otherwise the
        lowest-energy retained one.
        """
        molecule = self._current_molecule()
        if molecule is None:
            return
        if molecule.conformers:
            geometry = self._viewer3d.geometry_on_screen(molecule)
            if geometry is None:
                best = canonical_conformer(molecule)
                geometry = best.molblock if best is not None else None
            if geometry is not None:
                # **AN UNROTATED VIEW, NOT `None`.** Passing None takes
                # `drawing_from_conformer` down its FLAT path, which is
                # the one thing this must not produce -- the drawing would
                # come back with every z at zero and the mode would ask
                # for a geometry all over again. The quaternion is the
                # identity because the conformer's own frame is the honest
                # starting point; turning it is what the mode is for.
                self._adopt_conformer(geometry, view=[0, 0, 0, 0, 0, 0, 0, 1])
                if self._editor.has_geometry():
                    self._editor.begin_rotation()
                else:
                    logger.warning(
                        "Adopting a conformer left the drawing flat; not rotating."
                    )
                return
        answer = QMessageBox.question(
            self,
            "Rotate 3D",
            f"{molecule.display_name} is a flat drawing, so there is nothing to "
            "turn yet.\n\nGenerate a 3D structure for it?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._generate_conformers()

    def _on_rotate_action(self, _checked: bool = False) -> None:
        """Menu or F7 -- press the editor's own Rotate 3D button.

        **THE ARGUMENT IS IGNORED, DELIBERATELY.** Qt has already flipped
        this action's own checked state by the time `triggered` arrives, and
        acting on that would make the action the authority. It is not: the
        button is, and `toggle_rotation` clicks it. `rotation_mode_changed`
        then sets this action to whatever really happened -- including a
        refusal, which is why that signal reports the button's final state
        rather than the request.

        **AND THERE IS DELIBERATELY NO `setChecked` RESYNC HERE.** One was
        written, because `QAction.trigger()` flips this action's state
        whether or not anything downstream agrees. A mutation arm then
        removed it and nothing failed: the button is never disabled, so a
        click always toggles, always reaches the emit, and always corrects
        the tick. The resync could not change an outcome, and a line that
        cannot is worse than absent -- it reads as the thing keeping the two
        in step, which is the signal's job.
        """
        self._editor.toggle_rotation()

    def _generate_conformers(self) -> None:
        """The Structure menu's route into conformer generation.

        Delegates to the 3D viewer's own method rather than reimplementing
        the dialog and the service call: two routes to one action is the
        point, two implementations of it is what this project keeps
        finding as a bug.
        """
        if self._current_molecule() is None:
            QMessageBox.information(
                self, "Generate Conformers", "Select a molecule first."
            )
            return
        self._viewer3d.generate_conformers()

    def _adopt_conformer(self, molblock: str, view: object = None) -> None:
        """Redraw the molecule from the conformer shown in the 3D viewer.

        **STRUCTURES ONLY EVER WENT ONE WAY.** "Send to 3D Viewer Tab"
        has existed since the viewer did, and nothing came back -- so a
        conformer you had generated and chosen could not become the thing
        you were drawing on. Reported as "there doesn't seem to be an
        easy way to directly copy a conformer from our 3d viewer back
        into the 2d editor".

        **NOT `EditStructureCommand`**, which is what the first version
        of this used and which clears the conformer set. See
        `AdoptConformerCommand` for the measurement: it blanked the very
        viewer the button lives in.

        **THE EDITOR IS RELOADED EXPLICITLY, and that is load-bearing.**
        `MoleculeEditorWidget._on_molecule_changed` compares CANONICAL
        SMILES, deliberately, so that moving an atom does not yank the
        drawing out from under someone. Adopting changes coordinates and
        nothing else -- that is the whole design, since explicit
        hydrogens in the drawing would change what eight calculators
        report -- so the constitution is identical and that comparison
        correctly declines to reload. Without a reload the feature does
        nothing visible.

        It is handed to the COMMAND rather than done here, because undo
        and redo need it too and neither comes back through this method.
        See `AdoptConformerCommand._redraw`.
        """
        molecule = self._current_molecule()
        if molecule is None or not molblock:
            return
        try:
            command = AdoptConformerCommand(
                self._services.chemistry_engine,
                molecule,
                molblock,
                self._services.event_bus,
                view=view,
                # The editor's own method rather than one of this window's:
                # the command outlives this call on the undo stack, and a
                # bound method of the window would be a new reference into
                # it from something the window owns. `closeEvent` clears
                # the stack, which is what makes destruction safe here.
                on_applied=self._editor.set_molecule,
            )
        except StereochemistryConflict as exc:
            # Not an error to shrug at: the geometry would have made this
            # a different compound. Refused before anything was pushed.
            logger.warning("Refused a conformer that would change stereochemistry: %s", exc)
            QMessageBox.warning(
                self,
                "Use in 2D Editor",
                f"{exc}\n\nThe drawing has been left as it was. Pick a different "
                "conformer, or correct the stereochemistry in the editor first.",
            )
            return
        except Exception as exc:  # noqa: BLE001 - a bad conformer must not kill the window
            logger.exception("Could not adopt the conformer")
            QMessageBox.warning(self, "Use in 2D Editor", f"Could not use this conformer: {exc}")
            return
        self._undo_stack.push(command)
        # Shown, not merely loaded. The whole point is to carry on working
        # on it, and leaving the user on the 3D tab after a button called
        # "Use in 2D Editor" would be the navigation-claims-one-thing
        # problem the panel rail exists to avoid.
        self._center_tabs.setCurrentWidget(self._editor)
        # A molecule whose geometry cannot be drawn flat still gets a
        # correct drawing, and the user still pressed a button asking for
        # the geometry. Reported as "it didn't really do anything" on a
        # benzobicyclo[2.2.2]octane, where the honest answer is that this
        # shape has no flat orientation -- but nothing said so.
        if not command.follows_geometry:
            message = (
                f"{molecule.display_name}: redrawn, but this shape cannot be drawn flat "
                "without atoms overlapping, so the layout does not follow the 3D view."
            )
        elif command.crowded:
            # Actionable, which is why the orientation they chose is kept
            # rather than quietly replaced with a tidier one.
            message = (
                f"{molecule.display_name}: redrawn as you have it rotated -- but some "
                "atoms overlap at this angle. Turn the 3D view a little and try "
                "again, or use Structure > Redraw in 2D to lay it out flat."
            )
        else:
            message = f"{molecule.display_name}: redrawn as you have it rotated in 3D."
        # **A GEOMETRY CAN MAKE STEREOCHEMISTRY ASSIGNABLE**, and the app
        # says so rather than letting the molecule quietly become more
        # specific than it was drawn. See `chem/stereochemistry.py` for
        # why that is not the same as the structure having specified it.
        if command.stereo is not None and not command.stereo.quiet:
            message = f"{message[:-1]} -- and {command.stereo.describe()}."
        self.statusBar().showMessage(message, 10000)

    def _on_redraw_flat(self, _checked: bool = False) -> None:
        """Lay the current drawing out flat, keeping the conformers.

        Through a command, because it changes the drawing and Ctrl+Z has to
        take it back -- the project's rule for any structure-modifying
        action, and here it is also the thing that makes trying it safe.
        """
        molecule = self._current_molecule()
        if molecule is None or not molecule.molblock:
            return
        try:
            command = RedrawFlatCommand(
                self._services.chemistry_engine,
                molecule,
                self._services.event_bus,
                # The editor's own method, not one of this window's: see
                # `_adopt_conformer` for why a bound method of the window
                # would be a new reference into it from the undo stack.
                on_applied=self._editor.set_molecule,
            )
        except StereochemistryConflict as exc:
            # The same refusal the adopt path makes, and for the same
            # reason: a drawing that would make this a different compound
            # is not a drawing to offer.
            logger.warning("Refused a flat redraw that would change stereochemistry: %s", exc)
            QMessageBox.warning(
                self,
                "Redraw in 2D",
                f"{exc}" + chr(10) + chr(10) + "The drawing has been left as it was.",
            )
            return
        self._undo_stack.push(command)
        self._center_tabs.setCurrentWidget(self._editor)
        message = f"{molecule.display_name}: redrawn flat."
        if command.stereo is not None and not command.stereo.quiet:
            message = f"{message[:-1]} -- and {command.stereo.describe()}."
        self.statusBar().showMessage(message, 10000)

    def _insert_element_into_drawing(self, symbol: str, mass_number: int = 0) -> None:
        """Arm the 2D editor with an element chosen in the periodic table.

        Routed through the window rather than handing the dialog an editor
        reference, for the reason `_on_atom_fact_link` gives: a dialog that
        knows how to reach the canvas is a dialog that cannot be built in a
        test without one.

        The editor tab is REVEALED as well as armed. Arming a canvas the
        user cannot see is the same navigation-claims-one-thing-screen-
        shows-another problem the panel rail already exists to avoid --
        they would click the visible tab expecting an atom and get nothing.
        This is the deliberate BUTTON; `_arm_element` is the browse click,
        and it does not reveal.
        """
        self._arm_element(symbol, mass_number)
        self._center_tabs.setCurrentWidget(self._editor)

    def _arm_element(self, symbol: str, mass_number: int = 0) -> None:
        """Prime the canvas, and SAY SO.

        **Arming is invisible**, which is the cost of a click that both
        browses and arms: reading about iron leaves the canvas primed with
        iron, and the next canvas click deposits one. The status line is
        the mitigation, and it is worded to distinguish the two states --
        "ready to place" is about the canvas, where the element being
        SHOWN is about the table.

        `mass_number` is 0 for none, because a Qt signal cannot carry None
        and a real mass number is always at least 1.

        **AND IT ONLY SAYS SO IF IT REALLY ARMED.** The backend DROPS an
        arming before Ketcher is ready, deliberately -- a gesture replayed
        later would prime the canvas with an element the user has stopped
        thinking about. But this said "Ready to place: 13C" regardless,
        so the status line and the canvas disagreed with nothing on screen
        to say which was real. Measured in the running app: about two
        seconds after launch the arming is dropped, the active tool stays
        `SelectTool2`, and a click deposits nothing -- which is exactly
        the symptom this whole feature was built to fix, arriving through
        a different door.
        """
        chosen = mass_number or None
        label = f"{chosen}{symbol}" if chosen else symbol
        if not self._editor.set_atom_tool(symbol, chosen):
            self.statusBar().showMessage(
                f"Could not arm {label} \u2014 the 2D editor is still loading. "
                "Try again in a moment.",
                6000,
            )
            return
        self.statusBar().showMessage(
            f"Ready to place: {label} \u2014 click the 2D editor to put one down.",
            6000,
        )

    def _show_atom_context_menu(self, atom_index: int, x: int, y: int) -> None:
        """Our own menu, on a right-click that landed on an atom.

        **THE ATOM UNDER THE CURSOR, NEVER THE SELECTED ONE.** `main.jsx`
        hit-tests the click with Ketcher's own `findItem` and sends that
        atom's molfile position; using the current selection instead would
        pass every ordinary test and act on the wrong atom the moment
        somebody right-clicks away from what they had selected.

        Off an atom this is never called and Ketcher's own menu opens, so
        nothing the editor offers is taken away.
        """
        menu = self.build_atom_context_menu(atom_index)
        menu.exec(self._editor.mapToGlobal(QPoint(int(x), int(y))))

    def build_atom_context_menu(self, atom_index: int) -> QMenu:
        """The menu itself, built but NOT shown.

        **SPLIT FROM `exec()` SO A TEST CAN READ IT.** `QMenu.exec` spins
        its own modal event loop, so a test that raises the real menu
        hangs the suite on a window nobody can close -- measured, 42
        minutes before it was killed, and the same trap this file already
        records for a modal dialog in the drive harness. Patching `exec`
        out is not the fix either: it is a C++ slot, and monkeypatching it
        did not stop the block.

        So the building is a plain method returning a `QMenu`, the showing
        is the one line above, and the tests never call `exec` at all.
        """
        self._on_editor_atom_selected(atom_index)
        symbol = self._selected_atom_element() or "atom"

        menu = QMenu(self)
        isotopes = menu.addAction(f"Isotopes for this {symbol}...")
        isotopes.triggered.connect(self._show_isotopes_for_selection)
        inspector = menu.addAction("Show in Atom Inspector")
        inspector.triggered.connect(self._reveal_atom_inspector)
        menu.addSeparator()
        # **THE SAME OBJECT AS THE STRUCTURE MENU'S AND F7's**, so the tick
        # cannot say one thing here and another there -- the rule the CIP
        # action already follows, and the reason the label stays "Rotate 3D"
        # with a tick rather than becoming "Exit Rotate 3D" when it is on.
        #
        # A THIRD DOOR, because the first two were a button on one tab and a
        # key nobody is told about: "we definitely need ... a possible menu
        # item or a context right click or something ... because how would a
        # user ever figure that out?". This is a way IN; the ways OUT are on
        # the overlay itself, which is what covers the canvas once it is on.
        menu.addAction(self._rotate_action)
        menu.addAction(self._redraw_flat_action)
        menu.addSeparator()
        # CHANGES TO THE ATOM ITSELF, which Ketcher's own menu had and ours did not: replacing
        # its menu on an atom took them away. They go through the editor's own tools
        # (`apply_atom_change`), so each is one edit on its history and recomputes on the pause.
        # The atom and the change travel on the action, never in a closure (see below).
        # Created WITH its parent and then added, not `menu.addMenu(title)`: the latter's wrapper
        # is Python-owned, so when this method returns the submenu's C++ object is deleted and a
        # caller reading the menu (a test, the driver) meets "already deleted".
        element_menu = QMenu(f"Change {symbol} to", menu)
        menu.addMenu(element_menu)
        for element in _ATOM_MENU_ELEMENTS:
            action = element_menu.addAction(element)
            action.setData((atom_index, "element", element))
            action.triggered.connect(self._on_atom_change)
        for label, value in (("Add positive charge (+1)", "+1"), ("Add negative charge (\u22121)", "-1")):
            action = menu.addAction(label)
            action.setData((atom_index, "charge", value))
            action.triggered.connect(self._on_atom_change)
        delete = menu.addAction(f"Delete this {symbol}")
        delete.setData((atom_index, "delete", ""))
        delete.triggered.connect(self._on_atom_change)
        menu.addSeparator()
        # Kept by decision: replacing the menu must not cost the editor's
        # own dialog, which is the one thing it had that we do not.
        editor_edit = menu.addAction("Edit... (the editor's own)")
        # WHICH ATOM TRAVELS ON THE ACTION, never in a closure. A menu is
        # built per right-click, so a self-capturing lambda here rooted one
        # more action on every one of them -- see `jobs_panel.py` for the
        # measurement and `test_no_signal_is_connected_to_a_self_capturing_lambda`
        # for the invariant.
        editor_edit.setData(atom_index)
        editor_edit.triggered.connect(self._on_editor_atom_edit)
        return menu

    def _on_drawing_setting_changed(self, event: SettingsChanged) -> None:
        if event.key == APPEARANCE.key:
            self._show_theme_choice()
        elif event.key == DRAWING_BOND_KEYS.key:
            self._editor.set_bond_keys_enabled(bool(self._settings.preference(DRAWING_BOND_KEYS)))
        elif event.key == DRAWING_BOND_CLICK.key:
            self._editor.set_bond_click_enabled(bool(self._settings.preference(DRAWING_BOND_CLICK)))

    def _on_bond_order_key(self, bond_index: int, order: int) -> None:
        """A number key pressed over a hovered bond: set its order, as one undoable edit.

        **THE SAME ROUTE AS THE ATOM MENU'S CHANGES, for the same reasons**: the application
        makes the change (`ChemistryEngine.edit_bond`) and pushes an `EditStructureCommand`, so it
        is one entry on the undo stack, recomputes like any deliberate change, and the canvas
        follows through the reload every undo already uses. Ketcher does nothing with a number key
        over a bond, and its bond tool cannot be driven by a synthetic event.

        A bond that already has that order is left alone WITHOUT an undo entry. A bond the change
        cannot honour (aromatic, query, wedge, or one that would break a valence) is left as it
        was and the reason goes in the status bar; that is a refusal, not an error.
        """
        molecule = self._current_molecule()
        if molecule is None or not molecule.molblock:
            return
        engine = self._services.chemistry_engine
        try:
            edited = engine.edit_bond(molecule.molblock, int(bond_index), int(order))
        except StructureEditError as error:
            self.statusBar().showMessage(str(error), 8000)
            return
        if edited == molecule.molblock:
            return
        self._undo_stack.push(
            EditStructureCommand(engine, molecule, edited, self._services.event_bus)
        )

    def _on_atom_change(self, _checked: bool = False) -> None:
        """Apply the change an atom-menu action carries: an undoable edit of the STRUCTURE.

        **APPLICATION-SIDE, NOT THROUGH KETCHER'S TOOLS.** The first attempt armed Ketcher's atom
        and charge tools and delivered synthetic clicks; the tool armed and the click changed
        nothing, because its tools read pointer state a synthetic event does not carry (the same
        wall the hover spike met). The project's own rule is the better route anyway: a
        structure-modifying action is an `EditStructureCommand`, so it is one undo entry, it goes
        through the same recompute as any deliberate change, and the canvas follows through the
        reload every undo already uses. An invalid change (a pentavalent carbon) is REFUSED with
        the reason in the status bar instead of being drawn.
        """
        action = self.sender()
        payload = action.data() if action is not None else None
        molecule = self._current_molecule()
        if not payload or molecule is None or not molecule.molblock:
            return
        atom_index, change, value = payload
        engine = self._services.chemistry_engine
        try:
            edited = engine.edit_atom(molecule.molblock, int(atom_index), str(change), str(value))
        except StructureEditError as error:
            self.statusBar().showMessage(str(error), 8000)
            return
        self._undo_stack.push(
            EditStructureCommand(engine, molecule, edited, self._services.event_bus)
        )

    def _on_editor_atom_edit(self, _checked: bool = False) -> None:
        """Reads the atom index back off the action that sent it."""
        action = self.sender()
        if action is None:
            return
        index = action.data()
        if index is None:
            return
        self._editor.open_atom_editor(int(index))

    def _reveal_atom_inspector(self, _checked: bool = False) -> None:
        """Show the panel and let it keep the atom the menu was opened on."""
        panel = self._atom_inspector_panel
        dock = panel.parentWidget()
        while dock is not None and not isinstance(dock, QDockWidget):
            dock = dock.parentWidget()
        if dock is not None:
            dock.show()
            dock.raise_()
        self._on_panel_chosen("Atom_Inspector")

    def _show_isotopes_for_selection(self, _checked: bool = False) -> None:
        """Open the periodic table on the Isotopes tab for the selected atom.

        One method behind every door -- the Structure menu, the Atom
        Inspector's button, and whatever the Ketcher context menu ends up
        being able to offer -- so the three cannot come to mean slightly
        different things.

        With no atom selected it still opens, on whatever element the
        table was showing: the tab is worth reading on its own, and
        refusing to open a browsing window because nothing is selected
        would be the more annoying of the two behaviours.
        """
        self._show_periodic_table()
        dialog = getattr(self, "_periodic_table_dialog", None)
        if dialog is None:  # pragma: no cover - defensive
            return
        symbol = self._selected_atom_element()
        if symbol:
            dialog.select(symbol)
        for index in range(dialog._tabs.count()):
            if dialog._tabs.tabText(index) == "Isotopes":
                dialog._tabs.setCurrentIndex(index)
                break

    def _insert_nuclide_into_drawing(self, symbol: str, mass_number: int) -> None:
        """Say what still has to happen after a decay product is armed.

        **THE CANVAS HAS NO ATOM YET.** `insert_requested` has already
        fired and armed the atom TOOL -- the user still places it -- so at
        this instant there is nothing to write a mass number onto. The
        alternative is remembering an isotope across a gesture this
        application does not own, and an isotope that lands on whatever
        the user draws several actions later is worse than one they were
        asked for.

        So it uses the mass number to give a specific instruction rather
        than to pretend. The element half of "click one and paste it in
        the 2D editor" is done; this names the other half exactly.
        """
        self.statusBar().showMessage(
            f"{symbol} armed — click the canvas to place it, then select it "
            f"and apply {symbol}-{mass_number} from the Isotopes tab.",
            9000,
        )

    def _build_fact_link_router(self) -> FactLinkRouter:
        """Every `FactLink` target this application can follow.

        **THE MAP IS THE VOCABULARY.** `FactLink.target` is deliberately open
        so a new destination does not change that class, so a target with no
        entry here is UNKNOWN by construction rather than by comparison
        against a second list that would rot.

        Four of these were missing and their links were dead buttons -- see
        `ui/fact_link_router.py` for the measurement. A handler returns
        whether it opened something, so declining is an ordinary answer
        rather than an exception.
        """
        return FactLinkRouter(
            {
                "periodic_table": self._link_to_periodic_table,
                "structure_check": self._link_to_structure_check,
                "interactions": self._link_to_interactions,
                "atom_report": self._link_to_atom_report,
                "calculator_inspector": self._link_to_calculator_inspector,
                "nmr_view": self._link_to_nmr_view,
                "ir_view": self._link_to_ir_view,
                "spatial_view": self._link_to_spatial_view,
                "pka_view": self._link_to_pka_view,
            }
        )

    def _link_to_pka_view(self, params: dict) -> bool:
        """Open the shared pKa window for the molecule named on the link."""
        uuid = params.get("molecule_uuid")
        if not uuid:
            return False
        return self._open_pka_view(str(uuid))

    def _pka_payload(self, molecule_uuid: str):
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        store_service = self._services.result_store_service
        if molecule is None or store_service is None:
            return None, None, None
        found: dict[str, object] = {}
        for stored in store_service.store.fresh_results(
            molecule_uuid, store_service.fingerprints_for(molecule)
        ):
            found[result_id_of(stored.result)] = stored.result
        return molecule, found.get("pka"), found.get("pka_microspecies")

    def _open_pka_view(self, molecule_uuid: str) -> bool:
        existing = self._pka_views.get(molecule_uuid)
        window = existing() if existing is not None else None
        if window is not None:
            molecule, pka, curve = self._pka_payload(molecule_uuid)
            if molecule is None:
                window.close()
                return False
            window.set_payload(molecule, pka, curve)
            window.show()
            window.raise_()
            window.activateWindow()
            return True
        molecule, pka, curve = self._pka_payload(molecule_uuid)
        if molecule is None:
            return False
        from openchem.ui.dialogs.pka_view_dialog import PkaViewDialog

        dialog = PkaViewDialog(self._services.chemistry_engine, molecule, parent=self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.set_payload(molecule, pka, curve)
        dialog.setProperty(_PKA_VIEW_UUID_PROPERTY, molecule_uuid)
        dialog.destroyed.connect(self._on_pka_view_destroyed)
        self._pka_views[molecule_uuid] = weakref.ref(dialog)
        dialog.show()
        return True

    def _on_pka_view_destroyed(self, *_args) -> None:
        """Drop the closed window's slot. Payload is on the sender, not a lambda."""
        dialog = self.sender()
        uuid = ""
        if dialog is not None:
            try:
                uuid = str(dialog.property(_PKA_VIEW_UUID_PROPERTY) or "")
            except RuntimeError:
                uuid = ""
        if uuid:
            self._pka_views.pop(uuid, None)
            return
        for key, ref in list(self._pka_views.items()):
            if ref() is None:
                self._pka_views.pop(key, None)

    def _refresh_pka_view(self, molecule_uuid: str) -> None:
        existing = self._pka_views.get(molecule_uuid)
        window = existing() if existing is not None else None
        if window is None:
            return
        molecule, pka, curve = self._pka_payload(molecule_uuid)
        window.set_payload(molecule, pka, curve)

    def _on_molecule_changed_for_pka(self, event) -> None:
        self._refresh_pka_view(event.molecule_uuid)

    def _link_to_spatial_view(self, params: dict) -> bool:
        """One declared picture, drawn on a 3D model.

        Reached from the results reader's Visualizations list rather than
        from a result KIND -- a spatial annotation is declared by a report,
        whose kind is already report-shaped, so there is no `rich_view` to
        carry it. The panel answers whether it could: a report with no
        annotation, and a molecule with no conformer, are both refusals the
        reader is told about rather than a button that does nothing.
        """
        report_id = params.get("report_id")
        if not report_id:
            return False
        if str(report_id).startswith("qc:"):
            return self._link_to_qc_spatial_view(str(report_id))
        index = params.get("annotation_index") or 0
        return self._property_panel.open_spatial_view(str(report_id), int(index))

    def _link_to_qc_spatial_view(self, report_id: str) -> bool:
        """This Quantum run's dipole on this run's geometry — never the live calculator."""
        from openchem.ui.dialogs.spatial_result_dialog import QC_RUN_GEOMETRY_CAVEAT, SpatialResultDialog
        from openchem.ui.history_entries import QC_PREFIX, entry_from_quantum_run
        from openchem.chem.qc_dipole import run_geometry_molblock

        if not report_id.startswith(QC_PREFIX):
            return False
        run_id = report_id[len(QC_PREFIX):]
        service = self._services.result_store_service
        project = self._session.project
        if service is None or project is None:
            return False
        run = service.qc_runs.get(run_id)
        if run is None:
            return False
        molecule = project.find_molecule(run.molecule_uuid)
        molblock = run_geometry_molblock(run, molecule)
        if not molblock:
            return False
        fingerprints = service.fingerprints_for(molecule) if molecule is not None else {}
        entry = entry_from_quantum_run(run, fingerprints, 0, molecule=molecule)
        if not entry.spatial:
            return False
        dialog = SpatialResultDialog(entry, molblock, self, caveat=QC_RUN_GEOMETRY_CAVEAT)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.show()
        dialog.raise_()
        return True

    def _link_to_periodic_table(self, params: dict) -> bool:
        self._show_periodic_table()
        dialog = getattr(self, "_periodic_table_dialog", None)
        symbol = params.get("symbol")
        if dialog is None:
            return False
        if symbol:
            dialog.select(symbol)
        return True

    def _link_to_structure_check(self, _params: dict) -> bool:
        self._structure_check_dock.show()
        self._structure_check_dock.raise_()
        return True

    def _link_to_interactions(self, _params: dict) -> bool:
        parent = self._interactions_panel.parentWidget()
        if parent is None:
            return False
        parent.show()
        parent.raise_()
        return True

    def _link_to_atom_report(self, params: dict) -> bool:
        """`bond_report`'s "Inspect C7" -- select that atom in the inspector.

        `select_atom` bounds-checks, so an index the current molecule does not
        have is refused there rather than here.
        """
        index = params.get("atom_index")
        if index is None:
            return False
        self._on_panel_chosen("Atom_Inspector")
        self._atom_inspector_panel.select_atom(int(index))
        return True

    def _link_to_calculator_inspector(self, params: dict) -> bool:
        """Two shapes, because two producers emit this target.

        `atom_report` names a `calculator_id` -- a per-atom dataset the
        inspector is already holding -- and `molecule_report` names a
        `descriptor_id`, whose home is the Properties panel row. They are the
        same destination in the sense that both mean "show me the tool this
        came from", and different in where that tool is.
        """
        report_id = params.get("report_id")
        molecule_uuid = str(params.get("molecule_uuid") or "")
        if report_id and molecule_uuid:
            # The pane that sent the link names its molecule. Properties may be
            # showing a different one, and its cache must not answer for both.
            result = self._stored_result(molecule_uuid, str(report_id))
            if result is None:
                return False
            return self._property_panel.open_result_inspector(result)
        if report_id:
            # THE RESULTS READER'S SHAPE. It holds a summary VIEW, which is
            # deliberately not the result, so "open this properly" has to come
            # back to whoever kept the result -- the Properties panel. Same
            # destination as the two below; what differs is which store the
            # thing being shown lives in.
            return self._property_panel.open_retained_result(str(report_id))
        calculator_id = params.get("calculator_id")
        if calculator_id:
            dataset = self._atom_inspector_panel.retained_result("per_atom", calculator_id)
            return self._property_panel.open_result_inspector(dataset)
        descriptor_id = params.get("descriptor_id")
        if descriptor_id:
            self._reveal_descriptor(str(descriptor_id))
            return True
        return False

    def _link_to_nmr_view(self, params: dict) -> bool:
        """`atom_report` names a `spectrum_type`; `molecule_report` names
        nothing and just means "open NMR"."""
        report_id = params.get("report_id")
        if report_id:
            return self._property_panel.open_retained_result(str(report_id))
        spectrum_type = params.get("spectrum_type")
        if spectrum_type:
            spectrum = self._atom_inspector_panel.retained_result("spectra", spectrum_type)
            return self._property_panel.open_result_inspector(spectrum)
        # No spectrum named: reveal the panel that owns NMR rather than
        # guessing which spectrum was meant, and select its NMR tab.
        self._on_panel_chosen("Quantum_Chemistry")
        self._quantum_chemistry_panel.show_spectrum_tab("nmr")
        return True

    def _link_to_ir_view(self, params: dict) -> bool:
        """Mirrors `_link_to_nmr_view` exactly -- `context["spectra"]`
        holds NMR and vibrational spectra identically (`atom_inspector_
        panel._on_spectrum` is type-agnostic), so the same `retained_
        result("spectra", spectrum_type)` lookup already works for IR.
        `molecule_report.py::collect_spectra` names nothing and just
        means "open IR"; no `atom_report`-level `ir_view` emission exists
        (a vibrational spectrum cannot carry a per-atom fact, see that
        collector's own comment), so `report_id`/`spectrum_type` are
        handled here only for parity with `nmr_view`'s shape, not because
        anything emits them today.

        `IrViewWidget` is a TAB inside the Quantum Chemistry panel, not a
        viewer a result can be handed to directly (same as `nmr_view`'s
        own no-spectrum-named case), so the fallback below reveals the
        panel AND selects the IR tab (`show_spectrum_tab`), which is cheap
        because the panel already owns the tab widget.
        """
        report_id = params.get("report_id")
        if report_id:
            return self._property_panel.open_retained_result(str(report_id))
        spectrum_type = params.get("spectrum_type")
        if spectrum_type:
            spectrum = self._atom_inspector_panel.retained_result("spectra", spectrum_type)
            return self._property_panel.open_result_inspector(spectrum)
        # No spectrum named: reveal the panel that owns IR rather than
        # guessing which spectrum was meant, and select its IR tab.
        self._on_panel_chosen("Quantum_Chemistry")
        self._quantum_chemistry_panel.show_spectrum_tab("ir")
        return True

    def _on_atom_fact_link(self, link) -> None:
        """Follow a fact's cross-link to the tool that produced it.

        The inspector answers "what is known"; each tool still owns "show
        me that properly". Routing lives here because the panel should not
        have to know how to open a dialog -- that keeps it constructible
        in a test without a window.

        **AND THE OUTCOME IS ALWAYS VISIBLE.** This was an `if/elif` chain
        that fell off the end, so a link naming any of four real targets
        rendered a button and did nothing. A silent no-op is
        indistinguishable from a broken control.
        """
        result = self._fact_link_router.follow(link)
        if not result.opened:
            self.statusBar().showMessage(result.message, 10000)

    def _toggle_oxidation_states(self, checked: bool) -> None:
        """Mirror of the panel's own checkbox.

        Raises the panel when switched on: an overlay nobody can see is
        indistinguishable from one that does not work, and the panel may
        well be behind another tab when this is chosen from the menu.
        """
        self._structure_check_panel.set_oxidation_states_visible(checked)
        if checked:
            self._structure_check_dock.show()
            self._structure_check_dock.raise_()

    def _show_structure_check_panel(self) -> None:
        self._structure_check_dock.show()
        self._structure_check_dock.raise_()
        self._check_current_structure()

    def _undo_hint(self) -> str:
        """"<key> undoes it", naming the key Undo has NOW.

        The user can rebind Undo (Settings > Keyboard) or clear it, so a message
        that hardcodes Ctrl+Z tells them to press a key that may do something
        else. With no shortcut it points at the menu entry instead.
        """
        entry = self._shortcuts.entry("undo")
        if entry is not None and entry.current:
            return f"{entry.current} undoes it."
        return "Edit > Undo undoes it."

    def _apply_structure_fix(self, fix_id: str, molblock: str) -> None:
        """Run a quick fix, through the undo stack.

        Every fix goes through `EditStructureCommand` for the same reason
        paste does: a repair that cannot be undone is worse than the issue
        it fixed, and this is the one place the app rewrites somebody's
        structure without them drawing anything.
        """
        molecule = self._current_molecule()
        if molecule is None:
            return
        service = self._services.structure_check_service
        fix = service.fix_for(fix_id)
        try:
            repaired = service.apply_fix(fix_id, molblock)
        except Exception as exc:
            self.statusBar().showMessage(f"That fix could not be applied: {exc}", 6000)
            return
        if repaired == molblock:
            self.statusBar().showMessage("That fix would not change this structure.", 4000)
            return
        self._undo_stack.push(
            EditStructureCommand(
                self._services.chemistry_engine, molecule, repaired, self._services.event_bus
            )
        )
        self._editor.set_molecule(molecule)
        label = fix.label if fix is not None else fix_id
        self.statusBar().showMessage(f"Applied '{label}'. {self._undo_hint()}", 4000)

    def _publish_molecule_snapshot(self, molecule: MoleculeModel) -> None:
        """Gives plugins (which have no access to SessionManager/ProjectModel)
        a read-only view of identity fields DescriptorComputed/MoleculeChanged
        don't carry — see MoleculeSnapshotUpdated in events/events.py."""
        energies = [c.energy for c in molecule.conformers if c.energy is not None]
        self._services.event_bus.publish(
            MoleculeSnapshotUpdated(
                molecule_uuid=molecule.uuid,
                display_name=molecule.display_name,
                canonical_smiles=molecule.canonical_smiles,
                inchi=molecule.inchi,
                inchikey=molecule.inchikey,
                conformer_count=len(molecule.conformers),
                lowest_conformer_energy=min(energies) if energies else None,
            )
        )

    def _on_conformers_ready(self, event: ConformersReady) -> None:
        molecule = self._current_molecule()
        if molecule is None or molecule.uuid != event.molecule_uuid:
            return
        # The ORCA-optimized conformers already on the molecule are carried over unless the user turned that
        # off in Settings > Conformers: an optimization is the expensive thing in the list.
        conformers = with_kept_quantum_optimized(
            event.conformers, molecule.conformers, bool(self._settings.preference(CONFORMER_KEEP_OPTIMIZED))
        )
        command = SetConformersCommand(
            molecule, conformers, self._services.event_bus, kept=len(conformers) - len(event.conformers)
        )
        self._undo_stack.push(command)
        if event.optimize_lowest:
            self._optimize_lowest_generated(molecule, event.conformers, event.optimize_provider)

    def _orca_generation_offer(self, molecule) -> OrcaGenerationOffer:
        """What the Generate Conformers window can promise about the optional ORCA step for `molecule`."""
        if molecule is None:
            return OrcaGenerationOffer(False, "Select a molecule first.")
        choices = self._services.quantum_chemistry_service.optimization_choices()
        ready = [c for c in choices if c.available]
        if not ready:
            return OrcaGenerationOffer(
                False, "ORCA is not set up. Choose its executable in Settings > External Tools to enable this."
            )
        # ORCA first when it is set up (it is first in the list), otherwise the first engine that is.
        ok, text = self._quantum_chemistry_panel.optimization_offer(molecule, ready[0].provider_id)
        if len(ready) < 2:
            return OrcaGenerationOffer(ok, text, tuple(ready))
        texts = tuple((c.provider_id, self._quantum_chemistry_panel.optimization_offer(molecule, c.provider_id)[1]) for c in ready)
        return OrcaGenerationOffer(ok, text, tuple(ready), texts)

    def _optimize_lowest_generated(self, molecule: MoleculeModel, generated: list, provider_id: str = "orca") -> None:
        """The Generate Conformers window's "also ORCA-optimize the lowest-energy conformer", once the set is in.

        **LOWEST OF THE CONFORMERS JUST GENERATED**, by force-field energy: the ORCA geometries the molecule keeps
        from an earlier run have no force-field energy to compare, and `canonical_conformer` (which prefers them)
        is exactly the wrong question here. The run is the Quantum Chemistry panel's own Run on that conformer, so
        its slot is recorded and the optimized geometry replaces it where it stands. **Whatever stops it is said in
        the status bar**: the conformers are installed either way, and a person who ticked the box and sees no job
        has to be told why.
        """
        ranked = [(c.energy, index) for index, c in enumerate(generated) if c.energy is not None]
        if not ranked:
            self.statusBar().showMessage(
                "Conformers generated. None of them has an energy, so there is no lowest one to ORCA-optimize.", 12000
            )
            return
        lowest = generated[min(ranked)[1]]
        engine_name = next((c.name for c in self._services.quantum_chemistry_service.optimization_choices() if c.provider_id == provider_id), provider_id)
        reason = self._quantum_chemistry_panel.start_optimization(molecule.uuid, lowest.conformer_id, provider_id)
        if reason:
            self.statusBar().showMessage(
                f"Conformers generated. The lowest-energy one was not {engine_name}-optimized: {reason}", 15000
            )
            return
        slot = next(i for i, c in enumerate(molecule.conformers) if c.conformer_id == lowest.conformer_id) + 1
        self.statusBar().showMessage(
            f"Conformers generated. {engine_name} is optimizing conformer {slot} of {len(molecule.conformers)}, the "
            "lowest in energy; follow or cancel it in the Jobs panel.",
            15000,
        )

    def _on_conformers_changed(self, event: ConformersChanged) -> None:
        # Fires after SetConformersCommand/AddConformerCommand redo AND
        # undo, and after ConformersInvalidated's own ConformersChanged
        # (EditStructureCommand) -- one handler covers "conformers just
        # appeared," "conformer generation was undone," and "structure
        # edited, conformers cleared" alike. Shape descriptors need a real
        # 3D conformer rather than the flat 2D molblock to compute for
        # real, which is what `GEOMETRY` asks for.
        #
        # ASKS FOR A POLICY, DOES NOT PICK A STRUCTURE. This used to call
        # `canonical_conformer(molecule)` and pass `.molblock` -- half of
        # `select_calculation_input`, reimplemented here, without its
        # validation: an unparseable conformer took every descriptor down
        # as FAILED instead of falling back to the drawing, and a stored
        # conformer that was not actually 3D was used anyway. With no
        # conformers `GEOMETRY` returns the drawing, so this still reverts
        # to "needs a conformer" exactly as before.
        molecule = self._current_molecule()
        if molecule is None or molecule.uuid != event.molecule_uuid:
            return
        self._services.descriptor_service.request_descriptors(molecule, GEOMETRY)
        self._publish_molecule_snapshot(molecule)

    def _on_quantum_job_state(self, event: QuantumChemistryJobStateChanged) -> None:
        """The status bar names a running ORCA job. The Jobs dock keeps the cancel button."""
        if event.message:
            self.statusBar().showMessage(event.message)

    def _on_quantum_chemistry_result_ready(self, event: QuantumChemistryResultReady) -> None:
        molecule = self._session.project.find_molecule(event.molecule_uuid) if self._session.project else None
        if molecule is None:
            return
        # **THE STRUCTURE GATE, BEFORE ANYTHING IS INSTALLED OR SHOWN.** Nothing cancels an ORCA job when its
        # molecule is edited, so it can land on a structure it was not run on: its geometry would be appended
        # to the edited molecule and its numbers shown as that molecule's (`DescriptorComputed` with no
        # version means "the current one"). The submitted canonical SMILES against the current one decides,
        # and it does NOT ask whether conformers existed or whether `ConformersInvalidated` fired: that event
        # is only published when there are conformers to clear, so a molecule that held none (the generation
        # undone, then the structure edited) never raises it. Fails closed: an empty identity is withheld.
        # The job's own run history and fingerprinted results are already recorded and stay as they are.
        if not same_structure(event.structure_identity, molecule.canonical_smiles):
            self.statusBar().showMessage(
                "The structure was edited while the ORCA job ran, so its geometry and numbers were not "
                "applied to the current structure. The finished run is still in the job history.",
                15000,
            )
            return
        # Descriptors reuse the EXISTING DescriptorComputed mechanism
        # (PropertyPanel already displays these) rather than inventing a
        # separate quantum-chemistry-specific display path -- descriptors
        # were never cached on the molecule to begin with (see
        # docs/ARCHITECTURE.md), so ORCA's results are just another provider's
        # values, not a special case.
        for descriptor in event.descriptors:
            self._services.event_bus.publish(DescriptorComputed(descriptor=descriptor))

        if event.conformer is None:
            return
        # An ORCA-optimized geometry takes the SLOT of the conformer it was optimized from, so 7 of 20 stays
        # 7 of 20 and the viewer lands on it (`ConformersChanged.show_conformer_id`). It then becomes the
        # geometry every later calculation uses (`canonical_conformer`), so it first takes the drawing-atom
        # map of that source.
        located = find_source_conformer(molecule.conformers, event.input_fingerprint)
        conformer = with_source_atom_map(
            event.conformer, molecule.conformers, event.input_fingerprint, self._services.chemistry_engine
        )
        if located is None:
            # No single source to take the place of (a Boltzmann run's lowest conformer), or the conformers
            # were regenerated while the job ran with the structure unchanged: the geometry is still the
            # user's, so it is added, and shown, rather than dropped.
            command = AddConformerCommand(molecule, conformer, self._services.event_bus, show=True)
        else:
            _slot, source = located
            conformer = with_optimization_origin(conformer, source.conformer_id, event.source_slot)
            command = ReplaceConformerCommand(molecule, source, conformer, self._services.event_bus)
        self._undo_stack.push(command)

    def _on_docking_result_ready(self, event: DockingResultReady) -> None:
        if self._session.project is None:
            return
        command = SetDockingResultCommand(self._session.project, event.result)
        self._undo_stack.push(command)

        if not event.result.poses:
            return
        receptor = self._session.project.find_macromolecule(event.result.receptor_macromolecule_uuid)
        if receptor is None:
            return
        self._macromolecule_viewer.load_macromolecule(receptor.structure_text, receptor.source_format)
        best_pose = min(event.result.poses, key=lambda p: p.binding_affinity_kcal_mol)
        self._macromolecule_viewer.load_additional_structure(best_pose.pose_molblock, "mol", "docked ligand")
        # Colour the binding site from the interaction analysis this pose
        # already carries (chem/pose_analysis.py wrote it into metadata when
        # the job finished) -- blue where the ligand hydrogen-bonds, red
        # where it clashes. Empty for a pose with neither, which correctly
        # clears rather than leaving a previous pose's colouring behind.
        self._macromolecule_viewer.apply_visualizations(
            build_interaction_layers(best_pose.metadata)
        )
        self._showed_a_pose = True
        self._last_pose_receptor_uuid = receptor.uuid
        self._center_tabs.setCurrentWidget(self._macromolecule_viewer.widget())

    # --- structure clipboard ---------------------------------------------------

    def _copy_structure_as(self, kind: str) -> None:
        """Put one representation of the current structure on the clipboard.

        Most structures have no verified IUPAC name (the naming benchmark
        puts even PubChem's coverage well short of complete), so an
        identifier is routinely the only way to refer to a molecule at
        all -- which is why this is a menu action rather than an export
        dialog.
        """
        molecule = self._current_molecule()
        if molecule is None or not molecule.molblock:
            self.statusBar().showMessage("Select a molecule with a structure first.", 5000)
            return
        if kind == "molfile":
            text = molecule.molblock
        else:
            text = identifier_for_molblock(molecule.molblock, kind)
        if not text:
            # identifier_for_molblock returns "" for a structure it cannot
            # parse rather than raising, so an empty result is the normal
            # failure and belongs in the status bar, not a modal.
            self.statusBar().showMessage(f"Could not produce a {kind} for this structure.", 5000)
            return
        QGuiApplication.clipboard().setText(text)
        self.statusBar().showMessage(f"Copied {kind} to the clipboard.", 3000)

    def _paste_structure(self) -> None:
        """Replace the current molecule's structure with whatever is on the clipboard.

        Accepts a molfile, an InChI or a SMILES without being told which
        (see chem/structure_clipboard.py). Routed through
        `EditStructureCommand` so it lands on the undo stack like any
        in-canvas edit -- pasting over a structure you meant to keep has to
        be Ctrl+Z-able.
        """
        molecule = self._current_molecule()
        if molecule is None:
            self.statusBar().showMessage("Select a molecule to paste into first.", 5000)
            return
        parsed = parse_structure_text(QGuiApplication.clipboard().text())
        if parsed is None:
            self.statusBar().showMessage(
                "The clipboard does not contain a structure (expected SMILES, InChI or a molfile).",
                6000,
            )
            return
        self._undo_stack.push(
            EditStructureCommand(
                self._services.chemistry_engine, molecule, parsed.molblock, self._services.event_bus
            )
        )
        self._editor.set_molecule(molecule)
        self.statusBar().showMessage(f"Pasted a structure from {parsed.source_format}.", 3000)

    def _duplicate_molecule(self, molecule: MoleculeModel | None = None) -> None:
        """Copy `molecule` (default: the selected one) into a new one, structure and all.

        This is the "draw aziridine, now make azirine from it" path: the
        alternative was redrawing the second molecule from scratch,
        because there was no way to get a structure out of one molecule
        and into another at all.

        Conformers are deliberately NOT copied. They belong to the
        geometry that produced them, and the reason to duplicate a
        molecule is almost always to change it -- carrying them over would
        leave conformers describing a structure that no longer exists,
        which is the same staleness `EditStructureCommand` already clears
        on an edit.
        """
        molecule = molecule if molecule is not None else self._current_molecule()
        if molecule is None:
            self.statusBar().showMessage("Select a molecule to duplicate first.", 5000)
            return
        project = self._session.project
        if project is None:
            return
        # "X copy", not "X 2": the plain numeric suffix is for new empty
        # molecules, and applying it here produced "New molecule 3 2",
        # which reads as a version number rather than a copy.
        copy = MoleculeModel(
            display_name=project.unique_molecule_name(f"{molecule.display_name} copy")
        )
        if molecule.molblock:
            self._services.chemistry_engine.set_structure_from_molblock(copy, molecule.molblock, allow_hypervalent=True)
        self.add_molecule(copy)
        self.statusBar().showMessage(f"Duplicated as '{copy.display_name}'.", 3000)

    def _rename_molecule(self) -> None:
        molecule = self._current_molecule()
        if molecule is None:
            self.statusBar().showMessage("Select a molecule to rename first.", 5000)
            return
        new_name, accepted = QInputDialog.getText(
            self, "Rename Molecule", "Name:", text=molecule.display_name
        )
        new_name = new_name.strip()
        if not accepted or not new_name or new_name == molecule.display_name:
            return
        self._undo_stack.push(
            RenameMoleculeCommand(molecule, new_name, self._services.event_bus)
        )

    def _on_component_choice_requested(self, molecule_uuid: str, component_smiles: str) -> None:
        """Push the choice of component as an undoable command (a repeat of the stored choice is not one)."""
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        if molecule is None or molecule.component_choice == component_smiles:
            return
        self._undo_stack.push(ChooseComponentCommand(molecule, component_smiles, self._services.event_bus))

    def _on_multiplicity_requested(self, molecule_uuid: str, multiplicity: object) -> None:
        """Push the multiplicity the person set in the Quantum Chemistry panel as an undoable command."""
        project = self._session.project
        molecule = project.find_molecule(molecule_uuid) if project is not None else None
        if molecule is None or molecule.multiplicity == multiplicity:
            return
        self._undo_stack.push(SetMultiplicityCommand(molecule, multiplicity, self._services.event_bus))

    def _identify_structure(self, molecule: MoleculeModel | None = None) -> None:
        """Ask PubChem what this structure is.

        Opening the dialog sends nothing -- it shows what WOULD be sent and
        waits for a button, per the privacy policy stated in
        chem/naming_providers.py.
        """
        molecule = molecule if molecule is not None else self._current_molecule()
        if molecule is None or not molecule.molblock:
            self.statusBar().showMessage("Select a molecule with a structure first.", 5000)
            return
        smiles = identifier_for_molblock(molecule.molblock, "smiles")
        inchikey = identifier_for_molblock(molecule.molblock, "inchikey")
        if not smiles:
            self.statusBar().showMessage("This structure could not be read for lookup.", 5000)
            return
        StructureLookupDialog(smiles, inchikey, self).exec()

    def _current_molecule(self) -> MoleculeModel | None:
        if self._session.project is None or self._session.selected_molecule_uuid is None:
            return None
        return self._session.project.find_molecule(self._session.selected_molecule_uuid)

    def _send_to_3d_viewer(self) -> None:
        """Bridges the 2D Editor to the "3D Viewer" tab (3Dmol.js) --
        which already has style switching (stick/ball-stick/sphere/line,
        `MoleculeViewer3DWidget._style_combo`) and the LogP/partial-charge
        color-by/Property Inspector integration Ketcher's own Miew dialog
        doesn't have. If no conformer exists yet, requests one first (same
        provider/count/optimize choice "Generate Conformers..." already
        uses) rather than sending an empty 3D view.
        """
        molecule = self._current_molecule()
        if molecule is None:
            return
        if not molecule.conformers:
            self._services.conformer_service.request_conformers(molecule, 10, optimize=True)
        self._center_tabs.setCurrentWidget(self._viewer3d)

    # --- UIRegistry protocol (see plugins/ui_registry.py) -----------------------
    # PluginManager depends on these methods structurally, never on
    # MainWindow itself. `add_molecule` is the fifth one, defined above under
    # "molecule lifecycle" since it shares `_new_molecule`'s implementation.

    def add_panel(
        self,
        panel_id: str,
        widget_factory: Callable[[], QWidget],
        group: str = DEFAULT_GROUP,
    ) -> None:
        if panel_id in self._plugin_panels:
            self.remove_panel(panel_id)
        widget = widget_factory()
        dock = self._add_dock(panel_id, widget, Qt.DockWidgetArea.RightDockWidgetArea)
        self._plugin_panels[panel_id] = dock
        self._right_docks.append(dock)
        dock.visibilityChanged.connect(self._on_plugin_dock_visibility_changed)
        # `group` is optional and defaults to Extensions, so the
        # `UIRegistry` signature this promises plugins does not change and
        # a plugin that knows nothing about groups is still reachable the
        # moment it loads.
        self._panel_rail.register(panel_id, panel_id, group)
        menu_layout.insert_sorted(self._panels_menu or self._view_menu, dock.toggleViewAction())
        dock.setVisible(False)

    def _on_plugin_dock_visibility_changed(self, visible: bool) -> None:
        """A plugin panel shown by any route is put in the layout first if it has no place in it.

        `_show_only_right_dock` does this for the rail and `reveal_panel`; the View menu's toggle for the panel
        shows the dock directly and would otherwise leave it at the window's top-left corner. See
        `_ensure_in_layout`.
        """
        dock = self.sender()
        if visible and isinstance(dock, QDockWidget):
            self._ensure_in_layout(dock)

    def remove_panel(self, panel_id: str) -> None:
        dock = self._plugin_panels.pop(panel_id, None)
        if dock is None:
            return
        if dock in self._right_docks:
            self._right_docks.remove(dock)
        self._panel_rail.unregister(panel_id)
        self.removeDockWidget(dock)
        dock.deleteLater()

    def reveal_panel(self, panel_id: str) -> None:
        # Confirmed live: every plugin's "focus my panel" menu action
        # (Explain Selected Molecule, Search Chemical Databases, Predict
        # Reaction Products) only called `widget.setFocus()`, which is
        # invisible when that panel is hidden behind another tab in its
        # tabified dock group -- indistinguishable from the click doing
        # nothing at all. show()+raise_() actually switches to its tab.
        dock = self._plugin_panels.get(panel_id)
        if dock is None:
            # Not a plugin's own panel. A BUILT-IN one (the Quantum Chemistry panel an assistant preview
            # points at, Docking) is revealed the way the rail reveals it, so a plugin can send the person
            # to the panel that owns a job. Anything else stays a no-op, as it always was.
            if builtin_group_of(panel_id) is not None:
                self._on_panel_chosen(panel_id)
            return
        # Routed through the same path a rail click takes, so the rail's
        # highlight agrees with what is actually on screen. `show()` alone
        # would leave a second panel visible beside it and split the
        # column -- the crowding that tabifying originally existed to fix.
        self._show_only_right_dock(dock)
        self._panel_rail.select_panel(panel_id)

    def add_menu_action(self, plugin_id: str, label: str, callback: Callable[[], None]) -> None:
        action = QAction(label, self)
        # QAction.triggered emits (checked: bool); the protocol promises
        # callers a zero-arg callback, so that bool must be swallowed here
        # rather than leaking into every caller's callback signature.
        action.triggered.connect(lambda checked=False: callback())
        self._plugins_menu.addAction(action)
        self._plugin_menu_actions.setdefault(plugin_id, []).append(action)

    def remove_menu_actions(self, plugin_id: str) -> None:
        actions = self._plugin_menu_actions.pop(plugin_id, [])
        for action in actions:
            self._plugins_menu.removeAction(action)
            action.deleteLater()

    # --- plugin menu ------------------------------------------------------------

    def _reload_plugins(self) -> None:
        self._plugin_manager.reload_all()
        self._refresh_installed_plugins_menu()

    def _open_plugins_folder(self, project: bool) -> None:
        directories = self._plugin_manager.plugin_directories
        directory = directories[0] if project else directories[1]
        directory.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(directory)))

    def _on_plugins_state_changed(self, event) -> None:
        self._refresh_installed_plugins_menu()

    def _refresh_installed_plugins_menu(self) -> None:
        self._installed_plugins_menu.clear()
        manifests = self._plugin_manager.discover_manifests()
        if not manifests:
            placeholder = self._document(
                self._installed_plugins_menu.addAction("(none found)"),
                "no_plugins_installed",
            )
            placeholder.setEnabled(False)
            return
        disabled = self._plugin_manager.disabled_ids()
        for manifest in manifests:
            action = QAction(manifest.display_name, self)
            action.setCheckable(True)
            action.setChecked(manifest.plugin_id not in disabled)
            action.setData(manifest.plugin_id)
            action.toggled.connect(self._on_plugin_enabled_toggled)
            self._installed_plugins_menu.addAction(action)

    def _show_batch_analysis(self, table) -> None:
        """Correlation / chemical space / clustering / distributions.

        Owned here rather than by `BatchPanel` for the same reason the
        Receptor Library download is: a panel that lives in a dock should
        not be the parent of a modal window, and the project the analytics
        need to read structures from is the session's, not the panel's.
        """
        from openchem.ui.dialogs.batch_analysis_dialog import BatchAnalysisDialog

        BatchAnalysisDialog(
            table, self._services.chemistry_engine, self._session.project, self
        ).exec()

    def _show_virtual_screening(self) -> None:
        from openchem.ui.dialogs.virtual_screening_dialog import VirtualScreeningDialog

        VirtualScreeningDialog(
            self._services.screening_service,
            self._services.event_bus,
            self._session.project,
            self,
        ).exec()

    def _show_settings(self) -> None:
        self.show_settings()

    def _held_submenu(self, submenu: QMenu) -> QMenu:
        """Keep `submenu` alive on the window. `menu.addMenu(QMenu(title, menu))` leaves the Python wrapper the only owner
        that PySide counts, so a builder holding it in a local lost the submenu, and every entry in it, at the next collection
        (measured: Theme and three 2D Structure Display submenus vanished after enough windows had been built)."""
        self._held_submenus = [*getattr(self, "_held_submenus", []), submenu]
        return submenu

    def _exclusive_group(self) -> QActionGroup:
        """A one-of-many group for a menu, HELD on the window. A group kept only in a builder\'s local variable can be collected
        once the builder returns, and the entries it grouped (Theme, Stereo Group Labels, Electron Display, Atom Numbers) went with
        it; which collection did it moved with unrelated allocations."""
        group = QActionGroup(self)
        group.setExclusive(True)
        self._menu_action_groups = [*getattr(self, "_menu_action_groups", []), group]
        return group

    def _on_orca_optimize_requested(self, molecule_uuid: str, conformer_id: str) -> None:
        """The 3D viewer's "ORCA optimize" button and Tools > ORCA Geometry Optimization...: `_on_optimize_requested` on ORCA."""
        self._on_optimize_requested(molecule_uuid, conformer_id, "orca")

    def _on_optimize_requested(self, molecule_uuid: str, conformer_id: str, provider_id: str) -> None:
        """Open the Quantum Chemistry panel set up to optimize ONE conformer with `provider_id`, and stop.

        The panel's own Conformer box holds the choice and Run is still the person's: it takes a charge, a
        multiplicity and a method, and an optimization can run for hours. The engine is SELECTED, not assumed: an
        "ORCA optimize" that left the panel on xtb used to run on xtb.
        """
        self._on_panel_chosen("Quantum_Chemistry")
        panel = self._quantum_chemistry_panel
        if panel.prepare_optimization(molecule_uuid, conformer_id, provider_id):
            self.statusBar().showMessage(
                "Quantum Chemistry is set up to optimize that conformer. Check the method and basis, then press Run.",
                10000,
            )
        else:
            self.statusBar().showMessage(panel.optimization_refusal or "Nothing was set up.", 8000)

    def _on_orca_optimize_action(self) -> None:
        """Tools > ORCA Geometry Optimization...: the conformer the 3D viewer shows, or the one every calculation uses.

        With nothing to optimize it SAYS so rather than doing nothing: a menu entry that is silently inert reads as
        broken, and the way to get a conformer is one menu away.
        """
        molecule = self._current_molecule()
        if molecule is None or not molecule.conformers:
            self.statusBar().showMessage(
                "ORCA optimizes a conformer: generate some first (Structure > Generate Conformers...).", 8000
            )
            return
        conformer_id = self._viewer3d.conformer_id_on_screen(molecule)
        if conformer_id is None:
            conformer_id = canonical_conformer(molecule).conformer_id
        self._on_orca_optimize_requested(molecule.uuid, conformer_id)

    def _on_service_panel_requested(self, panel_id: str, calculator_id: str) -> None:
        """Show the panel a Properties row stands for, with its calculation chosen.

        Choosing is all it does: the Quantum Chemistry panel's Run button is still the
        person's, because it takes a charge, a multiplicity and a method.
        """
        self._on_panel_chosen(panel_id)
        if panel_id == "Quantum_Chemistry" and calculator_id.startswith("orca."):
            self._quantum_chemistry_panel.select_calculation_type(calculator_id.split(".", 1)[1])

    def _show_tool_setup(self, tool: str) -> None:
        """Open Settings > External Tools on `tool`'s tab (a catalogue key)."""
        self.show_settings(EXTERNAL_TOOLS, tool)

    def _show_external_tools_dialog(self) -> None:
        # Tools > External Tools stays, and opens the Settings window where
        # the tools now live: a menu route people know is not taken away
        # because its window became a section of another.
        self.show_settings(EXTERNAL_TOOLS)

    def show_settings(self, section: str = PANELS, tool: str = "vina") -> None:
        """Open the Settings window at `section`.

        Handed the result store service, so lowering the revisions kept can
        say exactly how much it would remove.
        """
        registry = self._services.calculator_registry
        dialog = SettingsDialog(
            self._settings,
            self,
            section=section,
            tool=tool,
            shortcut_registry=self._shortcuts,
            result_store_service=self._services.result_store_service,
            calculator_definitions=[
                d for category in registry.categories() for d in registry.by_category(category)
            ],
        )
        dialog.exec()

    def _open_log_folder(self) -> None:
        """A log nobody can find is barely better than no log at all --
        and the failure that motivated writing one to disk was reported by
        a user who had no reason to know a `logs` directory existed."""
        from openchem.app.logging_setup import log_directory

        directory = log_directory()
        try:
            directory.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.warning(self, "No log folder", f"Could not open {directory}: {exc}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(directory)))

    def _show_about(self) -> None:
        # Settings is passed through so the dialog can report which external
        # tools are actually resolved -- a configured path that no longer
        # exists reads identically to a working one until something looks.
        AboutDialog(self._settings, self).exec()
