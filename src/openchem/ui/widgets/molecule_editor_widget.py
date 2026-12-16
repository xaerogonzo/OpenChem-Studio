from __future__ import annotations

import time

from PySide6.QtCore import Qt, Signal

from PySide6.QtGui import QKeySequence, QShortcut, QUndoStack
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from openchem.chem import atom_numbering, electron_overlay
from openchem.chem.calculation_input import input_fingerprint
from openchem.domain.calculator import DRAWING
from openchem.chem.engine import ChemistryEngine, InvalidStructureError
from openchem.chem.structure_templates import (
    combine_to_the_right,
    molblock_needs_document_insert,
    place_to_the_right,
)
from openchem.chem.stereochemistry import StereochemistryConflict
from openchem.commands.conformer_commands import RotateStructureCommand
from openchem.commands.molecule_commands import EditStructureCommand
from openchem.domain.molecule import MoleculeModel
from openchem.events.base import EventBus
from openchem.events.events import MoleculeChanged
from openchem.ui.editor_backend import EditorBackend
from openchem.ui.widgets.ketcher_editor_backend import KetcherEditorBackend
from openchem.ui.widgets.help_tooltip import HelpTooltip, apply_help_tooltip


#: TIER 2 BECAUSE IT CHANGES WHAT A DRAG MEANS. A mode that silently
#: reassigns the primary gesture is the one thing a user must never be in
#: doubt about, which is why a readout bar exists only while it is on.
ROTATE_HELP = HelpTooltip(
    text=(
        "Turn the structure in three dimensions and keep the result as "
        "the drawing.\n\n"
        "While this is on, dragging on the canvas ROTATES instead of "
        "drawing, and no bond is created. The rotation is rigid -- every "
        "bond length and angle is unchanged -- and it lands on the undo "
        "stack as a single step. A drag that moves nothing pushes nothing."
    ),
    tier=2,
    help_id="editor.rotate_in_3d",
    topic="editor",
)

#: A DIFFERENT CONCEPT FROM THE MODE ITSELF: this DISCARDS, where turning
#: the mode off keeps whatever the structure now looks like.
#:
#: **IT USED TO SAY "nothing reaches the undo stack", AND THAT WAS FALSE
#: AFTER A DRAG.** Each drag commits through `RotateStructureCommand`, so
#: by the time Cancel is pressed the turn is already on the stack -- the
#: old wording described the no-drag case and quietly mis-described the
#: only case where this button does anything. Measured on ALANINE: the
#: molblock after Cancel was not the one the mode was entered on.
#: `_cancel_rotation` rewinds to the entry index now, and the text says
#: what that leaves behind.
_ROTATE_CANCEL_HELP = HelpTooltip(
    text=(
        "Leave rotation mode and put the structure back as it was.\n\n"
        "Any turning you did while the mode was on is taken back for "
        "you, which is what makes this different from simply turning "
        "the mode off -- that keeps it.\n\n"
        "Redo brings the rotation back if you change your mind."
    ),
    tier=1,
    help_id="editor.rotate_cancel",
    topic="editor",
)


