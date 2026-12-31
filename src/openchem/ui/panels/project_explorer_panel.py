from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut, QUndoStack
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QMenu, QVBoxLayout, QWidget

from openchem.chem.identifiers import identifier_for_molblock
from openchem.commands.crystal_commands import DeleteCrystalCommand, RenameCrystalCommand
from openchem.commands.formulation_commands import DeleteFormulationCommand
from openchem.commands.molecule_commands import DeleteMoleculeCommand, RenameMoleculeCommand
from openchem.commands.reaction_commands import DeleteReactionCommand
from openchem.commands.series_commands import DeleteSeriesCommand
from openchem.commands.solution_commands import DeleteSolutionCommand
from openchem.domain.conformer import quantum_engine_of, quantum_optimized_note
from openchem.domain.molecule import MoleculeModel
from openchem.domain.project import ProjectModel
from openchem.events.base import EventBus
from openchem.events.events import (
    CrystalChanged,
    ConformersChanged,
    CrystalSelected,
    FormulationChanged,
    FormulationSelected,
    ReactionChanged,
    ReactionSelected,
    SeriesChanged,
    SeriesSelected,
    SolutionChanged,
    SolutionSelected,
    MoleculeChanged,
    MoleculeSelected,
)


#: Second data role on each row, saying what kind of thing it is. The
#: uuid alone is not enough: a crystal uuid handed to `find_molecule`
#: returns None, and every path that follows would then act on whatever
#: was selected before.
_KIND_ROLE = Qt.ItemDataRole.UserRole + 1
_MOLECULE = "molecule"
_CRYSTAL = "crystal"
_FORMULATION = "formulation"
#: A reaction table's row.
_REACTION = "reaction"
#: A saved solution's row.
_SOLUTION = "solution"
#: A saved series' row.
_SERIES = "series"
#: Appended to a crystal row so one flat list stays readable. Chrome,
#: never part of the stored name -- see `_on_item_changed`.
_CRYSTAL_SUFFIX = "  [crystal]"
#: The same chrome for a recipe. A formulation row is deliberately NOT
#: `ItemIsEditable`: `FormulationModel` is FROZEN, so there is no field
#: to assign and an inline rename would have to rebuild the whole model
#: -- which is what the editor dialog already does, with every other
#: field in front of the user rather than one of them alone.
_FORMULATION_SUFFIX = "  [formulation]"
#: Marks a reaction table in the one flat list.
_REACTION_SUFFIX = "  [reaction]"
#: Marks a saved solution in the one flat list.
_SOLUTION_SUFFIX = "  [solution]"
#: Marks a saved series in the one flat list.
_SERIES_SUFFIX = "  [series]"
#: Chrome on a MOLECULE row that holds a quantum-optimized geometry, the same shape as the two above: it says at a
#: glance, in the one list every project has, which molecules have a quantum geometry, and which engine made it
#: ("ORCA", "Psi4", or "quantum" when both did). Never part of the name; the tooltip says at what level of theory.
#: Every suffix a row may carry is listed so a rename strips whichever one the row shows.
_QUANTUM_SUFFIXES = ("  [ORCA-optimized]", "  [Psi4-optimized]", "  [quantum-optimized]")


