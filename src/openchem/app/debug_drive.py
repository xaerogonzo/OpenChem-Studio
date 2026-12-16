"""Script the running application, for measurements that need the REAL window.

**WHY THIS IS IN THE APP RATHER THAN A HARNESS.** `CLAUDE.md` and
`docs/ARCHITECTURE.md` record four occasions where an out-of-app Qt
harness said the opposite of the running application -- no clipping while
the app clipped, no horizontal scrollbar while the app had one, a
full-width label while the app truncated. So a measurement has to happen
inside the real `MainWindow`, with its real docks, fonts and DPI. What
does NOT have to happen is driving it through the machine's mouse and
keyboard.

**WHAT IT REPLACES.** Every earlier investigation drove the app with
`SetCursorPos` + `mouse_event` + `SendKeys`, which use the real input
queue: the cursor jumps, the app must hold focus for every step, and the
machine is unusable for the length of a run. It is also fragile in a way
that reads as an app bug -- a console window stealing focus mid-sequence
sent a paste somewhere else and the run looked like "the app ignored the
import". Worst of all, the native file dialog had to be driven by hand
every single time.

Here the actions happen INSIDE the process: no cursor, no focus, no file
dialog. The window can sit behind whatever the user is working in.

    OPENCHEM_DRIVE=<script.json>  uv run python -m openchem.main

The full step catalogue, including the traps measured on individual steps,
is `docs/DRIVE_STEPS.md`. The script is a JSON list of steps, run in order:

    [
      {"do": "import",     "path": "C:/tmp/ethylmorphine.mol"},
      {"do": "select",     "molecule": -1},
      {"do": "receptor",   "pdb_id": "6WGT"},
      {"do": "dock_panel", "tag": "after-6wgt"},
      {"do": "panel",      "id": "Properties"},
      {"do": "expand",     "section": "admet"},
      {"do": "calculator", "id": "admet_ml", "parameters": {"tier": "basic"},
                           "after_ms": 45000},
      {"do": "shot",       "path": "C:/tmp/admet.png"},
      {"do": "overlay",    "on": true, "gallery": true, "step": 0},
      {"do": "rotate",     "dx": 120, "dy": -40},
      {"do": "lewis"},
      {"do": "shot",       "path": "C:/tmp/lewis.png", "widget": "lewis"},
      {"do": "resize",     "maximized": true},
      {"do": "resize",     "width": 1100},
      {"do": "rail",       "collapsed": true},
      {"do": "scroll",     "to": "bottom"},
      {"do": "geometry",   "label": "maximized/Quantum"},
      {"do": "open_project",     "path": "C:/tmp/MPMI.ocsproj"},
      {"do": "menu",             "text": "Rotate 3D"},  THIS app's menu
      {"do": "picture",          "index": 0, "path": "..."},  the real
                                                 export, not a screenshot
      {"do": "rotate_report",    "tag": "entered"},     tick, button
                                                       AND the page
      {"do": "key",              "key": "F7"},          a REAL key, at
      {"do": "key", "key": "Escape", "focus": "canvas"}  the focus widget
      {"do": "key", "key": "Comma", "modifiers": "ctrl", "focus": "canvas",
                    "close_modal_after_ms": 1500}  a shortcut that opens a
                                                   modal: named, then closed
      {"do": "control",          "name": "railHidesPanels", "value": false}
                                              a named control of the open
                                              dialog, operated for real
      {"do": "geometry_report",  "tag": "flat"},        z spread AND the
                                                       conformers
      {"do": "select_atom",      "atom": 4}    the inspector ROW, plus
                                              what the CANVAS selected
      {"do": "selection_report"}               the canvas selection alone
      {"do": "batch_select",     "category": "Identity"},
      {"do": "batch_select_all", "filter": "logp"},
      {"do": "batch_fill"},
      {"do": "batch_details",    "molecule": "MPMI"},
      {"do": "batch_report",     "tag": "after"},
      {"do": "align",            "reference": "MPMI", "probes": ["4-HO-MPMI"],
                                 "method": "Common scaffold (MCS)",
                                 "flexibility": "Flexible"},
      {"do": "align_report",     "tag": "after"},
      {"do": "ensemble_visible", "row": 1, "on": false},
      {"do": "overlay_colour",   "mode": "element"},
      {"do": "visual_check",     "surface": "properties", "tag": "at-minimum"},
      {"do": "screen_run",       "receptor": 0}   the REAL Run button
      {"do": "screen_run",       "receptor": 0, "exhaustiveness": 32,
                                 "scoring_function": "vinardo", "seed": 4712},
      {"do": "qc_run",           "calc_type": "NMR (raw shielding)",
                                 "method": "HF-3c"}   the REAL Run button,
                                                      and the identity the
                                                      SERVICE was handed
      {"do": "qc_run",           "engine": "psi4", "calc_type": "Geometry Optimization",
                                 "method": "B3LYP def2-SVP"}   pick the Engine box's entry first
      {"do": "tool_path",        "tool": "psi4", "path": "D:/.../psi4.exe"}   set up a tool for
                                                      THIS run; the real value is put back at `quit`
      {"do": "qc_setup",         "method": "HF STO-3G"}   set the panel,
                                                      press nothing
      {"do": "inspector_report", "expect_spectrum": "stale"}   asserts it
      {"do": "atom_numbers",     "mode": "locants", "tag": "on"}  the View
                                              menu's mode, and what the PAGE
                                              drew, by molfile position
      {"do": "process_report",   "modules": ["openchem.chem.engine"]}  pid,
                                              HEAD, and where each module
                                              was imported from
      {"do": "help_report", "expect": {"source": "bundle", "documents": 4, "topics_at_least": 15,
       "panel_keys_resolve": true, "search": {"query": "Vina", "hits_at_least": 1}}}
                                              where the HELP text came from and that every
                                              panel's key resolves, read off the running
                                              process (the frozen smoke test asserts "bundle")
      {"do": "install_report", "expect": {"status": "verified"}, "wait_ms": 15000}
                                              the install self-check's answer; WAITS while it
                                              is still checking, and fails if it never finishes
      {"do": "log_report",       "tag": "after-draw"}   what the APPLICATION
                                              logged so far (WARNING and up),
                                              de-duplicated by where it happened
      {"do": "expect_clean",     "allow": ["substring"]}   FAILS the run if the
                                              application logged an unallowed
                                              ERROR; never a pass on its own
      {"do": "expect_results",   "expect": {"solubility": "inapplicable",
                                            "fragment_counts": {"facts_contain": ["Nitro"]}}}
                                              what the panels HOLD, so a clean
                                              log cannot pass by silence
      {"do": "descriptors_report", "tag": "x", "values": {"sa_score": 1.58},
       "equals_drawing": true, "alerts_equal_drawing": true}
                                              the always-on descriptors the
                                              READER holds against the same
                                              computed on the DRAWING (see
                                              `_do_descriptors_report`);
                                              `expect_project_table` takes
                                              `cells` to read the table's VALUES
      {"do": "expect_offered",   "hidden": ["detonation"], "footer": "1 calculator ..."}
                                              which calculators the Properties
                                              launcher OFFERS, by row visibility
      {"do": "expect_coverage",  "chips": {"griffin_hlb": "Can run"}, "rows": {"orca.proton_affinity": "✓"}}
                                              what the rows SAY about the drawn
                                              structure before a run, read off
                                              the chips and service-row labels
      {"do": "expect_help",      "topic": "calc-joback-properties"}
                                              which help topic is in FRONT
      {"do": "chip",             "calculator": "detonation", "expect": {"status": "needs_input"}}
                                              PRESS a status chip, and assert
                                              where it went (see `_do_chip`)
      {"do": "service_row",      "calculator": "orca.nmr", "expect": {"panel": "Quantum_Chemistry", "calc_type": "nmr"}}
                                              PRESS a Properties row that opens
                                              another panel, and assert which
                                              panel came forward and what it chose
      {"do": "compare_results",  "property": "geometry_partial_charge",
                                  "expect": {"columns": 2, "atoms": 6}}
                                              open a Calculator Inspector, take
                                              "Compare with..." from ITS menu, and
                                              assert the comparison window
      {"do": "compare_readers",  "names": ["Water", "Ethanol"], "layout": "tabs",
                                  "expect": {"side_by_side": false, "tabs": 2,
                                             "pane_h_at_least": 120}}
                                              Compare's REAL "Open side by side",
                                              then the layout button, and the
                                              pane heights (Show as tabs was a
                                              blank page). `shot` takes
                                              "widget": "compare_readers"
      {"do": "tool_setup",       "tool": "pkasolver"}
                                              the window half of a "Needs setup"
                                              press (see `_do_tool_setup`)
      {"do": "expect_inspectors", "count": 2, "titles": ["QEq"], "apart": true}
                                              how many Calculator Inspectors
                                              are OPEN, side by side
      {"do": "edit_burst",       "grow": "CCO", "edits": 12, "gap_ms": 150}   or   "structures": [a, b]
                                              what a burst of structural edits
                                              COSTS the application (recorded,
                                              never asserted)
      {"do": "quit"}                          ends in a VERDICT and an exit status
    ]

**THE RUN ENDS IN A VERDICT, NOT A SCREENSHOT.** `drive_ledger` keeps every
WARNING-and-above record the application logs, de-duplicated by origin, and
`quit` (or the last step) writes `<script>.report.json` beside the script --
`OPENCHEM_DRIVE_REPORT` names another path -- and exits non-zero when the run
failed: a driver failure (`no molecule selected`, `EXPECT ... FAILED`, a step
that raised), a failed `expect_*`, or an ERROR the application logged that no
`allow` excuses. `{"do": "quit", "tolerate_errors": true}` opts out of the last
for a script that provokes an error on purpose. The report carries the run's
identity (commit, script hash, lockfile hash, Qt/RDKit/Ketcher versions, and the
byte range of `logs/openchem.log` the run wrote) so two runs cannot be confused.

`after_ms` is how long to wait BEFORE the next step, which is how an
asynchronous calculator is waited on. Every step defaults to 400 ms.

It reaches into private attributes of `MainWindow` on purpose: this is a
diagnostic that must drive the window a user actually gets, not a
parallel construction of one, and a public API invented for it would be
a second way to do everything.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, Qt, QTimer
from PySide6.QtWidgets import QDialog, QVBoxLayout, QWidget

from openchem.app import menu_layout
from openchem.app.drive_ledger import ErrorLedger, RunIdentity, log_file_size, write_report

logger = logging.getLogger("openchem.ui")

#: Set to a JSON script path to drive the app. Off otherwise, at the cost
#: of one `os.environ` read at import.
_DRIVE_SCRIPT = os.environ.get("OPENCHEM_DRIVE")

#: Pause between steps when one does not say otherwise. Long enough for a
#: layout pass and a queued event to be delivered, short enough that a
#: twenty-step script is not a coffee break.
_DEFAULT_AFTER_MS = 400


class _WheelTracer(QObject):
    """Logs every `QEvent.Wheel` the application dispatches, at every
    widget it reaches -- including a hop Qt makes on its own: a widget
    whose `wheelEvent` ignores the event has it re-delivered to its
    parent, which is invisible to a filter installed on one widget but not
    to one installed on the whole `QApplication`.

    Installed only by the `wheel_trace` step, for a diagnostic run --
    never in a normal one. Never consumes anything (`eventFilter` always
    returns `False`): it is an observer, and consuming so much as one
    event here would change the very behaviour it exists to describe.
    """

    def eventFilter(self, watched, event) -> bool:  # noqa: N802 - Qt override naming
        from PySide6.QtCore import QEvent

        if event.type() == QEvent.Type.Wheel:
            chain = []
            widget = watched
            while widget is not None:
                chain.append(type(widget).__name__)
                widget = widget.parentWidget() if hasattr(widget, "parentWidget") else None
            object_name = watched.objectName() if hasattr(watched, "objectName") else ""
            under_mouse = watched.underMouse() if hasattr(watched, "underMouse") else None
            has_focus = watched.hasFocus() if hasattr(watched, "hasFocus") else None
            logger.warning(
                "OPENCHEM_DRIVE: wheel-trace receiver=%s objectName=%r underMouse=%s "
                "hasFocus=%s angleDelta=%s pos=%s accepted-before=%s parents=%s",
                type(watched).__name__,
                object_name,
                under_mouse,
                has_focus,
                (event.angleDelta().x(), event.angleDelta().y()),
                (event.position().x(), event.position().y()),
                event.isAccepted(),
                " < ".join(chain),
            )
        return False


def start_if_requested(window: QWidget) -> "_Driver | None":
    """Begin driving `window` when `OPENCHEM_DRIVE` names a script.

    Returns the driver so the caller can keep it alive -- a `QTimer` whose
    owner is garbage collected stops firing, which would strand the script
    half-way through and look like the app hanging.
    """
    if not _DRIVE_SCRIPT:
        return None
    try:
        steps = json.loads(Path(_DRIVE_SCRIPT).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.error("OPENCHEM_DRIVE: cannot read %s: %s", _DRIVE_SCRIPT, exc)
        return None
    if not isinstance(steps, list):
        logger.error("OPENCHEM_DRIVE: %s must contain a JSON list of steps", _DRIVE_SCRIPT)
        return None
    driver = _Driver(window, steps)
    driver.start()
    return driver


def _walk_actions(menu):
    """Every action under `menu`, submenus included.

    Recursive because the interesting ones are two levels down --
    View > 2D Structure Display > Electron Display -- and a driver that
    only saw the top level could not reach anything worth driving.
    """
    for action in menu.actions():
        yield action
        child = action.menu()
        if child is not None:
            yield from _walk_actions(child)


class _Driver(QObject):
    """Runs the steps one at a time, off a `QTimer`.

    Sequential rather than concurrent because the interesting steps are
    asynchronous -- a calculator dispatches to a thread pool -- and the
    thing being measured is what the window looks like AFTER one has
    landed.

    **A QObject so it can carry signals if this harness ever grows them,
    and DELIBERATELY WITHOUT A Qt PARENT.** Parenting it to the window
    would be the reflexive next step and buys nothing here: the window is
    already the context object for both shots, which is what ends the
    script, and an unparented driver stays inspectable after the window
    goes -- `main.py` hangs it off `window._debug_driver`, and a wrapper
    whose C++ object had been destroyed as a child would raise on the way
    past.

    **THE CONTEXT OBJECT MUST STAY THE WINDOW, NOT `self`.** Becoming a
    QObject makes `self` newly available and it is the obvious-looking
    choice; it is also the one that fails in exactly this shape, because
    a pending shot holds the bound method, which holds the driver, so the
    driver cannot be collected while a step is queued. Measured, dropping
    every Python reference and destroying the window:

        parented,   bound to self     cancelled
        parented,   bound to window   cancelled
        UNPARENTED, bound to self     FIRED against a dead window
        UNPARENTED, bound to window   cancelled

    So the two are equivalent only under a parent this class does not
    have. Binding to the window is correct either way, which is why it is
    the one written down.
    """

    def __init__(
        self, window: QWidget, steps: list[dict[str, Any]], report_path: Path | None = None
    ) -> None:
        super().__init__()
        self._window = window
        self._steps = steps
        self._index = 0
        #: What the application logged (see `drive_ledger`). Built here but
        #: attached to the root logger only in `start()` and only for a real
        #: scripted run, so constructing a driver in a test leaves nothing
        #: behind on the process's logging.
        self._ledger = ErrorLedger()
        self._identity: RunIdentity | None = None
        #: The `expect_*` steps' outcomes, kept apart from the ledger: a failed
        #: assertion is the SCRIPT's verdict, not something the application said.
        self._assertions: list[dict[str, Any]] = []
        #: Numbers a step measured (`edit_burst`), by tag. Not assertions: a baseline
        #: is recorded so a later change can be compared against it, and nothing here
        #: passes or fails on a number.
        self._measurements: dict[str, Any] = {}
        #: Substrings excusing an application ERROR, gathered from every
        #: `expect_clean` and from `quit`.
        self._allow: list[str] = []
        self._report_path = report_path
        self._verdict: int | None = None
        #: The Lewis dialog a `lewis` step opened, so a later `shot` can
        #: grab it. Held rather than looked up: it is parented to the
        #: window and finding it by type would be one more place that can
        #: pick the wrong one once a second dialog exists.
        self._lewis: QWidget | None = None

    def start(self) -> None:
        logger.warning("OPENCHEM_DRIVE: %d step(s) from %s", len(self._steps), _DRIVE_SCRIPT)
        # The census's startup metric: the main window has been shown (`main.py` calls
        # `start_if_requested` straight after `window.show()`). It is "window ready",
        # NOT first paint -- an exposed frame is not observable from here.
        import time

        self._measurements["window_ready_epoch"] = time.time()
        logger.warning("OPENCHEM_DRIVE: window_ready epoch=%.3f", self._measurements["window_ready_epoch"])
        if _DRIVE_SCRIPT:
            # A real scripted run: attach the ledger and say which run this is.
            self._identity = RunIdentity.capture(_DRIVE_SCRIPT)
            logging.getLogger().addHandler(self._ledger)
            if self._report_path is None:
                self._report_path = Path(
                    os.environ.get("OPENCHEM_DRIVE_REPORT") or Path(_DRIVE_SCRIPT).with_suffix(".report.json")
                )
        self._answer_modal_boxes()
        # THE WINDOW IS THE CONTEXT OBJECT, NOT THE DRIVER, and it is the
        # right one for a reason beyond `_Driver` being a plain class Qt
        # would refuse: every step acts on that window, so a window that
        # is gone means a script with nothing left to drive. Qt cancels a
        # context-bound shot when the context dies, which ends the chain
        # instead of running the remaining steps against a freed window.
        # `self._window` is safe to reach for here -- `main.py` hangs the
        # driver off the window, so the driver never outlives it.
        QTimer.singleShot(_DEFAULT_AFTER_MS, self._window, self._run_next)

    def _answer_modal_boxes(self) -> None:
        """Answer every `QMessageBox` in the log instead of on screen.

        **THE RULE THIS FILE ALREADY STATES, ONE STEP FURTHER OUT.** A step
        that opens a modal must not `exec()` it, because that spins its own
        event loop and the next step is never scheduled. But the modal that
        actually stopped a run was not opened by a step at all: pressing
        Rotate 3D on a flat drawing makes the WINDOW ask "generate a 3D
        structure for it?", and the run sat on that question with nobody to
        answer it. Measured -- the script ran 12 of 27 steps and the rest
        were reported as though they had simply produced nothing.

        So the harness answers them. **The answer is logged**, which is the
        point: a question the application asked is a fact about the run, and
        one that silently vanished would be worse than the block. `"modal"`
        in the script picks the button; the default is No, because No is the
        answer that changes nothing.
        """
        from PySide6.QtWidgets import QMessageBox

        answer = str(os.environ.get("OPENCHEM_DRIVE_MODAL", "no")).lower()
        button = {
            "yes": QMessageBox.StandardButton.Yes,
            "no": QMessageBox.StandardButton.No,
            "ok": QMessageBox.StandardButton.Ok,
        }.get(answer, QMessageBox.StandardButton.No)

        def answered(kind):
            def stub(parent, title, text, *args, **kwargs):
                logger.warning(
                    "OPENCHEM_DRIVE: modal %s %r -- %r, answered %s",
                    kind, title, text, answer,
                )
                return button
            return stub

        for kind in ("question", "warning", "information", "critical"):
            setattr(QMessageBox, kind, staticmethod(answered(kind)))

    def _run_next(self) -> None:
        if self._index >= len(self._steps):
            logger.warning("OPENCHEM_DRIVE: script complete")
            # A script that ends without `quit` still gets its verdict and its
            # report; the app stays up so somebody can look at the window.
            self._finish()
            return
        step = self._steps[self._index]
        self._index += 1
        action = str(step.get("do", ""))
        try:
            handler = getattr(self, f"_do_{action}", None)
            if handler is None:
                logger.error("OPENCHEM_DRIVE: unknown step %r", action)
            else:
                logger.warning("OPENCHEM_DRIVE: step %d %s", self._index, action)
                handler(step)
        except Exception:  # noqa: BLE001 - a bad script must not kill the app
            logger.exception("OPENCHEM_DRIVE: step %d (%s) failed", self._index, action)
        after = int(step.get("after_ms", _DEFAULT_AFTER_MS))
        # A step that waits for something it cannot size (`wait_web_loaded`) HOLDS the
        # chain and resumes it itself.
        if self.__dict__.pop("_hold_chain", False):
            return
        # A step that runs on its own timers (`panel_cycle`) asks the NEXT step to
        # wait for it, because its length is only known once it has looked.
        after += int(self.__dict__.pop("_defer_ms", 0))
        # A BOUND METHOD, never a lambda capturing self: PySide6 holds a
        # plain callable strongly (see tests/test_qt_object_disposal.py).
        # Context-bound to the window for the reason given in `start`.
        QTimer.singleShot(after, self._window, self._run_next)

    # -- steps ---------------------------------------------------------

    def _do_smiles(self, step: dict[str, Any]) -> None:
        """Add a molecule from SMILES, with no file on disk.

        `import` needs a path, and half of what is worth driving is a
        one-line structure -- writing water to a temp file to look at its
        lone pairs is friction with no purpose.
        """
        from openchem.commands.molecule_commands import AddMoleculeCommand
        from openchem.domain.molecule import MoleculeModel

        window = self._window
        project = window._session.project
        if project is None:
            logger.error("OPENCHEM_DRIVE: no project to add to")
            return
        molecule = MoleculeModel(display_name=str(step.get("name", step["smiles"])))
        window._services.chemistry_engine.set_structure_from_smiles(molecule, str(step["smiles"]))
        window._undo_stack.push(
            AddMoleculeCommand(project, molecule, window._services.event_bus)
        )
        window._project_explorer.refresh()
        window._refresh_molecule_combos()

    def _do_import(self, step: dict[str, Any]) -> None:
        """Import a structure WITHOUT the file dialog.

        `MainWindow._import_molecule` exists to ask the user for a path;
        driving its native dialog was the most fragile part of every
        earlier run, so this pushes the same command with a path already
        in hand. The undo stack is used rather than bypassed, so the
        import is the same operation a user performs.
        """
        from openchem.commands.import_export_commands import ImportMoleculeCommand

        window = self._window
        project = window._session.project
        if project is None:
            logger.error("OPENCHEM_DRIVE: no project to import into")
            return
        command = ImportMoleculeCommand(
            window._services.import_service, project, Path(str(step["path"])), window._services.event_bus
        )
        window._undo_stack.push(command)
        window._project_explorer.refresh()
        window._refresh_molecule_combos()

    def _do_receptor(self, step: dict[str, Any]) -> None:
        """Add a receptor from the library cache, WITHOUT the network.

        `{"do": "receptor", "pdb_id": "6WGT"}`

        Goes through `add_macromolecule` with the same
        `entry_metadata` a real catalogue import records, because
        `ligand_code` is what the Docking panel derives its search box
        from -- an import that skipped the metadata would exercise the
        imported-receptor path instead of the catalogue one, which is a
        different branch and the wrong one to be checking.

        Reads the on-disk cache only. Downloading here would make a
        diagnostic run depend on the network and on RCSB being up, and
        the cache is populated by any real use of File > Receptor Library.
        """
        from openchem.chem.receptor_library import RECEPTOR_LIBRARY
        from openchem.domain.macromolecule import MacromoleculeModel
        from openchem.services.receptor_library_service import cached_structure, entry_metadata

        window = self._window
        pdb_id = str(step["pdb_id"]).upper()
        cached = cached_structure(pdb_id)
        if cached is None:
            logger.error(
                "OPENCHEM_DRIVE: %s is not in the receptor cache -- open it once "
                "through File > Receptor Library first",
                pdb_id,
            )
            return
        structure_text, source_format = cached
        # `"plain": true` drops the catalogue metadata, which is what an
        # imported receptor looks like -- no `ligand_code`, so the panel
        # takes the "no annotated site" branch. The one way to drive the
        # stale-box case, where a derived box must NOT survive the move to
        # a receptor that has no site of its own.
        entry = (
            None
            if bool(step.get("plain", False))
            else next((e for e in RECEPTOR_LIBRARY if e.pdb_id.upper() == pdb_id), None)
        )
        window.add_macromolecule(
            MacromoleculeModel(
                display_name=f"{entry.target} ({entry.pdb_id})" if entry else pdb_id,
                structure_text=structure_text,
                source_format=source_format,
                metadata=entry_metadata(entry) if entry else {},
            )
        )

    def _expect_docking(self, panel, tag: str, expect: dict[str, Any]) -> None:
        """ASSERT the pose table, where the panel lives, and its groups.

        `{"expect": {"poses_at_least": 1, "home": "properties", "groups_expanded": false}}`.
        `poses` is exact; `poses_at_least` is a minimum. `home` is where the ONE panel is
        (`"tab"` or `"properties"`), read off the containers that hold the widget.
        """
        problems: list[str] = []

        def cells_of(target) -> list[list[str]]:
            table = target._table
            return [
                [
                    table.item(row, column).text()
                    for column in range(table.columnCount())
                    if table.item(row, column) is not None
                ]
                for row in range(table.rowCount())
            ]

        mine = cells_of(panel)
        if "poses" in expect and len(mine) != int(expect["poses"]):
            problems.append(f"{len(mine)} pose row(s), wanted {expect['poses']}")
        if "poses_at_least" in expect and len(mine) < int(expect["poses_at_least"]):
            problems.append(f"{len(mine)} pose row(s), wanted at least {expect['poses_at_least']}")
        if "home" in expect:
            problems.extend(self._home_problems("docking", panel, str(expect["home"])))
        if "groups_expanded" in expect:
            groups = (panel.box_section, panel.prep_section, panel.search_section)
            actual = [g.is_expanded() if g is not None else None for g in groups]
            if actual != [bool(expect["groups_expanded"])] * 3:
                problems.append(f"groups (box, prep, search) expanded {actual}, wanted all {expect['groups_expanded']}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT docking FAILED[%s] -- %s", tag, "; ".join(problems))
        else:
            logger.warning("OPENCHEM_DRIVE: EXPECT docking ok[%s]", tag)

    def _docking_target(self, step: dict[str, Any]):
        """The docking panel -- ONE widget, wherever it lives (its tab or Properties).

        `step` is accepted so every call site reads the same; there is nothing to choose.
        None when the window has no such panel, which the caller reports.
        """
        return getattr(self._window, "_docking_panel", None)

    def _do_dock_receptor(self, step: dict[str, Any]) -> None:
        """Point the Docking panel's receptor combo at one entry.

        `{"do": "dock_receptor", "index": 1}` -- negative indexes from the
        end, as `select` does for molecules.

        Adding a receptor does NOT select it: `molecule_combo.repopulate`
        restores the previous pick by uuid, deliberately. So driving the
        receptor-CHANGE path needs this as a separate step, and a script
        that only adds a second receptor is still looking at the first --
        which is what a run of this harness reported before this existed,
        and read at first as the box failing to reset.
        """
        panel = self._docking_target(step)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: no docking panel on this window")
            return
        combo = panel._receptor_combo
        index = int(step.get("index", 0))
        if index < 0:
            index += combo.count()
        if not 0 <= index < combo.count():
            logger.error("OPENCHEM_DRIVE: receptor index %s out of range", step.get("index"))
            return
        combo.setCurrentIndex(index)
        logger.warning("OPENCHEM_DRIVE: dock_receptor -> %r", combo.currentText())

    #: The tool settings a script may set for its own run, and no others.
    _TOOL_PATH_KEYS = {"psi4": "psi4/executable_path", "xtb": "xtb/executable_path"}

    def _do_tool_path(self, step: dict[str, Any]) -> None:
        """Point a tool at an executable for THIS run: `{"do": "tool_path", "tool": "psi4", "path": "D:/.../psi4.exe"}`.

        The setting is the application's real one (the registry), so the first value of each key is remembered and `quit` puts it BACK (or removes the key if it
        was unset), whatever else the script did: a diagnostic run must not leave a machine configured differently from how it found it. The Quantum Chemistry
        panel is asked to refresh its Engine box, as the External Tools dialog does when it closes.
        """
        tool = str(step.get("tool", ""))
        key = self._TOOL_PATH_KEYS.get(tool)
        path = step.get("path")
        if key is None or not path or not Path(str(path)).is_file():
            logger.error("OPENCHEM_DRIVE: tool_path -- unknown tool %r or no file at %r", tool, path)
            return
        settings = self._window._settings
        if not hasattr(self, "_tool_path_originals"):
            self._tool_path_originals: dict[str, Any] = {}
        if key not in self._tool_path_originals:
            self._tool_path_originals[key] = settings.get(key, None)
        settings.set(key, str(Path(str(path))))
        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is not None:
            panel._refresh_engines()
        logger.warning("OPENCHEM_DRIVE: tool_path -- %s set for this run (the original is put back at quit)", key)

    def _restore_tool_paths(self) -> None:
        originals = getattr(self, "_tool_path_originals", {})
        if not originals:
            return  # no script step touched a tool setting: nothing to put back, and a bare test window has no settings
        settings = self._window._settings
        for key, original in originals.items():
            if original is None:
                settings.remove(key)
            else:
                settings.set(key, original)
            logger.warning("OPENCHEM_DRIVE: %s put back", key)

    def _do_qc_run(self, step: dict[str, Any]) -> None:
        """Press the Quantum Chemistry panel's Run button, for real, and log the
        identity the SERVICE was handed.

        `{"do": "qc_run", "calc_type": "NMR (raw shielding)", "method": "HF-3c",
        "boltzmann": false, "conformer": 1, "after_ms": 120000}` -- `conformer` is the zero-based slot the panel's
        Conformer box is pointed at first, or `"automatic"` to put it back (the pick PERSISTS between runs, as it does for a
        person; omit the key to leave the box as it is).

        **WHAT THE SERVICE RECEIVED, read off its own job record** --
        `_active_jobs` or `_boltzmann_runs`, both set synchronously by the
        request -- rather than what the panel believes it sent, the distinction
        `screen_run` reads its prep dict for. It is also REMEMBERED, so a later
        `inspector_report` with `expect_spectrum` can assert that the spectrum
        it holds carries exactly this identity rather than trusting a banner:
        a generic "stale" line would read the same if the wrong conformer
        happened to be compared against the current one.

        The panel's own combos and checkbox are SET, then the button is
        clicked, for the reason `dock_run` sets its spin box. The panel's
        molecule combo is pointed at the Properties selection first; nothing
        else moves it, and without that the run computes whatever the combo
        last held.

        ORCA runs for real, so give the step an `after_ms` long enough for the
        job to finish before any report that expects its spectrum.
        """
        from openchem.ui.molecule_combo import select

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_run -- no Quantum Chemistry panel on this window")
            return
        molecule_uuid = self._window._property_panel._selected_molecule_uuid
        if not select(panel._molecule_combo, molecule_uuid):
            logger.error("OPENCHEM_DRIVE: qc_run -- the selected molecule is not in the panel's combo")
            return
        if step.get("engine") is not None:
            # The Engine box, as a person would use it. An engine that is not set up has no entry: an ERROR, never a run on another engine.
            engine_index = panel._engine_combo.findData(str(step["engine"]))
            if engine_index < 0:
                logger.error("OPENCHEM_DRIVE: qc_run -- engine %r is not in the Engine box (set up? %s)", step["engine"],
                             [panel._engine_combo.itemData(i) for i in range(panel._engine_combo.count())])
                return
            panel._engine_combo.setCurrentIndex(engine_index)
        calc_type = step.get("calc_type")
        if calc_type is not None:
            index = panel._calc_type_combo.findText(str(calc_type))
            if index < 0 or not panel._calc_type_combo.model().item(index).isEnabled():
                logger.error("OPENCHEM_DRIVE: qc_run -- calc_type %r matches no ENABLED item for this engine", calc_type)
                return
            panel._calc_type_combo.setCurrentIndex(index)
        if step.get("method") is not None:
            panel._method_combo.setCurrentText(str(step["method"]))
        panel._boltzmann_check.setChecked(bool(step.get("boltzmann", False)) and panel._boltzmann_check.isEnabled())
        if step.get("conformer") == "automatic":
            panel._conformer_combo.setCurrentIndex(0)
        elif step.get("conformer") is not None:
            # The Conformer box, as the viewer's button or the Tools entry would fill it. `conformer` is the
            # ZERO-BASED slot; a refusal (averaging is ticked, or the slot is not there) is an ERROR, never a
            # run on some other conformer.
            molecule = self._window._current_molecule()
            slot = int(step["conformer"])
            if molecule is None or not (0 <= slot < len(molecule.conformers)) or not panel.choose_conformer(
                molecule.uuid, molecule.conformers[slot].conformer_id
            ):
                logger.error("OPENCHEM_DRIVE: qc_run -- could not choose conformer slot %s; not run", slot)
                return
        if not panel._run_button.isEnabled():
            logger.error("OPENCHEM_DRIVE: qc_run -- the Run button is DISABLED; not clicked")
            return
        panel._run_button.click()

        service = panel._quantum_chemistry_service
        record = service._boltzmann_runs.get(molecule_uuid) or service._active_jobs.get(molecule_uuid)
        if record is None:
            logger.error(
                "OPENCHEM_DRIVE: qc_run -- no job was started; status=%r", panel._status_label.text()
            )
            return
        self._qc_submitted = (record.calculation_input, record.input_fingerprint)
        logger.warning(
            "OPENCHEM_DRIVE: qc_run submitted input=%s fingerprint=%s method=%r status=%r",
            record.calculation_input,
            record.input_fingerprint[:12],
            record.method_basis,
            panel._status_label.text(),
        )

    def _do_qc_setup(self, step: dict[str, Any]) -> None:
        """Set the Quantum Chemistry panel up and press NOTHING.

        `{"do": "qc_setup", "method": "HF STO-3G", "calc_type": "Geometry Optimization"}`

        For a run that something ELSE starts: the Generate Conformers window's "also ORCA-optimize the lowest-energy
        conformer" presses the panel's Run itself, with whatever the panel shows at that moment, so a script has to put
        a fast method there first and then not press anything. The panel's molecule combo is pointed at the Properties
        selection, as `qc_run` does, because the panel describes (and runs) whatever that combo holds.
        """
        from openchem.ui.molecule_combo import select

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_setup -- no Quantum Chemistry panel on this window")
            return
        if not select(panel._molecule_combo, self._window._property_panel._selected_molecule_uuid):
            logger.error("OPENCHEM_DRIVE: qc_setup -- the selected molecule is not in the panel's combo")
            return
        if step.get("calc_type") is not None:
            index = panel._calc_type_combo.findText(str(step["calc_type"]))
            if index < 0:
                logger.error("OPENCHEM_DRIVE: qc_setup -- calc_type %r matches no item", step["calc_type"])
                return
            panel._calc_type_combo.setCurrentIndex(index)
        if step.get("method") is not None:
            panel._method_combo.setCurrentText(str(step["method"]))
        logger.warning(
            "OPENCHEM_DRIVE: qc_setup method=%r calc_type=%r (nothing pressed)",
            panel._method_combo.currentText(), panel._calc_type_combo.currentText(),
        )

    def _do_tautomer_run(self, step: dict[str, Any]) -> None:
        """Press the Quantum Chemistry panel's "Tautomers..." button, for real.

        `{"do": "tautomer_run", "method": "HF STO-3G", "after_ms": 120000}`

        The BUTTON, not `request_tautomer_distribution`: the panel captures the
        submitting molecule's `DRAWING` fingerprint and hands it on, so driving
        the control is what checks that wiring. What the SERVICE was handed is
        read off its own run record (`_tautomer_runs`, set synchronously by the
        request) and REMEMBERED, so `tautomer_report` can assert the stored
        result carries exactly that identity. Real ORCA: give the step an
        `after_ms` long enough for every candidate to finish.
        """
        from openchem.ui.molecule_combo import select

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: tautomer_run -- no Quantum Chemistry panel on this window")
            return
        molecule_uuid = self._window._property_panel._selected_molecule_uuid
        if not select(panel._molecule_combo, molecule_uuid):
            logger.error("OPENCHEM_DRIVE: tautomer_run -- the selected molecule is not in the panel's combo")
            return
        if step.get("method") is not None:
            panel._method_combo.setCurrentText(str(step["method"]))
        if not panel._tautomer_distribution_button.isEnabled():
            logger.error("OPENCHEM_DRIVE: tautomer_run -- the Tautomers button is DISABLED; not clicked")
            return
        panel._tautomer_distribution_button.click()
        run = panel._quantum_chemistry_service._tautomer_runs.get(molecule_uuid)
        if run is None:
            logger.error(
                "OPENCHEM_DRIVE: tautomer_run -- no run was started; status=%r", panel._status_label.text()
            )
            return
        self._tautomer_submitted = (molecule_uuid, run.calculation_input, run.input_fingerprint, run.run_id)
        logger.warning(
            "OPENCHEM_DRIVE: tautomer_run submitted candidates=%d input=%s fingerprint=%s run_id=%s status=%r",
            run.total, run.calculation_input, run.input_fingerprint[:12], run.run_id, panel._status_label.text(),
        )

    def _do_tautomer_report(self, step: dict[str, Any]) -> None:
        """`{"do": "tautomer_report", "tag": "after", "expect": {...}}` -- where the
        ORCA Tautomer Distribution result is REACHABLE from, read off the widgets.

        `expect` keys (each optional, each asserted):

            "in_results"        the Results reader's "Showing:" list has an entry
                                naming it (the Results-panel route)
            "runs_label"        the Runs combo's current entry starts with this
            "view_enabled"      the "View Tautomer Distribution..." button state
            "no_dialog_open"    NO tautomer dialog is showing -- reselecting a run
                                must never pop one
            "fingerprint_is_submitted"  the stored result's identity carries the
                                fingerprint the service was HANDED at submission

        `"stereo_table": true` also logs one row per ORCA JOB (tautomer, stereo index,
        status, state, energy, lowest-calculated flag) from the stored result.

        `"close_dialog": true` first closes the dialog the live finish opened (what
        Alex did), and `"view": true` presses the real "View Tautomer Distribution..."
        button and asserts a dialog opened. `"shot"` / `"reader_shot"` save the
        dialog / the Results reader to a PNG.

        **READ OFF THE WIDGETS, NOT THE SERVICE.** A result a service recorded and a
        panel could not show would log alike from the service's side -- which is the
        bug this exists to catch.
        """
        window = self._window
        panel = getattr(window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: tautomer_report -- no Quantum Chemistry panel")
            return
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        if step.get("close_dialog") and panel._tautomer_distribution_dialog is not None:
            panel._tautomer_distribution_dialog.close()
            panel._tautomer_distribution_dialog = None

        reader = window._property_panel._attached_reader
        entries = []
        if reader is not None:
            box = reader._focus_box
            entries = [box.itemText(i) for i in range(box.count())]
        tautomer_entries = [e for e in entries if "automer" in e]

        runs = [panel._runs_combo.itemText(i) for i in range(panel._runs_combo.count())]
        runs_current = panel._runs_combo.currentText()
        view_enabled = panel._view_tautomer_distribution_button.isEnabled()
        dialog = panel._tautomer_distribution_dialog
        dialog_open = bool(dialog is not None and dialog.isVisible())

        opened = None
        if step.get("view"):
            panel._view_tautomer_distribution_button.click()
            dialog = panel._tautomer_distribution_dialog
            opened = bool(dialog is not None and dialog.isVisible())
            dialog_open = opened

        store = window._services.result_store_service.store
        stored_fingerprints: list[str] = []
        stored_result = None
        submitted = getattr(self, "_tautomer_submitted", None)
        if submitted is not None:
            molecule_uuid, _calculation_input, fingerprint, _run_id = submitted
            record = store._molecules.get(molecule_uuid)
            for key in (record.results if record is not None else {}):
                if key[0] == "orca.tautomer_distribution":
                    stored_fingerprints.append(key[2])
                    stored_result = getattr(record.results[key], "result", None)
        stereo_rows: list[dict[str, Any]] = []
        if step.get("stereo_table") and submitted is not None:
            # The exact per-JOB table behind the reader's summary: tautomer,
            # stereo identity, status, energy and whether it is the lowest
            # calculated for its tautomer. What a stereo-enumeration run is
            # diagnosed from, since the reader's rows only summarise it.
            for entry in getattr(stored_result, "entries", []):
                meta = entry.metadata
                stereo_rows.append({
                    "tautomer": meta.get("tautomer_fingerprint", "")[:8],
                    "stereo_index": meta.get("stereo_index"),
                    "calculated": meta.get("stereo_isomers_calculated"),
                    "fingerprint": meta.get("fingerprint", "")[:8],
                    "status": meta.get("status"),
                    "state": meta.get("tautomer_state"),
                    "lowest_calculated": meta.get("is_lowest_calculated_for_tautomer"),
                    "dE_kcal": None if entry.energy is None else round(entry.energy, 3),
                    "label": entry.label,
                })

        # THE RESULTS READER'S OWN VIEW of the result: what its rows say, and
        # whether it offers a way to open the whole thing. Focused on the
        # distribution entry first -- the reader shows whichever entry is
        # current, and a count-only summary is invisible from the list alone.
        reader_view: dict[str, Any] = {}
        if reader is not None:
            from PySide6.QtWidgets import QApplication, QLabel

            for index in range(reader._focus_box.count()):
                if "istribution" in reader._focus_box.itemText(index):
                    reader._focus_box.setCurrentIndex(index)
                    break
            reader_view["rows"] = [
                label.text() for label in reader._view._container.findChildren(QLabel) if label.text()
            ]
            reader_view["open_button"] = {
                "visible": reader._open_button.isVisibleTo(reader),
                "text": reader._open_button.text(),
            }
            if step.get("open_result") and reader._open_button.isVisibleTo(reader):
                before = {id(w) for w in QApplication.topLevelWidgets() if w.isVisible()}
                reader._open_button.click()
                reader_view["opened_windows"] = [
                    w.windowTitle() for w in QApplication.topLevelWidgets()
                    if w.isVisible() and id(w) not in before
                ]
        report = {
            "reader": reader_view,
            "results_entries": tautomer_entries,
            "runs": runs,
            "runs_current": runs_current,
            "view_enabled": view_enabled,
            "dialog_open": dialog_open,
            "view_opened": opened,
            "stored_fingerprints": [f[:12] for f in stored_fingerprints],
            "results_label": panel._results_label.text()[:200],
        }
        if stereo_rows:
            report["stereo_table"] = stereo_rows
        logger.warning("OPENCHEM_DRIVE: tautomer_report[%s] %s", tag, json.dumps(report))

        expect = step.get("expect") or {}
        if "in_results" in expect and bool(tautomer_entries) != bool(expect["in_results"]):
            problems.append(f"Results reader tautomer entries {tautomer_entries}, wanted in_results={expect['in_results']}")
        if "runs_label" in expect and not runs_current.startswith(str(expect["runs_label"])):
            problems.append(f"Runs combo shows {runs_current!r}, wanted a label starting {expect['runs_label']!r}")
        if "view_enabled" in expect and view_enabled != bool(expect["view_enabled"]):
            problems.append(f"View button enabled={view_enabled}, wanted {expect['view_enabled']}")
        for needle in expect.get("reader_rows_contain") or []:
            if not any(needle in row for row in reader_view.get("rows", [])):
                problems.append(f"no Results reader row contains {needle!r} (rows: {reader_view.get('rows')})")
        if expect.get("reader_open_button") and not reader_view.get("open_button", {}).get("visible"):
            problems.append("the Results reader offers no button to open the whole result")
        if "reader_open_label" in expect and expect["reader_open_label"] not in reader_view.get(
            "open_button", {}
        ).get("text", ""):
            problems.append(
                f"the Results reader's open button says {reader_view.get('open_button', {}).get('text')!r}, "
                f"wanted it to contain {expect['reader_open_label']!r}"
            )
        for row in reader_view.get("rows", []):
            if "kcal/mol kcal/mol" in row:
                problems.append(f"a Results reader row repeats its unit: {row!r}")
        if expect.get("no_dialog_open") and dialog_open:
            problems.append("a tautomer dialog is open, but reselection must never pop one")
        if step.get("view") and not opened:
            problems.append("pressing View Tautomer Distribution... opened no dialog")
        if expect.get("fingerprint_is_submitted"):
            if submitted is None:
                problems.append("no tautomer_run step preceded this one")
            elif submitted[2] not in stored_fingerprints:
                problems.append(
                    f"stored fingerprints {[f[:12] for f in stored_fingerprints]} lack the submitted {submitted[2][:12]}"
                )

        if step.get("shot") and dialog is not None:
            dialog.grab().save(str(step["shot"]))
            logger.warning("OPENCHEM_DRIVE: wrote %s", step["shot"])
        if step.get("reader_shot") and reader is not None:
            for index in range(reader._focus_box.count()):
                if "istribution" in reader._focus_box.itemText(index):
                    reader._focus_box.setCurrentIndex(index)
            reader.grab().save(str(step["reader_shot"]))
            logger.warning("OPENCHEM_DRIVE: wrote %s", step["reader_shot"])

        if self._record_assertion("tautomer_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT tautomer ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT tautomer FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_proton_affinity_run(self, step: dict[str, Any]) -> None:
        """Press the Quantum Chemistry panel's "Proton affinity..." button, for real.

        `{"do": "proton_affinity_run", "expect_refusal": "Cl"}` -- the BUTTON, not `request_proton_affinity`, so the panel's own scope check,
        its cost question (answered by `OPENCHEM_DRIVE_MODAL=yes`) and the identity it captures are what is driven. What the service was handed is read off its run
        record (`_proton_runs`, set synchronously by the request) and REMEMBERED for `proton_affinity_report`. A refusal is asserted with `expect_refusal`: the
        status line must hold that text and NO run may have started. Follow a real run with `qc_wait`.
        """
        from openchem.ui.molecule_combo import select

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: proton_affinity_run -- no Quantum Chemistry panel on this window")
            return
        molecule_uuid = self._window._property_panel._selected_molecule_uuid
        if not select(panel._molecule_combo, molecule_uuid):
            logger.error("OPENCHEM_DRIVE: proton_affinity_run -- the selected molecule is not in the panel's combo")
            return
        if not panel._proton_affinity_button.isEnabled():
            logger.error("OPENCHEM_DRIVE: proton_affinity_run -- the Proton affinity button is DISABLED; not clicked")
            return
        panel._proton_affinity_button.click()
        run = panel._quantum_chemistry_service._proton_runs.get(molecule_uuid)
        refusal = step.get("expect_refusal")
        if refusal is not None:
            problems = []
            if run is not None:
                problems.append("a run started, but the structure should have been refused")
            if str(refusal) not in panel._status_label.text():
                problems.append(f"status {panel._status_label.text()!r} lacks {refusal!r}")
            if self._record_assertion("proton_affinity_run", str(refusal), not problems, "; ".join(problems) or "refused as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT proton affinity refusal ok[%s] status=%r", refusal, panel._status_label.text())
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT proton affinity refusal FAILED[%s] -- %s", refusal, "; ".join(problems))
            return
        if run is None:
            logger.error("OPENCHEM_DRIVE: proton_affinity_run -- no run was started; status=%r", panel._status_label.text())
            return
        self._proton_submitted = (molecule_uuid, run.calculation_input, run.input_fingerprint, run.run_id)
        logger.warning(
            "OPENCHEM_DRIVE: proton_affinity_run submitted structures=%d input=%s fingerprint=%s run_id=%s status=%r",
            run.sequence.total, run.calculation_input, run.input_fingerprint[:12], run.run_id, panel._status_label.text(),
        )

    def _do_proton_affinity_report(self, step: dict[str, Any]) -> None:
        """`{"do": "proton_affinity_report", "tag": "ammonia", "expect": {...}}` -- what the application HOLDS after a proton-affinity run, read off the stored result,
        the stored run and the panel's own text.

        `expect` keys (each optional, each asserted): `pa_kj` / `gb_kj` (`[low, high]` the stored value must lie in; `null` means the output has NO value),
        `site_element`, `run_status` (the newest stored run's status value), `run_calc_type`, `results_contains` (text the panel's results line holds),
        `fingerprint_is_submitted` (the stored outputs' identity carries the fingerprint the service was handed) and `stored_outputs` (how many of the two outputs are in the store).

        **READ OFF THE STORE, NOT THE EVENT**: a result the service published and nothing kept reads as "computed" at one end and as nothing at the other.
        """
        window = self._window
        panel = getattr(window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: proton_affinity_report -- no Quantum Chemistry panel")
            return
        tag = str(step.get("tag", ""))
        submitted = getattr(self, "_proton_submitted", None)
        problems: list[str] = []
        stored: dict[str, Any] = {}
        fingerprints: list[str] = []
        if submitted is not None:
            record = window._services.result_store_service.store._molecules.get(submitted[0])
            for key in (record.results if record is not None else {}):
                result = getattr(record.results[key], "result", None)
                if getattr(result, "descriptor_id", "") in ("orca.proton_affinity", "orca.gas_basicity"):
                    stored[result.descriptor_id] = result
                    fingerprints.append(key[2])
        molecule = panel._current_molecule()
        runs = panel._result_store_service.qc_runs.runs_for(molecule.uuid) if molecule is not None and panel._result_store_service is not None else []
        newest = runs[0] if runs else None
        pa, gb = stored.get("orca.proton_affinity"), stored.get("orca.gas_basicity")
        sites = (pa.provenance.parameters.get("sites") if pa is not None and pa.provenance is not None else None) or []
        report = {
            "pa_kj": None if pa is None else pa.value, "gb_kj": None if gb is None else gb.value,
            "pa_error": None if pa is None else (pa.error or "")[:160],
            "site_element": (pa.provenance.parameters.get("site_element") if pa is not None and pa.provenance else None),
            "sites": [(row["atom"], row["element"], round(row["pa_kj"], 1), round(row["gb_kj"], 1)) for row in sites],
            "run": None if newest is None else {"calc_type": newest.calc_type, "status": newest.status.value, "warnings": list(newest.warnings)[:2]},
            "stored_outputs": len(stored), "results_label": panel._results_label.text()[:400], "status": panel._status_label.text(),
        }
        logger.warning("OPENCHEM_DRIVE: proton_affinity_report[%s] %s", tag, json.dumps(report))

        expect = step.get("expect") or {}
        for key, found in (("pa_kj", None if pa is None else pa.value), ("gb_kj", None if gb is None else gb.value)):
            if key not in expect:
                continue
            want = expect[key]
            if want is None:
                if found is not None:
                    problems.append(f"{key} is {found}, wanted no value")
            elif found is None or not (float(want[0]) <= found <= float(want[1])):
                problems.append(f"{key} is {found}, wanted within {want}")
        if "site_element" in expect and report["site_element"] != expect["site_element"]:
            problems.append(f"site element {report['site_element']!r}, wanted {expect['site_element']!r}")
        if "run_status" in expect and (newest is None or newest.status.value != expect["run_status"]):
            problems.append(f"newest run status {None if newest is None else newest.status.value!r}, wanted {expect['run_status']!r}")
        if "run_calc_type" in expect and (newest is None or newest.calc_type != expect["run_calc_type"]):
            problems.append(f"newest run calc type {None if newest is None else newest.calc_type!r}, wanted {expect['run_calc_type']!r}")
        for needle in expect.get("results_contains") or []:
            if needle not in panel._results_label.text():
                problems.append(f"the panel's results line lacks {needle!r}")
        if "stored_outputs" in expect and len(stored) != int(expect["stored_outputs"]):
            problems.append(f"{len(stored)} proton-affinity outputs stored, wanted {expect['stored_outputs']}")
        if expect.get("fingerprint_is_submitted"):
            if submitted is None:
                problems.append("no proton_affinity_run step preceded this one")
            elif submitted[2] not in fingerprints:
                problems.append(f"stored fingerprints {[f[:12] for f in fingerprints]} lack the submitted {submitted[2][:12]}")
        if self._record_assertion("proton_affinity_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT proton affinity ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT proton affinity FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_bond_dissociation_run(self, step: dict[str, Any]) -> None:
        """Press the Quantum Chemistry panel's "Bond dissociation..." button, for real, and answer the bond-choice dialog it opens through that dialog's own controls.

        `{"do": "bond_dissociation_run", "bonds": [1], "after_ms": 1000}` -- the BUTTON, not `request_bond_dissociation`, so the panel's own scope check, the dialog, the cost question
        (answered by `OPENCHEM_DRIVE_MODAL=yes`) and the identity it captures are what is driven. `bonds` is which of the dialog's boxes stay TICKED (zero-based, in the order shown; omit for the default),
        `"cancel": true` presses Cancel instead of Run. The dialog is modal and `click()` does not return until it closes, so a timer set BEFORE the press finds it and ticks and presses its real buttons.
        What the service was handed is read off its run record (`_bond_runs`, set synchronously by the request) and REMEMBERED for `bond_dissociation_report`. A refusal is asserted with
        `expect_refusal`: the status line must hold that text, no dialog may have opened and NO run may have started. Follow a real run with `qc_wait`.
        """
        from openchem.ui.molecule_combo import select

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: bond_dissociation_run -- no Quantum Chemistry panel on this window")
            return
        molecule_uuid = self._window._property_panel._selected_molecule_uuid
        if not select(panel._molecule_combo, molecule_uuid):
            logger.error("OPENCHEM_DRIVE: bond_dissociation_run -- the selected molecule is not in the panel's combo")
            return
        if not panel._bond_dissociation_button.isEnabled():
            logger.error("OPENCHEM_DRIVE: bond_dissociation_run -- the Bond dissociation button is DISABLED; not clicked")
            return
        refusal = step.get("expect_refusal")
        self._bond_dialog_seen = []
        if refusal is None:
            self._bond_step = step
            QTimer.singleShot(int(step.get("answer_after_ms", 500)), self._window, self._answer_bond_dialog)
        panel._bond_dissociation_button.click()
        run = panel._quantum_chemistry_service._bond_runs.get(molecule_uuid)
        if refusal is not None:
            problems = []
            if run is not None:
                problems.append("a run started, but the structure should have been refused")
            if str(refusal) not in panel._status_label.text():
                problems.append(f"status {panel._status_label.text()!r} lacks {refusal!r}")
            if self._record_assertion("bond_dissociation_run", str(refusal), not problems, "; ".join(problems) or "refused as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT bond dissociation refusal ok[%s] status=%r", refusal, panel._status_label.text())
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT bond dissociation refusal FAILED[%s] -- %s", refusal, "; ".join(problems))
            return
        if step.get("cancel"):
            ok = run is None and bool(self._bond_dialog_seen)
            if self._record_assertion("bond_dissociation_run", "cancel", ok, "cancelled in the dialog, nothing queued" if ok else f"dialog seen={bool(self._bond_dialog_seen)} run={run is not None}"):
                logger.warning("OPENCHEM_DRIVE: EXPECT bond dissociation dialog cancel ok")
            return
        if run is None:
            logger.error("OPENCHEM_DRIVE: bond_dissociation_run -- no run was started; dialog seen=%s status=%r", bool(self._bond_dialog_seen), panel._status_label.text())
            return
        self._bond_submitted = (molecule_uuid, run.calculation_input, run.input_fingerprint, run.run_id)
        logger.warning(
            "OPENCHEM_DRIVE: bond_dissociation_run submitted structures=%d bonds=%s input=%s fingerprint=%s run_id=%s status=%r",
            run.sequence.total, run.sequence.atoms, run.calculation_input, run.input_fingerprint[:12], run.run_id, panel._status_label.text(),
        )

    def _answer_bond_dialog(self) -> None:
        """The person's side of the bond-choice dialog: tick what the step says and press Run (or Cancel), on the real widgets of the modal dialog that is open."""
        from PySide6.QtWidgets import QApplication, QPushButton

        from openchem.ui.panels.quantum_chemistry_panel import _BondChoiceDialog

        dialog = QApplication.activeModalWidget()
        if not isinstance(dialog, _BondChoiceDialog):
            logger.error("OPENCHEM_DRIVE: bond_dissociation_run -- the bond-choice dialog is not open (active modal: %r)", dialog)
            return
        step = getattr(self, "_bond_step", {}) or {}
        self._bond_dialog_seen.append([box.text() for box in dialog._boxes])
        ticks = step.get("bonds")
        if ticks is not None:
            for number, box in enumerate(dialog._boxes):
                box.setChecked(number in ticks)
        logger.warning("OPENCHEM_DRIVE: bond dialog bonds=%s ticked=%s run_enabled=%s", [box.text()[:60] for box in dialog._boxes], dialog.chosen_atoms(), dialog._run.isEnabled())
        if step.get("cancel"):
            dialog.findChild(QPushButton, "bondChoiceCancel").click()
        else:
            dialog._run.click()

    def _do_bond_dissociation_report(self, step: dict[str, Any]) -> None:
        """`{"do": "bond_dissociation_report", "tag": "methanol", "expect": {...}}` -- what the application HOLDS after a bond-dissociation run, read off the stored result,
        the stored run and the panel's own text.

        `expect` keys (each optional, each asserted): `dh_kj` (`[low, high]` the stored headline must lie in; `null` means the output has NO value), `bonds` (`{"<label starts with>": [low, high] | null}`:
        each bond's own kJ/mol, `null` for a bond with no value), `reason_contains` (text that a bond's reason holds), `run_status` (the newest stored run's status value), `run_calc_type`, `results_contains`
        (text the panel's results line holds), `fingerprint_is_submitted` (the stored output's identity carries the fingerprint the service was handed) and `stored_outputs`.

        **READ OFF THE STORE, NOT THE EVENT**: a result the service published and nothing kept reads as "computed" at one end and as nothing at the other.
        """
        window = self._window
        panel = getattr(window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: bond_dissociation_report -- no Quantum Chemistry panel")
            return
        tag = str(step.get("tag", ""))
        submitted = getattr(self, "_bond_submitted", None)
        problems: list[str] = []
        stored: dict[str, Any] = {}
        fingerprints: list[str] = []
        if submitted is not None:
            record = window._services.result_store_service.store._molecules.get(submitted[0])
            for key in (record.results if record is not None else {}):
                result = getattr(record.results[key], "result", None)
                if getattr(result, "descriptor_id", "") == "orca.bond_dissociation_enthalpy":
                    stored[result.descriptor_id] = result
                    fingerprints.append(key[2])
        molecule = panel._current_molecule()
        runs = panel._result_store_service.qc_runs.runs_for(molecule.uuid) if molecule is not None and panel._result_store_service is not None else []
        newest = runs[0] if runs else None
        output = stored.get("orca.bond_dissociation_enthalpy")
        bonds = (output.provenance.parameters.get("bonds") if output is not None and output.provenance is not None else None) or []
        report = {
            "dh_kj": None if output is None else output.value, "error": None if output is None else (output.error or "")[:200],
            "bonds": [(row["label"][:40], None if row["dh_kj"] is None else round(row["dh_kj"], 1), None if row["dh_kcal"] is None else round(row["dh_kcal"], 2), row.get("s2"), (row.get("reason") or "")[:120]) for row in bonds],
            "run": None if newest is None else {"calc_type": newest.calc_type, "status": newest.status.value, "warnings": list(newest.warnings)[:2]},
            "stored_outputs": len(stored), "results_label": panel._results_label.text()[:600], "status": panel._status_label.text(),
        }
        logger.warning("OPENCHEM_DRIVE: bond_dissociation_report[%s] %s", tag, json.dumps(report))

        expect = step.get("expect") or {}
        if "dh_kj" in expect:
            want, found = expect["dh_kj"], None if output is None else output.value
            if want is None:
                if found is not None:
                    problems.append(f"dh_kj is {found}, wanted no value")
            elif found is None or not (float(want[0]) <= found <= float(want[1])):
                problems.append(f"dh_kj is {found}, wanted within {want}")
        for prefix, want in (expect.get("bonds") or {}).items():
            row = next((r for r in bonds if r["label"].startswith(prefix)), None)
            if row is None:
                problems.append(f"no bond whose label starts {prefix!r}")
            elif want is None:
                if row["dh_kj"] is not None:
                    problems.append(f"bond {prefix!r} is {row['dh_kj']}, wanted no value")
            elif row["dh_kj"] is None or not (float(want[0]) <= row["dh_kj"] <= float(want[1])):
                problems.append(f"bond {prefix!r} is {row['dh_kj']}, wanted within {want}")
        for needle in expect.get("reason_contains") or []:
            if not any(needle in (row.get("reason") or "") for row in bonds):
                problems.append(f"no bond's reason holds {needle!r}")
        if "run_status" in expect and (newest is None or newest.status.value != expect["run_status"]):
            problems.append(f"newest run status {None if newest is None else newest.status.value!r}, wanted {expect['run_status']!r}")
        if "run_calc_type" in expect and (newest is None or newest.calc_type != expect["run_calc_type"]):
            problems.append(f"newest run calc type {None if newest is None else newest.calc_type!r}, wanted {expect['run_calc_type']!r}")
        for needle in expect.get("results_contains") or []:
            if needle not in panel._results_label.text():
                problems.append(f"the panel's results line lacks {needle!r}")
        if "stored_outputs" in expect and len(stored) != int(expect["stored_outputs"]):
            problems.append(f"{len(stored)} bond-dissociation outputs stored, wanted {expect['stored_outputs']}")
        if expect.get("fingerprint_is_submitted"):
            if submitted is None:
                problems.append("no bond_dissociation_run step preceded this one")
            elif submitted[2] not in fingerprints:
                problems.append(f"stored fingerprints {[f[:12] for f in fingerprints]} lack the submitted {submitted[2][:12]}")
        if self._record_assertion("bond_dissociation_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT bond dissociation ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT bond dissociation FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_tautomer_nmr_run(self, step: dict[str, Any]) -> None:
        """Press the Quantum Chemistry panel's "Tautomer NMR..." button, for real.

        `{"do": "tautomer_nmr_run", "method": "HF STO-3G", "conformers": false, "after_ms": 300000}`

        The panel is first pointed at the newest tautomer-DISTRIBUTION run through its own Runs
        combo (the button acts on the SELECTED run, so skipping this would run whatever was
        showing). The cost question the button asks is answered by `OPENCHEM_DRIVE_MODAL=yes`,
        and is in the log either way. What the SERVICE was handed is read off its own run
        record and remembered for `tautomer_nmr_report`.
        """
        from openchem.ui.molecule_combo import select

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: tautomer_nmr_run -- no Quantum Chemistry panel on this window")
            return
        molecule_uuid = self._window._property_panel._selected_molecule_uuid
        if not select(panel._molecule_combo, molecule_uuid):
            logger.error("OPENCHEM_DRIVE: tautomer_nmr_run -- the selected molecule is not in the panel's combo")
            return
        combo = panel._runs_combo
        for index in range(combo.count()):
            if combo.itemText(index).startswith("Tautomer Distribution"):
                combo.setCurrentIndex(index)
                break
        if step.get("method") is not None:
            panel._method_combo.setCurrentText(str(step["method"]))
        panel._tautomer_nmr_conformers_check.setChecked(bool(step.get("conformers", False)))
        if not panel._tautomer_nmr_button.isEnabled():
            from openchem.chem.tautomer_nmr import targets_from_distribution

            active = panel._active_run
            distribution = active.results.get("tautomer_distribution") if active is not None else None
            problems = targets_from_distribution(distribution)[1] if distribution is not None else ["no distribution"]
            logger.error(
                "OPENCHEM_DRIVE: tautomer_nmr_run -- the Tautomer NMR button is DISABLED; not clicked "
                "(active=%s pending=%s run_button=%s problems=%s entries=%s)",
                getattr(active, "calc_type", None), panel._pending_molecule_uuid,
                panel._run_button.isEnabled(), problems,
                [
                    {k: (bool(v) if k == "optimized_molblock" else v) for k, v in e.metadata.items()
                     if k in ("optimized_molblock", "absolute_energy_hartree", "status", "fingerprint")}
                    for e in (distribution.entries if distribution is not None else [])
                ],
            )
            return
        panel._tautomer_nmr_button.click()
        run = panel._quantum_chemistry_service._tautomer_nmr_runs.get(molecule_uuid)
        if run is None:
            logger.error(
                "OPENCHEM_DRIVE: tautomer_nmr_run -- no run was started; status=%r", panel._status_label.text()
            )
            return
        logger.warning(
            "OPENCHEM_DRIVE: tautomer_nmr_run submitted tautomers=%d parent=%s method=%r status=%r",
            len(run.targets), run.parent_run_id, run.method_basis, panel._status_label.text(),
        )

    def _do_tautomer_nmr_report(self, step: dict[str, Any]) -> None:
        """`{"do": "tautomer_nmr_report", "tag": "after", "expect": {...}}` -- what the tautomer NMR
        result put ON SCREEN, read off the widgets and the stored run, never off the service.

        `expect` keys (each optional, each asserted):

            "runs_label"        the Runs combo's current entry starts with this
            "view_enabled"      the "View Tautomer NMR..." button state
            "complete"          the stored result's `.complete`
            "tautomers"         how many tautomer traces are drawn (separate peaks)
            "average"           whether a fast-exchange average trace is drawn
            "window"            True: the peaks opened in their own window (no own spectrum);
                                False: they were drawn over the molecule's own NMR view

        `"shot"` saves whatever shows the peaks (the window, else the panel) to a PNG.
        """
        from PySide6.QtWidgets import QApplication

        from openchem.ui.widgets.nmr_spectrum_widget import NmrSpectrumWidget

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: tautomer_nmr_report -- no Quantum Chemistry panel")
            return
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        window = getattr(panel, "_tautomer_nmr_window", None)
        window_open = bool(window is not None and window.isVisible())
        spectrum = window.findChild(NmrSpectrumWidget) if window_open else None
        overlay = None
        if spectrum is None and panel._nmr_view is not None:
            spectrum = panel._nmr_view._spectrum_widget
            overlay = panel._nmr_view.current_tautomer_overlay()
        traces = spectrum.tautomer_traces() if spectrum is not None else []
        drawn = spectrum.drawn_tautomer_traces() if spectrum is not None else []
        run = panel._active_run
        runs = [panel._runs_combo.itemText(i) for i in range(panel._runs_combo.count())]
        stored = None
        molecule = panel._current_molecule()
        if molecule is not None and panel._result_store_service is not None:
            for candidate in panel._result_store_service.qc_runs.runs_for(molecule.uuid):
                if candidate.results.get("tautomer_nmr") is not None:
                    stored = candidate.results["tautomer_nmr"]
        report = {
            "runs": runs,
            "runs_current": panel._runs_combo.currentText(),
            "view_enabled": panel._view_tautomer_nmr_button.isEnabled(),
            "window_open": window_open,
            "separate_traces": [t.label for t in traces if not t.is_average],
            "average_trace": any(t.is_average for t in traces),
            "drawn": len(drawn),
            "complete": None if stored is None else stored.complete,
            "entries": [] if stored is None else [
                {"label": e.label, "ok": getattr(e, "failure", "") == "",
                 "shifts": {
                     f"{(e.spectrum.elements or {}).get(a, '?')}{a}": round(float(v), 2)
                     for a, v in sorted((e.spectrum.values or {}).items())
                 } if getattr(e, "spectrum", None) is not None else None}
                for e in stored.entries
            ],
            "overlay_note": None if overlay is None else overlay.average_note,
            "results_label": panel._results_label.text()[:240],
            "status": panel._status_label.text()[:200],
        }
        logger.warning("OPENCHEM_DRIVE: tautomer_nmr_report[%s] %s", tag, json.dumps(report, default=str))

        expect = step.get("expect") or {}
        if "runs_label" in expect and not report["runs_current"].startswith(str(expect["runs_label"])):
            problems.append(f"Runs combo shows {report['runs_current']!r}, wanted {expect['runs_label']!r}")
        if "view_enabled" in expect and report["view_enabled"] != bool(expect["view_enabled"]):
            problems.append(f"View button enabled={report['view_enabled']}, wanted {expect['view_enabled']}")
        if "complete" in expect and report["complete"] != bool(expect["complete"]):
            problems.append(f"stored result complete={report['complete']}, wanted {expect['complete']}")
        if "tautomers" in expect and len(report["separate_traces"]) != int(expect["tautomers"]):
            problems.append(f"{len(report['separate_traces'])} tautomer traces, wanted {expect['tautomers']}")
        if "average" in expect and report["average_trace"] != bool(expect["average"]):
            problems.append(f"average trace present={report['average_trace']}, wanted {expect['average']}")
        if "window" in expect and window_open != bool(expect["window"]):
            problems.append(f"own window open={window_open}, wanted {expect['window']}")
        if expect.get("drawn") and not report["drawn"]:
            problems.append("no tautomer trace is DRAWN, though the controls list some")

        if step.get("shot"):
            target = window if window_open else panel
            target.grab().save(str(step["shot"]))
            logger.warning("OPENCHEM_DRIVE: wrote %s", step["shot"])
        if window_open and step.get("close_window"):
            window.close()
            QApplication.processEvents()

        if self._record_assertion("tautomer_nmr_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT tautomer nmr ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT tautomer nmr FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_dock_run(self, step: dict[str, Any]) -> None:
        """Press the Docking panel's Dock button, for real.

        `{"do": "dock_run", "after_ms": 300000, "replicates": 3}`

        `replicates` SETS THE SPIN BOX and then presses Dock, rather than
        passing a count to the handler. The panel reads the control through
        `displayed_replicates()`, so driving the control is what checks that
        wiring -- handing the number to `request_docking` directly would prove
        the service loops and say nothing about whether the box reaches it.
        Omit it and the panel's own default (1) runs, which is what almost
        every user gets.

        THE BUTTON, NOT `_on_dock_clicked` -- the same reason `jobs_cancel`
        presses a real row's button. The handler reads the panel's current
        selection and enabled state, so calling it directly proves the
        handler works and says nothing about whether the control is wired,
        which is the half a screenshot is being taken to check.

        Docking is ASYNCHRONOUS and runs a real Vina. Give the step an
        `after_ms` long enough for the result to come back, or the next step
        photographs a viewer that has not been handed a pose yet -- which
        looks exactly like the pose failing to draw.

        A DISABLED BUTTON IS LOGGED RATHER THAN CLICKED. Qt silently ignores
        a click on a disabled control, so without this the run would report
        a healthy `dock_run` step and simply never dock -- the wrong-panel-id
        trap in another costume.
        """
        panel = self._docking_target(step)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: no docking panel on this window")
            return
        replicates = step.get("replicates")
        if replicates is not None:
            panel._replicates_spin.setValue(int(replicates))
            logger.warning(
                "OPENCHEM_DRIVE: dock_run -- replicates set to %d (panel reads %d)",
                int(replicates),
                panel.displayed_replicates(),
            )
        # SETS THE COMBO, for the same reason `replicates` sets the spin box:
        # the panel reads it through `displayed_search_options()`, so driving
        # the control is what checks that wiring. Handing "vinardo" to the
        # provider directly would prove the rescorer runs and say nothing
        # about whether the combo reaches it.
        rescore = step.get("rescore")
        if rescore is not None:
            index = panel._rescore_combo.findData(rescore)
            if index < 0:
                logger.error(
                    "OPENCHEM_DRIVE: dock_run -- no rescore option %r; the run "
                    "will use whatever the combo already shows",
                    rescore,
                )
            else:
                panel._rescore_combo.setCurrentIndex(index)
            logger.warning(
                "OPENCHEM_DRIVE: dock_run -- rescore set to %r (panel sends %r)",
                rescore,
                panel.displayed_search_options().get("rescore_with"),
            )

        button = panel._dock_button
        if not button.isEnabled():
            logger.error(
                "OPENCHEM_DRIVE: dock_run -- the Dock button is DISABLED "
                "(receptor=%r, no docking started)",
                panel._receptor_combo.currentText(),
            )
            return
        logger.warning(
            "OPENCHEM_DRIVE: dock_run -> pressing Dock (receptor=%r)",
            panel._receptor_combo.currentText(),
        )
        button.click()

    def _do_dock_panel(self, step: dict[str, Any]) -> None:
        """Report what the Docking panel's search box currently says.

        `{"do": "dock_panel", "tag": "after-6wgt"}`

        The box is six spinboxes and a status line, so a screenshot shows
        it but cannot be asserted on. This logs the numbers, where they
        came from, and what the panel is telling the user -- which is the
        difference between "the shot looks right" and "the box is on the
        site".
        """
        panel = self._docking_target(step)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: no docking panel on this window")
            return
        box = panel.displayed_box()
        logger.warning(
            "OPENCHEM_DRIVE: dock_panel[%s] centre=(%.3f, %.3f, %.3f) size=(%.1f, %.1f, %.1f) "
            "source=%s derive_enabled=%s",
            step.get("tag", ""),
            *box.center,
            *box.size,
            panel._box_source,
            panel._derive_button.isEnabled(),
        )
        logger.warning("OPENCHEM_DRIVE: dock_panel[%s] box_status=%r",
                       step.get("tag", ""), panel._box_status_label.text())
        # THE SPREAD LABEL CARRIES A FLAG NO SCREENSHOT CAN, which is why it
        # is logged beside a `shot` rather than instead of one: `hidden` is
        # what tells "no result yet" from "a result with nothing to say", and
        # an empty label and a hidden one photograph identically.
        logger.warning(
            "OPENCHEM_DRIVE: dock_panel[%s] replicates=%d spread_hidden=%s spread=%r",
            step.get("tag", ""),
            panel.displayed_replicates(),
            panel._spread_label.isHidden(),
            panel._spread_label.text(),
        )
        # THE RESCORE COLUMN, FOR THE SAME REASON AS THE SPREAD LABEL. Four
        # states have to stay distinguishable and a screenshot separates only
        # two of them: "not requested" and "requested, and every pose failed"
        # both photograph as a table with no numbers in that column, while
        # "hidden" and "shown but empty" are indistinguishable outright. The
        # stored PoseScore is what tells them apart.
        from openchem.domain.docking import pose_score_of
        from openchem.ui.panels.docking_panel import _POSE_COLUMNS, _RESCORE_COLUMN

        column = _POSE_COLUMNS.index(_RESCORE_COLUMN)
        header = panel._table.horizontalHeaderItem(column)
        logger.warning(
            "OPENCHEM_DRIVE: dock_panel[%s] rescore_hidden=%s header=%r note_hidden=%s "
            "cells=%r",
            step.get("tag", ""),
            panel._table.isColumnHidden(column),
            header.text() if header is not None else None,
            panel._rescore_label.isHidden(),
            [
                panel._table.item(row, column).text()
                if panel._table.item(row, column) is not None
                else None
                for row in range(panel._table.rowCount())
            ],
        )
        result = getattr(panel, "_displayed_result", None)
        if result is not None:
            for index, pose in enumerate(result.poses):
                score = pose_score_of(pose)
                logger.warning(
                    "OPENCHEM_DRIVE: dock_panel[%s] pose %d affinity=%s rescore=%s",
                    step.get("tag", ""), index, pose.binding_affinity_kcal_mol,
                    None if score is None else
                    f"{score.function}/{score.protocol}={score.value}"
                    f" inapplicable={score.inapplicable} err={score.error_summary!r}",
                )

        # The search settings CARRY WHAT NO SCREENSHOT CAN: a seed of 0 reads
        # "Random" on screen and must leave the panel as None, and the
        # exhaustiveness shown is only interesting if it is also what is sent.
        # Same argument as `jobs_report` logging QTimer.isActive().
        logger.warning(
            "OPENCHEM_DRIVE: dock_panel[%s] ph=%.2f search=%r seed_shows=%r",
            step.get("tag", ""),
            panel._ph_spin.value(),
            panel.displayed_search_options(),
            panel._seed_spin.text(),
        )
        expect = step.get("expect")
        if expect:
            self._expect_docking(panel, str(step.get("tag", "")), expect)

    def _do_select(self, step: dict[str, Any]) -> None:
        """Select a molecule by index (-1 is the most recent) or by name."""
        from openchem.events.events import MoleculeSelected

        window = self._window
        molecules = window._session.project.molecules
        if not molecules:
            logger.error("OPENCHEM_DRIVE: no molecules to select")
            return
        wanted = step.get("molecule", -1)
        if isinstance(wanted, str):
            model = next((m for m in molecules if m.display_name == wanted), None)
        else:
            model = molecules[int(wanted)]
        if model is None:
            logger.error("OPENCHEM_DRIVE: no molecule %r", wanted)
            return
        window._services.event_bus.publish(MoleculeSelected(molecule_uuid=model.uuid))

    def _do_panel(self, step: dict[str, Any]) -> None:
        self._window._on_panel_chosen(str(step["id"]))

    _AREAS = {
        "left": Qt.DockWidgetArea.LeftDockWidgetArea,
        "right": Qt.DockWidgetArea.RightDockWidgetArea,
        "top": Qt.DockWidgetArea.TopDockWidgetArea,
        "bottom": Qt.DockWidgetArea.BottomDockWidgetArea,
    }

    def _dock(self, panel_id: str):
        from PySide6.QtWidgets import QDockWidget

        dock = self._window.findChild(QDockWidget, panel_id)
        if dock is None:
            logger.error("OPENCHEM_DRIVE: no dock %r", panel_id)
        return dock

    def _do_dock_move(self, step: dict[str, Any]) -> None:
        """Put a dock in an area, as a user's drop would leave it.

        `{"do": "dock_move", "panel": "Results", "area": "top"}`
        `{"do": "dock_move", "panel": "Results", "beside": "Properties",
          "orientation": "vertical"}`   -- a split next to another dock

        Calls `addDockWidget` / `splitDockWidget` on the window directly,
        OUTSIDE the window's own arranging guard, so it reaches the same
        `dockLocationChanged` a real drop does -- which is the signal the
        rail's "user-placed" rule is built on.
        """
        dock = self._dock(str(step["panel"]))
        if dock is None:
            return
        dock.setFloating(False)
        beside = step.get("beside")
        if beside:
            other = self._dock(str(beside))
            if other is None:
                return
            orientation = (
                Qt.Orientation.Vertical if step.get("orientation", "vertical") == "vertical"
                else Qt.Orientation.Horizontal
            )
            other.show()
            self._window.splitDockWidget(other, dock, orientation)
        else:
            self._window.addDockWidget(self._AREAS[str(step.get("area", "right"))], dock)
        dock.show()
        # `"width"` / `"height"`: the size a user's drag would leave, so a
        # layout complaint can be reproduced at the size it was reported at.
        # A split's default share is whatever Qt picks, and the first run at
        # it gave Results 132 px where the report showed about 380.
        if "width" in step:
            self._window.resizeDocks([dock], [int(step["width"])], Qt.Orientation.Horizontal)
        if "height" in step:
            self._window.resizeDocks([dock], [int(step["height"])], Qt.Orientation.Vertical)

    def _do_dock_resize(self, step: dict[str, Any]) -> None:
        """`{"do": "dock_resize", "panel": "Results", "width": 380}` -- resize
        without moving, for a dock already where it should be."""
        dock = self._dock(str(step["panel"]))
        if dock is None:
            return
        if "width" in step:
            self._window.resizeDocks([dock], [int(step["width"])], Qt.Orientation.Horizontal)
        if "height" in step:
            self._window.resizeDocks([dock], [int(step["height"])], Qt.Orientation.Vertical)

    def _do_dock_tabify(self, step: dict[str, Any]) -> None:
        """`{"do": "dock_tabify", "panel": "Results", "onto": "Properties"}`"""
        dock, onto = self._dock(str(step["panel"])), self._dock(str(step["onto"]))
        if dock is None or onto is None:
            return
        dock.setFloating(False)
        onto.show()
        self._window.tabifyDockWidget(onto, dock)
        dock.show()

    def _do_dock_float(self, step: dict[str, Any]) -> None:
        """`{"do": "dock_float", "panel": "Properties", "on": true}`"""
        dock = self._dock(str(step["panel"]))
        if dock is not None:
            dock.setFloating(bool(step.get("on", True)))
            dock.show()

    def _do_reset_layout(self, step: dict[str, Any]) -> None:
        """`{"do": "reset_layout"}` -- the real View > Reset Panel Layout."""
        self._window.reset_panel_layout()

    def _do_dock_report(self, step: dict[str, Any]) -> None:
        """Every dock's area, state and rectangle -- and which ones OVERLAP.

        `{"do": "dock_report", "tag": "after-move"}`

        **THE OVERLAP IS THE POINT.** The reported screenshot showed the
        Results title bar painted on top of the Project Explorer's
        ("Resjdts Explorer"), which no screenshot comparison can name but a
        rectangle intersection can. Visible, docked (not floating) docks only;
        a floating window overlapping the main window is its whole purpose.
        """
        report = self._window.dock_layout_report()
        logger.warning("OPENCHEM_DRIVE: dock_report %s %s", step.get("tag", ""), json.dumps(report))

    def _title_bar(self, panel_id: str):
        dock = self._dock(panel_id)
        bar = dock.titleBarWidget() if dock is not None else None
        if bar is None or not hasattr(bar, "layout_menu"):
            logger.error("OPENCHEM_DRIVE: dock %r has no layout title bar", panel_id)
            return None
        return bar

    def _do_dock_menu(self, step: dict[str, Any]) -> None:
        """Open a panel's title-bar layout menu the way a click does, and press one entry of it.

        `{"do": "dock_menu", "panel": "Results", "press": "move_bottom",
          "expect": {"present": ["move_left", "expand"], "disabled": ["move_bottom"], "text": {"lock": "Unlock"}}}`

        The menu is filled by its own `aboutToShow` (emitted here, so the same code runs as for a click), and an
        entry is found by its objectName without the `dockMenu_` (`move_left`, `expand`, `restore`, `float`,
        `dock_back`, `lock`, `return`, `alongside_Results`). A disabled entry is logged, not pressed, as for any
        other drive step. What the press DID is read by `dock_state`, after the layout has settled.
        """
        from PySide6.QtGui import QAction

        bar = self._title_bar(str(step["panel"]))
        if bar is None:
            return
        menu = bar.layout_menu()
        menu.aboutToShow.emit()
        by_name = {
            a.objectName().removeprefix("dockMenu_"): a
            for a in menu.findChildren(QAction)
            if a.objectName().startswith("dockMenu_")
        }
        tag = f"{step['panel']}"
        problems: list[str] = []
        expect = step.get("expect", {})
        for name in expect.get("present", []):
            if name not in by_name:
                problems.append(f"no entry {name!r} (have {sorted(by_name)})")
        for name in expect.get("absent", []):
            if name in by_name:
                problems.append(f"entry {name!r} is offered")
        for name in expect.get("disabled", []):
            if name in by_name and by_name[name].isEnabled():
                problems.append(f"{name!r} is enabled")
        for name in expect.get("enabled", []):
            if name in by_name and not by_name[name].isEnabled():
                problems.append(f"{name!r} is disabled")
        for name, text in expect.get("text", {}).items():
            if name not in by_name or by_name[name].text() != text:
                problems.append(f"{name!r} reads {by_name[name].text() if name in by_name else None!r}, wanted {text!r}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT dock_menu FAILED[%s] -- %s", tag, "; ".join(problems))
        else:
            logger.warning("OPENCHEM_DRIVE: EXPECT dock_menu ok[%s] entries=%s", tag, sorted(by_name))
        pressed = step.get("press")
        if pressed:
            action = by_name.get(str(pressed))
            if action is None:
                logger.error("OPENCHEM_DRIVE: dock_menu[%s] has no entry %r to press", tag, pressed)
            elif not action.isEnabled():
                logger.warning("OPENCHEM_DRIVE: dock_menu[%s] entry %r is disabled; not pressed", tag, pressed)
            else:
                action.trigger()
                logger.warning("OPENCHEM_DRIVE: dock_menu[%s] pressed %r", tag, pressed)

    def _do_dock_state(self, step: dict[str, Any]) -> None:
        """Assert where one dock is and how big, read off the window's own layout report.

        `{"do": "dock_state", "panel": "Results", "tag": "after-move",
          "expect": {"area": "bottom", "hidden": false, "floating": false, "user_placed": true,
                     "expanded": null, "min_width": 500, "max_width": 400, "grew_beyond": "Properties"}}`

        `expanded` is the dock the window believes is expanded (or null); `min_width` / `max_width` are on the dock
        itself; `no_overlaps` asserts the visible docked panels do not overlap.
        """
        report = self._window.dock_layout_report()
        entry = next((d for d in report["docks"] if d["id"] == str(step["panel"])), None)
        tag = f"{step['panel']}:{step.get('tag', '')}"
        if entry is None:
            logger.error("OPENCHEM_DRIVE: EXPECT dock_state FAILED[%s] -- no such dock", tag)
            return
        expect = step.get("expect", {})
        problems: list[str] = []
        for key in ("area", "hidden", "floating", "user_placed"):
            if key in expect and entry[key] != expect[key]:
                problems.append(f"{key} is {entry[key]!r}, wanted {expect[key]!r}")
        if "expanded" in expect and report.get("expanded") != expect["expanded"]:
            problems.append(f"expanded is {report.get('expanded')!r}, wanted {expect['expanded']!r}")
        width = entry["rect"][2]
        if "min_width" in expect and width < int(expect["min_width"]):
            problems.append(f"width {width} < {expect['min_width']}")
        if "max_width" in expect and width > int(expect["max_width"]):
            problems.append(f"width {width} > {expect['max_width']}")
        if expect.get("no_overlaps") and report["overlaps"]:
            problems.append(f"overlaps {report['overlaps']}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT dock_state FAILED[%s] -- %s", tag, "; ".join(problems))
        else:
            logger.warning(
                "OPENCHEM_DRIVE: EXPECT dock_state ok[%s] area=%s width=%s expanded=%s",
                tag, entry["area"], width, report.get("expanded"),
            )

    def _do_dock_button(self, step: dict[str, Any]) -> None:
        """Press a panel's own title-bar button (or one entry of its menu), or assert its state.

        `{"do": "dock_button", "panel": "Jobs", "button": "cancel_all", "expect": {"enabled": false}}`
        `{"do": "dock_button", "panel": "Results", "button": "report", "item": "copy", "press": true}`
        """
        from PySide6.QtGui import QAction
        from PySide6.QtWidgets import QToolButton

        bar = self._title_bar(str(step["panel"]))
        if bar is None:
            return
        name = f"dockAction_{step['button']}"
        button = bar.findChild(QToolButton, name)
        tag = f"{step['panel']}:{step['button']}"
        if button is None:
            logger.error("OPENCHEM_DRIVE: EXPECT dock_button FAILED[%s] -- no button %s", tag, name)
            return
        expect = step.get("expect", {})
        if "enabled" in expect and button.isEnabled() != bool(expect["enabled"]):
            logger.error("OPENCHEM_DRIVE: EXPECT dock_button FAILED[%s] -- enabled is %s", tag, button.isEnabled())
        else:
            logger.warning("OPENCHEM_DRIVE: EXPECT dock_button ok[%s] enabled=%s", tag, button.isEnabled())
        if not step.get("press"):
            return
        if not button.isEnabled():
            logger.warning("OPENCHEM_DRIVE: dock_button[%s] is disabled; not pressed", tag)
            return
        if "item" in step:
            item = next(
                (a for a in button.menu().findChildren(QAction) if a.objectName() == f"dockActionItem_{step['button']}_{step['item']}"),
                None,
            )
            if item is None:
                logger.error("OPENCHEM_DRIVE: dock_button[%s] has no entry %r", tag, step["item"])
                return
            item.trigger()
        else:
            button.click()
        logger.warning("OPENCHEM_DRIVE: dock_button[%s] pressed", tag)

    def _do_reader_layout_report(self, step: dict[str, Any]) -> None:
        """`{"do": "reader_layout_report", "tag": "beside"}` -- how much of the
        Results reader is FACTS, in rows a person can read.

        **ROWS, NOT PIXELS.** The reported defect was the fact list squeezed
        to about two rows between a 35-name summary and a caveat paragraph;
        "the scroll area is 60 px" means nothing across fonts and DPI, while
        "2 rows fully visible" is the complaint itself. Pixels are logged
        beside it for the record.
        """
        from PySide6.QtCore import QPoint, QRect

        from openchem.ui.widgets.fact_view import _FactRow

        reader = self._window._property_panel._attached_reader
        if reader is None:
            logger.error("OPENCHEM_DRIVE: reader_layout_report -- no reader")
            return
        view = reader._view

        def on_screen(widget) -> QRect:
            """The part of `widget` no ancestor clips away, in global
            coordinates. EVERY ancestor, not the nearest scroll area: the
            dock wraps the reader in a scroll area of its own, and measured
            against the inner one alone a squeezed reader reported 49 whole
            rows inside a 2198 px viewport while the screen showed none."""
            rect = QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size())
            parent = widget.parentWidget()
            while parent is not None:
                rect = rect.intersected(QRect(parent.mapToGlobal(QPoint(0, 0)), parent.size()))
                parent = parent.parentWidget()
            return rect

        rows = view._container.findChildren(_FactRow)
        whole = 0
        for row in rows:
            if not row.isVisible():
                continue
            if on_screen(row).size() == row.size():
                whole += 1
        viewport = view._area.viewport()
        reader_visible = on_screen(reader)
        clipped_right = reader_visible.width() < reader.width()
        properties_dock = self._dock("Properties")
        logger.warning(
            "OPENCHEM_DRIVE: reader_layout %s rows_whole=%d rows_total=%d facts_on_screen_h=%d "
            "summary_h=%d summary_truncated=%s status_h=%d status_truncated=%s "
            "controls_stacked=%s reader_w=%d reader_visible_w=%d reader_min_h=%d reader_visible_h=%d clipped=%s "
            "properties_visible=%s selected=%s",
            step.get("tag", ""),
            whole,
            len(rows),
            on_screen(viewport).height(),
            view._summary.height(),
            # getattr: the step also runs against a build BEFORE the notes
            # folded, which is how the defect is reproduced before the fix
            # is judged.
            getattr(view._summary, "is_truncated", lambda: None)(),
            view._status.height(),
            getattr(view._status, "is_truncated", lambda: None)(),
            getattr(view, "controls_are_stacked", lambda: None)(),
            reader.width(),
            reader_visible.width(),
            reader.minimumSizeHint().height(),
            reader_visible.height(),
            clipped_right or reader_visible.height() < reader.height(),
            bool(properties_dock is not None and properties_dock.isVisible()),
            self._window._property_panel._selected_molecule_uuid,
        )
        # **THE CHROME, PIECE BY PIECE**, because "the reader's minimum is
        # 208 against 190" does not say which rows to give back. Every row
        # between the dock's top edge and the facts, with where it sits in the
        # HOST and what it asks for, so a fold is chosen from the numbers.
        host = getattr(self._window, "_results_host", None)
        pieces = [
            ("popout_button", getattr(host, "_pop_out_button", None)),
            ("results_filter", getattr(reader, "_selector_search", None)),
            ("showing_row", getattr(getattr(reader, "_focus_box", None), "parentWidget", lambda: None)()),
            ("visuals", getattr(reader, "_visuals", None)),
            ("title", getattr(view, "_title", None)),
            ("summary", getattr(view, "_summary", None)),
            ("controls", getattr(view, "_controls", None)),
            ("facts_area", getattr(view, "_area", None)),
            ("status", getattr(view, "_status", None)),
        ]
        chrome = []
        for name, widget in pieces:
            if widget is None:
                continue
            top = widget.mapTo(host, QPoint(0, 0)).y() if host is not None else -1
            chrome.append(
                f"{name}:vis={int(widget.isVisible())},y={top},h={widget.height()},"
                f"min={widget.minimumSizeHint().height()}"
            )
        logger.warning(
            "OPENCHEM_DRIVE: reader_chrome %s host_h=%s host_min_h=%s %s",
            step.get("tag", ""),
            None if host is None else host.height(),
            None if host is None else host.minimumSizeHint().height(),
            " ".join(chrome),
        )

    def _do_fact_rows_report(self, step: dict[str, Any]) -> None:
        """`{"do": "fact_rows_report", "tag": "docked", "label": "Finding"}` --
        each value row in the Results reader against the height its TEXT needs
        at the width the row has. `label` and `min_chars` narrow the rows.

        **THE ROW CANNOT BE ASKED.** `QLabel.heightForWidth` never answers below
        the label's own minimum height -- measured, a label held at 1608 px
        answers 1608 at a width where its text needs 250. Value rows held a
        fixed height until 2026-09-14, and this step has to measure a build from
        before that as honestly as one after, so it never takes the row's own
        answer. `needs_h` is the row's arithmetic with that floor lifted for the
        one call; `probe_h` is a fresh label given the same text, font and
        margins, which never touches the row. The two agreeing is what says the
        measurement is Qt's and not this step's.

        `stated_for_w` is the widest width at which the text still needs the
        height the row HAS. A row sized for its own width reports its width; a
        height left over from a narrower layout reports that narrower width.
        """
        from PySide6.QtWidgets import QLabel

        from openchem.ui.widgets.fact_view import _FACT_PROPERTY, _FactRow

        reader = self._window._property_panel._attached_reader
        if reader is None:
            logger.error("OPENCHEM_DRIVE: fact_rows_report -- no reader")
            return
        wanted_label = step.get("label")
        min_chars = int(step.get("min_chars", 0))
        probe = QLabel()
        probe.setWordWrap(True)
        rows_seen = over = 0
        try:
            for row in reader._view._container.findChildren(_FactRow):
                fact = row.property(_FACT_PROPERTY)
                label = str(getattr(fact, "label", "?"))
                # `isVisibleTo`, not `isVisible`: a row in a collapsed section
                # has never been laid out and its geometry means nothing.
                if not row.isVisibleTo(reader) or len(row.text()) < min_chars:
                    continue
                if wanted_label is not None and label != wanted_label:
                    continue
                rows_seen += 1
                width, height = row.width(), row.height()
                held = row.minimumHeight()
                row.setMinimumHeight(0)
                try:
                    needs_h = row.heightForWidth(width)
                finally:
                    row.setMinimumHeight(held)
                probe.setFont(row.font())
                probe.setTextFormat(row.textFormat())
                probe.setAlignment(row.alignment())
                probe.setMargin(row.margin())
                probe.setIndent(row.indent())
                probe.setContentsMargins(row.contentsMargins())
                probe.setText(row.text())
                probe_h = probe.heightForWidth(width)
                low, high, stated_for_w = 1, width, 0
                while low <= high:
                    middle = (low + high) // 2
                    if probe.heightForWidth(middle) >= height:
                        stated_for_w, low = middle, middle + 1
                    else:
                        high = middle - 1
                line_h = max(1, row.fontMetrics().lineSpacing())
                if height - needs_h >= line_h:
                    over += 1
                logger.warning(
                    "OPENCHEM_DRIVE:   fact_row %r source=%r chars=%d w=%d h=%d needs_h=%d "
                    "probe_h=%d line_h=%d lines_needed=%.1f lines_held=%.1f stated_for_w=%d",
                    label,
                    str(getattr(fact, "source", "")),
                    len(row.text()),
                    width,
                    height,
                    needs_h,
                    probe_h,
                    line_h,
                    needs_h / line_h,
                    height / line_h,
                    stated_for_w,
                )
        finally:
            probe.deleteLater()
        logger.warning(
            "OPENCHEM_DRIVE: fact_rows %s rows=%d over_by_a_line=%d",
            step.get("tag", ""),
            rows_seen,
            over,
        )

    def _alignment_target(self, step: dict[str, Any]):
        """The alignment panel -- ONE widget, wherever it lives (its tab or Properties).

        `step` is accepted so every call site reads the same; there is nothing to choose.
        """
        return self._window._alignment_panel

    def _do_align(self, step: dict[str, Any]) -> None:
        """Run the 3D Alignment panel on the project's molecules.

        The panel had no drive coverage at all before the pop-out work,
        which is why this exists: its output is a PICTURE, and a picture
        is the one thing the test suite cannot judge.

        **NAME THE REFERENCE.** Without one this ticks everything and
        aligns onto whatever sits at index 0, which is the STARTER
        MOLECULE -- it has no molblock, so the run reports "Ensemble
        alignment failed" and reads as a bug in the panel. Same shape as
        the `smiles`/`conformers` trap this file already documents one
        step along: a step that does not select what it added.

        `probes` names which molecules to tick; without it every other
        molecule is ticked, starter included.
        """
        panel = self._alignment_target(step)
        reference = step.get("reference")
        if reference is not None:
            index = panel._reference_combo.findText(str(reference))
            if index < 0:
                logger.error("OPENCHEM_DRIVE: no molecule %r to align onto", reference)
                return
            panel._reference_combo.setCurrentIndex(index)
        wanted = step.get("probes")
        for row in range(panel._probe_list.count()):
            item = panel._probe_list.item(row)
            ticked = True if wanted is None else item.text() in wanted
            item.setCheckState(
                Qt.CheckState.Checked if ticked else Qt.CheckState.Unchecked
            )
        if "method" in step:
            panel._method_combo.setCurrentText(str(step["method"]))
        if "accuracy" in step:
            panel._accuracy_combo.setCurrentText(str(step["accuracy"]))
        if "flexibility" in step:
            panel._flexibility_combo.setCurrentText(str(step["flexibility"]))
        logger.warning(
            "OPENCHEM_DRIVE: aligning %d probe(s) onto %r, method=%s accuracy=%s flexibility=%s",
            len(panel._checked_uuids()),
            panel._reference_combo.currentText(),
            panel._method_combo.currentText(),
            panel._accuracy_combo.currentText(),
            panel._flexibility_combo.currentText(),
        )
        panel._on_align_clicked()

    def _do_align_report(self, step: dict[str, Any]) -> None:
        """Dump what the alignment table SHOWS, cell by cell.

        `{"do": "align_report", "tag": "flexible"}`

        The panel's own numbers rather than the code's: this exists because
        the reported defect was a table that looked healthy -- score 109.75,
        RMSD 0.116 -- beside a picture that was wrong. Reading Core and Tail
        off the rendered cells is the cheap half of checking that the two
        now agree; the shot is the other half.
        """
        panel = self._alignment_target(step)
        table = panel._result_table
        tag = step.get("tag", "")
        headers = [
            table.horizontalHeaderItem(c).text() for c in range(table.columnCount())
        ]
        view = panel._viewer_container
        # EVERY DIRECT CHILD, not a summary: this panel's whole problem is
        # that fixed-height siblings leave the overlay a strip, and "the
        # viewer is 63 px" does not say which sibling to argue with.
        parts = []
        layout = panel.layout()
        for i in range(layout.count()):
            w = layout.itemAt(i).widget()
            if w is not None:
                parts.append(f"{type(w).__name__}={w.height()}")
        logger.warning(
            "OPENCHEM_DRIVE: align_report %s | panel %d | viewer %dx%d | %s",
            tag, panel.height(), view.width(), view.height(), " ".join(parts),
        )
        logger.warning("OPENCHEM_DRIVE: align_report %s | %s", tag, " | ".join(headers))
        for row in range(table.rowCount()):
            cells = []
            for column in range(table.columnCount()):
                item = table.item(row, column)
                if item is None:
                    cells.append("")
                elif column == 0:
                    cells.append(
                        "on" if item.checkState() == Qt.CheckState.Checked else "off"
                    )
                else:
                    cells.append(item.text())
            logger.warning("OPENCHEM_DRIVE: align_report %s | %s", tag, " | ".join(cells))
        expect = step.get("expect")
        if expect:
            self._expect_alignment(panel, tag, expect)

    def _expect_alignment(self, panel, tag: str, expect: dict[str, Any]) -> None:
        """ASSERT what the alignment table holds, and where the panel lives.

        `{"expect": {"rows": 3, "home": "tab", "viewer_built": true, "settings_expanded": false}}`

        `home` is where the ONE panel is (`"tab"` or `"properties"`), read off the
        containers that hold the widget rather than off the setting.
        """
        problems: list[str] = []

        def cells_of(target) -> list[list[str]]:
            table = target._result_table
            return [
                [
                    (table.item(row, column).text() if table.item(row, column) is not None else "")
                    for column in range(table.columnCount())
                ]
                for row in range(table.rowCount())
            ]

        mine = cells_of(panel)
        if "rows" in expect and len(mine) != int(expect["rows"]):
            problems.append(f"{len(mine)} row(s), wanted {expect['rows']}")
        if "home" in expect:
            problems.extend(self._home_problems("alignment", panel, str(expect["home"])))
        if "viewer_built" in expect and panel.viewer_is_built != bool(expect["viewer_built"]):
            problems.append(f"viewer_is_built is {panel.viewer_is_built}")
        if "settings_expanded" in expect:
            section = panel.settings_section
            actual = section.is_expanded() if section is not None else None
            if actual != bool(expect["settings_expanded"]):
                problems.append(f"settings_expanded is {actual}, wanted {expect['settings_expanded']}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT align FAILED[%s] -- %s", tag, "; ".join(problems))
        else:
            logger.warning("OPENCHEM_DRIVE: EXPECT align ok[%s]", tag)

    def _do_ensemble_visible(self, step: dict[str, Any]) -> None:
        """Tick or untick one row's visibility box.

        `{"do": "ensemble_visible", "row": 1, "on": false}` -- driven
        through the box rather than through `_show_ensemble`, because the
        thing worth checking is the WIRING and a helper called directly
        proves only that the helper works.
        """
        panel = self._alignment_target(step)
        row = int(step.get("row", 0))
        item = panel._result_table.item(row, 0)
        if item is None:
            logger.error("OPENCHEM_DRIVE: no visibility box on row %d", row)
            return
        item.setCheckState(
            Qt.CheckState.Checked if step.get("on", True) else Qt.CheckState.Unchecked
        )
        logger.warning(
            "OPENCHEM_DRIVE: row %d visible=%s", row, bool(step.get("on", True))
        )

    def _do_overlay_colour(self, step: dict[str, Any]) -> None:
        """`{"do": "overlay_colour", "mode": "element"}` -- by molecule or
        by element. Driven through the combo, for the reason above."""
        panel = self._alignment_target(step)
        mode = str(step.get("mode", "molecule"))
        index = panel._color_mode_combo.findData(mode)
        if index < 0:
            logger.error("OPENCHEM_DRIVE: no overlay colour mode %r", mode)
            return
        panel._color_mode_combo.setCurrentIndex(index)
        logger.warning("OPENCHEM_DRIVE: overlay colour mode %s", mode)

    def _do_batch_select(self, step: dict[str, Any]) -> None:
        """Tick a property, or a whole category, in the Batch picker.

        `{"do": "batch_select", "property": "topology_analysis"}`
        `{"do": "batch_select", "category": "Identity"}`
        `{"do": "batch_select", "clear": true}`

        The category form goes through the GROUP'S OWN CHECK BOX rather
        than ticking each leaf, because the thing worth exercising is the
        propagation -- setting the leaves directly would drive a path the
        user never takes.

        **`clear` EXISTS BECAUSE THE SELECTION OUTLIVES THE PROCESS.**
        `BatchPanel` persists its ticked property ids under
        `batch/selected_property_ids` and restores them on construction, so
        one committed script's selection leaks into the next script's run
        and a table quietly grows columns nobody asked for. Measured: a
        scope benchmark ticking `lewis_adduct` alone came back with a
        Substance-classification column from the benchmark before it.
        A committed script must construct its own state; clear first.
        """
        panel = self._window._batch_panel
        if step.get("clear"):
            panel._clear_selection()
            logger.warning("OPENCHEM_DRIVE: cleared the property selection")
            if "property" not in step and "category" not in step:
                return
        if "property" in step:
            panel.check(str(step["property"]))
            logger.warning("OPENCHEM_DRIVE: ticked %s", step["property"])
            return
        from openchem.ui.panels.batch_panel import _GROUP_NAME_ROLE

        wanted = str(step.get("category", ""))
        stack = [panel._tree.topLevelItem(i) for i in range(panel._tree.topLevelItemCount())]
        while stack:
            item = stack.pop()
            # The NAME, not the rendering -- a group row reads
            # "Identity  0 / 2" once it carries its count.
            if item.data(0, _GROUP_NAME_ROLE) == wanted or item.text(0) == wanted:
                item.setCheckState(0, Qt.CheckState.Checked)
                descriptors, calculators = panel.selected_ids()
                logger.warning(
                    "OPENCHEM_DRIVE: ticked category %r -> %d descriptor(s), %d calculator(s)",
                    wanted, len(descriptors), len(calculators),
                )
                return
            stack.extend(item.child(i) for i in range(item.childCount()))
        logger.error("OPENCHEM_DRIVE: no category %r in the picker", wanted)

    def _do_batch_select_all(self, step: dict[str, Any]) -> None:
        """`{"do": "batch_select_all", "filter": "logp"}` -- the filter is
        applied FIRST, so this also exercises "select all respects it"."""
        panel = self._window._batch_panel
        if "filter" in step:
            panel._filter.setText(str(step["filter"]))
        panel._select_all_visible()
        logger.warning("OPENCHEM_DRIVE: %s", panel._status.text())

    def _do_batch_settings(self, step: dict[str, Any]) -> None:
        """Configure one calculator for the next batch run.

        `{"do": "batch_settings", "id": "lewis_adduct",
          "parameters": {"partner_smiles": "N"}}`

        **IT DOES NOT OPEN THE DIALOG**, and that is the one thing this
        step does differently from a real double-click. A modal `exec()`
        inside a handler spins its own event loop, so the next step is
        never scheduled and an unattended run stalls on a window with
        nobody to close it -- the trap `lewis` already documents. What it
        DOES exercise is the panel's own store and the request that reads
        it, which is where the defect was: the parameters never left the
        panel at all.

        The registered defaults are filled in first, so a step naming one
        parameter does not silently blank the rest -- which is what the
        real dialog does, since every widget reports a value.
        """
        panel = self._window._batch_panel
        calculator_id = str(step.get("id", ""))
        definition = panel._registry.get(calculator_id)
        if definition is None:
            logger.error("OPENCHEM_DRIVE: no calculator %r in the registry", calculator_id)
            return
        resolved = {p.name: p.default for p in definition.parameters}
        unknown = set(step.get("parameters", {})) - set(resolved)
        if unknown:
            logger.error(
                "OPENCHEM_DRIVE: %s has no parameter(s) %s -- have %s",
                calculator_id,
                sorted(unknown),
                sorted(resolved),
            )
        resolved.update(step.get("parameters", {}))
        panel._calculator_parameters[calculator_id] = resolved
        logger.warning(
            "OPENCHEM_DRIVE: batch settings %s = %s", calculator_id, resolved
        )

    def _do_batch_molecules(self, step: dict[str, Any]) -> None:
        """Narrow which molecules Fill table will cover.

        `{"do": "batch_molecules", "names": ["Aspirin", "Caffeine"]}`
        `{"do": "batch_molecules", "all": true}`
        `{"do": "batch_molecules", "none": true}`

        **DRIVES THE REAL LIST WIDGET**, for the reason `jobs_cancel`
        presses the real button: the scope is read back off the ticks, so
        a step that called `selected_molecules` or set some private field
        would prove the resolver works and say nothing about whether the
        control is wired to it.

        A name matching nothing is LOGGED rather than ignored. A silently
        unticked molecule photographs identically to a correctly ticked
        one, and the whole point of the scope is that it changes what runs
        without changing what the panel looks like.

        THE RESOLVED SCOPE IS LOGGED BESIDE THE SHOT, because that is the
        half no picture carries: a panel scoped to two molecules and one
        scoped to five are the same image until the table lands.
        """
        panel = self._window._batch_panel
        panel._molecule_section.set_expanded(True)
        if step.get("all"):
            panel._select_all_molecules()
        elif step.get("none"):
            panel._clear_molecule_selection()
        else:
            wanted = [str(name) for name in step.get("names", [])]
            labels = {
                panel._molecules.item(index).text(): panel._molecules.item(index)
                for index in range(panel._molecules.count())
            }
            for name, item in labels.items():
                item.setCheckState(
                    Qt.CheckState.Checked if name in wanted else Qt.CheckState.Unchecked
                )
            for name in wanted:
                if name not in labels:
                    logger.error(
                        "OPENCHEM_DRIVE: no molecule %r in the scope list -- have %s",
                        name,
                        sorted(labels),
                    )
        logger.warning(
            "OPENCHEM_DRIVE: batch scope %d of %d -- %s | label %r",
            len(panel.selected_molecules()),
            panel._molecules.count(),
            [m.display_name for m in panel.selected_molecules()],
            panel._scope_label.text(),
        )

    def _do_batch_fill(self, step: dict[str, Any]) -> None:
        """Fill the whole table.

        **THE CONFIRMATION IS SUPPRESSED, NOT ANSWERED.** A modal
        `QMessageBox` inside a step spins its own event loop, so the next
        step is never scheduled and an unattended run stalls on a window
        with nobody to close it -- the same trap this file already records
        for `exec()` one row down. The threshold is raised for the run
        instead, which leaves the code path itself untouched.
        """
        from openchem.ui.panels import batch_panel as module

        panel = self._window._batch_panel
        original = module._CONFIRM_ABOVE
        module._CONFIRM_ABOVE = 1 << 30
        try:
            panel._run()
        finally:
            module._CONFIRM_ABOVE = original
        logger.warning("OPENCHEM_DRIVE: fill started -- %s", panel._status.text())

    def _do_batch_details(self, step: dict[str, Any]) -> None:
        """Open one molecule's detail view.

        `{"do": "batch_details", "row": 0}` -- by ROW of the results
        table, or `{"do": "batch_details", "molecule": "MPMI"}` by name,
        which is what to use before any table exists.

        The dialog is modal, so it is SHOWN rather than `exec`'d, for the
        reason the `lewis` step already documents: `exec()` spins its own
        event loop inside the handler and the run never continues.
        """
        from openchem.ui.panels.batch_panel import _UUID_ROLE

        panel = self._window._batch_panel
        uuid = None
        if "molecule" in step and panel._project is not None:
            wanted = str(step["molecule"])
            uuid = next(
                (m.uuid for m in panel._project.molecules if m.display_name == wanted), None
            )
            if uuid is None:
                logger.error("OPENCHEM_DRIVE: no molecule %r", wanted)
                return
        else:
            row = int(step.get("row", 0))
            item = panel._results.item(row, 0)
            if item is None:
                logger.error("OPENCHEM_DRIVE: no row %d in the results table", row)
                return
            uuid = item.data(_UUID_ROLE)
        self._batch_dialog = None
        original = type(panel)._present_details

        def capture(panel_self, molecule_uuid):
            from openchem.ui.dialogs.batch_detail_dialog import BatchDetailDialog

            type(panel_self)._present_details = original

            molecule = panel_self._project.find_molecule(molecule_uuid)
            dialog = BatchDetailDialog(
                panel_self._engine,
                molecule,
                panel_self._store,
                panel_self._current_structure_version(),
                panel_self,
            )
            dialog.show()
            self._batch_dialog = dialog
            self._dialog = dialog
            logger.warning(
                "OPENCHEM_DRIVE: details for %s -- %d retained result(s)",
                molecule.display_name,
                len(panel_self._store.for_molecule(
                    molecule_uuid, panel_self._current_structure_version()
                )) if panel_self._store else 0,
            )

        # **RESTORED BY THE CAPTURE, NOT IN A `finally`.** `_show_details`
        # starts a background run and RETURNS; `_present_details` is called
        # later, from the progress handler, once the results land. A
        # `finally` here puts the original back before that happens, so the
        # dialog is built by the real method, never captured, and the shot
        # step reports "no dialog open" for a step that worked perfectly.
        type(panel)._present_details = capture
        panel._show_details(uuid)

    def _do_batch_report(self, step: dict[str, Any]) -> None:
        """Dump what the Batch panel SHOWS -- picker counts and cells.

        The panel's own numbers rather than the code's, for the reason
        `align_report` exists: the reported defect was a table that looked
        healthy beside a view that was not.
        """
        panel = self._window._batch_panel
        tag = step.get("tag", "")
        descriptors, calculators = panel.selected_ids()
        logger.warning(
            "OPENCHEM_DRIVE: batch_report %s | ticked %d descriptor(s) %d calculator(s) "
            "| rows %d cols %d | store %d",
            tag, len(descriptors), len(calculators),
            panel._results.rowCount(), panel._results.columnCount(),
            len(panel._store) if panel._store else 0,
        )
        for row in range(min(panel._results.rowCount(), 4)):
            cells = []
            for column in range(min(panel._results.columnCount(), 8)):
                item = panel._results.item(row, column)
                cells.append("" if item is None else item.text())
            logger.warning("OPENCHEM_DRIVE: batch_report %s | %s", tag, " | ".join(cells))

    def _do_open_project(self, step: dict[str, Any]) -> None:
        """Load an .ocsproj without the file dialog.

        `{"do": "open_project", "path": "D:/.../MPMI.ocsproj"}`

        Goes through `OpenProjectCommand` and `_set_project`, the same two
        the File menu uses -- only the dialog is skipped, which is the rule
        every step in this file follows.
        """
        from pathlib import Path as _Path

        from openchem.commands.project_commands import OpenProjectCommand

        path = _Path(str(step.get("path", "")))
        if not path.is_file():
            logger.error("OPENCHEM_DRIVE: no project at %s", path)
            return
        command = OpenProjectCommand(self._window._services.project_service, path)
        self._window._undo_stack.push(command)
        if command.loaded_project is None:
            logger.error("OPENCHEM_DRIVE: could not load %s", path)
            return
        # EVERYTHING THE FILE MENU PASSES. This step used to hand over the results alone, so a driven reopen
        # lost the saved quantum-chemistry runs the real File > Open keeps, and a save-then-reopen script
        # could not have noticed: a harness disagreeing with the app about what a reopened project holds.
        self._window._set_project(
            command.loaded_project, command.loaded_results, command.loaded_qc_runs, command.loaded_recipe_runs,
            command.loaded_derived_scores, command.loaded_synthesis_plans,
        )
        logger.warning(
            "OPENCHEM_DRIVE: opened %s -- %d molecule(s)",
            path.name,
            len(command.loaded_project.molecules),
        )

    def _do_save_project(self, step: dict[str, Any]) -> None:
        """Save without the file dialog.

        `{"do": "save_project", "path": "C:/tmp/saved.ocsproj"}`

        Through `MainWindow.save_project_to`, which is everything the File
        menu's Save does once a path is chosen -- including the retained
        results, which is what a save-then-reopen check is checking.

        `"results": false` writes the file a build from before results were
        kept wrote: the molecules and their conformers, no `calculation_results`
        block. That is how a driven run opens a molecule that already HOLDS a
        conformer and has nothing stored, which no sequence of edits in one
        session reaches (a conformer change always runs the geometry request).
        This one bypasses the window's save, so the project stays unsaved.
        """
        from pathlib import Path as _Path

        path = _Path(str(step.get("path", "")))
        # `artifacts/` is untracked, so a fresh checkout has no such folder to save into.
        path.parent.mkdir(parents=True, exist_ok=True)
        if step.get("results") is False:
            self._window._services.project_service.save(self._window._session.project, path)
        else:
            self._window.save_project_to(path)
        logger.warning("OPENCHEM_DRIVE: saved %s (%d bytes)", path, path.stat().st_size if path.exists() else -1)

    def _do_pop_out(self, step: dict[str, Any]) -> None:
        """Move a panel's view into its own window, or bring it back.

        `{"do": "pop_out", "panel": "3D_Alignment"}` -- note the
        UNDERSCORE. `_dock_by_panel_id` matches `dock.objectName()`, and
        a wrong id used to be a silent no-op that logged a healthy-looking
        step while photographing the wrong panel. An unrecognised name is
        LOGGED here rather than ignored, for the same reason a `tab` name
        that matches nothing is.

        Called a second time on the same panel it returns the view, so a
        script can photograph all three states without a second step.
        """
        from openchem.ui.widgets.pop_out_host import PopOutHost

        panel_id = str(step["panel"])
        dock = self._window._dock_by_panel_id(panel_id)
        if dock is None:
            logger.error(
                "OPENCHEM_DRIVE: no panel %r -- object names use underscores, "
                "e.g. '3D_Alignment', 'Quantum_Chemistry'",
                panel_id,
            )
            return
        widget = dock.widget()
        hosts = widget.findChildren(PopOutHost) if widget is not None else []
        if not hosts:
            logger.error("OPENCHEM_DRIVE: panel %r has no pop-out view", panel_id)
            return
        host = hosts[int(step.get("index", 0))]
        if host.is_popped_out():
            host.return_home()
            self._popout = None
            logger.warning("OPENCHEM_DRIVE: returned %r to its panel", panel_id)
            return
        self._popout = host.pop_out()
        logger.warning(
            "OPENCHEM_DRIVE: %r detached, window %dx%d",
            panel_id,
            self._popout.width(),
            self._popout.height(),
        )

    def _do_expand(self, step: dict[str, Any]) -> None:
        """Expand one Properties section, by category id (e.g. "admet"), or a
        workflow section by `workflow:<id>` (e.g. "workflow:alignment").

        `"section": "all"` presses the real Expand all / Collapse all buttons
        (`expanded` false folds every owned section).
        """
        name = str(step["section"])
        panel = self._window._property_panel
        want_open = bool(step.get("expanded", True))
        if name == "all":
            button = panel._expand_all if want_open else panel._collapse_all
            button.click()
            return
        section = (
            panel.workflow_section(name.split(":", 1)[1])
            if name.startswith("workflow:")
            else panel._sections.get(name)
        )
        if section is None:
            logger.error("OPENCHEM_DRIVE: no section %r", step["section"])
            return
        section.set_expanded(want_open)

    def _do_properties_width_report(self, step: dict[str, Any]) -> None:
        """Say WHY the Properties list scrolls sideways, if it does.

        `{"do": "properties_width_report", "tag": "docking-open"}`. Logs the viewport
        width, how far the horizontal bar can move, and the minimum width each open
        workflow asks for, then that of each of its direct children -- the widest is
        the one to argue with. A shot shows a thin bar; it cannot name the row.
        """
        panel = self._window._property_panel
        area = panel._scroll_area
        tag = step.get("tag", "")
        logger.warning(
            "OPENCHEM_DRIVE: width_report %s | viewport %d | h-bar max %d | container min %d",
            tag,
            area.viewport().width(),
            area.horizontalScrollBar().maximum(),
            panel._sections_container.minimumSizeHint().width(),
        )
        for workflow_id, section in panel._workflows.items():
            if not section.is_expanded():
                continue
            body = section.content
            logger.warning(
                "OPENCHEM_DRIVE: width_report %s | workflow %s min %d (section %d)",
                tag, workflow_id, body.minimumSizeHint().width(), section.minimumSizeHint().width(),
            )
            inner = {"alignment": "_alignment_panel", "docking": "_docking_panel"}.get(workflow_id)
            target = getattr(self._window, inner, None) if inner else None
            layout = target.layout() if target is not None else None
            for index in range(layout.count() if layout is not None else 0):
                item = layout.itemAt(index)
                widget = item.widget()
                width = widget.minimumSizeHint().width() if widget is not None else item.minimumSize().width()
                kind = type(widget).__name__ if widget is not None else type(item).__name__
                logger.warning("OPENCHEM_DRIVE: width_report %s |    %s min %d", tag, kind, width)

    def _do_properties_height_report(self, step: dict[str, Any]) -> None:
        """Walk from a workflow's panel up to the scroll area, saying for each level how
        tall it IS against the minimum it ASKS for. A level shorter than its own minimum
        is the one the layout above squeezed -- the "starved ancestor" this panel's
        `_starved` helper names -- and the first one found going up is the one to fix.

        `{"do": "properties_height_report", "workflow": "alignment", "tag": "after"}`
        """
        workflow = str(step.get("workflow", "alignment"))
        target = {
            "alignment": getattr(self._window, "_alignment_panel", None),
            "docking": getattr(self._window, "_docking_panel", None),
        }.get(workflow)
        tag = step.get("tag", "")
        widget = target
        while widget is not None and widget is not self._window:
            hint = widget.minimumSizeHint()
            layout = widget.layout()
            logger.warning(
                "OPENCHEM_DRIVE: height_report %s | %-22s h=%4d  min=%4d  hint=%4d  minimumHeight=%d maxH=%d%s",
                tag, type(widget).__name__, widget.height(), hint.height(), widget.sizeHint().height(),
                widget.minimumHeight(), widget.maximumHeight(),
                "  STARVED" if widget.height() < hint.height() else "",
            )
            widget = widget.parentWidget()
        # The list's own items: how the height was SHARED OUT between them.
        layout = self._window._property_panel._sections_layout
        total_min = 0
        total_h = 0
        for index in range(layout.count()):
            item = layout.itemAt(index)
            w = item.widget()
            if w is None or w.isHidden():
                continue
            total_min += w.minimumSizeHint().height()
            total_h += w.height()
            if w.height() < 60 and w.minimumSizeHint().height() < 60:
                continue
            logger.warning(
                "OPENCHEM_DRIVE: height_report %s |   list item %-18s h=%4d min=%4d",
                tag, type(w).__name__, w.height(), w.minimumSizeHint().height(),
            )
        logger.warning(
            "OPENCHEM_DRIVE: height_report %s |   list items: sum of h=%d, sum of min=%d, layout min=%d",
            tag, total_h, total_min, layout.minimumSize().height(),
        )

    def _do_properties_grab(self, step: dict[str, Any]) -> None:
        """Save the WHOLE Properties list, at its full height, as one picture.

        `{"do": "properties_grab", "path": "..."}`. A window shot shows what fits the
        dock; this shows how tall the list really is, which is what comparing a section
        with its settings open against closed needs (the closed one is shorter, and a
        shot of the dock cannot say by how much). Widgets that render through a web view
        come out blank here, so it is for layout, not for pictures.
        """
        container = self._window._property_panel._sections_container
        pixmap = container.grab()
        path = Path(str(step["path"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        pixmap.save(str(path))
        logger.warning(
            "OPENCHEM_DRIVE: properties_grab %dx%d -> %s", pixmap.width(), pixmap.height(), path
        )

    def _home_problems(self, workflow_id: str, panel, wanted: str) -> list[str]:
        """What is wrong, if anything, with where a workflow's widget is.

        Reads the CONTAINERS, not the setting: the property panel's body must hold the very
        widget when the home is Properties, and the dock's scroll area must when it is the tab.
        A setting that said "tab" while the widget sat in Properties would pass a check of the
        setting alone.
        """
        window = self._window
        home = window._property_panel.workflow_home(workflow_id)
        spec = window._workflow_homes[workflow_id]
        problems: list[str] = []
        if home != wanted:
            problems.append(f"home is {home!r}, wanted {wanted!r}")
        in_body = window._property_panel.workflow_body(workflow_id).widget() is panel
        in_dock = spec.scroll.widget() is panel
        if wanted == "properties" and not (in_body and not in_dock):
            problems.append(f"widget placement: in Properties={in_body}, in its tab={in_dock}")
        if wanted == "tab" and not (in_dock and not in_body):
            problems.append(f"widget placement: in Properties={in_body}, in its tab={in_dock}")
        return problems

    def _do_workflow_move(self, step: dict[str, Any]) -> None:
        """Move a workflow between its tab and Properties by pressing the REAL button.

        `{"do": "workflow_move", "workflow": "docking", "to": "properties"}` presses "Move
        here" in the section; `"to": "tab"` presses "Move to its own tab". The buttons, not
        `_move_workflow`, for the reason `jobs_cancel` presses a button: the wiring is what
        is being exercised.
        """
        workflow = str(step.get("workflow", ""))
        wanted = str(step.get("to", ""))
        body = self._window._property_panel.workflow_body(workflow)
        if body is None or wanted not in ("properties", "tab"):
            logger.error("OPENCHEM_DRIVE: cannot move workflow %r to %r", workflow, wanted)
            return
        if body.home() == wanted:
            logger.warning("OPENCHEM_DRIVE: workflow %s is already in %s", workflow, wanted)
            return
        button = body._move_here if wanted == "properties" else body._move_to_tab
        button.click()
        logger.warning(
            "OPENCHEM_DRIVE: workflow %s moved to %s (home now %s)",
            workflow, wanted, self._window._property_panel.workflow_home(workflow),
        )

    def _do_workflow_group(self, step: dict[str, Any]) -> None:
        """Open or close one collapsible group INSIDE a workflow section.

        `{"do": "workflow_group", "workflow": "docking", "group": "search", "expanded": false}`

        Groups: alignment has `settings`; docking has `box`, `prep` and `search`. The
        closed group keeps a one-line summary of what it holds, which is what the
        shots taken with `"expanded": false` are for.
        """
        panels = {
            "alignment": getattr(self._window, "_alignment_panel", None),
            "docking": getattr(self._window, "_docking_panel", None),
        }
        groups = {
            ("alignment", "settings"): "settings_section",
            ("docking", "box"): "box_section",
            ("docking", "prep"): "prep_section",
            ("docking", "search"): "search_section",
        }
        workflow = str(step.get("workflow", ""))
        group = str(step.get("group", ""))
        attribute = groups.get((workflow, group))
        panel = panels.get(workflow)
        section = getattr(panel, attribute, None) if panel is not None and attribute else None
        if section is None:
            logger.error("OPENCHEM_DRIVE: no group %r in workflow %r", group, workflow)
            return
        section.set_expanded(bool(step.get("expanded", True)))
        logger.warning(
            "OPENCHEM_DRIVE: %s/%s expanded=%s summary=%r",
            workflow, group, section.is_expanded(), section.summary(),
        )

    def _do_goal_wizard(self, step: dict[str, Any]) -> None:
        """Open the goal wizard and press its REAL buttons.

        `{"do": "goal_wizard", "goal": "identity", "scope": "this", "press": "run_recommended",
        "expect": {"ran_all": ["elemental_analysis"], "status_contains": "Running"}}`

        `press` is `"run_recommended"` (page 1), `"run_all"` (every recommended calculator,
        which asks first; the harness answers that question), or `"customise"` followed by
        `"run"` with `untick` / `tick` naming calculators on the checklist, or absent to
        only open it. The buttons, not `_emit`, because the wiring from a button to the
        run to Properties is what is being proved. `expect.ran_all` reads the run the
        wizard emitted (`last_run`), `expect.parameters` is calculator id to the settings
        that run must carry, and `status_contains` is what the wizard said back. For
        `run_all` the status is the one Properties shows.
        """
        from openchem.ui.panels.property_panel import _SCOPE_ALL, _SCOPE_CHOSEN, _SCOPE_THIS

        wizard = self._window.show_goal_wizard(step.get("goal"))
        if "scope" in step:
            molecules = list(self._window._session.project.molecules)
            chosen = {molecules[i].uuid for i in step.get("chosen", []) if 0 <= i < len(molecules)}
            wizard.set_scope({"this": _SCOPE_THIS, "all": _SCOPE_ALL, "chosen": _SCOPE_CHOSEN}[step["scope"]], chosen)
        press = step.get("press")
        if press == "customise":
            wizard._customise_button.click()
        if press in ("customise", "run"):
            for calculator_id in step.get("untick", []):
                check = wizard._entry_checks.get(calculator_id)
                if check is not None:
                    check.setChecked(False)
            for calculator_id in step.get("tick", []):
                check = wizard._entry_checks.get(calculator_id)
                if check is not None:
                    check.setChecked(True)
        if press == "run_recommended":
            wizard._run_recommended_button.click()
        elif press == "run_all":
            wizard._run_all_button.click()
        elif press == "run":
            wizard._run_button.click()
        run = wizard.last_run
        panel_status = self._window._property_panel._batch_status.text()
        choice_lines = [
            f"{label.property('openchem_calculator_id')}={label.text()}"
            for label in wizard.findChildren(type(wizard._status), "goalChoiceSummary")
        ]
        logger.warning(
            "OPENCHEM_DRIVE: goal_wizard goal=%s page=%s run=%s parameters=%s status=%r panel=%r choices=%s",
            wizard.goal.goal_id, wizard._stack.currentIndex(),
            list(run.calculator_ids) if run is not None else None,
            dict(run.parameters) if run is not None else None,
            wizard._status.text(), panel_status, choice_lines,
        )
        expect = step.get("expect")
        if expect:
            problems = []
            ran = set(run.calculator_ids) if run is not None else set()
            for calculator_id in expect.get("ran_all", []):
                if calculator_id not in ran:
                    problems.append(f"{calculator_id} was not in the run ({sorted(ran)})")
            for calculator_id in expect.get("ran_none", []):
                if calculator_id in ran:
                    problems.append(f"{calculator_id} was in the run")
            if "parameters" in expect and run is not None:
                for calculator_id, wanted in expect["parameters"].items():
                    got = dict(run.parameters.get(calculator_id, {}))
                    for key, value in dict(wanted).items():
                        if got.get(key) != value:
                            problems.append(f"{calculator_id}.{key} is {got.get(key)!r}, expected {value!r}")
            said = panel_status if press == "run_all" else wizard._status.text()
            needle = expect.get("status_contains")
            if needle and needle not in said:
                problems.append(f"status {said!r} lacks {needle!r}")
            if expect.get("choice_contains"):
                blob = " ".join(choice_lines)
                if str(expect["choice_contains"]) not in blob:
                    problems.append(f"choices {blob!r} lack {expect['choice_contains']!r}")
            tag = str(step.get("tag", ""))
            if self._record_assertion("goal_wizard", tag, not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT goal_wizard ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT goal_wizard FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_lewis_pairing(self, step: dict[str, Any]) -> None:
        """Open the Lewis pairing window and press its REAL controls.

        `{"do": "lewis_pairing", "first": 0, "second": 1, "method": "B3LYP def2-SVP", "role": "acid",
        "press": "job:dscf_second", "expect": {"status": "partial", "jobs_to_do": 1, "panel_calc_type": "delta_scf"}}`

        `first` and `second` are positions in the project (as `select` takes them); `method`, `solvent` and `role`
        set the form's combos. `choose` is `{"slot": "second", "calc": "sp", "run": "<run id>"}` (or a list of them;
        `"run": "first_candidate"` takes the newest the window offers), the "Use this run" answer to an ambiguity. `press` is `"keep"` (the REAL Keep button) or `"job:<step id>"` (the REAL
        button of a job row, which asks the window for the Quantum Chemistry panel and starts nothing).

        The window, not `RecipeService`, because the wiring from the window to the service, the panel and the
        project is what is being proved. `expect` reads what is on screen (`status`, `headline_starts`,
        `jobs_to_do`, `jobs_done`, `choices`, `has_result`, `result_contains`, `kept`, `keep_enabled`), the
        project (`recorded_runs`) and where a job press went (`panel_shown`, `panel_calc_type`, `panel_method`,
        `panel_molecule`: a position in the project).
        """
        molecules = list(self._window._session.project.molecules)

        def uuid_at(key: str) -> str | None:
            index = step.get(key)
            if index is None or not -len(molecules) <= index < len(molecules):
                return None
            return molecules[index].uuid

        dialog = self._window.show_lewis_pairing(uuid_at("first"), uuid_at("second"))
        if any(key in step for key in ("method", "solvent", "role")):
            dialog.set_parameters(method_basis=step.get("method"), solvent=step.get("solvent"), role=step.get("role"))
        choose = step.get("choose")
        for item in [choose] if isinstance(choose, dict) else choose or []:
            run_id = item["run"]
            if run_id == "first_candidate":
                # A real run id is not known when a script is written; the window offers its candidates newest first.
                run_id = next(
                    (c["candidates"][0] for c in dialog.snapshot()["choices"]
                     if c["slot"] == item["slot"] and c["calc"] == item["calc"]),
                    None,
                )
                if run_id is None:
                    logger.error("OPENCHEM_DRIVE: lewis_pairing -- no choice is offered for %s %s", item["slot"], item["calc"])
                    continue
            dialog.choose_run(item["slot"], item["calc"], run_id)
        press = str(step.get("press") or "")
        pressed: bool | None = None
        if press == "keep":
            pressed = dialog.press_keep()
        elif press.startswith("job:"):
            pressed = dialog.press_job(press[4:])
        snapshot = dialog.snapshot()
        jobs = snapshot["jobs"]
        logger.warning(
            "OPENCHEM_DRIVE: lewis_pairing status=%s | %s | jobs %s | choices %d | result=%s kept=%s pressed=%s",
            snapshot["status"], snapshot["headline"][:90],
            ", ".join(f"{j['step']}={j['state']}" for j in jobs), len(snapshot["choices"]),
            snapshot["has_result"], snapshot["kept"], pressed,
        )
        for line in snapshot["result_lines"][:14]:
            logger.warning("OPENCHEM_DRIVE: lewis_pairing | %s", line[:150])
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        wanted = {
            "status": snapshot["status"],
            "jobs_to_do": sum(1 for j in jobs if j["state"] != "completed"),
            "jobs_done": sum(1 for j in jobs if j["state"] == "completed"),
            "choices": len(snapshot["choices"]),
            "has_result": snapshot["has_result"],
            "kept": snapshot["kept"],
            "keep_enabled": snapshot["keep_enabled"],
            "recorded_runs": len(self._window._services.result_store_service.recipe_runs.all_runs()),
        }
        for key, actual in wanted.items():
            if key in expect and expect[key] != actual:
                problems.append(f"{key} is {actual!r}, expected {expect[key]!r}")
        prefix = expect.get("headline_starts")
        if prefix and not snapshot["headline"].startswith(prefix):
            problems.append(f"headline {snapshot['headline'][:60]!r} does not start {prefix!r}")
        text = "\n".join(snapshot["result_lines"])
        for needle in expect.get("result_contains", []):
            if needle not in text:
                problems.append(f"the answer lacks {needle!r}")
        if "pressed" in expect and expect["pressed"] != pressed:
            problems.append(f"pressed is {pressed!r}, expected {expect['pressed']!r}")
        panel = self._window._quantum_chemistry_panel
        if "panel_shown" in expect:
            dock = self._window._dock_by_panel_id(expect["panel_shown"])
            if dock is None or dock.isHidden():
                problems.append(f"the {expect['panel_shown']} panel is not showing")
        if "panel_calc_type" in expect:
            from openchem.chem.orca_engine import CALC_TYPE_LABELS

            actual = CALC_TYPE_LABELS.get(panel._calc_type_combo.currentText())
            if actual != expect["panel_calc_type"]:
                problems.append(f"the panel's calculation is {actual!r}, expected {expect['panel_calc_type']!r}")
        if "panel_method" in expect and panel._method_combo.currentText() != expect["panel_method"]:
            problems.append(f"the panel's method is {panel._method_combo.currentText()!r}")
        if "panel_molecule" in expect:
            wanted_uuid = molecules[expect["panel_molecule"]].uuid
            if panel._molecule_combo.currentData() != wanted_uuid:
                problems.append("the panel is on another molecule")
        tag = str(step.get("tag", ""))
        if self._record_assertion("lewis_pairing", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT lewis_pairing ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT lewis_pairing FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_salt_composition(self, step: dict[str, Any]) -> None:
        """Open the salt-composition window and read what it shows.

        `{"do": "salt_composition", "first": 0, "second": 1, "mode": "neutrals",
        "expect": {"headline_contains": "1 : 1", "disclaimer": true}}`
        """
        molecules = list(self._window._session.project.molecules)

        def uuid_at(key: str) -> str | None:
            index = step.get(key)
            if index is None or not -len(molecules) <= index < len(molecules):
                return None
            return molecules[index].uuid

        dialog = self._window.show_salt_composition(uuid_at("first"), uuid_at("second"))
        if step.get("mode"):
            dialog.set_mode(str(step["mode"]))
        snapshot = dialog.snapshot()
        logger.warning(
            "OPENCHEM_DRIVE: salt_composition mode=%s | %s",
            snapshot["mode"], str(snapshot["headline"])[:120],
        )
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        headline = str(snapshot["headline"])
        body = str(snapshot["body"])
        if "headline_contains" in expect and str(expect["headline_contains"]) not in headline:
            problems.append(f"headline {headline!r} lacks {expect['headline_contains']!r}")
        if "body_contains" in expect and str(expect["body_contains"]) not in body:
            problems.append(f"body lacks {expect['body_contains']!r}")
        if expect.get("disclaimer") and snapshot["disclaimer"] not in body:
            problems.append("disclaimer missing from the body")
        if "charge_valid" in expect and snapshot["charge_valid"] != expect["charge_valid"]:
            problems.append(f"charge_valid {snapshot['charge_valid']!r} != {expect['charge_valid']!r}")
        if "mode" in expect and snapshot["mode"] != expect["mode"]:
            problems.append(f"mode {snapshot['mode']!r} != {expect['mode']!r}")
        tag = str(step.get("tag", ""))
        if self._record_assertion("salt_composition", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT salt_composition ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT salt_composition FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_recipe_results(self, step: dict[str, Any]) -> None:
        """What the Results reader holds of the recipe answers kept in the project, for the SELECTED molecule.

        `{"do": "recipe_results", "focus": true, "expect": {"entries": 1, "stale": 0, "title_contains": ["BH3 + CO"],
        "marked_stale_in_list": false, "summary_contains": ["was edited"], "facts_contain": ["Frontier orbital gap"],
        "note_contains": [], "kept_runs": 1, "stored_as_results": 0}}`

        The READER, not the service: the wiring from a kept run through the panel to the reader is what is proved, and
        so is the reader's own staleness mark and the sentence it prints above the facts. `focus` focuses the first
        entry (what a person does by choosing it in the list), which is what makes the summary line and the fact rows
        the ones on screen; it is also what a `shot` of `results_reader` then shows. `stored_as_results` counts the
        entries of the same recipe in the session result store, which the design says must be none: a recipe answer is
        never also a result.
        """
        from openchem.domain.recipe_answer import RecipeAnswer
        from openchem.domain.recipe_catalogue import SHIPPED_RECIPES
        from openchem.ui.widgets.results_view import STALE_MARK

        reader = self._window._results_view
        merged = reader.merged()
        answers = [r for r in merged.reports if isinstance(r, RecipeAnswer)]
        if answers and step.get("focus"):
            # Where a person would read it: the reader is put somewhere it can be seen before it is focused.
            self._window.reveal_results()
            reader.set_focus(answers[0].report_id)
        first = answers[0] if answers else None
        listed = [reader._focus_box.itemText(i) for i in range(reader._focus_box.count())]
        summary = reader._view.summary_text() if first is not None and reader.focus() == first.report_id else ""
        facts = [f"{f.label}: {f.display_value}" for f in first.facts] if first is not None else []
        molecule = reader.molecule_uuid()
        store_service = self._window._services.result_store_service
        recipe_ids = {recipe.recipe_id for recipe in SHIPPED_RECIPES}
        stored = [
            r for r in store_service.store.all_results(molecule)
            if any(recipe_id in str(getattr(r.identity, "calculator_id", "")) for recipe_id in recipe_ids)
        ] if molecule else []
        logger.warning(
            "OPENCHEM_DRIVE: recipe_results molecule=%s entries=%d stale=%d | %s | marked=%s | summary=%s",
            molecule[:8], len(answers), sum(1 for a in answers if merged.is_stale(a)),
            "; ".join(a.name for a in answers), [t for t in listed if STALE_MARK in t], summary[:200],
        )
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        wanted = {
            "entries": len(answers),
            "stale": sum(1 for a in answers if merged.is_stale(a)),
            "kept_runs": len(store_service.recipe_runs.all_runs()),
            "stored_as_results": len(stored),
            "marked_stale_in_list": any(STALE_MARK in t and "Lewis pairing" in t for t in listed),
        }
        for key, actual in wanted.items():
            if key in expect and expect[key] != actual:
                problems.append(f"{key} is {actual!r}, expected {expect[key]!r}")
        for needle in expect.get("title_contains", []):
            if not any(needle in a.name for a in answers):
                problems.append(f"no entry is titled with {needle!r} (have {[a.name for a in answers]})")
        for needle in expect.get("note_contains", []):
            if first is None or needle not in first.stale_note:
                problems.append(f"the stale note lacks {needle!r}")
        for needle in expect.get("summary_contains", []):
            if needle not in summary:
                problems.append(f"the line above the facts lacks {needle!r} (it reads {summary[:120]!r})")
        for needle in expect.get("summary_absent", []):
            if needle in summary:
                problems.append(f"the line above the facts contains {needle!r}, which was ruled out")
        for needle in expect.get("facts_contain", []):
            if not any(needle in fact for fact in facts):
                problems.append(f"no fact contains {needle!r}")
        tag = str(step.get("tag", ""))
        if self._record_assertion("recipe_results", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT recipe_results ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT recipe_results FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    # -- derived scores ------------------------------------------------------------------------------------------
    # A score is defined through `ScoreService` (the call the definition dialog will make) and read through the Results
    # reader (what a person sees): the wiring between them is what is proved, not either end.

    def _do_score_define(self, step: dict[str, Any]) -> None:
        """`{"do": "score_define", "label": "Window blend", "formula": "ramp(psa, 140, 60)", "result_unit": "1",
        "inputs": [["psa", "descriptor:tpsa"]], "constants": [{"name": "hi", "value": 140, "unit": "Å^2"}], "defaults": [["logp", 3.5]],
        "tag": "x", "expect": {"made": true}}`

        Makes a score in the open project, or logs why not. `expect`: `made` (true/false) and, for a refusal, `problem`
        (the `Problem` code) and `message_contains`; a refused definition must leave the project's scores as they were.
        """
        from openchem.domain.score_constants import Constant
        from openchem.domain.score_formula import FormulaError

        service = self._window._services.score_service
        before = len(service.store)
        constants = [Constant(c["name"], c["value"], c["unit"]) for c in step.get("constants", [])]
        made, refusal = None, None
        try:
            made = service.create(
                label=step["label"], formula=step["formula"], result_unit=step.get("result_unit", "1"),
                inputs=[tuple(pair) for pair in step["inputs"]], constants=constants,
                defaults=[tuple(pair) for pair in step.get("defaults", [])],
                owner=step.get("owner", ""), note=step.get("note", ""),
            )
        except FormulaError as exc:
            refusal = exc
        except ValueError as exc:
            logger.error("OPENCHEM_DRIVE: score_define could not make a score: %s", exc)
            return
        logger.warning(
            "OPENCHEM_DRIVE: score_define %s -> %s | scores in the project: %d",
            step["label"], made.score_id if made else f"refused [{refusal.problem.value}] {refusal.message[:160]}", len(service.store),
        )
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        if "made" in expect and expect["made"] != (made is not None):
            problems.append(f"made is {made is not None!r}, expected {expect['made']!r}")
        if refusal is not None:
            if "problem" in expect and expect["problem"] != refusal.problem.value:
                problems.append(f"problem is {refusal.problem.value!r}, expected {expect['problem']!r}")
            for needle in expect.get("message_contains", []):
                if needle not in refusal.message:
                    problems.append(f"the message lacks {needle!r} (it reads {refusal.message[:120]!r})")
            if len(service.store) != before:
                problems.append("a refused definition changed the project's scores")
        tag = str(step.get("tag", ""))
        if self._record_assertion("score_define", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT score_define ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT score_define FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_score_results(self, step: dict[str, Any]) -> None:
        """What the Results reader holds of the user-defined scores, for the SELECTED molecule.

        `{"do": "score_results", "focus": true, "which": "part of a label", "expect": {"entries": 1, "has_value": true, "value_between": [0, 1],
        "title_contains": ["(user-defined, unvalidated)"], "summary_contains": [], "facts_contain": [],
        "evidence_contains": ["Formula:"], "evidence_excludes": [], "reason_contains": [], "stored_as_results": 0, "defaulted": ["ob"],
        "differs_from": "before", "same_as": "before"}, "remember": "before"}`

        `remember` keeps this step's value under a name, and a later step's `differs_from` / `same_as` compares its own value with it: how a script says "the score MOVED when the geometry
        changed" and "undo put it back" without writing down a number the application computes.

        The READER, not the service. `focus` focuses the first score (what a person does by choosing it in the list), which
        is what makes the line above the facts and the fact rows the ones on screen, and what a `shot` of `results_reader`
        then shows. `stored_as_results` counts the score's id among the session's stored results, which must be none.
        """
        from openchem.domain.score_answer import ScoreAnswer

        reader = self._window._results_view
        merged = reader.merged()
        answers = [r for r in merged.reports if isinstance(r, ScoreAnswer)]
        which = [a for a in answers if step.get("which", "") in a.name]
        first = which[0] if which else (answers[0] if answers else None)
        if first is not None and step.get("focus"):
            self._window.reveal_results()
            reader.set_focus(first.report_id)
        listed = [reader._focus_box.itemText(i) for i in range(reader._focus_box.count())]
        summary = reader._view.summary_text() if first is not None and reader.focus() == first.report_id else ""
        facts = [f"{f.label}: {f.display_value}" for f in first.facts] if first is not None else []
        evidence = [line for f in first.facts for line in f.evidence] + list(first.limitations) if first is not None else []
        molecule = reader.molecule_uuid()
        stored = [
            r for r in self._window._services.result_store_service.store.all_results(molecule)
            if str(getattr(r.identity, "result_id", "")).startswith(("score:", "user."))
        ] if molecule else []
        value = first.facts[0].value if first is not None and first.facts else None
        logger.warning(
            "OPENCHEM_DRIVE: score_results molecule=%s entries=%d | %s | value=%s | refused=%s | summary=%s",
            molecule[:8], len(answers), "; ".join(a.name for a in answers), value,
            (first.error or "")[:160] if first is not None and not first.facts else "", summary[:200],
        )
        remembered = self.__dict__.setdefault("_remembered_scores", {})
        if step.get("remember") and value is not None:
            remembered[str(step["remember"])] = float(value)
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        wanted = {"entries": len(answers), "stored_as_results": len(stored), "has_value": value is not None}
        for key, actual in wanted.items():
            if key in expect and expect[key] != actual:
                problems.append(f"{key} is {actual!r}, expected {expect[key]!r}")
        if "value_between" in expect:
            low, high = expect["value_between"]
            if value is None or not (low <= value <= high):
                problems.append(f"the value is {value!r}, expected between {low} and {high}")
        for needle in expect.get("title_contains", []):
            if not any(needle in a.name for a in answers):
                problems.append(f"no entry is titled with {needle!r} (have {[a.name for a in answers]})")
        for needle in expect.get("listed", []):
            if not any(needle in text for text in listed):
                problems.append(f"the list of results lacks {needle!r} (it holds {listed})")
        for needle in expect.get("summary_contains", []):
            if needle not in summary:
                problems.append(f"the line above the facts lacks {needle!r} (it reads {summary[:120]!r})")
        for needle in expect.get("facts_contain", []):
            if not any(needle in fact for fact in facts):
                problems.append(f"no fact contains {needle!r} (have {facts})")
        for needle in expect.get("evidence_contains", []):
            if not any(needle in line for line in evidence):
                problems.append(f"no evidence line contains {needle!r}")
        for needle in expect.get("evidence_excludes", []):
            if any(needle in line for line in evidence):
                problems.append(f"an evidence line contains {needle!r}, which it must not")
        for needle in expect.get("reason_contains", []):
            if first is None or needle not in (first.error or ""):
                problems.append(f"the reason lacks {needle!r} (it reads {(first.error if first else None)!r})")
        for key, same in (("differs_from", False), ("same_as", True)):
            if key in expect:
                other = remembered.get(str(expect[key]))
                if other is None or value is None:
                    problems.append(f"{key} {expect[key]!r}: nothing was remembered under that name, or this step has no value")
                elif (abs(value - other) <= 1e-9 * max(1.0, abs(other))) is not same:
                    problems.append(f"the value {value!r} {'differs from' if same else 'equals'} the remembered {expect[key]!r} ({other!r}), expected the opposite")
        if "defaulted" in expect:
            used = list(first.provenance.parameters.get("defaulted", [])) if first is not None and first.provenance is not None else None
            if used != list(expect["defaulted"]):
                problems.append(f"the inputs that used a default are {used!r}, expected {list(expect['defaulted'])!r}")
        tag = str(step.get("tag", ""))
        if self._record_assertion("score_results", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT score_results ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT score_results FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_score_dialog(self, step: dict[str, Any]) -> None:
        """The Derived Scores window, driven through its REAL controls (the Tools menu's own opener, the Add buttons, the line edits, Save).

        `{"do": "score_dialog", "new": true, "fill": {"label": "Window blend", "formula": "ramp(psa, 140, 60)", "result_unit": "1",
        "inputs": [["psa", "descriptor:tpsa"]], "constants": [{"name": "hi", "value": "140", "unit": "Å^2"}], "owner": "", "note": ""},
        "choose": "Window blend", "press": "save", "confirm": "yes", "tag": "x", "expect": {"ok": true, "save_enabled": true}}`

        Every part is optional and runs in this order: `new` presses New score; `choose` picks the list entry whose text starts with it; `fill` replaces the form
        (it presses Remove on each row, Add on each new one, and types into the edits, so the window checks after every keystroke as it does for a person); `press`
        is `"save"`, `"revert"`, `"delete"` or `"new"` (the REAL button, and nothing happens when it is disabled, which is logged). `confirm` is the answer to the
        window's "discard changes?" and "delete?" questions (`yes` or `no`; the question is otherwise a modal nobody can answer).

        `expect` reads what the window shows and the project: `ok`, `where`, `message_contains`, `works_out`, `pointer_column` (the formula's caret), `marked`
        (the fields outlined: label, formula, unit, inputs, constants), `preview_contains`, `save_enabled`, `revert_enabled`, `delete_enabled`, `dirty`,
        `scores` (the list, exactly), `current` (the score shown, by label), `stored` (definitions in the project), `project_unsaved`, `results_listed` (the Results
        reader's list has these), `n_inputs`, `n_constants`, `asked` (the questions put to the person) and `shown_as_contains`.
        """
        from PySide6.QtWidgets import QApplication, QMessageBox

        window = self._window
        # Never activated: a person typing in another window would otherwise have the keys land in this one's Name field (see `MainWindow.show_scores`).
        dialog = window.show_scores(activate=False)
        if dialog.dirty:
            # What a step starts from, so a question nobody expected ("discard unsaved changes?") can be traced to the form's state.
            logger.warning("OPENCHEM_DRIVE: score_dialog starts DIRTY: draft=%r saved=%r", dialog.draft(), dialog._saved)
        answers = {"yes": QMessageBox.StandardButton.Yes, "no": QMessageBox.StandardButton.No}
        real_question = QMessageBox.question
        asked: list[str] = []

        def answer(_parent, title, _text, *_args, **_kwargs):
            asked.append(str(title))
            return answers[str(step.get("confirm", "no"))]

        QMessageBox.question = staticmethod(answer)
        try:
            if step.get("new"):
                dialog._new.click()
            if "choose" in step:
                rows = [dialog._list.item(i).text() for i in range(dialog._list.count())]
                wanted = next((i for i, text in enumerate(rows) if text.startswith(str(step["choose"]))), None)
                if wanted is None:
                    logger.error("OPENCHEM_DRIVE: score_dialog has no list entry starting %r (it lists %s)", step["choose"], rows)
                else:
                    dialog._list.setCurrentRow(wanted)
            if "fill" in step:
                self._fill_score_form(dialog, step["fill"])
            press = step.get("press")
            if press:
                button = {"save": dialog._save, "revert": dialog._revert, "delete": dialog._delete, "new": dialog._new}.get(str(press))
                if button is None:
                    logger.error("OPENCHEM_DRIVE: score_dialog cannot press %r", press)
                elif not button.isEnabled():
                    logger.warning("OPENCHEM_DRIVE: score_dialog %s is DISABLED, so nothing was pressed", press)
                else:
                    button.click()
        finally:
            QMessageBox.question = real_question
        for _ in range(4):
            QApplication.processEvents()
        snap = dialog.snapshot()
        marks = {
            "label": dialog._label, "formula": dialog._formula, "unit": dialog._unit, "owner": dialog._owner,
            "inputs": dialog._inputs_host, "constants": dialog._constants_host,
        }
        marked = sorted(name for name, widget in marks.items() if "border" in widget.styleSheet())
        shown = next((d.display_label for d in window._services.score_service.store.definitions() if d.score_id == snap["current"]), None)
        logger.warning(
            "OPENCHEM_DRIVE: score_dialog ok=%s where=%s | %s | works_out=%s | preview=%s | save=%s revert=%s delete=%s dirty=%s | scores=%s | asked=%s | active=%s",
            snap["ok"], snap["where"] or "-", snap["message"][:200], snap["works_out"], snap["preview"][:160],
            snap["save_enabled"], snap["revert_enabled"], snap["delete_enabled"], snap["dirty"], snap["scores"], asked,
            type(QApplication.activeWindow()).__name__,
        )
        if snap["dirty"] and step.get("press") in ("save", "revert"):
            # A form that is still unsaved after the button that makes it clean: what each side holds, so the one intermittent failure of this step can be traced.
            logger.warning("OPENCHEM_DRIVE: score_dialog ends DIRTY after %s: draft=%r saved=%r current=%r", step["press"], dialog.draft(), dialog._saved, dialog.current_score_id())
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        results_box = window._results_view._focus_box
        results = [results_box.itemText(i) for i in range(results_box.count())]
        wanted_values = {
            "ok": snap["ok"], "where": snap["where"], "works_out": snap["works_out"], "marked": marked, "save_enabled": snap["save_enabled"],
            "revert_enabled": snap["revert_enabled"], "delete_enabled": snap["delete_enabled"], "dirty": snap["dirty"], "scores": snap["scores"],
            "current": shown, "stored": len(window._services.score_service.store), "project_unsaved": window._session.is_dirty,
            "pointer_column": snap["caret"], "n_inputs": len(snap["draft"].inputs),
            "n_constants": len(snap["draft"].constants), "asked": asked,
        }
        for key, actual in wanted_values.items():
            if key in expect and expect[key] != actual:
                problems.append(f"{key} is {actual!r}, expected {expect[key]!r}")
        for key, haystack in (
            ("message_contains", snap["message"]), ("preview_contains", snap["preview"]), ("shown_as_contains", snap["shown_as"]),
        ):
            for needle in expect.get(key, []):
                if needle not in haystack:
                    problems.append(f"{key}: {needle!r} is not in {haystack[:140]!r}")
        for needle in expect.get("results_listed", []):
            if not any(needle in text for text in results):
                problems.append(f"the Results list lacks {needle!r} (it holds {results})")
        tag = str(step.get("tag", ""))
        if self._record_assertion("score_dialog", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT score_dialog ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT score_dialog FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_template_library(self, step: dict[str, Any]) -> None:
        """The Template Library window, driven through its real controls.

        `{"do": "template_library", "category": "Rings", "entry": "Pyridine", "press": "insert",
        "expect": {"inserted": true, "smiles_contains": ".", "undo_delta": 1}}`

        `search` types into the global filter. `category` / `entry` pick tree leaves /
        list rows by
        substring. `press` is `insert`, `save`, or `remove`. `name` is the My Templates
        name (skips the modal). `shot` takes `"widget": "template_library"`.
        """
        import time

        from PySide6.QtWidgets import QApplication

        window = self._window
        dialog = window.show_template_library(activate=False)
        # The dialog is reused. A previous step's filter would otherwise
        # hide every shipped entry (measured: insert-on-cyclohexane listed []).
        if "search" in step:
            dialog._search.setText(str(step["search"]))
        else:
            dialog._search.clear()
        QApplication.processEvents()
        if "category" in step:
            wanted = str(step["category"]).casefold()
            rows: list[str] = []
            match = None

            def _walk(item) -> None:
                nonlocal match
                text = item.text(0)
                rows.append(text)
                category_id = item.data(0, Qt.ItemDataRole.UserRole)
                if category_id and wanted in text.casefold() and match is None:
                    match = item
                for child in range(item.childCount()):
                    _walk(item.child(child))

            tree = dialog._categories
            for index in range(tree.topLevelItemCount()):
                _walk(tree.topLevelItem(index))
            if match is None:
                logger.error("OPENCHEM_DRIVE: template_library has no category %r (it lists %s)", step["category"], rows)
            else:
                tree.setCurrentItem(match)
            QApplication.processEvents()
        if "entry" in step:
            wanted = str(step["entry"]).casefold()
            rows = [dialog._templates.item(i).text() for i in range(dialog._templates.count())]
            index = next((i for i, text in enumerate(rows) if wanted in text.casefold()), None)
            if index is None:
                logger.error("OPENCHEM_DRIVE: template_library has no entry %r (it lists %s)", step["entry"], rows)
            else:
                dialog._templates.setCurrentRow(index)
        molecule = window._current_molecule()
        before_undo = window._undo_stack.count()
        before_smiles = molecule.canonical_smiles if molecule is not None else ""
        if "atom" in step:
            atom = int(step["atom"])
            editor = window._editor
            editor._echo_select = True
            editor._selected_atom = atom
            editor._selected_epoch = editor._structure_epoch
            editor._backend.select_atoms([atom])
            QApplication.processEvents()
        press = step.get("press")
        if press == "save":
            dialog._name_for_save = str(step.get("name", "Driven template"))
            dialog._save.click()
            wanted_name = dialog._name_for_save or str(step.get("name", "Driven template"))
            deadline = time.monotonic() + 8.0
            while time.monotonic() < deadline:
                QApplication.processEvents()
                names = [entry.name for entry in dialog._store.entries()]
                if wanted_name in names or dialog._status.text().startswith("Saved "):
                    break
                time.sleep(0.05)
        elif press == "remove":
            dialog._remove.click()
            deadline = time.monotonic() + 8.0
            gone = str(step.get("search") or step.get("name") or "")
            while time.monotonic() < deadline:
                QApplication.processEvents()
                names = [entry.name for entry in dialog._store.entries()]
                if not gone or gone not in names:
                    break
                time.sleep(0.05)
        elif press == "pin":
            dialog._pin.click()
            QApplication.processEvents()
            window._on_pins_changed()
        elif press == "insert":
            dialog._status.clear()
            dialog._insert.click()
            deadline = time.monotonic() + 8.0
            while time.monotonic() < deadline:
                QApplication.processEvents()
                if dialog._status.text() in ("Inserted.",) or (
                    dialog._status.text() and dialog._status.text() != "Inserted." and not dialog._insert.isEnabled()
                ):
                    if dialog._status.text() == "Inserted.":
                        break
                if molecule is not None and molecule.canonical_smiles != before_smiles:
                    break
                time.sleep(0.05)
            leftover = time.monotonic() + 1.0
            while time.monotonic() < leftover:
                QApplication.processEvents()
                time.sleep(0.05)
        for _ in range(8):
            QApplication.processEvents()
        molecule = window._current_molecule()
        smiles = molecule.canonical_smiles if molecule is not None else ""
        undo = window._undo_stack.count()
        names = [entry.name for entry in dialog._store.entries()]
        status = dialog._status.text()
        logger.warning(
            "OPENCHEM_DRIVE: template_library press=%s status=%r smiles=%s undo=%s->%s my_templates=%s",
            press, status, smiles, before_undo, undo, names,
        )
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        if "smiles_equals" in expect and smiles != expect["smiles_equals"]:
            problems.append(f"smiles is {smiles!r}, expected {expect['smiles_equals']!r}")
        for needle in expect.get("smiles_contains", []) if isinstance(expect.get("smiles_contains"), list) else (
            [expect["smiles_contains"]] if "smiles_contains" in expect else []
        ):
            if needle not in (smiles or ""):
                problems.append(f"{needle!r} is not in {smiles!r}")
        if "undo_delta" in expect and undo - before_undo != int(expect["undo_delta"]):
            problems.append(f"undo {before_undo}->{undo}, expected delta {expect['undo_delta']}")
        if "status" in expect and expect["status"] not in status:
            problems.append(f"status {status!r} does not contain {expect['status']!r}")
        if "my_templates_contains" in expect and expect["my_templates_contains"] not in names:
            problems.append(f"My Templates lacks {expect['my_templates_contains']!r} (has {names})")
        if "redo_enabled" in expect and window._undo_stack.canRedo() is not bool(expect["redo_enabled"]):
            problems.append(
                f"Redo is {'enabled' if window._undo_stack.canRedo() else 'disabled'}, "
                f"expected {expect['redo_enabled']!r}"
            )
        if expect.get("inserted") is True and (press == "insert") and smiles == before_smiles:
            problems.append("insert did not change the molecule")
        if expect.get("inserted") is False and smiles != before_smiles:
            problems.append("insert changed the molecule")
        if "pinned_ids" in expect and tuple(dialog._pins.ids()) != tuple(expect["pinned_ids"]):
            problems.append(f"pins {dialog._pins.ids()!r}, expected {tuple(expect['pinned_ids'])!r}")
        if "toolbar_visible" in expect:
            visible = bool(window._pinned_toolbar.isVisible())
            if visible is not bool(expect["toolbar_visible"]):
                problems.append(
                    f"pinned toolbar visible={visible}, expected {expect['toolbar_visible']!r}"
                )
        if "pin_enabled" in expect and dialog._pin.isEnabled() is not bool(expect["pin_enabled"]):
            problems.append(
                f"pin enabled={dialog._pin.isEnabled()}, expected {expect['pin_enabled']!r}"
            )
        tag = str(step.get("tag", ""))
        if self._record_assertion("template_library", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT template_library ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT template_library FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_pinned_template(self, step: dict[str, Any]) -> None:
        """Insert from the pinned-category toolbar through the same template path.

        `{"do": "pinned_template", "category": "Rings", "entry": "Benzene",
        "expect": {"inserted": true, "undo_delta": 1}}`
        """
        import time

        from PySide6.QtWidgets import QApplication

        window = self._window
        window._sync_pinned_toolbar()
        QApplication.processEvents()
        bar = window._pinned_toolbar
        wanted_cat = str(step.get("category", "")).casefold()
        wanted_entry = str(step.get("entry", "")).casefold()
        button = next((item for item in bar._buttons if wanted_cat in item.text().casefold()), None)
        if button is None:
            logger.error(
                "OPENCHEM_DRIVE: pinned_template has no category %r (buttons %s)",
                step.get("category"),
                [item.text() for item in bar._buttons],
            )
            return
        action = next(
            (item for item in button.menu().actions() if wanted_entry in item.text().casefold()),
            None,
        )
        if action is None:
            logger.error(
                "OPENCHEM_DRIVE: pinned_template has no entry %r (menu %s)",
                step.get("entry"),
                [item.text() for item in button.menu().actions()],
            )
            return
        molecule = window._current_molecule()
        before_undo = window._undo_stack.count()
        before_smiles = molecule.canonical_smiles if molecule is not None else ""
        if "atom" in step:
            atom = int(step["atom"])
            editor = window._editor
            editor._echo_select = True
            editor._selected_atom = atom
            editor._selected_epoch = editor._structure_epoch
            editor._backend.select_atoms([atom])
            QApplication.processEvents()
        action.trigger()
        deadline = time.monotonic() + 8.0
        while time.monotonic() < deadline:
            QApplication.processEvents()
            molecule = window._current_molecule()
            smiles = molecule.canonical_smiles if molecule is not None else ""
            if smiles != before_smiles:
                break
            time.sleep(0.05)
        molecule = window._current_molecule()
        smiles = molecule.canonical_smiles if molecule is not None else ""
        undo = window._undo_stack.count()
        logger.warning(
            "OPENCHEM_DRIVE: pinned_template smiles=%s undo=%s->%s",
            smiles, before_undo, undo,
        )
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        if "smiles_equals" in expect and smiles != expect["smiles_equals"]:
            problems.append(f"smiles is {smiles!r}, expected {expect['smiles_equals']!r}")
        if "smiles_contains" in expect and expect["smiles_contains"] not in (smiles or ""):
            problems.append(f"{expect['smiles_contains']!r} is not in {smiles!r}")
        if "undo_delta" in expect and undo - before_undo != int(expect["undo_delta"]):
            problems.append(f"undo {before_undo}->{undo}, expected delta {expect['undo_delta']}")
        if expect.get("inserted") is True and smiles == before_smiles:
            problems.append("insert did not change the molecule")
        tag = str(step.get("tag", ""))
        if self._record_assertion("pinned_template", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT pinned_template ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT pinned_template FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_attach_fragment(self, step: dict[str, Any]) -> None:
        """Fuse a one-dummy fixture at a selected molfile atom.

        `{"do": "attach_fragment", "atom": 0, "path": "tests/fixtures/ketcher/methyl_fragment.mol",
        "expect": {"smiles_equals": "Cc1ccccc1", "undo_delta": 1}}`
        """
        import time
        from pathlib import Path

        from PySide6.QtWidgets import QApplication

        window = self._window
        editor = window._editor
        atom = int(step.get("atom", 0))
        path = Path(str(step.get("path", "")))
        if not path.is_file():
            logger.error("OPENCHEM_DRIVE: attach_fragment has no file %s", path)
            return
        editor._echo_select = True
        editor._selected_atom = atom
        editor._selected_epoch = editor._structure_epoch
        editor._backend.select_atoms([atom])
        QApplication.processEvents()
        molecule = window._current_molecule()
        before_undo = window._undo_stack.count()
        before_smiles = molecule.canonical_smiles if molecule is not None else ""
        done: list[str | None] = []
        editor.attach_fragment_molblock(
            path.read_text(encoding="utf-8"),
            lambda error: done.append(error),
        )
        deadline = time.monotonic() + 8.0
        while time.monotonic() < deadline:
            QApplication.processEvents()
            molecule = window._current_molecule()
            smiles = molecule.canonical_smiles if molecule is not None else ""
            if done and (
                done[0]
                or (
                    smiles != before_smiles
                    and window._undo_stack.count() != before_undo
                )
            ):
                break
            time.sleep(0.05)
        molecule = window._current_molecule()
        smiles = molecule.canonical_smiles if molecule is not None else ""
        undo = window._undo_stack.count()
        error = done[0] if done else "attach did not finish"
        logger.warning(
            "OPENCHEM_DRIVE: attach_fragment smiles=%s undo=%s->%s error=%s",
            smiles, before_undo, undo, error,
        )
        expect = step.get("expect") or {}
        problems: list[str] = []
        if error:
            problems.append(f"error {error!r}")
        if "smiles_equals" in expect and smiles != expect["smiles_equals"]:
            problems.append(f"smiles is {smiles!r}, expected {expect['smiles_equals']!r}")
        if "smiles_contains" in expect and expect["smiles_contains"] not in (smiles or ""):
            problems.append(f"{expect['smiles_contains']!r} is not in {smiles!r}")
        if "undo_delta" in expect and undo - before_undo != int(expect["undo_delta"]):
            problems.append(f"undo {before_undo}->{undo}, expected delta {expect['undo_delta']}")
        tag = str(step.get("tag", ""))
        if self._record_assertion("attach_fragment", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT attach_fragment ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT attach_fragment FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_editor_click_atom(self, step: dict[str, Any]) -> None:
        """A user-originated atom click on the 2D canvas (not a programmatic select echo).

        `{"do": "editor_click_atom", "atom": 0, "expect": {"smiles_equals": "Cc1ccccc1", "undo_delta": 1}}`
        """
        import time

        from PySide6.QtWidgets import QApplication

        window = self._window
        editor = window._editor
        atom = int(step.get("atom", 0))
        molecule = window._current_molecule()
        before_undo = window._undo_stack.count()
        before_smiles = molecule.canonical_smiles if molecule is not None else ""
        editor._echo_select = False
        editor._on_atom_selected_for_attach(atom)
        deadline = time.monotonic() + 8.0
        while time.monotonic() < deadline:
            QApplication.processEvents()
            molecule = window._current_molecule()
            smiles = molecule.canonical_smiles if molecule is not None else ""
            if smiles != before_smiles:
                break
            time.sleep(0.05)
        molecule = window._current_molecule()
        smiles = molecule.canonical_smiles if molecule is not None else ""
        undo = window._undo_stack.count()
        status = ""
        dialog = getattr(window, "_template_library", None)
        if dialog is not None:
            status = dialog._status.text()
        logger.warning(
            "OPENCHEM_DRIVE: editor_click_atom atom=%s smiles=%s undo=%s->%s status=%r",
            atom, smiles, before_undo, undo, status,
        )
        expect = step.get("expect") or {}
        problems: list[str] = []
        if "smiles_equals" in expect and smiles != expect["smiles_equals"]:
            problems.append(f"smiles is {smiles!r}, expected {expect['smiles_equals']!r}")
        if "undo_delta" in expect and undo - before_undo != int(expect["undo_delta"]):
            problems.append(f"undo {before_undo}->{undo}, expected delta {expect['undo_delta']}")
        if "status" in expect and status != expect["status"]:
            problems.append(f"status is {status!r}, expected {expect['status']!r}")
        tag = str(step.get("tag", ""))
        if self._record_assertion("editor_click_atom", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT editor_click_atom ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT editor_click_atom FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_peptide_sequence(self, step: dict[str, Any]) -> None:
        """The Peptide Sequence window, driven through its real controls.

        `{"do": "peptide_sequence", "sequence": "AEG", "press": "insert",
        "expect": {"inserted": true, "undo_delta": 1, "status": "Inserted."}}`
        """
        import time

        from PySide6.QtWidgets import QApplication

        window = self._window
        dialog = window.show_peptide_sequence(activate=False)
        if "sequence" in step:
            dialog.set_sequence(str(step["sequence"]))
        QApplication.processEvents()
        molecule = window._current_molecule()
        before_undo = window._undo_stack.count()
        before_smiles = molecule.canonical_smiles if molecule is not None else ""
        press = step.get("press")
        if press == "insert":
            dialog._on_insert()
            deadline = time.monotonic() + 8.0
            while time.monotonic() < deadline:
                QApplication.processEvents()
                status = dialog._status.text()
                if status == "Inserted.":
                    break
                if status and status != "Inserting…":
                    break
                if molecule is not None and molecule.canonical_smiles != before_smiles:
                    break
                time.sleep(0.05)
            leftover = time.monotonic() + 1.0
            while time.monotonic() < leftover:
                QApplication.processEvents()
                time.sleep(0.05)
        for _ in range(8):
            QApplication.processEvents()
        molecule = window._current_molecule()
        smiles = molecule.canonical_smiles if molecule is not None else ""
        undo = window._undo_stack.count()
        status = dialog._status.text()
        logger.warning(
            "OPENCHEM_DRIVE: peptide_sequence press=%s status=%r smiles=%s undo=%s->%s",
            press, status, smiles, before_undo, undo,
        )
        expect = step.get("expect")
        if not expect:
            return
        problems: list[str] = []
        if "smiles_equals" in expect and smiles != expect["smiles_equals"]:
            problems.append(f"smiles is {smiles!r}, expected {expect['smiles_equals']!r}")
        for needle in expect.get("smiles_contains", []) if isinstance(expect.get("smiles_contains"), list) else (
            [expect["smiles_contains"]] if "smiles_contains" in expect else []
        ):
            if needle not in (smiles or ""):
                problems.append(f"{needle!r} is not in {smiles!r}")
        if "undo_delta" in expect and undo - before_undo != int(expect["undo_delta"]):
            problems.append(f"undo {before_undo}->{undo}, expected delta {expect['undo_delta']}")
        if "status" in expect and expect["status"] not in status:
            problems.append(f"status {status!r} does not contain {expect['status']!r}")
        if expect.get("inserted") is True and smiles == before_smiles:
            problems.append("insert did not change the molecule")
        if expect.get("unchanged") is True and smiles != before_smiles:
            problems.append(f"sequence refusal changed the molecule to {smiles!r}")
        tag = str(step.get("tag", ""))
        if self._record_assertion("peptide_sequence", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT peptide_sequence ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT peptide_sequence FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _fill_score_form(self, dialog, fill: dict[str, Any]) -> None:
        """Replace the Derived Scores form's contents by pressing its buttons and typing into its edits, row by row."""
        if "inputs" in fill:
            for row in list(dialog._input_rows):
                row.remove_button.click()
            for entry in fill["inputs"]:
                name, output_id = entry[0], entry[1]
                dialog._add_input.click()
                row = dialog._input_rows[-1]
                if len(entry) > 2:
                    row.default.setText(str(entry[2]))
                index = row.output.findData(output_id)
                if index < 0:
                    logger.error("OPENCHEM_DRIVE: score_dialog: the picker offers no output %r", output_id)
                else:
                    row.output.setCurrentIndex(index)
                row.name.setText(name)
        if "constants" in fill:
            for row in list(dialog._constant_rows):
                row.remove_button.click()
            for constant in fill["constants"]:
                dialog._add_constant.click()
                row = dialog._constant_rows[-1]
                row.name.setText(str(constant["name"]))
                row.value.setText(str(constant["value"]))
                row.unit.setText(str(constant["unit"]))
        for key, edit in (("label", dialog._label), ("formula", dialog._formula), ("result_unit", dialog._unit), ("owner", dialog._owner)):
            if key in fill:
                edit.setText(str(fill[key]))
        if "note" in fill:
            dialog._note.setPlainText(str(fill["note"]))

    # -- the Lewis pairing gate -----------------------------------------------------------------------------------
    # `benchmarks/lewis_gate/PREREGISTRATION.md` fixes what these assert before any number exists; the arithmetic is
    # `app/lewis_gate.py` and is pure. The steps read the stored runs and write what they read.

    def _do_qc_panel_report(self, step: dict[str, Any]) -> None:
        """`{"do": "qc_panel_report", "tag": "fukui", "expect": {...}}` -- what the Quantum Chemistry panel SHOWS
        after a job, asserted.

        `expect` takes `results_contains` / `results_excludes` (lists of text the results line must / must not
        hold), `status_contains` (the status line), `calc_type` (the panel's current Calculation entry),
        `run_calc_type` (the newest stored run's calculation type), `run_status` (its status value) and
        `per_atom_outputs` (how many per-atom datasets that run kept). Read off the widget and the stored run,
        never off what the service published: a result the service sent and the panel did not draw reads as
        "computed" in one place and "nothing" in the other.
        """
        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_panel_report -- no Quantum Chemistry panel on this window")
            return
        tag = str(step.get("tag", ""))
        molecule = panel._current_molecule()
        runs = (
            panel._result_store_service.qc_runs.runs_for(molecule.uuid)
            if molecule is not None and panel._result_store_service is not None
            else []
        )
        newest = runs[0] if runs else None
        report = {
            "calc_type": panel._calc_type_combo.currentText(),
            "results": panel._results_label.text(),
            "status": panel._status_label.text(),
            "run_calc_type": None if newest is None else newest.calc_type,
            "run_status": None if newest is None else newest.status.value,
            "per_atom_outputs": 0 if newest is None else len(newest.results.get("per_atom") or []),
            "runs": len(runs),
        }
        logger.warning("OPENCHEM_DRIVE: qc_panel_report[%s] %s", tag, json.dumps(report, default=str))
        expect = step.get("expect") or {}
        problems: list[str] = []
        for text in expect.get("results_contains") or []:
            if text not in report["results"]:
                problems.append(f"results line lacks {text!r}")
        for text in expect.get("results_excludes") or []:
            if text in report["results"]:
                problems.append(f"results line holds {text!r}")
        for text in expect.get("status_contains") or []:
            if text not in report["status"]:
                problems.append(f"status line lacks {text!r}")
        for key in ("calc_type", "run_calc_type", "run_status", "per_atom_outputs"):
            if key in expect and report[key] != expect[key]:
                problems.append(f"{key} is {report[key]!r}, wanted {expect[key]!r}")
        if step.get("shot"):
            panel.grab().save(str(step["shot"]))
            logger.warning("OPENCHEM_DRIVE: wrote %s", step["shot"])
        if self._record_assertion("qc_panel_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT qc panel ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT qc panel FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_fukui_gate_record(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui_gate_record", "species": "CO", "level": "HF/6-31G**", "attempt": 1,
        "artifact": "benchmarks/fukui_gate/artifacts/records.json"}` -- append what the newest stored Fukui run of the selected
        molecule says to a records file (the Fukui gate, `benchmarks/fukui_gate/PREREGISTRATION.md`).

        Read off the STORED RUN (`qc_runs`), never off what a panel shows: its per-atom datasets, the elements of the molblock
        it ran on, its charge and multiplicity, the ORCA version it recorded, its method and basis, and whether its input
        fingerprint is that of the molecule's ORCA-optimized conformer (`on_optimized_geometry`). A run that is missing, failed,
        or at another method than the level names is recorded as NOT completed, with why. An attempt is one line; nothing is
        replaced, so a repeat is a second line and the rule for repeats (`fukui_gate.settle_attempts`) reads them all.
        """
        from openchem.app import fukui_gate
        from openchem.chem.calculation_input import canonical_conformer, geometry_fingerprint
        from openchem.domain.quantum_chemistry_run import RunStatus

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        molecule = self._window._current_molecule()
        if panel is None or molecule is None or panel._result_store_service is None:
            logger.error("OPENCHEM_DRIVE: fukui_gate_record -- no panel, molecule or result store")
            return
        species, level = str(step["species"]), str(step["level"])
        runs = [r for r in panel._result_store_service.qc_runs.runs_for(molecule.uuid) if r.calc_type == "fukui"]
        problems: list[str] = []
        record: dict[str, Any] = {
            "species": species, "level": level, "label": step.get("label", ""), "attempt": int(step.get("attempt", 1)),
            "completed": False,
        }
        if not runs:
            problems.append("no stored Fukui run for the selected molecule")
        else:
            run = runs[0]
            datasets = {d.property_id: d for d in (run.results.get("per_atom") or [])}
            record.update({
                "run_id": run.run_id, "status": run.status.value, "method_basis": run.method_basis,
                "charge": run.charge, "multiplicity": run.multiplicity, "input_fingerprint": run.input_fingerprint,
                "warnings": list(run.warnings),
            })
            if run.status not in (RunStatus.COMPLETED, RunStatus.COMPLETED_WITH_WARNINGS):
                problems.append(f"the run's status is {run.status.value}")
            expected_method = fukui_gate.METHOD_BASIS.get(level, step.get("method_basis", ""))
            if run.method_basis != expected_method:
                problems.append(f"the run used {run.method_basis!r}, the level names {expected_method!r}")
            names = ("orca.fukui_plus", "orca.fukui_minus", "orca.fukui_zero", "orca.fukui_dual")
            if not all(name in datasets for name in names):
                problems.append(f"the run holds {sorted(datasets)}, not all four Fukui datasets")
            if not problems:
                mol = panel._chemistry_engine.mol_from_molblock(run.input_molblock)
                size = mol.GetNumAtoms()
                ordered = {name: [datasets[name].values[i] for i in range(size)] for name in names}
                parameters = datasets["orca.fukui_plus"].provenance.parameters
                canonical = canonical_conformer(molecule)
                record.update({
                    "symbols": [atom.GetSymbol() for atom in mol.GetAtoms()],
                    "f_plus": ordered["orca.fukui_plus"], "f_minus": ordered["orca.fukui_minus"],
                    "f_zero": ordered["orca.fukui_zero"], "dual": ordered["orca.fukui_dual"],
                    "orca_version": parameters.get("orca_version", ""),
                    "unbound_anion_ev": parameters.get("unbound_anion_ev"),
                    "canonical_method": None if canonical is None else canonical.method,
                    "canonical_fingerprint": "" if canonical is None else geometry_fingerprint(canonical),
                })
                record["on_optimized_geometry"] = bool(
                    canonical is not None and canonical.method == "orca_opt"
                    and run.calculation_input == "geometry" and run.input_fingerprint == record["canonical_fingerprint"]
                )
                record["completed"] = True
        record["problems"] = problems
        path = Path(str(step["artifact"]))
        existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        existing.append(record)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(existing, indent=1, default=str), encoding="utf-8")
        logger.warning(
            "OPENCHEM_DRIVE: fukui_gate_record %s at %s attempt %s -- completed=%s on_optimized=%s problems=%s -> %s",
            species, level, record["attempt"], record["completed"], record.get("on_optimized_geometry"), problems, path,
        )
        self._record_assertion("fukui_gate_record", f"{species}@{level}", True, "recorded; " + ("; ".join(problems) or "completed"))

    def _do_fukui_gate_floor(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui_gate_floor", "records": "...floor_records.json", "artifact": "...floor.json"}` -- the noise floor from
        three recorded runs of one molecule: `a1` and `a2` (the same input twice) and `b` (the whole chain a second time).

        The two repeats of the preregistration: the largest difference of any atom's f+, f-, f0 and dual descriptor. The same-input
        pair must carry ONE input fingerprint and two different run ids, or the floor is not recorded (a cache hit is not a
        repeat). Written with the limit it is judged against."""
        from openchem.app import fukui_gate

        records = json.loads(Path(str(step["records"])).read_text(encoding="utf-8"))
        by_label = {r.get("label"): r for r in records if r.get("completed")}
        missing = [label for label in ("a1", "a2", "b") if label not in by_label]
        if missing:
            logger.error("OPENCHEM_DRIVE: fukui_gate_floor -- no completed record labelled %s", missing)
            return
        a1, a2, b = (fukui_gate.measured_from_record(by_label[label]) for label in ("a1", "a2", "b"))
        same_input = by_label["a1"]["input_fingerprint"] == by_label["a2"]["input_fingerprint"]
        distinct = by_label["a1"]["run_id"] != by_label["a2"]["run_id"]
        if not (same_input and distinct):
            logger.error(
                "OPENCHEM_DRIVE: fukui_gate_floor -- the repeat is not a repeat (same input: %s, distinct runs: %s)", same_input, distinct
            )
            return
        same = fukui_gate.repeat_differences(a1, a2)
        chain = fukui_gate.repeat_differences(a1, b)
        floor = fukui_gate.noise_floor(same, chain)
        result = {
            "floor": floor, "limit": fukui_gate.FLOOR_LIMIT, "usable": floor <= fukui_gate.FLOOR_LIMIT + 1e-9,
            "same_input_largest": max(same.values()), "whole_chain_largest": max(chain.values()),
            "input_fingerprints": {k: by_label[k]["input_fingerprint"] for k in ("a1", "a2", "b")},
            "run_ids": {k: by_label[k]["run_id"] for k in ("a1", "a2", "b")},
        }
        path = Path(str(step["artifact"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=1), encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: fukui_gate_floor F=%.6f limit=%s usable=%s -> %s", floor, fukui_gate.FLOOR_LIMIT, result["usable"], path)
        self._record_assertion("fukui_gate_floor", "floor", True, f"F={floor:.6f}")

    def _do_fukui_gate_begin(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui_gate_begin", "floor": "benchmarks/fukui_gate/artifacts/floor.json"}` -- REFUSE TO GO ON UNTIL THE NOISE
        FLOOR IS MEASURED AND USABLE, which is the preregistered order.

        The first step of the gate script: the floor artifact must exist, say it is usable, and be at or below the limit the
        preregistration fixes. With none the run ends here, before one ORCA job of a gate species has started.
        """
        from openchem.app import fukui_gate

        path = Path(str(step.get("floor", "benchmarks/fukui_gate/artifacts/floor.json")))
        problem = ""
        try:
            floor = json.loads(path.read_text(encoding="utf-8"))
            value = float(floor["floor"])
            if value > fukui_gate.FLOOR_LIMIT + 1e-9 or not floor.get("usable"):
                problem = f"the noise floor {value} is above the limit {fukui_gate.FLOOR_LIMIT}"
        except (OSError, ValueError, KeyError) as exc:
            problem = f"{path} cannot be used: {exc}"
        if problem:
            logger.error("OPENCHEM_DRIVE: fukui_gate_begin REFUSED -- %s", problem)
            self._record_assertion("fukui_gate_begin", "", False, problem)
            self._hold_chain = True
            self._do_quit({})
            return
        logger.warning("OPENCHEM_DRIVE: fukui_gate_begin T=%s, noise floor %.6f <= %s", fukui_gate.TOLERANCE, value, fukui_gate.FLOOR_LIMIT)
        self._record_assertion("fukui_gate_begin", "", True, f"floor {value}")

    def _do_fukui_gate_report(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui_gate_report", "records": "...reported_records.json", "artifact": "...reported.json"}` -- the REPORTED arm:
        each published number of the diffuse-basis columns, and of formaldehyde at the application's default level, beside the
        value a stored run measured. Written, never judged: `fukui_gate.reported_rows` marks every row `decided: false`, and the
        verdict is `fukui_gate_judge`'s alone."""
        from openchem.app import fukui_gate

        records = json.loads(Path(str(step["records"])).read_text(encoding="utf-8"))
        chosen, never, unfinished, conflicts = fukui_gate.settle_attempts(records)
        runs = {pair: fukui_gate.measured_from_record(record) for pair, record in chosen.items()}
        rows = fukui_gate.reported_rows(runs)
        out = {
            "rows": rows, "not_computed": sorted(f"{m} at {level}" for m, level in never),
            "unfinished": unfinished, "conflicts": conflicts, "tolerance": fukui_gate.TOLERANCE,
            "within": sum(1 for row in rows if row["within"]), "total": len(rows),
        }
        path = Path(str(step["artifact"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: fukui_gate_report %d of %d reported rows within %s (not decided on) -> %s",
                       out["within"], out["total"], fukui_gate.TOLERANCE, path)
        self._record_assertion("fukui_gate_report", "reported", True, f"{out['within']} of {out['total']}")

    def _do_fukui_gate_judge(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui_gate_judge", "records": "...records.json", "floor": "...floor.json", "artifact": "...verdict.json"}` --
        the gate's verdict, by `fukui_gate.judge_records`, which is pure and tested. The drive's own VERDICT says whether the step
        ran; the gate's outcome is logged and written beside it, and is not the drive's to fail."""
        import dataclasses

        from openchem.app import fukui_gate

        records = json.loads(Path(str(step["records"])).read_text(encoding="utf-8"))
        floor_path = Path(str(step["floor"]))
        floor = json.loads(floor_path.read_text(encoding="utf-8"))["floor"] if floor_path.exists() else None
        verdict = fukui_gate.judge_records(records, floor=floor)
        out = {
            "outcome": verdict.outcome.value, "reasons": list(verdict.reasons), "anions_outside": list(verdict.anions_outside),
            "floor": floor, "tolerance": fukui_gate.TOLERANCE,
            "rows": [dataclasses.asdict(row) for row in verdict.rows],
            "site_rows": [dataclasses.asdict(row) for row in verdict.site_rows],
        }
        path = Path(str(step["artifact"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: FUKUI GATE %s -- %d decided rows, %d site rows, reasons=%s -> %s",
                       verdict.outcome.value.upper(), len(verdict.rows), len(verdict.site_rows), list(verdict.reasons), path)
        self._record_assertion("fukui_gate_judge", "verdict", True, verdict.outcome.value)

    # -- the second Fukui gate ----------------------------------------------------------------------------------------
    # `benchmarks/fukui_gate_2/PREREGISTRATION.md` fixes what these assert before any number exists; the arithmetic is
    # `app/fukui_gate_2.py` and is pure. The steps are the first gate's, widened for what the second one needs: an anion's
    # run holds one dataset and not four, every record carries the provenance the judge checks (grid, functions, the
    # reference charge, the commit), and two noise floors are measured, one for each route.

    @staticmethod
    def _fukui2_calculation_identity() -> tuple[str, bool]:
        """(the commit the application runs from, whether the CODE differs from it): `src/`, `plugins/` and the lockfile only,
        because the artifacts a gate writes into the repository are untracked files and would make every later record 'dirty'."""
        import subprocess
        from pathlib import Path

        import openchem

        repo = Path(openchem.__file__).resolve().parents[2]

        def git(*arguments: str) -> str:
            done = subprocess.run(["git", *arguments], cwd=repo, capture_output=True, text=True, timeout=60)
            return done.stdout.strip() if done.returncode == 0 else ""

        commit = git("rev-parse", "HEAD")
        return commit, (not commit) or bool(git("status", "--porcelain", "--", "src", "plugins", "pyproject.toml", "uv.lock"))

    def _do_fukui2_record(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui2_record", "species": "phenol", "level": "B3LYP/6-31G*", "attempt": 1, "artifact": ".../records.json"}` -- append
        what the newest stored Fukui run of the selected molecule says to a records file (the second gate).

        Read off the STORED RUN, never off a panel, as the first gate's step is, and widened: an anion's run must hold `orca.fukui_minus`
        alone and any other species all four datasets; the record keeps the run's method and basis and the provenance of its datasets (the
        grid, the functions computed, the reference charge, how many starts ran and failed and how far below the default one the chosen
        start was), the commit and whether the code differs from it, and for acrolein the optimized O=C-C=C dihedral. A run that is missing,
        failed or at another method than the level names is recorded as NOT completed, with why."""
        from openchem.app import fukui_gate_2 as gate
        from openchem.chem.calculation_input import canonical_conformer, geometry_fingerprint
        from openchem.domain.quantum_chemistry_run import RunStatus

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        molecule = self._window._current_molecule()
        if panel is None or molecule is None or panel._result_store_service is None:
            logger.error("OPENCHEM_DRIVE: fukui2_record -- no panel, molecule or result store")
            return
        species_name, level = str(step["species"]), str(step["level"])
        species = gate.ALL_SPECIES[species_name]
        runs = [r for r in panel._result_store_service.qc_runs.runs_for(molecule.uuid) if r.calc_type == "fukui"]
        problems: list[str] = []
        record: dict[str, Any] = {
            "species": species_name, "level": level, "label": step.get("label", ""), "attempt": int(step.get("attempt", 1)), "completed": False,
        }
        if not runs:
            problems.append("no stored Fukui run for the selected molecule")
        else:
            run = runs[0]
            datasets = {d.property_id: d for d in (run.results.get("per_atom") or [])}
            record.update({
                "run_id": run.run_id, "status": run.status.value, "method_basis": run.method_basis, "charge": run.charge,
                "multiplicity": run.multiplicity, "input_fingerprint": run.input_fingerprint, "warnings": list(run.warnings),
            })
            if run.status not in (RunStatus.COMPLETED, RunStatus.COMPLETED_WITH_WARNINGS):
                problems.append(f"the run's status is {run.status.value}")
            expected_method = gate.METHOD_BASIS.get(level, step.get("method_basis", ""))
            if run.method_basis != expected_method:
                problems.append(f"the run used {run.method_basis!r}, the level names {expected_method!r}")
            names = ("orca.fukui_minus",) if species.charge < 0 else ("orca.fukui_plus", "orca.fukui_minus", "orca.fukui_zero", "orca.fukui_dual")
            if sorted(datasets) != sorted(names):
                problems.append(f"the run holds {sorted(datasets)}, a species of charge {species.charge} should hold {sorted(names)}")
            if not problems:
                mol = panel._chemistry_engine.mol_from_molblock(run.input_molblock)
                size = mol.GetNumAtoms()
                ordered = {name: [datasets[name].values[i] for i in range(size)] for name in names}
                parameters = datasets["orca.fukui_minus"].provenance.parameters
                canonical = canonical_conformer(molecule)
                commit, dirty = self._fukui2_calculation_identity()
                record.update({
                    "symbols": [atom.GetSymbol() for atom in mol.GetAtoms()],
                    "f_plus": ordered.get("orca.fukui_plus", []), "f_minus": ordered["orca.fukui_minus"],
                    "f_zero": ordered.get("orca.fukui_zero", []), "dual": ordered.get("orca.fukui_dual", []),
                    "orca_version": parameters.get("orca_version", ""), "grid": parameters.get("grid", ""),
                    "functions": parameters.get("functions", ""), "reference_charge": parameters.get("reference_charge"),
                    "starts_run": parameters.get("starts_run"), "starts_failed": parameters.get("starts_failed"),
                    "start_gain_ev": parameters.get("start_gain_ev"), "start_note": parameters.get("start_note", ""),
                    "unbound_anion_ev": parameters.get("unbound_anion_ev"),
                    "canonical_method": None if canonical is None else canonical.method,
                    "canonical_fingerprint": "" if canonical is None else geometry_fingerprint(canonical),
                    "calculation_commit": commit, "calculation_dirty": dirty,
                })
                record["on_optimized_geometry"] = bool(
                    canonical is not None and canonical.method == "orca_opt"
                    and run.calculation_input == "geometry" and run.input_fingerprint == record["canonical_fingerprint"]
                )
                if species_name == "acrolein":
                    conformer = mol.GetConformer()
                    positions = [(p.x, p.y, p.z) for p in (conformer.GetAtomPosition(i) for i in range(size))]
                    record["dihedral_degrees"] = gate.acrolein_dihedral(species.labels, positions)
                record["completed"] = True
        record["problems"] = problems
        path = Path(str(step["artifact"]))
        existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        existing.append(record)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(existing, indent=1, default=str), encoding="utf-8")
        logger.warning(
            "OPENCHEM_DRIVE: fukui2_record %s at %s attempt %s -- completed=%s on_optimized=%s functions=%s grid=%s problems=%s -> %s",
            species_name, level, record["attempt"], record["completed"], record.get("on_optimized_geometry"), record.get("functions"),
            record.get("grid"), problems, path,
        )
        self._record_assertion("fukui2_record", f"{species_name}@{level}", True, "recorded; " + ("; ".join(problems) or "completed"))

    def _do_fukui2_floor(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui2_floor", "records": "...floor_records.json", "artifact": "...floor.json"}` -- the noise floor of each route, from
        three recorded runs of each floor species (pyridine for the neutral and cation route, formate for the anion route): `a1` and `a2`
        (the same input twice) and `b` (the whole chain a second time). The gate's floor is the larger of the two routes'. The same-input
        pair must carry ONE input fingerprint and two different run ids, or the floor is not recorded."""
        from openchem.app import fukui_gate_2 as gate

        records = json.loads(Path(str(step["records"])).read_text(encoding="utf-8"))
        results: dict[str, Any] = {}
        detail: dict[str, Any] = {}
        for name in gate.FLOOR_SPECIES:
            by_label = {r.get("label"): r for r in records if r.get("species") == name and r.get("completed")}
            missing = [label for label in ("a1", "a2", "b") if label not in by_label]
            if missing:
                logger.error("OPENCHEM_DRIVE: fukui2_floor -- no completed record of %s labelled %s", name, missing)
                return
            a1, a2, b = (gate.measured_from_record(by_label[label]) for label in ("a1", "a2", "b"))
            same_input = by_label["a1"]["input_fingerprint"] == by_label["a2"]["input_fingerprint"]
            distinct = by_label["a1"]["run_id"] != by_label["a2"]["run_id"]
            if not (same_input and distinct):
                logger.error(
                    "OPENCHEM_DRIVE: fukui2_floor -- %s: the repeat is not a repeat (same input: %s, distinct runs: %s)", name, same_input, distinct
                )
                return
            same = gate.repeat_differences(a1, a2)
            chain = gate.repeat_differences(a1, b)
            results[name] = gate.FloorResult(name, max(same.values()), max(chain.values()))
            detail[name] = {
                "same_input_largest": results[name].same_input, "whole_chain_largest": results[name].whole_chain,
                "input_fingerprints": {k: by_label[k]["input_fingerprint"] for k in ("a1", "a2", "b")},
                "run_ids": {k: by_label[k]["run_id"] for k in ("a1", "a2", "b")},
            }
        floor = gate.combined_floor(list(results.values()))
        out = {"floor": floor, "limit": gate.FLOOR_LIMIT, "usable": floor <= gate.FLOOR_LIMIT + 1e-9, "routes": detail}
        path = Path(str(step["artifact"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: fukui2_floor F=%.6f limit=%s usable=%s -> %s", floor, gate.FLOOR_LIMIT, out["usable"], path)
        self._record_assertion("fukui2_floor", "floor", True, f"F={floor:.6f}")

    def _do_fukui2_begin(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui2_begin", "floor": "benchmarks/fukui_gate_2/artifacts/floor.json"}` -- REFUSE TO GO ON UNTIL BOTH NOISE FLOORS
        ARE MEASURED AND USABLE, the preregistered order. With none the run ends here, before one ORCA job of a gate species has started."""
        from openchem.app import fukui_gate_2 as gate

        path = Path(str(step.get("floor", "benchmarks/fukui_gate_2/artifacts/floor.json")))
        problem = ""
        try:
            floor = json.loads(path.read_text(encoding="utf-8"))
            value = float(floor["floor"])
            if value > gate.FLOOR_LIMIT + 1e-9 or not floor.get("usable"):
                problem = f"the noise floor {value} is above the limit {gate.FLOOR_LIMIT}"
        except (OSError, ValueError, KeyError) as exc:
            problem = f"{path} cannot be used: {exc}"
        if problem:
            logger.error("OPENCHEM_DRIVE: fukui2_begin REFUSED -- %s", problem)
            self._record_assertion("fukui2_begin", "", False, problem)
            self._hold_chain = True
            self._do_quit({})
            return
        logger.warning("OPENCHEM_DRIVE: fukui2_begin T=%s, noise floor %.6f <= %s", gate.TOLERANCE, value, gate.FLOOR_LIMIT)
        self._record_assertion("fukui2_begin", "", True, f"floor {value}")

    def _do_fukui2_judge(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui2_judge", "records": "...records.json", "floor": "...floor.json", "artifact": "...verdict.json"}` -- the second gate's
        verdict, by `fukui_gate_2.judge_records`, which is pure and tested, with the share of the decided numbers within 0.01 written beside it.
        The drive's own VERDICT says whether the step ran; the gate's outcome is logged and written, and is not the drive's to fail."""
        import dataclasses

        from openchem.app import fukui_gate_2 as gate

        records = json.loads(Path(str(step["records"])).read_text(encoding="utf-8"))
        floor_path = Path(str(step["floor"]))
        floor = json.loads(floor_path.read_text(encoding="utf-8"))["floor"] if floor_path.exists() else None
        verdict = gate.judge_records(records, floor=floor)
        within, total = gate.share_within(verdict.rows, 0.01)
        out = {
            "outcome": verdict.outcome.value, "reasons": list(verdict.reasons), "charged_outside": list(verdict.anions_outside),
            "floor": floor, "tolerance": gate.TOLERANCE, "within_0_01": [within, total],
            "rows": [dataclasses.asdict(row) for row in verdict.rows],
            "site_rows": [dataclasses.asdict(row) for row in verdict.site_rows],
        }
        path = Path(str(step["artifact"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: FUKUI GATE 2 %s -- %d decided rows (%d within 0.01), %d site rows, reasons=%s -> %s",
                       verdict.outcome.value.upper(), len(verdict.rows), within, len(verdict.site_rows), list(verdict.reasons), path)
        self._record_assertion("fukui2_judge", "verdict", True, verdict.outcome.value)

    def _do_fukui2_report(self, step: dict[str, Any]) -> None:
        """`{"do": "fukui2_report", "records": "...reported_records.json", "artifact": "...reported.json"}` -- the REPORTED arm: every published
        number outside the decision, and the decided numbers again at the application's default preset, beside what a stored run measured, plus the
        statements the rules leave out with the experimental class of Table 5. Written, never judged."""
        from openchem.app import fukui_gate_2 as gate

        records = json.loads(Path(str(step["records"])).read_text(encoding="utf-8"))
        chosen, never, unfinished, conflicts = gate.settle_attempts(records)
        runs = {pair: gate.measured_from_record(record) for pair, record in chosen.items()}
        rows = gate.reported_rows(runs)
        out = {
            "rows": rows, "site_rows": gate.reported_site_rows(runs), "not_computed": sorted(f"{m} at {level}" for m, level in never),
            "unfinished": unfinished, "conflicts": conflicts, "tolerance": gate.TOLERANCE,
            "within": sum(1 for row in rows if row["within"]), "total": len(rows),
        }
        path = Path(str(step["artifact"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: fukui2_report %d of %d reported rows within %s (not decided on) -> %s", out["within"], out["total"], gate.TOLERANCE, path)
        self._record_assertion("fukui2_report", "reported", True, f"{out['within']} of {out['total']}")

    def _do_qc_wait(self, step: dict[str, Any]) -> None:
        """`{"do": "qc_wait", "timeout_ms": 600000, "quiet_ms": 1500, "after_ms": 500}` -- hold the script until the
        Quantum Chemistry service has no job running, steadily for `quiet_ms`.

        **REPLACES A GUESSED `after_ms` AFTER `qc_run`.** A job still running when the next `qc_run` is pressed finds the
        Run button disabled and is lost, and a gate that sleeps "long enough" decides a delta-SCF of boron trifluoride by
        how fast this machine happened to be. Giving up is an ERROR, which fails the run, never a silent move on.
        """
        import time

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_wait -- no Quantum Chemistry panel on this window")
            return
        self._qc_wait = {
            "service": panel._quantum_chemistry_service, "started": time.monotonic(),
            "deadline": time.monotonic() + int(step.get("timeout_ms", 600000)) / 1000.0,
            "quiet": int(step.get("quiet_ms", 1500)) / 1000.0, "quiet_since": None,
            "after_ms": int(step.get("after_ms", 500)),
        }
        self._hold_chain = True
        self._poll_qc_wait()

    def _poll_qc_wait(self) -> None:
        import time

        wait = self._qc_wait
        service = wait["service"]
        busy = bool(service._active_jobs) or bool(getattr(service, "_boltzmann_runs", {})) or bool(getattr(service, "_proton_runs", {}))
        now = time.monotonic()
        if busy:
            wait["quiet_since"] = None
        elif wait["quiet_since"] is None:
            wait["quiet_since"] = now
        timed_out = now >= wait["deadline"]
        if timed_out or (wait["quiet_since"] is not None and now - wait["quiet_since"] >= wait["quiet"]):
            logger.warning("OPENCHEM_DRIVE: qc_wait idle after %.1f s", now - wait["started"])
            if timed_out and busy:
                logger.error("OPENCHEM_DRIVE: qc_wait gave up after %.0f s with a job still running", now - wait["started"])
            QTimer.singleShot(wait["after_ms"], self._window, self._run_next)
            return
        QTimer.singleShot(500, self._window, self._poll_qc_wait)

    @staticmethod
    def _gate_descriptors(run) -> dict[str, float]:
        """The numbers a stored run holds, by descriptor id, at the precision it recorded."""
        return {d.descriptor_id: float(d.value) for d in run.results.get("descriptors", []) if isinstance(d.value, (int, float))}

    @staticmethod
    def _gate_version(run) -> str:
        for d in run.results.get("descriptors", []):
            provenance = getattr(d, "provenance", None)
            if provenance is not None and provenance.parameters.get("orca_version"):
                return str(provenance.parameters["orca_version"])
        return "unknown"

    def _gate_run_record(self, run) -> dict[str, Any]:
        return {
            "run_id": run.run_id, "calc_type": run.calc_type, "status": run.status.value, "method_basis": run.method_basis,
            "solvent": run.solvent, "charge": run.charge, "multiplicity": run.multiplicity,
            "input_fingerprint": run.input_fingerprint, "orca_version": self._gate_version(run),
            "values": self._gate_descriptors(run),
        }

    def _gate_write(self, path: str, payload: dict[str, Any]) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        logger.warning("OPENCHEM_DRIVE: wrote %s", target)

    def _do_lewis_gate_floor(self, step: dict[str, Any]) -> None:
        """`{"do": "lewis_gate_floor", "a": 0, "b": 1, "artifact": "benchmarks/lewis_gate/artifacts/floor.json"}` -- the noise
        floor of the gate, from two repeats of carbon monoxide, and the tolerance the preregistered rule gives it.

        `a` has had its single point and its delta-SCF run TWICE on one input; `b` is a second carbon monoxide put through
        the whole chain (optimization, single point, delta-SCF) once. The floor is the largest difference of the HOMO,
        the LUMO and the hardness over both repeats. It writes the artifact and proposes a tolerance; it does NOT fix
        one: `benchmarks/lewis_gate/tolerance.json` is written by hand, in a commit, before the pair is run.
        """
        from openchem.app.lewis_gate import noise_floor_ev, repeat_differences, tolerance_from_floor
        from openchem.domain.quantum_chemistry_run import RunStatus

        molecules = list(self._window._session.project.molecules)
        runs = self._window._services.result_store_service.qc_runs
        problems: list[str] = []

        def chain(index: int, wanted: int) -> list[tuple[Any, Any]]:
            uuid = molecules[index].uuid
            ordered = sorted(runs.runs_for(uuid), key=lambda r: r.started_at)
            sp = [r for r in ordered if r.calc_type == "sp" and r.status in (RunStatus.COMPLETED, RunStatus.COMPLETED_WITH_WARNINGS)]
            dscf = [r for r in ordered if r.calc_type == "delta_scf" and r.status in (RunStatus.COMPLETED, RunStatus.COMPLETED_WITH_WARNINGS)]
            if len(sp) < wanted or len(dscf) < wanted:
                problems.append(f"molecule {index} has {len(sp)} single point(s) and {len(dscf)} delta-SCF run(s); wanted {wanted}")
                return []
            return list(zip(sp, dscf))

        def numbers(pair: tuple[Any, Any]) -> dict[str, float]:
            sp, dscf = pair
            sp_values, dscf_values = self._gate_descriptors(sp), self._gate_descriptors(dscf)
            return {
                "homo": sp_values["orca.homo_energy"], "lumo": sp_values["orca.lumo_energy"],
                "hardness": dscf_values["orca.dscf_hardness"],
            }

        a_chain, b_chain = chain(int(step["a"]), 2), chain(int(step["b"]), 1)
        if problems:
            self._record_assertion("lewis_gate_floor", str(step.get("tag", "")), False, "; ".join(problems))
            logger.error("OPENCHEM_DRIVE: lewis_gate_floor FAILED -- %s", "; ".join(problems))
            return
        (a1, a2), (b1,) = a_chain[:2], b_chain[:1]
        if a1[0].input_fingerprint != a2[0].input_fingerprint or a1[1].input_fingerprint != a2[1].input_fingerprint:
            problems.append("the two repeats of a were not on one input (their fingerprints differ)")
        same_input = repeat_differences(numbers(a1), numbers(a2))
        pipeline = repeat_differences(numbers(a1), numbers(b1))
        floor = noise_floor_ev(same_input, pipeline)
        tolerance = tolerance_from_floor(floor)
        versions = sorted({self._gate_version(r) for pair in (a1, a2, b1) for r in pair})
        payload = {
            "question": "the noise floor of the Lewis pairing gate, from carbon monoxide run twice",
            "same_input_repeat_ev": same_input, "pipeline_repeat_ev": pipeline, "floor_ev": floor,
            "proposed_tolerance_ev": tolerance.value_ev, "rule": tolerance.reason, "orca_versions": versions,
            "runs": {
                "a_first": [self._gate_run_record(r) for r in a1], "a_second": [self._gate_run_record(r) for r in a2],
                "b": [self._gate_run_record(r) for r in b1],
            },
        }
        self._gate_write(str(step.get("artifact", "benchmarks/lewis_gate/artifacts/floor.json")), payload)
        logger.warning(
            "OPENCHEM_DRIVE: GATE FLOOR same-input %s | pipeline %s | floor %.6f eV | %s | ORCA %s",
            {k: round(v, 6) for k, v in same_input.items()}, {k: round(v, 6) for k, v in pipeline.items()}, floor,
            tolerance.reason, versions,
        )
        ok = not problems
        self._record_assertion("lewis_gate_floor", str(step.get("tag", "")), ok, "; ".join(problems) or tolerance.reason)
        if not ok:
            logger.error("OPENCHEM_DRIVE: EXPECT lewis_gate_floor FAILED -- %s", "; ".join(problems))

    def _do_lewis_gate_begin(self, step: dict[str, Any]) -> None:
        """`{"do": "lewis_gate_begin"}` -- REFUSE TO GO ON UNTIL THE TOLERANCE IS FIXED, which is the preregistered order.

        The first step of the pair script. `benchmarks/lewis_gate/tolerance.json` must hold a tolerance, the noise floor it
        came from and the floor artifact, and the tolerance must be exactly what the rule gives that floor: a number
        typed in by hand that the rule does not give is refused. With none, the run ends here, before one ORCA job of
        boron hydride or boron trifluoride has started.
        """
        from openchem.app.lewis_gate import tolerance_from_floor

        path = Path(str(step.get("tolerance", "benchmarks/lewis_gate/tolerance.json")))
        problem = ""
        fixed: dict[str, Any] = {}
        try:
            fixed = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            problem = f"{path} cannot be read: {exc}"
        if not problem and fixed.get("T_ev") is None:
            problem = "no tolerance is fixed: run benchmarks/visual/lewis_gate_floor.json, then commit tolerance.json"
        if not problem:
            try:
                artifact = json.loads(Path(str(fixed["floor_artifact"])).read_text(encoding="utf-8"))
                floor = float(artifact["floor_ev"])
                rule = tolerance_from_floor(floor)
            except (OSError, ValueError, KeyError) as exc:
                problem = f"the floor artifact named in {path} cannot be used: {exc}"
            else:
                if rule.value_ev is None or abs(rule.value_ev - float(fixed["T_ev"])) > 1e-9 or abs(floor - float(fixed.get("floor_ev", -1))) > 1e-12:
                    problem = f"the tolerance {fixed['T_ev']} is not what the rule gives the floor {floor}: {rule.reason}"
        if problem:
            logger.error("OPENCHEM_DRIVE: lewis_gate_begin REFUSED -- %s", problem)
            self._record_assertion("lewis_gate_begin", str(step.get("tag", "")), False, problem)
            self._hold_chain = True
            self._do_quit({})
            return
        self._gate_tolerance = float(fixed["T_ev"])
        logger.warning("OPENCHEM_DRIVE: lewis_gate_begin T=%.2f eV fixed from floor %.6f eV", self._gate_tolerance, float(fixed["floor_ev"]))
        self._record_assertion("lewis_gate_begin", str(step.get("tag", "")), True, f"T = {self._gate_tolerance} eV")

    def _do_lewis_gate_pair(self, step: dict[str, Any]) -> None:
        """`{"do": "lewis_gate_pair", "bh3": 0, "bf3": 1, "co": 2, "artifact": "benchmarks/lewis_gate/artifacts/pair.json"}`
        -- the gate itself: evaluate BH3 and BF3 with CO in the REAL pairing window, derive the four numbers from the six
        bound values, judge them against the documented ones and the tolerance `lewis_gate_begin` read, and write all of it.

        The record asserts that the gate DECIDED (PASS or FAIL); the outcome is in the log and the artifact, because a
        failing gate is a result and not a broken script.
        """
        from openchem.app.lewis_gate import METHOD_BASIS, MeasuredPair, judge, measure_pair
        from openchem.domain.quantum_chemistry_run import RunStatus

        tolerance = getattr(self, "_gate_tolerance", None)
        molecules = list(self._window._session.project.molecules)
        runs = self._window._services.result_store_service.qc_runs
        pairs: dict[str, MeasuredPair] = {}
        recipe_runs: dict[str, Any] = {}
        co = molecules[int(step["co"])]

        for name, key in (("BH3", "bh3"), ("BF3", "bf3")):
            acid = molecules[int(step[key])]
            dialog = self._window.show_lewis_pairing(acid.uuid, co.uuid)
            dialog.set_parameters(method_basis=METHOD_BASIS, solvent="", role="acid")
            run = dialog._run
            if run is None or run.result is None:
                logger.error("OPENCHEM_DRIVE: lewis_gate_pair -- %s with CO has no answer to read", name)
                continue
            recipe_runs[name] = run
            try:
                pairs[name] = measure_pair(name, run)
            except ValueError as exc:
                logger.error("OPENCHEM_DRIVE: lewis_gate_pair -- %s", exc)

        stored = [r for m in (molecules[int(step["bh3"])], molecules[int(step["bf3"])], co) for r in runs.runs_for(m.uuid)]
        done = (RunStatus.COMPLETED, RunStatus.COMPLETED_WITH_WARNINGS)
        unfinished = [r.run_id for r in stored if r.status not in done]
        versions = {self._gate_version(r) for r in stored}
        verdict = judge(pairs, tolerance, orca_versions=versions, unfinished_runs=unfinished)

        # What the optimization's own orbital table says beside the single point at its geometry: the documented numbers
        # came from the former, the recipe uses the latter, and a difference beyond the tolerance is a finding about the
        # documented procedure and not a failure of the recipe.
        sp_vs_opt: dict[str, Any] = {}
        for label, molecule in (("BH3", molecules[int(step["bh3"])]), ("BF3", molecules[int(step["bf3"])]), ("CO", co)):
            ordered = sorted((r for r in runs.runs_for(molecule.uuid) if r.status in done), key=lambda r: r.started_at)
            opt = next((r for r in reversed(ordered) if r.calc_type == "opt"), None)
            sp = next((r for r in reversed(ordered) if r.calc_type == "sp"), None)
            if opt is None or sp is None:
                sp_vs_opt[label] = {"error": "no optimization or no single point"}
                continue
            o, s = self._gate_descriptors(opt), self._gate_descriptors(sp)
            row = {k: {"opt_table_ev": o.get(f"orca.{k}_energy"), "single_point_ev": s.get(f"orca.{k}_energy")} for k in ("homo", "lumo")}
            for k, v in row.items():
                v["difference_ev"] = None if v["opt_table_ev"] is None or v["single_point_ev"] is None else v["single_point_ev"] - v["opt_table_ev"]
                v["beyond_tolerance"] = None if v["difference_ev"] is None or tolerance is None else abs(v["difference_ev"]) > tolerance + 1e-9
            sp_vs_opt[label] = row

        payload = {
            "outcome": verdict.outcome.value, "tolerance_ev": verdict.tolerance_ev, "reasons": list(verdict.reasons),
            "rows": [r.__dict__ for r in verdict.rows],
            "pairs": {n: {**p.__dict__, "gap_ev": p.gap_ev, "hardness_difference_ev": p.hardness_difference_ev} for n, p in pairs.items()},
            "orca_versions": sorted(versions), "sp_vs_opt_table": sp_vs_opt,
            "recipe_runs": {n: r.run_id for n, r in recipe_runs.items()},
            "runs": {label: [self._gate_run_record(r) for r in sorted(runs.runs_for(m.uuid), key=lambda r: r.started_at)]
                     for label, m in (("BH3", molecules[int(step["bh3"])]), ("BF3", molecules[int(step["bf3"])]), ("CO", co))},
        }
        self._gate_write(str(step.get("artifact", "benchmarks/lewis_gate/artifacts/pair.json")), payload)
        for row in verdict.rows:
            logger.warning(
                "OPENCHEM_DRIVE: GATE ROW %-20s documented %.2f measured %.4f diff %+.4f within=%s",
                row.quantity, row.documented_ev, row.measured_ev, row.difference_ev, row.within,
            )
        logger.warning("OPENCHEM_DRIVE: GATE VERDICT %s (T=%s eV)%s", verdict.outcome.value.upper(), verdict.tolerance_ev,
                       "".join(f" | {reason}" for reason in verdict.reasons))
        decided = verdict.outcome.value in ("pass", "fail")
        self._record_assertion(
            "lewis_gate_pair", str(step.get("tag", "")), decided,
            f"{verdict.outcome.value}: " + ("; ".join(verdict.reasons) or "every condition of the preregistration holds"),
        )
        if not decided:
            logger.error("OPENCHEM_DRIVE: EXPECT lewis_gate_pair FAILED -- the gate could not decide: %s", "; ".join(verdict.reasons)[:600])
        for dialog_run in recipe_runs.values():
            # Kept so Results shows what the gate evaluated; they are the same answers the window showed.
            self._window.show_lewis_pairing(dialog_run.inputs[0].molecule_uuid, dialog_run.inputs[1].molecule_uuid).press_keep()

    def _do_properties_scroll(self, step: dict[str, Any]) -> None:
        """Scroll the Properties list: `{"do": "properties_scroll", "to": "end"}`.

        `"to"` is `"end"`, `"top"`, `"workflow:<id>"` or a pixel offset. A section taller than the
        dock's viewport (the alignment workflow is) has its picture below the fold,
        and a shot of the top of the list cannot show whether the picture rendered.
        """
        panel = self._window._property_panel
        bar = panel._scroll_area.verticalScrollBar()
        target = step.get("to", "end")
        if isinstance(target, str) and target.startswith("workflow:"):
            # The BOTTOM of that workflow section lines up with the bottom of the
            # viewport, which is where a tall section's output (its picture) is.
            section = panel.workflow_section(target.split(":", 1)[1])
            if section is None:
                logger.error("OPENCHEM_DRIVE: no workflow section %r", target)
                return
            viewport = panel._scroll_area.viewport().height()
            bar.setValue(max(0, section.y() + section.height() - viewport))
        elif target == "end":
            bar.setValue(bar.maximum())
        elif target == "top":
            bar.setValue(bar.minimum())
        else:
            bar.setValue(int(target))
        logger.warning("OPENCHEM_DRIVE: properties scrolled to %d of %d", bar.value(), bar.maximum())

    def _do_calculator(self, step: dict[str, Any]) -> None:
        """Run a calculator with no settings dialog.

        `_pending_calculator_id` is set exactly as `_open_calculator`
        sets it, so the result is REVEALED the way a button press reveals
        it. Skipping that would make the driver measure a path no user
        takes.

        **`_set_running` is set here for the same reason, and its absence
        was already a hole.** This step reproduces `_open_calculator`
        minus the settings dialog; when that function gained the waiting
        indicator, a scripted run showed no indicator at all and the
        feature looked broken when it was simply not being driven. Any
        state `_open_calculator` sets before dispatch belongs here too.
        """
        from openchem.domain.calculator import CalculationRequest

        window = self._window
        panel = window._property_panel
        calculator_id = str(step["id"])
        definition = window._services.calculator_registry.get(calculator_id)
        if definition is None:
            logger.error("OPENCHEM_DRIVE: no calculator %r", calculator_id)
            return
        molecule = window._session.project.find_molecule(panel._selected_molecule_uuid)
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: no molecule selected for %r", calculator_id)
            return
        parameters: dict[str, Any] = {p.name: p.default for p in definition.parameters}
        parameters.update(step.get("parameters") or {})
        # `"reveal": false` skips the reveal, so no Calculator Inspector window
        # is left open for the rest of an unattended run. It USED to be
        # load-bearing for a worse reason: the reveal ran `exec()` inside the
        # bus handler and starved every later subscriber (the Atom Inspector
        # got the dataset 67 s late, at quit). `PropertyPanel._reveal_after_dispatch`
        # fixed that, and the inspector is MODELESS now, so a reveal blocks
        # nothing -- but each one still opens a window (and a Chromium process),
        # and `expect_inspectors` is what counts them.
        if step.get("reveal", True):
            panel._pending_calculator_id = calculator_id
        panel._set_running(calculator_id, True)
        window._services.descriptor_service.run_calculator(
            molecule,
            CalculationRequest(
                calculator_id=calculator_id, molecule_uuid=molecule.uuid, parameters=parameters
            ),
        )

    def _do_calculator_walk(self, step: dict[str, Any]) -> None:
        """Start every calculator in a named group through ``run_calculator``.

        `{"do": "calculator_walk", "group": "sidecar"}` then ``jobs_wait``.
        ``pkasolver`` is the pKa sidecar only; ``sidecar`` adds ADMET and
        solubility. ORCA stays on ``qc_run``.
        """
        from openchem.app.inspector_dump import encode_inspect_dump
        from openchem.app.registry_walk import pkasolver_run_ids, sidecar_run_ids

        group = str(step.get("group") or "sidecar")
        pickers = {"pkasolver": pkasolver_run_ids, "sidecar": sidecar_run_ids}
        picker = pickers.get(group)
        if picker is None:
            logger.error("OPENCHEM_DRIVE: calculator_walk group %r is not pkasolver or sidecar", group)
            return
        ids = picker(self._window._services.calculator_registry.definitions())
        tag = str(step.get("tag", group))
        logger.warning(
            "OPENCHEM_DRIVE: calculator_walk[%s] %s",
            tag,
            encode_inspect_dump({"tag": tag, "group": group, "ids": ids}),
        )
        reveal = bool(step.get("reveal", False))
        for calculator_id in ids:
            self._do_calculator({"id": calculator_id, "reveal": reveal})
        expect = step.get("expect") or {}
        problems: list[str] = []
        if "at_least" in expect and len(ids) < int(expect["at_least"]):
            problems.append(f"{len(ids)} {group} calculators, expected at least {expect['at_least']}")
        if problems or expect:
            if self._record_assertion("calculator_walk", tag, not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT calculator_walk ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT calculator_walk FAILED[%s] -- %s", tag, "; ".join(problems))

    def _do_inspect(self, step: dict[str, Any]) -> None:
        """Open the Calculator Inspector on a per-atom calculator's result.

        `{"do": "inspect", "id": "gasteiger_charge_at_ph"}`, then
        `{"do": "shot", "widget": "inspector"}`.
        `"source": "result"` opens the Inspector from the panel's filed
        dataset after `calculator` + `jobs_wait`, and does not call
        `registry.compute`. The default `"source": "compute"` is the
        synchronous registry path.

        **`show()`, NEVER `exec()`.** `exec()` spins an event loop inside the
        handler -- the next step is never scheduled and an unattended run
        stalls on a window with nobody to close it. Same trap `lewis`
        documents. (The panel's own `_open_inspector` used to end in `exec()`
        and is modeless now; this step still builds the dialog itself so it
        can be photographed without the panel's title, cap and raise logic.)

        WHAT THIS DOES AND DOES NOT DRIVE, stated because it matters:
        it builds the real dialog from a real computed result, so what is
        photographed is the dialog as a user sees it. It does NOT go
        through the panel's reveal-and-click path, which is unchanged and
        covered by `tests/test_property_panel.py`.
        """
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication

        from openchem.domain.scientific_result import PerAtomDataset
        from openchem.ui.dialogs.calculator_inspector_dialog import (
            CalculatorInspectorDialog,
        )
        from openchem.chem.calculation_input import canonical_conformer

        self._dispose_driver_inspector()
        window = self._window
        panel = window._property_panel
        calculator_id = str(step["id"])
        definition = window._services.calculator_registry.get(calculator_id)
        if definition is None:
            logger.error("OPENCHEM_DRIVE: no calculator %r", calculator_id)
            return
        molecule = window._session.project.find_molecule(panel._selected_molecule_uuid)
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: no molecule selected for %r", calculator_id)
            return
        parameters = {p.name: p.default for p in definition.parameters}
        parameters.update(step.get("parameters") or {})
        # THE INPUT THE CALCULATOR DECLARES, through the registry. This read
        # the drawing for every calculator, so a 3D one was handed a flat
        # structure and the inspector photographed its refusal; and calling
        # `execution.compute` directly skipped the registry's dropping of
        # greyed-out parameters.
        from openchem.chem.calculation_input import resolve_calculation_input

        source = str(step.get("source") or "compute")
        quiet = bool(step.get("quiet"))
        complain = logger.warning if quiet else logger.error
        result = None
        if source == "result":
            from openchem.app.inspector_dump import panel_per_atom_result

            result = panel_per_atom_result(panel, calculator_id)
            if result is None:
                complain(
                    "OPENCHEM_DRIVE: inspect %s source=result but no PerAtomDataset is filed",
                    calculator_id,
                )
                return
        elif source == "compute":
            engine = window._services.chemistry_engine
            mol = resolve_calculation_input(engine, molecule, definition.calculation_input).mol
            # Synchronous registry.compute — after_ms does not make this async.
            try:
                result = window._services.calculator_registry.compute(
                    calculator_id, mol, molecule.uuid, parameters
                )
            except Exception as exc:  # noqa: BLE001 - a failed inspect must not abort the drive
                complain("OPENCHEM_DRIVE: inspect %s compute failed: %s", calculator_id, exc)
                return
        else:
            complain("OPENCHEM_DRIVE: inspect source %r is not compute or result", source)
            return
        if not isinstance(result, PerAtomDataset):
            complain(
                "OPENCHEM_DRIVE: inspect %s returned %s, not a per-atom dataset",
                calculator_id,
                type(result).__name__,
            )
            return
        best = canonical_conformer(molecule)
        dialog = CalculatorInspectorDialog(
            window._services.chemistry_engine,
            molecule,
            result,
            best.molblock if best is not None else None,
            window,
            # **THE CALLBACK THE REAL PATH PASSES.** Without it the dialog
            # HIDES its "Add to Project" button, so a driven run would have
            # photographed a dialog missing a control the application shows
            # -- and reported the absence as a product fact.
            on_add_structure=window._add_generated_structure,
        )
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog._requested_calculator_id = calculator_id
        dialog._inspect_molecule = molecule
        self._inspector = dialog
        self._inspector.show()
        QApplication.processEvents()
        logger.warning(
            "OPENCHEM_DRIVE: inspect %s source=%s -> %r",
            calculator_id,
            source,
            getattr(result, "name", ""),
        )

    def _do_inspect_walk(self, step: dict[str, Any]) -> None:
        """Open the Inspector on every in-process per-atom calculator.

        `{"do": "inspect_walk", "expect": {"inspect_at_least": 8}}`

        Sidecar and service (ORCA/docking) calculators are logged as skip,
        not computed. A compute that refuses is a warning, not a driver failure.
        """
        from openchem.app.inspector_dump import encode_inspect_dump
        from openchem.app.registry_walk import plan_counts, registry_inspect_plan

        registry = self._window._services.calculator_registry
        plan = registry_inspect_plan(registry.definitions())
        counts = plan_counts(plan)
        tag = str(step.get("tag", "registry"))
        logger.warning(
            "OPENCHEM_DRIVE: inspect_walk[%s] %s",
            tag,
            encode_inspect_dump({"tag": tag, "counts": counts, "plan": plan}),
        )
        opened = 0
        for row in plan:
            if row.get("action") != "inspect":
                continue
            self._do_inspect({"id": row["id"], "quiet": True})
            dialog = getattr(self, "_inspector", None)
            if dialog is None or getattr(dialog, "_view", None) is None:
                logger.warning("OPENCHEM_DRIVE: inspect_walk no dialog for %s", row["id"])
                continue
            opened += 1
            self._do_inspect_report({"tag": row["id"]})
        counts["opened"] = opened
        logger.warning("OPENCHEM_DRIVE: inspect_walk[%s] opened=%s", tag, opened)
        expect = step.get("expect") or {}
        problems: list[str] = []
        if "inspect_at_least" in expect and counts.get("inspect", 0) < int(expect["inspect_at_least"]):
            problems.append(
                f"{counts.get('inspect', 0)} inspect candidates, expected at least {expect['inspect_at_least']}"
            )
        if "opened_at_least" in expect and opened < int(expect["opened_at_least"]):
            problems.append(f"{opened} inspectors opened, expected at least {expect['opened_at_least']}")
        if "skip_sidecar_at_least" in expect and counts.get("skip_sidecar", 0) < int(
            expect["skip_sidecar_at_least"]
        ):
            problems.append(
                f"{counts.get('skip_sidecar', 0)} sidecar skips, expected at least {expect['skip_sidecar_at_least']}"
            )
        if "skip_service_at_least" in expect and counts.get("skip_service", 0) < int(
            expect["skip_service_at_least"]
        ):
            problems.append(
                f"{counts.get('skip_service', 0)} service skips, expected at least {expect['skip_service_at_least']}"
            )
        if problems or expect:
            if self._record_assertion("inspect_walk", tag, not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT inspect_walk ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT inspect_walk FAILED[%s] -- %s", tag, "; ".join(problems))

    def _dispose_driver_inspector(self) -> None:
        from openchem.app.inspector_dump import dispose_driver_inspector

        dispose_driver_inspector(getattr(self, "_inspector", None))
        self._inspector = None

    def _do_inspect_report(self, step: dict[str, Any]) -> None:
        """What the open Calculator Inspector is drawing, in words a screenshot cannot give.

        `{"do": "inspect_report", "tag": "ph", "select_row": 0, "filter": "N"}`

        Logs which structure the panes use (`structure=effective_structure`
        or the legacy stored conformer), its atom count and net charge, the
        2D pane's placement note and label count, the table's rows, and the
        dialog's size. `filter` and `select_row` drive the REAL table widgets,
        then report the atom the selection stands for. The 3D page's own
        label state arrives asynchronously in a second log line.
        """
        from PySide6.QtWidgets import QApplication

        from openchem.app.inspector_dump import encode_inspect_dump, evaluate_inspect_expect, inspect_dump

        dialog = getattr(self, "_inspector", None)
        view = getattr(dialog, "_view", None)
        if view is None or not hasattr(view, "_structure_source"):
            logger.error("OPENCHEM_DRIVE: inspect_report needs an `inspect` step on a per-atom result")
            return
        tag = step.get("tag", "")
        if "filter" in step:
            view._table_filter.setText(str(step["filter"]))
        if "select_row" in step and getattr(view, "_table", None) is not None:
            view._table.selectRow(int(step["select_row"]))
        QApplication.processEvents()
        molecule = getattr(dialog, "_inspect_molecule", None) or getattr(view, "_molecule", None)
        dump = inspect_dump(dialog, molecule, tag=str(tag))
        shown = dump.get("shown_3d") or {}
        atoms = shown.get("atom_count")
        charge = dump.get("formal_charge")
        labels_2d = (dump.get("table") or {}).get("labels_2d") or 0
        rows = (dump.get("table") or {}).get("visible_rows")
        logger.warning(
            "OPENCHEM_DRIVE: inspect_report[%s] structure=%s atoms=%s formal_charge=%s placement=%r "
            "labels_2d=%d table_rows=%s selected_atom=%s emphasised_2d=%s size=%dx%d depiction_charge=%s",
            tag, dump.get("structure_source"), atoms, charge, (dump.get("text") or {}).get("placement", ""),
            labels_2d, rows,
            (dump.get("table") or {}).get("selected_atom"), (dump.get("table") or {}).get("emphasised_atom"),
            dialog.width(), dialog.height(),
            dump.get("depiction_charge"),
        )
        logger.warning("OPENCHEM_DRIVE: inspect_report[%s] %s", tag, encode_inspect_dump(dump))
        expect = step.get("expect")
        problems = evaluate_inspect_expect(dump, expect)
        if problems is not None:
            if self._record_assertion("inspect_report", str(tag), not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT inspect_report ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT inspect_report FAILED[%s] -- %s", tag, "; ".join(problems))
        view._viewer3d._page.runJavaScript(
            "window.openchemViewer.labelState()",
            lambda state: logger.warning("OPENCHEM_DRIVE: inspect_report[%s] page=%s", tag, state),
        )
        if step.get("png"):
            # THE PAGE'S OWN RENDERING. A Qt grab of the dialog came back with
            # the 3D pane blank, and the 3D pane was exactly what needed looking
            # at: 3Dmol draws its labels into the WebGL canvas, so this has them.
            target = Path(str(step["png"]))

            def save(data_url: str) -> None:
                import base64

                size, _, data_url = (data_url or "").partition("|")
                logger.warning("OPENCHEM_DRIVE: inspect_report[%s] container=%s", tag, size)
                if not data_url or "," not in data_url:
                    logger.error("OPENCHEM_DRIVE: inspect_report[%s] no canvas image", tag)
                    return
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
                logger.warning("OPENCHEM_DRIVE: inspect_report[%s] wrote %s", tag, target)

            view._viewer3d._page.runJavaScript("viewer.resize(); viewer.render(); JSON.stringify([document.getElementById('viewer-container').clientWidth, document.getElementById('viewer-container').clientHeight]) + '|' + viewer.pngURI()", save)

    def _do_shot(self, step: dict[str, Any]) -> None:
        """Save a picture of the window from inside Qt.

        Cheap and needs nothing outside the process. It DOES capture
        `QWebEngineView` content -- measured, with Ketcher's rendered
        structure present in the grab -- which was worth checking rather
        than assuming, since the usual expectation is that it comes out
        blank. If a view ever does grab blank, `spikes/gui_drive/drive.ps1`'s
        `Save-AppShot` goes through `PrintWindow` instead and captures
        whatever the compositor has.
        """
        path = Path(str(step["path"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        target = self._window
        if step.get("widget") == "pka_view":
            from PySide6.QtWidgets import QApplication

            dialogs = [
                widget
                for widget in QApplication.topLevelWidgets()
                if type(widget).__name__ == "PkaViewDialog" and widget.isVisible()
            ]
            if not dialogs:
                logger.error("OPENCHEM_DRIVE: no pKa view open; run results open_viewer first")
                return
            target = dialogs[-1]
        elif step.get("widget") == "lewis":
            if self._lewis is None:
                logger.error("OPENCHEM_DRIVE: no Lewis dialog open; run {'do': 'lewis'}")
                return
            target = self._lewis
        elif step.get("widget") == "results":
            if getattr(self, "_results", None) is None:
                logger.error("OPENCHEM_DRIVE: no results window open; run {'do': 'results'}")
                return
            target = self._results
        elif step.get("widget") == "details":
            if getattr(self, "_details", None) is None:
                logger.error("OPENCHEM_DRIVE: no details dialog open; run {'do': 'details'}")
                return
            target = self._details
        elif step.get("widget") == "periodic":
            if getattr(self, "_periodic", None) is None:
                logger.error("OPENCHEM_DRIVE: no periodic table open; run {'do': 'periodic'}")
                return
            target = self._periodic
        elif step.get("widget") == "goal_wizard":
            if self._window._goal_wizard is None:
                logger.error("OPENCHEM_DRIVE: no goal wizard open; run {'do': 'goal_wizard'}")
                return
            target = self._window._goal_wizard
        elif step.get("widget") == "lewis_pairing":
            if self._window._lewis_pairing is None:
                logger.error("OPENCHEM_DRIVE: no Lewis pairing window open; run {'do': 'lewis_pairing'}")
                return
            target = self._window._lewis_pairing
        elif step.get("widget") == "salt_composition":
            if self._window._salt_composition is None:
                logger.error("OPENCHEM_DRIVE: no salt composition window open; run {'do': 'salt_composition'}")
                return
            target = self._window._salt_composition
        elif step.get("widget") == "project_table":
            # The one project table: the Batch dock.
            target = self._window._batch_panel._view
        elif step.get("widget") == "batch_table":
            # The Batch panel's own table view (grid, status line, export row), not the panel with its property picker.
            target = self._window._batch_panel._view
        elif step.get("widget") == "scores":
            if self._window._score_dialog is None:
                logger.error("OPENCHEM_DRIVE: no Derived Scores window open; run {'do': 'score_dialog'}")
                return
            target = self._window._score_dialog
        elif step.get("widget") == "template_library":
            if self._window._template_library is None:
                logger.error("OPENCHEM_DRIVE: no Template Library open; run {'do': 'template_library'}")
                return
            target = self._window._template_library
        elif step.get("widget") == "peptide_sequence":
            if self._window._peptide_sequence is None:
                logger.error("OPENCHEM_DRIVE: no Peptide Sequence open; run {'do': 'peptide_sequence'}")
                return
            target = self._window._peptide_sequence
        elif step.get("widget") == "results_reader":
            # The docked Results reader as the window builds it, not a second one: the same widget a person reads.
            target = self._window._results_view
        elif step.get("widget") == "compare_readers":
            readers = getattr(self._window, "_compare_readers", None)
            if readers is None or not readers.isVisible():
                logger.error(
                    "OPENCHEM_DRIVE: no Compare readers window; run {'do': 'compare_readers'}"
                )
                return
            target = readers
        elif step.get("widget") == "dialog":
            if getattr(self, "_dialog", None) is None:
                logger.error("OPENCHEM_DRIVE: no dialog open; run {'do': 'dialog', ...}")
                return
            target = self._dialog
        elif step.get("widget") == "inspector":
            if getattr(self, "_inspector", None) is None:
                logger.error("OPENCHEM_DRIVE: no inspector open; run {'do': 'inspect', ...}")
                return
            target = self._inspector
        elif step.get("widget") == "inspectors":
            # **EVERY OPEN CALCULATOR INSPECTOR IN ONE PICTURE, AT THEIR REAL RELATIVE
            # POSITIONS.** A single-widget grab cannot show whether two windows overlap,
            # which is the whole question when they are meant to stand side by side; a
            # screen grab would photograph whatever else is on the desktop. Each is
            # grabbed and painted onto one canvas, oldest first, so the newest is on top.
            from PySide6.QtGui import QColor, QPainter, QPixmap

            shown = []
            for reference in self._window._property_panel._inspector_windows.values():
                window = reference()
                try:
                    if window is not None and window.isVisible():
                        shown.append((window.x(), window.y(), window.grab()))
                except RuntimeError:
                    continue
            if not shown:
                logger.error("OPENCHEM_DRIVE: no inspector windows open; nothing to photograph")
                return
            left = min(x for x, _y, _pic in shown)
            top = min(y for _x, y, _pic in shown)
            right = max(x + pic.width() for x, _y, pic in shown)
            bottom = max(y + pic.height() for _x, y, pic in shown)
            canvas = QPixmap(right - left, bottom - top)
            canvas.fill(QColor("#888888"))
            painter = QPainter(canvas)
            for x, y, pic in shown:
                painter.drawPixmap(x - left, y - top, pic)
            painter.end()
            canvas.save(str(path))
            logger.warning("OPENCHEM_DRIVE: wrote %s (%d inspector window(s))", path, len(shown))
            return
        elif step.get("widget") == "spatial":
            if getattr(self, "_spatial", None) is None:
                logger.error("OPENCHEM_DRIVE: no spatial dialog open; run {'do': 'spatial'}")
                return
            target = self._spatial
        elif step.get("widget") == "popout":
            if getattr(self, "_popout", None) is None:
                logger.error("OPENCHEM_DRIVE: no detached view; run {'do': 'pop_out', ...}")
                return
            target = self._popout
        elif step.get("widget") == "results_list":
            # **THE DROPPED-DOWN LIST, WHICH NO WINDOW GRAB CAN REACH.** A
            # closed combo box paints one row, and its popup is a separate
            # top-level window, so neither `grab()` on the dialog nor
            # `PrintWindow` on the application captures the thing worth
            # looking at -- the section headings, and whether bold and
            # greyed read as unselectable rather than as broken entries.
            #
            # `view()` IS an ordinary widget, so grabbing it renders the
            # rows directly. `showPopup()` first, because an unshown view
            # has not been laid out and grabs at its default size -- the
            # trap this file records for `repaint()` and `resize()`.
            if getattr(self, "_results", None) is None:
                logger.error("OPENCHEM_DRIVE: no results window open; run {'do': 'results'}")
                return
            box = self._results._focus_box
            box.showPopup()
            target = box.view()
        target.grab().save(str(path))
        logger.warning("OPENCHEM_DRIVE: wrote %s", path)

    def _do_periodic(self, step: dict[str, Any]) -> None:
        """Open the periodic table, and optionally choose an element and mode.

        `{"do": "periodic", "element": "Po", "colour": "state", "tab": 1}`

        **`show()`, not `exec()`**, for the reason `_do_lewis` gives -- and
        here it costs nothing, because the dialog is non-modal in the
        application too. This drives the SAME window a user gets from
        Tools or from the editor's own PT button, which is the point: the
        panel suite has stayed green through three visibly broken layouts
        in this project, and every finding that matters about this table
        came from a magnified screenshot rather than a test.
        """
        from openchem.chem import element_palettes as palettes

        window = self._window
        window._show_periodic_table()
        dialog = getattr(window, "_periodic_table_dialog", None)
        if dialog is None:  # pragma: no cover - defensive
            logger.error("OPENCHEM_DRIVE: the periodic table did not open")
            return
        self._periodic = dialog

        colour = step.get("colour")
        if colour is not None:
            if colour not in palettes.PALETTE_ORDER:
                logger.error(
                    "OPENCHEM_DRIVE: unknown colour mode %r; have %s",
                    colour,
                    ", ".join(palettes.PALETTE_ORDER),
                )
            else:
                dialog._palette_combo.setCurrentIndex(
                    palettes.PALETTE_ORDER.index(colour)
                )
        if step.get("element"):
            dialog.select(str(step["element"]))
        if step.get("tab") is not None:
            dialog._tabs.setCurrentIndex(int(step["tab"]))
        if step.get("width") or step.get("height"):
            dialog.resize(int(step.get("width", 1000)), int(step.get("height", 860)))

        logger.warning(
            "OPENCHEM_DRIVE: periodic %s -- colour %s, tab %s, legend %r",
            dialog.selected_symbol(),
            dialog._palette_key,
            dialog._tabs.tabText(dialog._tabs.currentIndex()),
            dialog._legend.text(),
        )

    def _do_lewis(self, step: dict[str, Any]) -> None:
        """Open the Full Lewis Structure window on the selected molecule.

        **`show()`, not the menu action's `exec()`**, and that is the only
        difference from what a click gives. A modal `exec()` spins its own
        event loop inside this handler, so the step chain would not be
        scheduled again until somebody closed the dialog -- an unattended
        run would stall on a window with nobody to answer it, which is the
        same trap `quit()` set for an earlier scripted run.

        Everything that could be wrong is still exercised: the real build
        from the real molblock, the real renderer, and a real QSvgWidget
        drawing it -- which is the piece no test of the SVG string can
        check, since Qt's SVG renderer ignores attributes a browser
        honours.
        """
        from openchem.ui.dialogs.lewis_diagram_dialog import LewisDiagramDialog

        window = self._window
        molecule = window._current_molecule()
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: no molecule selected")
            return
        self._lewis = LewisDiagramDialog(
            molecule.molblock,
            display_name=molecule.display_name,
            structure_revision=window._services.structure_check_service.current_version(
                molecule.uuid
            ),
            parent=window,
        )
        if step.get("details"):
            self._lewis._details_button.setChecked(True)
        self._lewis.resize(int(step.get("width", 640)), int(step.get("height", 620)))
        self._lewis.show()
        logger.warning(
            "OPENCHEM_DRIVE: lewis %s -- %s",
            self._lewis.diagram.status.value,
            self._lewis.status_text(),
        )

    def _do_screen_run(self, step: dict[str, Any]) -> None:
        """Press the real Run button on the open screening dialog, then dump
        what the REAL service was handed.

        `{"do": "dialog", "name": "VirtualScreeningDialog"}` then
        `{"do": "screen_run", "receptor": 0}`

        **THE PREP DICT IS THE HALF NO SCREENSHOT CAN CARRY**, which is why
        this exists beside a `shot` rather than instead of one. A screen that
        leaves the co-crystallised ligand sitting in the pocket it defined
        looks exactly like a screen that removes it -- same table, same
        progress bar, scores 4 kcal/mol out and a ranking that can invert.
        `is_stripped_residue` measured that; nothing on screen shows it.

        Read off `ScreeningService`'s own attributes AFTER the button press,
        so it is what the service received rather than what the dialog
        believes it sent. Those are set synchronously by `request_screen`, so
        no wait is needed for this line even though the docking that follows
        takes minutes.

        **THE BUTTON, not `_start`.** A disabled Run button is logged rather
        than clicked, for the reason `dock_run` gives: Qt silently ignores a
        click on a disabled control, so without that check the run reports a
        healthy step and screens nothing.
        """
        dialog = self._dialog
        if dialog is None or not hasattr(dialog, "_run"):
            logger.error(
                "OPENCHEM_DRIVE: screen_run -- no screening dialog is open; "
                "run {'do': 'dialog', 'name': 'VirtualScreeningDialog'} first"
            )
            return
        index = step.get("receptor")
        if index is not None and dialog._receptor.count():
            dialog._receptor.setCurrentIndex(int(index) % dialog._receptor.count())
        receptor_name = dialog._receptor.currentText()
        # THE FOUR SEARCH CONTROLS, driven through the widgets rather than
        # around them. Setting `service._search_options` directly would prove
        # the service works and say nothing about whether the dialog reads
        # its own combos -- which is the exact defect a mutation found here,
        # surviving every test until a guard drove the real controls.
        #
        # A value that matches nothing is LOGGED rather than ignored, because
        # a silently-unset combo photographs identically to a correctly-set
        # one and the run would report a healthy step against the defaults.
        for key, widget in (
            ("exhaustiveness", dialog._search.exhaustiveness),
            ("scoring_function", dialog._search.scoring_function),
            ("rescore_with", dialog._search.rescore_with),
        ):
            if key not in step:
                continue
            found = widget.findData(step[key])
            if found < 0:
                logger.error(
                    "OPENCHEM_DRIVE: screen_run -- %s=%r matches no item; leaving it alone",
                    key, step[key],
                )
                continue
            widget.setCurrentIndex(found)
        if "seed" in step:
            dialog._search.seed.setValue(int(step["seed"]))
        if not dialog._run.isEnabled():
            logger.error("OPENCHEM_DRIVE: screen_run -- the Run button is DISABLED; not clicked")
            return
        dialog._run.click()

        service = self._window._services.screening_service
        logger.warning(
            "OPENCHEM_DRIVE: screen_run receptor=%r queued=%d poses=%s replicates=%s "
            "prep=%r box=%s",
            receptor_name,
            service._total,
            service._num_poses,
            service._replicates,
            service._prep_options,
            None if service._box is None else service._box.center,
        )
        # WHAT THE SERVICE RECEIVED, not what the dialog believes it sent --
        # the same distinction the prep dict above is read for. And the
        # PROTOCOL beside it, because `resolved` is a flag no screenshot can
        # carry: a protocol showing the requested settings and one showing
        # what actually ran render identically until a result lands.
        protocol = service._protocol
        logger.warning(
            "OPENCHEM_DRIVE: screen_run search=%r protocol_resolved=%s "
            "requested_exhaustiveness=%r requested_scoring=%r rescore=%r seed=%r",
            service._search_options,
            None if protocol is None else protocol.resolved,
            None if protocol is None else protocol.requested_exhaustiveness,
            None if protocol is None else protocol.requested_scoring_function,
            None if protocol is None else protocol.rescore_with,
            None if protocol is None else protocol.protocol_seed,
        )
        logger.warning("OPENCHEM_DRIVE: screen_run status=%r", dialog._status.text())

    def _do_jobs_wait(self, step: dict[str, Any]) -> None:
        """`{"do": "jobs_wait", "id": "gasteiger_charge_at_ph", "timeout_ms": 120000}`
        -- hold the script until Properties is idle, steadily for `quiet_ms`.

        Optional `id` waits for that calculator: no longer marked running, or
        a `PerAtomDataset` already filed (the running set can keep a producer
        id after the result has landed under another name). Without `id`, any
        running calculator keeps the wait going.

        **REPLACES A GUESSED `after_ms` AFTER `calculator`.** `inspect` with
        `"source": "result"` needs the filed dataset. Giving up is an ERROR.
        """
        import time

        panel = getattr(self._window, "_property_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: jobs_wait -- no Properties panel on this window")
            return
        self._jobs_wait = {
            "panel": panel,
            "id": str(step.get("id") or ""),
            "started": time.monotonic(),
            "deadline": time.monotonic() + int(step.get("timeout_ms", 120_000)) / 1000.0,
            "quiet": int(step.get("quiet_ms", 400)) / 1000.0,
            "quiet_since": None,
            "after_ms": int(step.get("after_ms", 500)),
        }
        self._hold_chain = True
        self._poll_jobs_wait()

    def _poll_jobs_wait(self) -> None:
        import time

        from openchem.app.inspector_dump import panel_per_atom_result

        wait = self._jobs_wait
        panel = wait["panel"]
        running = getattr(panel, "_running_calculator_ids", ()) or ()
        wanted = wait["id"]
        if wanted:
            busy = wanted in running and panel_per_atom_result(panel, wanted) is None
        else:
            busy = bool(running)
        now = time.monotonic()
        if busy:
            wait["quiet_since"] = None
        elif wait["quiet_since"] is None:
            wait["quiet_since"] = now
        timed_out = now >= wait["deadline"]
        idle_long_enough = wait["quiet_since"] is not None and now - wait["quiet_since"] >= wait["quiet"]
        if timed_out or idle_long_enough:
            logger.warning(
                "OPENCHEM_DRIVE: jobs_wait idle after %.1f s running=%s",
                now - wait["started"],
                sorted(getattr(panel, "_running_calculator_ids", ())),
            )
            if timed_out and busy:
                logger.error(
                    "OPENCHEM_DRIVE: jobs_wait gave up after %.0f s with %s still running",
                    now - wait["started"],
                    sorted(getattr(panel, "_running_calculator_ids", ())),
                )
            QTimer.singleShot(wait["after_ms"], self._window, self._run_next)
            return
        QTimer.singleShot(200, self._window, self._poll_jobs_wait)

    def _do_jobs_report(self, step: dict[str, Any]) -> None:
        """Dump what the Jobs panel SHOWS, plus whether it is still polling.

        `{"do": "jobs_report", "tag": "running"}`

        The polling state is the half no screenshot can carry, and it is the
        half this panel's bugs live in: a panel that leaked itself kept
        refreshing for the life of the process, and a visibility gate that
        never restarts the timer leaves a frozen list that looks exactly
        like an idle one. Both are `isActive()` and neither is visible.
        """
        window = self._window
        panel = window._jobs_panel
        dock = window._dock_by_panel_id("Jobs")
        tag = step.get("tag", "")
        table = panel._table
        rows = [
            " / ".join(
                (table.item(r, c).text() if table.item(r, c) is not None else "-")
                for c in range(3)
            )
            + (
                "  [Cancel enabled]"
                if getattr(table.cellWidget(r, 3), "isEnabled", lambda: False)()
                else "  [Cancel disabled]"
            )
            for r in range(table.rowCount())
        ]
        logger.warning(
            "OPENCHEM_DRIVE: jobs_report %s | dock visible=%s | panel visible=%s | "
            "polling=%s | rows=%d",
            tag,
            dock is not None and dock.isVisible(),
            panel.isVisible(),
            panel._timer.isActive(),
            table.rowCount(),
        )
        for row in rows:
            logger.warning("OPENCHEM_DRIVE: jobs_report %s | %s", tag, row)

    def _do_jobs_cancel(self, step: dict[str, Any]) -> None:
        """Press the real Cancel button in a row of the real table.

        `{"do": "jobs_cancel", "row": 0}`

        THE CONTROL, not the helper behind it. `JobsPanel._on_cancel_clicked`
        now reads which job it means off `sender()`, so calling it directly
        would pass `sender() is None` and prove nothing about the button
        being wired, which is exactly the thing that changed.
        """
        row = int(step.get("row", 0))
        button = self._window._jobs_panel._table.cellWidget(row, 3)
        if button is None:
            logger.error("OPENCHEM_DRIVE: jobs_cancel -- no button in row %d", row)
            return
        logger.warning(
            "OPENCHEM_DRIVE: jobs_cancel row %d (enabled=%s)", row, button.isEnabled()
        )
        button.click()

    # -- the synthesis panel (`plugins/synthesis_planner/`) -----------------------------------------

    def _synthesis_panel(self):
        """The REAL panel the plugin built, or None (logged) when it is not in the window."""
        from PySide6.QtWidgets import QWidget

        dock = self._window._plugin_panels.get("Synthesis")
        panel = None
        if dock is not None:
            panel = dock.widget() if type(dock.widget()).__name__ == "SynthesisPanel" else next((w for w in dock.findChildren(QWidget) if type(w).__name__ == "SynthesisPanel"), None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: no Synthesis panel (is the synthesis_planner plugin loaded?)")
        return panel

    def _do_synthesis_setup(self, step: dict[str, Any]) -> None:
        """Point the planner's settings at an installation for this run, or put them back.

        `{"do": "synthesis_setup", "python": "...", "config": "...", "expansion": "uspto", "stock": "zinc", "filter": "none"}`
        `{"do": "synthesis_setup", "python": "", "config": ""}`  -- "not set up", whatever the machine has
        `{"do": "synthesis_setup", "restore": true}`

        **THIS WRITES THE REAL SETTINGS REGISTRY**, the one the External Tools tab writes, because the panel reads them through the real provider. It
        shares `tool_path`'s bookkeeping: the first value of each key is remembered, `restore` puts every remembered key back (an unset one is
        removed), and so does `quit`, whatever else the script did.
        """
        if step.get("restore"):
            self._restore_tool_paths()
            self._tool_path_originals = {}
            return
        names = {"python": "aizynthfinder/python_path", "config": "aizynthfinder/config_path", "expansion": "aizynthfinder/expansion", "stock": "aizynthfinder/stock", "filter": "aizynthfinder/filter"}
        for field in ("python", "config"):
            if step.get(field) and not Path(str(step[field])).is_file():  # an empty value clears the key for this run, which is how a script pins "not set up"
                logger.error("OPENCHEM_DRIVE: synthesis_setup -- no file at %r", step[field])
                return
        settings = self._window._settings
        if not hasattr(self, "_tool_path_originals"):
            self._tool_path_originals: dict[str, Any] = {}
        for field, key in names.items():
            if field in step:
                self._tool_path_originals.setdefault(key, settings.get(key, None))
                settings.set(key, str(step[field]))
        logger.warning("OPENCHEM_DRIVE: synthesis_setup -- %s set for this run (the originals are put back at quit)", sorted(field for field in names if field in step))

    def _do_synthesis_panel(self, step: dict[str, Any]) -> None:
        """Show the synthesis panel, press its REAL buttons, and say what it shows.

        `{"do": "synthesis_panel", "tag": "after", "press": "plan", "route": 1, "step": 0, "expect": {...}}`

        `press` is `plan`, `cancel` or `rescreen`: the button's own `click()`, so the path a person's press takes (the configuration read off the GUI
        thread, then `request_plan` through the one service path, where the regulatory gate runs first) is the path driven. `route` and
        `step` select a row of the real lists, and `scroll` ("end", or a pixel offset) scrolls the panel inside its dock, and `details_scroll` does the same for the text box of what the planner said. `expect` keys: `status_contains`, `target_contains`, `routes`, `routes_at_least`, `steps`,
        `picture` (a picture is on screen), `picture_message_contains`, `warning` (the earlier-structure line is showing),
        `plan_enabled`, `cancel_enabled`, `rescreen_enabled`, `limitations_contain`, `limitations_exclude`, `details_contain`, `expansion`, `stock`, `filter` (the list's current text).
        """
        window = self._window
        window._on_panel_chosen("Synthesis")
        panel = self._synthesis_panel()
        if panel is None:
            return
        tag = str(step.get("tag", ""))
        press = step.get("press")
        if press == "plan":
            panel._plan_button.click()
        elif press == "cancel":
            panel._cancel_button.click()
        elif press == "rescreen":
            panel._rescreen_button.click()
        elif press:
            logger.error("OPENCHEM_DRIVE: synthesis_panel -- unknown press %r", press)
        if "route" in step:
            panel._routes.setCurrentRow(int(step["route"]))
        if "step" in step:
            panel._steps.setCurrentRow(int(step["step"]))
        if step.get("scroll"):
            # The panel scrolls inside its dock; a shot of the picture and the limitations needs it at the end.
            from PySide6.QtWidgets import QScrollArea

            bar = panel.findChild(QScrollArea).verticalScrollBar()
            bar.setValue(bar.maximum() if step["scroll"] == "end" else int(step["scroll"]))
        if step.get("details_scroll"):
            # The details box scrolls inside the panel, which scrolls inside its dock: a shot of its last lines (the alerts) needs it at the end too.
            bar = panel._details.verticalScrollBar()
            bar.setValue(bar.maximum() if step["details_scroll"] == "end" else int(step["details_scroll"]))
        report = {
            "target": panel._target_label.text().replace("\n", " | "),
            "status": panel._status.text(),
            "warning": "" if panel._warning.isHidden() else panel._warning.text(),
            "routes": panel._routes.count(),
            "steps": panel._steps.count(),
            "picture": not panel._picture.isHidden(),
            "picture_message": "" if panel._picture_message.isHidden() else panel._picture_message.text(),
            "plan_enabled": panel._plan_button.isEnabled(),
            "cancel_enabled": panel._cancel_button.isEnabled(),
            "rescreen_enabled": panel._rescreen_button.isEnabled(),
            "expansion": panel._expansion.currentText(),
            "stock": panel._stock.currentText(),
            "filter": panel._filter.currentText(),
            "version": panel._version_label.text(),
        }
        logger.warning("OPENCHEM_DRIVE: synthesis_panel %s | %s", tag, report)
        expect = step.get("expect") or {}
        problems: list[str] = []
        for key in ("routes", "steps", "picture", "plan_enabled", "cancel_enabled", "rescreen_enabled", "expansion", "stock", "filter"):
            if key in expect and report[key] != expect[key]:
                problems.append(f"{key} is {report[key]!r}, wanted {expect[key]!r}")
        if "routes_at_least" in expect and report["routes"] < int(expect["routes_at_least"]):
            problems.append(f"{report['routes']} route(s), wanted at least {expect['routes_at_least']}")
        if "warning" in expect and bool(report["warning"]) != bool(expect["warning"]):
            problems.append(f"warning showing is {bool(report['warning'])}, wanted {bool(expect['warning'])}")
        shown_text = {
            "status_contains": report["status"], "target_contains": report["target"], "picture_message_contains": report["picture_message"],
            "limitations_contain": panel._limitations.text(), "details_contain": panel._details.toPlainText(),
        }
        for key, text in shown_text.items():
            for wanted in ([expect[key]] if isinstance(expect.get(key), str) else expect.get(key, [])):
                if wanted not in text:
                    problems.append(f"{key}: {wanted!r} is not in {text[:200]!r}")
        for unwanted in ([expect["limitations_exclude"]] if isinstance(expect.get("limitations_exclude"), str) else expect.get("limitations_exclude", [])):
            if unwanted in panel._limitations.text():
                problems.append(f"limitations_exclude: {unwanted!r} is in the limitations")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT synthesis FAILED[%s] -- %s", tag, "; ".join(problems)[:800])
        else:
            logger.warning("OPENCHEM_DRIVE: EXPECT synthesis ok[%s]", tag)

    def _do_qc_fixture_run(self, step: dict[str, Any]) -> None:
        """Give the selected molecule an ORCA run in the project's own run store without starting ORCA, so a script can read what the assistant is told about runs.

        `{"do": "qc_fixture_run", "run_id": "fixture-optfreq", "fixture": "pa_water_optfreq", "status": "completed", "age_s": 600, "warnings": ["..."]}`

        A `completed` run is the REAL provider's reading (`parse_output`, `parse_vibrational_spectrum`) of a committed real ORCA output in `tests/fixtures/orca/`, recorded the way the service records a finished job
        (`ResultStoreService.record_quantum_chemistry_run`), on the molecule's drawing as it stands now; `failed` and `cancelled` runs hold no outputs, as the service writes them. The fixture's molecule must be the
        selected one (the water of `pa_water_optfreq`): the provider reads the geometry into the molecule it is given.
        """
        import time
        from pathlib import Path as _Path

        from openchem.chem.orca_engine import OrcaQuantumEngineProvider
        from openchem.domain.quantum_chemistry_run import OutputStatus, QuantumChemistryRun, RunStatus, new_run_id

        window = self._window
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        store_service = window._services.result_store_service
        if molecule is None or store_service is None:
            logger.error("OPENCHEM_DRIVE: qc_fixture_run -- no molecule selected, or no result store")
            return
        status = RunStatus(str(step.get("status", "completed")))
        calc_type = str(step.get("calc_type", "opt_freq"))
        kind = str(step.get("input", "drawing"))
        started = time.time() - float(step.get("age_s", 60.0))
        run = QuantumChemistryRun(
            run_id=str(step.get("run_id") or new_run_id()), molecule_uuid=molecule.uuid, calc_type=calc_type, method_basis=str(step.get("method_basis", "B3LYP def2-SVP")),
            charge=int(step.get("charge", 0)), multiplicity=int(step.get("multiplicity", 1)), calculation_input=kind,
            input_fingerprint=store_service.fingerprints_for(molecule)[kind], input_molblock=molecule.molblock, started_at=started, completed_at=started + 7.0,
            status=status, warnings=[str(w) for w in step.get("warnings", [])],
        )
        if status in (RunStatus.COMPLETED, RunStatus.COMPLETED_WITH_WARNINGS):
            engine = window._services.chemistry_engine
            mol = engine.mol_from_molblock(engine.molblock_with_explicit_hydrogens(molecule.molblock))
            text = (_Path("tests") / "fixtures" / "orca" / f"{step.get('fixture', 'pa_water_optfreq')}.out").read_text(encoding="utf-8", errors="replace")
            provider = OrcaQuantumEngineProvider()
            descriptors, _conformer = provider.parse_output(text, mol, molecule.uuid, calc_type)
            run.results["descriptors"] = list(descriptors)
            run.output_status["descriptors"] = OutputStatus.AVAILABLE
            vibrational = provider.parse_vibrational_spectrum(text, mol, molecule.uuid, calc_type)
            if vibrational is not None:
                run.results["vibrational_spectrum"] = vibrational
                run.output_status["vibrational_spectrum"] = OutputStatus.AVAILABLE
            else:
                run.output_status["vibrational_spectrum"] = OutputStatus.NOT_PRODUCED
        store_service.record_quantum_chemistry_run(run)
        logger.warning("OPENCHEM_DRIVE: qc_fixture_run -- %s stored for %s (%s, %s)", run.run_id, molecule.display_name, calc_type, status.value)

    def _do_synthesis_fixture_plan(self, step: dict[str, Any]) -> None:
        """Give the selected molecule a plan a real planner once made, so a script can save, reopen and read a plan without the planner.

        `{"do": "synthesis_fixture_plan", "fixture": "aspirin_it100", "screen": true}`

        The plan is the real parser's reading (`parse_document`) of a saved planner output in `benchmarks/synthesis/fixtures/`, screened by the real
        annotator when `screen` is set, and stored the way a finished search stores one (`_store_and_announce`: the service's own write and the
        `SynthesisRouteReady` the window marks the project unsaved on). The fixture's target must be the selected molecule's structure; a script that
        names another one has made a plan for a different molecule, which is what `result_for` then calls an earlier plan.
        """
        from openchem.chem import aizynth_planner as planner
        from openchem.chem.synthesis_gate import annotate_route_set
        from openchem.domain.synthesis_route import SearchLimits, TargetIdentity

        window = self._window
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        service = window._services.synthesis_planning_service
        if molecule is None or service is None:
            logger.error("OPENCHEM_DRIVE: synthesis_fixture_plan -- no molecule selected, or no planning service")
            return
        path = Path("benchmarks") / "synthesis" / "fixtures" / f"{step.get('fixture', 'aspirin_it100')}.json"
        document = json.loads(path.read_text(encoding="utf-8"))
        document["schema"] = planner.RUN_SCHEMA
        document["limits"].setdefault("all_routes", False)
        document.pop("route_count", None)
        limits = document["limits"]
        selection = document["identity"]["selection"]
        request = planner.PlanRequest(
            target_smiles=document["target"],
            config={"expansion": {"uspto": ["m.onnx", "t.csv.gz"]}, "stock": {"zinc": "s.hdf5"}},
            stock=selection["stock"],
            expansion="uspto",
            filter=None if selection["filter"] == "none" else selection["filter"],
            limits=SearchLimits(iteration_limit=limits["iteration_limit"], time_limit_seconds=limits["time_limit"], max_transforms=limits["max_transforms"]),
        )
        target = TargetIdentity(molecule_uuid=molecule.uuid, canonical_smiles=molecule.canonical_smiles, fingerprint="drive-fixture")
        plan = planner.parse_document(document, request, target)
        if step.get("screen"):
            plan = annotate_route_set(plan)
        service._store_and_announce(plan)
        logger.warning("OPENCHEM_DRIVE: synthesis_fixture_plan -- %s stored for %s (%d route(s), status %s)", path.stem, molecule.display_name, len(plan.routes), plan.status.value)

    def _do_conformers(self, step: dict[str, Any]) -> None:
        """Generate conformers through the real service.

        Goes through `ConformerService`, so the whole chain a user gets
        runs: the service publishes `ConformersReady`, `MainWindow` pushes
        `SetConformersCommand`, that publishes `ConformersChanged`, and
        the descriptor request follows. That chain is the reason this step
        exists -- it is the only route to the `GEOMETRY` descriptor path,
        and nothing shorter exercises it.
        """
        window = self._window
        molecule = window._session.project.find_molecule(
            window._property_panel._selected_molecule_uuid
        )
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: no molecule selected for conformers")
            return
        options = None
        optimize_lowest = False
        optimize_provider = "orca"
        if step.get("with_settings") or "optimize_lowest" in step:
            # What the viewer's button would ask with, from Settings > Conformers: the SAME dialog the button builds,
            # never shown (a step must not `exec()` a modal).
            dialog = window._viewer3d.options_dialog()
            options = dialog.options()
            if "optimize_lowest" in step:
                # THE CHECKBOX, not the argument behind it: the window has to offer the step, and a greyed box takes
                # no tick (`optimize_lowest()` is then False, which is what a person would get).
                check = dialog._orca_check
                if check is None:
                    logger.error("OPENCHEM_DRIVE: conformers -- the Generate window has no ORCA checkbox")
                else:
                    check.setChecked(bool(step["optimize_lowest"]))
            if step.get("optimize_engine") is not None:
                # THE ENGINE BOX of the window (offered only with two or more engines set up).
                combo = dialog._engine_combo
                index = -1 if combo is None else combo.findData(str(step["optimize_engine"]))
                if index < 0:
                    logger.error("OPENCHEM_DRIVE: conformers -- the Generate window has no engine %r to choose", step["optimize_engine"])
                else:
                    combo.setCurrentIndex(index)
            optimize_lowest = dialog.optimize_lowest()
            optimize_provider = dialog.optimize_provider()
            engines = [] if dialog._engine_combo is None else [dialog._engine_combo.itemData(i) for i in range(dialog._engine_combo.count())]
            logger.warning("OPENCHEM_DRIVE: conformers window | engines=%r chosen=%s", engines, optimize_provider)
            check, note = dialog._orca_check, dialog._orca_note
            offered_enabled = check is not None and check.isEnabled()
            offered_text = note.text() if note is not None else ""
            logger.warning(
                "OPENCHEM_DRIVE: conformers window | orca_box=%s enabled=%s ticked=%s | %r",
                check is not None, offered_enabled, optimize_lowest, offered_text,
            )
            expect = step.get("expect_offer") or {}
            if "available" in expect and bool(expect["available"]) != offered_enabled:
                logger.error(
                    "OPENCHEM_DRIVE: EXPECT conformers offer FAILED -- available is %s, wanted %s",
                    offered_enabled, expect["available"],
                )
            for needle in expect.get("text_contains", []):
                if needle not in offered_text:
                    logger.error("OPENCHEM_DRIVE: EXPECT conformers offer FAILED -- %r lacks %r", offered_text, needle)
        window._services.conformer_service.request_conformers(
            molecule,
            num_conformers=int(step.get("count", 3)),
            optimize=bool(step.get("optimize", True)),
            num_embeddings=step.get("embeddings"),
            options=options,
            optimize_lowest=optimize_lowest,
            optimize_provider=optimize_provider,
        )

    def _do_conformers_finish(self, step: dict[str, Any]) -> None:
        """Press the REAL "Finish now" button in the 3D viewer, after asserting what it and the readout say.

        `{"do": "conformers_finish", "tag": "mid", "expect": {"enabled": true, "readout_contains": ["found"]}}`

        THE BUTTON, not `ConformerService.finish_early` behind it, for the `jobs_cancel` reason: the wiring from the
        click to the service is what is under test. The readout and the button state are logged FIRST, as they are the
        things a screenshot cannot say (a label that reads right and a button that is greyed).
        """
        viewer = self._window._viewer3d
        if step.get("show"):
            # The 3D TAB, or a shot photographs the 2D editor (the same trap `overlay` documents).
            tabs = viewer.parent()
            while tabs is not None and not hasattr(tabs, "setCurrentWidget"):
                tabs = tabs.parent()
            if tabs is not None:
                tabs.setCurrentWidget(viewer)
        button = viewer._finish_button
        readout = viewer._status_label.text()
        tag = step.get("tag", "")
        logger.warning(
            "OPENCHEM_DRIVE: conformers_finish %s | enabled=%s | readout=%r", tag, button.isEnabled(), readout
        )
        expect = step.get("expect") or {}
        ok = True
        if "enabled" in expect and bool(expect["enabled"]) != button.isEnabled():
            ok = False
        for needle in expect.get("readout_contains", []):
            if needle not in readout:
                ok = False
        if expect:
            (logger.warning if ok else logger.error)(
                "OPENCHEM_DRIVE: EXPECT conformers_finish %s %s", tag, "ok" if ok else "FAILED"
            )
        if step.get("press", True) and button.isEnabled():
            button.click()

    def _do_canvas_edit(self, step: dict[str, Any]) -> None:
        """`{"do": "canvas_edit", "star": {"centre": "Cl", "ligand": "F", "count": 3}, "expect": {...}}`
        -- the canvas reports a drawing, through `MoleculeEditorWidget.apply_edited_molblock`, the very method
        the editor calls once Ketcher has handed over a molfile.

        `star` is one centre with `count` ligands round it, the shape of ClF3 or XeF4 (no SMILES route can
        make these: RDKit refuses a chlorine with three bonds). `expect` may hold `"smiles_equals"` and
        `"rejected": true|false` (whether the editor said the drawing was not applied). A mismatch is an
        ERROR line, which `expect_clean` then fails the run on.
        """
        import math

        window = self._window
        editor = window._editor
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        tag = str(step.get("tag", ""))
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: canvas_edit %s -- no molecule selected", tag)
            return
        star = step.get("star") or {}
        centre, ligand, count = str(star.get("centre", "")), str(star.get("ligand", "")), int(star.get("count", 0))
        if not centre or not ligand or count < 1:
            logger.error("OPENCHEM_DRIVE: canvas_edit %s needs star {centre, ligand, count}", tag)
            return
        atoms = [f"    0.0000    0.0000    0.0000 {centre:<3} 0  0  0  0  0  0  0  0  0  0  0  0"]
        for i in range(count):
            a = 2 * math.pi * i / count
            atoms.append(f"{math.cos(a):10.4f}{math.sin(a):10.4f}    0.0000 {ligand:<3} 0  0  0  0  0  0  0  0  0  0  0  0")
        bonds = [f"{1:3d}{i + 2:3d}  1  0" for i in range(count)]
        molblock = (
            f"\n  drive\n\n{count + 1:3d}{count:3d}  0  0  0  0  0  0  0  0999 V2000\n"
            + "\n".join(atoms) + "\n" + "\n".join(bonds) + "\nM  END\n"
        )
        reasons: list[str] = []
        editor.edit_rejected.connect(reasons.append)
        try:
            editor.apply_edited_molblock(molblock)
        finally:
            editor.edit_rejected.disconnect(reasons.append)
        rejected = any(reasons)
        logger.warning(
            "OPENCHEM_DRIVE: canvas_edit %s | smiles=%s rejected=%s %s",
            tag, molecule.canonical_smiles, rejected, next((r for r in reasons if r), ""),
        )
        expect = step.get("expect") or {}
        if "smiles_equals" in expect and molecule.canonical_smiles != expect["smiles_equals"]:
            logger.error(
                "OPENCHEM_DRIVE: EXPECT canvas_edit %s FAILED -- smiles is %r, wanted %r",
                tag, molecule.canonical_smiles, expect["smiles_equals"],
            )
        if "rejected" in expect and rejected != bool(expect["rejected"]):
            logger.error("OPENCHEM_DRIVE: EXPECT canvas_edit %s FAILED -- rejected is %r", tag, rejected)

    def _do_conformers_provenance(self, step: dict[str, Any]) -> None:
        """Log how the selected molecule's conformer run ended, from the stored record.

        `{"do": "conformers_provenance", "tag": "after", "expect": {"stop_reason": "finished_early"}}`
        """
        window = self._window
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        tag = step.get("tag", "")
        if molecule is None or not molecule.conformers or molecule.conformers[0].provenance is None:
            logger.error("OPENCHEM_DRIVE: conformers_provenance %s -- no conformers with a record", tag)
            return
        parameters = molecule.conformers[0].provenance.parameters
        logger.warning(
            "OPENCHEM_DRIVE: conformers_provenance %s | stop=%s attempted=%s distinct=%s returned=%s",
            tag, parameters.get("stop_reason"), parameters.get("conformers_attempted"),
            parameters.get("conformers_distinct"), parameters.get("conformers_returned"),
        )
        for key, value in (step.get("expect") or {}).items():
            if parameters.get(key) != value:
                logger.error(
                    "OPENCHEM_DRIVE: EXPECT conformers_provenance %s FAILED -- %s is %r, wanted %r",
                    tag, key, parameters.get(key), value,
                )

    def _do_expect_conformers(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_conformers", "min": 3}` -- the selected molecule HOLDS at least
        that many conformers. A scenario that asks for conformers and reads memory
        afterwards would pass on a run where none were made, which is the failure a
        census cannot see on its own."""
        window = self._window
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        held = len(molecule.conformers) if molecule is not None else 0
        wanted = int(step.get("min", 1))
        ok = self._record_assertion("expect_conformers", str(step.get("tag", "")), held >= wanted,
                                    f"{held} conformer(s), wanted at least {wanted}")
        if ok:
            logger.warning("OPENCHEM_DRIVE: EXPECT conformers ok -- %d", held)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT conformers FAILED -- %d held, wanted at least %d", held, wanted)

    def _do_view_3d(self, step: dict[str, Any]) -> None:
        """`{"do": "view_3d"}` brings the 3D viewer's tab to the front (the viewer shares a
        tab group with the 2D editor, and a hidden web view is not the cost a person pays);
        `{"do": "view_3d", "show": false}` puts the 2D editor back."""
        window = self._window
        target = window._viewer3d if step.get("show", True) else window._editor
        tabs = target.parent()
        while tabs is not None and not hasattr(tabs, "setCurrentWidget"):
            tabs = tabs.parent()
        if tabs is None:
            logger.error("OPENCHEM_DRIVE: view_3d: no tab group above %s", type(target).__name__)
            return
        # How long the call ITSELF blocks, recorded per switch: a stall the heartbeat sees could
        # be this synchronous call or work queued behind it, and the two have different fixes.
        import time

        started = time.perf_counter()
        tabs.setCurrentWidget(target)
        self._measurements.setdefault("view_3d", []).append({
            "show": bool(step.get("show", True)),
            "call_ms": round((time.perf_counter() - started) * 1000.0, 1),
        })

    def _do_overlay(self, step: dict[str, Any]) -> None:
        """Turn the 3D viewer's shape overlay on, and optionally step.

        Drives the REAL chain: the panel's result, the service's
        recompute on the DISPLAYED conformer, and the page drawing it.
        `step` advances that many conformers afterwards, which is the
        case worth seeing -- the arrow must follow the molecule rather
        than staying where the first conformer put it.
        """
        viewer = self._window._viewer3d
        # THE 3D TAB, or the shot photographs the 2D editor and the
        # overlay looks broken when it is merely off-screen -- which is
        # exactly what the first run of this step did.
        tabs = viewer.parent()
        while tabs is not None and not hasattr(tabs, "setCurrentWidget"):
            tabs = tabs.parent()
        if tabs is not None:
            tabs.setCurrentWidget(viewer)
        viewer._overlay_check.setChecked(bool(step.get("on", True)))
        if "gallery" in step:
            # **AFTER the overlay, and that ordering is the whole point of
            # the key.** It puts the gallery through its FIRST render with
            # requests already in flight, so the grid is still building
            # when the answers arrive -- which is the ordinary case (a
            # ~5 ms recompute against a build that waits tens of ms) and
            # the one `loadGrid`'s replay exists for. A script that ticked
            # the gallery first and the overlay afterwards would draw via
            # the already-built path and never reach it.
            viewer._gallery_check.setChecked(bool(step["gallery"]))
        for _ in range(int(step.get("step", 0))):
            viewer._show_next_conformer()
        logger.warning(
            "OPENCHEM_DRIVE: overlay on=%s enabled=%s reports=%d gallery=%s status=%r",
            viewer._overlay_check.isChecked(),
            viewer._overlay_check.isEnabled(),
            len(viewer._spatial_reports),
            viewer._gallery_check.isChecked(),
            viewer._status_label.text(),
        )
        if viewer._gallery_check.isChecked():
            self._report_gallery_cells(viewer)

    def _report_gallery_cells(self, viewer: Any) -> None:
        """Ask the PAGE what it drew per cell, and how many grids it built.

        What Python believes it sent is exactly what was already green
        while the gallery drew nothing, so the useful number comes from
        `drawnGridShapes` -- the page's own mirror of what reached a cell.
        `gridBuilds` comes with it because a superseded build is invisible
        in a screenshot and costs a whole `createViewerGrid`.

        Asynchronous, so give the step an `after_ms` long enough for the
        answer to reach the log. A STRING, because `runJavaScript` on this
        Qt build marshals primitives only.
        """
        page = viewer._backend._page
        page.runJavaScript(
            "JSON.stringify(Object.keys(drawnGridShapes).map(function (k) {"
            " return k + ':' + (drawnGridShapes[k] || []).length; }))",
            lambda value: logger.warning("OPENCHEM_DRIVE: cells drawn %s", value),
        )
        page.runJavaScript(
            "String(gridBuilds)",
            lambda value: logger.warning("OPENCHEM_DRIVE: grid builds %s", value),
        )

    def _do_spatial(self, step: dict[str, Any]) -> None:
        """Open the spatial-result dialog for the selected molecule's dipole.

        **`show()`, not `exec()`** -- `_do_lewis` explains why a modal
        stalls an unattended run. The whole real chain runs: the actual
        calculator on the actual stored conformer, the annotation it
        declares, the real dialog, the real page drawing the arrow. This
        is the live half the renderer tests cannot cover: they drive the
        page directly, and only a run like this proves the panel's
        routing hands the dialog the same conformer the calculator saw.
        """
        from openchem.chem.dipole import compute_dipole_moment
        from openchem.chem.calculation_input import canonical_conformer
        from openchem.ui.dialogs.spatial_result_dialog import SpatialResultDialog

        window = self._window
        molecule = window._session.project.find_molecule(
            window._property_panel._selected_molecule_uuid
        )
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: no molecule selected for spatial")
            return
        best = canonical_conformer(molecule)
        if best is None or not best.molblock:
            logger.error("OPENCHEM_DRIVE: no conformer to draw on; run {'do': 'conformers'} first")
            return
        mol = window._services.chemistry_engine.mol_from_molblock(best.molblock)
        report = compute_dipole_moment(mol, molecule.uuid)
        logger.warning(
            "OPENCHEM_DRIVE: dipole %s, %d spatial annotation(s)",
            report.provenance.parameters.get("debye"),
            len(report.spatial),
        )
        self._spatial = SpatialResultDialog(report, best.molblock, window)
        self._spatial.show()

    def _do_results(self, step: dict[str, Any]) -> None:
        """Show the results reader, optionally focused on one report.

        `{"do": "results", "focus": "elemental_analysis"}`, then
        `{"do": "shot", "widget": "results"}`.

        **IT GOES THROUGH THE PANEL'S OWN ROUTE, NOT THE READER'S API.**
        Calling `set_reports` on the view here would prove the view renders
        and say nothing about the thing that changed: which reports the
        panel hands it, which version it compares them against, and whether
        the reader is the one that later results land in. That is the
        `jobs_cancel` rule -- press the control, not the handler behind it.

        It LOGS what the reader is showing, because two of this feature's
        states photograph identically. A reader with one calculator's facts
        and one focused on a calculator OUT OF SIX look the same in a
        screenshot, and a stale badge is a few pixels of text.
        """
        panel = self._window._property_panel
        if step.get("stay") and getattr(self, "_results", None) is not None:
            window = self._results
            if "search" in step:
                window._selector_search.setText(str(step.get("search") or ""))
            if step.get("jump"):
                self._click_results_button(window, "sectionJump", str(step["jump"]))
            if step.get("show_all"):
                window._all_results_button.click()
            if step.get("open_link"):
                self._click_results_link(window, str(step["open_link"]))
            if step.get("open_viewer"):
                window._open_button.click()
            self._assert_results(window, step)
            return
        if step.get("close"):
            # **RETURNS A DETACHED READER RATHER THAN DESTROYING ONE.** The
            # reader is persistent now, so there is no close -- what this
            # step meant (put it away and prove the position survives) is
            # `return_home`, and the position has to survive that too.
            self._window._results_host.return_home()
            self._results = None
            logger.warning("OPENCHEM_DRIVE: results tag=%s RETURNED", step.get("tag", ""))
            return
        panel._show_in_reader(focus=str(step.get("focus") or ""))
        window = panel._attached_reader
        if window is None:
            logger.error("OPENCHEM_DRIVE: no results reader attached to the panel")
            return
        self._results = window
        # **WHERE THE READER IS, WHICH NO SCREENSHOT CARRIES.** A docked
        # reader and a detached one holding the same report photograph
        # almost identically, and `reveal_results` picks between three
        # outcomes -- raise, do nothing, detach -- that differ only in
        # which window the pixels end up in. So the flag is logged, and
        # the detached window is handed to `shot widget=popout`, which
        # otherwise only knows about a window the HARNESS opened.
        host = getattr(self._window, "_results_host", None)
        detached = bool(host is not None and host.is_popped_out())
        if detached:
            self._popout = host.window()
        logger.warning(
            "OPENCHEM_DRIVE: results reader detached=%s dock_hidden=%s",
            detached,
            self._window._results_dock.isHidden(),
        )
        # THE SELECTOR SEARCH, TYPED INTO THE REAL BOX. `setText` is what a
        # user's keystrokes reach, and it fires the handler that rebuilds and
        # remembers -- calling `_rebuild_focus_box` here would prove the list
        # can be filtered and say nothing about the control being wired to it.
        if "search" in step:
            window._selector_search.setText(str(step.get("search") or ""))
        merged = window.merged()
        # **THE OPEN BUTTON'S WORDS, because that is the whole of what a row
        # offers.** A result kind that has a viewer and a row that SAYS so are
        # different states, and they photograph the same at this size -- which
        # is how "there's no way to work on a tautomer" was reported by
        # someone whose screen was showing the button that does it.
        logger.warning(
            "OPENCHEM_DRIVE: results open_button visible=%s text=%r",
            window._open_button.isVisible(),
            window._open_button.text(),
        )
        logger.warning(
            "OPENCHEM_DRIVE: results tag=%s reports=%d facts=%d charts=%d "
            "focus=%r stale=%s version=%s",
            step.get("tag", ""),
            len(merged.reports),
            len(merged.facts),
            len(merged.charts()),
            window.focus(),
            list(merged.stale_report_ids()),
            merged.structure_version,
        )
        for report in merged.reports:
            logger.warning(
                "OPENCHEM_DRIVE:   %s (%s) facts=%d charts=%d%s",
                merged.name_for(report.report_id),
                report.report_id,
                len(report.facts),
                len(getattr(report, "charts", ()) or ()),
                " STALE" if merged.is_stale(report) else "",
            )
        self._log_results_selector(window)
        self._log_results_visualizations(window)
        self._log_results_copy(window)
        if step.get("jump"):
            self._click_results_button(window, "sectionJump", str(step["jump"]))
        if step.get("show_all"):
            window._all_results_button.click()
        if step.get("open_link"):
            self._click_results_link(window, str(step["open_link"]))
        if step.get("open_viewer"):
            window._open_button.click()
        if "open_visual" in step:
            self._press_visual_open(window, int(step.get("open_visual") or 0))
        self._assert_results(window, step)

    def _assert_results(self, window: Any, step: dict[str, Any]) -> None:
        from openchem.app.results_dump import encode_results_dump, evaluate_results_expect, results_dump

        host = getattr(self._window, "_results_host", None)
        dock = getattr(self._window, "_results_dock", None)
        dump = results_dump(
            window,
            tag=str(step.get("tag", "")),
            detached=bool(host.is_popped_out()) if host is not None else None,
            dock_hidden=bool(dock.isHidden()) if dock is not None else None,
        )
        logger.warning(
            "OPENCHEM_DRIVE: results after tag=%s focus=%r search=%r all_results_visible=%s jumps=%s",
            step.get("tag", ""), dump.get("focus"), dump.get("search"),
            dump.get("all_results_visible"), dump.get("jumps"),
        )
        logger.warning("OPENCHEM_DRIVE: results_dump[%s] %s", step.get("tag", ""), encode_results_dump(dump))
        problems = evaluate_results_expect(dump, step.get("expect"))
        if problems is not None:
            if self._record_assertion("results", str(step.get("tag", "")), not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT results ok[%s]", step.get("tag", ""))
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT results FAILED[%s] -- %s", step.get("tag", ""), "; ".join(problems))

    def _click_results_button(self, window: Any, object_name: str, needle: str) -> None:
        """Press a real reader button whose object name matches and whose text contains `needle`."""
        from PySide6.QtWidgets import QPushButton

        wanted = needle.casefold()
        buttons = [
            button for button in window._view.findChildren(QPushButton, object_name)
            if button.text().casefold() == wanted
        ]
        if not buttons:
            buttons = [
                button for button in window._view.findChildren(QPushButton, object_name)
                if wanted in button.text().casefold()
            ]
        if not buttons:
            logger.error("OPENCHEM_DRIVE: results has no %s button containing %r", object_name, needle)
            return
        buttons[0].click()

    def _click_results_link(self, window: Any, needle: str) -> None:
        """Press a fact's real Open button, matched on the tooltip (the button itself is '>')."""
        from PySide6.QtWidgets import QPushButton

        wanted = needle.casefold()
        buttons = [
            button for button in window.findChildren(QPushButton)
            if button.property("fact_link") is not None and wanted in button.toolTip().casefold()
        ]
        if not buttons:
            logger.error("OPENCHEM_DRIVE: results has no fact link whose tip contains %r", needle)
            return
        buttons[0].click()

    def _do_nmr_panes(self, step: dict[str, Any]) -> None:
        """Press Hide 2D / Hide 3D on the open NMR viewer and read what is actually hidden.

        `{"do": "nmr_panes", "hide": ["2d"], "tag": "hide-2d", "expect": {"2d": false, "3d": true, "splitter": true}}`
        `hide` is which pictures to hide (`2d`, `3d`); `"reset": true` presses Reset Settings instead.
        """
        from PySide6.QtWidgets import QApplication

        dialogs = [widget for widget in QApplication.topLevelWidgets() if type(widget).__name__ == "NmrViewDialog" and widget.isVisible()]
        if not dialogs:
            logger.error("OPENCHEM_DRIVE: nmr_panes needs an open NMR view")
            return
        view = dialogs[-1].view
        if step.get("reset"):
            view._reset_settings_action.trigger()
        for which in step.get("hide") or []:
            action = {"2d": view._hide_2d_action, "3d": view._hide_3d_action}.get(str(which))
            if action is None:
                logger.error("OPENCHEM_DRIVE: nmr_panes has no pane %r", which)
                continue
            if not action.isChecked():
                action.trigger()
        QApplication.processEvents()
        from openchem.app.nmr_dump import encode_nmr_dump, evaluate_nmr_expect, nmr_dump

        dump = nmr_dump(view, tag=str(step.get("tag", "")))
        logger.warning(
            "OPENCHEM_DRIVE: nmr_panes[%s] 2d=%s 3d=%s splitter=%s spectrum=%s table=%s floor=%s",
            step.get("tag", ""), dump.get("2d"), dump.get("3d"), dump.get("splitter"),
            dump.get("spectrum"), dump.get("table"), dump.get("floor"),
        )
        logger.warning("OPENCHEM_DRIVE: nmr_dump[%s] %s", step.get("tag", ""), encode_nmr_dump(dump))
        problems = evaluate_nmr_expect(dump, step.get("expect"))
        if problems is not None:
            tag = str(step.get("tag", ""))
            if self._record_assertion("nmr_panes", tag, not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT nmr_panes ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT nmr_panes FAILED[%s] -- %s", tag, "; ".join(problems))

    def _do_pka_view(self, step: dict[str, Any]) -> None:
        """Read the open pKa window: site count, pictures, table, refusal sentence.

        `{"do": "pka_view", "tag": "aminophenol", "expect": {"sites": 3, "pictures": 0}}`
        """
        from PySide6.QtWidgets import QApplication

        selected = self._window._property_panel._selected_molecule_uuid
        dialogs = [
            widget
            for widget in QApplication.topLevelWidgets()
            if type(widget).__name__ == "PkaViewDialog" and widget.isVisible()
        ]
        matched = [
            widget
            for widget in dialogs
            if getattr(getattr(widget, "_molecule", None), "uuid", None) == selected
        ]
        if not matched:
            logger.error(
                "OPENCHEM_DRIVE: pka_view needs an open pKa view for %s (%d other pKa window(s))",
                selected,
                len(dialogs),
            )
            return
        dialog = matched[-1]
        pictures = 0
        layout = dialog._pictures_layout
        for index in range(layout.count()):
            widget = layout.itemAt(index).widget()
            if widget is not None and type(widget).__name__ == "_SpeciesPicture":
                pictures += 1
        state = {
            "sites": len(dialog.records()),
            "pictures": pictures,
            "table_columns": dialog._table.columnCount(),
            "message": dialog.picture_message(),
            "status": dialog._status.text(),
        }
        logger.warning("OPENCHEM_DRIVE: pka_view[%s] %s", step.get("tag", ""), state)
        expect = step.get("expect") or {}
        problems = []
        if "sites" in expect and state["sites"] != expect["sites"]:
            problems.append(f"sites {state['sites']}, expected {expect['sites']}")
        if "pictures" in expect and state["pictures"] != expect["pictures"]:
            problems.append(f"pictures {state['pictures']}, expected {expect['pictures']}")
        if "pictures_at_least" in expect and state["pictures"] < int(expect["pictures_at_least"]):
            problems.append(f"pictures {state['pictures']}, expected at least {expect['pictures_at_least']}")
        if "message_contains" in expect and expect["message_contains"] not in state["message"]:
            problems.append(f"message {state['message']!r} lacks {expect['message_contains']!r}")
        tag = str(step.get("tag", ""))
        if problems or expect:
            if self._record_assertion("pka_view", tag, not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT pka_view ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT pka_view FAILED[%s] -- %s", tag, "; ".join(problems))

    def _log_results_visualizations(self, window: Any) -> None:
        """What the reader offers to SHOW, and what it offers to OPEN.

        **THREE OF THIS FEATURE'S STATES PHOTOGRAPH IDENTICALLY**, which is
        the `jobs_report` rule applied to a list of pictures. A result with no
        visualizations, one whose section failed to build, and one whose rows
        drew with no type label are all "a window with facts in it" in a
        screenshot; and whether the result-level Open button is up is a few
        pixels of text.
        """
        from PySide6.QtWidgets import QPushButton

        button = window._open_button
        logger.warning(
            "OPENCHEM_DRIVE:   open_button visible=%s text=%r",
            button.isVisible(),
            button.text(),
        )
        section = window._visuals
        layout = window._visuals_layout
        rows = []
        for index in range(1, layout.count()):
            row = layout.itemAt(index).widget()
            if row is None:
                continue
            inner = row.layout()
            texts = [
                inner.itemAt(i).widget().text()
                for i in range(inner.count())
                if inner.itemAt(i).widget() is not None
                and hasattr(inner.itemAt(i).widget(), "text")
            ]
            rows.append(texts)
        logger.warning(
            "OPENCHEM_DRIVE:   visualizations visible=%s rows=%d openable=%d",
            section.isVisible(),
            len(rows),
            len(section.findChildren(QPushButton)),
        )
        for texts in rows:
            logger.warning("OPENCHEM_DRIVE:     %s", " | ".join(texts))

    def _press_visual_open(self, window: Any, index: int) -> None:
        """Press a REAL Open button in the Visualizations list.

        The button, not the handler behind it -- `_on_visual_open_clicked`
        reads which annotation it means off `sender()`, so calling it directly
        passes `sender() is None` and proves nothing about the wiring. The
        same argument `jobs_cancel` makes.

        A DISABLED or absent button is logged rather than clicked: Qt ignores
        a click on one silently, so without this the run reports a healthy
        step and opens nothing, which is the wrong-panel-id trap in another
        costume.
        """
        from PySide6.QtWidgets import QPushButton

        buttons = window._visuals.findChildren(QPushButton)
        if index >= len(buttons):
            logger.error(
                "OPENCHEM_DRIVE: open_visual=%d but only %d openable rows",
                index, len(buttons),
            )
            return
        buttons[index].click()
        # WHETHER IT IS MODAL, which is the whole point of 1f and which no
        # screenshot distinguishes: a modal and a modeless dialog look the
        # same, and the modal one silently blocks everything behind it.
        from PySide6.QtWidgets import QApplication

        opened = [
            w for w in QApplication.topLevelWidgets()
            if type(w).__name__ == "SpatialResultDialog" and w.isVisible()
        ]
        logger.warning(
            "OPENCHEM_DRIVE:   spatial dialogs open=%d modal=%s",
            len(opened),
            [w.isModal() for w in opened],
        )

    def _log_results_copy(self, window: Any) -> None:
        """Try the four Copy formats on whatever is focused, and say so.

        **PRESSING COPY IS THE ONLY WAY TO FIND OUT, AND NO SCREENSHOT
        SHOWS IT.** `report_format` dispatches on type and used to fall off
        the end into the ATOM branch, so the two reader entries that are not
        a `ReportResult` -- the all-results view and Molecular Properties --
        raised `AttributeError: ... has no attribute 'atom_index'` out of the
        click path. The window looks perfectly healthy either way.

        The FORMATTER rather than the button, deliberately and unlike
        `jobs_cancel`: `_on_copy_clicked` writes to the system clipboard, and
        a diagnostic run must not overwrite whatever Alex has in it.
        """
        from openchem.ui.report_format import format_report

        report = window._view.report()
        if report is None:
            logger.warning("OPENCHEM_DRIVE: results copy -- nothing to copy")
            return
        outcomes = []
        for fmt in ("Plain text", "Markdown", "JSON", "CSV"):
            try:
                text = format_report(report, fmt)
                outcomes.append(f"{fmt}={len(text)}ch")
            except Exception as error:  # noqa: BLE001 - the point is to report it
                outcomes.append(f"{fmt}=RAISED {type(error).__name__}")
        logger.warning(
            "OPENCHEM_DRIVE: results copy subject=%s %s",
            type(report).__name__,
            " ".join(outcomes),
        )

    def _log_results_selector(self, window: Any) -> None:
        """Dump the "Showing" list row by row.

        **A COMBO BOX SHOWS ONE ROW WHEN IT IS CLOSED**, so a screenshot of
        this window carries no information about the list at all -- and the
        two things worth checking are precisely inside it: that a section
        heading is present for every group and for no empty one, and that a
        heading is DISABLED. The second is `jobs_report`'s rule exactly: a
        selectable heading and an unselectable one render identically until
        somebody arrows onto it.

        Popping the list open would not help either. It is a separate
        top-level window, so `PrintWindow` on the application does not
        capture it.
        """
        from openchem.ui.widgets.results_view import GROUP_HEADING

        box = window._focus_box
        model = box.model()
        rows = []
        for index in range(box.count()):
            heading = box.itemData(index) == GROUP_HEADING
            enabled = True
            item = model.item(index) if hasattr(model, "item") else None
            if item is not None:
                enabled = bool(item.isEnabled())
            rows.append(
                "[{}]{}{}".format(
                    box.itemText(index),
                    " HEADING" if heading else "",
                    "" if enabled else " disabled",
                )
            )
        logger.warning(
            "OPENCHEM_DRIVE: results selector rows=%d current=%r %s",
            box.count(),
            box.currentText(),
            " ".join(rows),
        )

    def _do_details(self, step: dict[str, Any]) -> None:
        """Open the conformer generation details dialog.

        **`show()`, not `exec()`**, for the reason `_do_lewis` gives: a
        modal spins its own event loop inside this handler and the step
        chain is never scheduled again, so an unattended run stalls on a
        window with nobody to close it.

        Built from the selected molecule's conformer exactly as the
        toolbar button builds it, so what is on screen is what a click
        gives. This is the piece no unit test reaches: the dialog's own
        tests construct it from hand-made provenance, and only a real run
        proves the keys they assume are the keys the service writes.
        """
        from openchem.ui.dialogs.conformer_details_dialog import ConformerDetailsDialog

        window = self._window
        molecule = window._session.project.find_molecule(
            window._property_panel._selected_molecule_uuid
        )
        if molecule is None or not molecule.conformers:
            logger.error("OPENCHEM_DRIVE: no conformers to describe")
            return
        conformer = molecule.conformers[0]
        parameters = (conformer.provenance.parameters if conformer.provenance else {}) or {}
        logger.warning(
            "OPENCHEM_DRIVE: funnel attempted=%s embedded=%s converged=%s distinct=%s returned=%s cap=%s (%d conformers on the model)",
            parameters.get("conformers_attempted"),
            parameters.get("conformers_embedded"),
            parameters.get("conformers_converged"),
            parameters.get("conformers_distinct"),
            parameters.get("conformers_returned"),
            parameters.get("num_conformers"),
            len(molecule.conformers),
        )
        self._details = ConformerDetailsDialog(conformer, window)
        self._details.show()

    def _do_electrons(self, step: dict[str, Any]) -> None:
        """Switch the Electron Display mode, through the real menu action.

        Through the QAction rather than past it, so what is measured is
        what a user gets -- including the status line, which is the only
        thing distinguishing "no lone pairs" from "analysis unavailable".
        """
        wanted = str(step.get("mode", "pairs"))
        for menu_action in self._window.menuBar().actions():
            menu = menu_action.menu()
            if menu is None:
                continue
            for action in _walk_actions(menu):
                if action.data() == wanted and action.isCheckable():
                    action.trigger()
                    logger.warning("OPENCHEM_DRIVE: electron display -> %s", wanted)
                    return
        logger.error("OPENCHEM_DRIVE: no electron mode %r", wanted)

    def _do_zoom(self, step: dict[str, Any]) -> None:
        """Zoom the 2D editor, through Ketcher's own working call.

        `ketcher.setZoom` looks like the API and does nothing on this
        build -- measured in tests/test_ketcher_viewport_transform.py.
        """
        self._window._editor._backend._page.runJavaScript(
            "if (window.ketcher) window.ketcher.editor.zoom(%s);" % float(step.get("to", 1.5))
        )

    def _do_cip(self, step: dict[str, Any]) -> None:
        """Show or hide the CIP stereo descriptors, through the real menu action.

        Through the QAction rather than past it, for the same reason
        `_do_electrons` does: what is measured is what a user gets. Found
        by TEXT, because this action carries no `data()` -- it is a display
        toggle rather than a proxy for a Ketcher toolbar button, which is
        the whole of the fix it exists to check.
        """
        wanted = bool(step.get("on", True))
        for menu_action in self._window.menuBar().actions():
            menu = menu_action.menu()
            if menu is None:
                continue
            for action in _walk_actions(menu):
                if action.isCheckable() and "CIP" in action.text():
                    if action.isChecked() != wanted:
                        action.trigger()
                    logger.warning("OPENCHEM_DRIVE: CIP descriptors -> %s", wanted)
                    return
        logger.error("OPENCHEM_DRIVE: no CIP display action found")

    def _do_erase(self, step: dict[str, Any]) -> None:
        """Erase every atom of one element, through Ketcher's own Delete key.

        A REAL canvas edit, which is the one route into a new structure
        that `set_molecule` never covers -- and therefore the only way to
        drive the staleness this feature fixes. Synthesised on the page
        rather than through the machine's input queue, exactly as
        `_do_rotate` is and for the same reason.
        """
        element = str(step.get("element", "N"))
        self._window._editor._backend._page.runJavaScript(
            """
            (function () {
              if (!window.ketcher) return;
              var e = window.ketcher.editor, s = e.struct(), atoms = [];
              s.atoms.forEach(function (a, id) { if (a.label === %s) atoms.push(id); });
              var bonds = Array.from(s.bonds.keys()).filter(function (b) {
                var bd = s.bonds.get(b);
                return atoms.indexOf(bd.begin) >= 0 || atoms.indexOf(bd.end) >= 0; });
              e.selection({atoms: atoms, bonds: bonds});
              var el = document.querySelector('.Ketcher-root') || document.body;
              ['keydown', 'keyup'].forEach(function (t) {
                el.dispatchEvent(new KeyboardEvent(t, {key: 'Delete', code: 'Delete',
                  bubbles: true, cancelable: true, keyCode: 46, which: 46})); });
            })();
            """
            % json.dumps(element)
        )

    def _do_restructure(self, step: dict[str, Any]) -> None:
        """`{"do": "restructure", "order": "reverse"}` -- the same structure with
        its molfile atoms renumbered, through the REAL `EditStructureCommand`.

        **WHAT AN ERASE-AND-REDRAW EMITS, WITHOUT DRAWING.** No step can add
        an atom on the canvas, and the command is where the conformers are
        kept or cleared, so the command is what is driven: canonical SMILES is
        unchanged, so `_invalidate_stale_conformers` keeps every conformer
        while the drawing's atom order moves. Logged: SMILES and conformer
        count either side, and both element orders.
        """
        from openchem.chem.atom_identity import element_order, renumbered_molblock
        from openchem.commands.molecule_commands import EditStructureCommand

        window = self._window
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        if molecule is None or not molecule.molblock:
            logger.error("OPENCHEM_DRIVE: restructure needs a selected molecule with a drawing")
            return
        before = (molecule.canonical_smiles, len(molecule.conformers), element_order(molecule.molblock))
        renumbered = renumbered_molblock(molecule.molblock, step.get("order", "reverse"))
        window._undo_stack.push(
            EditStructureCommand(window._services.chemistry_engine, molecule, renumbered, window._services.event_bus)
        )
        window._editor.set_molecule(molecule)
        logger.warning(
            "OPENCHEM_DRIVE: restructure smiles %r -> %r conformers %d -> %d elements %s -> %s",
            before[0], molecule.canonical_smiles, before[1], len(molecule.conformers),
            "".join(before[2]), "".join(element_order(molecule.molblock)),
        )

    def _do_per_atom_report(self, step: dict[str, Any]) -> None:
        """`{"do": "per_atom_report", "property": "geometry_partial_charge"}` --
        for every DRAWN atom: its element, the value the Atom Inspector would
        show for it, and the element of the conformer atom that value was
        computed for.

        **THE INSPECTOR'S OWN LOOKUP, NOT A RECONSTRUCTION.** Values come
        from the panel's context through `atom_report.collect_per_atom_data`,
        the function that builds the facts a user reads. A drawn O paired
        with a conformer H is a wrong-atom display whatever the screenshot
        looks like, and `freshness` says whether the panel would show it.
        """
        from openchem.chem.atom_identity import element_order
        from openchem.chem.atom_report import collect_per_atom_data
        from openchem.chem.calculation_input import canonical_conformer

        panel = self._window._atom_inspector_panel
        prop = str(step.get("property", "geometry_partial_charge"))
        model, mol = panel._molecule()
        if model is None:
            logger.error("OPENCHEM_DRIVE: per_atom_report has no molecule")
            return
        held = panel._context_for(model.uuid)
        dataset = held["per_atom"].get(prop)
        calculation_input, fingerprint = held["inputs"].get(("per_atom", prop), ("", ""))
        freshness = panel._freshness(model, calculation_input, fingerprint, {}) if dataset is not None else "absent"
        # The panel's OWN context, projector included -- what a user reads.
        context = panel._current_context(model)
        drawn = element_order(model.molblock or "")
        conformer = canonical_conformer(model)
        computed_on = element_order(conformer.molblock) if conformer is not None else []
        # Which conformer atom a shown number came from, found by the NUMBER,
        # so the check does not share the projection's own index logic.
        origin = {}
        for c, v in (dataset.values.items() if dataset is not None else ()):
            origin.setdefault(round(v, 12), set()).add(computed_on[c] if c < len(computed_on) else "-")
        rows, mismatches = [], 0
        projection = context["project"](dataset) if dataset is not None else None
        for index, element in enumerate(drawn):
            facts = [f for f in collect_per_atom_data(mol, index, {"per_atom": {prop: dataset}, "project": context["project"]})
                     if f.source == prop] if dataset is not None else []
            shown = facts[0].value if facts else None
            sources = origin.get(round(shown, 12), {"?"}) if shown is not None else {"-"}
            mismatches += int(shown is not None and element not in sources)
            rows.append(f"{index}:{element}<-{'/'.join(sorted(sources))}={'' if shown is None else f'{shown:+.4f}'}"
                        + ("" if not facts or facts[0].value is not None else "(not shown)"))
        ok_state = step.get("expect_mismatches")
        message = (f"OPENCHEM_DRIVE: per-atom {step.get('tag', '')} {prop} freshness={freshness} "
                   f"policy={getattr(projection, 'policy', '')} refusal={getattr(projection, 'refusal', '')} "
                   f"mismatches={mismatches} rows={' '.join(rows)}")
        if ok_state is not None:
            ok = (mismatches > 0) == bool(ok_state)
            (logger.warning if ok else logger.error)("%s EXPECT mismatches=%s %s", message, bool(ok_state), "ok" if ok else "FAILED")
        else:
            logger.warning(message)

    def _do_select_atom(self, step: dict[str, Any]) -> None:
        """Pick an Atom Inspector ROW, and ask the canvas what it selected.

        `{"do": "select_atom", "atom": 4}`

        **THE TABLE ROW, NOT `select_atom()` BEHIND IT.** The panel's own
        `select_atom` is the INBOUND door -- the 3D viewer's click lands
        there -- and the path under test starts one step later, at
        `_on_row_selected` reading the table's selection. Driving the
        method would exercise the same emit and prove nothing about the
        row being what emits it, which is the `jobs_cancel` rule.

        The read-back is the point and comes from the PAGE, because a
        selection is a few highlighted pixels and the failure it guards
        against is a plausible-looking one. `poolOrder` is logged with it:
        on an edited structure the pool ids and the molfile positions
        diverge, and that divergence is the whole reason this step exists.
        A STRING, because `runJavaScript` marshals primitives only.
        """
        wanted = int(step.get("atom", 0))
        panel = self._window._atom_inspector_panel
        table = panel._atom_table
        for row in range(table.rowCount()):
            cell = table.item(row, 0)
            if cell is not None and cell.data(Qt.ItemDataRole.UserRole) == wanted:
                table.selectRow(row)
                logger.warning(
                    "OPENCHEM_DRIVE: inspector row %d selected for atom %d", row, wanted
                )
                break
        else:
            logger.error(
                "OPENCHEM_DRIVE: no inspector row holds atom %d (%d rows, subject %s)",
                wanted, table.rowCount(), panel._subject,
            )
            return
        self._report_editor_selection()

    def _report_editor_selection(self) -> None:
        self._window._editor._backend._page.runJavaScript(
            "window.openchemSelection ? window.openchemSelection.report()"
            " : '{\"ready\": false, \"missing\": true}'",
            lambda value: logger.warning("OPENCHEM_DRIVE: canvas selection %s", value),
        )

    def _do_selection_report(self, step: dict[str, Any]) -> None:
        """`{"do": "selection_report"}` -- what the canvas has selected now.

        Separate from `select_atom` so the EDITOR -> inspector direction,
        and a plain erase with nothing selected, can be read too.
        """
        self._report_editor_selection()

    def _do_result_report(self, step: dict[str, Any]) -> None:
        """`{"do": "result_report", "calculator": "geometry_partial_charge",
        "expect_refusal": "REFUSE_NOT_CONVERGED"}` -- what Properties holds for
        one calculator: its method, state, refusal code and the message a user
        reads.

        **A REFUSAL AND A MISSING RESULT PHOTOGRAPH ALIKE.** "Not applicable"
        on the row says a refusal happened, not which one; a run that meant to
        show non-convergence and instead hit "no 3D conformer" would look
        identical. With `expect_refusal` the code is asserted (ERROR on
        failure, so a run's outcome is one grep); `"expect_refusal": ""`
        asserts a computed result.
        """
        panel = self._window._property_panel
        # BOTH HOLDINGS. Per-atom datasets and spectra are retained in
        # `_retained_results`; a `ReportResult` (the dipole, every
        # fact-list calculator) lives in `_reports`. Reading only the first
        # made a computed dipole and a missing one log alike: `{}`.
        retained = {**(getattr(panel, "_reports", {}) or {}), **(getattr(panel, "_retained_results", {}) or {})}
        calculator = str(step.get("calculator", ""))
        matching = {key: result for key, result in retained.items() if calculator and calculator in key}
        rows = {}
        for key, result in matching.items():
            provenance = getattr(result, "provenance", None)
            parameters = dict(getattr(provenance, "parameters", {}) or {})
            rows[key] = {
                "name": getattr(result, "name", ""),
                "method": getattr(result, "method", "") or getattr(provenance, "method", ""),
                "state": str(getattr(result, "cache_state", "")),
                "inapplicable": bool(getattr(result, "inapplicable", False)),
                "refusal": parameters.get("refusal", ""),
                "charge_model": parameters.get("charge_model", ""),
                "summary": getattr(result, "error_summary", "") or "",
                # The producer's own sentence, which the reader shows as its "Finding" row -- how an
                # Ionescu result says it is an extrapolation, logged so a run can grep for it.
                "finding": parameters.get("summary", ""),
                "error": getattr(result, "error", "") or "",
                "facts": [f"{f.label}={f.display_value}" for f in (getattr(result, "facts", ()) or ())][:1]
                + [f.display_value for f in (getattr(result, "facts", ()) or ()) if "mean absolute error" in f.display_value],
            }
            # `"all_facts": true` -- every fact, for a result whose facts ARE
            # the answer (Fragment Counts: one per count). The first-fact
            # default above logged "Tertiary Amine (4)" and nothing after it.
            if step.get("all_facts"):
                rows[key]["facts"] = [f.display_value for f in (getattr(result, "facts", ()) or ())]
                rows[key]["category_labels"] = parameters.get("category_labels", {})
        if "expect_refusal" in step:
            wanted = str(step["expect_refusal"])
            ok = bool(rows) and all(row["refusal"] == wanted for row in rows.values())
            (logger.warning if ok else logger.error)(
                "OPENCHEM_DRIVE: EXPECT refusal %r for %s %s -- %s",
                wanted, calculator, "ok" if ok else "FAILED", json.dumps(rows),
            )
        logger.warning("OPENCHEM_DRIVE: result %s %s", step.get("tag", ""), json.dumps(rows))

    def _do_qc_nmr_report(self, step: dict[str, Any]) -> None:
        """`{"do": "qc_nmr_report", "tag": "after", "expect": {"referenced": true,
        "elements": ["C", "H"], "min_shift": 120.0}}` -- what the Quantum Chemistry
        panel's 1D Signals view holds: the spectrum type it was handed, whether the
        axis is the shielding one, and the range of its carbon values.

        **READ OFF THE WIDGET, NOT THE SERVICE.** The referenced spectrum reaches the
        panel as a SECOND `SpectrumComputed`, after the raw one; a service that
        published it and a panel that dropped it would log alike from the service's side.
        """
        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        view = getattr(panel, "_nmr_view", None)
        if view is None or view._spectrum is None:
            logger.error("OPENCHEM_DRIVE: qc_nmr_report -- the panel holds no NMR spectrum")
            return
        spectrum = view._spectrum
        shifts = sorted(
            value for index, value in spectrum.values.items() if spectrum.elements.get(index) == "C"
        )
        elements = sorted({e for e in spectrum.elements.values()})
        report = {
            "spectrum_type": spectrum.spectrum_type,
            "shielding_axis": view._spectrum_widget._shielding,
            "x_label": view._spectrum_widget._x_label,
            "elements": elements,
            "signals": len(shifts),
            "carbon_min": shifts[0] if shifts else None,
            "carbon_max": shifts[-1] if shifts else None,
            "table_header": view._table.horizontalHeaderItem(0).text(),
        }
        logger.warning("OPENCHEM_DRIVE: qc_nmr %s %s", step.get("tag", ""), json.dumps(report))
        expect = step.get("expect")
        if expect:
            failures = []
            if "referenced" in expect and (spectrum.spectrum_type != "nmr_raw_shielding") != bool(expect["referenced"]):
                failures.append(f"referenced != {expect['referenced']}")
            if "elements" in expect and elements != sorted(expect["elements"]):
                failures.append(f"elements {elements} != {expect['elements']}")
            if "min_shift" in expect and (not shifts or shifts[-1] < float(expect["min_shift"])):
                failures.append(f"highest shift {shifts[-1] if shifts else None} < {expect['min_shift']}")
            (logger.error if failures else logger.warning)(
                "OPENCHEM_DRIVE: EXPECT qc_nmr %s -- %s", "FAILED" if failures else "ok", "; ".join(failures)
            )

    def _do_inspector_report(self, step: dict[str, Any]) -> None:
        """`{"do": "inspector_report", "tag": "after-edit"}` -- what the Atom
        Inspector is SHOWING for its subject: title, the pinned line, and
        every fact as label=value.

        **THE PINNED LINE IS THE POINT.** A per-atom result computed for an
        earlier structure is withheld and NAMED there; a screenshot shows a
        missing row and a sentence, which is exactly the pair that reads as
        "never computed" if one of them fails. Logged as text so a run can
        assert on both.
        """
        panel = self._window._atom_inspector_panel
        facts = panel._facts
        report = getattr(facts, "_report", None)
        rows = [
            f"{fact.label}={fact.value_with_units}" for fact in getattr(report, "facts", ()) or ()
        ]
        # Every HELD per-atom result and what the panel decides about it, so
        # "not on screen" can be told apart from "never arrived".
        from openchem.chem.calculation_input import input_fingerprint
        from openchem.domain.calculator import DRAWING

        model, _mol = panel._molecule()
        held = {}
        # Spectra WITH their identities: the input kind, the fingerprint the
        # spectrum carries and the current one for that kind, so "stale"
        # can be checked against WHAT it is stale relative to.
        identity: dict[str, dict[str, str]] = {}
        if model is not None:
            context = panel._context_for(model.uuid)
            cache: dict = {}
            for key in context["per_atom"]:
                calculation_input, fingerprint = context["inputs"].get(("per_atom", key), ("", ""))
                held[key] = panel._freshness(model, calculation_input, fingerprint, cache)
            for key in context["spectra"]:
                calculation_input, fingerprint = context["inputs"].get(("spectra", key), ("", ""))
                state = panel._freshness(model, calculation_input, fingerprint, cache)
                held[f"spectrum:{key}"] = state
                try:
                    current = input_fingerprint(panel._engine, model, calculation_input or DRAWING)
                except Exception:  # noqa: BLE001 - an unresolvable input is reported as such
                    current = ""
                identity[key] = {
                    "input": calculation_input,
                    "held": fingerprint[:12],
                    "current": current[:12],
                    "state": state,
                }
        expected = step.get("expect_spectrum")
        if expected:
            # THE ASSERTION, logged at ERROR when it fails so a run's outcome
            # is one grep. Every held spectrum must be in the expected state
            # AND carry exactly the identity the last `qc_run` submitted -- a
            # stale mark over a different identity is the failure this checks.
            submitted = getattr(self, "_qc_submitted", None)
            ok = (
                bool(identity)
                and submitted is not None
                and all(
                    entry["state"] == expected
                    and entry["input"] == submitted[0]
                    and entry["held"] == submitted[1][:12]
                    for entry in identity.values()
                )
            )
            (logger.warning if ok else logger.error)(
                "OPENCHEM_DRIVE: EXPECT spectrum %s %s -- submitted=%s identity=%s",
                expected,
                "ok" if ok else "FAILED",
                None if submitted is None else [submitted[0], submitted[1][:12]],
                json.dumps(identity),
            )
        # `"expect_per_atom": {"contains": "geometry_partial_charge", "state": "stale"}`
        # -- the per-atom counterpart of `expect_spectrum`: every held per-atom
        # result whose key contains the text must be in that state, and at
        # least one must be held, so a result that never arrived cannot pass.
        wanted = step.get("expect_per_atom")
        if wanted:
            matching = {key: state for key, state in held.items() if wanted["contains"] in key and not key.startswith("spectrum:")}
            ok = bool(matching) and all(state == wanted["state"] for state in matching.values())
            (logger.warning if ok else logger.error)(
                "OPENCHEM_DRIVE: EXPECT per-atom %s %s %s -- held=%s",
                wanted["contains"], wanted["state"], "ok" if ok else "FAILED", json.dumps(matching),
            )
        # And what PROPERTIES holds, which is the other half of "never
        # arrived": a result there and not here was missed by this panel.
        properties = sorted(getattr(self._window._property_panel, "_retained_results", {}) or {})
        logger.warning(
            "OPENCHEM_DRIVE: inspector %s title=%r pinned=%r held=%s identity=%s properties=%s facts=%s",
            step.get("tag", ""),
            panel.title_text(),
            facts._summary.text(),
            json.dumps(held),
            json.dumps(identity),
            json.dumps(properties),
            json.dumps(rows),
        )

    def _do_units(self, step: dict[str, Any]) -> None:
        """`{"do": "units", "key": "mg_per_ml", "tag": "mg"}` -- choose a unit
        in the reader's Units COMBO, then log what the reader shows.

        **THE COMBO, NOT `set_rendering`.** A user picks an entry; the index
        change is what the view is wired to, so that is what is driven. With
        no `key` it only reports. The log carries the chart's y label and the
        unit-bearing fact rows, because "the unit changed" and "the numbers
        changed with it" photograph the same at a glance.
        """
        view = self._window._results_view._view
        box = view._rendering_box
        key = step.get("key")
        if key:
            index = box.findData(str(key))
            if index < 0:
                logger.error("OPENCHEM_DRIVE: units -- no entry %r (offered: %s)", key,
                             [box.itemData(i) for i in range(box.count())])
                return
            box.setCurrentIndex(index)
        shown = view._report
        charts = getattr(shown, "charts", ()) or ()
        rows = [
            f"{fact.label}={fact.value_with_units}"
            for fact in getattr(shown, "facts", ()) or ()
            if getattr(fact, "rendering", "")
        ]
        logger.warning(
            "OPENCHEM_DRIVE: units %s offered=%s visible=%s current=%s problem=%r "
            "chart_y=%r first_y=%s rows=%s",
            step.get("tag", ""),
            [box.itemText(i) for i in range(box.count())],
            not view._rendering_widget.isHidden(),
            view.rendering(),
            view.rendering_problem(),
            charts[0].y_label if charts else None,
            (charts[0].series[0].points[0][1] if charts and charts[0].series else None),
            json.dumps(rows),
        )

    def _do_chart_cursor(self, step: dict[str, Any]) -> None:
        """`{"do": "chart_cursor", "x": 7.4}` -- CLICK the reader's first line
        chart where `x` is, and log the kept reading beside the scalar fact.

        A real mouse click (`QTest.mouseClick`) at the pixel for `x`, so what
        is measured is the widget's own press handler snapping to a sample --
        the `jobs_cancel` rule. The log puts the reading's numbers next to the
        report's "LogD at pH" fact, because "the cursor at the chosen pH is the
        scalar" is the claim, and a screenshot shows two numbers that merely
        look alike.
        """
        from PySide6.QtCore import QPoint
        from PySide6.QtTest import QTest

        from openchem.ui.widgets.line_chart_widget import LineChartWidget

        view = self._window._results_view._view
        charts = [w for w in view.chart_widgets() if isinstance(w, LineChartWidget)]
        if not charts:
            logger.error("OPENCHEM_DRIVE: chart_cursor -- the reader shows no line chart")
            return
        widget = charts[0]
        widget.window().raise_()
        rect = widget._plot_rect()
        x_min, x_max = widget._x_range()
        fraction = (float(step["x"]) - x_min) / (x_max - x_min)
        pixel = QPoint(int(rect.left() + fraction * rect.width()), int(rect.center().y()))
        QTest.mouseClick(widget, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pixel)
        pinned = widget.pinned_x()
        scalar = [
            f"{fact.label}={fact.value!r}"
            for fact in getattr(view._report, "facts", ()) or ()
            if fact.label.startswith("LogD at pH")
        ]
        logger.warning(
            "OPENCHEM_DRIVE: chart_cursor asked=%s pinned=%r readout=%s at_pinned=%r scalar=%s",
            step["x"], pinned,
            json.dumps(widget.readout_lines(pinned) if pinned is not None else []),
            widget.readout_at(pinned) if pinned is not None else None,
            scalar,
        )

    def _do_picture(self, step: dict[str, Any]) -> None:
        """Export the reader's Nth chart through the REAL export path.

        `{"do": "picture", "index": 0, "path": "C:/tmp/chart.png"}`

        **NOT A SCREENSHOT OF THE PANEL.** A `shot` photographs the dock and
        would look identical whether the export works or writes a blank
        file, which is the failure mode the export's refusals exist for. So
        this drives `picture_export` itself against the widget the reader
        actually built, and logs what came back -- including whether the
        widget offered a vector form, which no picture can carry.

        The menu is NOT exec'd: `QMenu.exec` spins its own event loop and
        stalls an unattended run, and monkeypatching it does not help
        because it is a C++ slot. The actions it would have called are
        called directly; what is under test is the export, and the menu's
        own assembly is covered by `tests/test_picture_export.py`.
        """
        from openchem.ui.picture_export import is_blank, raster_source, vector_source

        import pathlib as _pathlib

        # `chart_widgets()` reads the charts back OFF THE SECTIONS, so this
        # cannot pass against a chart that never reached the display -- the
        # reason that accessor exists rather than walking the report.
        widgets = self._window._results_view._view.chart_widgets()
        index = int(step.get("index", 0))
        if index >= len(widgets):
            logger.error(
                "OPENCHEM_DRIVE: picture -- the reader has %d chart(s), asked for %d",
                len(widgets), index,
            )
            return
        widget = widgets[index]
        image = raster_source(widget)
        svg = vector_source(widget)
        logger.warning(
            "OPENCHEM_DRIVE: picture %d %s %dx%d blank=%s vector=%s",
            index, type(widget).__name__, image.width(), image.height(),
            is_blank(image), bool(svg),
        )
        path = step.get("path")
        if path:
            image.save(str(path), "PNG")
            logger.warning("OPENCHEM_DRIVE: wrote %s", path)
        if svg and step.get("svg_path"):
            _pathlib.Path(str(step["svg_path"])).write_text(svg, encoding="utf-8")
            logger.warning("OPENCHEM_DRIVE: wrote %s", step["svg_path"])

    def _do_menu(self, step: dict[str, Any]) -> None:
        """Trigger one of THIS application's menu entries, by its text.

        `{"do": "menu", "text": "Rotate 3D"}`

        Distinct from `editor_action`, which presses one of KETCHER's
        toolbar buttons. This walks the real `QMenuBar` and triggers the
        real `QAction`, so what is measured includes the enabled state and
        whatever the action is connected to -- `_do_cip` does the same walk
        and this generalises it rather than adding a third copy.

        Logs the action's own checked state AFTER triggering, because for a
        checkable entry that is the thing most likely to be wrong and the
        thing no screenshot of a closed menu can carry.
        """
        wanted = str(step["text"])
        # `"prefix": true` for an entry whose text names what it acts on --
        # `QUndoStack.createUndoAction` reads "Undo <last command>", so the
        # exact text of Edit > Undo is not known before the run.
        prefix = bool(step.get("prefix"))
        # `"in": "Tools > Calculators"` names the menu path the entry must sit in: the menus are grouped now,
        # so a text alone can match two entries (the CIP toggle is in Structure and in View).
        path = step.get("in")
        for home, action in menu_layout.walk(self._window.menuBar()):
            text = action.text().replace("&", "")
            if not (text.startswith(wanted) if prefix else text == wanted):
                continue
            if path is not None and home != str(path):
                continue
            enabled = action.isEnabled()
            logger.warning(
                "OPENCHEM_DRIVE: menu %r triggered in %r -- enabled=%s checkable=%s checked=%s",
                wanted, home, enabled, action.isCheckable(), action.isChecked(),
            )
            if not enabled:
                logger.error("OPENCHEM_DRIVE: menu %r in %r is disabled", wanted, home)
                return
            action.trigger()
            return
        logger.error("OPENCHEM_DRIVE: no menu entry named %r%s", wanted, f" in {path!r}" if path else "")

    def _do_rotate_report(self, step: dict[str, Any]) -> None:
        """`{"do": "rotate_report"}` -- the tick, the button AND the page.

        The whole of 5c is that the first two must agree, and they are two
        different widgets in two different places on screen: a shot showing
        the banner says nothing about the tick inside a closed menu.

        **AND BOTH OF THEM AGREEING PROVED NOTHING ABOUT THE THIRD.** The
        mode shipped with no way out because leaving un-checked the button
        and the tick and told the PAGE nothing -- so the overlay stayed up,
        `inset:0`, swallowing every click, while both controls correctly
        reported "off". That is the state this step could not see and now
        reads directly: is `.openchem-rotate` still in the document.
        """
        window = self._window
        action = getattr(window, "_rotate_action", None)
        tag = step.get("tag", "")
        menu_checked = None if action is None else action.isChecked()
        button_checked = window._editor.rotation_active()

        def report(overlay_present):
            logger.warning(
                "OPENCHEM_DRIVE: rotate %s menu_checked=%s button_checked=%s "
                "page_overlay=%s agree=%s",
                tag,
                menu_checked,
                button_checked,
                overlay_present,
                menu_checked == button_checked == bool(overlay_present),
            )

        from PySide6.QtWidgets import QApplication

        logger.warning(
            "OPENCHEM_DRIVE: rotate %s escape_enabled=%s active_window=%s focus=%s",
            tag,
            window._editor._rotate_escape.isEnabled(),
            type(QApplication.activeWindow()).__name__,
            type(QApplication.focusWidget()).__name__,
        )
        window._editor._backend._page.runJavaScript(
            "!!document.querySelector('.openchem-rotate')", report
        )

    def _do_key(self, step: dict[str, Any]) -> None:
        """Press a real key at whatever currently has focus.

        `{"do": "key", "key": "F7"}` / `{"do": "key", "key": "Escape"}`

        **`QTest.keyClick`, NOT `sendEvent`.** A shortcut is matched by
        Qt's shortcut map on the way IN from the platform, so an event
        posted straight at a widget runs the widget's handler and no
        shortcut at all -- which would make every one of these pass while
        the key did nothing in the running app.

        **AND IT AIMS AT THE FOCUS WIDGET**, because that is the whole
        question here: `QWebEngineView` renders out of process and accepts
        `ShortcutOverride` for keys the page claims, so "F7 works" and "F7
        works once you have clicked on the canvas" are different answers
        and only one of them is any use.
        """
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QApplication

        name = str(step.get("key", "Escape"))
        key = getattr(Qt, f"Key_{name}", None)
        if key is None:
            logger.warning("OPENCHEM_DRIVE: key %s -- no such key", name)
            return
        # `"modifiers": "ctrl"` (or "ctrl+shift"), for a shortcut such as
        # Ctrl+, -- a bare key could not ask whether one reaches the window.
        modifiers = Qt.KeyboardModifier.NoModifier
        for modifier in filter(None, str(step.get("modifiers", "")).lower().split("+")):
            modifiers |= {
                "ctrl": Qt.KeyboardModifier.ControlModifier,
                "shift": Qt.KeyboardModifier.ShiftModifier,
                "alt": Qt.KeyboardModifier.AltModifier,
            }[modifier]
        # `"close_modal_after_ms": 1500` -- for a key that opens a modal WINDOW.
        # `keyClick` does not return until that window's own `exec()` loop
        # does, so the next step would never be scheduled. Timers still fire
        # inside that loop, so one set now names the modal and closes it.
        if "close_modal_after_ms" in step:
            QTimer.singleShot(int(step["close_modal_after_ms"]), self._window, self._close_modal)
        where = step.get("focus")
        if where == "canvas":
            self._window._center_tabs.setCurrentWidget(self._window._editor)
            self._window._editor._backend.widget().setFocus()
        elif where == "explorer":
            # A REAL widget elsewhere in the window. Leaving focus wherever
            # it happened to be is not the same test: a run with focus
            # NOWHERE reports `focusWidget() is None`, which is a state a
            # person using the application is never in.
            self._window._project_explorer.setFocus()
        target = QApplication.focusWidget() or self._window
        # THE ACTIVE WINDOW IS LOGGED because a window shortcut matches only
        # while its window is active. A run behind another application has
        # none, and then "the key opened nothing" says nothing about the key.
        active = QApplication.activeWindow()
        logger.warning(
            "OPENCHEM_DRIVE: key %s%s -> %s (active window %s)",
            f"{step['modifiers']}+" if step.get("modifiers") else "",
            name,
            type(target).__name__,
            type(active).__name__ if active is not None else None,
        )
        QTest.keyClick(target, key, modifiers)

    def _close_modal(self) -> None:
        """Name the modal window a key opened, then close it. See `_do_key`.

        None is logged too: "the key opened nothing" is the answer to find
        out, when a web page may claim the key before the window's shortcut
        sees it.
        """
        from PySide6.QtWidgets import QApplication

        modal = QApplication.activeModalWidget()
        logger.warning(
            "OPENCHEM_DRIVE: modal open -> %s %r",
            type(modal).__name__ if modal is not None else None,
            modal.windowTitle() if modal is not None else "",
        )
        if modal is not None:
            modal.close()

    def _do_close_dialog(self, _step: dict[str, Any]) -> None:
        """`{"do": "close_dialog"}` -- close what the last `dialog` step opened.

        An open dialog is a window of its own and can be the ACTIVE one, and
        a window shortcut on the main window does not fire while it is. A
        `key` step testing one needs the dialog gone first.
        """
        if getattr(self, "_dialog", None) is not None:
            self._dialog.close()
            self._dialog = None
        logger.warning("OPENCHEM_DRIVE: dialog closed")

    def _do_control(self, step: dict[str, Any]) -> None:
        """Operate one named control of the open dialog, as a person would.

        `{"do": "control", "name": "railHidesPanels", "value": false}`
        `{"do": "control", "name": "maxRevisionsKept", "value": 3}`

        By OBJECT NAME, in the dialog the last `dialog` step opened. A check
        box is set, a spin box is set and its edit FINISHED (a spin box that
        acts on commit acts on that), and a button is clicked. What the
        control then reads is logged beside what was asked, so a control
        that refused the value -- a bound, a question answered No -- says so.
        """
        from PySide6.QtWidgets import (
            QAbstractButton, QCheckBox, QComboBox, QLineEdit, QListWidget, QSpinBox, QWidget,
        )

        dialog = getattr(self, "_dialog", None)
        name = str(step.get("name", ""))
        if dialog is None:
            logger.error("OPENCHEM_DRIVE: control %s -- no dialog is open", name)
            return
        widget = dialog.findChild(QWidget, name)
        if isinstance(widget, QComboBox):
            # A choice box (Interface size): the entry whose TEXT is asked for is made current, which fires `currentIndexChanged`.
            index = widget.findText(str(step["value"]))
            if index >= 0:
                widget.setCurrentIndex(index)
            now = widget.currentText()
        elif isinstance(widget, QCheckBox):
            widget.setChecked(bool(step["value"]))
            now = widget.isChecked()
        elif isinstance(widget, QSpinBox):
            widget.setValue(int(step["value"]))
            widget.editingFinished.emit()
            now = widget.value()
        elif isinstance(widget, QAbstractButton):
            widget.click()
            now = "clicked"
        elif isinstance(widget, QLineEdit):
            # A search box: the text is set, which is what typing it leaves behind (`textChanged` fires).
            widget.setText(str(step["value"]))
            now = widget.text()
        elif isinstance(widget, QListWidget):
            # A list of pages (External Tools): the row whose TEXT is asked for is made current, by code, as a click does.
            rows = [widget.item(i) for i in range(widget.count())]
            wanted = [row for row in rows if row.text() == str(step["value"])]
            if wanted:
                widget.setCurrentItem(wanted[0])
            now = widget.currentItem().text() if widget.currentItem() else None
        else:
            logger.error(
                "OPENCHEM_DRIVE: control %s -- %s", name,
                "no such control" if widget is None else f"cannot operate a {type(widget).__name__}",
            )
            return
        logger.warning(
            "OPENCHEM_DRIVE: control %s asked %r, now %r", name, step.get("value"), now
        )

    def _do_geometry_report(self, step: dict[str, Any]) -> None:
        """`{"do": "geometry_report", "tag": "after-layout"}`

        Is the DRAWING flat, and are the generated conformers still there.
        **Two different stores, and the distinction is the whole point of
        the back-to-2D work**: redrawing the drawing flat must not throw
        away the conformers the 3D viewer is showing, and zeroing the z
        column is only half of "it is 2D again".
        """
        molecule = self._window._current_molecule()
        if molecule is None:
            logger.warning("OPENCHEM_DRIVE: geometry %s -- no molecule", step.get("tag", ""))
            return
        lines = (molecule.molblock or "").splitlines()
        spread = None
        if len(lines) >= 5:
            try:
                count = int(lines[3][:3])
                zs = [float(lines[4 + i][20:30]) for i in range(count)]
                spread = round(max(zs) - min(zs), 4)
            except (IndexError, ValueError):
                spread = "unreadable"
        logger.warning(
            "OPENCHEM_DRIVE: geometry %s z_spread=%s conformers=%d smiles=%s",
            step.get("tag", ""),
            spread,
            len(molecule.conformers),
            molecule.canonical_smiles,
        )

    def _do_adopt(self, step: dict[str, Any]) -> None:
        """Press the 3D viewer's real "Use in 2D Editor" button.

        `{"do": "adopt"}`

        **THE BUTTON, NOT `_adopt_conformer`.** The handler behind it reads
        the conformer ON SCREEN and takes one camera snapshot, and both of
        those are the thing worth driving -- calling the window's method
        with a molblock chosen here would skip exactly the part that has
        been wrong before.
        """
        self._window._center_tabs.setCurrentWidget(self._window._viewer3d)
        self._window._viewer3d._use_button.click()

    def _do_structure_pick(self, step: dict[str, Any]) -> None:
        """Pick the Nth structure in a set result and press the REAL button.

        `{"do": "structure_pick", "id": "tautomers", "index": 1}`

        **THE GRID CELL AND THE BUTTON, not the callback behind them.** What
        is being asked here is whether a reader can get a generated tautomer
        into the editor at all, and the answer lives in which controls exist
        and what pressing them leaves on screen -- not in whether a method
        works when called directly.
        """
        from openchem.ui.dialogs.calculator_inspector_dialog import CalculatorInspectorDialog

        dialog = getattr(self, "_inspector", None)
        if dialog is None:
            logger.error("OPENCHEM_DRIVE: structure_pick needs an `inspect` step first")
            return
        grid = dialog._view
        index = int(step.get("index", 0))
        grid._on_cell_clicked(index)
        buttons = [
            b.text()
            for b in dialog.findChildren(type(dialog._add_button))
            if b.text()
        ]
        before = len(self._window._session.project.molecules)
        dialog._add_button.click()
        after = len(self._window._session.project.molecules)
        logger.warning(
            "OPENCHEM_DRIVE: structure_pick index=%d buttons=%s molecules %d -> %d "
            "centre_tab=%r selected=%r",
            index,
            buttons,
            before,
            after,
            self._window._center_tabs.tabText(self._window._center_tabs.currentIndex()),
            self._window._session.project.molecules[-1].display_name,
        )

    def _do_editor_action(self, step: dict[str, Any]) -> None:
        """Press one of Ketcher's own toolbar buttons by its `data-testid`.

        The same route `_add_editor_action`'s menu items take, so what is
        measured is what a user gets -- including whatever the button
        makes Ketcher emit afterwards, which is the interesting part.
        """
        self._window._editor.trigger_toolbar_action(str(step["id"]))

    def _do_right_click(self, step: dict[str, Any]) -> None:
        """Right-click the canvas at a fraction of its size, for real.

        `{"do": "right_click", "fx": 0.5, "fy": 0.5}`

        **A REAL `MouseEvent`, AND THE LISTENER DOES THE HIT TEST**, which
        is the only honest way to drive this. A synthetic plain object
        will not do: Ketcher's `page2obj` answers {x: 0, y: 0} for one, so
        `findItem` reports whichever atom sits nearest the model origin --
        measured, it returned `atoms#0` at every corner and at the centre
        alike, which looks exactly like a working hit test and is not one.

        So the step dispatches an event the page treats as genuine and
        logs what PYTHON received, which is the whole contract: an atom's
        molfile position, or nothing at all when the click missed.
        """
        window = self._window
        # **THE CANVAS MUST BE VISIBLE, or `clientArea` measures 0x0** and
        # every dispatched position collapses to the top-left corner --
        # which reads as "the listener never fired" rather than as a
        # hidden widget. You cannot right-click what is not on screen.
        window._center_tabs.setCurrentWidget(window._editor)
        received: list[tuple[int, int, int]] = []
        connection = window._editor.atom_context_menu.connect(
            lambda index, x, y: received.append((index, x, y))
        )

        def report(value):
            logger.warning(
                "OPENCHEM_DRIVE: right_click %s -- python received %s", value, received
            )
            try:
                window._editor.atom_context_menu.disconnect(connection)
            except (RuntimeError, TypeError):  # pragma: no cover - already gone
                pass

        fx = float(step.get("fx", 0.5))
        fy = float(step.get("fy", 0.5))
        # **THE PAGE HAS NOT REFLOWED YET.** Revealing the tab resizes the
        # Qt widget synchronously -- it reports 1347x698 at once -- while
        # Chromium lays out on its own schedule, so `clientArea` measures
        # 0x0 if the event is dispatched in the same handler and every
        # position collapses to the corner. Same trap the conformer
        # gallery already records: wait for the size to SETTLE.
        select = int(step.get('select', -1))
        QTimer.singleShot(
            500,
            self._window,
            lambda: self._dispatch_right_click(fx, fy, report, select),
        )

    def _dispatch_right_click(self, fx: float, fy: float, report, select: int = -1) -> None:
        self._window._editor._backend._page.runJavaScript(
            """
            JSON.stringify((function () {
              var ed = window.ketcher.editor;
              var area = ed.render.clientArea, b = area.getBoundingClientRect();
              var x = b.left + %f * b.width, y = b.top + %f * b.height;
              // Optionally select a DIFFERENT atom first: the menu must
              // act on the one under the cursor, and a selection-based
              // implementation passes every other check.
              var pre = %d;
              if (pre >= 0) {
                var ids = Array.from(ed.struct().atoms.keys());
                if (ids[pre] !== undefined) { ed.selection({atoms: [ids[pre]]}); }
              }
              var before = document.querySelectorAll('.contexify').length;
              area.dispatchEvent(new MouseEvent('contextmenu', {
                bubbles: true, cancelable: true, button: 2, buttons: 2,
                clientX: x, clientY: y}));
              return {x: Math.round(x), y: Math.round(y),
                      installed: String(window.openchemContextMenuInstalled),
                      contexify_before: before,
                      contexify_after: document.querySelectorAll('.contexify').length};
            })())
            """
            % (fx, fy, select),
            report,
        )

    def _do_place(self, step: dict[str, Any]) -> None:
        """Click an element in the periodic table, then click the canvas.

        `{"do": "place", "element": "C", "isotope": 13}`
        `{"do": "place", "arm": false}`   click the canvas WITHOUT arming

        **`arm: false` is how "does the tool stay armed" is measured**,
        and it cannot be answered any other way: arming again before each
        click makes every click land whether Ketcher retained the tool or
        not, so a probe without it says yes regardless of the truth.

        **THE TWO-CLICK GESTURE, end to end and through the real widgets**
        -- the table's own cell button, then a synthesised canvas click,
        which is the only way to check that what the tool was armed with
        is what lands. Pair it with `report`, whose SMILES is where a
        missing mass number shows up as plain `C` rather than `[13C]`.
        """
        window = self._window
        if step.get("arm", True) is False:
            logger.warning("OPENCHEM_DRIVE: place -- canvas click, tool NOT re-armed")
            self._click_canvas(step)
            return
        window._show_periodic_table()
        dialog = getattr(window, "_periodic_table_dialog", None)
        if dialog is None:  # pragma: no cover - defensive
            logger.error("OPENCHEM_DRIVE: place -- no periodic table")
            return
        element = str(step.get("element", "C"))
        # **THE CELL FIRST, THEN THE ROW**, which is the user's order and
        # the only one that works: `select()` repopulates the isotope
        # table, so choosing a row and then clicking the cell wipes the
        # choice. Picking the row afterwards re-arms through
        # `_rearm_from_isotope`.
        dialog._buttons[element].click()
        mass = step.get("isotope")
        if mass is not None:
            for row in range(dialog._isotope_table.rowCount()):
                item = dialog._isotope_table.item(row, 0)
                if item is not None and item.text() == f"{element}-{mass}":
                    dialog._isotope_table.selectRow(row)
                    break
            else:
                logger.error("OPENCHEM_DRIVE: place -- no %s-%s row", element, mass)
        logger.warning(
            "OPENCHEM_DRIVE: place %s isotope=%s -- %s",
            element,
            dialog.isotope_for_placement(),
            window.statusBar().currentMessage(),
        )
        # **THE TOOL'S OWN HANDLERS, NOT A DOM EVENT.** Measured in the
        # running app: dispatching mouse OR pointer events at
        # `render.clientArea` leaves Ketcher's struct untouched, so a
        # DOM-level click reads as "the tool did nothing" while the tool
        # is armed perfectly well. `AtomTool2` exposes `mousedown` and
        # `mouseup` taking an event with `pageX`/`pageY` -- the same shape
        # `page2obj` consumes -- and calling those places the atom.
        #
        # That is Ketcher doing its own work with only the DOM plumbing
        # skipped, which is what every step in this file does with the
        # machine's input queue.
        self._click_canvas(step)

    def _click_canvas(self, step: dict[str, Any]) -> None:
        """One canvas click through whatever tool is currently armed.

        Shared by both halves of `place` so the armed and un-armed paths
        cannot drift: if they clicked differently, "the tool stayed
        armed" would be a claim about two different gestures.
        """
        fx = float(step.get("fx", 0.25))
        fy = float(step.get("fy", 0.25))

        def _report(value):
            logger.warning("OPENCHEM_DRIVE: place -- struct now %s", value)

        self._window._editor._backend._page.runJavaScript(
            """
            JSON.stringify((function () {
              var ed = window.ketcher.editor;
              var area = ed.render.clientArea, box = area.getBoundingClientRect();
              var x = box.left + box.width * %FX%, y = box.top + box.height * %FY%;
              var ev = {pageX: x, pageY: y, clientX: x, clientY: y,
                        button: 0, buttons: 1, target: area,
                        preventDefault: function () {},
                        stopPropagation: function () {}};
              var t = ed.tool();
              if (!t || !t.mousedown) { return {error: 'no armed tool'}; }
              t.mousedown(ev);
              if (t.mouseup) { t.mouseup(ev); }
              var s = ed.struct(), atoms = [];
              s.atoms.forEach(function (a, id) {
                atoms.push({id: id, label: a.label, isotope: a.isotope}); });
              return {count: s.atoms.size, tool: t.constructor.name,
                      atoms: atoms.slice(-4)};
            })())
            """.replace("%FX%", repr(fx)).replace("%FY%", repr(fy)),
            _report,
        )

    def _do_isotope(self, step: dict[str, Any]) -> None:
        """Label an atom, through the window's own handlers.

        `{"do": "isotope", "atom": 0, "mass": 13, "all": false}`

        **It goes through `_on_editor_atom_selected` and `_apply_isotope`,
        not through the dialog's internals**, because the wiring between
        the two is the thing worth driving: the picker cannot arm itself,
        so the window has to push the selection into it, and a step that
        called `set_isotope` directly would prove only that RDKit works.

        Pair it with `report`, whose `conformers=` is how "did a mass
        label throw the geometry away" is answered -- the exemption is the
        one part of this feature a screenshot cannot show.
        """
        window = self._window
        atom = int(step.get("atom", 0))
        window._on_editor_atom_selected(atom)
        symbol = window._selected_atom_element()
        if symbol is None:
            logger.error("OPENCHEM_DRIVE: isotope -- atom %d names nothing", atom)
            return
        window._apply_isotope(symbol, int(step.get("mass", 13)), bool(step.get("all", False)))
        logger.warning(
            "OPENCHEM_DRIVE: isotope %s-%s on atom %d (all=%s) -- %s",
            symbol,
            step.get("mass", 13),
            atom,
            bool(step.get("all", False)),
            window.statusBar().currentMessage(),
        )

    def _do_report(self, step: dict[str, Any]) -> None:
        """Log a few facts about the selected molecule, so a run can
        assert on state rather than on a screenshot."""
        window = self._window
        molecule = window._session.project.find_molecule(
            window._property_panel._selected_molecule_uuid
        )
        if molecule is None:
            logger.warning("OPENCHEM_DRIVE: report -- no molecule selected")
            return
        logger.warning(
            "OPENCHEM_DRIVE: report %s conformers=%d undo=%d smiles=%s",
            step.get("tag", ""),
            len(molecule.conformers),
            window._undo_stack.count(),
            molecule.canonical_smiles,
        )

    def _do_conformer_report(self, step: dict[str, Any]) -> None:
        """Which conformer a calculation would be handed, and what each stored one is.

        `{"do": "conformer_report", "tag": "after-opt",
          "expect": {"canonical_method": "orca_opt", "canonical_mapped": true, "conformers": 3}}`

        One line per stored conformer (id, method, energy, whether it carries the way back to the
        drawing's atoms, the first 12 characters of its `GEOMETRY` fingerprint) and one for the one
        `canonical_conformer` picks. The fingerprint is the SAME string `qc_run` logs as the identity the
        service was handed, so "the job after the optimization ran on the optimized geometry" is a
        comparison of two logged strings rather than a belief. `expect` keys: `canonical_method`,
        `canonical_mapped` (true/false), `conformers` (count held); a miss is an `EXPECT ... FAILED`.

        **THE 3D VIEWER AND THE STATUS BAR ARE READ TOO**, because "the optimized geometry is stored" and "the
        viewer shows it" are different claims and only the second is what a person sees: `viewer_index` (which
        conformer the viewer is on, zero-based, or None when it holds another molecule), `viewer_on_canonical`
        (it is on the one a calculation would be handed), `viewer_label_contains` / `viewer_label_excludes` (its
        status line), `orca_conformers` (how many held came from a quantum optimization), `origin_slot` (the
        one-based slot the canonical conformer says it took) and `status_contains` (the window's status bar).

        **AND WHAT SAYS THE MOLECULE HOLDS AN ORCA GEOMETRY**, the two places a person looks: `badge_contains` (the
        Properties header's line under the name; `badge_empty: true` asserts there is none), `explorer_contains` (the Project
        Explorer row of the selected molecule) and `methods` (every conformer's method in slot order, which is how
        "it replaced slot 2 and nothing else moved" is asserted rather than believed).
        """
        from openchem.chem.calculation_input import canonical_conformer, geometry_fingerprint
        from openchem.domain.conformer import OPTIMIZED_FROM_SLOT, is_quantum_optimized

        molecule = self._window._current_molecule()
        tag = step.get("tag", "")
        if molecule is None:
            logger.error("OPENCHEM_DRIVE: conformer_report %s -- no molecule selected", tag)
            return
        best = canonical_conformer(molecule)
        for position, conformer in enumerate(molecule.conformers):
            logger.warning(
                "OPENCHEM_DRIVE: conformer_report %s #%d id=%s method=%r energy=%s mapped=%s fingerprint=%s%s",
                tag,
                position,
                conformer.conformer_id[:8],
                conformer.method,
                conformer.energy,
                conformer.drawing_atom_ids is not None,
                geometry_fingerprint(conformer)[:12],
                "  <- canonical" if conformer is best else "",
            )
        if best is None:
            logger.warning("OPENCHEM_DRIVE: conformer_report %s -- no conformer, so no canonical one", tag)
        viewer = self._window._viewer3d
        shows_this_molecule = getattr(viewer, "_molecule", None) is molecule
        viewer_index = viewer._conformer_index if shows_this_molecule and molecule.conformers else None
        viewer_label = viewer._status_label.text() if shows_this_molecule else ""
        status = self._window.statusBar().currentMessage()
        orca_held = sum(1 for c in molecule.conformers if is_quantum_optimized(c))
        logger.warning(
            "OPENCHEM_DRIVE: conformer_report %s viewer_index=%s viewer_label=%r orca_conformers=%d status=%r",
            tag, viewer_index, viewer_label, orca_held, status,
        )
        badge = self._window._property_panel._substance_card.badge_text()
        explorer = self._window._project_explorer
        row_text = next(
            (
                explorer._list.item(i).text()
                for i in range(explorer._list.count())
                if explorer._list.item(i).data(Qt.ItemDataRole.UserRole) == molecule.uuid
            ),
            "",
        )
        methods = [c.method for c in molecule.conformers]
        logger.warning(
            "OPENCHEM_DRIVE: conformer_report %s badge=%r explorer_row=%r methods=%s", tag, badge, row_text, methods
        )
        expect = step.get("expect") or {}
        problems = []
        results_text = self._window._quantum_chemistry_panel._results_label.text()
        if "qc_results_contains" in expect and expect["qc_results_contains"] not in results_text:
            problems.append(f"Quantum Chemistry results {results_text!r} lack {expect['qc_results_contains']!r}")
        if "qc_results_excludes" in expect and expect["qc_results_excludes"] in results_text:
            problems.append(f"Quantum Chemistry results {results_text!r} contain {expect['qc_results_excludes']!r}")
        if "badge_contains" in expect and expect["badge_contains"] not in badge:
            problems.append(f"Properties badge {badge!r} lacks {expect['badge_contains']!r}")
        if expect.get("badge_empty") and badge:
            problems.append(f"Properties badge is {badge!r}, wanted none")
        if "explorer_contains" in expect and expect["explorer_contains"] not in row_text:
            problems.append(f"Project Explorer row {row_text!r} lacks {expect['explorer_contains']!r}")
        if "explorer_excludes" in expect and expect["explorer_excludes"] in row_text:
            problems.append(f"Project Explorer row {row_text!r} contains {expect['explorer_excludes']!r}")
        if "methods" in expect and methods != expect["methods"]:
            problems.append(f"conformer methods {methods}, wanted {expect['methods']}")
        if "orca_conformers" in expect and orca_held != expect["orca_conformers"]:
            problems.append(f"{orca_held} ORCA conformers held, wanted {expect['orca_conformers']}")
        if "viewer_index" in expect and viewer_index != expect["viewer_index"]:
            problems.append(f"viewer is on {viewer_index}, wanted {expect['viewer_index']}")
        if expect.get("viewer_on_canonical"):
            canonical_position = next((i for i, c in enumerate(molecule.conformers) if c is best), None)
            if viewer_index is None or viewer_index != canonical_position:
                problems.append(f"viewer is on {viewer_index}, the canonical conformer is {canonical_position}")
        if "viewer_label_contains" in expect and expect["viewer_label_contains"] not in viewer_label:
            problems.append(f"viewer label {viewer_label!r} lacks {expect['viewer_label_contains']!r}")
        if "viewer_label_excludes" in expect and expect["viewer_label_excludes"] in viewer_label:
            problems.append(f"viewer label {viewer_label!r} contains {expect['viewer_label_excludes']!r}")
        if "status_contains" in expect and expect["status_contains"] not in status:
            problems.append(f"status bar {status!r} lacks {expect['status_contains']!r}")
        if "origin_slot" in expect:
            recorded = best.provenance.parameters.get(OPTIMIZED_FROM_SLOT) if best and best.provenance else None
            if recorded != expect["origin_slot"]:
                problems.append(f"the canonical conformer records origin slot {recorded}, wanted {expect['origin_slot']}")
        if "conformers" in expect and len(molecule.conformers) != expect["conformers"]:
            problems.append(f"{len(molecule.conformers)} conformers held, wanted {expect['conformers']}")
        if "canonical_method" in expect and (best.method if best else None) != expect["canonical_method"]:
            problems.append(f"canonical method is {best.method if best else None!r}, wanted {expect['canonical_method']!r}")
        if "canonical_mapped" in expect and (best is not None and best.drawing_atom_ids is not None) != bool(
            expect["canonical_mapped"]
        ):
            problems.append(f"canonical conformer mapped is {best is not None and best.drawing_atom_ids is not None}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT conformer_report FAILED[%s] -- %s", tag, "; ".join(problems))

    def _do_orca_optimize_button(self, step: dict[str, Any]) -> None:
        """Ask for an ORCA optimization of one conformer through the REAL door, and assert it started nothing.

        `{"do": "orca_optimize_button", "conformer": 1, "via": "button",
          "expect": {"chosen_slot": 2, "calc_type": "Geometry Optimization", "job_started": false}}`

        `conformer` is the ZERO-BASED slot the 3D viewer is put on first (the viewer's own state, as pressing `>` would);
        `via` is `"button"` (the viewer's "ORCA optimize") or `"menu"` (Tools > ORCA Geometry Optimization...). Nothing is
        pressed past that: the panel is only SET UP, and Run is a separate `qc_run` step. What the panel reads afterwards
        is logged and asserted: `chosen_slot` (one-based slot its Conformer box holds, 0 = Automatic), `calc_type`,
        `job_started` and `status_contains`.
        """
        from PySide6.QtGui import QAction

        window = self._window
        molecule = window._current_molecule()
        if molecule is None or not molecule.conformers:
            logger.error("OPENCHEM_DRIVE: orca_optimize_button -- no molecule with conformers is selected")
            return
        viewer = window._viewer3d
        if "conformer" in step:
            viewer._conformer_index = int(step["conformer"])
            viewer._refresh_view()
        service = window._services.quantum_chemistry_service
        busy_before = len(service._active_jobs)
        if step.get("via", "button") == "menu":
            action = next(
                (a for a in window.menuBar().findChildren(QAction) if a.text() == "ORCA Geometry Optimization..."), None
            )
            if action is None:
                logger.error("OPENCHEM_DRIVE: orca_optimize_button -- the Tools menu has no such entry")
                return
            action.trigger()
        else:
            if not viewer._orca_button.isEnabled():
                logger.error("OPENCHEM_DRIVE: orca_optimize_button -- the button is DISABLED; not clicked")
                return
            viewer._orca_button.click()
        panel = window._quantum_chemistry_panel
        chosen_id = panel._conformer_combo.currentData() or ""
        chosen_slot = next((i + 1 for i, c in enumerate(molecule.conformers) if c.conformer_id == chosen_id), 0)
        calc_type = panel._calc_type_combo.currentText()
        started = len(service._active_jobs) > busy_before
        status = window.statusBar().currentMessage()
        logger.warning(
            "OPENCHEM_DRIVE: orca_optimize_button via=%s chosen_slot=%s box=%r calc_type=%r job_started=%s status=%r",
            step.get("via", "button"), chosen_slot, panel._conformer_combo.currentText(), calc_type, started, status,
        )
        expect = step.get("expect") or {}
        problems = []
        if "chosen_slot" in expect and chosen_slot != expect["chosen_slot"]:
            problems.append(f"the Conformer box holds slot {chosen_slot}, wanted {expect['chosen_slot']}")
        if "calc_type" in expect and calc_type != expect["calc_type"]:
            problems.append(f"calculation is {calc_type!r}, wanted {expect['calc_type']!r}")
        if "job_started" in expect and started != bool(expect["job_started"]):
            problems.append(f"job_started is {started}, wanted {expect['job_started']}")
        if "status_contains" in expect and expect["status_contains"] not in status:
            problems.append(f"status bar {status!r} lacks {expect['status_contains']!r}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT orca_optimize_button FAILED -- %s", "; ".join(problems))

    def _do_optimize_engine_menu(self, step: dict[str, Any]) -> None:
        """Open the 3D viewer's "Other engine" menu, list it, and (optionally) press one entry; assert what the panel was set up to do.

        `{"do": "optimize_engine_menu", "conformer": 0, "engine": "xtb",
          "expect": {"entries": ["Optimize with xtb", "Optimize with Psi4 (not set up)"], "selected_engine": "xtb",
                     "job_started": false, "status_contains": "press Run", "method": "GFN2-xTB",
                     "disabled_reason_contains": "Settings"}}`

        The menu is filled the way opening it fills it (`aboutToShow`). `engine` is a provider id; an entry that is greyed is
        an ERROR to press, never pressed. Nothing is started: Run is a separate `qc_run` step.
        """
        window = self._window
        molecule = window._current_molecule()
        if molecule is None or not molecule.conformers:
            logger.error("OPENCHEM_DRIVE: optimize_engine_menu -- no molecule with conformers is selected")
            return
        viewer = window._viewer3d
        if "conformer" in step:
            viewer._conformer_index = int(step["conformer"])
            viewer._refresh_view()
        service = window._services.quantum_chemistry_service
        busy_before = len(service._active_jobs)
        button_enabled = viewer._engine_button.isEnabled()
        viewer._engine_menu.aboutToShow.emit()
        actions = viewer._engine_menu.actions()
        entries = [a.text() for a in actions]
        reasons = [a.toolTip() for a in actions if not a.isEnabled()]
        logger.warning("OPENCHEM_DRIVE: optimize_engine_menu button_enabled=%s entries=%r greyed_reasons=%r", button_enabled, entries, reasons)
        problems = []
        engine = step.get("engine")
        if engine:
            names = {c.provider_id: c.name for c in service.optimization_choices()}
            action = next((a for a in actions if a.text().startswith(f"Optimize with {names.get(engine, engine)}")), None)
            if action is None or not action.isEnabled():
                problems.append(f"the entry for {engine!r} is missing or greyed: {entries!r}")
            else:
                action.trigger()
        panel = window._quantum_chemistry_panel
        selected = panel._selected_engine_id()
        method = panel._method_combo.currentText()
        started = len(service._active_jobs) > busy_before
        status = window.statusBar().currentMessage()
        logger.warning(
            "OPENCHEM_DRIVE: optimize_engine_menu pressed=%s selected_engine=%s method=%r calc_type=%r job_started=%s status=%r panel_status=%r",
            engine, selected, method, panel._calc_type_combo.currentText(), started, status, panel._status_label.text(),
        )
        expect = step.get("expect") or {}
        if "button_enabled" in expect and bool(expect["button_enabled"]) != button_enabled:
            problems.append(f"button enabled is {button_enabled}, wanted {expect['button_enabled']}")
        if "entries" in expect and entries != expect["entries"]:
            problems.append(f"entries {entries!r}, wanted {expect['entries']!r}")
        if "disabled_reason_contains" in expect and not any(expect["disabled_reason_contains"] in r for r in reasons):
            problems.append(f"no greyed entry's tooltip contains {expect['disabled_reason_contains']!r}: {reasons!r}")
        if "selected_engine" in expect and selected != expect["selected_engine"]:
            problems.append(f"the panel's engine is {selected!r}, wanted {expect['selected_engine']!r}")
        if "method" in expect and method != expect["method"]:
            problems.append(f"the method box holds {method!r}, wanted {expect['method']!r}")
        if "job_started" in expect and started != bool(expect["job_started"]):
            problems.append(f"job_started is {started}, wanted {expect['job_started']}")
        if "status_contains" in expect and expect["status_contains"] not in panel._status_label.text():
            problems.append(f"the panel's status {panel._status_label.text()!r} lacks {expect['status_contains']!r}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT optimize_engine_menu FAILED -- %s", "; ".join(problems))

    def _do_qc_progress_report(self, step: dict[str, Any]) -> None:
        """Read what the Quantum Chemistry panel SHOWS about a running job: the readout line, Stop and keep, and the log.

        `{"do": "qc_progress_report", "tag": "mid", "expect": {"visible": true, "progress_contains": ["cycle"],
          "keep_enabled": true, "log_contains": ["GEOMETRY OPTIMIZATION CYCLE"], "log_lines_at_least": 50}}`
        """
        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_progress_report -- no Quantum Chemistry panel on this window")
            return
        label = panel._progress_label
        text = label.text()
        visible = label.isVisibleTo(panel)
        keep = panel._keep_button.isEnabled()
        log = panel._output_log.toPlainText()
        lines = log.count(chr(10))
        tail = [line for line in log.splitlines() if line.strip()][-2:]
        logger.warning(
            "OPENCHEM_DRIVE: qc_progress_report %s | visible=%s keep_enabled=%s log_lines=%d | readout=%r | log_tail=%r",
            step.get("tag", ""), visible, keep, lines, text, tail,
        )
        expect = step.get("expect") or {}
        problems = []
        if "visible" in expect and bool(expect["visible"]) != visible:
            problems.append(f"readout visible is {visible}, wanted {expect['visible']}")
        for needle in expect.get("progress_contains", []):
            if needle not in text:
                problems.append(f"readout {text!r} lacks {needle!r}")
        if "keep_enabled" in expect and bool(expect["keep_enabled"]) != keep:
            problems.append(f"Stop and keep enabled is {keep}, wanted {expect['keep_enabled']}")
        for needle in expect.get("log_contains", []):
            if needle not in log:
                problems.append(f"the log lacks {needle!r}")
        if "log_lines_at_least" in expect and lines < int(expect["log_lines_at_least"]):
            problems.append(f"the log has {lines} lines, wanted at least {expect['log_lines_at_least']}")
        if problems:
            logger.error("OPENCHEM_DRIVE: EXPECT qc_progress_report FAILED -- %s", "; ".join(problems))

    def _do_qc_stop_keep(self, step: dict[str, Any]) -> None:
        """Press the panel's REAL "Stop and keep geometry" button. Disabled is an ERROR (nothing is pressed). Follow it with `qc_wait`."""
        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None or not panel._keep_button.isEnabled():
            logger.error("OPENCHEM_DRIVE: qc_stop_keep -- the button is missing or DISABLED; not pressed")
            return
        panel._keep_button.click()
        logger.warning("OPENCHEM_DRIVE: qc_stop_keep pressed")

    def _do_rotate(self, step: dict[str, Any]) -> None:
        """Turn the structure in the 2D editor, as a real drag.

        **SYNTHESISED ON THE PAGE, not through the machine's input
        queue** -- same reason as every other step here, and the same
        reason the rotation tests do it this way: the overlay's handlers
        are ordinary DOM listeners, so dispatching to them exercises the
        whole path (rulers, readout, the commit on mouseup) without the
        cursor moving or the window needing focus.

        `dx`/`dy` are pixels of drag, which the mode reads as half a
        degree each -- so `{"dx": 120}` is 60 degrees about the vertical
        axis. Deliberately NOT angles: a step that set the angles
        directly would skip the gesture, and the gesture is the thing
        being checked.
        """
        editor = self._window._editor
        editor._rotate_button.setChecked(True)
        dx, dy = int(step.get("dx", 120)), int(step.get("dy", 0))
        editor._backend._page.runJavaScript(
            """
            (function () {
              var o = document.querySelector('.openchem-rotate');
              if (!o) { return 'no overlay -- is the drawing flat?'; }
              function at(type, target, x, y) {
                target.dispatchEvent(new MouseEvent(
                  type, {clientX: x, clientY: y, bubbles: true}));
              }
              at('mousedown', o, 200, 200);
              at('mousemove', window, %d, %d);
              at('mouseup', window, %d, %d);
              return 'dragged';
            })();
            """
            % (200 + dx, 200 + dy, 200 + dx, 200 + dy),
            lambda result: logger.warning("OPENCHEM_DRIVE: rotate -> %s", result),
        )

    def _do_visual_check(self, step: dict[str, Any]) -> None:
        """Run the geometric oracle against one surface and log its findings.

        `{"do": "visual_check", "surface": "properties", "tag": "at-minimum"}`

        **THIS IS THE HALF A SCREENSHOT CANNOT BE.** A crop shows a reader
        that something is wrong; this says WHICH widget and by how many
        pixels, in a line a diff can compare. It pairs with `shot` and never
        replaces it -- the same relationship `jobs_report` has, where the
        flag it carries is invisible to any picture.

        **A SCROLLING SURFACE IS JUDGED AGAINST ITS VIEWPORT**, never against
        its own content rectangle. Content legitimately extends past a
        viewport -- that is what scrolling IS -- so judging the content
        widget against itself would report nothing forever, which is the
        failure mode `horizontalScrollBar().maximum() == 0` already has.

        Surfaces: `properties`, `batch` and `compare` (each panel, against
        its scroll viewport -- see `_enclosing_scroll_area` for why the
        three do not find that viewport the same way), `window`, and any
        dialog `shot` can already reach -- `dialog`, `lewis`, `periodic`,
        `details`, `spatial`, `popout`.

        **A SURFACE WITH NO SINGLE SCROLL AREA IS JUDGED AGAINST ITS OWN
        RECTANGLE, WHICH MAKES THE OVERFLOW TERM NEARLY VACUOUS THERE** --
        a child is inside its parent by construction unless something
        positioned it outside. Said out loud rather than left to be
        discovered: on such a surface the useful predicates are the other
        three, and a clean overflow result is close to a tautology.
        """
        from PySide6.QtCore import QPoint, QRect
        from PySide6.QtWidgets import QScrollArea

        from openchem.ui import visual_check

        name = str(step.get("surface", "properties"))
        tag = str(step.get("tag", name))
        root = self._surface(name)
        if root is None:
            return

        # THE SCROLL AREA IS SOMETIMES INSIDE THE SURFACE AND SOMETIMES
        # AROUND IT, and the difference decides whether the overflow term
        # measures anything at all. `PropertyPanel` builds its own
        # (`property_panel.py` does `panel.findChild(QScrollArea)`), so the
        # viewport is a DESCENDANT. `BatchPanel` and `ComparisonPanel` are
        # handed to `MainWindow._wrap_scrollable`, so their viewport is an
        # ANCESTOR -- and a downward-only search finds none, leaves `bounds`
        # at None, and judges the panel against its own rectangle, which is
        # the near-tautology this step's docstring already warns about.
        bounds = None
        areas = root.findChildren(QScrollArea)
        if len(areas) == 1:
            root = areas[0].viewport()
            bounds = root.rect()
        else:
            enclosing = self._enclosing_scroll_area(root)
            if enclosing is not None:
                # Mapped INTO the surface's own coordinates rather than
                # taken as `viewport.rect()`: the walk reports item
                # geometry in `space` coordinates, and with the panel
                # scrolled down by N its origin sits at -N in the
                # viewport, so an unmapped rect would judge every row
                # against a window N pixels off.
                viewport = enclosing.viewport()
                bounds = QRect(root.mapFrom(viewport, QPoint(0, 0)), viewport.size())

        # `"tolerance": -1000` is how a run CONFIRMS THE ORACLE CAN STILL SAY
        # NO. Every surface in this application is clean today, and Qt clamps
        # a resize to each widget's own minimum, so no script can squeeze a
        # real panel into a real finding -- which leaves "0 findings" and
        # "the wiring is dead" indistinguishable from the log. Lowering the
        # tolerance makes every measured item report, which proves the
        # geometry reached the predicates and the findings reached the log.
        tolerance = int(step.get("tolerance", visual_check.DEFAULT_TOLERANCE))
        items = visual_check.painted_items(root, root)
        findings = visual_check.check_surface(root, bounds, root, tolerance)
        # THE POPULATION IS LOGGED EVEN WHEN NOTHING IS WRONG. "Nothing
        # overflowed" and "the walk found nothing to measure" are opposite
        # outcomes that read identically in an empty findings list, and the
        # second is how an over-broad exclusion reads as a clean run.
        # Header titles are painted by the VIEW and counted apart: an item-view
        # panel reached a handful of painted items and a clean result there was
        # a weak statement, so the header population is logged beside them.
        headers = visual_check.header_sections(root)
        logger.warning(
            "OPENCHEM_DRIVE: visual_check %s [%s] -- %d painted item(s), %d header title(s), %d finding(s)",
            tag,
            name,
            len(items),
            len(headers),
            len(findings),
        )
        for finding in findings:
            logger.warning("OPENCHEM_DRIVE:     %s", finding.describe())

    @staticmethod
    def _enclosing_scroll_area(widget):
        """The `QScrollArea` this widget is the scrolled CONTENT of, if any.

        Deliberately not "the nearest scroll-area ancestor": a panel holding
        a `QTableWidget` sits under that table's own viewport for some
        descendants, and answering with it would judge the panel against a
        window belonging to one of its children. `area.widget() is widget`
        is the question that means "this area scrolls THIS surface".
        """
        from PySide6.QtWidgets import QScrollArea

        parent = widget.parentWidget()
        while parent is not None:
            if isinstance(parent, QScrollArea) and parent.widget() is widget:
                return parent
            parent = parent.parentWidget()
        return None

    def _surface(self, name: str):
        """Resolve a surface name to a widget, or log why it could not be.

        A name that matches nothing is LOGGED rather than ignored. A silent
        no-op here would photograph the wrong thing while the log looked
        perfectly healthy, which is the wrong-panel-id trap this harness has
        already been caught by once.
        """
        if name == "properties":
            return self._window._property_panel
        if name == "results":
            # The reader itself, never the dock or the scroll wrapper around
            # it: the oracle maps painted items into the surface's own
            # rectangle, and handing it the wrapper would measure the
            # viewport rather than the thing laid out inside it.
            return self._window._results_view
        if name == "batch":
            return self._window._batch_panel
        if name == "compare":
            return self._window._comparison_panel
        if name == "window":
            return self._window
        attr = {
            "dialog": "_dialog",
            "lewis": "_lewis",
            "periodic": "_periodic",
            "details": "_details",
            "spatial": "_spatial",
            "popout": "_popout",
        }.get(name)
        if attr is None:
            logger.error("OPENCHEM_DRIVE: unknown visual_check surface %r", name)
            return None
        widget = getattr(self, attr, None)
        if widget is None:
            logger.error("OPENCHEM_DRIVE: no %s open for visual_check", name)
        return widget

    def _do_dump(self, step: dict[str, Any]) -> None:
        """Dump the Properties panel's row geometry to the log.

        The same measurement `OPENCHEM_INSTRUMENT_PANEL` produces, but at
        a moment the script chooses. That variable fires the dump from
        inside `_report_row`, which only ever catches a REPORT row -- an
        alert row could not be measured at all without either editing the
        panel or clicking through by hand.
        """
        from openchem.ui.panels import property_panel

        property_panel._dump_panel_metrics(self._window._property_panel)
        property_panel._dump_height_budget(self._window._property_panel)
        # The container walk belongs here and was missing: a starved
        # SECTION is handed its height by the container's layout, and
        # `item.minimumSize()` beside `item.hasHeightForWidth()` is the
        # only place the height-for-width substitution is visible rather
        # than inferred. Without it this step can show that a section is
        # starved but not what starved it.
        property_panel._dump_container_items(self._window._property_panel)
        property_panel._dump_width_budget(self._window._property_panel)
        # ...and the RENDERED geometry, which is a different question
        # from the one above it. `_dump_width_budget` reports
        # minimum-width PRESSURE; this reports what actually got laid
        # out past the viewport edge, which is what a reader loses
        # characters to. A widget can pass either and fail the other.
        property_panel._dump_rendered_overflow(self._window._property_panel)

    def _do_geometry(self, step: dict[str, Any]) -> None:
        """Dump the right-hand width budget, one line per quantity.

        **FOUR WIDTHS THAT MUST NOT BE CONFLATED**, which is why they are
        logged side by side rather than summarised: a panel's MINIMUM
        width, its ACTUAL width, the AVAILABLE width, and the central
        widget's minimum. A panel whose minimum is sane but whose actual
        width suddenly expands is a different bug from one whose minimum
        is intrinsically too large, and a single "too wide" number cannot
        tell them apart.

        It walks `dock -> scroll area -> content -> widest child` and
        names that child, because knowing WHICH dock is too wide without
        knowing WHAT is forcing it is not actionable.

        The window's `sizeHint`/`minimumSizeHint` are logged next to its
        actual `size`, since a widget can change what the window ASKS FOR
        without the window changing size yet -- a deferred request that
        only bites at the next maximize is exactly the shape of the
        reported "had to leave fullscreen to recover it" bug.
        """
        from PySide6.QtWidgets import QScrollArea

        window = self._window
        label = str(step.get("label", ""))
        screen = window.screen()
        available = screen.availableGeometry().width() if screen is not None else -1

        logger.warning(
            "GEOMETRY[%s] window size=%dx%d hint=%d min=%d minHint=%d "
            "maximized=%s available=%d",
            label,
            window.width(),
            window.height(),
            window.sizeHint().width(),
            window.minimumWidth(),
            window.minimumSizeHint().width(),
            window.isMaximized(),
            available,
        )

        central = window.centralWidget()
        if central is not None:
            # BOTH MINIMUMS, because they are different questions and the
            # obvious one is the wrong one. `minimumSizeHint()` is Qt's
            # RECOMMENDED minimum and is unmoved by `setMinimumWidth`, so a
            # centre with an enforced 400 px floor still reports 282 here --
            # measured, and it cost a guard that failed against correct code.
            # `minimumWidth()` is what the layout is actually held to.
            logger.warning(
                "GEOMETRY[%s]   central width=%d minHint=%d min=%d",
                label,
                central.width(),
                central.minimumSizeHint().width(),
                central.minimumWidth(),
            )
            # Follow the widest child DOWN, so the culprit is named rather
            # than merely localised to "the central widget".
            for line in self._widest_chain(central):
                logger.warning("GEOMETRY[%s]     central %s", label, line)
            # ...and every descendant over the threshold, because the
            # chain stops when no direct child explains its parent, which
            # is exactly the case where the demand comes from something
            # nested inside an intermediate container.
            floor = int(step.get("floor", 300))
            for child in central.findChildren(QWidget):
                width = child.minimumSizeHint().width()
                if width < floor:
                    continue
                text = getattr(child, "text", None)
                shown = f" text={text()[:40]!r}" if callable(text) else ""
                logger.warning(
                    "GEOMETRY[%s]     wide %s(%s) minHint=%d min=%d%s",
                    label,
                    type(child).__name__,
                    child.objectName() or "unnamed",
                    width,
                    child.minimumWidth(),
                    shown,
                )

        rail_bar = self._rail_toolbar()
        if rail_bar is not None:
            # In WINDOW coordinates, because "is the rail on screen" is a
            # question about where it sits, not about isVisible() -- which
            # is True for a rail sitting entirely past the right edge.
            top_left = rail_bar.mapTo(window, rail_bar.rect().topLeft())
            logger.warning(
                "GEOMETRY[%s]   rail width=%d minHint=%d x=%d..%d hidden=%s",
                label,
                rail_bar.width(),
                rail_bar.minimumSizeHint().width(),
                top_left.x(),
                top_left.x() + rail_bar.width(),
                rail_bar.isHidden(),
            )

        for dock in window._right_docks:
            content = dock.widget()
            logger.warning(
                "GEOMETRY[%s]   dock %-22s hidden=%-5s width=%4d minHint=%4d "
                "hint=%4d max=%d",
                label,
                dock.objectName(),
                dock.isHidden(),
                dock.width(),
                dock.minimumSizeHint().width(),
                dock.sizeHint().width(),
                dock.maximumWidth(),
            )
            if isinstance(content, QScrollArea):
                inner = content.widget()
                logger.warning(
                    "GEOMETRY[%s]     scroll minHint=%d viewport=%d "
                    "| content minHint=%s hint=%s",
                    label,
                    content.minimumSizeHint().width(),
                    content.viewport().width(),
                    inner.minimumSizeHint().width() if inner else "-",
                    inner.sizeHint().width() if inner else "-",
                )
                widest = self._widest_child(inner)
                if widest:
                    logger.warning("GEOMETRY[%s]     widest %s", label, widest)
            elif content is not None:
                logger.warning(
                    "GEOMETRY[%s]     content minHint=%d hint=%d",
                    label,
                    content.minimumSizeHint().width(),
                    content.sizeHint().width(),
                )
                widest = self._widest_child(content)
                if widest:
                    logger.warning("GEOMETRY[%s]     widest %s", label, widest)

    @classmethod
    def _widest_chain(cls, widget, depth: int = 0) -> list[str]:
        """Walk down the widest child at each level, naming the chain.

        A single "the central widget wants 1336" is not actionable -- the
        question is WHICH descendant is asking for it. Following the
        widest child answers that, and stops as soon as a level no longer
        explains its parent (within 20 px), because past that point the
        parent's own margins are the remainder rather than any child.
        """
        lines: list[str] = []
        current = widget
        while current is not None and depth < 8:
            children = [
                child
                for child in current.findChildren(QWidget)
                if child.parent() is current
            ]
            if not children:
                break
            width, widest = max(
                ((c.minimumSizeHint().width(), c) for c in children),
                key=lambda pair: pair[0],
            )
            lines.append(
                f"{'  ' * depth}-> {type(widest).__name__}"
                f"({widest.objectName() or 'unnamed'}) minHint={width} "
                f"min={widest.minimumWidth()}"
            )
            if width < current.minimumSizeHint().width() - 20:
                break
            current = widest
            depth += 1
        return lines

    @staticmethod
    def _widest_child(widget) -> str:
        """The child demanding the most width, named.

        Direct children only. Recursing would report a leaf whose parent
        already accommodates it, which names the wrong thing -- what is
        wanted is the row that sets the panel's own minimum.
        """
        if widget is None:
            return ""
        ranked = sorted(
            (
                (child.minimumSizeHint().width(), child)
                for child in widget.findChildren(QWidget)
                if child.parent() is widget
            ),
            key=lambda pair: pair[0],
            reverse=True,
        )
        return ", ".join(
            f"{type(child).__name__}({child.objectName() or 'unnamed'})={width}"
            for width, child in ranked[:3]
        )

    def _rail_toolbar(self):
        from PySide6.QtWidgets import QToolBar

        for bar in self._window.findChildren(QToolBar):
            if bar.objectName() == "Panel_Rail":
                return bar
        return None

    def _do_formulation(self, step: dict[str, Any]) -> None:
        """Add a stated formulation and show its report.

        `{"do": "formulation"}` uses ANFO, the case the whole feature
        exists for -- both components are refused by Kamlet-Jacobs'
        arbitrary on their own and the mixture lands inside it -- so a
        run with no arguments still exercises the interesting path. A
        `components` list of `[name, smiles, mass_fraction, dHf]` rows
        and a `density` override state a different recipe.

        **IT GOES THROUGH `_formulation_report_dialog`, WHICH IS THE
        PRODUCTION PATH**, rather than calling `build_formulation_report`
        here. Calling the builder directly would photograph a report the
        application never renders, which is the harness proving its own
        arithmetic instead of the feature -- the same distinction
        `jobs_cancel` draws by pressing the real button.

        `show()`, never `exec()`: a modal spins its own event loop inside
        this handler and an unattended run stalls with nobody to close
        the window.
        """
        from openchem.domain.formulation import FormulationComponent, FormulationModel

        window = self._window
        project = window._session.project
        if project is None:
            logger.error("OPENCHEM_DRIVE: no project to add a formulation to")
            return
        rows = step.get(
            "components",
            [
                ["Ammonium nitrate", "[NH4+].[N+](=O)([O-])[O-]", 0.945, -87.3],
                ["Fuel oil", "CCCCCCCCCCCC", 0.055, -83.9],
            ],
        )
        formulation = FormulationModel(
            display_name=str(step.get("name", "ANFO")),
            components=tuple(
                FormulationComponent(
                    display_name=str(row[0]),
                    smiles=str(row[1]),
                    mass_fraction=float(row[2]),
                    enthalpy_kcal_per_mol=float(row[3]),
                )
                for row in rows
            ),
            loading_density=float(step.get("density", 0.85)),
        )
        project.formulations.append(formulation)
        window._project_explorer.refresh()
        self._dialog = None
        dialog = window._formulation_report_dialog(formulation)
        dialog.setParent(window)
        dialog.setWindowFlag(Qt.WindowType.Dialog, True)
        if "width" in step:
            dialog.resize(int(step["width"]), int(step.get("height", dialog.height())))
        dialog.show()
        self._dialog = dialog
        logger.info(
            "OPENCHEM_DRIVE: formulation %r, %d components, rho0=%s",
            formulation.display_name,
            len(formulation.components),
            formulation.loading_density,
        )

    def _do_crystal(self, step: dict[str, Any]) -> None:
        """Import a CIF by PATH and show its report, with no file dialog.

        `{"do": "crystal", "path": "tests/fixtures/cif/1569411.cif"}`,
        then `{"do": "shot", "widget": "dialog"}`.

        **IT GOES THROUGH `crystal_report_dialog`, WHICH IS THE PRODUCTION
        PATH**, rather than calling `build_crystal_report` here: calling
        the builder directly would photograph a report the application
        never renders, which is the harness proving its own arithmetic
        instead of the feature.

        `show()`, never `exec()`, for the reason `_do_lewis` gives.
        """
        from pathlib import Path

        from openchem.chem.cif import CifError, read_cif
        from openchem.chem.crystal_report import build_crystal_report
        from openchem.domain.crystal import CrystalModel

        window = self._window
        project = window._session.project
        path = Path(str(step.get("path", "")))
        if project is None or not path.is_file():
            logger.error("OPENCHEM_DRIVE: no project, or no such CIF: %s", path)
            return
        text = path.read_text(encoding="utf-8", errors="replace")
        try:
            crystal = read_cif(text)
        except CifError as exc:
            logger.error("OPENCHEM_DRIVE: %s did not parse: %s", path.name, exc)
            return
        project.crystals.append(
            CrystalModel(
                display_name=crystal.name or path.stem,
                cif_text=text,
                source_name=path.name,
            )
        )
        window._project_explorer.refresh()
        self._dialog = None
        dialog = window.crystal_report_dialog(build_crystal_report(crystal), path.name)
        dialog.setParent(window)
        dialog.setWindowFlag(Qt.WindowType.Dialog, True)
        if "width" in step:
            dialog.resize(int(step["width"]), int(step.get("height", dialog.height())))
        if step.get("everything"):
            # The report opens with STRUCTURE and GEOMETRY collapsed and
            # the depth at Standard, which is how the crystal report has
            # always opened -- the cell volume and the density sit behind
            # the same fold. `{"everything": true}` is what lets a shot
            # show the rows rather than the headings.
            from PySide6.QtWidgets import QToolButton

            from openchem.ui.widgets.collapsible_section import CollapsibleSection
            from openchem.domain.structure_resolution import ResolvedStructure
            from openchem.ui.widgets.fact_view import FactView

            view = dialog.findChild(FactView)
            if view is not None:
                view._detail.setCurrentIndex(view._detail.count() - 1)
                # A needle narrows the report to the rows worth
                # photographing -- a 44-fact report does not fit one
                # window, and the view expands every section while
                # filtering, which is what makes this enough on its own.
                needle = str(step.get("filter", ""))
                if needle:
                    view.search_box().setText(needle)
                for section in view.findChildren(CollapsibleSection):
                    button = section.findChild(QToolButton)
                    if button is not None and not button.isChecked():
                        button.click()
        dialog.show()
        self._dialog = dialog
        logger.info(
            "OPENCHEM_DRIVE: crystal %s, a=%.4f, %d operations, wavelength=%s",
            crystal.name or path.stem,
            crystal.lattice.a,
            len(crystal.operations),
            crystal.radiation_wavelength,
        )

    def _do_particle(self, step: dict[str, Any]) -> None:
        """Open the quark editor on a stated content.

        `{"do": "particle", "content": "u d s"}`, then
        `{"do": "shot", "widget": "dialog"}`. An antiquark is written
        `dbar`, matching the picker.

        **IT DRIVES THE COMBO BOXES, not `identify` directly.** Calling
        the arithmetic here would photograph a verdict the dialog never
        rendered -- and the defect this step exists to have caught was
        exactly a broken selection sitting behind correct arithmetic:
        the editor opened on `u u u` while every test passed, because
        `content()` read the boxes and was right about the wrong ones.
        """
        from openchem.domain.particle import Flavour
        from openchem.ui.dialogs.particle_dialog import ParticleDialog

        window = self._window
        spec = str(step.get("content", "u u d")).split()
        self._dialog = None
        dialog = ParticleDialog(window)
        try:
            dialog._meson.setChecked(len(spec) == 2)
            for slot, token in enumerate(spec[:3]):
                anti = token.endswith("bar")
                dialog._select(slot, Flavour(token[:-3] if anti else token), anti)
        except (ValueError, KeyError) as exc:
            logger.error("OPENCHEM_DRIVE: cannot compose %r: %s", spec, exc)
            dialog.deleteLater()
            return
        dialog.setWindowFlag(Qt.WindowType.Dialog, True)
        dialog.show()
        self._dialog = dialog
        logger.info(
            "OPENCHEM_DRIVE: particle %s -> %s | %s",
            " ".join(spec),
            dialog.verdict_text(),
            dialog.measured_text()[:80] or "(no measured values)",
        )

    def _do_depiction(self, step: dict[str, Any]) -> None:
        """Open a declared DEPICTION in a FactView, with a structure to draw on.

        `{"do": "depiction", "calculator": "lewis_sites", "smiles": "CS(C)=O"}`,
        then `{"do": "shot", "widget": "dialog"}`.

        **IT SUPPLIES THE RENDER CONTEXT THE WAY A HOST DOES**, through
        `FactView.set_structure_resolver`, rather than handing the widget
        a molblock directly. The annotation carries atom indices and no
        geometry on purpose, so the thing worth photographing is whether
        the resolution actually happens -- a view with no resolver draws a
        sentence, which is correct and is NOT the picture.

        It LOGS what was declared and whether a picture resulted, because
        the three states photograph identically at a glance: nothing
        declared, declared with no structure to draw on, and drawn.
        """
        from openchem.domain.molecule import MoleculeModel
        from openchem.domain.report import valid_chart_annotation
        from openchem.domain.structure_resolution import ResolvedStructure
        from openchem.ui.widgets.depiction_widget import DepictionWidget
        from openchem.ui.widgets.fact_view import FactView

        self._dialog = None
        registry = self._window._services.calculator_registry
        wanted = str(step.get("calculator", ""))
        definition = registry.get(wanted)
        compute = getattr(getattr(definition, "execution", None), "compute", None)
        if compute is None:
            logger.error("OPENCHEM_DRIVE: no in-process calculator %r", wanted)
            return

        # THROUGH THE ENGINE, never `import rdkit` -- `app/` and `ui/` may
        # not import a chemistry toolkit directly, which
        # `tests/test_layering.py` holds and which caught the first draft
        # of this step. `_do_smiles` goes the same way.
        engine = self._window._services.chemistry_engine
        molecule = MoleculeModel(display_name=str(step.get("smiles", "")))
        try:
            engine.set_structure_from_smiles(molecule, str(step.get("smiles", "")))
        except Exception as exc:
            logger.error("OPENCHEM_DRIVE: could not build %r: %s", step.get("smiles"), exc)
            return
        molblock = molecule.molblock
        mol = engine.mol_from_molblock(molblock)
        report = compute(mol, "drive-uuid", dict(step.get("parameters") or {}))

        charts = tuple(getattr(report, "charts", ()) or ())
        logger.warning(
            "OPENCHEM_DRIVE: depiction tag=%s calculator=%s facts=%d charts=%d",
            step.get("tag", ""),
            wanted,
            len(report.facts),
            len(charts),
        )
        for chart in charts:
            layer = getattr(chart, "layer", None)
            logger.warning(
                "OPENCHEM_DRIVE:   chart %s valid=%s atoms=%s labels=%s",
                type(chart).__name__,
                valid_chart_annotation(chart),
                None if layer is None else layer.atom_colors,
                None if layer is None else layer.atom_labels,
            )

        dialog = QDialog(self._window)
        dialog.setWindowTitle(f"{report.name} - declared depiction")
        dialog.resize(520, 640)
        view = FactView(dialog)
        # Takes the REPORT now, not a uuid -- see `set_structure_resolver`.
        # This harness resolves unconditionally because it is showing the
        # depiction it was asked to show; a production host refuses a stale
        # one, which is what `resolve_structure_for_report` is for.
        view.set_structure_resolver(lambda _report: ResolvedStructure.of(molblock))
        view.set_report(report, title=report.name)
        layout = QVBoxLayout(dialog)
        layout.addWidget(view)
        dialog.show()
        self._dialog = dialog

        drawn = [w for w in view.chart_widgets() if isinstance(w, DepictionWidget)]
        logger.warning(
            "OPENCHEM_DRIVE:   rendered depiction widgets=%d drawing=%s",
            len(drawn),
            [w.is_drawing() for w in drawn],
        )

    def _do_crystal_report(self, step: dict[str, Any]) -> None:
        """Open a CIF's crystal report, for a screenshot of its chart.

        `{"do": "crystal_report", "path": "tests/fixtures/cif/1504676.cif"}`,
        then `{"do": "shot", "path": "...", "widget": "dialog"}`.

        **IT GOES THROUGH `MainWindow.crystal_report_dialog`**, which
        already returns the dialog UNSHOWN precisely so a run can drive
        and photograph it. Building a `FactView` here instead would prove
        the widget renders and say nothing about whether the window a
        user opens carries the chart -- and "the report declares no
        chart" survived seven guards on the builder before a test asked
        the report itself.

        **IT LOGS WHAT THE REPORT DECLARED**, because three states of
        this feature photograph identically once the chart section is
        scrolled past: no chart declared, a chart declared and refused by
        the validator, and a chart drawn. `charts=0` and a log line
        naming the caption are the halves no crop can carry.
        """
        from openchem.chem.cif import read_cif
        from openchem.chem.crystal_report import build_crystal_report
        from openchem.domain.report import valid_chart_annotation

        self._dialog = None
        path = Path(str(step["path"]))
        if not path.is_absolute():
            path = Path.cwd() / path
        if not path.is_file():
            logger.error("OPENCHEM_DRIVE: no CIF at %s", path)
            return
        report = build_crystal_report(read_cif(path.read_text(encoding="utf-8")))
        charts = tuple(getattr(report, "charts", ()) or ())
        logger.warning(
            "OPENCHEM_DRIVE: crystal_report tag=%s file=%s facts=%d charts=%d",
            step.get("tag", ""),
            path.name,
            len(report.facts),
            len(charts),
        )
        # **THE CHARGE ROWS BY NAME, BECAUSE THEY ARE THE ONE SECTION THAT
        # CAN BE ABSENT FOR FOUR DIFFERENT REASONS** -- computed, refused
        # for disorder, refused for an element, or skipped over the report's
        # atom budget -- and a screenshot of a scrolled report shows the
        # same nothing for the last three. `value=None` separates a refusal
        # from a result; the display string says which refusal.
        for fact in report.facts:
            if "EQeq" in fact.label or fact.label in ("  Charge balance",):
                logger.warning(
                    "OPENCHEM_DRIVE:   charges label=%r value=%r %s",
                    fact.label, fact.value, fact.display_value,
                )
        for chart in charts:
            logger.warning(
                "OPENCHEM_DRIVE:   chart valid=%s sticks=%d x=%r desc=%s title=%r",
                valid_chart_annotation(chart),
                len(chart.sticks),
                f"{chart.x_label} {chart.x_units}".strip(),
                chart.x_descending,
                chart.title,
            )
            logger.warning("OPENCHEM_DRIVE:   caption %s", chart.caption)
        dialog = self._window.crystal_report_dialog(report, path.name)
        dialog.show()
        self._dialog = dialog

        # **A SECTION THE READER WOULD HAVE TO CLICK, OPENED SO A SHOT CAN
        # SEE IT.** The crystal report opens with Identity expanded and
        # Structure -- 35 facts, the charges among them -- collapsed, which
        # is exactly the state `FactView`'s own comment records four facts
        # hiding behind. Driven through `set_expanded` on the real section
        # the real dialog built, so what is photographed is the widget a
        # click would have opened.
        wanted = step.get("expand")
        text = step.get("filter")
        if wanted or text:
            from openchem.ui.widgets.fact_view import FactView

            view = dialog.findChild(FactView)
            # THE FILTER BOX ITSELF, not `_render` behind it: typing is what a
            # reader does to reach one row of a 59-fact report, and the
            # rendering that follows is the thing a shot is being taken of.
            if text:
                view.search_box().setText(str(text))
                logger.warning("OPENCHEM_DRIVE:   filtered %r", text)
            sections = getattr(view, "_sections", {})
            section = sections.get(str(wanted)) if wanted else None
            if wanted and section is None:
                logger.error("OPENCHEM_DRIVE: no report section %r; have %s",
                             wanted, sorted(sections))
            elif section is not None:
                section.set_expanded(True)
                logger.warning("OPENCHEM_DRIVE:   expanded %r -> %s",
                               wanted, section.is_expanded())

    def _do_dialog(self, step: dict[str, Any]) -> None:
        """Open any dialog by name, for a screenshot.

        `{"do": "dialog", "name": "PeriodicTableDialog"}`, then
        `{"do": "shot", "path": "...", "widget": "dialog"}`.

        THE CONSTRUCTION IS NOT HERE. `ui/dialogs/inventory.py` knows how
        each dialog is built, and the help-contract guard walks the same
        fixtures -- so the harness and the guard cannot grow two ideas of
        what the dialogs are, which is the drift `tooltip_inventory`
        exists to prevent one layer up.

        **`show()`, never `exec()`**, for the reason `_do_lewis` gives: a
        modal spins its own event loop inside this handler and an
        unattended run stalls on a window with nobody to close it.

        A dialog the context cannot supply is LOGGED with what it needs
        rather than passed over, because "I could not build it" and "it
        has nothing to show" are different answers.
        """
        from openchem.ui.dialogs.inventory import (
            DialogContext,
            DialogUnavailable,
            dialog_names,
            iter_dialog_fixtures,
        )

        window = self._window
        wanted = str(step.get("name", ""))
        # CLEARED FIRST, and this is not tidiness. A `shot` step targets
        # `self._dialog`, so a step that fails while the previous dialog is
        # still held photographs THAT one and the run looks healthy -- the
        # same silent no-op the `panel` step's wrong-id trap produces, and
        # the reason this file says to read the shot rather than the log.
        # And CLOSED, not only dropped: a script opening one dialog per page
        # left every earlier one open on screen, each a window of its own.
        if getattr(self, "_dialog", None) is not None:
            self._dialog.close()
        self._dialog = None
        fixture = next((f for f in iter_dialog_fixtures() if f.name == wanted), None)
        if fixture is None:
            logger.error(
                "OPENCHEM_DRIVE: no dialog %r (have %s)",
                wanted,
                dialog_names(),
            )
            return

        molecule = window._current_molecule()
        context = DialogContext(
            services=window._services,
            settings=window._settings,
            molecule=molecule,
            project=window._session.project,
            conformer_molblock=(
                molecule.conformers[0].molblock
                if molecule is not None and molecule.conformers
                else None
            ),
        )
        try:
            if step.get("real") and wanted == "SettingsDialog":
                # THE WINDOW'S OWN COMMANDS, not the inventory's one stand-in, so a shot of the Keyboard page
                # shows the real groups. It reads and writes nothing until a control is pressed.
                from openchem.ui.dialogs.settings_dialog import SettingsDialog

                dialog = SettingsDialog(
                    window._settings,
                    shortcut_registry=window._shortcuts,
                    result_store_service=window._services.result_store_service,
                )
            elif step.get("real") and wanted == "CommandPalette":
                # THE WINDOW'S OWN COMMANDS (the inventory's stand-in has none), so a shot shows the real rows and the
                # menu path each one carries; `"query"` is typed into its search box below.
                from openchem.ui.dialogs.command_palette import CommandPalette

                dialog = CommandPalette(window._collect_commands(), window)
            else:
                dialog = fixture.build(context)
        except DialogUnavailable as exc:
            logger.error(
                "OPENCHEM_DRIVE: %s needs %s -- %s", wanted, fixture.needs or "?", exc
            )
            return

        dialog.setParent(window)
        dialog.setWindowFlag(Qt.WindowType.Dialog, True)
        if "width" in step:
            dialog.resize(int(step["width"]), int(step.get("height", dialog.height())))
        dialog.show()
        self._dialog = dialog
        # `"section": "results"` -- the Settings window's pages are a list,
        # not tabs, so `tab` below cannot reach them. By id, through the
        # window's own `show_section`, which RAISES on an unknown one; the
        # refusal is logged, never photographed as page 0.
        wanted_section = str(step.get("section", ""))
        if wanted_section:
            show_section = getattr(dialog, "show_section", None)
            if show_section is None:
                logger.error("OPENCHEM_DRIVE: %s has no sections", wanted)
            else:
                try:
                    show_section(wanted_section)
                except ValueError as exc:
                    logger.error("OPENCHEM_DRIVE: %s", exc)
        # `"tab": "Isotopes"` -- half these dialogs are tabbed, and a shot
        # of the default page cannot show what is on the other three. The
        # tab is named rather than indexed, and a name that matches
        # nothing is LOGGED: an unrecognised index would silently
        # photograph page 0, which is the wrong-panel-id trap again.
        wanted_tab = str(step.get("tab", ""))
        if wanted_tab:
            from PySide6.QtWidgets import QTabWidget

            tabs = dialog.findChild(QTabWidget)
            titles = [tabs.tabText(i) for i in range(tabs.count())] if tabs else []
            if wanted_tab in titles:
                tabs.setCurrentIndex(titles.index(wanted_tab))
            else:
                logger.error(
                    "OPENCHEM_DRIVE: %s has no tab %r (have %s)",
                    wanted, wanted_tab, titles,
                )
        # `"query": "derived"` is typed into the command palette's own search box (the real filter).
        query = str(step.get("query", ""))
        if query:
            if wanted != "CommandPalette":
                logger.error("OPENCHEM_DRIVE: %s has no query box", wanted)
            else:
                dialog._search.setText(query)
        # `"search": "SD-POE"` types into the Help window's own search box, the real filter
        # (so what is shown is what a person typing it gets), and `"topic": "calc-dipole-moment"`
        # then opens that topic. Both are HelpDialog's; any other dialog LOGS that it has no
        # such control rather than photographing its default page.
        for key, label in (("search", "a search box"), ("topic", "topics")):
            value = str(step.get(key, ""))
            if not value:
                continue
            if wanted != "HelpDialog":
                logger.error("OPENCHEM_DRIVE: %s has no %s", wanted, label)
            elif key == "search":
                dialog._filter.setText(value)
            else:
                try:
                    dialog.show_topic(value)
                except Exception as exc:  # noqa: BLE001 - HelpUnavailable for an unknown key
                    logger.error("OPENCHEM_DRIVE: help topic %r: %s", value, exc)
        logger.warning(
            "OPENCHEM_DRIVE: dialog %s open at %dx%d, tab %r, section %r",
            wanted,
            dialog.width(),
            dialog.height(),
            wanted_tab or "(default)",
            dialog.current_section() if hasattr(dialog, "current_section") else "(none)",
        )

    def _do_rail(self, step: dict[str, Any]) -> None:
        """Fold or unfold the panel rail's name list.

        `{"do": "rail", "collapsed": true}`

        The rail costs 270 px expanded and 34 collapsed, so the two are
        different geometry regimes rather than a cosmetic preference --
        and `geometry` cannot report the collapsed one without a way to
        reach it. Driven through `PanelRail.set_list_visible`, which is
        the same call the second-click gesture makes, so a script
        measures the state a user can actually get to.
        """
        rail = self._window._panel_rail
        rail.set_list_visible(not bool(step.get("collapsed", True)))
        logger.warning(
            "OPENCHEM_DRIVE: rail list visible=%s", rail.is_list_visible()
        )

    def _do_scroll(self, step: dict[str, Any]) -> None:
        """Scroll the Properties panel, so content below the fold can be
        photographed.

        `{"do": "scroll", "to": "bottom"}` or `{"do": "scroll", "y": 900}`

        **A PANEL THAT SCROLLS HAS CONTENT NO SHOT COULD REACH.** Measured
        with a Lewis result on screen: viewport 396x580 against content
        396x2361, so five sixths of the panel is unphotographable from the
        top -- and this file's whole discipline is that a green suite plus
        a screenshot is what catches a rendering defect. `dump` reports
        that the content FITS; only a picture says what it looks like.

        Logs where it landed, because a request past the end is clamped
        and a silent clamp would make "I scrolled to the bottom" a claim
        about a position nobody checked.
        """
        from PySide6.QtWidgets import QScrollArea

        scroll = self._window._property_panel.findChild(QScrollArea)
        if scroll is None:
            logger.error("OPENCHEM_DRIVE: the Properties panel has no scroll area")
            return
        bar = scroll.verticalScrollBar()
        where = step.get("to")
        if where == "bottom":
            bar.setValue(bar.maximum())
        elif where == "top":
            bar.setValue(bar.minimum())
        else:
            bar.setValue(int(step.get("y", 0)))
        logger.warning(
            "OPENCHEM_DRIVE: scrolled to %d of %d", bar.value(), bar.maximum()
        )

    def _do_qc_tab(self, step: dict[str, Any]) -> None:
        """Switch the Quantum Chemistry panel's OWN tab strip by label
        ("Surfaces", "1D Signals", "HSQC", "ORCA Log", ...) -- `_do_tab`
        is the centre tabs, a different `QTabWidget` entirely."""
        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_tab -- no Quantum Chemistry panel on this window")
            return
        tabs = panel._correlation_tabs
        wanted = str(step["name"])
        for index in range(tabs.count()):
            # `startswith`, not equality: an active run's status glyph
            # (" ✓"/" –"/" ✗") is appended to the base title.
            if tabs.tabText(index).startswith(wanted):
                tabs.setCurrentIndex(index)
                return
        logger.error(
            "OPENCHEM_DRIVE: qc_tab -- no tab %r (have %s)",
            wanted,
            [tabs.tabText(i) for i in range(tabs.count())],
        )

    def _do_qc_coupling_report(self, step: dict[str, Any]) -> None:
        """What the ACTIVE run's spectrum actually carries for coupling,
        read directly off the data rather than inferred from pixels --
        built for the isopropanol diagnosis (NMR/IR viewer quality pass,
        Phase B "Step Zero"): is `coupling_hz` genuinely empty (a parser/
        data gap) or non-empty but unrendered (a paint-path bug)?

        `{"do": "qc_coupling_report", "tag": "isopropanol"}`
        """
        from openchem.chem.nmr_signals import align_mol_to_spectrum, build_nmr_signals

        panel = getattr(self._window, "_quantum_chemistry_panel", None)
        if panel is None:
            logger.error("OPENCHEM_DRIVE: qc_coupling_report -- no Quantum Chemistry panel")
            return
        # `_active_run` is the HISTORY-selected run, not a live in-session
        # one -- `_refresh_active_run`'s own docstring: "the panel's only
        # route to 'what was already calculated here' OUTSIDE a live job".
        # A job that just finished THIS session never gets assigned to it
        # automatically, so this forces exactly the lookup a molecule
        # reselect or a project reload would do, which is also real
        # coverage: the same run surfacing through ordinary history
        # mechanics, not just the live in-session display path.
        panel._refresh_active_run()
        run = panel._active_run
        if run is None:
            logger.error("OPENCHEM_DRIVE: qc_coupling_report -- no active run even after refresh")
            return
        tag = step.get("tag", "")
        logger.warning(
            "OPENCHEM_DRIVE: qc_coupling_report[%s] run calc_type=%r method_basis=%r status=%s",
            tag, run.calc_type, run.method_basis, run.status,
        )
        spectrum = run.results.get("spectrum")
        if spectrum is None:
            logger.error("OPENCHEM_DRIVE: qc_coupling_report[%s] -- no spectrum on the active run", tag)
            return
        couplings = getattr(spectrum, "couplings", None)
        coupling_error = getattr(spectrum, "coupling_error", None)
        logger.warning(
            "OPENCHEM_DRIVE: qc_coupling_report[%s] spectrum_type=%r couplings=%s (%d pair(s)) coupling_error=%r",
            tag,
            spectrum.spectrum_type,
            "None" if couplings is None else "{...}",
            len(couplings or {}),
            coupling_error,
        )
        if couplings:
            for (atom_a, atom_b), hz in sorted(couplings.items()):
                logger.warning("OPENCHEM_DRIVE: qc_coupling_report[%s]   J(%d,%d) = %.2f Hz", tag, atom_a, atom_b, hz)
        if panel._display_mol is None:
            logger.error("OPENCHEM_DRIVE: qc_coupling_report[%s] -- no display_mol to build signals from", tag)
            return
        mol = align_mol_to_spectrum(panel._display_mol, spectrum)
        for element in sorted({spectrum.elements.get(i, "") for i in spectrum.values} - {""}):
            for signal in build_nmr_signals(mol, spectrum, element):
                logger.warning(
                    "OPENCHEM_DRIVE: qc_coupling_report[%s]   %s shift=%.3f atoms=%s integration=%d "
                    "multiplicity=%r coupling_hz=%s",
                    tag, element, signal.shift, signal.atom_indices, signal.integration,
                    signal.multiplicity, signal.coupling_hz,
                )

    def _do_wheel_trace(self, step: dict[str, Any]) -> None:
        """`{"do": "wheel_trace", "on": true}` -- install or remove
        `_WheelTracer` on the whole application. See its own docstring for
        why an app-wide filter rather than one per widget."""
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance()
        tracer = getattr(self._window, "_wheel_tracer", None)
        if step.get("on", True):
            if tracer is None:
                tracer = _WheelTracer()
                self._window._wheel_tracer = tracer
                app.installEventFilter(tracer)
                logger.warning("OPENCHEM_DRIVE: wheel-trace ON")
        elif tracer is not None:
            app.removeEventFilter(tracer)
            self._window._wheel_tracer = None
            logger.warning("OPENCHEM_DRIVE: wheel-trace OFF")

    def _do_wheel(self, step: dict[str, Any]) -> None:
        """Send a REAL `QWheelEvent` at the centre of a widget, the way a
        mouse at that screen position would -- not by calling a handler
        directly, which would prove nothing about which widget Qt actually
        routes the event to.

        `{"do": "wheel", "panel": "Quantum_Chemistry",
         "child": "EspCompareWidget>QWebEngineView", "delta_y": -120}`

        `panel` names a dock (as `_dock` resolves it); `child` narrows to
        a descendant of that dock by CLASS NAME, resolved left to right
        when `>`-separated (each step is the first match inside the one
        before it) -- needed here because a dock holds more than one
        `QWebEngineView` and the FIRST one in document order is not
        necessarily the one at any particular point on screen. Omit
        `child` to target the dock's own centre.
        """
        from PySide6.QtCore import QPoint, QPointF
        from PySide6.QtGui import QWheelEvent
        from PySide6.QtWidgets import QApplication

        panel_name = step.get("panel")
        root = self._dock(str(panel_name)) if panel_name else self._window
        if root is None:
            return
        target = root
        child_path = step.get("child")
        if child_path:
            for segment in str(child_path).split(">"):
                # "QComboBox:1" -> the SECOND match (0-indexed), for a panel
                # with more than one of the same widget class -- plain
                # "QComboBox" is index 0, the first in document order.
                child_class, _, index_text = segment.partition(":")
                index = int(index_text) if index_text else 0
                matches = [w for w in target.findChildren(QWidget) if type(w).__name__ == child_class]
                target = matches[index] if index < len(matches) else None
                if target is None:
                    logger.error(
                        "OPENCHEM_DRIVE: wheel -- no %s (index %d, %d found) under %s",
                        child_class, index, len(matches), panel_name,
                    )
                    return
        # A form-heavy panel (Quantum Chemistry, Docking) is wrapped in a
        # `QScrollArea` by `MainWindow._wrap_scrollable`, and a widget
        # scrolled outside that viewport is not actually on screen even
        # though Qt still reports a geometry for it.
        from PySide6.QtWidgets import QScrollArea

        ancestor = target.parentWidget()
        while ancestor is not None:
            if isinstance(ancestor, QScrollArea):
                ancestor.ensureWidgetVisible(target)
                break
            ancestor = ancestor.parentWidget()

        # `QApplication.widgetAt` does REAL desktop hit-testing, which
        # needs this window to be the physically topmost thing on screen
        # at that point -- exactly what this whole driver exists to NOT
        # require (`OPENCHEM_DRIVE`'s own module docstring: "the window
        # can sit behind whatever the user is working in"). Measured: it
        # returned nothing at three different points on a window that
        # `shot` photographed perfectly well moments earlier, on a machine
        # where a browser panel was covering that part of the screen.
        # `QWidget.childAt` walks the WIDGET TREE instead, recursively, and
        # needs no compositor -- the same tree a real event would be
        # delivered through, just asked directly rather than inferred from
        # pixels.
        if step.get("focus"):
            target.setFocus()
        window_point = target.mapTo(self._window, target.rect().center())
        receiver = self._window.childAt(window_point) or self._window
        receiver_local = receiver.mapFrom(self._window, window_point)
        global_point = self._window.mapToGlobal(window_point)
        delta_y = int(step.get("delta_y", -120))
        event = QWheelEvent(
            QPointF(receiver_local),
            QPointF(global_point),
            QPoint(0, 0),
            QPoint(0, delta_y),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )
        def _control_value():
            from PySide6.QtWidgets import QAbstractSpinBox, QComboBox

            if isinstance(target, QComboBox):
                return ("currentIndex", target.currentIndex())
            if isinstance(target, QAbstractSpinBox):
                return ("value", target.value())
            return (None, None)

        scroll_bar_before = ancestor.verticalScrollBar().value() if ancestor is not None else None
        control_label, control_before = _control_value()
        accepted = QApplication.sendEvent(receiver, event)
        scroll_bar_after = ancestor.verticalScrollBar().value() if ancestor is not None else None
        _, control_after = _control_value()
        logger.warning(
            "OPENCHEM_DRIVE: wheel sent to %s (targeted %s, is_target=%s, hasFocus=%s) "
            "at window-point %s -- sendEvent=%s isAccepted=%s scrollBar %s->%s %s %s->%s",
            type(receiver).__name__,
            type(target).__name__,
            receiver is target,
            target.hasFocus(),
            (window_point.x(), window_point.y()),
            accepted,
            event.isAccepted(),
            scroll_bar_before,
            scroll_bar_after,
            control_label,
            control_before,
            control_after,
        )

    def _do_resize(self, step: dict[str, Any]) -> None:
        """Resize or maximize the window, so a script can walk the path
        the bug was reported on rather than only its endpoints."""
        window = self._window
        if step.get("maximized") is True:
            window.showMaximized()
        elif step.get("maximized") is False:
            window.showNormal()
        if "width" in step:
            window.resize(int(step["width"]), int(step.get("height", window.height())))

    def _do_tab(self, step: dict[str, Any]) -> None:
        """Switch the CENTRE tab by its label ("3D Viewer", "2D Editor")."""
        tabs = self._window._center_tabs
        wanted = str(step["name"])
        for index in range(tabs.count()):
            if tabs.tabText(index) == wanted:
                tabs.setCurrentIndex(index)
                return
        logger.error(
            "OPENCHEM_DRIVE: no centre tab %r (have %s)",
            wanted,
            [tabs.tabText(i) for i in range(tabs.count())],
        )

    def _do_atom_numbers(self, step: dict[str, Any]) -> None:
        """`{"do": "atom_numbers", "mode": "locants"}` -- the View menu's
        Atom Numbers mode, then what the PAGE drew.

        The mode is set through `MoleculeEditorWidget.set_atom_number_mode`,
        which is what the menu action calls, and the report comes from the
        page rather than from Python: the failure this guards against is a
        number drawn on the atom one position over, which no screenshot
        shows and which Python's own view of the labels cannot see. The two
        id spaces agree on a freshly loaded structure and diverge after an
        edit, so the interesting run is the one with an `erase` in it.
        """
        window = self._window
        editor = window._editor
        mode = str(step.get("mode", "off"))
        editor.set_atom_number_mode(mode)
        tag = step.get("tag", mode)
        backend = editor._backend
        report = getattr(backend, "atom_number_report", None)
        if report is None:
            logger.error("OPENCHEM_DRIVE: this backend cannot report atom numbers")
            return
        report(
            lambda state: logger.warning(
                "OPENCHEM_DRIVE: atom_numbers[%s] mode=%s page=%s", tag, mode, state
            )
        )

    def _do_process_report(self, step: dict[str, Any]) -> None:
        """`{"do": "process_report", "modules": ["openchem.chem.engine"]}` --
        which process this is, and which source tree each named module came from.

        **A MIXED-MODULE PROCESS LOOKS EXACTLY LIKE A CODE BUG.** Measured
        2026-09-17: an app left running across a merge raised
        `render_2d_svg() got an unexpected keyword argument 'emphasised_atom'`,
        because `engine.py` was imported before the merge and the inspector
        dialog after it. The traceback named a real call and a real
        signature; only the module paths and the commit say whether the
        process and the checkout agree. Modules not yet imported are imported
        here, which is what the dialog's own lazy import would do.
        """
        import importlib
        import subprocess
        import sys

        head = ""
        try:
            head = subprocess.run(
                ["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            ).stdout.strip()
        except Exception:  # noqa: BLE001 - a report must not stop the run
            pass
        logger.warning(
            "OPENCHEM_DRIVE: process_report pid=%d cwd=%s head=%s python=%s",
            os.getpid(), os.getcwd(), head or "?", sys.executable,
        )
        for name in step.get("modules") or []:
            try:
                module = importlib.import_module(str(name))
                logger.warning("OPENCHEM_DRIVE: process_report module %s -> %s", name, module.__file__)
            except Exception as exc:  # noqa: BLE001
                logger.error("OPENCHEM_DRIVE: process_report module %s failed: %s", name, exc)

    # -- the verdict ---------------------------------------------------------

    def _record_assertion(self, step: str, tag: str, ok: bool, detail: str) -> bool:
        self._assertions.append({"step": step, "tag": tag, "ok": ok, "detail": detail})
        return ok

    def _do_help_report(self, step: dict[str, Any]) -> None:
        """`{"do": "help_report", "expect": {...}}` -- see `app/drive_release.py`.

        Read from the RUNNING modules. A release that fell back to loose files
        or lost its bundle fails here and nowhere else.
        """
        from openchem.app import drive_release

        expect = dict(step.get("expect") or {})
        query = str((expect.get("search") or {}).get("query", ""))
        state = drive_release.help_state(query)
        failures = drive_release.evaluate_help(expect, state)
        tag = str(step.get("tag", ""))
        self._record_assertion("help_report", tag, not failures, "; ".join(failures) or f"help ok: {state}")
        if failures:
            logger.error("OPENCHEM_DRIVE: help_report FAILED[%s]: %s", tag, "; ".join(failures))
        else:
            logger.warning("OPENCHEM_DRIVE: help_report ok[%s] %s", tag, state)

    def _do_install_report(self, step: dict[str, Any]) -> None:
        """`{"do": "install_report", "expect": {"status": "verified"}, "wait_ms": 15000}`.

        The check runs on a worker thread after the window shows, so a script
        that asked at once would read `checking`. This HOLDS the chain and
        polls until it answers or `wait_ms` runs out; a check that never
        answers is a failed assertion, never a silent move on.
        """
        import time

        self._install_wait = {"step": step, "deadline": time.monotonic() + int(step.get("wait_ms", 15000)) / 1000.0}
        self._hold_chain = True
        self._poll_install_report()

    def _poll_install_report(self) -> None:
        import time

        from openchem.app import drive_release

        wait = self._install_wait
        step = wait["step"]
        state = drive_release.install_state()
        if drive_release.install_pending(state) and time.monotonic() < wait["deadline"]:
            QTimer.singleShot(250, self._window, self._poll_install_report)
            return
        failures = drive_release.evaluate_install(dict(step.get("expect") or {}), state)
        tag = str(step.get("tag", ""))
        self._record_assertion("install_report", tag, not failures, "; ".join(failures) or f"install ok: {state}")
        if failures:
            logger.error("OPENCHEM_DRIVE: install_report FAILED[%s]: %s", tag, "; ".join(failures))
        else:
            logger.warning("OPENCHEM_DRIVE: install_report ok[%s] %s", tag, state)
        QTimer.singleShot(int(step.get("after_ms", _DEFAULT_AFTER_MS)), self._window, self._run_next)

    def _do_log_report(self, step: dict[str, Any]) -> None:
        """`{"do": "log_report", "tag": "after-draw"}` -- what the APPLICATION
        has logged so far, de-duplicated by where it happened.

        Read-only: it asserts nothing. `expect_clean` is the assertion.
        """
        logger.warning("OPENCHEM_DRIVE: log_report[%s]", step.get("tag", ""))
        for line in self._ledger.summary_lines(self._allow):
            logger.warning("OPENCHEM_DRIVE: ledger %s", line)

    def _do_expect_clean(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_clean", "allow": ["substring", ...], "warnings": false}`
        -- FAILS the run if the application has logged an ERROR that nothing in
        `allow` excuses (with `"warnings": true`, a WARNING too).

        **NEVER A PASS ON ITS OWN.** A ledger is empty when logging is off,
        when the failing code never ran, and when the script never drew the
        molecule that breaks it. Pair it with `expect_results`, which asserts
        what the panels HOLD; together they say "it ran, it produced this, and
        it said nothing was wrong".

        `allow` accumulates across the run: an excuse given here also covers
        the final verdict, so a known error is named once.
        """
        self._allow.extend(str(a) for a in step.get("allow") or [])
        unexpected = self._ledger.unexpected(self._allow, include_warnings=bool(step.get("warnings")))
        tag = str(step.get("tag", ""))
        if not self._record_assertion(
            "expect_clean", tag, not unexpected,
            "; ".join(f"x{e.count} {e.text()}" for e in unexpected) or "no unexpected application errors",
        ):
            logger.error(
                "OPENCHEM_DRIVE: EXPECT clean FAILED[%s] -- %d unexpected: %s",
                tag, len(unexpected), "; ".join(f"x{e.count} {e.text()}" for e in unexpected)[:600],
            )
        else:
            logger.warning("OPENCHEM_DRIVE: EXPECT clean ok[%s]", tag)

    def _do_descriptors_report(self, step: dict[str, Any]) -> None:
        """`{"do": "descriptors_report", "tag": "after-conformer", "values": {"sa_score": 1.58},
        "equals_drawing": true, "alerts_equal_drawing": true}` -- the always-on descriptors the
        READER holds for the selected molecule, against the same descriptors computed on the DRAWING.

        **THE READER'S AGGREGATE, NOT THE SERVICE'S EVENTS.** What is asserted is what
        `PropertyPanel._reader_entries` hands every reader, because a descriptor that is right when
        computed and replaced on its way to the screen is the defect this exists for: the geometry
        request published a correct number for the explicit-hydrogen conformer, and the reader showed
        it in place of the drawing's.

        `values`           id -> the number (bool / string) the reader must hold, within 5e-3.
        `equals_drawing`   every descriptor the provider does NOT declare geometric must equal the one
                           computed on the drawing here; the geometric ones are reported and not compared.
        `alerts_equal_drawing`  the same for the alert catalogs (the facts each one reads).
        `geometric_values` id -> the number a geometric descriptor must hold (None: it must HAVE a value).

        Every disagreement is logged with both numbers, so a failure names what moved.
        """
        from openchem.chem.descriptor_providers import RDKitDescriptorProvider
        from openchem.chem.report_adapter import report_from_alert
        from openchem.domain.common import CacheState

        window = self._window
        panel = window._property_panel
        tag = str(step.get("tag", ""))
        molecule = window._current_molecule()
        if molecule is None or not molecule.molblock:
            logger.error("OPENCHEM_DRIVE: descriptors_report[%s] -- no molecule with a drawing is selected", tag)
            self._record_assertion("descriptors_report", tag, False, "no molecule with a drawing is selected")
            return
        provider = RDKitDescriptorProvider()
        entries, _version = panel._reader_entries()
        aggregate = next((e for e in entries if getattr(e, "report_id", "") == "molecular_properties"), None)
        held = {d.descriptor_id: d for d in aggregate.descriptors} if aggregate is not None else {}
        problems: list[str] = []
        if aggregate is None:
            problems.append("the reader holds no Molecular Properties entry")

        def same(left, right) -> bool:
            if isinstance(left, bool) or isinstance(right, bool) or left is None or right is None:
                return left == right
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                return abs(left - right) <= 5e-3
            return left == right

        geometric = set(provider.geometric_descriptor_ids())
        drawn = {
            v.descriptor_id: v
            for v in provider.compute(window._services.chemistry_engine.mol_from_model(molecule), molecule.uuid)
        }
        for descriptor_id, expected in (step.get("values") or {}).items():
            now = held.get(descriptor_id)
            if now is None or not same(now.value, expected):
                problems.append(f"{descriptor_id}: the reader holds {getattr(now, 'value', None)!r}, wanted {expected!r}")
        for descriptor_id, expected in (step.get("geometric_values") or {}).items():
            now = held.get(descriptor_id)
            value = getattr(now, "value", None)
            if expected is None and (now is None or now.cache_state is not CacheState.COMPLETED or value is None):
                problems.append(f"{descriptor_id}: the reader holds no computed value ({getattr(now, 'cache_state', None)})")
            elif expected is not None and not same(value, expected):
                problems.append(f"{descriptor_id}: the reader holds {value!r}, wanted {expected!r}")
        moved = []
        for descriptor_id, then in drawn.items():
            now = held.get(descriptor_id)
            if descriptor_id in geometric or now is None:
                continue
            if now.cache_state is not then.cache_state or not same(now.value, then.value):
                moved.append(descriptor_id)
                logger.warning(
                    "OPENCHEM_DRIVE: descriptors_report[%s] %s reader=%r (%s) drawing=%r (%s)",
                    tag, descriptor_id, now.value, now.cache_state.value, then.value, then.cache_state.value,
                )
        if step.get("equals_drawing") and moved:
            problems.append(f"{len(moved)} structure-level descriptors differ from the drawing's: {moved}")
        if step.get("alerts_equal_drawing"):
            engine = window._services.chemistry_engine
            for alert in provider.compute_alerts(engine.mol_from_model(molecule), molecule.uuid):
                report = panel._reports.get(alert.alert_id)
                want = [(f.label, f.display_value) for f in report_from_alert(alert).facts]
                have = [(f.label, f.display_value) for f in (report.facts if report is not None else ())]
                if report is None or sorted(have) != sorted(want):
                    problems.append(f"alert {alert.alert_id}: the reader holds {have[:4]}, the drawing gives {want[:4]}")
        logger.warning(
            "OPENCHEM_DRIVE: descriptors_report[%s] %d held, %d structure-level compared, %d moved, geometric %s",
            tag, len(held), len([i for i in drawn if i not in geometric]), len(moved),
            {i: (held[i].value if i in held else None) for i in sorted(geometric)},
        )
        if self._record_assertion("descriptors_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT descriptors ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT descriptors FAILED[%s] -- %s", tag, "; ".join(problems)[:900])

    def _do_expect_results(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_results", "expect": {"<calculator or alert id>": ...}}`
        -- what Properties HOLDS for the selected molecule, asserted.

        Each entry is a status name, a list of acceptable ones, or an object:

            "status"        one name or a list, from `RESULT_STATUSES`
            "not_status"    names that must NOT be the status
            "refusal"       the refusal code ("" asserts a computed result)
            "missing_inputs" the calculator's own parameter names a NEEDS_INPUT
                            result must name, in any order and no others --
                            what the chip's click target is built from
            "partial"       true/false: whether the result recorded that it
                            SKIPPED something (`domain.completeness`); an
                            entry with no record at all is not partial
            "facts_contain" substrings that must each appear in some `label=value`
            "facts_absent"  substrings that must appear in none

        **THIS IS THE HALF THAT KEEPS `expect_clean` HONEST.** A molecule whose
        alerts silently never arrived logs an ERROR, but one whose alerts
        arrive EMPTY logs nothing, and the panel is what shows the difference.
        A calculator still running is named as such and is not called a failure:
        give the step before it more `after_ms`.
        """
        panel = self._window._property_panel
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        for calculator_id, wanted in (step.get("expect") or {}).items():
            spec = {"status": wanted} if isinstance(wanted, (str, list)) else dict(wanted)
            status = panel._status_for(calculator_id)
            result = panel._result_for(calculator_id)
            provenance = getattr(result, "provenance", None)
            parameters = dict(getattr(provenance, "parameters", {}) or {})
            facts = [
                f"{getattr(f, 'label', '')}={getattr(f, 'display_value', '')}"
                for f in (getattr(result, "facts", ()) or ())
            ]
            allowed = spec.get("status")
            allowed = [allowed] if isinstance(allowed, str) else list(allowed or [])
            if allowed and status not in allowed:
                hint = " (still running: give the step before this more after_ms)" if status == "running" else ""
                problems.append(f"{calculator_id}: status {status!r}, wanted {allowed}{hint}")
            if status in (spec.get("not_status") or []):
                problems.append(f"{calculator_id}: status is {status!r}, which was ruled out")
            if "refusal" in spec and parameters.get("refusal", "") != spec["refusal"]:
                problems.append(
                    f"{calculator_id}: refusal {parameters.get('refusal', '')!r}, wanted {spec['refusal']!r}"
                )
            if "partial" in spec:
                from openchem.domain.completeness import is_partial

                if is_partial(result) != bool(spec["partial"]):
                    problems.append(
                        f"{calculator_id}: partial is {is_partial(result)}, wanted {bool(spec['partial'])}"
                    )
            if "missing_inputs" in spec:
                from openchem.domain.refusal_kinds import missing_inputs_of

                named = sorted(item.parameter for item in missing_inputs_of(result))
                if named != sorted(spec["missing_inputs"]):
                    problems.append(
                        f"{calculator_id}: names missing inputs {named}, wanted {sorted(spec['missing_inputs'])}"
                    )
            for needle in spec.get("facts_contain") or []:
                if not any(needle in fact for fact in facts):
                    problems.append(f"{calculator_id}: no fact contains {needle!r} (facts: {facts[:8]})")
            for needle in spec.get("facts_absent") or []:
                if any(needle in fact for fact in facts):
                    problems.append(f"{calculator_id}: a fact contains {needle!r}, which was ruled out")
        if self._record_assertion("expect_results", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT results ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT results FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_project_run(self, step: dict[str, Any]) -> None:
        """`{"do": "project_run", "calculators": ["topology_analysis"], "scope": "all", "descriptors": false}`
        -- tick calculators in Properties, choose a scope, and press the REAL "Run selected".

        THE BUTTON, not the handler behind it, for the reason `jobs_cancel` presses
        its own: the wiring from the button to the scope to the plan to the batch
        service is what this step exists to prove. `scope` is "this", "all" or
        "chosen" (with `chosen`: molecule indexes). Ticks are set from scratch, so
        a run is what the script says rather than what a previous step left ticked.

        `"keep_ticks": true` is the one exception: the ticks and the always-on box stay exactly as they are (a `tick_score_inputs` step's, say) and only the scope is set, so the run is what the
        person's own clicks left.
        """
        from openchem.ui.panels.property_panel import _SCOPE_ALL, _SCOPE_CHOSEN, _SCOPE_THIS

        panel = self._window._property_panel
        keep = bool(step.get("keep_ticks", False))
        if not keep:
            for tick in panel._calculator_ticks.values():
                tick.setChecked(False)
        missing = []
        for calculator_id in [] if keep else step.get("calculators", []):
            tick = panel._calculator_ticks.get(calculator_id)
            if tick is None:
                missing.append(calculator_id)
            else:
                tick.setChecked(True)
        molecules = list(panel._project.molecules) if panel._project else []
        scope = {"this": _SCOPE_THIS, "all": _SCOPE_ALL, "chosen": _SCOPE_CHOSEN}[step.get("scope", "all")]
        chosen = {molecules[i].uuid for i in step.get("chosen", []) if 0 <= i < len(molecules)}
        panel.set_scope(scope, chosen)
        if not keep:
            panel._scope_descriptors.setChecked(bool(step.get("descriptors", False)))
        # A SUBSET of the always-on properties or alert catalogs, by id (the picker's answer;
        # the picker is a modal, which a driven run cannot answer). Choosing ticks the box.
        if "descriptor_ids" in step:
            panel.set_descriptor_choice(step["descriptor_ids"])
        if "alert_ids" in step:
            panel.set_alert_choice(step["alert_ids"])
        if missing:
            logger.error("OPENCHEM_DRIVE: project_run -- no tick box for %s", missing)
        logger.warning(
            "OPENCHEM_DRIVE: project_run scope=%s calculators=%s molecules=%d enabled=%s",
            scope, step.get("calculators", []), len(panel.scope_molecules()),
            panel._run_selected_button.isEnabled(),
        )
        panel._run_selected_button.click()
        logger.warning("OPENCHEM_DRIVE: project_run status=%r", panel._batch_status.text())

    def _do_tick_score_inputs(self, step: dict[str, Any]) -> None:
        """`{"do": "tick_score_inputs", "tag": "x", "expect": {"menu_label": "Tick what my scores read (2)", "calculators": ["oxygen_balance"], "descriptor_choice": null,
        "descriptors_box": true, "status_contains": ["Ticked 1 calculator(s)"], "run_enabled": true}}`
        -- press the Presets menu's REAL "Tick what my scores read" entry in Properties, and read what it left ticked.

        The menu is built apart from showing it (a `QMenu.exec` blocks a driven run) and the ACTION is triggered, which is what a click on the entry reaches. A menu with no such entry is a
        failure, so a window that never gave the panel the score lookup cannot pass. `calculators` is the exact list of ticked calculators (sorted); `descriptor_choice` is the chosen subset
        of always-on properties (sorted) or null for "all"; `descriptors_box` is whether "Include always-on properties" is ticked; `status_contains` are substrings of the line beside
        Run selected. Pair it with `project_run` and `"keep_ticks": true`, which runs with the ticks as this step left them.
        """
        panel = self._window._property_panel
        menu, actions = panel.build_presets_menu()
        action = actions.get("tick_scores")
        problems: list[str] = []
        label = None
        if action is None:
            problems.append("the Presets menu has no 'Tick what my scores read' entry")
        else:
            label = action.text()
            action.trigger()
        menu.deleteLater()
        ticked = sorted(panel._selected_calculator_ids())
        choice = panel.descriptor_choice()
        status = panel._batch_status.text()
        logger.warning(
            "OPENCHEM_DRIVE: tick_score_inputs entry=%r ticked=%s descriptor_choice=%s box=%s run_enabled=%s status=%r",
            label, ticked, None if choice is None else sorted(choice), panel._scope_descriptors.isChecked(), panel._run_selected_button.isEnabled(), status[:200],
        )
        expect = step.get("expect") or {}
        if "menu_label" in expect and label != expect["menu_label"]:
            problems.append(f"the entry reads {label!r}, wanted {expect['menu_label']!r}")
        if "calculators" in expect and ticked != sorted(expect["calculators"]):
            problems.append(f"ticked {ticked}, wanted {sorted(expect['calculators'])}")
        if "descriptor_choice" in expect:
            wanted = None if expect["descriptor_choice"] is None else sorted(expect["descriptor_choice"])
            if (None if choice is None else sorted(choice)) != wanted:
                problems.append(f"the always-on choice is {None if choice is None else sorted(choice)}, wanted {wanted}")
        if "descriptors_box" in expect and panel._scope_descriptors.isChecked() != bool(expect["descriptors_box"]):
            problems.append(f"the always-on box is {panel._scope_descriptors.isChecked()}, wanted {expect['descriptors_box']}")
        if "run_enabled" in expect and panel._run_selected_button.isEnabled() != bool(expect["run_enabled"]):
            problems.append(f"Run selected enabled is {panel._run_selected_button.isEnabled()}, wanted {expect['run_enabled']}")
        problems.extend(f"the status lacks {needle!r} (it reads {status[:200]!r})" for needle in expect.get("status_contains") or [] if needle not in status)
        tag = str(step.get("tag", ""))
        if self._record_assertion("tick_score_inputs", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT tick_score_inputs ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT tick_score_inputs FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_results_details(self, step: dict[str, Any]) -> None:
        """`{"do": "results_details", "molecule": 1, "expect": {"computed": ["polar_surface_area"]}}`
        -- press Details in the Results project table for one molecule, and read what it did.

        It goes through `ResultsWorkspace._on_details_requested`, the slot the table's own
        Details button and double-click reach. The dialog it opens is modal, which a driven run
        cannot answer, so for this step the dialog's `exec` is replaced by `show` (the way
        `lewis` does it) and the molecule it opened for is logged. `expect.computed` names
        calculators that must be held for that molecule once the run has landed: give the step
        an `after_ms` long enough for the one-molecule run, and read the result with
        `expect_project_table` after it (the table must not have been replaced).
        """
        from openchem.ui.dialogs.batch_detail_dialog import BatchDetailDialog

        workspace = self._window._results_workspace
        molecules = list(self._window._session.project.molecules)
        index = int(step.get("molecule", 0))
        if not -len(molecules) <= index < len(molecules):
            logger.error("OPENCHEM_DRIVE: results_details -- no molecule %s", index)
            return
        molecule = molecules[index]
        opened: list[str] = []

        def show_instead(dialog) -> int:
            opened.append(dialog._molecule.display_name)
            self._details_dialog = dialog
            dialog.show()
            return 0

        BatchDetailDialog.exec = show_instead  # type: ignore[method-assign]
        missing_before = workspace._missing_for(molecule.uuid)
        workspace._on_details_requested(molecule.uuid)
        logger.warning(
            "OPENCHEM_DRIVE: results_details %s missing_before=%s status=%r",
            molecule.display_name, missing_before, workspace.table_view._status.text(),
        )
        expect = step.get("expect")
        if expect:
            self._pending_details_expect = (molecule, expect, opened, str(step.get("tag", "")))
            from PySide6.QtCore import QTimer

            QTimer.singleShot(int(expect.get("wait_ms", 6000)), self._window, self._check_details_expectation)

    def _check_details_expectation(self) -> None:
        """The half of `results_details` that has to wait for the one-molecule run to land."""
        molecule, expect, opened, tag = self._pending_details_expect
        workspace = self._window._results_workspace
        store = workspace.table_view._store
        held = set(store.for_molecule(molecule.uuid, workspace._structure_version_of(molecule.uuid))) if store else set()
        problems = []
        for calculator_id in expect.get("computed", []):
            if calculator_id not in held:
                problems.append(f"{calculator_id} not held for {molecule.display_name} (held: {sorted(held)[:8]})")
        if expect.get("dialog", True) and not opened:
            problems.append("the Details dialog never opened")
        if "rows" in expect:
            table = workspace.table_view.table()
            rows = len(table.row_uuids) if table is not None else 0
            if rows != int(expect["rows"]):
                problems.append(f"the project table has {rows} rows, wanted {expect['rows']}")
        if self._record_assertion("results_details", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT results_details ok[%s] opened=%s", tag, opened)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT results_details FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    @staticmethod
    def _project_cell_problems(table, cells: dict[str, dict[str, Any]]) -> list[str]:
        """What is wrong with the named cells of a project table; empty when they hold.

        `cells` is `{row label: {column header (a substring): wanted}}`, where wanted is a number
        (within 5e-3), `"number"` (any finite value that did not fail) or `"failed"`.
        """
        problems: list[str] = []
        for label, columns in cells.items():
            row = next((u for u in table.row_uuids if table.row_labels.get(u) == label), None)
            if row is None:
                problems.append(f"no row labelled {label!r} ({[table.row_labels.get(u) for u in table.row_uuids]})")
                continue
            for header, wanted in columns.items():
                column = next((c for c in table.columns if header in c.header), None)
                cell = table.cell(row, column.column_id) if column is not None else None
                if cell is None:
                    problems.append(f"{label}: no cell under a column containing {header!r}")
                    continue
                value = cell.value
                if wanted == "failed":
                    ok = cell.failed
                elif wanted == "number":
                    ok = not cell.failed and isinstance(value, (int, float)) and value == value
                else:
                    ok = not cell.failed and isinstance(value, (int, float)) and abs(value - float(wanted)) <= 5e-3
                if not ok:
                    problems.append(f"{label} / {column.header}: the table holds {value!r} ({cell.cache_state.value}), wanted {wanted!r}")
        return problems

    def _do_expect_project_table(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_project_table", "rows": 2, "columns_contain": ["Polar"], "showing": true,
        "cells": {"Aspirin": {"Synthetic Accessibility": 1.58, "Principal Moment of Inertia 1": "number"}}}`
        -- what the Results dock's project table HOLDS, asserted.

        Reads the table off the workspace the dock is built from, so a table that
        reached some other widget (the Batch panel's own) cannot satisfy it. `cells`
        reads VALUES (see `_project_cell_problems`): a column that is present with the
        conformer's figure in it is the defect this exists for, and `columns_contain` cannot see it.
        """
        panel = self._window._batch_panel
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        table = panel.table()
        if table is None:
            problems.append("the Project table dock has no table")
        else:
            if "rows" in step and len(table.row_uuids) != int(step["rows"]):
                problems.append(
                    f"{len(table.row_uuids)} rows, wanted {step['rows']} "
                    f"({[table.row_labels.get(u) for u in table.row_uuids]})"
                )
            headers = [column.header for column in table.columns]
            for needle in step.get("columns_contain") or []:
                if not any(needle in header for header in headers):
                    problems.append(f"no column contains {needle!r} (columns: {headers[:10]})")
            grid = panel._results
            if grid.rowCount() != len(table.row_uuids):
                problems.append(f"the grid draws {grid.rowCount()} rows for {len(table.row_uuids)}")
            problems.extend(self._project_cell_problems(table, step.get("cells") or {}))
        dock = self._window._dock_by_panel_id("Batch")
        showing = dock is not None and not dock.isHidden()
        if "showing" in step and showing != bool(step["showing"]):
            problems.append(f"showing the table is {showing}, wanted {bool(step['showing'])}")
        if self._record_assertion("expect_project_table", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT project table ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT project table FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_table_scores(self, step: dict[str, Any]) -> None:
        """What the Results dock's project table shows of the user-defined SCORES, read off the grid a person looks at and off the files its REAL export button writes.

        `{"do": "table_scores", "tag": "x", "export_csv": "C:/tmp/table.csv", "expect": {"columns": ["Polar window (user-defined, unvalidated)"],
        "note": "", "grid": {"Aspirin": {"Polar window": "0.955"}}, "tooltips": {"Aspirin": {"Polar window": ["Inputs: psa = 63.6"]}},
        "column_tooltips": {"Polar window": ["Formula:"]}, "csv_header_contains": ["Polar window"], "csv_cells": {"Aspirin": {"Polar window": 0.955}},
        "csv_text": {"Aspirin": {"inputs given a default": "ob"}}}}`

        `"panel": "batch"` reads the Batch panel's OWN table (its Fill table run) instead of the Results dock's; the two are separate views of separate runs.

        `columns` is the exact list of score headers, in grid order. `note` is the line under the status ("" means it is hidden). `grid` is what a cell SHOWS (the text,
        so a refusal reads `—`); `tooltips` and `column_tooltips` are substrings of what hovering shows. `export_csv` presses the REAL "Export CSV..." button with the file
        dialog answered, and the `csv_*` expectations read the file it wrote: the exact header cells, and the full-precision number of a cell.
        """
        import csv

        from PySide6.QtWidgets import QFileDialog

        which = str(step.get("panel", "results"))
        if which not in ("results", "batch"):
            logger.error("OPENCHEM_DRIVE: table_scores panel %r is not 'results' or 'batch'", which)
            return
        view = self._window._batch_panel._view
        grid = view._results
        table = view.table()
        problems: list[str] = []
        headers = [grid.horizontalHeaderItem(i).text() for i in range(grid.columnCount())]
        score_headers = [column.header for column in (table.columns if table is not None else []) if column.source == "score"]
        csv_rows: list[list[str]] = []
        if step.get("export_csv"):
            target = str(step["export_csv"])
            real = QFileDialog.getSaveFileName
            QFileDialog.getSaveFileName = staticmethod(lambda *_args, **_kwargs: (target, ""))
            try:
                if not view._csv_button.isEnabled():
                    problems.append("the Export CSV button is disabled")
                else:
                    view._csv_button.click()
            finally:
                QFileDialog.getSaveFileName = real
            try:
                with open(target, encoding="utf-8-sig", newline="") as handle:
                    csv_rows = list(csv.reader(handle))
            except OSError as exc:
                problems.append(f"the export wrote nothing readable: {exc}")
        logger.warning(
            "OPENCHEM_DRIVE: table_scores columns=%s | note=%r (hidden=%s) | csv header=%s",
            score_headers, view._score_note.text()[:160], view._score_note.isHidden(), csv_rows[0] if csv_rows else None,
        )
        expect = step.get("expect") or {}
        if "columns" in expect and score_headers != list(expect["columns"]):
            problems.append(f"the score columns are {score_headers}, wanted {expect['columns']}")
        if "note" in expect:
            shown = "" if view._score_note.isHidden() else view._score_note.text()
            if shown != expect["note"] and not (expect["note"].startswith("~") and expect["note"][1:] in shown):
                problems.append(f"the note reads {shown!r}, wanted {expect['note']!r}")

        def locate(label: str, header_part: str):
            rows = [r for r in range(grid.rowCount()) if grid.item(r, 0).text() == label]
            cols = [c for c, text in enumerate(headers) if header_part in text]
            return (rows[0], cols[0]) if rows and cols else None

        for label, wanted_cells in (expect.get("grid") or {}).items():
            for header_part, wanted in wanted_cells.items():
                found = locate(label, header_part)
                shown = grid.item(*found).text() if found else None
                if shown != wanted:
                    problems.append(f"{label} / {header_part}: the grid shows {shown!r}, wanted {wanted!r}")
        for label, wanted_cells in (expect.get("tooltips") or {}).items():
            for header_part, needles in wanted_cells.items():
                found = locate(label, header_part)
                tip = grid.item(*found).toolTip() if found else ""
                problems.extend(f"{label} / {header_part}: the tooltip lacks {needle!r} (it reads {tip[:160]!r})" for needle in needles if needle not in tip)
        for header_part, needles in (expect.get("column_tooltips") or {}).items():
            index = next((c for c, text in enumerate(headers) if header_part in text), None)
            tip = grid.horizontalHeaderItem(index).toolTip() if index is not None else ""
            problems.extend(f"column {header_part}: the tooltip lacks {needle!r}" for needle in needles if needle not in tip)
        if csv_rows:
            for needle in expect.get("csv_header_contains") or []:
                if not any(needle in cell for cell in csv_rows[0]):
                    problems.append(f"the CSV header has no cell containing {needle!r} ({csv_rows[0]})")
            for label, wanted_cells in (expect.get("csv_cells") or {}).items():
                row = next((r for r in csv_rows[1:] if r and r[0] == label), None)
                for header_part, wanted in wanted_cells.items():
                    column = next((i for i, text in enumerate(csv_rows[0]) if header_part in text), None)
                    cell = row[column] if row is not None and column is not None and column < len(row) else None
                    ok = (cell == "") if wanted is None else (cell not in (None, "") and abs(float(cell) - float(wanted)) <= 5e-3)
                    if not ok:
                        problems.append(f"CSV {label} / {header_part}: {cell!r}, wanted {wanted!r}")
            for label, wanted_cells in (expect.get("csv_text") or {}).items():
                row = next((r for r in csv_rows[1:] if r and r[0] == label), None)
                for header_part, wanted in wanted_cells.items():
                    column = next((i for i, text in enumerate(csv_rows[0]) if header_part in text), None)
                    cell = row[column] if row is not None and column is not None and column < len(row) else None
                    if cell != wanted:
                        problems.append(f"CSV {label} / {header_part}: the text is {cell!r}, wanted {wanted!r}")
        elif expect.get("csv_header_contains") or expect.get("csv_cells") or expect.get("csv_text"):
            problems.append("a CSV expectation without an `export_csv` path")
        tag = str(step.get("tag", ""))
        if self._record_assertion("table_scores", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT table_scores ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT table_scores FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_edit_burst(self, step: dict[str, Any]) -> None:
        """`{"do": "edit_burst", "structures": ["CCO", "CCCO"], "edits": 20, "gap_ms": 150, "tag": "..."}`
        -- what a person DRAWING costs the application, measured.

        **THIS IS THE BASELINE A DEBOUNCED RECOMPUTE HAD TO BEAT, AND NOW THE PROOF
        THAT IT DID.** Every canvas edit runs the parse, the SMILES, the InChI and
        InChIKey and used to fan `MoleculeChanged` out to every descriptor provider, so
        drawing a molecule lagged. This records what that costs: the latency of each edit's
        synchronous part, the longest stretch the event loop was blocked, and how many
        recalculations one burst caused.

        It applies each edit by calling `MoleculeEditorWidget.apply_edited_molblock` --
        the very method the editor calls once Ketcher has reported a molfile, so the
        measurement cannot drift from what drawing does -- either growing a structure
        (`grow`, a NEW structure each edit: what drawing is) or alternating between
        `structures` (undo/redo, which the result store replays). **WHAT IT DOES NOT
        MEASURE**: Ketcher's own JS and the bridge back to Python, which a debounce does
        not touch. Recorded, in the log and in the report's `measurements`; nothing is
        asserted on a number, because these depend on the machine. The structure is
        restored afterwards.

        `"recalc": {"mode": 0, "quiet_ms": 800}` sets the recalculation policy for the
        burst (0 while drawing, 1 after a pause, 2 only when asked) and RESTORES the
        person's own setting afterwards; without it the setting in force is measured.
        After the last edit the step waits out the pause, so the recomputation the burst
        earned is counted; with "only when I ask" it presses Recalculate Now only if
        `"then_recalculate": true`.
        """
        import statistics
        import time

        from PySide6.QtWidgets import QApplication

        from openchem.chem.engine import ChemistryEngine
        from openchem.events.events import (
            AlertComputed,
            DescriptorComputed,
            MoleculeChanged,
            PerAtomDataComputed,
            ResultRecorded,
        )
        from openchem.services.descriptor_service import DescriptorService, _DescriptorComputeTask

        tag = str(step.get("tag", ""))
        window = self._window
        editor = window._editor
        molecule = window._session.project.find_molecule(window._property_panel._selected_molecule_uuid)
        if molecule is None or not molecule.molblock:
            logger.error("OPENCHEM_DRIVE: edit_burst needs a selected molecule with a drawing")
            return
        engine = window._services.chemistry_engine
        edits = int(step.get("edits", 20))
        grow = str(step.get("grow", ""))
        if grow:
            # A NEW STRUCTURE EVERY EDIT, which is what drawing is: `base + "C" * n`.
            # Alternating two structures is dominated by the result store REPLAYING what it
            # already holds (measured: one recompute for twenty edits), which is undo and
            # redo, not drawing -- so both are measured, and named for what they are.
            structures = [grow + "C" * (i + 1) for i in range(edits)]
        else:
            structures = [str(x) for x in step.get("structures") or []]
        if len(structures) < 2:
            logger.error("OPENCHEM_DRIVE: edit_burst needs two structures to alternate between, or `grow`")
            return
        molblocks = [engine.mol_to_molblock(engine.mol_from_smiles(smiles)) for smiles in structures]
        gap_s = int(step.get("gap_ms", 150)) / 1000.0
        # THE PERSON'S OWN SETTING IS PUT BACK. A benchmark that leaves the recalculation
        # policy changed would change how the application behaves for the next run.
        from openchem.app.settings import RECALC_MODE, RECALC_QUIET_MS

        settings = window._settings
        kept_policy = (settings.preference(RECALC_MODE), settings.preference(RECALC_QUIET_MS))
        wanted = step.get("recalc") or {}
        if "mode" in wanted:
            settings.set_preference(RECALC_MODE, int(wanted["mode"]))
        if "quiet_ms" in wanted:
            settings.set_preference(RECALC_QUIET_MS, int(wanted["quiet_ms"]))
        policy = settings.recalc_policy()
        original_molblock = molecule.molblock
        bus = window._services.event_bus

        counts = {"molecule_changed": 0, "descriptor_events": 0, "results_recorded": 0}
        bus.subscribe(MoleculeChanged, lambda e: counts.__setitem__("molecule_changed", counts["molecule_changed"] + 1))
        for event_type in (DescriptorComputed, AlertComputed, PerAtomDataComputed):
            bus.subscribe(event_type, lambda e: counts.__setitem__("descriptor_events", counts["descriptor_events"] + 1))
        bus.subscribe(ResultRecorded, lambda e: counts.__setitem__("results_recorded", counts["results_recorded"] + 1))

        # Counted by wrapping, and put back in the `finally`: the wrappers must not
        # outlive the measurement.
        calls = {"request_descriptors": 0, "descriptor_tasks": 0, "canonicalize": 0}
        originals = {
            "request_descriptors": DescriptorService.request_descriptors,
            "descriptor_tasks": _DescriptorComputeTask.run,
            "canonicalize": ChemistryEngine.canonicalize,
        }

        def counting(name, function):
            def wrapper(*args, **kwargs):
                calls[name] += 1
                return function(*args, **kwargs)
            return wrapper

        DescriptorService.request_descriptors = counting("request_descriptors", originals["request_descriptors"])
        _DescriptorComputeTask.run = counting("descriptor_tasks", originals["descriptor_tasks"])
        ChemistryEngine.canonicalize = counting("canonicalize", originals["canonicalize"])

        # The event loop's own heartbeat: a 5 ms timer whose gaps say how long the
        # loop was blocked. Gaps are measured between firings, so a blocked edit shows
        # as one long gap, which is what "the canvas froze" is.
        gaps: list[float] = []
        last = [time.perf_counter()]

        def beat() -> None:
            now = time.perf_counter()
            gaps.append((now - last[0]) * 1000.0)
            last[0] = now

        heartbeat = QTimer()
        heartbeat.setInterval(5)
        heartbeat.timeout.connect(beat)

        def pump(seconds: float) -> None:
            deadline = time.perf_counter() + seconds
            while time.perf_counter() < deadline:
                QApplication.processEvents()
                time.sleep(0.002)

        latencies: list[float] = []
        pushed = 0
        started = time.perf_counter()
        # `"profile": true` runs the burst under cProfile and logs where the time went --
        # the GUI thread's own work (event delivery, the reader's rebuilds) included,
        # because that is the thread a person is waiting on. It slows the run, so the
        # numbers it prints are proportions, not the burst's latency.
        profiler = None
        if step.get("profile"):
            import cProfile

            profiler = cProfile.Profile()
            profiler.enable()
        try:
            heartbeat.start()
            last[0] = time.perf_counter()
            for index in range(edits):
                molblock = molblocks[index] if grow else molblocks[(index + 1) % len(molblocks)]
                t0 = time.perf_counter()
                editor.apply_edited_molblock(molblock)
                pushed += 1
                latencies.append((time.perf_counter() - t0) * 1000.0)
                pump(gap_s)
            # THE RECOMPUTATION THE BURST EARNED. With a pause it has not started yet when
            # the last edit lands, so wait the pause out (plus a margin) before counting.
            delay = policy.delay_ms()
            scheduler = window._services.recalc_scheduler
            if delay is None and step.get("then_recalculate") and scheduler is not None:
                scheduler.recalculate_now()
            elif delay is not None:
                pump(delay / 1000.0 + 0.5)
            # What the burst left in flight: worker results still arriving on the GUI thread.
            from PySide6.QtCore import QThreadPool

            QThreadPool.globalInstance().waitForDone(60_000)
            pump(0.5)
        finally:
            if profiler is not None:
                profiler.disable()
            heartbeat.stop()
            settings.set_preference(RECALC_MODE, int(kept_policy[0]))
            settings.set_preference(RECALC_QUIET_MS, int(kept_policy[1]))
            DescriptorService.request_descriptors = originals["request_descriptors"]
            _DescriptorComputeTask.run = originals["descriptor_tasks"]
            ChemistryEngine.canonicalize = originals["canonicalize"]
            for _ in range(pushed):
                editor._undo_stack.undo()
            molecule.molblock = original_molblock
            editor.set_molecule(molecule)
        total_ms = (time.perf_counter() - started) * 1000.0
        if profiler is not None:
            import io
            import pstats

            for sort, limit in (("cumulative", 45), ("tottime", 20)):
                out = io.StringIO()
                stats = pstats.Stats(profiler, stream=out).sort_stats(sort)
                stats.print_stats("openchem", limit) if sort == "cumulative" else stats.print_stats(limit)
                logger.warning("OPENCHEM_DRIVE: edit_burst[%s] profile by %s\n%s", tag, sort, out.getvalue())

        ordered = sorted(latencies)

        def percentile(fraction: float) -> float:
            return ordered[min(len(ordered) - 1, int(fraction * len(ordered)))] if ordered else 0.0

        stalls = [g - 5.0 for g in gaps if g > 5.0]
        result = {
            "mode": "new structure each edit" if grow else "alternating (results replayed)",
            "recalc": {"mode": int(policy.mode), "quiet_ms": policy.quiet_ms},
            "edits": edits, "gap_ms": int(step.get("gap_ms", 150)),
            "edit_ms": {
                "median": round(statistics.median(latencies), 1) if latencies else 0.0,
                "p95": round(percentile(0.95), 1), "max": round(max(latencies), 1) if latencies else 0.0,
            },
            "loop_blocked_ms": {
                "max": round(max(stalls), 1) if stalls else 0.0,
                "over_30ms": sum(1 for g in stalls if g > 30.0),
                "over_100ms": sum(1 for g in stalls if g > 100.0),
            },
            **counts, **calls, "total_ms": round(total_ms),
        }
        self._measurements[tag or "edit_burst"] = result
        logger.warning("OPENCHEM_DRIVE: edit_burst[%s] %s", tag, json.dumps(result))

    def _do_expect_help(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_help", "topic": "calc-joback-properties"}` -- which help
        topic is in front, asserted.

        Looks at the help window a Settings page or a calculator dialog opened
        (a CHILD of that dialog, because a modal dialog blocks any other window),
        and failing that at the main window's own. "It opened" is not the claim:
        the claim is that it opened ON the section it should have.
        """
        tag = str(step.get("tag", ""))
        wanted = str(step.get("topic", ""))
        candidates = []
        dialog = getattr(self, "_dialog", None)
        page = getattr(dialog, "calculators_page", None)
        for owner in (page, dialog, self._window):
            for attribute in ("_help_window", "_help_dialog"):
                window = getattr(owner, attribute, None)
                if window is not None:
                    candidates.append(window)
        shown = [w for w in candidates if w.isVisible()]
        found = str(getattr(shown[0], "_current_key", "")) if shown else ""
        ok = bool(shown) and found == wanted
        detail = "as expected" if ok else (
            f"help window shows {found!r}" if shown else "no help window is open"
        ) + f", wanted {wanted!r}"
        if self._record_assertion("expect_help", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT help ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT help FAILED[%s] -- %s", tag, detail)

    def _do_chip(self, step: dict[str, Any]) -> None:
        """`{"do": "chip", "calculator": "detonation", "expect": {...}}` -- press one
        calculator's status chip, and assert WHERE THE PRESS WENT.

            "status"    the launcher word the chip must be showing first
            "needed"    (needs_input) substrings the settings dialog's "Needs:" line carries
            "focus"     (needs_input) the parameter the cursor was put on
            "shot"      a path to photograph the dialog to, before it is closed
            "tool"      (needs_setup) the External Tools tab Settings must open on

        The chip is a real `QPushButton`, so this presses it (`click()`): the panel's own
        handler reads `sender()`, and calling the handler directly would prove nothing
        about the wiring. Pressing opens a MODAL dialog whose `exec()` does not return
        until it closes, so a timer inspects and closes it -- the same shape as `key`'s
        `close_modal_after_ms`, for the same reason.

        **THE SETUP CASE IS ONLY AS GOOD AS THE MACHINE**: it needs the calculator to be
        unconfigured (the experimental NMR database not built, no pKa sidecar). On a
        machine where it is set up the chip reads Ready and the step fails its `status`
        check by saying so, which is the truthful answer rather than a skipped one.
        """
        tag = str(step.get("tag", ""))
        calculator_id = str(step["calculator"])
        expect = dict(step.get("expect") or {})
        panel = self._window._property_panel
        chip = panel._calculator_status.get(calculator_id)
        if chip is None:
            logger.error("OPENCHEM_DRIVE: chip: no chip for %r", calculator_id)
            return
        status = panel._status_for(calculator_id)
        wanted = expect.get("status")
        if wanted is not None and status != wanted:
            detail = f"{calculator_id} chip reads {status!r}, wanted {wanted!r}"
            self._record_assertion("chip", tag, False, detail)
            logger.error("OPENCHEM_DRIVE: EXPECT chip FAILED[%s] -- %s", tag, detail)
            return
        self._chip_expectation = (tag, calculator_id, expect)
        QTimer.singleShot(int(step.get("inspect_after_ms", 700)), self._window, self._inspect_chip_modal)
        chip.click()

    def _do_ketcher_eval(self, step: dict[str, Any]) -> None:
        """`{"do": "ketcher_eval", "script": "JSON.stringify(...)", "tag": "..."}` -- run one
        JavaScript EXPRESSION in the Ketcher page and log what it returns.

        A STRING, because `runJavaScript` marshals primitives only (an array or object comes
        back as ''), so the expression should end in `JSON.stringify(...)`. For a spike and for a
        probe a run needs -- what does this API return, what is on the page now -- where writing a
        one-off step for each question would leave a dozen private steps nobody can find.
        Read-only by convention; nothing here stops a script from mutating the page, so a script
        that does says so in its tag.
        """
        tag = str(step.get("tag", ""))
        script = str(step["script"])
        page = self._window._editor._backend._page

        def report(result) -> None:
            logger.warning("OPENCHEM_DRIVE: ketcher_eval[%s] %s", tag, result)

        page.runJavaScript(f"(function () {{ try {{ return ({script}); }} catch (e) {{ return 'ERROR: ' + e; }} }})();", report)

    def _do_atom_action(self, step: dict[str, Any]) -> None:
        """`{"do": "atom_action", "atom": 2, "text": "Add positive charge", "expect": {...}}`
        -- build the atom right-click menu for one atom, TRIGGER one of its actions by its text
        (submenus included), and assert what the drawing did.

            "text"       the action's label, or the start of it ("Change O to" > "N": pass
                         "text": "N" with "submenu": "Change")
            "submenu"    a submenu whose title starts with this holds the action
            "expect"     {"smiles_contains": "+", "smiles_equals": "CCN", "undo_delta": 1}

        The menu is the application's own (`build_atom_context_menu`, not shown, exactly as the
        tests read it), so what is pressed is what a person is offered -- and what is asserted
        is the STRUCTURE afterwards and the undo stack, not that a call was made: this is the
        route where a change that Ketcher quietly declined would otherwise read as success.
        """
        atom = int(step.get("atom", 0))
        tag = str(step.get("tag", ""))
        expect = dict(step.get("expect") or {})
        window = self._window
        molecule = window._current_molecule()
        before = (molecule.canonical_smiles if molecule is not None else None, window._undo_stack.count())
        menu = window.build_atom_context_menu(atom)
        wanted = str(step["text"])
        holder = menu
        if step.get("submenu"):
            holder = next(
                (a.menu() for a in menu.actions() if a.menu() is not None and a.text().startswith(str(step["submenu"]))),
                None,
            )
        action = next((a for a in holder.actions() if a.text().startswith(wanted)), None) if holder else None
        if action is None:
            self._record_assertion("atom_action", tag, False, f"no menu action {wanted!r}")
            logger.error("OPENCHEM_DRIVE: EXPECT atom_action FAILED[%s] -- no menu action %r", tag, wanted)
            return
        action.trigger()

        def verify() -> None:
            molecule_now = window._current_molecule()
            after = (molecule_now.canonical_smiles if molecule_now is not None else None, window._undo_stack.count())
            problems: list[str] = []
            if "smiles_contains" in expect and expect["smiles_contains"] not in str(after[0]):
                problems.append(f"structure {after[0]!r} lacks {expect['smiles_contains']!r}")
            if "smiles_equals" in expect and after[0] != expect["smiles_equals"]:
                problems.append(f"structure {after[0]!r}, wanted {expect['smiles_equals']!r}")
            if "undo_delta" in expect and after[1] - before[1] != int(expect["undo_delta"]):
                problems.append(f"undo stack moved by {after[1] - before[1]}, wanted {expect['undo_delta']}")
            ok = not problems
            detail = ("as expected" if ok else "; ".join(problems)) + f" ({before} -> {after})"
            if self._record_assertion("atom_action", tag, ok, detail):
                logger.warning("OPENCHEM_DRIVE: EXPECT atom_action ok[%s] %s -> %s", tag, before, after)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT atom_action FAILED[%s] -- %s", tag, detail)

        QTimer.singleShot(int(step.get("settle_ms", 1500)), window, verify)

    def _do_shortcut(self, step: dict[str, Any]) -> None:
        """`{"do": "shortcut", "command": "search_facts", "sequence": "Ctrl+Alt+F9", "press": true}`
        -- rebind one menu command through the REAL Settings > Keyboard page, and check what the
        window's action holds afterwards.

            "command"    the command's name on the page (`ShortcutRegistry`; a help key, or
                         `key:label` where several actions share one)
            "sequence"   what to record in its box; "" clears it
            "expect"     "applied" (the default) or "refused": the page must have said why
            "press"      also send the REAL new key at the window and count the action's
                         `triggered`, then the OLD key and count it NOT firing
            "close"      close the page afterwards (default: leave it up for a `shot`)

        The box is driven through the signal its own recorder emits (`editingFinished`), not the
        `assign` method behind it, for the reason `jobs_cancel` presses the real button: the wiring
        is what changed. **What is asserted is the ACTION and the page's status line**, not that a
        call was made -- a registry can set a shortcut Qt never consults, which is why the real key
        is pressed, through `QTest.keyClick` (Qt's shortcut map, as `key` does).

        A key is matched only while its window is ACTIVE. A run behind another application has
        none, so the press is LOGGED as skipped rather than counted as a pass or a failure.
        """
        from PySide6.QtGui import QKeySequence
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QApplication

        from openchem.app.shortcut_registry import PORTABLE
        from openchem.ui.dialogs.settings_dialog import KEYBOARD, SettingsDialog

        window = self._window
        tag = str(step.get("tag", ""))
        command = str(step.get("command", ""))
        sequence = str(step.get("sequence", ""))
        wanted = str(step.get("expect", "applied"))
        registry = window._shortcuts
        if command not in {e.command_id for e in registry.entries()}:
            self._record_assertion("shortcut", tag, False, f"no command {command!r}")
            logger.error("OPENCHEM_DRIVE: EXPECT shortcut FAILED[%s] -- no command %r", tag, command)
            return

        dialog = getattr(self, "_dialog", None)
        if not isinstance(dialog, SettingsDialog):
            if dialog is not None:
                dialog.close()
            dialog = SettingsDialog(
                window._settings, window, section=KEYBOARD, shortcut_registry=registry,
                result_store_service=window._services.result_store_service,
            )
            dialog.setWindowFlag(Qt.WindowType.Dialog, True)
            dialog.show()
            self._dialog = dialog
        page = dialog.keyboard_page
        action = registry._actions[command]
        before = registry.entry(command).current

        edit = page._rows[command][1]
        edit.setKeySequence(QKeySequence.fromString(sequence, PORTABLE))
        edit.editingFinished.emit()
        after = registry.entry(command).current
        message = page.status.text()

        problems: list[str] = []
        if wanted == "applied":
            normalised = QKeySequence.fromString(sequence, PORTABLE).toString(PORTABLE)
            if after != normalised:
                problems.append(f"the command holds {after!r}, wanted {normalised!r} ({message!r})")
            if action.shortcut().toString(PORTABLE) != after:
                problems.append("the page and the action disagree")
        else:
            if after != before:
                problems.append(f"a refused change moved {before!r} to {after!r}")
            if not message.startswith("Not changed"):
                problems.append(f"a refusal said nothing ({message!r})")
        if page.shortcut_of(command) != after:
            problems.append(f"the box shows {page.shortcut_of(command)!r}, the command holds {after!r}")

        if step.get("press") and wanted == "applied":
            active = QApplication.activeWindow()
            if active is None:
                logger.warning("OPENCHEM_DRIVE: shortcut[%s] press skipped -- no active window", tag)
            else:
                fired: list[int] = []
                action.triggered.connect(lambda *_a: fired.append(1))
                checks = ([("new", after, 1)] if after else []) + (
                    [("old", before, 0)] if before and before != after else []
                )
                for label, keys, expected in checks:
                    combination = QKeySequence.fromString(keys, PORTABLE)[0]
                    fired.clear()
                    QTest.keyClick(window, combination.key(), combination.keyboardModifiers())
                    if len(fired) != expected:
                        problems.append(f"the {label} key {keys} fired the command {len(fired)}x, wanted {expected}")
                logger.warning("OPENCHEM_DRIVE: shortcut[%s] keys pressed (active window %s)", tag, type(active).__name__)

        ok = not problems
        detail = ("as expected" if ok else "; ".join(problems)) + f" ({command}: {before!r} -> {after!r})"
        if self._record_assertion("shortcut", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT shortcut ok[%s] %s", tag, detail)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT shortcut FAILED[%s] -- %s", tag, detail)
        if step.get("close"):
            dialog.close()
            self._dialog = None

    def _do_ketcher_hover(self, step: dict[str, Any]) -> None:
        """`{"do": "ketcher_hover", "bond": 0, "press": "2", "expect": {"bond_type": 1}}` -- put
        Ketcher's HOVER on one item of the drawing, optionally press a key at the editor, and
        assert what the page holds afterwards.

            "bond" / "atom"   a MOLFILE POSITION (ids on the page are translated, as elsewhere)
            "press"           one character to press: "n" (an element), "2" (a bond order), "/" (the
                              properties dialog of whatever is hovered)
            "click"           true: a left mouse-down and mouse-up, not moved, dispatched inside the editor's
                              DOM with the hover already set (a click on a bond cycles its order when
                              Settings > Drawing has that on)
            "expect"          {"hovered": true, "bond_type": 1, "atom_label": "N",
                               "dialog": "bondProps-dialog", "smiles_equals": "C=C",
                               "undo_delta": 1} -- `bond_type` and `atom_label` are of the hovered
                              item's own index; `dialog` is a `data-testid` that must be on the
                              page; `smiles_equals` and `undo_delta` are the APPLICATION's
                              molecule and undo stack (a bond order key is answered there)
            "settle_ms"       how long to wait before reading the page (default 900)

        **THE HOVER IS SET THROUGH THE EDITOR'S OWN API, NOT BY A POINTER.** The first version sent
        a real Qt mouse-move (`QTest.mouseMove`) to the web view and a synthetic DOM `mousemove`
        was tried before it: neither ever set an item's `hover` flag, so a following key press had
        nothing to act on and the spike concluded a hover could not be produced from automation. It
        can. Ketcher's own tools set the flag with `editor.hover(editor.findItem(event, null),
        null, event)`, and `findItem` needs only the event's client position. Doing the same puts
        the page in exactly the state a real hover produces, and the key is then dispatched INSIDE
        the editor's DOM, where Ketcher's `keydown` listener lives (dispatched on `document` it is
        never seen). What this does not exercise is the browser's own mouse-move plumbing, which
        Ketcher's hotkeys do not read.

        The point of asserting rather than logging: hover+key behaviour was believed native for
        bonds and is not (see `docs/KETCHER_SPIKE.md`), and only reading the resulting structure
        says which.
        """
        kind, index = ("bond", int(step["bond"])) if "bond" in step else ("atom", int(step.get("atom", 0)))
        tag = str(step.get("tag", ""))
        expect = dict(step.get("expect") or {})
        press = str(step.get("press", ""))
        page = self._window._editor._backend._page
        window = self._window
        molecule_before = window._current_molecule()
        undo_before = window._undo_stack.count()

        script = """
        (function () {
          try {
            var ed = window.ketcher.editor, render = ed.render, struct = ed.struct();
            var a = render.page2obj({clientX: 0, clientY: 0, pageX: 0, pageY: 0});
            var b = render.page2obj({clientX: 100, clientY: 100, pageX: 100, pageY: 100});
            var sx = 100 / (b.x - a.x), sy = 100 / (b.y - a.y);
            var kind = %s, index = %d, press = %s, click = %s, pp, poolId;
            if (kind === 'bond') {
              poolId = Array.from(struct.bonds.keys())[index];
              var bond = struct.bonds.get(poolId);
              var p1 = struct.atoms.get(bond.begin).pp, p2 = struct.atoms.get(bond.end).pp;
              pp = {x: (p1.x + p2.x) / 2, y: (p1.y + p2.y) / 2};
            } else {
              poolId = Array.from(struct.atoms.keys())[index];
              pp = struct.atoms.get(poolId).pp;
            }
            var x = (pp.x - a.x) * sx, y = (pp.y - a.y) * sy;
            var ev = {clientX: x, clientY: y, pageX: x, pageY: y, target: render.clientArea};
            ed.hover(ed.findItem(ev, null), null, ev);
            var map = kind === 'bond' ? render.ctab.bonds : render.ctab.atoms;
            var out = {hovered: !!map.get(poolId).hover, pressed: null};
            if (press) {
              var upper = press.toUpperCase();
              var code = /[0-9]/.test(press) ? 'Digit' + press : /[a-z]/i.test(press) ? 'Key' + upper
                       : press === '/' ? 'Slash' : '';
              var keyCode = press === '/' ? 191 : upper.charCodeAt(0);
              var key = new KeyboardEvent('keydown', {key: press, code: code, keyCode: keyCode, which: keyCode,
                                                      bubbles: true, cancelable: true});
              (render.clientArea.firstChild || render.clientArea).dispatchEvent(key);
              out.pressed = {prevented: key.defaultPrevented};
            }
            if (click) {
              var target = render.clientArea.firstChild || render.clientArea;
              ['mousedown', 'mouseup', 'click'].forEach(function (type) {
                target.dispatchEvent(new MouseEvent(type, {clientX: x, clientY: y, button: 0, bubbles: true, cancelable: true}));
              });
              out.clicked = true;
            }
            return JSON.stringify(out);
          } catch (e) { return JSON.stringify({error: String(e)}); }
        })();
        """ % (json.dumps(kind), index, json.dumps(press), json.dumps(bool(step.get("click"))))

        read = """
        (function () {
          var ed = window.ketcher.editor, struct = ed.struct();
          var bonds = Array.from(struct.bonds.values()).map(function (bd) { return bd.type; });
          var atoms = Array.from(struct.atoms.values()).map(function (at) { return at.label; });
          var ids = Array.from(document.querySelectorAll('[data-testid]')).map(function (e) {
            return e.getAttribute('data-testid'); });
          return JSON.stringify({bonds: bonds, atoms: atoms, testids: ids});
        })();
        """

        holder: dict[str, Any] = {}

        def finish(after_text) -> None:
            try:
                after = json.loads(after_text)
                first = holder["first"]
            except (TypeError, ValueError, KeyError):
                self._record_assertion("ketcher_hover", tag, False, f"the page answered {after_text!r}")
                logger.error("OPENCHEM_DRIVE: EXPECT ketcher_hover FAILED[%s] -- unreadable %r", tag, after_text)
                return
            problems: list[str] = []
            if "error" in first:
                problems.append(f"the hover script raised {first['error']}")
            if expect.get("hovered") and not first.get("hovered"):
                problems.append("the item is not hovered")
            if "bond_type" in expect and kind == "bond" and after["bonds"][index] != expect["bond_type"]:
                problems.append(f"bond {index} is type {after['bonds'][index]}, wanted {expect['bond_type']}")
            if "atom_label" in expect and kind == "atom" and after["atoms"][index] != expect["atom_label"]:
                problems.append(f"atom {index} is {after['atoms'][index]!r}, wanted {expect['atom_label']!r}")
            if "dialog" in expect and expect["dialog"] not in after["testids"]:
                problems.append(f"no {expect['dialog']!r} on the page")
            molecule_now = window._current_molecule()
            smiles_now = molecule_now.canonical_smiles if molecule_now is not None else None
            if "smiles_equals" in expect and smiles_now != expect["smiles_equals"]:
                problems.append(f"the molecule is {smiles_now!r}, wanted {expect['smiles_equals']!r}")
            if "undo_delta" in expect and window._undo_stack.count() - undo_before != int(expect["undo_delta"]):
                problems.append(
                    f"the undo stack moved by {window._undo_stack.count() - undo_before}, wanted {expect['undo_delta']}"
                )
            ok = not problems
            detail = ("as expected" if ok else "; ".join(problems)) + f" (hover {kind} {index}, pressed {press!r}: {first.get('pressed')}; bonds {after['bonds']} atoms {after['atoms']})"
            if self._record_assertion("ketcher_hover", tag, ok, detail):
                logger.warning("OPENCHEM_DRIVE: EXPECT ketcher_hover ok[%s] %s", tag, detail)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT ketcher_hover FAILED[%s] -- %s", tag, detail)

        def hovered(first_text) -> None:
            try:
                holder["first"] = json.loads(first_text)
            except (TypeError, ValueError):
                holder["first"] = {"error": f"unreadable {first_text!r}"}
            QTimer.singleShot(
                int(step.get("settle_ms", 900)), self._window,
                lambda: page.runJavaScript(read, finish),
            )

        page.runJavaScript(script, hovered)

    def _do_atom_editor(self, step: dict[str, Any]) -> None:
        """`{"do": "atom_editor", "atom": 2, "set": {"charge": "1"}, "apply": true, "expect": {...}}`
        -- what the atom right-click menu's "Edit..." does, and WHAT THE PAGE DID ABOUT IT.

            "atom"      the atom's MOLFILE POSITION
            "set"       {data-testid: text} typed into the dialog's fields (label-input,
                        charge, isotope, alias)
            "apply" / "cancel"   press the dialog's own Apply or Cancel
            "expect"    {"dialog": true, "smiles_contains": "+", "undo_delta": 1,
                         "unchanged": true}

        Calls the editor's own `open_atom_editor`, the method that menu item is wired to, and
        then asks the PAGE what is on it. "It opened" is not assumed: the reported defect was
        that Edit... did nothing at all -- no dialog, and nothing logged -- and a first fix that
        only checked the dispatch would have passed. What is asserted is Ketcher's own
        Atom Properties dialog being up, and after Apply, that the structure really changed
        as ONE edit on the application's undo stack (`undo_delta`), or after Cancel that it did
        not (`unchanged`).

        The fields are set with the native value setter and an `input` event, because the dialog
        is a React form and assigning `.value` alone is ignored by it.
        """
        atom = int(step.get("atom", 0))
        tag = str(step.get("tag", ""))
        expect = dict(step.get("expect") or {})
        window = self._window
        editor = window._editor
        page = editor._backend._page
        molecule = window._current_molecule()
        before = (molecule.canonical_smiles if molecule is not None else None, window._undo_stack.count())
        state: dict[str, Any] = {"dialog": None}

        def verify() -> None:
            molecule_now = window._current_molecule()
            after = (molecule_now.canonical_smiles if molecule_now is not None else None, window._undo_stack.count())
            problems: list[str] = []
            if expect.get("dialog") and not state["dialog"]:
                problems.append("Ketcher's Atom Properties dialog did not open")
            if "smiles_contains" in expect and expect["smiles_contains"] not in str(after[0]):
                problems.append(f"structure {after[0]!r} lacks {expect['smiles_contains']!r}")
            if "undo_delta" in expect and after[1] - before[1] != int(expect["undo_delta"]):
                problems.append(f"undo stack moved by {after[1] - before[1]}, wanted {expect['undo_delta']}")
            if expect.get("unchanged") and after != before:
                problems.append(f"the structure changed: {before} -> {after}")
            ok = not problems
            detail = ("as expected" if ok else "; ".join(problems)) + f" ({before} -> {after})"
            if self._record_assertion("atom_editor", tag, ok, detail):
                logger.warning("OPENCHEM_DRIVE: EXPECT atom_editor ok[%s] %s -> %s", tag, before, after)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT atom_editor FAILED[%s] -- %s", tag, detail)

        def act(result) -> None:
            state["dialog"] = "Atom Properties" in str(result)
            logger.warning("OPENCHEM_DRIVE: atom_editor[%s] dialog up: %s", tag, state["dialog"])
            if not state["dialog"] or not (step.get("apply") or step.get("cancel") or step.get("set")):
                QTimer.singleShot(200, window, verify)
                return
            fields = json.dumps({str(k): str(v) for k, v in dict(step.get("set") or {}).items()})
            button = "OK" if step.get("apply") else ("Cancel" if step.get("cancel") else "")
            page.runJavaScript(
                """
                (function () {
                  var fields = %s, button = %s;
                  var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                  Object.keys(fields).forEach(function (tid) {
                    // An INPUT: a wrapper element can carry the same test id, and the native
                    // value setter throws "Illegal invocation" on anything that is not one.
                    var el = document.querySelector('dialog input[data-testid="' + tid + '"]');
                    if (!el) return;
                    setter.call(el, fields[tid]);
                    el.dispatchEvent(new Event('input', {bubbles: true}));
                    el.dispatchEvent(new Event('change', {bubbles: true}));
                  });
                  if (button) {
                    var b = document.querySelector('dialog [data-testid="' + button + '"]');
                    if (b) b.click();
                  }
                  return 'done';
                })();
                """ % (fields, json.dumps(button)),
                lambda _r: QTimer.singleShot(int(step.get("settle_ms", 1500)), window, verify),
            )

        def probe() -> None:
            page.runJavaScript(
                "(function () { var d = document.querySelector('dialog'); return d ? d.innerText.slice(0, 60) : ''; })();",
                act,
            )

        editor.open_atom_editor(atom)
        QTimer.singleShot(int(step.get("probe_after_ms", 1000)), window, probe)

    def _do_compare_results(self, step: dict[str, Any]) -> None:
        """`{"do": "compare_results", "property": "geometry_partial_charge", "expect": {...}}`
        -- open one held result's Calculator Inspector, take "Compare with..." from ITS menu,
        and assert the comparison window that opens.

            "property"   the per-atom property whose held results are compared (a spectrum's
                         is its type, e.g. "nmr_13c": its NMR view carries the same menu)
            "all"        choose "With all N" instead of the first single entry
            "expect"     {"columns": N, "atoms": N, "refused": "fragment of the message"}
            "shot"       a path to photograph the comparison window to

        It goes through the REAL route -- the inspector's button menu and its bound
        `_on_compare_action` -- rather than calling `_open_comparison`, because the wiring
        (which candidates the menu offers, and what the panel does with the choice) is what
        the feature is. A comparison the domain refuses raises a message box, which a driven
        run cannot answer, so `"expect": {"none_offered": true}` asserts the menu OFFERED
        nothing instead -- the refusal happening a step earlier, in the candidates.
        """
        tag = str(step.get("tag", ""))
        expect = dict(step.get("expect") or {})
        panel = self._window._property_panel
        property_id = str(step["property"])
        held = [c for c in panel._compare_pool.values() if c.dataset.property_id == property_id]
        if not held:
            logger.error("OPENCHEM_DRIVE: compare_results: nothing held for %r", property_id)
            return
        # A spectrum is held as its per-atom view; the window that opens is the NMR view of the
        # spectrum itself, so the anchor is the spectrum it was made from.
        anchor = held[-1].origin or held[-1].dataset
        if not panel.open_result_inspector(anchor):
            logger.error("OPENCHEM_DRIVE: compare_results: the inspector would not open")
            return
        reference = panel._inspector_windows.get(id(anchor))
        inspector = reference() if reference is not None else None
        if inspector is None or not hasattr(inspector, "_compare_menu"):
            self._record_assertion("compare_results", tag, False, "the inspector has no Compare menu")
            logger.error("OPENCHEM_DRIVE: EXPECT compare_results FAILED[%s] -- no Compare menu", tag)
            return
        inspector._rebuild_compare_menu()
        actions = [a for a in inspector._compare_menu.actions() if a.isEnabled()]
        problems: list[str] = []
        offered = [a.text() for a in actions]
        if expect.get("none_offered"):
            if offered:
                problems.append(f"offered {offered}, wanted nothing")
        elif not actions:
            problems.append("the menu offered nothing to compare with")
        else:
            (actions[-1] if step.get("all") else actions[0]).trigger()
            reference = panel._last_comparison
            dialog = reference() if reference is not None else None
            if dialog is None:
                problems.append("no comparison window opened")
            else:
                table = dialog._table
                if "columns" in expect and len(dialog._comparison.columns) != int(expect["columns"]):
                    problems.append(f"{len(dialog._comparison.columns)} results compared, wanted {expect['columns']}")
                if "atoms" in expect and table.rowCount() != int(expect["atoms"]):
                    problems.append(f"{table.rowCount()} atom rows, wanted {expect['atoms']}")
                if step.get("shot"):
                    path = Path(str(step["shot"]))
                    path.parent.mkdir(parents=True, exist_ok=True)
                    dialog.grab().save(str(path))
                    logger.warning("OPENCHEM_DRIVE: wrote %s", path)
                logger.warning("OPENCHEM_DRIVE: compare summary: %s", dialog._summary.text())
        ok = not problems
        detail = ("as expected" if ok else "; ".join(problems)) + f" (menu: {offered})"
        if self._record_assertion("compare_results", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT compare_results ok[%s] %s", tag, offered)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT compare_results FAILED[%s] -- %s", tag, detail)

    def _do_compare_readers(self, step: dict[str, Any]) -> None:
        """`{"do": "compare_readers", "names": ["Water", "Ethanol"], "layout": "tabs", "expect": {...}}`

        Compare's **Open side by side** window: tick the named molecules, press the REAL
        button, optionally press **Show as tabs** / **Show side by side**, then assert the
        panes occupy the window. The screenshot of Show as tabs was a near-blank page; an
        offscreen unit test cannot see that.

            "names"     tick exactly these display names, then press Open side by side
            "layout"    "tabs" or "side": press the layout button until it matches
            "tab"       make this tab current (0-based)
            "focus"     set the current pane's Showing combo by report id
            "link"      tick or untick Link readers through the checkbox
            "resize"    [width, height] of the readers window
            "refresh"   true: the same re-read a new stored result asks for
            "close"     true: close the window
            "expect"    side_by_side, tabs, pane_h_at_least, reader_h_at_least, linked,
                        only_current_tab_visible
        """
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication

        tag = str(step.get("tag", ""))
        panel = self._window._comparison_panel
        if step.get("names"):
            wanted = [str(name) for name in step["names"]]
            found = {panel._molecules.item(row).text(): row for row in range(panel._molecules.count())}
            missing = [name for name in wanted if name not in found]
            if missing:
                logger.error("OPENCHEM_DRIVE: compare_readers -- no Compare row named %s", missing)
                self._record_assertion("compare_readers", tag, False, f"no Compare row named {missing}")
                return
            wanted_set = set(wanted)
            for row in range(panel._molecules.count()):
                item = panel._molecules.item(row)
                checked = item.text() in wanted_set
                item.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
            if not panel._readers_button.isEnabled():
                logger.error("OPENCHEM_DRIVE: compare_readers -- Open side by side is DISABLED")
                self._record_assertion("compare_readers", tag, False, "Open side by side is disabled")
                return
            panel._readers_button.click()
        readers = self._window._compare_readers
        if readers is None:
            logger.error("OPENCHEM_DRIVE: compare_readers -- the window did not open")
            self._record_assertion("compare_readers", tag, False, "the window did not open")
            return
        if step.get("close"):
            readers.close()
            logger.warning("OPENCHEM_DRIVE: compare_readers closed")
            return
        if "layout" in step:
            want_side = str(step["layout"]) == "side"
            if readers.is_side_by_side() != want_side:
                if not readers._layout_button.isEnabled():
                    logger.error("OPENCHEM_DRIVE: compare_readers -- layout button is DISABLED")
                    self._record_assertion("compare_readers", tag, False, "layout button is disabled")
                    return
                readers._layout_button.click()
        if "tab" in step:
            readers._tabs.setCurrentIndex(int(step["tab"]))
            QApplication.processEvents()
        if "link" in step:
            want = bool(step["link"])
            if readers._link.isChecked() != want:
                readers._link.click()
        if "focus" in step:
            pane = readers._tabs.currentWidget() if not readers.is_side_by_side() else readers.pane(readers.uuids()[0])
            if pane is None:
                logger.error("OPENCHEM_DRIVE: compare_readers -- no pane to focus")
                self._record_assertion("compare_readers", tag, False, "no pane to focus")
                return
            box = pane.reader._focus_box
            index = box.findData(str(step["focus"]))
            if index < 0:
                held = [box.itemData(i) for i in range(box.count())]
                logger.error(
                    "OPENCHEM_DRIVE: compare_readers -- no report %r (held %s)",
                    step["focus"],
                    held,
                )
                self._record_assertion(
                    "compare_readers", tag, False, f"no report {step['focus']!r} (held {held})"
                )
                return
            box.setCurrentIndex(index)
        if step.get("refresh"):
            readers.request_refresh()
        if step.get("resize"):
            width, height = (int(v) for v in step["resize"])
            readers.resize(width, height)
        QApplication.processEvents()
        current = readers._tabs.currentWidget() if not readers.is_side_by_side() else (
            readers.pane(readers.uuids()[0]) if readers.uuids() else None
        )
        pane_h = 0 if current is None else current.height()
        reader_h = 0 if current is None else current.reader.height()
        snapshot = (
            f"side={readers.is_side_by_side()} tabs={readers._tabs.count()} "
            f"uuids={len(readers.uuids())} win={readers.width()}x{readers.height()} "
            f"pane_h={pane_h} reader_h={reader_h} current_vis={None if current is None else current.isVisible()} "
            f"linked={readers.is_linked()} button={readers._layout_button.text()!r}"
        )
        logger.warning("OPENCHEM_DRIVE: compare_readers %s %s", tag, snapshot)
        expect = dict(step.get("expect") or {})
        problems: list[str] = []
        if "side_by_side" in expect and readers.is_side_by_side() != bool(expect["side_by_side"]):
            problems.append(f"side_by_side={readers.is_side_by_side()}, wanted {expect['side_by_side']}")
        if "tabs" in expect and readers._tabs.count() != int(expect["tabs"]):
            problems.append(f"{readers._tabs.count()} tabs, wanted {expect['tabs']}")
        if "pane_h_at_least" in expect and pane_h < int(expect["pane_h_at_least"]):
            problems.append(f"pane height {pane_h} < {expect['pane_h_at_least']}")
        if "reader_h_at_least" in expect and reader_h < int(expect["reader_h_at_least"]):
            problems.append(f"reader height {reader_h} < {expect['reader_h_at_least']}")
        if "linked" in expect and readers.is_linked() != bool(expect["linked"]):
            problems.append(f"linked={readers.is_linked()}, wanted {expect['linked']}")
        if expect.get("only_current_tab_visible"):
            extras = [
                i
                for i in range(readers._tabs.count())
                if i != readers._tabs.currentIndex()
                and readers._tabs.widget(i) is not None
                and readers._tabs.widget(i).isVisible()
            ]
            if extras:
                problems.append(f"unselected tabs still visible: {extras}")
        if not expect:
            return
        ok = not problems
        detail = ("as expected" if ok else "; ".join(problems)) + f" ({snapshot})"
        if self._record_assertion("compare_readers", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT compare_readers ok[%s] %s", tag, snapshot)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT compare_readers FAILED[%s] -- %s", tag, detail)

    def _do_reveal_row(self, step: dict[str, Any]) -> None:
        """`{"do": "reveal_row", "calculator": "orca.nmr"}` -- scroll a Properties row into view.

        A photograph of the launcher shows only what the scroll area does, and the sections at
        the bottom (Docking, Quantum Chemistry) are below the fold in a docked column. Works for
        a registry row and for a row that opens another panel; the section is expanded first.
        """
        from PySide6.QtWidgets import QScrollArea

        panel = self._window._property_panel
        calculator_id = str(step["calculator"])
        widget = panel._service_rows.get(calculator_id) or panel._calculator_rows.get(calculator_id)
        if widget is None:
            logger.error("OPENCHEM_DRIVE: reveal_row: no row for %r", calculator_id)
            return
        definition = self._window._services.calculator_registry.get(calculator_id)
        section = panel._sections.get(definition.category) if definition is not None else None
        if section is not None:
            section.set_expanded(True)
        ancestor = widget.parentWidget()
        while ancestor is not None and not isinstance(ancestor, QScrollArea):
            ancestor = ancestor.parentWidget()
        if ancestor is not None:
            ancestor.ensureWidgetVisible(widget, 0, 40)
        logger.warning("OPENCHEM_DRIVE: revealed the row of %s", calculator_id)

    def _do_service_row(self, step: dict[str, Any]) -> None:
        """`{"do": "service_row", "calculator": "orca.nmr", "expect": {"panel": "...", "calc_type": "..."}}`
        -- press the Properties row of a calculator that is run from another panel, and assert
        WHERE THE PRESS WENT.

            "panel"      the rail id of the panel that must now be showing
            "calc_type"  (Quantum_Chemistry) the calculation type code its combo must hold

        A real `click()` on the real button: the panel's handler reads `sender()`, and the
        window's routing is what is being checked, so calling either directly would prove
        nothing about the wiring. Nothing is run -- opening the panel is all a row does.
        """
        from openchem.ui.panels.quantum_chemistry_panel import CALC_TYPE_LABELS

        tag = str(step.get("tag", ""))
        calculator_id = str(step["calculator"])
        expect = dict(step.get("expect") or {})
        window = self._window
        button = window._property_panel._service_rows.get(calculator_id)
        if button is None:
            logger.error("OPENCHEM_DRIVE: service_row: no row for %r", calculator_id)
            return
        button.click()
        problems: list[str] = []
        wanted_panel = expect.get("panel")
        if wanted_panel:
            dock = window._dock_by_panel_id(str(wanted_panel))
            if dock is None or dock.isHidden():
                problems.append(f"panel {wanted_panel!r} is not showing")
        if "calc_type" in expect:
            chosen = CALC_TYPE_LABELS.get(window._quantum_chemistry_panel._calc_type_combo.currentText())
            if chosen != expect["calc_type"]:
                problems.append(f"the panel holds calculation {chosen!r}, wanted {expect['calc_type']!r}")
        ok = not problems
        detail = "as expected" if ok else "; ".join(problems)
        if self._record_assertion("service_row", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT service_row ok[%s] %s", tag, calculator_id)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT service_row FAILED[%s] -- %s", tag, detail)

    def _do_tool_setup(self, step: dict[str, Any]) -> None:
        """`{"do": "tool_setup", "tool": "pkasolver"}` -- what a "Needs setup" chip press
        asks the WINDOW for, without needing a calculator that is actually unconfigured.

        `chip` is the honest test of a press, and it can only assert "Needs setup" on a
        machine where the calculator is unset-up; here pkasolver and the NMR database are
        both installed, so the chip reads Ready. This emits the panel's own
        `tool_setup_requested` -- exactly what the chip's handler emits -- so the WINDOW
        half is still exercised for real: the signal reaches `MainWindow`, which opens
        Settings > External Tools on that tab. What it does not prove is the press
        itself, which `tests/test_status_chip_routes.py` does.
        """
        tag = str(step.get("tag", ""))
        tool = str(step["tool"])
        self._chip_expectation = (tag, f"tool_setup:{tool}", {"tool": tool})
        QTimer.singleShot(int(step.get("inspect_after_ms", 700)), self._window, self._inspect_chip_modal)
        self._window._property_panel.tool_setup_requested.emit(tool)

    def _inspect_chip_modal(self) -> None:
        """Inspect and close the modal a chip press opened. See `_do_chip`."""
        from PySide6.QtWidgets import QApplication, QLabel

        tag, calculator_id, expect = self._chip_expectation
        modal = QApplication.activeModalWidget()
        problems: list[str] = []
        kind = type(modal).__name__ if modal is not None else None
        if modal is None:
            problems.append("no dialog opened")
        elif "tool" in expect:
            tool = modal.external_tools.current_tool() if hasattr(modal, "external_tools") else None
            if kind != "SettingsDialog":
                problems.append(f"opened {kind}, wanted SettingsDialog")
            elif tool != expect["tool"]:
                problems.append(f"Settings opened on tool {tool!r}, wanted {expect['tool']!r}")
        else:
            if kind != "CalculatorSettingsDialog":
                problems.append(f"opened {kind}, wanted CalculatorSettingsDialog")
            else:
                notice = next(
                    (w for w in modal.findChildren(QLabel) if w.objectName() == "calculatorNeededInputs"), None
                )
                text = notice.text() if notice is not None else ""
                for wanted in expect.get("needed") or []:
                    if wanted not in text:
                        problems.append(f"the Needs line lacks {wanted!r} (it says {text!r})")
                if "focus" in expect and modal.focus_parameter != expect["focus"]:
                    problems.append(f"cursor on {modal.focus_parameter!r}, wanted {expect['focus']!r}")
        ok = not problems
        detail = "as expected" if ok else "; ".join(problems)
        detail += f" (opened {kind})"
        if self._record_assertion("chip", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT chip ok[%s] %s -> %s", tag, calculator_id, kind)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT chip FAILED[%s] -- %s", tag, detail)
        if modal is not None and expect.get("shot"):
            path = Path(str(expect["shot"]))
            path.parent.mkdir(parents=True, exist_ok=True)
            modal.grab().save(str(path))
            logger.warning("OPENCHEM_DRIVE: wrote %s", path)
        if modal is not None:
            modal.close()

    def _do_expect_inspectors(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_inspectors", "count": 2, "titles": ["QEq", "EEM"], "apart": true}`
        -- how many Calculator Inspector windows are OPEN, and what they say, asserted.

            "count"     exactly this many live, visible inspector windows
            "titles"    substrings each of which some open window's title carries
            "apart"     no two open windows share a top-left corner. **TWO WINDOWS AT ONE
                        POSITION ARE ONE WINDOW**: the first run of this step passed on
                        count and titles while both opened at (360, 128), the second
                        covering the first completely.

        The panel keeps its inspectors by result identity in weak references, so this
        reads what a person would see -- a window that is still visible -- and never
        counts one that closed. Two windows with the same title are two results
        opened side by side, which is a pass; one window a second request raised is
        `count` 1, which is how "the same result is one window" is asserted.
        """
        panel = self._window._property_panel
        tag = str(step.get("tag", ""))
        titles: list[str] = []
        corners: list[tuple[int, int]] = []
        for reference in panel._inspector_windows.values():
            window = reference()
            try:
                if window is not None and window.isVisible():
                    titles.append(str(window.windowTitle()))
                    corners.append((window.x(), window.y()))
            except RuntimeError:
                continue  # deleted on close
        problems: list[str] = []
        if step.get("apart") and len(set(corners)) != len(corners):
            problems.append(f"windows share a corner: {corners}")
        if "count" in step and len(titles) != int(step["count"]):
            problems.append(f"{len(titles)} inspector window(s) open, wanted {int(step['count'])}")
        for wanted in step.get("titles") or []:
            if not any(str(wanted) in title for title in titles):
                problems.append(f"no open inspector titled like {wanted!r}")
        ok = not problems
        detail = "as expected" if ok else "; ".join(problems)
        detail += f" (open: {titles} at {corners})"
        if self._record_assertion("expect_inspectors", tag, ok, detail):
            logger.warning("OPENCHEM_DRIVE: EXPECT inspectors ok[%s] %s at %s", tag, titles, corners)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT inspectors FAILED[%s] -- %s", tag, detail)

    def _do_expect_offered(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_offered", "offered": [...], "hidden": [...], "footer": "..."}`
        -- which calculators the Properties launcher is OFFERING, asserted.

            "offered"   calculator ids whose row AND section are on offer
            "hidden"    ids whose row must exist and be withdrawn (or whose
                        section is)
            "footer"    the exact text of the "N hidden by default" link, or ""
                        to assert there is none

        **ON OFFER IS NOT ON SCREEN.** A collapsed section hides its content,
        so `isVisibleTo` answers "no" for every calculator in a section nobody
        has expanded -- true, and not what is being asked. This reads the
        EXPLICIT hide of the row and of its section, which is what withdrawing
        a calculator sets and collapsing does not.
        """
        panel = self._window._property_panel
        tag = str(step.get("tag", ""))

        def on_offer(calculator_id: str) -> bool | None:
            row = panel._calculator_rows.get(calculator_id)
            if row is None:
                return None
            for category, ids in panel._section_calculators.items():
                if calculator_id in ids:
                    section = panel._sections.get(category)
                    if section is not None and section.isHidden():
                        return False
            return not row.isHidden()

        problems: list[str] = []
        for calculator_id in step.get("offered") or []:
            state = on_offer(calculator_id)
            if state is None:
                problems.append(f"{calculator_id}: no row at all")
            elif not state:
                problems.append(f"{calculator_id}: not offered, wanted offered")
        for calculator_id in step.get("hidden") or []:
            state = on_offer(calculator_id)
            if state is None:
                problems.append(f"{calculator_id}: no row to be hidden")
            elif state:
                problems.append(f"{calculator_id}: offered, wanted hidden")
        if "footer" in step:
            link = panel._hidden_link
            shown = link.text() if not link.isHidden() else ""
            if shown != step["footer"]:
                problems.append(f"footer reads {shown!r}, wanted {step['footer']!r}")
        if self._record_assertion("expect_offered", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT offered ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT offered FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _do_expect_coverage(self, step: dict[str, Any]) -> None:
        """`{"do": "expect_coverage", "chips": {"griffin_hlb": "Can run"}, "rows": {"orca.proton_affinity": "✓"}, "silent": [...], "tooltips": {"griffin_hlb": ["polyoxyethylene"]}}`
        -- what the Properties rows SAY about the drawn structure before any run, asserted off the widgets.

            "chips"     registry id -> the chip's text; it matches when the chip ends with it ("Not applicable"
                        for "○ Not applicable"), so the glyph is not what is being tested
            "rows"      service-row id -> the mark its label starts with ("" for none)
            "silent"    registry ids whose chip must read "Not run" (no claim made)
            "tooltips"  id (chip or service row) -> substrings its tooltip must hold

        Read off the chip and the button, not off `_coverage`, which is what the panel believes: a claim the
        screen does not show is not a claim anybody read.
        """
        panel = self._window._property_panel
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        for calculator_id, wanted in (step.get("chips") or {}).items():
            chip = panel._calculator_status.get(calculator_id)
            if chip is None:
                problems.append(f"{calculator_id}: no chip")
            elif not chip.text().endswith(wanted):
                problems.append(f"{calculator_id}: chip reads {chip.text()!r}, wanted {wanted!r}")
        for calculator_id in step.get("silent") or []:
            chip = panel._calculator_status.get(calculator_id)
            if chip is None or chip.text() != "Not run":
                problems.append(f"{calculator_id}: chip reads {chip.text() if chip else None!r}, wanted 'Not run'")
        for calculator_id, mark in (step.get("rows") or {}).items():
            row = panel._service_rows.get(calculator_id)
            if row is None:
                problems.append(f"{calculator_id}: no service row")
                continue
            label = row._full_text
            has = label[:1] in ("✓", "△", "○")
            if (mark == "" and has) or (mark != "" and not label.startswith(mark)):
                problems.append(f"{calculator_id}: row reads {label!r}, wanted a mark of {mark!r}")
        for calculator_id, needles in (step.get("tooltips") or {}).items():
            widget = panel._calculator_status.get(calculator_id) or panel._service_rows.get(calculator_id)
            tip = widget.toolTip() if widget is not None else ""
            problems.extend(f"{calculator_id}: tooltip lacks {needle!r}" for needle in needles if needle not in tip)
        if self._record_assertion("expect_coverage", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT coverage ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT coverage FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    def _finish(self, *, tolerate_errors: bool = False) -> int:
        """End the run: log the verdict, write the report, return the exit status.

        Idempotent -- the last step and `quit` both reach it -- and it detaches
        the ledger, so nothing logged after the verdict is counted against it.
        """
        if self._verdict is not None:
            return self._verdict
        unexpected = [] if tolerate_errors else self._ledger.unexpected(self._allow)
        failed = [a for a in self._assertions if not a["ok"]]
        driver_failures = self._ledger.driver_failures
        code = 1 if (unexpected or failed or driver_failures) else 0
        self._verdict = code
        logging.getLogger().removeHandler(self._ledger)
        for line in self._ledger.summary_lines(self._allow):
            logger.warning("OPENCHEM_DRIVE: ledger %s", line)
        logger.warning(
            "OPENCHEM_DRIVE: VERDICT %s -- %d unexpected app error(s), %d failed assertion(s) of %d, "
            "%d driver failure(s)%s",
            "PASS" if code == 0 else "FAIL", len(unexpected), len(failed), len(self._assertions),
            len(driver_failures), " (errors tolerated)" if tolerate_errors else "",
        )
        if self._report_path is not None:
            from openchem.app.logging_setup import log_file_path

            identity = (self._identity.to_dict() if self._identity else {})
            payload = {
                "verdict": "PASS" if code == 0 else "FAIL",
                "exit_code": code,
                "tolerate_errors": tolerate_errors,
                "run": identity,
                "steps": {"in_script": len(self._steps), "run": self._index},
                "log_file": {
                    "path": str(log_file_path()), "start": identity.get("log_start", 0),
                    "end": log_file_size(),
                },
                "assertions": self._assertions,
                "measurements": self._measurements,
                "ledger": self._ledger.to_dict(self._allow),
            }
            if write_report(self._report_path, payload):
                logger.warning("OPENCHEM_DRIVE: report written to %s", self._report_path)
            else:
                logger.warning("OPENCHEM_DRIVE: could not write the report to %s", self._report_path)
        return code

    # -- the assistant's calculator bridge (`app/calculation_host.py`) --------
    #
    # Three steps drive the REAL host, in the real window, from a real worker thread -- the one
    # place the unit tests' fake world cannot reach: does the session's selection follow the UI, is
    # the result store wired to the open project, do the events cross the thread boundary, and does
    # Properties show an AI-requested result as it shows a person's.

    def _do_ai_bridge_run(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_bridge_run", "calculator": "polar_surface_area", "parameters": {...}}`
        -- freeze a turn, prepare the request, and (if it is automatic) call `run` from a worker.

        An automatic request is started on a thread, exactly as the assistant's tool loop would,
        and its outcome is read later by `ai_bridge_expect`: give this step `after_ms`. A request
        that needs a person stops at its preview, which `ai_bridge_decide` then answers.
        """
        import threading

        from openchem.domain.calculation_bridge import Route

        host = self._window._calculation_host
        turn = host.begin_turn()
        record: dict[str, Any] = {"turn": turn, "prepare": None, "run_id": "", "outcome": None, "thread": None}
        self._bridge = record
        if turn is None:
            logger.error("OPENCHEM_DRIVE: ai_bridge_run -- nothing is selected")
            return
        prepared = host.prepare(turn, str(step["calculator"]), dict(step.get("parameters") or {}))
        record["prepare"] = prepared
        if not prepared.ok:
            logger.warning("OPENCHEM_DRIVE: ai_bridge_run refused -- %s", [p.to_dict() for p in prepared.problems])
            return
        record["run_id"] = prepared.preparation.run_id
        if prepared.preparation.route is not Route.AUTO:
            logger.warning("OPENCHEM_DRIVE: ai_bridge_run previewed -- %s", prepared.preparation.decision.reason)
            return
        thread = threading.Thread(
            target=lambda: record.update(outcome=host.run(turn, record["run_id"])), name="ai-bridge-run", daemon=True,
        )
        record["thread"] = thread
        thread.start()

    def _do_ai_bridge_decide(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_bridge_decide", "approve": true}` -- the person's Approve or Cancel on the pending preview."""
        record = getattr(self, "_bridge", None)
        if not record or not record.get("run_id"):
            logger.error("OPENCHEM_DRIVE: ai_bridge_decide -- no prepared run; run ai_bridge_run first")
            return
        host = self._window._calculation_host
        if step.get("approve", True):
            record["state_after"] = host.approve(record["run_id"])
        else:
            host.cancel(record["run_id"])
            record["state_after"] = host.state_of(record["run_id"])

    def _do_ai_bridge_expect(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_bridge_expect", "tag": "x", "expect": {...}}` -- what the last `ai_bridge_run` did.

        Keys: `problems` (the refusal codes, in order), `route`, `state` (the run's state: from the
        worker's outcome for an automatic run, the ledger for a preview), `has_number`,
        `message_contains`, `reads` (calculator ids a FRESH turn reads as current), `not_run`
        (ids a fresh turn reports as never run). A run still going is named as such.
        """
        record = getattr(self, "_bridge", None) or {}
        host = self._window._calculation_host
        expect = dict(step.get("expect") or {})
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        prepared = record.get("prepare")
        if "problems" in expect:
            got = [p.code.value for p in prepared.problems] if prepared is not None else []
            if got != list(expect["problems"]):
                problems.append(f"problems {got}, wanted {list(expect['problems'])}")
        if "route" in expect:
            got_route = prepared.preparation.route.value if prepared is not None and prepared.ok else None
            if got_route != expect["route"]:
                problems.append(f"route {got_route!r}, wanted {expect['route']!r}")
        outcome = record.get("outcome")
        thread = record.get("thread")
        if "state" in expect:
            if thread is not None and outcome is None:
                state = "running (give the step before this more after_ms)"
            elif outcome is not None:
                state = outcome.state.value
            else:
                live = host.state_of(record["run_id"]) if record.get("run_id") else None
                state = live.value if live is not None else None
            if state != expect["state"]:
                problems.append(f"state {state!r}, wanted {expect['state']!r}")
        if "has_number" in expect and (outcome is not None and outcome.has_number) != bool(expect["has_number"]):
            problems.append(f"has_number {outcome.has_number if outcome else None}, wanted {expect['has_number']}")
        for needle in ([expect["message_contains"]] if isinstance(expect.get("message_contains"), str) else expect.get("message_contains") or []):
            if outcome is None or needle not in outcome.message:
                problems.append(f"the outcome's message lacks {needle!r}: {outcome.message if outcome else None!r}")
        if "reads" in expect or "not_run" in expect:
            fresh = host.begin_turn()
            wanted = list(expect.get("reads", [])) + list(expect.get("not_run", []))
            view = host.read_results(fresh, wanted)
            current = sorted({e.producer for e in view.entries})
            for calculator_id in expect.get("reads", []):
                if calculator_id not in current:
                    problems.append(f"a fresh turn does not read {calculator_id} as current (reads {current})")
            for calculator_id in expect.get("not_run", []):
                if calculator_id not in view.not_run:
                    problems.append(f"a fresh turn does not report {calculator_id} as not run")
        if self._record_assertion("ai_bridge_expect", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT ai_bridge ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT ai_bridge FAILED[%s] -- %s", tag, "; ".join(problems)[:800])

    # -- the assistant panel itself, with a SCRIPTED provider ------------------------------------
    #
    # No network and no key: the provider says exactly what the script says, so what is measured is
    # everything AROUND a model -- Send freezing the turn, the tool loop on its worker thread, the
    # real host, the preview card and its real buttons, and the note that goes to the next message.

    def _ai_panel(self):
        dock = self._window._plugin_panels.get("AI Assistant")
        if dock is None:
            logger.error("OPENCHEM_DRIVE: the AI Assistant plugin is not loaded")
            return None
        return dock.widget()

    def _do_ai_send(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_send", "text": "...", "script": [{"tool": "run_calculator", "input": {...}}, {"text": "reply"}]}`
        -- type a message into the assistant and press its REAL Send, with a provider that follows `script`.

        Each `{"tool": name, "input": {...}}` entry is one tool call the model makes; each `{"text": "..."}`
        is a reply that ends the turn. What the tools answered is kept for `ai_expect`. Give it `after_ms`:
        the loop runs on a worker thread.

        **`"live": {"provider": "ollama", "model": "qwen2.5:14b"}` REPLACES THE SCRIPT WITH A REAL MODEL** (no `script`): the panel's own provider of that name
        answers, with the model named here and not the one in the plugin's stored settings (so nothing is written), and every request and reply is recorded the way
        the scripted provider's are, so `ai_expect` reads what the tools returned to it. What the model did, which tools it called and what it said, is logged for the
        run's report. A live model is not deterministic: a script that asserts on one is reporting what THAT model did, which is the point of it.
        """
        import sys

        panel = self._ai_panel()
        if panel is None:
            return
        if step.get("live"):
            self._do_ai_send_live(panel, step)
            return
        module = sys.modules[type(panel).__module__]
        responses = []
        calls = []
        for index, item in enumerate(step["script"]):
            if "tool" in item:
                calls.append(module.ToolCall(id=f"drive-{index}", name=item["tool"], input=dict(item.get("input") or {})))
            else:
                if calls:
                    responses.append(module.AIResponse(text="", tool_calls=calls, stop_reason="tool_use"))
                    calls = []
                responses.append(module.AIResponse(text=str(item["text"])))
        if calls:
            responses.append(module.AIResponse(text="", tool_calls=calls, stop_reason="tool_use"))
            responses.append(module.AIResponse(text=""))

        class _Scripted(module.AIProvider):
            provider_id = "scripted"
            default_model = "scripted"
            requires_api_key = False
            supports_tools = True

            def __init__(self) -> None:
                self.requests = []

            def complete(self, request, tools=None):
                raise AssertionError("the panel must call stream()")

            def stream(self, request, on_chunk, tools=None):
                self.requests.append((request, [tool.name for tool in tools] if tools else []))
                response = responses.pop(0) if responses else module.AIResponse(text="(script exhausted)")
                if response.text:
                    on_chunk(response.text)
                return response

        provider = _Scripted()
        panel._providers["scripted"] = provider
        if panel._provider_combo.findText("scripted") < 0:
            panel._provider_combo.addItem("scripted")
        panel._provider_combo.setCurrentText("scripted")
        self._window.reveal_panel("AI Assistant")
        self._ai_provider = provider
        panel._input.setPlainText(str(step["text"]))
        panel._send_button.click()

    def _do_ai_send_live(self, panel, step: dict[str, Any]) -> None:
        """The `live` half of `ai_send`: the panel's real provider, recorded, with the model the step names."""
        from types import SimpleNamespace

        live = dict(step["live"])
        name = str(live["provider"])
        model = str(live.get("model") or "")
        provider = panel._providers.get(name)
        if provider is None:
            logger.error("OPENCHEM_DRIVE: ai_send live -- the assistant has no provider %r (it has %s)", name, sorted(panel._providers))
            return
        recorded: list = []
        original = getattr(provider, "_drive_original_stream", None) or provider.stream
        provider._drive_original_stream = original

        def recording(request, on_chunk, tools=None):
            if model:
                request.model = model
            recorded.append((request, [tool.name for tool in tools] if tools else []))
            capture = os.environ.get("OPENCHEM_DRIVE_CAPTURE")
            if capture and len(recorded) == 1:
                # The first request exactly as the provider is handed it, so a slow or runaway reply can be replayed against the server outside the application, under other settings.
                Path(capture).write_text(json.dumps({
                    "model": request.model, "system_context": request.system_context,
                    "messages": [{"role": m.role, "content": m.content} for m in request.messages],
                    "tools": [{"name": tool.name, "description": tool.description, "input_schema": tool.input_schema} for tool in (tools or [])],
                }), encoding="utf-8")
            # What the tools just told the model (the messages after its last turn), so a report shows how it was answered, not only what it asked.
            for message in request.messages[-3:]:
                if message.role == "tool":
                    logger.warning("OPENCHEM_DRIVE: live tool result to the model: %s", message.content[:700])
            response = original(request, on_chunk, tools)
            logger.warning(
                "OPENCHEM_DRIVE: live %s/%s reply: tools=%s stop=%s text=%r",
                name, request.model, [call.name for call in response.tool_calls], response.stop_reason, (response.text or "")[:2000],
            )
            for call in response.tool_calls:
                logger.warning("OPENCHEM_DRIVE: live tool call %s %s", call.name, call.input)
            return response

        provider.stream = recording
        panel._provider_combo.setCurrentText(name)
        self._window.reveal_panel("AI Assistant")
        self._ai_provider = SimpleNamespace(requests=recorded)
        panel._input.setPlainText(str(step["text"]))
        panel._send_button.click()

    def _do_ai_wait(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_wait", "timeout_ms": 400000, "quiet_ms": 1500, "after_ms": 500}` -- hold the script until the assistant has finished its turn: its Send button
        is enabled again, steadily for `quiet_ms`.

        **REPLACES A GUESSED `after_ms` AFTER A LIVE `ai_send`.** A real model's reply takes anywhere from seconds to minutes (a 14B local model: 10 s to 3 min), and the
        next `ai_send` pressed while the loop is still running meets a disabled Send button and is lost. Giving up is an ERROR, which fails the run, never a silent move on.
        """
        import time

        panel = self._ai_panel()
        if panel is None:
            return
        self._ai_wait = {
            "panel": panel, "started": time.monotonic(), "deadline": time.monotonic() + int(step.get("timeout_ms", 400000)) / 1000.0,
            "quiet": int(step.get("quiet_ms", 1500)) / 1000.0, "quiet_since": None, "after_ms": int(step.get("after_ms", 500)),
        }
        self._hold_chain = True
        self._poll_ai_wait()

    def _poll_ai_wait(self) -> None:
        import time

        wait = self._ai_wait
        busy = not wait["panel"]._send_button.isEnabled()
        now = time.monotonic()
        if busy:
            wait["quiet_since"] = None
        elif wait["quiet_since"] is None:
            wait["quiet_since"] = now
        timed_out = now >= wait["deadline"]
        if timed_out or (wait["quiet_since"] is not None and now - wait["quiet_since"] >= wait["quiet"]):
            logger.warning(
                "OPENCHEM_DRIVE: ai_wait idle after %.1f s; the application checked the reply and found %s (approval cards showing: %d)",
                now - wait["started"], list(getattr(wait["panel"], "reply_findings", [])), wait["panel"].approvals_waiting(),
            )
            if timed_out and busy:
                logger.error("OPENCHEM_DRIVE: ai_wait gave up after %.0f s with the assistant still working", now - wait["started"])
            QTimer.singleShot(wait["after_ms"], self._window, self._run_next)
            return
        QTimer.singleShot(500, self._window, self._poll_ai_wait)

    def _do_ai_card(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_card", "action": "approve" | "cancel" | "open" | "dismiss", "card": "score"}` -- press a REAL button on the
        first preview card the assistant is showing; `"card": "score"` means a score the assistant PROPOSED, whose Approve is the only way it is saved, and
        `"card": "synthesis"` a search for synthesis routes it asked for, whose Approve is the only way the planner is asked (the regulatory gate speaks first),
        and `"card": "running"` with `"action": "stop"` the Stop job button of an ORCA job a person approved and that is running."""
        panel = self._ai_panel()
        if panel is None:
            return
        action = str(step["action"])
        if step.get("card") == "running":
            cards = list(panel._running_cards.values())
            if not cards or action != "stop":
                logger.error("OPENCHEM_DRIVE: ai_card running %s -- no such card is showing", action)
                return
            cards[0].stop_button.click()
            return
        if step.get("card") == "synthesis":
            cards = list(panel._synthesis_cards.values())
            button = None
            if cards and action in ("approve", "cancel"):
                button = cards[0].approve_button if action == "approve" else cards[0].cancel_button
            if button is None:
                logger.error("OPENCHEM_DRIVE: ai_card synthesis %s -- no such card is showing", action)
                return
            button.click()
            return
        if step.get("card") == "score":
            cards = list(panel._score_cards.values())
            button = None
            if cards and action in ("approve", "cancel"):
                button = cards[0].approve_button if action == "approve" else cards[0].cancel_button
            if button is None:
                logger.error("OPENCHEM_DRIVE: ai_card score %s -- no such card is showing", action)
                return
            button.click()
            return
        if action in ("approve", "cancel"):
            cards = list(panel._cards.values())
            button = None
            if cards:
                button = cards[0].approve_button if action == "approve" else cards[0].cancel_button
        else:
            cards = list(panel._service_cards.values())
            button = None
            if cards:
                button = cards[0].open_button if action == "open" else cards[0].dismiss_button
        if button is None:
            logger.error("OPENCHEM_DRIVE: ai_card %s -- no such card is showing", action)
            return
        button.click()

    def _do_ai_expect(self, step: dict[str, Any]) -> None:
        """`{"do": "ai_expect", "tag": "x", "expect": {...}}` -- what the assistant panel shows, asserted.

        Keys: `ledger_contains` (substrings, each in some ledger row), `ledger_rows` (exact count),
        `pending` (preview cards waiting), `running_cards` (Stop job cards showing), `service_previews` (service cards showing), `tool_results_contain`
        (substrings of what the tools returned to the model), `tool_results_exclude` (substrings that
        must NOT be in anything a tool returned: a person's free text that was never to leave), `tools_offered` (names the provider was
        given on its first request), `transcript_contains`, `notes` (how many previews' outcomes wait for
        the next message), `send_enabled`, `panel_visible` (a dock's objectName that must be showing), `score_proposals` (proposed-score cards waiting),
        `scores_stored` (scores in the project), `scores_owner` (the owners stored, in order), `sent_contains` (substrings of everything sent to the
        provider, notes included), `synthesis_requests` (synthesis-search cards waiting), `findings` (the kinds the reply check has said so far, in order) and `notes_contain` / `notes_exclude` (substrings of the
        notes held for the model's next message).
        """
        panel = self._ai_panel()
        expect = dict(step.get("expect") or {})
        tag = str(step.get("tag", ""))
        problems: list[str] = []
        if panel is None:
            problems.append("no assistant panel")
        else:
            ledger = panel.ledger_lines()
            for needle in expect.get("ledger_contains", []):
                if not any(needle in line for line in ledger):
                    problems.append(f"no ledger row contains {needle!r} (rows: {ledger})")
            if "ledger_rows" in expect and len(ledger) != expect["ledger_rows"]:
                problems.append(f"{len(ledger)} ledger rows, wanted {expect['ledger_rows']}")
            if "running_cards" in expect and len(panel.running_run_ids()) != expect["running_cards"]:
                problems.append(f"{len(panel.running_run_ids())} running card(s), wanted {expect['running_cards']}")
            if "pending" in expect and len(panel.pending_run_ids()) != expect["pending"]:
                problems.append(f"{len(panel.pending_run_ids())} previews waiting, wanted {expect['pending']}")
            if "service_previews" in expect and len(panel.service_preview_keys()) != expect["service_previews"]:
                problems.append(f"{len(panel.service_preview_keys())} service previews, wanted {expect['service_previews']}")
            if "notes" in expect and len(panel._notes) != expect["notes"]:
                problems.append(f"{len(panel._notes)} notes waiting, wanted {expect['notes']}")
            if "send_enabled" in expect and panel._send_button.isEnabled() != bool(expect["send_enabled"]):
                problems.append(f"send enabled is {panel._send_button.isEnabled()}")
            transcript = panel._transcript.toPlainText()
            for needle in expect.get("transcript_contains", []):
                if needle not in transcript:
                    problems.append(f"the transcript lacks {needle!r}")
            provider = getattr(self, "_ai_provider", None)
            seen = "\n".join(
                message.content for request, _tools in (provider.requests if provider else [])
                for message in request.messages if message.role == "tool"
            )
            for needle in expect.get("tool_results_contain", []):
                if needle not in seen:
                    problems.append(f"no tool result contained {needle!r}")
            for needle in expect.get("tool_results_exclude", []):
                if needle in seen:
                    problems.append(f"a tool result contained {needle!r}, which must never be sent")
            if "tools_offered" in expect:
                offered = provider.requests[0][1] if provider and provider.requests else []
                missing = [name for name in expect["tools_offered"] if name not in offered]
                if missing:
                    problems.append(f"tools not offered: {missing} (offered {offered})")
            if "findings" in expect and list(panel.reply_findings) != list(expect["findings"]):
                problems.append(f"the reply check found {panel.reply_findings}, wanted {list(expect['findings'])}")
            if "score_proposals" in expect and len(panel.pending_score_ids()) != expect["score_proposals"]:
                problems.append(f"{len(panel.pending_score_ids())} proposed scores waiting, wanted {expect['score_proposals']}")
            stored_scores = self._window._services.score_service.store.definitions()
            if "scores_stored" in expect and len(stored_scores) != expect["scores_stored"]:
                problems.append(f"{len(stored_scores)} scores stored, wanted {expect['scores_stored']}")
            if "scores_owner" in expect and [d.owner for d in stored_scores] != list(expect["scores_owner"]):
                problems.append(f"the stored scores' owners are {[d.owner for d in stored_scores]}, wanted {list(expect['scores_owner'])}")
            sent = "\n".join(message.content for request, _tools in (provider.requests if provider else []) for message in request.messages)
            for needle in expect.get("sent_contains", []):
                if needle not in sent:
                    problems.append(f"nothing sent to the provider contained {needle!r}")
            if "synthesis_requests" in expect and len(panel.pending_synthesis_keys()) != expect["synthesis_requests"]:
                problems.append(f"{len(panel.pending_synthesis_keys())} synthesis requests waiting, wanted {expect['synthesis_requests']}")
            held = "\n".join(panel._notes)
            for needle in expect.get("notes_contain", []):
                if needle not in held:
                    problems.append(f"no held note contains {needle!r}")
            for needle in expect.get("notes_exclude", []):
                if needle in held:
                    problems.append(f"a held note contains {needle!r}, which must never be sent")
            if "panel_visible" in expect:
                dock = self._dock(str(expect["panel_visible"]))
                if dock is None or not dock.isVisible():
                    problems.append(f"{expect['panel_visible']} is not showing")
        if self._record_assertion("ai_expect", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT ai ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT ai FAILED[%s] -- %s", tag, "; ".join(problems)[:900])

    def _do_wait(self, step: dict[str, Any]) -> None:
        """Nothing; the pause is `after_ms`. Present so a script can say
        it is waiting rather than hiding it in the previous step."""

    def _do_color_scheme(self, step: dict[str, Any]) -> None:
        """`{"do": "color_scheme", "scheme": "dark"}` -- ask Qt for the light or the dark scheme.

        For a check of what a widget that borrows the palette looks like in both, without
        touching the OS setting or any stored preference: it is Qt's own override for this
        process and ends with it. `"scheme": "unknown"` hands the choice back to the system.
        """
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QGuiApplication

        scheme = {"dark": Qt.ColorScheme.Dark, "light": Qt.ColorScheme.Light}.get(
            str(step.get("scheme", "")), Qt.ColorScheme.Unknown
        )
        QGuiApplication.styleHints().setColorScheme(scheme)
        logger.warning("OPENCHEM_DRIVE: colour scheme set to %s", scheme.name)

    def _do_appearance(self, step: dict[str, Any]) -> None:
        """`{"do": "appearance", "choice": "dark", "via": "menu"}` -- choose the colour scheme through a REAL control.

        `choice` is `system`, `light` or `dark`. `via` is `menu` (View > Theme, the real checkable action) or
        `settings` (the combo of the open Settings dialog, so a `dialog` step with `"section": "appearance"` comes
        first). Nothing is applied here beyond what the control does: the stored choice is written, and the service
        reacts, exactly as for a person. Read what it did in a LATER step (`appearance_report`), because the look
        settles a few milliseconds after the write.
        """
        from PySide6.QtWidgets import QComboBox

        from openchem.domain.appearance import Appearance

        choice = str(step.get("choice", ""))
        try:
            mode = Appearance[choice.upper()]
        except KeyError:
            logger.error("OPENCHEM_DRIVE: appearance -- %r is not system, light or dark", choice)
            return
        via = str(step.get("via", "menu"))
        if via == "menu":
            action = self._window._theme_actions.get(int(mode))
            if action is None:
                logger.error("OPENCHEM_DRIVE: appearance -- the View > Theme menu has no %s entry", choice)
                return
            action.trigger()
        elif via == "settings":
            dialog = getattr(self, "_dialog", None)
            combo = None if dialog is None else dialog.findChild(QComboBox, "appearanceChoice")
            if combo is None:
                logger.error("OPENCHEM_DRIVE: appearance -- no open Settings dialog with an appearance combo")
                return
            combo.setCurrentIndex(combo.findData(int(mode)))
        else:
            logger.error("OPENCHEM_DRIVE: appearance -- via must be menu or settings, not %r", via)
            return
        logger.warning("OPENCHEM_DRIVE: appearance %s chosen via %s", choice, via)

    def _do_appearance_report(self, step: dict[str, Any]) -> None:
        """`{"do": "appearance_report", "tag": "x", "expect": {...}}` -- the look on screen, and in each page.

        Reads the application's palette (what is DRAWN), the service's settled look, the stored choice, the checked
        View > Theme entry and, if one is open, the Settings combo, and then asks each embedded page for its own
        state. `expect` takes

            "effective"     "light" | "dark" -- the settled look, which must agree with the window colour
            "choice"        "system" | "light" | "dark" -- the stored choice, the menu's checked entry and the combo
            "editor_style"  true | false -- the editor page holds the dark stylesheet
            "viewer3d"      "light" | "dark" -- the 3D page's own idea of the look
            "macromolecule" "light" | "dark" -- the Mol* page's colour scheme (only if its view is built)

        The page reads are asynchronous and are judged when they arrive, so give this step an `after_ms`.
        """
        from PySide6.QtGui import QPalette
        from PySide6.QtWidgets import QApplication, QComboBox

        from openchem.app.settings import APPEARANCE
        from openchem.domain.appearance import Appearance, appearance_from_stored
        from openchem.ui import theme

        tag = str(step.get("tag", ""))
        expect = dict(step.get("expect") or {})
        window = self._window
        problems: list[str] = []

        lightness = QApplication.palette().color(QPalette.ColorRole.Window).lightnessF()
        drawn = "dark" if lightness < 0.5 else "light"
        service = getattr(QApplication.instance(), "_appearance", None)
        settled = None if service is None else service.effective().name.lower()
        stored = appearance_from_stored(window._settings.preference(APPEARANCE)).name.lower()
        checked = [Appearance(m).name.lower() for m, action in window._theme_actions.items() if action.isChecked()]
        dialog = getattr(self, "_dialog", None)
        combo = None if dialog is None else dialog.findChild(QComboBox, "appearanceChoice")
        combo_choice = None if combo is None else Appearance(int(combo.currentData())).name.lower()
        logger.warning(
            "OPENCHEM_DRIVE: appearance_report[%s]: window colour %.2f (%s), settled=%s, theme=%s, stored=%s, "
            "menu checked=%s, combo=%s",
            tag, lightness, drawn, settled, theme.effective().name.lower(), stored, checked, combo_choice,
        )
        if "effective" in expect:
            wanted = str(expect["effective"])
            for name, value in (("palette", drawn), ("service", settled), ("theme", theme.effective().name.lower())):
                if value != wanted:
                    problems.append(f"{name} says {value!r}, wanted {wanted!r}")
        if "choice" in expect:
            wanted = str(expect["choice"])
            if stored != wanted:
                problems.append(f"stored choice {stored!r}, wanted {wanted!r}")
            if checked != [wanted]:
                problems.append(f"menu checked {checked!r}, wanted {[wanted]!r}")
            if combo_choice not in (None, wanted):
                problems.append(f"settings combo {combo_choice!r}, wanted {wanted!r}")

        pages: list[tuple[str, str, object, object]] = []
        if "editor_style" in expect:
            pages.append((
                "editor_style", "(document.getElementById('openchem-appearance') || {textContent: ''}).textContent.length > 0",
                window._editor._backend._page, bool(expect["editor_style"]),
            ))
        if "viewer3d" in expect:
            pages.append((
                "viewer3d", "document.documentElement.getAttribute('data-look')",
                window._viewer3d._backend._page, str(expect["viewer3d"]),
            ))
        if "macromolecule" in expect:
            backend = window._macromolecule_viewer
            if backend.is_built:
                pages.append((
                    "macromolecule", "document.documentElement.style.colorScheme", backend._page, str(expect["macromolecule"]),
                ))
            else:
                problems.append("the macromolecule view is not built, so it cannot be asked")

        def finish() -> None:
            if self._record_assertion("appearance_report", tag, not problems, "; ".join(problems) or "as expected"):
                logger.warning("OPENCHEM_DRIVE: EXPECT appearance ok[%s]", tag)
            else:
                logger.error("OPENCHEM_DRIVE: EXPECT appearance FAILED[%s] -- %s", tag, "; ".join(problems)[:900])

        if not pages:
            finish()
            return
        waiting = {"left": len(pages)}

        def reader(name: str, wanted: object):
            def got(value: object) -> None:
                logger.warning("OPENCHEM_DRIVE: appearance_report[%s]: page %s reads %r", tag, name, value)
                if value != wanted:
                    problems.append(f"page {name} reads {value!r}, wanted {wanted!r}")
                waiting["left"] -= 1
                if waiting["left"] == 0:
                    finish()

            return got

        for name, script, page, wanted in pages:
            page.runJavaScript(script, reader(name, wanted))

    def _do_reader_filter(self, step: dict[str, Any]) -> None:
        """`{"do": "reader_filter", "text": "Donors"}` -- type into the docked reader's fact filter.

        The REAL box's own state (`set_filter_state`, what a restore uses): a filter expands
        the sections it matches in, which is how a shot of "All results" gets a collapsed
        section's rows on screen. An empty text clears it.
        """
        self._window._results_view._view.set_filter_state(str(step.get("text", "")), True)
        logger.warning("OPENCHEM_DRIVE: reader fact filter set to %r", step.get("text", ""))

    def _do_stage_report(self, step: dict[str, Any]) -> None:
        """`{"do": "stage_report", "tag": "x", "expect": {...}}` -- the support-stage stars on screen.

        Reads the WIDGETS, not the registry: every Properties row's star (its fill, hidden or
        not, and whether its tooltip carries the calculator's own reason) and the Results
        reader's (the one beside "Showing" and how many rows carry one). `expect` takes

            "rows"          {calculator_id: "full" | "half" | "empty" | None}
            "reason_in_tooltip"  [calculator_id, ...] whose tooltip must hold its support_reason
            "reader_header" "full" | "half" | "empty" | None -- the star beside "Showing"
            "reader_rows"   how many fact rows of the reader carry a star ("reader_rows_at_least": a floor)
        """
        from openchem.ui.widgets.stage_marker import StageMarker

        tag = str(step.get("tag", ""))
        expect = dict(step.get("expect") or {})
        window = self._window
        panel = window._property_panel
        registry = window._services.calculator_registry
        problems: list[str] = []

        def shown(widget):
            marker = None if widget.isHidden() else widget.marker()
            return None if marker is None else marker.fill.value

        rows = {cid: shown(widget) for cid, widget in panel._calculator_stage_markers.items()}
        marked = {cid: fill for cid, fill in rows.items() if fill is not None}
        reader = window._results_view
        header = shown(reader.stage_marker())
        row_stars = [
            m for m in reader.findChildren(StageMarker) if m is not reader.stage_marker() and not m.isHidden()
        ]
        logger.warning(
            "OPENCHEM_DRIVE: stage_report[%s]: %d of %d Properties rows carry a star %s; reader header=%s, reader rows=%d",
            tag, len(marked), len(rows), marked, header, len(row_stars),
        )
        for cid, wanted in dict(expect.get("rows") or {}).items():
            if rows.get(cid, "missing") != wanted:
                problems.append(f"row {cid}: star {rows.get(cid, 'missing')!r}, wanted {wanted!r}")
        for cid in expect.get("reason_in_tooltip") or ():
            widget = panel._calculator_stage_markers.get(cid)
            reason = registry.get(cid).support.support_reason
            if widget is None or not reason or reason not in widget.toolTip():
                problems.append(f"row {cid}: tooltip does not carry its reason")
        if "reader_header" in expect and header != expect["reader_header"]:
            problems.append(f"reader header star {header!r}, wanted {expect['reader_header']!r}")
        if "reader_rows" in expect and len(row_stars) != int(expect["reader_rows"]):
            problems.append(f"reader rows with a star: {len(row_stars)}, wanted {expect['reader_rows']}")
        if "reader_rows_at_least" in expect and len(row_stars) < int(expect["reader_rows_at_least"]):
            problems.append(f"reader rows with a star: {len(row_stars)}, wanted at least {expect['reader_rows_at_least']}")
        if self._record_assertion("stage_report", tag, not problems, "; ".join(problems) or "as expected"):
            logger.warning("OPENCHEM_DRIVE: EXPECT stage ok[%s]", tag)
        else:
            logger.error("OPENCHEM_DRIVE: EXPECT stage FAILED[%s] -- %s", tag, "; ".join(problems)[:900])

    # -- resource census probes (`drive_probes`; `tools/perf_census.py`) -----
    #
    # Off unless a script names one, imported lazily, and none of them starts
    # anything that outlives its own stop step except what that step says.

    def _do_mark(self, step: dict[str, Any]) -> None:
        """`{"do": "mark", "name": "iter-10"}` -- a wall-clock stamp, so the external
        sampler's time series can be cut at the checkpoint a script reached
        (the sampler cannot see iterations, only seconds)."""
        import time

        entry = {"name": str(step.get("name", "")), "epoch": time.time()}
        self._measurements.setdefault("marks", []).append(entry)
        logger.warning("OPENCHEM_DRIVE: mark %s epoch=%.3f", entry["name"], entry["epoch"])

    def _do_object_census(self, step: dict[str, Any]) -> None:
        """`{"do": "object_census", "tag": "after-10", "collect": true}` -- what is
        alive now, by class, and every active Python-visible QTimer. At CHECKPOINTS
        only: it walks every object the collector tracks (see `drive_probes`)."""
        from openchem.app import drive_probes

        tag = str(step.get("tag", "census"))
        result = drive_probes.object_census(collect=bool(step.get("collect", True)))
        self._measurements[f"object_census[{tag}]"] = result
        logger.warning(
            "OPENCHEM_DRIVE: object_census[%s] widgets=%d qobject_wrappers=%d timers_active=%d scan_ms=%s",
            tag, result["widget_total"], result["qobject_wrappers_total"],
            result["timers_active"], result["scan_ms"],
        )

    def _do_loop_lag(self, step: dict[str, Any]) -> None:
        """`{"do": "loop_lag", "action": "start"|"stop", "tag": "x", "interval_ms": 10}`
        -- a heartbeat over whatever the steps between start and stop do. It is a
        repeating timer itself, so never in an idle-CPU arm."""
        from openchem.app import drive_probes

        tag = str(step.get("tag", "loop_lag"))
        probes = self.__dict__.setdefault("_heartbeats", {})
        if str(step.get("action", "start")) == "start":
            probe = drive_probes.HeartbeatProbe(int(step.get("interval_ms", 10)))
            probes[tag] = probe
            probe.start()
            return
        probe = probes.pop(tag, None)
        if probe is None:
            logger.error("OPENCHEM_DRIVE: loop_lag stop[%s] without a start", tag)
            return
        result = probe.stop()
        self._measurements[f"loop_lag[{tag}]"] = result
        logger.warning("OPENCHEM_DRIVE: loop_lag[%s] %s", tag, json.dumps(result))

    def _do_tracemalloc(self, step: dict[str, Any]) -> None:
        """`{"do": "tracemalloc", "action": "start"|"diff"|"stop", "tag": "x"}` --
        Python allocations in `openchem` since `start`. A diagnostic arm: it slows
        everything, and native allocations are invisible to it."""
        from openchem.app import drive_probes

        probe = self.__dict__.setdefault("_allocation_probe", drive_probes.AllocationProbe())
        action = str(step.get("action", "diff"))
        if action == "start":
            probe.start(int(step.get("frames", 8)))
        elif action == "stop":
            probe.stop()
        else:
            tag = str(step.get("tag", "tracemalloc"))
            self._measurements[f"tracemalloc[{tag}]"] = probe.diff(int(step.get("limit", 20)))
            logger.warning("OPENCHEM_DRIVE: tracemalloc[%s] recorded", tag)

    def _do_pka_worker_report(self, step: dict[str, Any]) -> None:
        """`{"do": "pka_worker_report", "tag": "x"}` -- the pKa predictor's persistent
        sidecar: its state, the pid of the process we started, how many sidecars have
        been spawned and requests served, and the last startup and prediction times.
        Reads without creating a worker, so the report does not change the run."""
        from openchem.chem import pka_worker

        tag = str(step.get("tag", "pka_worker"))
        snapshot = pka_worker.worker_snapshot() or {"state": "no worker created"}
        self._measurements[f"pka_worker[{tag}]"] = snapshot
        logger.warning("OPENCHEM_DRIVE: pka_worker[%s] %s", tag, json.dumps(snapshot))

    def _do_cache_probe(self, step: dict[str, Any]) -> None:
        """`{"do": "cache_probe", "tag": "x", "paths": ["_services.result_store._items"]}`
        -- the size of named containers, reached by attribute path from the window.
        Only for caches the static survey flagged; not an object inspector."""
        from openchem.app import drive_probes

        out: dict[str, Any] = {}
        for path in step.get("paths") or []:
            try:
                out[str(path)] = drive_probes.cache_size(
                    drive_probes.resolve_attribute_path(self._window, str(path))
                )
            except AttributeError as exc:
                out[str(path)] = {"error": str(exc)}
        tag = str(step.get("tag", "cache_probe"))
        self._measurements[f"cache_probe[{tag}]"] = out
        logger.warning("OPENCHEM_DRIVE: cache_probe[%s] %s", tag, json.dumps(out))

    def _do_panel_cycle(self, step: dict[str, Any]) -> None:
        """`{"do": "panel_cycle", "settle_ms": 3000, "sample_ms": 17000}` -- show each
        right-hand dock in turn and idle on it, WITHOUT blocking the event loop
        (a handler that pumped events would change what idle means), stamping
        `panel:<id>:start` and `panel:<id>:sample` marks so the external sampler
        can split each stay into its transition spike and its steady state.

        The dock set is enumerated HERE, from the window, and recorded -- a panel
        added or removed shows up as a different list rather than a silently
        missing row. `"expect"` (a count) fails the run when the list differs.
        """
        from PySide6.QtWidgets import QDockWidget

        window = self._window
        right = Qt.DockWidgetArea.RightDockWidgetArea
        ids = [
            dock.objectName() for dock in window.findChildren(QDockWidget)
            if dock.objectName() and window.dockWidgetArea(dock) == right
        ]
        self._measurements["panel_cycle_ids"] = ids
        expected = step.get("expect")
        if expected is not None and not self._record_assertion(
            "panel_cycle", "ids", len(ids) == int(expected), f"{len(ids)} right-hand docks: {ids}"
        ):
            logger.error("OPENCHEM_DRIVE: EXPECT panel_cycle FAILED -- %d docks, wanted %s", len(ids), expected)
        settle = int(step.get("settle_ms", 3000))
        sample = int(step.get("sample_ms", 17000))
        self._cycle = {"ids": ids, "index": 0, "phase": "start", "settle": settle, "sample": sample}
        # The next scripted step waits for the whole cycle.
        self._defer_ms = len(ids) * (settle + sample) + 500
        self._cycle_step()

    def _cycle_step(self) -> None:
        cycle = getattr(self, "_cycle", None)
        if not cycle:
            return
        if cycle["index"] >= len(cycle["ids"]):
            self._do_mark({"name": "panel:end"})
            self._cycle = None
            return
        panel_id = cycle["ids"][cycle["index"]]
        if cycle["phase"] == "start":
            self._window._on_panel_chosen(panel_id)
            self._do_mark({"name": f"panel:{panel_id}:start"})
            cycle["phase"] = "sample"
            QTimer.singleShot(cycle["settle"], self._window, self._cycle_step)
        else:
            self._do_mark({"name": f"panel:{panel_id}:sample"})
            cycle["phase"] = "start"
            cycle["index"] += 1
            QTimer.singleShot(cycle["sample"], self._window, self._cycle_step)

    def _do_close_windows(self, step: dict[str, Any]) -> None:
        """`{"do": "close_windows", "which": ["inspector", "lewis"]}` -- close the
        window a step opened and drop the driver's reference, the way a person
        closing it would. `close()` only: whether the app then DELETES the dialog
        is what a lifecycle scenario exists to find out."""
        for name in step.get("which") or []:
            attribute = {"inspector": "_inspector", "lewis": "_lewis", "dialog": "_dialog"}.get(str(name))
            if attribute is None:
                logger.error("OPENCHEM_DRIVE: close_windows: unknown window %r", name)
                continue
            target = getattr(self, attribute, None)
            if attribute == "_inspector":
                self._dispose_driver_inspector()
                continue
            if target is not None:
                target.close()
            setattr(self, attribute, None)

    def _do_call_window(self, step: dict[str, Any]) -> None:
        """`{"do": "call_window", "method": "show_settings", "close_after_ms": 800}` --
        run the window's OWN method for a dialog, and close the modal it opens.

        **WHY THIS EXISTS: THE HARNESS-BUILT DIALOG IS NOT THE APP'S DIALOG.** The
        census's first Calculator Inspector loop reported +150 MiB per open; the real
        path (`PropertyPanel._open_inspector`) sets `WA_DeleteOnClose`, the `inspect`
        step builds its own dialog without it. The number described the harness. A
        lifecycle measurement has to go through the code a person's click reaches.

        The method may `exec()`. A closer is scheduled FIRST, on the window, so the
        nested event loop it spins ends; the usual rule against calling `exec()` in a
        step is about a modal nobody closes.
        """
        method = getattr(self._window, str(step["method"]), None)
        if method is None:
            logger.error("OPENCHEM_DRIVE: call_window: no method %r", step["method"])
            return
        close_after = int(step.get("close_after_ms", 800))
        QTimer.singleShot(close_after, self._window, self._close_active_modal)
        if step.get("census_tag"):
            # A census while the modal is UP: proof the method opened what it should,
            # since a loop that opened nothing reads exactly like a loop with no leak.
            self._during_tag = str(step["census_tag"])
            QTimer.singleShot(close_after // 2, self._window, self._census_during)
        method(*(step.get("args") or []))

    def _census_during(self) -> None:
        self._do_object_census({"tag": self._during_tag, "collect": False})

    def _close_active_modal(self) -> None:
        from PySide6.QtWidgets import QApplication, QDialog

        modal = QApplication.activeModalWidget()
        if modal is None:
            logger.error("OPENCHEM_DRIVE: call_window: no modal was open to close")
        elif isinstance(modal, QDialog):
            modal.reject()
        else:
            modal.close()

    def _do_close_inspectors(self, step: dict[str, Any]) -> None:
        """`{"do": "close_inspectors"}` -- close every Calculator Inspector the Properties
        panel opened through its real reveal path (they delete themselves on close)."""
        for ref in list(self._window._property_panel._inspector_windows.values()):
            window = ref()
            if window is not None:
                window.close()

    def _do_profile(self, step: dict[str, Any]) -> None:
        """`{"do": "profile", "action": "start"|"stop", "tag": "x", "limit": 40}` -- cProfile of
        the GUI thread between the two steps, logged as `openchem` functions by cumulative time.
        It slows what it measures, so read proportions, not seconds (the same rule as
        `edit_burst`'s `profile`)."""
        import cProfile
        import io
        import pstats

        if str(step.get("action", "start")) == "start":
            profiler = cProfile.Profile()
            self.__dict__["_gui_profiler"] = profiler
            profiler.enable()
            return
        profiler = self.__dict__.pop("_gui_profiler", None)
        if profiler is None:
            logger.error("OPENCHEM_DRIVE: profile stop without a start")
            return
        profiler.disable()
        out = io.StringIO()
        pstats.Stats(profiler, stream=out).sort_stats("cumulative").print_stats("openchem", int(step.get("limit", 40)))
        logger.warning("OPENCHEM_DRIVE: profile[%s] by cumulative time\n%s", step.get("tag", ""), out.getvalue())

    def _do_stack_watchdog(self, step: dict[str, Any]) -> None:
        """`{"do": "stack_watchdog", "action": "start", "seconds": 3, "tag": "viewer"}` ... `"action": "stop"`
        -- while armed, every `seconds` of the process being unable to return to this
        timer, every thread's Python stack is appended to `<report>.stacks.txt` (via
        `faulthandler`, which runs on its own thread and so still fires when the GUI
        thread is blocked). A freeze that a heartbeat can only SIZE gets a stack that
        NAMES the call it is stuck in; when the GUI thread is inside native code the
        innermost Python frame is the last thing Python knew about.

        It does not fire on a healthy loop: `dump_traceback_later` is re-armed by a
        QTimer, so only a gap longer than `seconds` lets it expire."""
        import faulthandler

        if str(step.get("action", "start")) == "stop":
            timer = self.__dict__.pop("_stack_timer", None)
            if timer is not None:
                timer.stop()
            faulthandler.cancel_dump_traceback_later()
            return
        seconds = float(step.get("seconds", 3.0))
        path = (self._report_path or Path("drive")).with_suffix(".stacks.txt")
        handle = self.__dict__.setdefault("_stack_file", open(path, "a", encoding="utf-8"))
        handle.write(f"\n===== watchdog armed: {step.get('tag', '')} (every {seconds} s) =====\n")
        handle.flush()
        self._stack_seconds = seconds
        timer = QTimer()
        timer.setInterval(int(seconds * 250))
        timer.timeout.connect(self._rearm_stack_watchdog)
        self._stack_timer = timer
        self._rearm_stack_watchdog()
        timer.start()

    def _rearm_stack_watchdog(self) -> None:
        import faulthandler

        faulthandler.cancel_dump_traceback_later()
        faulthandler.dump_traceback_later(self._stack_seconds, repeat=False, file=self._stack_file)

    def _do_wait_web_loaded(self, step: dict[str, Any]) -> None:
        """`{"do": "wait_web_loaded", "quiet_ms": 3000, "timeout_ms": 120000, "after_ms": 5000}` --
        hold the script until every `QWebEngineView` under the window reports its page not
        loading, steadily for `quiet_ms`. Replaces a fixed start-up wait: a census phase
        read while the pages are still loading measures the load, not the phase (S5's
        multi-second stalls could not be attributed because of exactly that).

        The result is recorded as `web_loaded`: how long it took, how many views, and
        whether it gave up. A page that is not loading is not the same as an app that is
        finished (Ketcher initialises after its page is up), which is why the caller adds
        `after_ms`."""
        import time

        self._web_wait = {
            "started": time.monotonic(), "deadline": time.monotonic() + int(step.get("timeout_ms", 120000)) / 1000.0,
            "quiet": int(step.get("quiet_ms", 3000)) / 1000.0, "quiet_since": None,
            "after_ms": int(step.get("after_ms", _DEFAULT_AFTER_MS)),
        }
        self._hold_chain = True
        self._poll_web_loaded()

    def _poll_web_loaded(self) -> None:
        import time

        from PySide6.QtWebEngineWidgets import QWebEngineView

        wait = self._web_wait
        views = self._window.findChildren(QWebEngineView)
        loading = [v for v in views if v.page().isLoading()]
        now = time.monotonic()
        if loading:
            wait["quiet_since"] = None
        elif wait["quiet_since"] is None:
            wait["quiet_since"] = now
        timed_out = now >= wait["deadline"]
        if timed_out or (wait["quiet_since"] is not None and now - wait["quiet_since"] >= wait["quiet"]):
            result = {"views": len(views), "waited_s": round(now - wait["started"], 1), "timed_out": timed_out}
            self._measurements.setdefault("web_loaded", []).append(result)
            logger.warning("OPENCHEM_DRIVE: wait_web_loaded %s", json.dumps(result))
            if timed_out:
                logger.error("OPENCHEM_DRIVE: wait_web_loaded gave up after %.0f s", result["waited_s"])
            QTimer.singleShot(wait["after_ms"], self._window, self._run_next)
            return
        QTimer.singleShot(250, self._window, self._poll_web_loaded)

    def _do_gc(self, step: dict[str, Any]) -> None:
        """`{"do": "gc"}` -- one diagnostic `gc.collect()`, so a lifecycle scenario's
        memory checkpoints measure what is RETAINED. Normal scenarios do not use it:
        forcing a collection changes what a person's session would do."""
        import gc

        gc.collect()

    def _do_control_inject(self, step: dict[str, Any]) -> None:
        """`{"do": "control_inject", "kind": "bytes"|"widgets"|"child", ...}` -- a
        DELIBERATE leak or child process, for the census's own control scenario (S0).
        An instrument is trusted only after it has seen a signal planted at a known
        size. Never part of a real scenario."""
        kind = str(step.get("kind", "bytes"))
        held = self.__dict__.setdefault("_injected", [])
        if kind == "bytes":
            held.append(bytearray(int(float(step.get("mb", 1.0)) * 1024 * 1024)))
            # bytearray(n) is lazily committed on some platforms; touch every page.
            view = held[-1]
            for offset in range(0, len(view), 4096):
                view[offset] = 1
        elif kind == "widgets":
            from PySide6.QtWidgets import QLabel

            for _ in range(int(step.get("count", 10))):
                label = QLabel("injected")
                label.setObjectName("control_inject")
                held.append(label)
        elif kind == "child":
            import subprocess
            import sys

            subprocess.Popen(
                [sys.executable, "-c", f"import time; time.sleep({float(step.get('seconds', 2.0))})"],
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        else:
            logger.error("OPENCHEM_DRIVE: control_inject: unknown kind %r", kind)

    def _do_quit(self, step: dict[str, Any]) -> None:
        """Leave without going through `closeEvent`.

        **A SCRIPTED RUN HANGS ON AN "Unsaved changes" MODAL, and dropping
        `window.close()` is NOT enough to avoid it.** `MainWindow.closeEvent`
        asks a visible window's user whether to discard, and any script
        that imported something is dirty. Measured twice, with the process
        left alive and that dialog up both times:

            close() then quit()   modal, blocked
            quit() alone          modal, blocked  <- quit() closes windows

        The second is the surprise: in Qt 6 `quit()` closes all windows
        itself, so removing the explicit `close()` changed nothing.
        `exit(0)` leaves the event loop without closing anything, and the
        session is marked clean as well so no other shutdown path can
        raise the same box.

        Bypassing `closeEvent` also means a diagnostic run does NOT
        overwrite the geometry and dock layout the user has saved -- worth
        having from something run twenty times in an afternoon, since
        `panel` steps change which dock is visible and that is part of
        `saveState`.

        The undo stack is emptied by hand because `closeEvent` is no
        longer doing it, and destroying a `MainWindow` whose stack still
        holds commands faults -- bisected, and recorded in CLAUDE.md.
        """
        from PySide6.QtWidgets import QApplication

        logger.warning("OPENCHEM_DRIVE: quitting")
        self._restore_tool_paths()
        # The verdict FIRST, while the window and its panels are still there to
        # be asked, and before anything below can log.
        self._allow.extend(str(a) for a in step.get("allow") or [])
        code = self._finish(tolerate_errors=bool(step.get("tolerate_errors")))
        # Nothing is worth saving from a scripted run, and a dirty session
        # is what raises the modal.
        self._window._session.mark_clean()
        self._window._undo_stack.clear()
        QApplication.instance().exit(code)