class MoleculeEditorWidget(QWidget):
    """Hosts an EditorBackend (Ketcher today) for the session's active molecule.

    Never touches RDKit directly: a structure edit is pushed as an
    EditStructureCommand onto the shared QUndoStack, which is the only thing
    that mutates MoleculeModel.

    Ketcher's own toolbar already has a real, working 3D view (its "3D
    Viewer" button opens an embedded Miew dialog that rotates the current
    structure and can bake a 3D-informed stereo edit back into the 2D
    structure via Apply) and a real "Add/Remove explicit hydrogens" action
    -- an earlier pass here built a second, read-only 3D pane inside this
    widget on the mistaken assumption that Ketcher's own 3D view wasn't
    wired up in this vendored build. It was: confirmed live via
    `data-testid="3D Viewer button"`, which the initial audit missed
    because that button has no accessible name, only a `title`/`data-testid`.
    That duplicate pane was removed (MainWindow.set_render_option-driven
    View-menu actions call Ketcher's OWN buttons instead -- see
    KetcherEditorBackend.trigger_toolbar_action).
    """

    #: One atom, when the user selects exactly one on the 2D canvas.
    atom_selected = Signal(int)
    #: The 3D rotation mode was entered or left. **The BUTTON is the only
    #: state**; this exists so a second route to the same gesture can show
    #: it without keeping a copy that can drift -- the reason the CIP
    #: display is one QAction offered from two menus.
    rotation_mode_changed = Signal(bool)
    atom_context_menu = Signal(int, int, int)
    #: One bond, likewise. Ketcher reports both through the same event.
    bond_selected = Signal(int)
    #: A number key over a hovered bond: its molfile position and the order asked for.
    bond_order_key_pressed = Signal(int, int)
    #: The user pressed one of the engine's own controls that this
    #: application already provides. Forwarded so the window can answer
    #: it -- see `EditorBackend.editor_action_requested`.
    editor_action_requested = Signal(str)
    #: The user asked to rotate a molecule with no 3D geometry.
    #: The window answers it, because generating one is a chemical
    #: operation and this widget owns no chemistry.
    geometry_requested = Signal()
    #: What the electron overlay has to say out loud, or "" when the dots
    #: speak for themselves. Carries a REFUSAL or a "no lone pairs", both
    #: of which draw nothing and would otherwise be indistinguishable.
    electron_status = Signal(str)
    #: What the atom numbering covers, or why it covers nothing -- the same
    #: shape as `electron_status`, and load-bearing for the IUPAC mode,
    #: where "0 of 24 atoms numbered" and "numbering failed" are different
    #: facts that both draw nothing.
    atom_number_status = Signal(str)
    #: The canvas drawing was NOT made the molecule's structure, and why; "" when the next drawing
    #: IS applied, so whoever showed the reason can take it down. Before this the rejection was a
    #: bare `return`: a drawn ClF3 (RDKit allows chlorine one bond) left the model on the PREVIOUS
    #: molecule while the canvas showed the new one, and everything computed described the wrong one.
    edit_rejected = Signal(str)

    def __init__(
        self,
        engine: ChemistryEngine,
        event_bus: EventBus,
        undo_stack: QUndoStack,
        backend: EditorBackend | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._engine = engine
        self._event_bus = event_bus
        self._undo_stack = undo_stack
        self._backend: EditorBackend = backend or KetcherEditorBackend(self)
        self._molecule: MoleculeModel | None = None
        #: The constitution the canvas is known to be showing.
        self._synced_smiles: str | None = None
        #: Set while this widget is pushing its own edit; see
        #: `_on_molecule_changed`.
        self._applying_own_edit = False
        #: The last canvas drawing was refused (see `edit_rejected`), so a reason may be on screen.
        self._edit_rejected = False
        #: Bumped on every canvas load so a `getMolfile` that was already
        #: in flight cannot land as a new undo command after Undo. Live
        #: drive of Template Library: Edit > Undo restored benzene, then a
        #: late molfile of benzene+pyridine pushed, which cleared Redo.
        self._canvas_generation = 0
        self._structure_epoch = 0
        self._selected_atom: int | None = None
        self._selected_epoch: int = -1
        self._echo_select = False
        self._pending_attach: dict | None = None
        #: Canonical SMILES of the drawing Undo/Redo just left, ignored
        #: until `_suppress_canvas_until` so Ketcher's lagging getMolfile
        #: cannot push it as a new command.
        self._suppress_canvas_smiles: str | None = None
        self._suppress_canvas_until: float = 0.0
        #: "off", "pairs", or "lewis". Off by default: an annotation
        #: nobody asked for is one more thing on a crowded canvas.
        self._electron_mode = "off"
        #: Set while `_cancel_rotation` is driving the button, so the one
        #: exit path knows this leave DISCARDS rather than keeps. It is a
        #: parameter on a single call rather than a second `end_rotation`
        #: caller, because two callers is what let the keep-path go
        #: missing for a whole release: `_cancel_rotation` was the only
        #: one, and every other way of leaving told the page nothing.
        self._rotation_discarding = False
        #: Where the undo stack stood when the mode was entered, so Cancel
        #: can put the document back. **A drag COMMITS** -- see
        #: `_on_rotation_finished` -- so by the time Cancel is pressed the
        #: turn is already the structure, and restoring only the page would
        #: leave the drawing and the model showing different geometries.
        self._rotation_entry_index = 0
        #: Whether (R)/(S) and (E)/(Z) are shown. Off by default, same
        #: reasoning. Lives here rather than in the window so the labels are
        #: recomputed whenever the structure changes -- see
        #: `_refresh_annotations`.
        self._cip_labels = False
        #: Which numbering is drawn beside the atoms: "off", "index" or
        #: "locants". Lives here rather than in the window for the reason
        #: `_cip_labels` gives -- the labels are recomputed whenever the
        #: structure changes, without every caller remembering to.
        self._atom_number_mode = "off"
        #: Bumped per recompute so the page can refuse a stale set. It never
        #: decides alone: the page also checks the labels against the struct
        #: it is holding, because a counter cannot see a structure change.
        self._atom_number_generation = 0

        # **A MODE, and an unmistakable one.** It steals the drag
        # gesture, so the user must never be in doubt about whether a drag
        # will draw a bond or turn the molecule. The bar appears only
        # while the mode is on.
        self._rotate_button = QPushButton("Rotate 3D", self)
        self._rotate_button.setCheckable(True)
        apply_help_tooltip(self._rotate_button, ROTATE_HELP)
        self._rotate_button.toggled.connect(self._on_rotate_toggled)
        self._rotate_readout = QLabel("", self)
        self._rotate_cancel = QPushButton("Cancel", self)
        apply_help_tooltip(self._rotate_cancel, _ROTATE_CANCEL_HELP)
        self._rotate_cancel.clicked.connect(self._cancel_rotation)
        for widget in (self._rotate_readout, self._rotate_cancel):
            widget.setVisible(False)

        # **THE OTHER HALF OF ESCAPE.** main.jsx listens on `document`,
        # which covers focus anywhere in the PAGE -- and covers nothing
        # once focus is on a panel, the project tree or the menu bar.
        # `WindowShortcut` answers there. Disabled unless the mode is
        # on, so Escape goes on meaning what it usually means
        # everywhere else; a modal dialog is its own window and is not
        # affected either way.
        self._rotate_escape = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self._rotate_escape.setContext(Qt.WindowShortcut)
        self._rotate_escape.setEnabled(False)
        self._rotate_escape.activated.connect(self._on_escape)

        rotate_bar = QHBoxLayout()
        rotate_bar.setContentsMargins(4, 2, 4, 2)
        rotate_bar.addWidget(self._rotate_button)
        rotate_bar.addWidget(self._rotate_readout)
        rotate_bar.addStretch()
        rotate_bar.addWidget(self._rotate_cancel)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(rotate_bar)
        layout.addWidget(self._backend.widget())

        self._backend.edited.connect(self._on_editor_edited)
        # Straight through: the widget adds nothing to an atom index,
        # and a consumer should not have to reach for the backend.
        self._backend.atom_selected.connect(self._on_atom_selected_for_attach)
        self._backend.atom_selected.connect(self.atom_selected)
        self._backend.atom_selection_cleared.connect(self._on_atom_selection_cleared)
        self._backend.atom_context_menu.connect(self.atom_context_menu)
        self._backend.bond_selected.connect(self.bond_selected)
        self._backend.bond_order_key_pressed.connect(self.bond_order_key_pressed)
        self._backend.editor_action_requested.connect(self.editor_action_requested)
        # The canvas has to follow changes it did not make. Undo is the one
        # that matters: `EditStructureCommand` reverts the model and
        # publishes `MoleculeChanged`, and nothing was listening -- so
        # pasting a structure and pressing Ctrl+Z emptied the molecule while
        # the editor went on drawing it. Confirmed live: after an undo the
        # Properties panel read mol_wt 0 with a blank formula and aspirin
        # was still on screen.
        self._backend.rotation_angles_changed.connect(self._on_rotation_angles)
        self._backend.rotation_finished.connect(self._on_rotation_finished)
        self._backend.rotation_exit_requested.connect(self._on_page_exit_requested)
        event_bus.subscribe(MoleculeChanged, self._on_molecule_changed)

    def set_molecule(self, molecule: MoleculeModel | None) -> None:
        self._cancel_pending_attach(silent=True)
        self._canvas_generation += 1
        self._structure_epoch += 1
        self._molecule = molecule
        self._synced_smiles = molecule.canonical_smiles if molecule is not None else None
        if molecule is not None and molecule.molblock:
            self._backend.load_molblock(molecule.molblock)
        else:
            # No molecule selected, or a freshly-created one with no
            # structure yet -- clear the canvas instead of silently leaving
            # whatever the previous molecule (or an orphaned pre-selection
            # drawing) left on screen.
            self._backend.clear()
        # The CHEMISTRY tier: a different structure means different
        # counts, and the page cannot work them out for itself. Done here
        # rather than at each call site so that every route into a new
        # structure -- selection, undo, adopt, rotate -- refreshes the
        # annotations without having to remember to.
        self._refresh_annotations()

    def set_render_option(self, name: str, value: object) -> None:
        """Proxies to the underlying EditorBackend's own display option
        (e.g. Ketcher's `showHydrogenLabels`) -- lets MainWindow's View
        menu reach a capability Ketcher already has, without MainWindow
        reaching past this widget into `_backend` directly."""
        self._backend.set_render_option(name, value)

    def set_atom_tool(
        self, symbol: str, mass_number: int | None = None
    ) -> bool:
        """Arm the canvas to draw `symbol` on the next click -- what the
        application's periodic table does with a chosen element, and with
        a chosen isotope. See `EditorBackend.set_atom_tool` for why it
        arms rather than places.

        **The answer is passed through, not discarded**: the backend may
        DROP the arming, and a caller that says "ready to place" anyway
        puts a claim on the status bar the canvas disagrees with.
        """
        return self._backend.set_atom_tool(symbol, mass_number)

    def open_atom_editor(self, atom_index: int) -> None:
        """Ketcher's own atom dialog, offered from our context menu."""
        self._backend.open_atom_editor(atom_index)

    def select_atoms(self, atom_indices: list[int]) -> None:
        """Show the user which atoms these are, on the canvas.

        Marks the next ``atom_selected`` as programmatic so an armed
        fragment does not fuse on an Inspector or drive echo.
        """
        self._echo_select = True
        if not atom_indices:
            self._on_atom_selection_cleared()
            self._echo_select = False
        self._backend.select_atoms(atom_indices)

    def get_molblock(self, callback) -> None:
        """The live canvas, not the stored `MoleculeModel` molblock."""
        self._backend.get_molblock(callback)

    def _on_atom_selected_for_attach(self, atom_index: int) -> None:
        echo = self._echo_select
        self._echo_select = False
        self._selected_atom = atom_index
        self._selected_epoch = self._structure_epoch
        if echo:
            return
        self._complete_pending_on_atom(atom_index)

    def _on_atom_selection_cleared(self) -> None:
        self._selected_atom = None
        self._selected_epoch = -1

    def _live_selected_atom(self) -> int | None:
        if self._selected_atom is None:
            return None
        if self._selected_epoch != self._structure_epoch:
            return None
        return self._selected_atom

    def _canvas_is_empty(self) -> bool:
        return self._molecule is None or not (self._molecule.molblock or "").strip()

    def _cancel_pending_attach(self, *, silent: bool = False) -> None:
        pending = self._pending_attach
        self._pending_attach = None
        self._sync_escape()
        if pending is not None and not silent:
            pending["callback"]("Attach cancelled.")

    def _sync_escape(self) -> None:
        rotating = self._rotate_button.isChecked()
        self._rotate_escape.setEnabled(rotating or self._pending_attach is not None)

    def _is_linker_molblock(self, molblock: str) -> bool:
        from openchem.chem.fragment_fuse import FragmentAttachError, linker_molblock_for

        try:
            linker_molblock_for(molblock)
        except FragmentAttachError:
            return False
        return True

    def attach_fragment_molblock(self, molblock: str, callback) -> None:
        """Fuse a one-dummy fragment at the selected canvas atom, or arm click-to-attach."""
        from openchem.chem.fragment_fuse import FragmentAttachError, fuse_fragment

        if self._canvas_is_empty():
            callback("The canvas is empty.")
            return
        self._cancel_pending_attach(silent=True)
        live = self._live_selected_atom()
        linker = self._is_linker_molblock(molblock)
        if live is not None and not linker:
            self._fuse_one(molblock, live, callback)
            return
        self._pending_attach = {
            "molblock": molblock,
            "callback": callback,
            "linker": linker,
            "first": None,
            "epoch": self._structure_epoch,
            "generation": self._canvas_generation,
        }
        self._sync_escape()
        callback("Click an atom to attach." if not linker else "Click the first atom to attach.")

    def _complete_pending_on_atom(self, atom_index: int) -> None:
        pending = self._pending_attach
        if pending is None:
            return
        if pending["epoch"] != self._structure_epoch or pending["generation"] != self._canvas_generation:
            self._cancel_pending_attach()
            return
        if pending["linker"]:
            if pending["first"] is None:
                pending["first"] = atom_index
                pending["callback"]("Click the second atom to attach.")
                return
            if pending["first"] == atom_index:
                pending["callback"]("the linker needs two different canvas atoms")
                return
            first = pending["first"]
            molblock = pending["molblock"]
            callback = pending["callback"]
            self._pending_attach = None
            self._sync_escape()
            self._fuse_two(molblock, first, atom_index, callback)
            return
        molblock = pending["molblock"]
        callback = pending["callback"]
        self._pending_attach = None
        self._sync_escape()
        self._fuse_one(molblock, atom_index, callback)

    def _fuse_one(self, molblock: str, selected: int, callback) -> None:
        from openchem.chem.fragment_fuse import FragmentAttachError, fuse_fragment

        def after_canvas(canvas: str | None) -> None:
            try:
                fused = fuse_fragment(canvas or "", selected, molblock)
            except FragmentAttachError as exc:
                callback(str(exc))
                return
            self._backend.replace_document(fused, callback)

        self._backend.get_molblock(after_canvas)

    def _fuse_two(self, molblock: str, atom_a: int, atom_b: int, callback) -> None:
        from openchem.chem.fragment_fuse import FragmentAttachError, fuse_linker

        def after_canvas(canvas: str | None) -> None:
            try:
                fused = fuse_linker(canvas or "", atom_a, atom_b, molblock)
            except FragmentAttachError as exc:
                callback(str(exc))
                return
            self._backend.replace_document(fused, callback)

        self._backend.get_molblock(after_canvas)

    def insert_template_molblock(self, molblock: str, callback) -> None:
        """Place `molblock` to the right of the drawing and insert it.

        `callback(error)` is `None` on success. The resulting canvas change
        still goes through `edited` -> `EditStructureCommand`.
        """
        self._cancel_pending_attach(silent=True)
        def after_canvas(canvas: str | None) -> None:
            try:
                if molblock_needs_document_insert(molblock):
                    document = combine_to_the_right(canvas or "", molblock)
                else:
                    document = None
                    placed = place_to_the_right(canvas or "", molblock)
            except Exception as exc:  # noqa: BLE001 - show the refusal, never crash the dialog
                callback(str(exc))
                return
            if document is not None:
                self._backend.replace_document(document, callback)
            else:
                self._backend.add_fragment(placed, callback)

        self._backend.get_molblock(after_canvas)

    def trigger_toolbar_action(self, test_id: str) -> None:
        """Proxies to one of Ketcher's own real toolbar buttons (e.g. "Add/
        Remove explicit hydrogens", "3D Viewer") by its stable
        `data-testid` -- see KetcherEditorBackend.trigger_toolbar_action
        for why this goes through Ketcher's actual button rather than a
        reimplementation."""
        self._backend.trigger_toolbar_action(test_id)

    def _on_molecule_changed(self, event: MoleculeChanged) -> None:
        """Reload the canvas when the model moved underneath it.

        COMPARED ON CANONICAL SMILES, NOT ON THE MOLBLOCK TEXT.
        `EditStructureCommand` re-canonicalises through the engine, so the
        stored molblock is not textually what the editor handed over even
        when nothing about the structure changed. Comparing the text would
        reload the canvas after every single edit -- pulling the drawing
        out from under someone mid-structure, which is far worse than the
        bug this fixes.

        Comparing constitution means a user's own edit is a no-op here
        (the model now holds what they just drew) while an undo, a redo or
        a paste is a real difference and reloads. Moving an atom without
        changing the structure also correctly does nothing, so a layout
        tweak is never undone by a refresh.
        """
        if self._applying_own_edit:
            # `EditStructureCommand` publishes from inside `push()`, before
            # `_synced_smiles` can be brought up to date, so the comparison
            # below is not yet meaningful. Needed as well as the comparison
            # rather than instead of it: the flag covers delivery DURING
            # the push, the comparison covers delivery after it, and which
            # one happens depends on how the bus is connected.
            return
        if self._molecule is None or event.molecule_uuid != self._molecule.uuid:
            return
        if self._molecule.canonical_smiles == self._synced_smiles:
            return
        # The canvas still holds `_synced_smiles` until `setMolecule`
        # finishes. A change event in that window is the old drawing, not
        # a new edit; applying it pushes a command and discards Redo.
        self._suppress_canvas_smiles = self._synced_smiles
        self._suppress_canvas_until = time.monotonic() + 2.0
        self.set_molecule(self._molecule)

    def _on_editor_edited(self) -> None:
        if self._molecule is None:
            return
        generation = self._canvas_generation

        def apply(molblock: str | None) -> None:
            if generation != self._canvas_generation:
                return
            self.apply_edited_molblock(molblock)

        self._backend.get_molblock(apply)

    def apply_edited_molblock(self, molblock: str | None) -> None:
        """Make the canvas's drawing the model's structure: one canvas edit, applied.

        Public because it IS the edit path -- the backend hands the new molfile here --
        and because the driven edit-burst profiler has to measure exactly this rather
        than a copy of it that drifts. The command is marked `during_edit`: the person is
        drawing, more edits may follow, and whatever recomputes because of the change
        waits for the scheduler's `RecalculationDue`.
        """
        if not molblock or self._molecule is None:
            return
        # Textually the drawing already stored. Ketcher reports this for a load
        # echo and for a selection that is not an edit. A real 2D move is a
        # different molblock, so it is not caught here.
        if molblock == (self._molecule.molblock or ""):
            return
        try:
            incoming = MoleculeModel(display_name="canvas")
            self._engine.set_structure_from_molblock(incoming, molblock, allow_hypervalent=True)
        except (InvalidStructureError, ValueError) as error:
            # NOTHING ELSE HAPPENS: no command (so no undo step and Redo survives), no change to the
            # model, its identity, its conformers or its results. The person is only told, because the
            # canvas still shows a drawing the molecule does not have.
            self._edit_rejected = True
            self.edit_rejected.emit(
                f"This drawing was not applied, so the molecule is unchanged ({error}). "
                "Correct the drawing, or undo it, to bring the canvas back in step."
            )
            return
        if self._edit_rejected:
            # A readable drawing again (an undo, or the fix): take the reason down.
            self._edit_rejected = False
            self.edit_rejected.emit("")
        if (
            incoming.molblock == (self._molecule.molblock or "")
            and incoming.canonical_smiles == self._molecule.canonical_smiles
        ):
            return
        if self._undo_stack.canRedo():
            # Echo of the restored drawing, or Ketcher still holding the
            # undone one (live drive: ~3 s after Undo, not 400 ms). Either
            # molfile would push a command and discard Redo.
            if incoming.canonical_smiles == self._synced_smiles:
                return
            pending = self._undo_stack.command(self._undo_stack.index())
            if (
                isinstance(pending, EditStructureCommand)
                and pending.redo_smiles() == incoming.canonical_smiles
            ):
                return
        if (
            self._suppress_canvas_smiles is not None
            and incoming.canonical_smiles == self._suppress_canvas_smiles
            and time.monotonic() < self._suppress_canvas_until
        ):
            return
        # What the canvas was known to be showing BEFORE this edit --
        # read now, because the push below overwrites it.
        was = self._synced_smiles
        self._cancel_pending_attach(silent=True)
        command = EditStructureCommand(
            self._engine, self._molecule, molblock, self._event_bus, during_edit=True
        )
        self._structure_epoch += 1
        self._applying_own_edit = True
        try:
            self._undo_stack.push(command)
        finally:
            # In a finally block: leaving this set would make the
            # canvas permanently deaf to undo, which is the bug this
            # whole path exists to fix.
            self._applying_own_edit = False
        # Recorded AFTER the command runs, so it holds the engine's
        # canonical form rather than the editor's -- which is what
        # `_on_molecule_changed` compares against.
        self._synced_smiles = self._molecule.canonical_smiles
        # AFTER the push, and the ordering is load-bearing. The command
        # is what makes the model authoritative; the lone-pair counts
        # are keyed on MOLFILE POSITION, so refreshing before it would
        # compute them from the previous structure and put the dots on
        # the wrong atoms -- the exact failure this call exists to fix.
        self._refresh_annotations(structure_changed=self._synced_smiles != was)

    # --- calculated annotations ---------------------------------------------
    #
    # The class of display this application did not have, and the source of
    # two bugs. A CALCULATED ANNOTATION derives from the current molecular
    # graph and is drawn attached to it -- lone pairs, CIP descriptors -- so
    # unlike one of Ketcher's render options it cannot re-derive itself when
    # the structure changes. Something has to recompute it, and that
    # something is here.
    #
    # THE CONTRACT: every route that makes a new authoritative
    # `MoleculeModel` structure ends in `set_molecule` -- selection, undo,
    # redo, paste, a quick fix, adopting a conformer, committing a rotation,
    # aromatize, explicit hydrogens -- because all of them publish
    # `MoleculeChanged` and `_on_molecule_changed` reloads. The one route
    # that does NOT is the user drawing on the canvas, which is why
    # `_on_editor_edited` calls this itself.
    #
    # The two paths deliberately do not converge any further than this.
    # `set_molecule` also reloads the canvas, and doing that on the user's
    # own edit would pull the drawing out from under them mid-structure --
    # far worse than the bug it would fix, as `_on_molecule_changed` records.

    def _refresh_annotations(self, structure_changed: bool = True) -> None:
        """Recompute what is drawn ON the structure, when the structure moved.

        **TIERED, and the tiering is the point rather than an
        optimisation.** `_publish_electron_overlay` runs a `LewisAnalysis`,
        and the page's own three tiers (chemistry / positions / viewport)
        exist so that a pan does not re-measure a label. A coordinate-only
        change -- Layout, Clean Up, dragging an atom -- moves no chemistry,
        and the page already repositions the dots for it from the struct it
        has. Recomputing here as well would make this "every change
        recalculates everything", which is what those tiers were built to
        prevent.

        `structure_changed` defaults to True because that is what every
        caller except the canvas-edit path means: `set_molecule` is handed a
        different molecule.
        """
        if not structure_changed:
            return
        self._publish_electron_overlay()
        if self._cip_labels:
            self._backend.set_cip_labels(True)
        self._publish_atom_numbers()

    def set_bond_click_enabled(self, enabled: bool) -> None:
        """Whether a click on a bond cycles its order."""
        self._backend.set_bond_click_enabled(enabled)

    def set_bond_keys_enabled(self, enabled: bool) -> None:
        """Whether a number key over a hovered bond reaches the application."""
        self._backend.set_bond_keys_enabled(enabled)

    def set_cip_labels(self, on: bool) -> None:
        """Show CIP stereo descriptors on the canvas, or take them off.

        **The MODE lives here rather than in the window**, exactly as
        `set_electron_mode`'s does and for the same reason: the labels are
        then recomputed whenever the molecule changes without every caller
        having to remember to. The window only ever says which state it
        wants.

        Turning it ON recomputes rather than resurrecting: the backend's
        refresh clears the old descriptors before writing the new ones, so
        a centre that stopped being a stereocentre while the display was off
        does not come back wearing its old label.
        """
        self._cip_labels = on
        self._backend.set_cip_labels(on)

    def cip_labels(self) -> bool:
        return self._cip_labels

    # --- the electron overlay -----------------------------------------------

    def set_electron_mode(self, mode: str) -> None:
        """Show lone pairs on the canvas, or take them off with "off".

        **The MODE lives here rather than in the window**, so that the
        payload is rebuilt whenever the molecule changes without every
        caller having to remember to. `set_molecule` republishes; the
        window only ever says which mode it wants.
        """
        self._electron_mode = mode
        self._publish_electron_overlay()

    def electron_mode(self) -> str:
        return self._electron_mode

    def _publish_electron_overlay(self) -> None:
        """Recompute the counts and hand them over. The CHEMISTRY tier.

        Reached only when the mode changes or the structure does -- never
        on a pan, a zoom or a rotation frame, which the page answers from
        what it already has. `LewisAnalysis` on every frame would be
        absurd, and the page has no way to know it should not ask.
        """
        if self._electron_mode == "off" or self._molecule is None:
            self._backend.set_electron_overlay(None)
            self.electron_status.emit("")
            return
        overlay = electron_overlay.for_molblock(self._molecule.molblock)
        payload = overlay.to_payload()
        payload["mode"] = self._electron_mode
        self._backend.set_electron_overlay(payload)
        self.electron_status.emit(overlay.status_message())

    # --- atom numbering -----------------------------------------------------

    def set_atom_number_mode(self, mode: str) -> None:
        """"off", "index" (1-based drawing positions) or "locants" (IUPAC).

        The MODE lives here, exactly as `_cip_labels` and the electron mode
        do, so that the numbers are recomputed whenever the molecule changes
        rather than going stale until somebody toggles the menu again --
        which is the bug the CIP labels were reported for.
        """
        self._atom_number_mode = mode
        self._publish_atom_numbers()

    def atom_number_mode(self) -> str:
        return self._atom_number_mode

    def _publish_atom_numbers(self) -> None:
        """Compute the labels and hand them over. The CHEMISTRY tier.

        Reached when the mode changes or the STRUCTURE changes, never on a
        pan, a zoom or a rotation frame -- the page repositions what it has
        from one transform attribute. The IUPAC mode runs the naming engine
        (measured 12.1 ms mean, 86 ms worst over the 187-molecule corpus),
        which is cheap per edit and absurd per frame.
        """
        if self._atom_number_mode == "off" or self._molecule is None:
            self._backend.set_atom_numbers(None)
            self.atom_number_status.emit("")
            return
        molblock = self._molecule.molblock
        if not molblock:
            self._backend.set_atom_numbers(None)
            self.atom_number_status.emit("")
            return
        self._atom_number_generation += 1
        labels, status = atom_numbering.labels_for_molblock(
            molblock, self._atom_number_mode
        )
        self._backend.set_atom_numbers(
            {
                "generation": self._atom_number_generation,
                # The DRAWING's fingerprint, so a payload can be tied to the
                # structure it was computed for rather than to arrival order.
                # The same function the result store stamps results with, so
                # a payload and a stored result agree on what "this drawing"
                # means.
                "fingerprint": input_fingerprint(self._engine, self._molecule, DRAWING),
                # WHAT THE PAGE CHECKS. The fingerprint is for a person and a
                # log; this is the one identity both sides can compute, so a
                # payload for the previous structure is refused rather than
                # drawn on a plausible wrong atom.
                "structure": atom_numbering.structure_key(molblock),
                "labels": {str(position): text for position, text in labels.items()},
            }
        )
        self.atom_number_status.emit(status)

    # --- 3D rotation mode ---------------------------------------------------

    def has_geometry(self) -> bool:
        """Does the drawing on the canvas carry real 3D coordinates?

        Public because the window has to answer `geometry_requested` and
        then decide whether the answer worked. Without it the obvious
        implementation -- "put a geometry in, then turn the mode back on"
        -- loops forever whenever putting one in fails.
        """
        return self._molecule is not None and _has_3d(self._molecule)

    def begin_rotation(self) -> None:
        """Enter the mode from outside, as if the button had been pressed.

        Through the button rather than past it, so the checked state, the
        bar and the page all follow exactly as they do for a click. A
        caller that has just supplied a geometry uses this; one that has
        not will simply be asked for one again, which is the same
        behaviour as the button.
        """
        self._rotate_button.setChecked(True)

    def rotation_active(self) -> bool:
        """Whether the 3D rotation mode is on, read off the button itself.

        The authoritative answer. Used by the driven check's
        `rotate_report`, which exists because the mode has TWO controls
        now -- the button and the Structure menu's tick -- and whether they
        agree is the thing no screenshot can carry: the menu is closed in
        every shot.
        """
        return self._rotate_button.isChecked()

    def toggle_rotation(self) -> None:
        """Enter the mode if it is off, leave it if it is on.

        **CLICKS THE REAL BUTTON**, like `begin_rotation` above and for the
        same reason: the checked state, the bar and the page all follow
        exactly as they do for a press. A caller that flipped the mode
        directly would leave the button showing the opposite.
        """
        self._rotate_button.click()

    def _on_rotate_toggled(self, on: bool) -> None:
        """Enter or leave the mode, then report where it ACTUALLY ended up.

        **THE BUTTON IS RE-READ RATHER THAN `on` FORWARDED**, and a
        measurement is why. This method REFUSES in three places by calling
        `setChecked(False)` on the button that is mid-emission, and Qt runs
        that nested emission to completion before the outer one reaches its
        remaining slots. So a listener connected to `toggled` directly sees
        `[False, True]` -- the refusal first and the request last -- and
        ends up believing the mode is on. Measured exactly that way: the
        Structure menu's tick read checked over an unchecked button.

        In a `finally`, so all four exits report. Three of them are
        refusals, and a refusal is the one a second control most needs to
        hear about.
        """
        try:
            self._apply_rotation_toggle(on)
        finally:
            self.rotation_mode_changed.emit(self._rotate_button.isChecked())

    def _apply_rotation_toggle(self, on: bool) -> None:
        """Enter or leave the mode.

        **Entering mutates nothing.** The page snapshots the geometry and
        rotates a copy, so toggling on and straight off again leaves the
        structure byte-identical -- which is what makes a mode you tried
        out of curiosity safe.

        **LEAVING HAS TO TELL THE PAGE, AND THE FIRST VERSION DID NOT.** It
        hid the bar and returned. The overlay is `inset:0; z-index:20`, so
        it stayed and went on swallowing every click on the canvas -- while
        `_cancel_rotation` was the ONLY caller of `end_rotation`, and
        un-checking the button HIDES Cancel. The gesture that looks like the
        way out removed the only way out; after one F7-off there was no exit
        at all. Reported as "I clicked f7 ... and while it works, I am unable
        to leave the 3d rotate mode".

        **`restore=False` here, and Cancel keeps `restore=True`.** Every drag
        has already committed through `RotateStructureCommand`
        (`_on_rotation_finished`), so by the time the mode is left the
        rotation IS the structure and Ctrl+Z is what takes it back. Restoring
        here would revert the PAGE while the model kept the rotation, which
        is the two-surfaces-disagreeing failure this file keeps finding.
        """
        for widget in (self._rotate_readout, self._rotate_cancel):
            widget.setVisible(on)
        self._sync_escape() if not on else self._rotate_escape.setEnabled(True)
        if not on:
            self._backend.end_rotation(restore=self._rotation_discarding)
            return
        if self._molecule is None or not self._molecule.molblock:
            self._rotate_button.setChecked(False)
            return
        if not _has_3d(self._molecule):
            # **ROTATING A FLAT DRAWING IS NOT ROTATION.** With every z at
            # zero, turning about the vertical axis only squashes the
            # picture -- so the mode asks for a geometry rather than
            # pretending it has one. Entering has still mutated nothing:
            # the window offers, and waits for an answer.
            self._rotate_button.setChecked(False)
            self.geometry_requested.emit()
            return
        self._rotate_readout.setText("X 0\u00b0   Y 0\u00b0")
        self._rotation_entry_index = self._undo_stack.index()
        if not self._backend.start_rotation():
            # The editor could not enter -- its page is still loading, or
            # it is a backend with no rotation at all. **The button comes
            # back up rather than claiming a mode nothing is in.** A
            # banner and a live readout over a canvas where dragging still
            # draws bonds is the failure this whole line of work keeps
            # finding: a control that says it did something it did not.
            self._rotate_button.setChecked(False)

    def _on_page_exit_requested(self, discard: bool) -> None:
        """The overlay's own Done/Cancel, and Escape inside the page.

        **IT PRESSES THE CONTROLS**, like every other second route in
        this widget: the button is the authority on the mode, so a
        handler that ended the rotation directly would leave the
        button, the menu tick and the context menu all still ticked.

        Guarded on the button rather than trusted, because the page
        can ask twice -- a click on Done also lands as a `click` on
        the overlay -- and a second `setChecked(False)` on an already
        unchecked button emits nothing, while a second
        `_cancel_rotation` would rewind the undo stack a second time.
        """
        if not self._rotate_button.isChecked():
            return
        if discard:
            self._cancel_rotation()
        else:
            self._rotate_button.setChecked(False)

    def _on_escape(self) -> None:
        """Escape with focus outside the page. Same exit as Done."""
        if self._pending_attach is not None:
            self._cancel_pending_attach()
            return
        self._on_page_exit_requested(discard=False)

    def _on_rotation_angles(self, x_degrees: float, y_degrees: float) -> None:
        self._rotate_readout.setText(f"X {x_degrees:.0f}\u00b0   Y {y_degrees:.0f}\u00b0")

    def _cancel_rotation(self, _checked: bool = False) -> None:
        """Leave the mode, putting the entry geometry back.

        A conformer generated on the way in stays -- cancelling a rotation
        must not delete a legitimate structure.

        **IT DRIVES THE BUTTON RATHER THAN THE PAGE**, so that every way of
        leaving goes through `_apply_rotation_toggle` and there is exactly
        ONE `end_rotation` call site. The obvious version -- end the mode
        here, then uncheck -- ends it twice now that un-checking also ends
        it, and relies on the page tolerating the second call. More to the
        point, two call sites is how the keep-path came to be missing at
        all: this method was the only caller, so the button, F7 and the
        menu tick all left the overlay in place.

        `_rotation_discarding` is what makes the two exits differ, and it
        is the whole difference: this one restores the entry geometry,
        every other one keeps what the drags committed.
        """
        # **THE DOCUMENT, THEN THE PAGE.** `end_rotation(restore=True)` puts
        # back the PAGE's entry snapshot, and main.jsx records that mutating
        # positions fires no `change` event -- so on its own it left the
        # canvas showing the entry geometry while the model held the last
        # committed drag. Measured on ALANINE: after one drag the molblock
        # came back different from the one the mode was entered on, and both
        # halves of this button's stated contract were false.
        self._undo_stack.setIndex(self._rotation_entry_index)
        self._rotation_discarding = True
        try:
            self._rotate_button.setChecked(False)
        finally:
            self._rotation_discarding = False

    def _on_rotation_finished(self) -> None:
        """A drag ended: read the structure back and commit it once."""
        if self._molecule is None:
            return
        self._backend.get_molblock(self._commit_rotation)

    def _commit_rotation(self, molblock: str | None) -> None:
        if not molblock or self._molecule is None:
            return
        try:
            command = RotateStructureCommand(
                self._engine,
                self._molecule,
                molblock,
                self._event_bus,
                on_applied=self.set_molecule,
            )
        except StereochemistryConflict as exc:
            QMessageBox.warning(self, "Rotate 3D", str(exc))
            self._cancel_rotation()
            return
        if not command.moved:
            # A zero-distance drag. Nothing moved, so nothing is pushed --
            # an undo entry that restores what is already there is worse
            # than no entry at all.
            #
            # **ASKED OF THE COMMAND, NOT OF THE TEXT.** The obvious
            # version of this compares the incoming molblock with the
            # model's, and is never true: the editor's copy is at
            # Ketcher's own scale (measured x0.6994), so the two strings
            # differ on every drag including the ones that moved nothing.
            # The command has restored the scale and can answer on the
            # geometry; this widget may not import RDKit and could not.
            return
        self._applying_own_edit = True
        try:
            self._undo_stack.push(command)
        finally:
            self._applying_own_edit = False


def _has_3d(molecule) -> bool:
    """Does this molecule's drawing carry real 3D coordinates?

    Read off the molblock's z column rather than through RDKit, because
    `ui/` may not import it (`tests/test_layering.py`).
    """
    lines = (molecule.molblock or "").splitlines()
    if len(lines) < 5:
        return False
    try:
        count = int(lines[3][:3])
    except ValueError:
        return False
    try:
        zs = [float(lines[4 + i][20:30]) for i in range(count)]
    except (IndexError, ValueError):
        return False
    return max(zs) - min(zs) > 0.01