class ProjectExplorerPanel(QWidget):
    """Lists the active project's molecules and crystals. Selecting one
    publishes `MoleculeSelected` or `CrystalSelected` respectively.

    Delete (context menu or the Delete key) and rename (double-click or
    context menu) both go through `DeleteMoleculeCommand`/
    `RenameMoleculeCommand` on the shared undo stack -- `DeleteMoleculeCommand`
    already existed (used nowhere until this panel wired it up);
    `RenameMoleculeCommand` is new, same shape.
    """

    def __init__(
        self,
        event_bus: EventBus,
        undo_stack: QUndoStack,
        parent: QWidget | None = None,
        on_duplicate: Callable[[MoleculeModel], None] | None = None,
        on_identify: Callable[[MoleculeModel], None] | None = None,
        on_check: Callable[[], None] | None = None,
        on_edit_formulation: Callable[[object], None] | None = None,
        on_edit_reaction: Callable[[object], None] | None = None,
        on_edit_solution: Callable[[object], None] | None = None,
        on_edit_series: Callable[[object], None] | None = None,
        on_new_molecule: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self._event_bus = event_bus
        self._undo_stack = undo_stack
        self._on_duplicate = on_duplicate
        self._on_identify = on_identify
        self._on_check = on_check
        # A callback into MainWindow, the same shape as `on_duplicate`:
        # editing means re-opening the editor dialog, and the window owns
        # both the dialog and the SMILES the picker offers -- deriving one
        # from a drawing needs RDKit, which this layer may not import.
        self._on_edit_formulation = on_edit_formulation
        self._on_edit_reaction = on_edit_reaction
        self._on_edit_solution = on_edit_solution
        self._on_edit_series = on_edit_series
        self._on_new_molecule = on_new_molecule
        self._project: ProjectModel | None = None
        # Set while `refresh()` is rebuilding `_list` -- guards `_on_item_changed`
        # against firing a rename command for edits that aren't user-initiated
        # (blockSignals around refresh already covers item creation, but not
        # a rename commit that lands mid-refresh from a stale editor).
        self._refreshing = False

        self._list = QListWidget(self)
        self._list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addWidget(self._list)

        self._list.currentItemChanged.connect(self._on_selection_changed)
        self._list.customContextMenuRequested.connect(self._on_context_menu_requested)
        self._list.itemChanged.connect(self._on_item_changed)
        QShortcut(QKeySequence.StandardKey.Delete, self._list, self._delete_selected).setContext(
            Qt.ShortcutContext.WidgetShortcut
        )
        event_bus.subscribe(MoleculeChanged, self._on_molecule_changed)
        event_bus.subscribe(CrystalChanged, self._on_molecule_changed)
        event_bus.subscribe(FormulationChanged, self._on_molecule_changed)
        event_bus.subscribe(ReactionChanged, self._on_molecule_changed)
        event_bus.subscribe(SolutionChanged, self._on_molecule_changed)
        event_bus.subscribe(SeriesChanged, self._on_molecule_changed)
        # Opened on double-click or Enter, not on selection: the window edits.
        self._list.itemActivated.connect(self._on_item_activated)
        event_bus.subscribe(ConformersChanged, self._on_conformers_changed)

    def set_project(self, project: ProjectModel | None) -> None:
        self._project = project
        self.refresh()

    def refresh(self) -> None:
        self._refreshing = True
        self._list.blockSignals(True)
        self._list.clear()
        if self._project is not None:
            for molecule in self._project.molecules:
                item = QListWidgetItem(molecule.display_name)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable)
                item.setData(Qt.ItemDataRole.UserRole, molecule.uuid)
                item.setData(_KIND_ROLE, _MOLECULE)
                self._show_geometry_badge(item, molecule)
                self._list.addItem(item)
            for crystal in self._project.crystals:
                item = QListWidgetItem(f"{crystal.display_name}{_CRYSTAL_SUFFIX}")
                # Editable now that `RenameCrystalCommand` exists. Before
                # it did, an editable row would have reached
                # `RenameMoleculeCommand`, which resolves its uuid against
                # `project.molecules` -- so it would either do nothing or
                # rename an unrelated molecule.
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable)
                # The suffix distinguishes it, since this is one flat list
                # and an unlabelled row would read as a molecule.
                item.setData(Qt.ItemDataRole.UserRole, crystal.uuid)
                item.setData(_KIND_ROLE, _CRYSTAL)
                self._list.addItem(item)
            for formulation in self._project.formulations:
                item = QListWidgetItem(
                    f"{formulation.display_name}{_FORMULATION_SUFFIX}"
                )
                # No `ItemIsEditable` -- see `_FORMULATION_SUFFIX`.
                item.setData(Qt.ItemDataRole.UserRole, formulation.uuid)
                item.setData(_KIND_ROLE, _FORMULATION)
                self._list.addItem(item)
            for reaction in self._project.reactions:
                item = QListWidgetItem(f"{reaction.display_name}{_REACTION_SUFFIX}")
                item.setData(Qt.ItemDataRole.UserRole, reaction.uuid)
                item.setData(_KIND_ROLE, _REACTION)
                self._list.addItem(item)
            for solution in self._project.solutions:
                item = QListWidgetItem(f"{solution.display_name}{_SOLUTION_SUFFIX}")
                item.setData(Qt.ItemDataRole.UserRole, solution.uuid)
                item.setData(_KIND_ROLE, _SOLUTION)
                self._list.addItem(item)
            for series in self._project.series:
                item = QListWidgetItem(f"{series.display_name}{_SERIES_SUFFIX}")
                item.setData(Qt.ItemDataRole.UserRole, series.uuid)
                item.setData(_KIND_ROLE, _SERIES)
                self._list.addItem(item)
        self._list.blockSignals(False)
        self._refreshing = False

    def _on_selection_changed(self, current: QListWidgetItem | None, _previous: QListWidgetItem | None) -> None:
        if current is not None and current.data(_KIND_ROLE) == _CRYSTAL:
            self._event_bus.publish(
                CrystalSelected(crystal_uuid=current.data(Qt.ItemDataRole.UserRole))
            )
            return
        # Its own event, never `MoleculeSelected` carrying a recipe's
        # uuid. Without this branch the uuid falls through to the line
        # below, every subscriber looks it up in `project.molecules`,
        # finds nothing, and the panels go on describing whichever
        # molecule was selected before -- beside a mixture's name.
        if current is not None and current.data(_KIND_ROLE) == _FORMULATION:
            self._event_bus.publish(
                FormulationSelected(
                    formulation_uuid=current.data(Qt.ItemDataRole.UserRole)
                )
            )
            return
        if current is not None and current.data(_KIND_ROLE) == _REACTION:
            self._event_bus.publish(ReactionSelected(reaction_uuid=current.data(Qt.ItemDataRole.UserRole)))
            return
        if current is not None and current.data(_KIND_ROLE) == _SOLUTION:
            self._event_bus.publish(SolutionSelected(solution_uuid=current.data(Qt.ItemDataRole.UserRole)))
            return
        if current is not None and current.data(_KIND_ROLE) == _SERIES:
            self._event_bus.publish(SeriesSelected(series_uuid=current.data(Qt.ItemDataRole.UserRole)))
            return
        molecule_uuid = current.data(Qt.ItemDataRole.UserRole) if current is not None else None
        self._event_bus.publish(MoleculeSelected(molecule_uuid=molecule_uuid))

    def _on_molecule_changed(self, event: MoleculeChanged) -> None:
        self.refresh()

    @staticmethod
    def _show_geometry_badge(item: QListWidgetItem, molecule: MoleculeModel) -> None:
        """Put (or take away) the ORCA badge on one molecule's row. The stored name is never touched."""
        note = quantum_optimized_note(molecule.conformers)
        item.setText(f"{molecule.display_name}  [{quantum_engine_of(molecule.conformers)}-optimized]" if note else molecule.display_name)
        item.setToolTip(note)

    def _on_conformers_changed(self, event: ConformersChanged) -> None:
        """A molecule gained or lost an ORCA geometry (it landed, Undo took it back, conformers were generated again).

        Only that row is touched, with signals blocked: rebuilding the list would drop the selection, and an
        item's text changing must not look like a rename.
        """
        if self._project is None:
            return
        molecule = self._project.find_molecule(event.molecule_uuid)
        if molecule is None:
            return
        for row in range(self._list.count()):
            item = self._list.item(row)
            if item.data(_KIND_ROLE) == _MOLECULE and item.data(Qt.ItemDataRole.UserRole) == molecule.uuid:
                self._refreshing = True
                self._list.blockSignals(True)
                try:
                    self._show_geometry_badge(item, molecule)
                finally:
                    self._list.blockSignals(False)
                    self._refreshing = False
                return

    def _crystal_for_item(self, item: QListWidgetItem):
        """The crystal a row stands for, or None for a molecule row."""
        if self._project is None or item.data(_KIND_ROLE) != _CRYSTAL:
            return None
        return self._project.find_crystal(item.data(Qt.ItemDataRole.UserRole))

    def _formulation_for_item(self, item: QListWidgetItem):
        """The formulation a row stands for, or None.

        The KIND check is load-bearing here in a way it is not for a
        crystal: `find_formulation` and `find_crystal` both match on a
        bare uuid, so without it a crystal row would be looked up in the
        wrong list -- and find nothing, which is harmless, right up until
        two documents ever share an id space.
        """
        if self._project is None or item.data(_KIND_ROLE) != _FORMULATION:
            return None
        return self._project.find_formulation(item.data(Qt.ItemDataRole.UserRole))

    def _molecule_for_item(self, item: QListWidgetItem):
        """The molecule a row stands for, or None.

        A crystal row yields None for two independent reasons, and only
        the second is load-bearing: this kind check, and `find_molecule`
        never matching a crystal uuid anyway. **Mutating the kind check
        away does not fail any test**, measured -- it is kept as a
        statement of intent and because a future row keyed on something
        other than a uuid would need it. What actually keeps rename off a
        crystal is the missing `ItemIsEditable` flag, which IS covered.
        """
        if self._project is None or item.data(_KIND_ROLE) != _MOLECULE:
            return None
        return self._project.find_molecule(item.data(Qt.ItemDataRole.UserRole))

    def _offer_new_molecule(self, menu: QMenu) -> QAction | None:
        if self._on_new_molecule is None:
            return None
        return menu.addAction("New Molecule")

    def _on_context_menu_requested(self, pos) -> None:
        # A click on empty space is its own menu. Falling through to the current
        # row made "New Molecule" unreachable unless a row was already selected.
        item = self._list.itemAt(pos)
        if item is None:
            menu = QMenu(self._list)
            new_action = self._offer_new_molecule(menu)
            if new_action is None:
                return
            if menu.exec(self._list.mapToGlobal(pos)) is new_action:
                self._on_new_molecule()
            return
        # A recipe gets its own short menu rather than the molecular one.
        # "Copy SMILES" on a mixture is a question with no answer, and
        # `_molecule_for_item` would return None for every entry on it --
        # a menu whose items all silently do nothing.
        saved = self._saved_for_item(item)
        if saved is not None:
            self._show_saved_menu(*saved, pos)
            return
        formulation = self._formulation_for_item(item)
        if formulation is not None:
            self._show_formulation_menu(formulation, pos)
            return
        menu = QMenu(self._list)
        new_action = self._offer_new_molecule(menu)
        if new_action is not None:
            menu.addSeparator()
        # Identifiers first: this is the most frequent reason to
        # right-click a molecule, and -- since most structures have no
        # verified IUPAC name (see benchmarks/naming) -- a SMILES or an
        # InChIKey is often the only way to refer to one at all.
        copy_smiles_action = menu.addAction("Copy SMILES")
        copy_inchi_action = menu.addAction("Copy InChI")
        copy_key_action = menu.addAction("Copy InChIKey")
        copy_molfile_action = menu.addAction("Copy Molfile")
        menu.addSeparator()
        # Duplicating needs the ChemistryEngine to rebuild the identifiers
        # on the copy, which this panel deliberately does not hold (UI
        # never imports chem engines -- tests/test_layering.py). So it is a
        # callback into MainWindow, the same shape PropertyPanel already
        # uses for `on_add_structure`.
        duplicate_action = menu.addAction("Duplicate") if self._on_duplicate else None
        identify_action = menu.addAction("Identify Online...") if self._on_identify else None
        # Same redundancy as Copy SMILES: the Structure menu is how you
        # find out this exists, the right-click is how you use it after
        # that. Reported as missing once already when it lived in only one
        # of the two places.
        check_action = menu.addAction("Check Structure...") if self._on_check else None
        rename_action = menu.addAction("Rename")
        delete_action = menu.addAction("Delete")
        chosen = menu.exec(self._list.mapToGlobal(pos))
        if new_action is not None and chosen is new_action:
            self._on_new_molecule()
            return
        if chosen is not None and chosen is check_action:
            self._on_check()
            return
        if chosen is copy_smiles_action:
            self._copy_identifier(item, "smiles")
        elif chosen is copy_inchi_action:
            self._copy_identifier(item, "inchi")
        elif chosen is copy_key_action:
            self._copy_identifier(item, "inchikey")
        elif chosen is copy_molfile_action:
            molecule = self._molecule_for_item(item)
            if molecule is not None and molecule.molblock:
                QGuiApplication.clipboard().setText(molecule.molblock)
        elif duplicate_action is not None and chosen is duplicate_action:
            molecule = self._molecule_for_item(item)
            if molecule is not None:
                self._on_duplicate(molecule)
        elif identify_action is not None and chosen is identify_action:
            molecule = self._molecule_for_item(item)
            if molecule is not None:
                self._on_identify(molecule)
        elif chosen is rename_action:
            self._list.editItem(item)
        elif chosen is delete_action:
            self._delete_item(item)

    def _saved_for_item(self, item: QListWidgetItem):
        """For a reaction table, saved solution or series row: (record, how to open it, its delete command)."""
        if self._project is None:
            return None
        kind = item.data(_KIND_ROLE)
        if kind == _REACTION:
            find, open_it, delete = self._project.find_reaction, self._on_edit_reaction, DeleteReactionCommand
        elif kind == _SOLUTION:
            find, open_it, delete = self._project.find_solution, self._on_edit_solution, DeleteSolutionCommand
        elif kind == _SERIES:
            find, open_it, delete = self._project.find_series, self._on_edit_series, DeleteSeriesCommand
        else:
            return None
        record = find(item.data(Qt.ItemDataRole.UserRole))
        return None if record is None else (record, open_it, delete)

    def _on_item_activated(self, item: QListWidgetItem) -> None:
        saved = self._saved_for_item(item)
        if saved is not None and saved[1]:
            saved[1](saved[0])

    def _show_saved_menu(self, record, open_it, delete, pos) -> None:
        menu = QMenu(self._list)
        new_action = self._offer_new_molecule(menu)
        if new_action is not None:
            menu.addSeparator()
        edit_action = menu.addAction("Edit...") if open_it else None
        delete_action = menu.addAction("Delete")
        chosen = menu.exec(self._list.mapToGlobal(pos))
        if new_action is not None and chosen is new_action:
            self._on_new_molecule()
        elif edit_action is not None and chosen is edit_action:
            open_it(record)
        elif chosen is delete_action and self._project is not None:
            self._undo_stack.push(delete(self._project, record, self._event_bus))

    def _show_formulation_menu(self, formulation, pos) -> None:
        """Edit and Delete, which is the whole surface a recipe has here.

        `Edit` re-opens the editor rather than offering an inline rename:
        `FormulationModel` is frozen, so changing the name means
        rebuilding the model anyway, and doing that with only the name in
        front of the user hides the fields that decide the answer.
        """
        menu = QMenu(self._list)
        new_action = self._offer_new_molecule(menu)
        if new_action is not None:
            menu.addSeparator()
        edit_action = menu.addAction("Edit...") if self._on_edit_formulation else None
        delete_action = menu.addAction("Delete")
        chosen = menu.exec(self._list.mapToGlobal(pos))
        if new_action is not None and chosen is new_action:
            self._on_new_molecule()
        elif edit_action is not None and chosen is edit_action:
            self._on_edit_formulation(formulation)
        elif chosen is delete_action and self._project is not None:
            self._undo_stack.push(
                DeleteFormulationCommand(self._project, formulation, self._event_bus)
            )

    def _copy_identifier(self, item: QListWidgetItem, kind: str) -> None:
        """Put one identifier for `item`'s molecule on the clipboard.

        Silent on failure by design: a molecule with no parseable
        structure has no identifier to copy, and a modal complaint on a
        right-click menu action would be more disruptive than the empty
        clipboard the user will notice immediately.
        """
        molecule = self._molecule_for_item(item)
        if molecule is None:
            return
        text = identifier_for_molblock(molecule.molblock, kind)
        if text:
            QGuiApplication.clipboard().setText(text)

    def _delete_selected(self) -> None:
        item = self._list.currentItem()
        if item is not None:
            self._delete_item(item)

    def _delete_item(self, item: QListWidgetItem) -> None:
        if self._project is None:
            return
        crystal = self._crystal_for_item(item)
        if crystal is not None:
            self._undo_stack.push(
                DeleteCrystalCommand(self._project, crystal, self._event_bus)
            )
            return
        formulation = self._formulation_for_item(item)
        if formulation is not None:
            self._undo_stack.push(
                DeleteFormulationCommand(self._project, formulation, self._event_bus)
            )
            return
        saved = self._saved_for_item(item)
        if saved is not None:
            record, _open, delete = saved
            self._undo_stack.push(delete(self._project, record, self._event_bus))
            return
        molecule = self._molecule_for_item(item)
        if molecule is None:
            return
        self._undo_stack.push(DeleteMoleculeCommand(self._project, molecule, self._event_bus))

    def _on_item_changed(self, item: QListWidgetItem) -> None:
        if self._refreshing:
            return
        crystal = self._crystal_for_item(item)
        if crystal is not None:
            # The row carries the "  [crystal]" suffix, which is chrome
            # rather than part of the name -- editing the row hands it
            # back, and storing it would grow one suffix per rename.
            new_name = item.text().removesuffix(_CRYSTAL_SUFFIX).strip()
            if not new_name or new_name == crystal.display_name:
                self.refresh()
                return
            self._undo_stack.push(
                RenameCrystalCommand(crystal, new_name, self._event_bus)
            )
            return
        molecule = self._molecule_for_item(item)
        if molecule is None:
            return
        # The ORCA badge is chrome, handed back by editing the row exactly as the crystal suffix is.
        new_name = item.text()
        for suffix in _QUANTUM_SUFFIXES:
            new_name = new_name.removesuffix(suffix)
        new_name = new_name.strip()
        if not new_name or new_name == molecule.display_name:
            # Empty/unchanged edit -- restore the displayed text instead of
            # pushing a no-op (or blank-name) rename command.
            self.refresh()
            return
        self._undo_stack.push(RenameMoleculeCommand(molecule, new_name, self._event_bus))
