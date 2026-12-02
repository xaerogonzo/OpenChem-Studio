from __future__ import annotations

import dataclasses
import logging
import math
import weakref
from collections.abc import Callable, Sequence

from PySide6.QtCore import QSortFilterProxyModel, Qt
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut, QStandardItem, QStandardItemModel
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from openchem.chem.atom_identity import dataset_conformer_id, depiction_values
from openchem.chem.atom_report import categorical_display
from openchem.chem.result_structure import EFFECTIVE_STRUCTURE, NO_STRUCTURE, display_structure
from openchem.chem.engine import ChemistryEngine
from openchem.chem.charge_evaluation import gasteiger_undefined_message
from openchem.chem.descriptor_providers import compute_gasteiger_charges
from openchem.chem.open_shell_charges import open_shell_charge_refusal
from openchem.chem.scalar_field import electrostatic_potential_for_conformer
from openchem.domain.common import EXPLICIT_H, CacheState, ScientificResult
from openchem.domain.compare import ComparedResult
from openchem.domain.molecule import MoleculeModel
from openchem.domain.report import ReportResult
from openchem.domain.scientific_result import (
    AlertResult,
    PerAtomDataset,
    PhCurveResult,
    StructureEntry,
    StructureSetResult,
    TrajectoryResult,
)
from openchem.ui import theme
from openchem.ui.result_clipboard import result_to_text
from openchem.ui.widgets.compare_menu_button import CompareMenuButton
from openchem.ui.widgets.fact_view import FactView
from openchem.ui.visualization import (
    DIVERGING_COLOUR_MAP,
    SURFACE_REPRESENTATION_LABELS,
    SURFACE_REPRESENTATIONS,
    atom_basis,
    build_scalar_field_surface_layer,
    build_surface_layer,
    build_visualization_layer,
    data_range,
    declared_total,
    LABEL_HEAVY_ATOMS,
    label_decimals,
    label_policy_atoms,
    summary_note,
    with_labels_on,
)
from openchem.ui.widgets.mol3d_viewer_backend import Mol3DViewerBackend
from openchem.ui.widgets.ph_curve_widget import PhCurveWidget
from openchem.ui.widgets.structure_grid_widget import StructureGridWidget

logger = logging.getLogger("openchem.ui")

#: The value table's sort key per cell: numbers sort as numbers, not as text.
SORT_ROLE = Qt.ItemDataRole.UserRole + 1
#: The atom index a table row stands for, on its first cell. Selection reads
#: this, never the row number, which sorting and filtering change.
ATOM_INDEX_ROLE = Qt.ItemDataRole.UserRole + 2


def _provenance(result) -> dict:
    provenance = getattr(result, "provenance", None)
    return dict(getattr(provenance, "parameters", None) or {})


