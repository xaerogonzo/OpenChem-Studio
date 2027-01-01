from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QCoreApplication, Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from openchem.app.appearance_service import AppearanceService
from openchem.app.debug_drive import start_if_requested
from openchem.app.install_monitor import attach as attach_install_monitor
from openchem.app.interface_size_service import InterfaceSizeService
from openchem.app.logging_setup import configure_logging
from openchem.app.main_window import MainWindow
from openchem.app.session import SessionManager
from openchem.app.settings import Settings
from openchem.app.window_trace import install_if_requested
from openchem.bootstrap import build_service_container
from openchem.chem.pka_worker import shutdown_worker
from openchem.paths import subdirectory
from openchem.services.recovery_service import RecoveryService
from openchem.ui.dialog_fit import KeepDialogsOnScreen


def project_argument(args: list[str]) -> Path | None:
    """The first command-line argument that names an existing `.ocsproj` file, else None.

    Anything else (Qt's own switches, a path that does not exist) is ignored rather than
    guessed at: a wrong double-click should open nothing, not an error window."""
    for arg in args:
        path = Path(arg)
        if path.suffix.lower() == ".ocsproj" and path.is_file():
            return path
    return None


def main() -> int:
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
    configure_logging()

    app = QApplication(sys.argv)
    app.setOrganizationName("OpenChemStudio")
    app.setApplicationName("OpenChemStudio")
    # A dialog that would open partly under the taskbar is pulled onto the screen (ui/dialog_fit.py).
    _keep_dialogs_on_screen = KeepDialogsOnScreen(app)
    app.installEventFilter(_keep_dialogs_on_screen)
    # Every window inherits this, so the taskbar and title bars match the installed icon even
    # when run from a checkout. A missing file leaves Qt's default; it is not an error.
    _icon = Path(__file__).resolve().parent / "branding" / "app_icon.png"
    if _icon.is_file():
        app.setWindowIcon(QIcon(str(_icon)))

    # The pKa predictor keeps a warm sidecar process between structures
    # (chem/pka_worker.py). It is created on first use and ends itself when
    # idle, but the application ending must not wait on either.
    app.aboutToQuit.connect(shutdown_worker)

    services = build_service_container()
    # A planner search is a child process in the user's own environment: the application ending must stop it, not leave it running.
    if services.synthesis_planning_service is not None:
        app.aboutToQuit.connect(services.synthesis_planning_service.shutdown)
    # Before the window exists, so the trace sees every window it shows.
    app._window_tracer = install_if_requested(app, services.event_bus)
    settings = Settings(services.event_bus)
    session = SessionManager()
    # Before the window, so its first widgets are built in the chosen scheme. Held on the app: the
    # service is parented to it, but a driven run reads it back through this name.
    app._appearance = AppearanceService(app, settings, services.event_bus)
    app._appearance.start()
    # Also before the window: the font it is built with is the scaled one.
    app._interface_size = InterfaceSizeService(app, settings, services.event_bus)
    app._interface_size.start()

    window = MainWindow(services, settings, session)
    window.show()
    # The release's own data files against the hashes taken at build time; off
    # the UI thread, silent unless something differs (a source run reports
    # "not applicable"). Held on the window so a driven run can read it.
    window._install_monitor = attach_install_monitor(window)
    # Off unless OPENCHEM_DRIVE names a script. Held for the process's
    # life because a QTimer whose owner is collected stops firing, which
    # would strand a script half-way and look like the app hanging.
    window._debug_driver = start_if_requested(window)
    # Recovery copies are for a PERSON's session. A scripted run neither
    # writes them nor is asked about them: a modal question would stall it,
    # and its throwaway work must not be offered back to Alex next launch.
    # Gated on the variable, not on the driver: a script that fails to load
    # returns no driver and is still not a person's session.
    if not os.environ.get("OPENCHEM_DRIVE"):
        window.enable_recovery(
            RecoveryService(services.project_service, subdirectory("recovery"))
        )
        QTimer.singleShot(0, window, window.offer_recovery)

    # A project handed on the command line (double-clicking a .ocsproj once Setup has registered
    # the type). Queued after the recovery question, which is modal, so the person answers that
    # first and the file they asked for opens last. A scripted run ignores it.
    project_path = project_argument(sys.argv[1:])
    if project_path is not None and not os.environ.get("OPENCHEM_DRIVE"):
        QTimer.singleShot(0, window, lambda: window.open_project_file(project_path))

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