class _CalculatorResultView(QWidget):
    """One calculator result's reference-editor-style inspection: overall value, a
    2D-colored-and-numbered depiction of the molecule's own editor
    structure, and a 3D-colored-and-numbered view -- all built from the
    SAME `VisualizationLayer` (`build_visualization_layer`) so the 2D and
    3D renderings are visually consistent, not two independent color/label
    choices for the same data.
    """

    def __init__(
        self,
        engine: ChemistryEngine,
        molecule: MoleculeModel,
        result: ScientificResult,
        conformer_molblock: str | None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        _OPEN_INSPECTORS.add(self)
        layer = build_visualization_layer(result, include_labels=True)

        # THE TOTAL IS READ, NEVER DERIVED. This used to be
        # `sum(result.values.values())`, on the stated belief that the
        # per-atom values of everything shown here were additive. They are
        # not, and the belief was wrong in three separate ways at once --
        # measured on aspirin:
        #
        #   Crippen LogP    summed to  0.1511  against a real LogP of 1.3101
        #   Gasteiger       summed to -0.6555  for a NEUTRAL molecule
        #   eccentricity    summed to  65      which is not a quantity
        #
        # The first two are the same cause: the editor's hydrogens are
        # implicit, so the increments Crippen and PEOE give them have no
        # atom to sit on. The third has no cause to fix -- adding
        # eccentricities together was never meaningful.
        #
        # This line had already been narrowed twice, for spectra and then
        # for categorical results, and each narrowing was one more special
        # case discovered the hard way. The default is inverted now: no
        # declaration, no headline. See `domain/common.TOTAL`.
        units = getattr(result, "units", "")
        units_suffix = f" {units}" if units else ""
        total = declared_total(result) if isinstance(result, PerAtomDataset) else None
        places = label_decimals(result)

        if result.cache_state == CacheState.FAILED:
            summary_text = result.error or "Failed"
        elif total is not None:
            total_units = f" {total['units']}" if total["units"] else ""
            summary_text = f"{total['label']}: {total['value']:.{places}f}{total_units}"
        else:
            # A producer that can explain an empty or category-valued result
            # says so here. Without it an annotation that matched nothing
            # renders as an uncoloured molecule beside a blank line, which
            # reads as broken rather than as "nothing found".
            summary_text = summary_note(result)
        # WHAT AM I LOOKING AT. `result.name` carries the parameters that
        # change the answer -- "Partial Charge (Gasteiger) at pH 7.4 incl.
        # H" states the pH AND the hydrogen mode -- and this dialog showed
        # neither, while the window title carries only the molecule.
        #
        # That is how a correct number came to read as a wrong one: the
        # Properties panel says "Total charge 0" for the drawn structure
        # and this said "Net calculated charge: 1.00 e" for the pH 7.4
        # microspecies, with nothing on screen relating the two.
        name_label = QLabel(getattr(result, "name", "") or "", self)
        name_label.setWordWrap(True)
        name_label.setVisible(bool(name_label.text()))

        summary_label = QLabel(summary_text, self)
        summary_label.setWordWrap(True)
        summary_label.setVisible(bool(summary_text))

        # A PRODUCER'S OWN SENTENCE, AND IT MUST NOT BE AN EITHER/OR.
        # `summary_note` was reachable only when there was NO total, so a
        # result that has both a headline and something to explain about it
        # could not say the second thing. The charge calculator is exactly
        # that case: it has a total, and the interesting fact is which
        # SPECIES the total belongs to.
        note_label = QLabel(summary_note(result) if total is not None else "", self)
        note_label.setWordWrap(True)
        note_label.setVisible(bool(note_label.text()))

        # WHY THE ATOMS BELOW MAY NOT ADD UP TO IT.
        #
        # The arithmetic is this dialog's: subtracting two numbers is
        # ordinary work for a view. The MEANING of the difference is not,
        # and is taken verbatim from the producer -- reading
        # `total - sum(values)` and concluding "so the rest is on the
        # implicit hydrogens" would be a mechanism invented from a
        # residual, which is a mistake this project has made and measured
        # before. Without a producer explanation the gap goes unmentioned
        # rather than guessed at.
        balance_label = QLabel(self)
        balance_label.setWordWrap(True)
        balance_text = self._balance_text(result, total, places)
        balance_label.setText(balance_text)
        balance_label.setVisible(bool(balance_text))
        # The headline sentences are what a reader pastes into a note, so
        # they can be highlighted and copied one at a time.
        for sentence in (name_label, summary_label, note_label, balance_label):
            sentence.setTextInteractionFlags(
                sentence.textInteractionFlags() | Qt.TextInteractionFlag.TextSelectableByMouse
            )
        # Named so a drive dump reads the displayed text, not an unlabeled QLabel scan.
        self._name_label = name_label
        self._name_label.setObjectName("inspectorName")
        self._summary_label = summary_label
        self._summary_label.setObjectName("inspectorSummary")
        self._note_label = note_label
        self._note_label.setObjectName("inspectorSummaryNote")
        self._balance_label = balance_label
        self._balance_label.setObjectName("inspectorBalance")

        self._engine = engine
        self._molecule = molecule
        self._layer = layer
        self._places = places
        # TWO ATOM SPACES, AND THEY WERE ONE LAYER. A dataset computed on a
        # stored conformer is keyed by THAT conformer's atoms: its 3D view
        # must show that conformer (the panel passes the canonical one, which
        # a later search can replace), and the 2D pane must place each value
        # through `depiction_values`, because the drawing's atom order can
        # change while the conformer is kept. Measured 2026-09-15: ethanol's
        # oxygen showed carbon's 3D charge before this existed.
        #
        # AND A THIRD SPACE: a result computed on a structure the molecule does
        # not store carries that structure itself (`display_structure`). The
        # pH-dependent 3D charges were drawn on the stored conformer, so the
        # protonated nitrogen never appeared and an acid's values after its
        # removed hydrogen sat one atom along (measured 2026-09-17).
        self._conformer_id = dataset_conformer_id(result) if isinstance(result, PerAtomDataset) else None
        self._structure_source = NO_STRUCTURE
        if isinstance(result, PerAtomDataset):
            own_molblock, self._structure_source = display_structure(molecule, result)
            if self._structure_source != NO_STRUCTURE:
                conformer_molblock = own_molblock
            elif self._conformer_id is not None:
                conformer_molblock = None  # its conformer is gone; never another one's atoms
        if conformer_molblock:
            # Face-on for the 3D pane, and for EVERYTHING it draws (surface and
            # potential grid read this same attribute), so they stay aligned.
            # A rotation only: atom order, and so every index, is untouched.
            try:
                conformer_molblock = engine.face_on(conformer_molblock)
            except Exception:  # noqa: BLE001 - an unparsable molblock keeps its own view
                pass
        self._conformer_molblock = conformer_molblock
        self._surface_result = result if isinstance(result, PerAtomDataset) else None
        self._depiction_molblock = self._depiction_for(result)
        self._layer_2d = layer
        self._values_2d = self._surface_result.values if self._surface_result is not None else {}
        #: result atom index -> depicted atom index, where they differ.
        self._to_depiction: dict[int, int] | None = None
        placement_note = ""
        if self._structure_source == EFFECTIVE_STRUCTURE:
            # The computed structure itself, flattened: its indices ARE the
            # dataset's, so nothing is matched and nothing can be refused.
            try:
                depiction, kept = engine.depiction_of(conformer_molblock, molecule.molblock or None)
            except Exception:  # noqa: BLE001 - a depiction that cannot be built must not lose the dialog
                logger.exception("Could not depict the computed structure")
                self._layer_2d, self._values_2d, self._depiction_molblock = None, {}, ""
                placement_note = "2D: not shown. The computed structure could not be drawn in 2D."
            else:
                self._depiction_molblock = depiction
                self._to_depiction = {source: k for k, source in enumerate(kept)}
                self._values_2d = {k: result.values[source] for k, source in enumerate(kept) if source in result.values}
                self._layer_2d = build_visualization_layer(dataclasses.replace(result, values=self._values_2d), include_labels=True)
        elif self._conformer_id is not None:
            values_2d, projection = depiction_values(
                engine, molecule, result, self._depiction_molblock, display=lambda v, p=places: f"{v:.{p}f}"
            )
            if values_2d is None:
                self._layer_2d, self._values_2d = None, {}
                placement_note = f"2D: not shown. {projection.detail}"
            else:
                self._values_2d = values_2d
                self._to_depiction = dict(projection.mapping)
                self._layer_2d = build_visualization_layer(dataclasses.replace(result, values=values_2d), include_labels=True)
        self._placement_label = QLabel(placement_note, self)
        self._placement_label.setObjectName("inspectorPlacement")
        self._placement_label.setWordWrap(True)
        self._placement_label.setVisible(bool(placement_note))

        # WHICH ATOMS CARRY A PERMANENT LABEL: heavy atoms and polar
        # hydrogens, in both panes. Every value is still in the table and on
        # hover. Unknown rows (a structure that does not parse) keep them all.
        self._index_molblock = conformer_molblock if self._conformer_id is not None or self._structure_source != NO_STRUCTURE \
            else self._depiction_molblock
        self._rows = self._atom_rows(self._index_molblock)
        depiction_rows = self._atom_rows(self._depiction_molblock)
        self._layer_2d = with_labels_on(self._layer_2d, label_policy_atoms(depiction_rows) if depiction_rows else None)
        # 3D labels HEAVY ATOMS ONLY: in depth a polar hydrogen's label lands on
        # its parent's, which the 2D pane does not suffer. Its value is on hover.
        layer_3d = with_labels_on(layer, label_policy_atoms(self._rows, LABEL_HEAVY_ATOMS) if self._rows else None)

        self._svg_widget = QSvgWidget(self)
        theme.paper(self._svg_widget)
        self._emphasised: int | None = None
        self._render_2d()
        self._svg_widget.setMinimumSize(320, 280)

        self._viewer3d = Mol3DViewerBackend(self)
        if conformer_molblock and layer is not None:
            if self._surface_result is not None:
                self._viewer3d.set_hover(
                    self._surface_result.values,
                    {i: symbol for i, (symbol, _polar) in enumerate(self._rows)},
                    units=units,
                    places=places,
                )
            self._viewer3d.load_conformer(conformer_molblock)
            self._viewer3d.apply_visualization(layer_3d)

        # Phase 25b: the same per-atom data, optionally painted onto a
        # molecular surface -- the reference editor charge/LogP screenshots show the
        # property as a coloured surface, not only as coloured sticks.
        # Off by default so the numbered stick view stays the first thing
        # seen; a surface hides the atom labels underneath it.
        self._surface_combo = QComboBox(self)
        self._surface_combo.addItem("No surface", "")
        for representation in SURFACE_REPRESENTATIONS:
            self._surface_combo.addItem(SURFACE_REPRESENTATION_LABELS[representation], representation)
        self._surface_combo.setEnabled(self._surface_result is not None and bool(conformer_molblock))
        self._surface_combo.currentIndexChanged.connect(self._on_surface_changed)

        # An electrostatic potential map is offered only for a dataset of
        # partial CHARGES, because that is the only thing the potential
        # can be computed from -- painting one over LogP contributions
        # would be a picture of a quantity nobody asked for. Keyed on
        # `units == "e"` rather than on a list of calculator ids, so a
        # future charge model qualifies without a code change here.
        self._colouring_combo = QComboBox(self)
        self._colouring_combo.addItem("Per-atom value", "atoms")
        is_charge = self._surface_result is not None and self._surface_result.units == "e"
        if is_charge:
            self._colouring_combo.addItem("Electrostatic potential", "esp")
        self._colouring_combo.setEnabled(is_charge and bool(conformer_molblock))
        self._colouring_combo.currentIndexChanged.connect(self._on_surface_changed)

        # The legend describes whatever is CURRENTLY on screen, so it is
        # rebuilt on every colouring change rather than fixed at
        # construction. Fixing it was a real bug: with the potential
        # selected the label still read the charge range in electrons,
        # which is not merely stale -- it names a different physical
        # quantity in different units, and reads as authoritative.
        # THE DATA RANGE, NOT THE COLOUR DOMAIN. This read
        # `color_scale.domain_min/domain_max`, which for signed data is
        # symmetric about zero and so names a value no atom need have: the
        # molecule this was reported for showed "-1.019 to 1.019" here
        # while the Properties panel three inches away showed
        # "-1.019 to 0.5437" for the same numbers. A reader has no way to
        # tell which is the data. It is the one that says it is.
        #
        # The colour domain still exists and is still symmetric -- see
        # `build_atom_color_layer`, which explains why that is right for
        # colouring. The two are separate quantities with separate names
        # now, which is what stops them being conflated again.
        self._legend_label = QLabel(self)
        span = data_range(result) if isinstance(result, PerAtomDataset) else None
        self._per_atom_legend = (
            f"{span[0]:.{places}f} to {span[1]:.{places}f}{units_suffix}" if span is not None else ""
        )
        if self._per_atom_legend:
            self._legend_label.setText(self._per_atom_legend)
        elif not conformer_molblock:
            self._legend_label.setText("No conformer generated yet -- 3D view is empty.")

        # SPLITTERS, so the panes can be given the room a crowded molecule
        # needs. Initial proportions are fixed (50/50, then 70/30) so a driven
        # screenshot is comparable run to run; nothing is persisted yet.
        #
        # STRETCH FACTORS, NOT setSizes. `setSizes([1, 1])` before the dialog
        # was shown left the 3D pane 4 px wide -- measured through the page's
        # own container width in a driven run -- because the 2D pane has a
        # minimum size and the web view had none. Both panes have one now.
        self._views_splitter = QSplitter(Qt.Orientation.Horizontal, self)
        self._views_splitter.addWidget(self._svg_widget)
        self._views_splitter.addWidget(self._viewer3d.widget())
        self._viewer3d.widget().setMinimumSize(320, 280)
        self._views_splitter.setStretchFactor(0, 1)
        self._views_splitter.setStretchFactor(1, 1)
        self._views_splitter.setChildrenCollapsible(False)

        # The 2D counterpart of the 3D surface control beside it: the same
        # data as either discrete atom highlights or a continuous field.
        # Only meaningful for numeric per-atom data, so it is enabled on
        # the same condition the surface is.
        self._map_combo = QComboBox(self)
        self._map_combo.addItem("Atom colours", "atoms")
        self._map_combo.addItem("Heat map", "heatmap")
        self._map_combo.setEnabled(self._surface_result is not None)
        self._map_combo.currentIndexChanged.connect(self._on_map_changed)

        surface_row = QHBoxLayout()
        surface_row.addWidget(QLabel("2D:", self))
        surface_row.addWidget(self._map_combo)
        surface_row.addWidget(QLabel("3D surface:", self))
        surface_row.addWidget(self._surface_combo)
        surface_row.addWidget(QLabel("coloured by:", self))
        surface_row.addWidget(self._colouring_combo)
        surface_row.addStretch()

        self._table_area = self._build_table(result, units) if self._surface_result is not None else None

        # The controls stay direct children of this view, below the splitter:
        # moving them into a container reparents them and reorders
        # `findChildren`, which callers and tests address the combos by.
        self._main_splitter = QSplitter(Qt.Orientation.Vertical, self)
        self._main_splitter.addWidget(self._views_splitter)
        if self._table_area is not None:
            self._main_splitter.addWidget(self._table_area)
            self._main_splitter.setStretchFactor(0, 7)
            self._main_splitter.setStretchFactor(1, 3)
            self._table_area.setMinimumHeight(120)
        self._main_splitter.setChildrenCollapsible(False)

        layout = QVBoxLayout(self)
        layout.addWidget(name_label)
        layout.addWidget(summary_label)
        layout.addWidget(note_label)
        layout.addWidget(balance_label)
        layout.addWidget(self._main_splitter, 1)
        layout.addWidget(self._placement_label)
        layout.addLayout(surface_row)
        layout.addWidget(self._legend_label)

    def showEvent(self, event) -> None:  # noqa: N802 - Qt override
        """Split the panes 50/50 once there is a real width to split.

        Stretch factors alone still gave the 3D pane only its 320 px minimum:
        the SVG widget's size hint claimed the rest (measured, container 320 of
        ~1150 px). Sizes set before the first show are ignored the same way.
        """
        super().showEvent(event)
        if getattr(self, "_split_done", False):
            return
        self._split_done = True
        width = self._views_splitter.width()
        if width > 0:
            self._views_splitter.setSizes([width // 2, width - width // 2])

    # --- the value table ----------------------------------------------------

    def _atom_rows(self, molblock: str | None) -> list[tuple[str, bool]]:
        if not molblock:
            return []
        try:
            return self._engine.atom_rows(molblock)
        except Exception:  # noqa: BLE001 - a structure that does not parse labels everything, as before
            return []

    def _build_table(self, result: PerAtomDataset, units: str) -> QWidget:
        """Every value, one row per atom the result has a value for.

        EACH ROW CARRIES ITS ATOM INDEX (`ATOM_INDEX_ROLE`), and selection is
        read back through the proxy, so a sorted or filtered table never
        highlights the atom that happens to be at that row number. The table
        shows the dataset exactly as computed: with hydrogens folded, that is
        heavy-atom rows holding folded values, and the header says so.
        """
        area = QWidget(self)
        self._table_model = QStandardItemModel(0, 3, area)
        value_header = f"Value ({units})" if units else "Value"
        if _provenance(result).get("hydrogen_aggregation") == "folded":
            value_header += " - hydrogens folded"
        self._table_model.setHorizontalHeaderLabels(["#", "Element", value_header])
        categorical = _provenance(result).get("scale") == "categorical"
        for index in sorted(result.values):
            value = result.values[index]
            symbol = self._rows[index][0] if 0 <= index < len(self._rows) else "?"
            number = QStandardItem(str(index + 1))
            number.setData(index + 1, SORT_ROLE)
            number.setData(index, ATOM_INDEX_ROLE)
            element = QStandardItem(symbol)
            element.setData(symbol, SORT_ROLE)
            finite = isinstance(value, (int, float)) and math.isfinite(value)
            if finite and categorical:
                # A category id is how the atom got its colour; the table
                # showed "2, 1, 1" beside a depiction labelled "urea, imide"
                # (driven check, 2026-09-18). The table is in the dataset's
                # own index space, so the feature records apply as-is.
                text = categorical_display(result, index, value, same_space=True)
                shown = QStandardItem(text)
                shown.setData(text, SORT_ROLE)
            else:
                shown = QStandardItem(f"{value:.{self._places}f}" if finite else "n/a")
                shown.setData(float(value) if finite else float("-inf"), SORT_ROLE)
            shown.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            for item in (number, element, shown):
                item.setEditable(False)
            self._table_model.appendRow([number, element, shown])

        self._table_proxy = QSortFilterProxyModel(area)
        self._table_proxy.setSourceModel(self._table_model)
        self._table_proxy.setSortRole(SORT_ROLE)
        self._table_proxy.setFilterKeyColumn(-1)
        self._table_proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

        self._table = QTableView(area)
        self._table.setModel(self._table_proxy)
        self._table.setSortingEnabled(True)
        self._table.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.verticalHeader().setVisible(False)
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.selectionModel().currentRowChanged.connect(self._on_table_row)
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._on_table_context_menu)
        # Ctrl+C on the highlighted row, the way a spreadsheet does it; a
        # QTableView copies nothing by default.
        QShortcut(QKeySequence.StandardKey.Copy, self._table, self._copy_current_row).setContext(
            Qt.ShortcutContext.WidgetShortcut
        )

        self._table_filter = QLineEdit(area)
        self._table_filter.setPlaceholderText("Filter by element or atom number")
        self._table_filter.textChanged.connect(self._table_proxy.setFilterFixedString)

        box = QVBoxLayout(area)
        box.setContentsMargins(0, 0, 0, 0)
        box.addWidget(self._table_filter)
        box.addWidget(self._table, 1)
        return area

    def selected_atom(self) -> int | None:
        """The atom index the table's current row stands for, or None."""
        table = getattr(self, "_table", None)
        if table is None:
            return None
        current = table.selectionModel().currentIndex()
        if not current.isValid():
            return None
        source = self._table_proxy.mapToSource(current)
        return self._table_model.item(source.row(), 0).data(ATOM_INDEX_ROLE)

    def _on_table_row(self, _current, _previous) -> None:
        atom = self.selected_atom()
        self._viewer3d.highlight_atom(atom)
        if atom is None or self._to_depiction is None:
            self._emphasised = atom if self._to_depiction is None else None
        else:
            self._emphasised = self._to_depiction.get(atom)
        self._render_2d()

    def table_cell_text(self, proxy_index) -> str:
        """One displayed cell, by the index the table itself hands out."""
        source = self._table_proxy.mapToSource(proxy_index)
        return self._table_model.item(source.row(), source.column()).text()

    def table_row_text(self, proxy_index) -> str:
        """The whole row of that cell, tab-separated like `table_text`."""
        source = self._table_proxy.mapToSource(proxy_index)
        return "\t".join(self._table_model.item(source.row(), c).text() for c in range(3))

    def table_menu(self, proxy_index):
        """`(menu, choose)` for a right-click on one cell.

        Built apart from `QMenu.exec` (modal, cannot be patched) so a test can
        trigger an action. The cell is the one UNDER THE POINTER, not the
        current row, so copying never depends on what was last clicked.
        """
        menu = QMenu(self)
        cell_action = menu.addAction("Copy cell")
        row_action = menu.addAction("Copy row")

        def choose(chosen) -> None:
            if chosen is cell_action:
                self._put_on_clipboard(self.table_cell_text(proxy_index))
            elif chosen is row_action:
                self._put_on_clipboard(self.table_row_text(proxy_index))

        return menu, choose

    def _on_table_context_menu(self, position) -> None:
        index = self._table.indexAt(position)
        if not index.isValid():
            return
        menu, choose = self.table_menu(index)
        choose(menu.exec(self._table.viewport().mapToGlobal(position)))

    def _copy_current_row(self) -> None:
        current = self._table.selectionModel().currentIndex()
        if current.isValid():
            self._put_on_clipboard(self.table_row_text(current))

    @staticmethod
    def _put_on_clipboard(text: str) -> None:
        QGuiApplication.clipboard().setText(text)

    def table_text(self) -> str:
        """The table as tab-separated text, in atom order, for Copy All."""
        if getattr(self, "_table_model", None) is None:
            return ""
        header = [self._table_model.horizontalHeaderItem(c).text() for c in range(3)]
        lines = ["\t".join(header)]
        for row in range(self._table_model.rowCount()):
            lines.append("\t".join(self._table_model.item(row, c).text() for c in range(3)))
        return "\n".join(lines)

    @staticmethod
    def _balance_text(result, total: dict | None, places: int) -> str:
        """"...and the atoms below sum to something else", when they do.

        SUPPRESSED WITHIN THE DISPLAYED PRECISION, which is not cosmetic:
        the two hydrogen modes that DO add up reproduce their total to
        about 1e-16, and without a tolerance every one of them would print
        "the balance (+0.0000000000000002) is on implicit hydrogens" --
        noise given a voice, and worse than saying nothing. The tolerance
        comes from the precision actually on screen, so a user who asks for
        4 decimal places is told about a gap that shows at 4 decimal
        places.
        """
        if total is None or not getattr(result, "values", None):
            return ""
        balance = total.get("balance")
        if not isinstance(balance, dict):
            return ""
        visible = sum(result.values.values())
        difference = total["value"] - visible
        if abs(difference) < 0.5 * 10 ** (-places):
            return ""
        # ASCII hyphen, not an em dash. This sentence is copyable and this
        # project has already hit `UnicodeEncodeError: 'charmap' codec` three
        # times on result text reaching a Windows console stream.
        return (
            f"{len(result.values)} {balance.get('visible_basis', 'values')} sum to "
            f"{visible:.{places}f} - the balance ({difference:+.{places}f}) is on "
            f"{balance.get('explanation', 'atoms not shown')}."
        )

    def _depiction_for(self, result) -> str:
        """Which structure the 2D pane draws.

        Normally the molecule's own editor structure, which is the whole
        point of this pane -- the user recognises what they drew. A dataset
        keyed to EXPLICIT hydrogens is the exception: its values run past
        the end of that structure, `render_2d_svg` drops every index it
        cannot place, and the pane would show a labelled skeleton beside a
        header describing half again as many atoms.

        A VIEW TRANSFORMATION AND NOTHING MORE. The molblock is built here
        and used here; `MoleculeModel.molblock`, the conformer set and the
        undo stack are never touched. That boundary matters more than it
        looks -- this app distinguishes retained, display-aligned and
        adopted conformers, and a dialog quietly writing a hydrogenated
        structure back into any of them would corrupt all three.

        A result that carries the structure it was computed on (the pH 7.4
        microspecies) is drawn from that molblock. The colouring is matched
        afterwards by `depiction_of`. An older result with no molblock keeps
        the drawing, including the explicit-hydrogen exception below.
        """
        if isinstance(result, PerAtomDataset):
            own, source = display_structure(self._molecule, result)
            if source == EFFECTIVE_STRUCTURE and own:
                return own
        molblock = self._molecule.molblock
        if not molblock or atom_basis(result) != EXPLICIT_H:
            return molblock
        try:
            return self._engine.molblock_with_explicit_hydrogens(molblock)
        except Exception:  # noqa: BLE001 - a depiction that cannot be built must not lose the dialog
            logger.exception("Could not build an explicit-hydrogen depiction; drawing the structure as-is")
            return molblock

    def _render_2d(self) -> None:
        """Draws the 2D pane in whichever mode is selected.

        Called from `__init__` before `_map_combo` exists, so the mode is
        read defensively -- the first render is always the atom-colour one
        and the combo only ever switches away from it.
        """
        if not self._depiction_molblock or self._layer is None:
            return
        if self._layer_2d is None:
            # Refused placement: the structure, uncoloured, beside the note
            # saying why. Never the conformer-keyed layer read as drawing indices.
            svg = self._engine.render_2d_svg(self._depiction_molblock, {}, {})
            self._svg_widget.load(svg.encode("utf-8"))
            return
        combo = getattr(self, "_map_combo", None)
        if combo is not None and combo.currentData() == "heatmap" and self._surface_result:
            svg = self._engine.render_2d_heatmap_svg(
                self._depiction_molblock,
                self._values_2d,
                colour_map=DIVERGING_COLOUR_MAP,
                atom_labels=self._layer_2d.atom_labels,
            )
        else:
            svg = self._engine.render_2d_svg(
                self._depiction_molblock, self._layer_2d.atom_colors, self._layer_2d.atom_labels,
                emphasised_atom=getattr(self, "_emphasised", None),
            )
        self._svg_widget.load(svg.encode("utf-8"))

    def _on_map_changed(self, _index: int) -> None:
        self._render_2d()

    def _on_surface_changed(self, _index: int) -> None:
        representation = self._surface_combo.currentData()
        showing_potential = (
            bool(representation)
            and self._colouring_combo.currentData() == "esp"
            and bool(self._conformer_molblock)
        )
        if not representation or self._surface_result is None:
            self._viewer3d.apply_surface(None)
            self._legend_label.setText(self._per_atom_legend)
            return
        if showing_potential:
            # Charges are recomputed on the CONFORMER rather than reused
            # from the dataset on screen, and the difference is not
            # cosmetic. The dataset is computed on the implicit-hydrogen
            # editor molecule and (matching the reference editor) excludes each heavy
            # atom's hydrogen charge, so it covers only heavy atoms and
            # does not sum to the molecular charge. Feeding that to a
            # field gave neutral acetic acid a net -0.40 e and painted
            # the whole surface red. A potential needs charge and
            # geometry to describe the SAME molecule; only recomputing
            # on the conformer guarantees that.
            mol = self._engine.mol_from_molblock(self._conformer_molblock)
            # A DATASET COMPUTED ON THIS CONFORMER ALREADY IS THE CHARGE AND
            # GEOMETRY OF THE SAME MOLECULE, every atom included, so its own
            # charges make the field: an EEM or QEq result must not show a
            # Gasteiger potential under its own name. Anything else keeps the
            # recompute-on-the-conformer rule described below.
            own_charges = (
                self._conformer_id is not None
                and len(self._surface_result.values) == mol.GetNumAtoms()
            )
            if not own_charges:
                # Computed here directly, not through `evaluate_charges`, so the two refusals it makes (an open-shell structure, an atom PEOE has no charge for) have to be asked for too.
                reason = open_shell_charge_refusal(mol, "gasteiger", "Gasteiger (PEOE)") or gasteiger_undefined_message(mol)
                if reason:
                    self._viewer3d.apply_surface(None)
                    self._legend_label.setText(reason)
                    return
            charges = dict(self._surface_result.values) if own_charges else compute_gasteiger_charges(mol)
            field = electrostatic_potential_for_conformer(mol, charges)
            layer = build_scalar_field_surface_layer(field, representation=representation)
            self._viewer3d.apply_surface(layer)
            low, high = layer.scalar_field_range
            if own_charges:
                self._legend_label.setText(
                    f"{low:.1f} to {high:.1f} {field.units} - {self._surface_result.name} on the 3D conformer it was computed on"
                )
                return
            # The units come from the FIELD, not from the dataset that fed
            # it: charges are in e, the potential they produce is not.
            #
            # The basis is spelled out because of a consequence a user
            # would otherwise have to guess at: these charges come from
            # the 3D conformer, so the pH this calculator was run at moves
            # the per-atom numbers but does NOT move this surface. A
            # control that silently stops applying is worse than one that
            # says where it stops.
            self._legend_label.setText(
                f"{low:.1f} to {high:.1f} {field.units} "
                "- Gasteiger charges on the 3D conformer, independent of the pH above"
            )
            return
        self._viewer3d.apply_surface(
            build_surface_layer(self._surface_result, representation=representation)
        )
        self._legend_label.setText(self._per_atom_legend)


class _PhCurveResultView(QWidget):
    """A pH-curve result's inspection: the chart plus a live readout.

    Deliberately NOT the molecular 2D+3D view above. A `PhCurveResult` has
    no per-atom data at all, so `build_visualization_layer` returns `None`
    for it and `_CalculatorResultView` would render two empty molecule
    panes plus a misleading "No conformer generated yet" line -- the same
    class of empty-looking-like-broken bug Phase 23a fixed when a spectrum
    was showing "Overall: n/a".
    """

    def __init__(self, result: PhCurveResult, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._chart = PhCurveWidget(result, self)
        self._readout = QLabel(self)
        self._readout.setWordWrap(True)
        self._chart.ph_hovered.connect(self._on_ph_hovered)

        header = QLabel(result.name, self)
        if result.cache_state == CacheState.FAILED:
            header.setText(result.error or "Failed")

        layout = QVBoxLayout(self)
        layout.addWidget(header)
        self._facts_view = self._build_facts_view(result)
        if self._facts_view is not None:
            layout.addWidget(self._facts_view)
        # The chart takes the spare height, not the facts block. A
        # `Preferred` policy on both would split it evenly and leave a
        # four-line stats panel as tall as the graph -- exactly what the
        # 3D viewer's one-line measurement label did before it was
        # given a stretch factor.
        layout.addWidget(self._chart, 1)
        layout.addWidget(self._readout)

    def _build_facts_view(self, result: PhCurveResult) -> QWidget | None:
        """The scalar findings, above the chart, or nothing when a curve
        carries none.

        `FactView` reads `by_category()`/`find()`, which are
        `StructureReport`'s and not `PhCurveResult`'s, so the facts are
        wrapped rather than the widget being taught a second shape. Wrapping
        is what keeps units, limitations and copy-out working for free.

        Controls are hidden: a handful of scalars beside a graph does not
        need a search box, and the full panel is a page of chrome in a
        space the reference editor uses for four lines of text.
        """
        if not result.facts:
            return None
        report = ReportResult(
            report_id=result.curve_id,
            name=result.name,
            molecule_uuid=result.molecule_uuid,
            facts=tuple(result.facts),
        )
        # Charts off as well as controls: this dialog is ALREADY showing the
        # result's own visualisation an inch above, and a second plot of the
        # same numbers is not a second view of them.
        view = FactView(self, show_controls=False, show_charts=False)
        view.set_report(report)
        return view

    def _on_ph_hovered(self, ph: float) -> None:
        values = self._chart.readout_at(ph)
        self._readout.setText(
            f"pH {ph:.2f} — " + ", ".join(f"{name}: {value:.2f}" for name, value in values.items())
        )


def _build_ph_curve_view(
    engine: ChemistryEngine,
    molecule: MoleculeModel,
    result: ScientificResult,
    conformer_molblock: str | None,
    parent: QWidget | None,
) -> QWidget:
    return _PhCurveResultView(result, parent)


class _TextResultView(QWidget):
    """A report-style result: the calculator's own lines, selectable.

    `AlertResult` carries its entire output in `matched` and has no
    per-atom data at all, so it used to fall through to
    `_CalculatorResultView` and render TWO EMPTY molecule panes plus "No
    conformer generated yet" -- Elemental Analysis computed a formula, a
    mass and a full composition breakdown and displayed none of it. Every
    report-shaped calculator (Topology, Geometry, Surface, Interactions,
    Elemental, BBB, Stereo, CNS MPO, Huckel...) was affected.

    Read-only but SELECTABLE, so text can be dragged out with the mouse
    as well as taken with the Copy button.
    """

    def __init__(self, result: ScientificResult, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        text = QPlainTextEdit(self)
        text.setReadOnly(True)
        if result.cache_state == CacheState.FAILED:
            text.setPlainText(getattr(result, "error", "") or "Failed")
        else:
            text.setPlainText("\n".join(getattr(result, "matched", [])))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel(getattr(result, "name", ""), self))
        layout.addWidget(text)


def _build_text_view(
    engine: ChemistryEngine,
    molecule: MoleculeModel,
    result: ScientificResult,
    conformer_molblock: str | None,
    parent: QWidget | None,
) -> QWidget:
    return _TextResultView(result, parent)


def _build_trajectory_view(
    engine: ChemistryEngine,
    molecule: MoleculeModel,
    result: ScientificResult,
    conformer_molblock: str | None,
    parent: QWidget | None,
) -> QWidget:
    """A trajectory is MOTION, so it gets a player rather than a picture.

    Without this entry the dispatch fell back to the single-molecule
    2D+3D view, which would have depicted the input molecule and none of
    the 101 frames -- so the Properties panel deliberately opened nothing
    at all rather than open that.
    """
    from openchem.ui.widgets.trajectory_player import TrajectoryPlayerWidget

    return TrajectoryPlayerWidget(result, parent=parent)


def _build_structure_grid_view(
    engine: ChemistryEngine,
    molecule: MoleculeModel,
    result: ScientificResult,
    conformer_molblock: str | None,
    parent: QWidget | None,
) -> QWidget:
    """A structure SET has many molecules, so the single-molecule 2D+3D
    view is the wrong shape entirely -- it would depict the input rather
    than any of the results."""
    return StructureGridWidget(engine, result, parent)


# Result type -> view factory, mirroring `_VISUALIZATION_ADAPTERS`'
# type-keyed dispatch (Phase 18) but one level up: that registry answers
# "how do I colour atoms for this result", which only makes sense for
# results that HAVE atoms. This one answers "what widget shows this
# result at all", so a chart-shaped result can opt out of the molecular
# view entirely instead of rendering it empty.
#
# Anything unregistered falls back to the 2D+3D molecular view, which is
# right for every per-atom and spectral result shipped so far.
_RESULT_VIEW_FACTORIES: dict[type, Callable[..., QWidget]] = {
    PhCurveResult: _build_ph_curve_view,
    StructureSetResult: _build_structure_grid_view,
    TrajectoryResult: _build_trajectory_view,
    AlertResult: _build_text_view,
    ReportResult: _build_text_view,
}


#: How many Calculator Inspectors may be open at once.
#:
#: **AN APPLICATION-LEVEL COUNT OF LIVE DIALOGS, NOT A PROCESS COUNT.**
#: Chromium process topology is a diagnostic that JUSTIFIES this number,
#: never the functional contract -- a cap expressed in
#: `QtWebEngineProcess.exe` counts would change meaning under a Qt upgrade
#: and is not something a user can reason about.
#:
#: Measured before it was written, sampled DURING the run because they are
#: all reaped at exit and a post-mortem finds zero and looks healthy:
#:
#:     open inspectors    QtWebEngineProcess
#:     0                                   0
#:     1..8                             1..8      exactly one each, linear
#:     disposed                            0      per-widget flush frees all
#:
#: So RESOURCES are not the binding constraint -- this project's recorded
#: hang was at 91-116 live processes, and one inspector each puts that
#: nowhere near eight. **The bound is READABILITY**, and it is stated as
#: that rather than dressed up as a resource limit: the Properties panel
#: reached the same conclusion independently, declining to pop inspectors
#: from a multi-calculator run because "six inspectors stacking up is not
#: what anybody asked for".
#:
#: The disposal half is the one that would turn this from a concurrent cap
#: into a cumulative one. `processEvents()` NEVER delivers a
#: `DeferredDelete` at event-loop level 0 against this Qt build -- measured
#: again here, eight dialogs closed that way left all eight processes
#: alive -- so `close()` must be followed by the per-widget
#: `sendPostedEvents(dialog, DeferredDelete)`, never the global form.
MAX_OPEN_INSPECTORS = 8

#: Weak, so a disposed dialog leaves on its own. A strong container here
#: would be the leak this cap exists to prevent, wearing the cap's clothes.
_OPEN_INSPECTORS: "weakref.WeakSet[CalculatorInspectorDialog]" = weakref.WeakSet()


def open_inspector_count() -> int:
    """How many inspectors are alive right now."""
    return len(_OPEN_INSPECTORS)


def inspector_budget_message() -> str | None:
    """Why the next inspector cannot open, or None if it can.

    A REFUSAL WITH A COUNT, not a silent no-op and not a degraded view.
    This app already refuses an LED job on estimated cost and a solvent
    outside its table; a control that quietly does nothing is the one
    outcome this project has repeatedly called worse than a missing one.
    """
    count = open_inspector_count()
    if count < MAX_OPEN_INSPECTORS:
        return None
    return (
        f"{count} calculator inspectors are already open, which is the limit. "
        "Close one to open another -- past this many, a side-by-side "
        "comparison stops being readable."
    )


class CalculatorInspectorDialog(QDialog):
    """Reference-editor-style calculator-result inspector -- overall value plus 2D-
    and 3D-colored-and-numbered depictions for ONE calculator's result.
    Opened from the Property Panel's per-category "Open [Calculator]..."
    row, after that calculator's settings dialog (if it has parameters).
    Named "Calculator" rather than "Property" since it can show results
    from any registered `CalculatorRegistry` entry, not just classic
    scalar/per-atom descriptors -- which is now literally true: the view
    is chosen by result type via `_RESULT_VIEW_FACTORIES`.
    """

    def __init__(
        self,
        engine: ChemistryEngine,
        molecule: MoleculeModel,
        result: ScientificResult,
        conformer_molblock: str | None,
        parent: QWidget | None = None,
        on_add_structure: Callable[[str, str], None] | None = None,
        compare_candidates: Callable[[ScientificResult], tuple[ComparedResult, Sequence[ComparedResult]]] | None = None,
        on_compare: Callable[[Sequence[ComparedResult]], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Calculator Inspector — {molecule.display_name}")
        #: Requested calculator id, set by the drive `inspect` step. Not inferred from the result.
        self._requested_calculator_id: str | None = None
        # Room for two panes and a value table. 820 x 460 left the 3D labels
        # unreadable on a 57-atom molecule (2026-09-17). An initial size only:
        # the dialog stays resizable, and never larger than the screen.
        width, height = 1200, 800
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            available = screen.availableGeometry()
            width, height = min(width, available.width()), min(height, available.height())
        self.resize(width, height)
        self.setMinimumSize(640, 480)
        # Maximise and minimise, which a QDialog does not get by default: with
        # two panes and a value table there is more to read than any fixed size.
        self.setWindowFlags(
            self.windowFlags()
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowMinimizeButtonHint
        )
        self._engine = engine
        self._result = result
        self._on_add_structure = on_add_structure
        #: What this result can be compared with (`PropertyPanel.comparable_with`), and what
        #: to do with a choice. Both or neither; only a per-atom result offers the button.
        self._compare_candidates = compare_candidates
        self._on_compare = on_compare

        factory = _RESULT_VIEW_FACTORIES.get(type(result), _CalculatorResultView)
        self._view = factory(engine, molecule, result, conformer_molblock, self)

        layout = QVBoxLayout(self)
        layout.addWidget(self._view)
        layout.addLayout(self._build_actions(molecule))

    def _build_actions(self, molecule: MoleculeModel) -> QHBoxLayout:
        """One action row for every result type. "Copy All" is always
        offered -- a calculator whose numbers cannot leave the dialog may
        as well not have run."""
        row = QHBoxLayout()
        self._status_label = QLabel("", self)

        copy_all = QPushButton("Copy All", self)
        copy_all.setToolTip("Copy this result as text (tab-separated where it is tabular).")
        copy_all.clicked.connect(self._on_copy_all)
        row.addWidget(copy_all)

        if isinstance(self._view, StructureGridWidget):
            # A structure set is the case where copying the WHOLE result is
            # the less useful option: the point of a stereoisomer grid is
            # picking the one you wanted and taking that.
            self._copy_smiles_button = QPushButton("Copy SMILES", self)
            self._copy_smiles_button.clicked.connect(self._on_copy_smiles)
            self._copy_molblock_button = QPushButton("Copy Molblock", self)
            self._copy_molblock_button.clicked.connect(self._on_copy_molblock)
            # **RENAMED FROM "Add to Project", AND THE BEHAVIOUR IS
            # UNCHANGED.** Asked for as a feature to build -- "for the
            # tautomers, isomers, etc. yeah, build it" -- and it was
            # already here, doing exactly the right thing. Measured on
            # acetylacetone: molecules 2 -> 3, the original untouched, the
            # editor showing the picked enol, one undo step.
            #
            # What was missing was any way to know that. "Add to Project"
            # describes the mechanism; nobody looking for a way to work on
            # a tautomer would read it and think it was the answer. So the
            # label says the destination and the contract says the rest --
            # that a new molecule appears and the current one survives,
            # which is the half a reader needs before pressing it.
            self._add_button = QPushButton("Send to 2D Editor", self)
            self._add_button.setToolTip(
                "Open the selected structure in the 2D editor, as a NEW "
                "molecule. Your current molecule is left exactly as it is -- "
                "a tautomer or an isomer is a different compound, not a "
                "different arrangement of the same one, so both stay in the "
                "project and you can compare them. Ctrl+Z removes it again."
            )
            self._add_button.clicked.connect(self._on_add_selected)
            self._add_button.setVisible(self._on_add_structure is not None)
            for button in (self._copy_smiles_button, self._copy_molblock_button, self._add_button):
                row.addWidget(button)
            self._view.structure_selected.connect(self._on_structure_selected)
            self._update_structure_actions()

        if (
            isinstance(self._result, PerAtomDataset)
            and self._compare_candidates is not None
            and self._on_compare is not None
        ):
            self._compare_button = CompareMenuButton(
                self._result,
                self._compare_candidates,
                self._on_compare,
                "Set this result beside another method's on the same structure, atom by atom, "
                "with how much they disagree. Only results for the same molecule, drawing, "
                "atoms and units are offered; run another method first if there is none.",
                self,
            )
            self._compare_menu = self._compare_button.menu()
            row.addWidget(self._compare_button)

        row.addStretch(1)
        row.addWidget(self._status_label)
        return row

    def _rebuild_compare_menu(self) -> None:
        """Rebuild the "Compare with..." menu now (the button does it each time it opens)."""
        self._compare_button.rebuild()

    # --- actions ----------------------------------------------------------

    def _set_status(self, message: str) -> None:
        self._status_label.setText(message)

    def _copy(self, text: str, what: str) -> None:
        QGuiApplication.clipboard().setText(text)
        self._set_status(f"{what} copied.")

    def _on_copy_all(self) -> None:
        text = result_to_text(self._result)
        table = self._view.table_text() if hasattr(self._view, "table_text") else ""
        self._copy(text + "\n\n" + table if table else text, "Result")

    def _selected_entry(self) -> StructureEntry | None:
        return self._view.selected_entry() if isinstance(self._view, StructureGridWidget) else None

    def _update_structure_actions(self) -> None:
        has_selection = self._selected_entry() is not None
        for button in (self._copy_smiles_button, self._copy_molblock_button, self._add_button):
            button.setEnabled(has_selection)
        if not has_selection:
            self._set_status("Click a structure to select it.")

    def _on_structure_selected(self, _index: int) -> None:
        self._update_structure_actions()
        entry = self._selected_entry()
        if entry is not None:
            self._set_status(f"Selected: {entry.label}")

    def _on_copy_smiles(self) -> None:
        entry = self._selected_entry()
        if entry is None:
            return
        try:
            self._copy(self._engine.molblock_to_smiles(entry.molblock), "SMILES")
        except Exception as exc:  # noqa: BLE001 - say why rather than copying nothing
            self._set_status(f"Could not convert to SMILES: {exc}")

    def _on_copy_molblock(self) -> None:
        entry = self._selected_entry()
        if entry is not None:
            # The molblock, not SMILES, is what preserves 3D coordinates --
            # which is the whole difference for a conformer set.
            self._copy(entry.molblock, "Molblock")

    def _on_add_selected(self) -> None:
        entry = self._selected_entry()
        if entry is None or self._on_add_structure is None:
            return
        self._on_add_structure(entry.molblock, entry.label)
        self._set_status(
            f"{entry.label} opened in the 2D editor as a new molecule."
        )
