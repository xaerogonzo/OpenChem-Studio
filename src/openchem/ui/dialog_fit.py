"""Keep every dialog inside the part of the screen a person can reach.

Measured in the sandbox GUI tester on a 1520 x 823 screen (`docs/SANDBOX_GUI_TESTING.md`): Settings, the Periodic
Table, Derived Scores, the Reaction Table and Series Analysis opened with their bottom edge under the taskbar, so
Close, Save and Cancel could not be clicked. A dialog centres itself on the main window, and the main window is
itself 800 px tall, so on a screen of 768 to 823 px the lower part lands off screen. One filter for all of them beats
a size rule in each dialog (two already had their own).
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QRect, QTimer
from PySide6.QtWidgets import QDialog, QWidget


def fitted_geometry(frame: QRect, client: QRect, available: QRect) -> QRect:
    """Where a top-level window's CLIENT area should be so its whole frame lies inside `available`.

    `frame` includes the title bar and borders, `client` does not. A window larger than the free area is shrunk to
    it (never below one pixel); one that only overhangs is moved.
    """
    extra_w, extra_h = frame.width() - client.width(), frame.height() - client.height()
    width = max(1, min(client.width(), available.width() - extra_w))
    height = max(1, min(client.height(), available.height() - extra_h))
    # the frame's top-left, kept inside, then converted back to the client's top-left
    left = min(max(frame.left(), available.left()), available.right() + 1 - (width + extra_w))
    top = min(max(frame.top(), available.top()), available.bottom() + 1 - (height + extra_h))
    return QRect(left + (client.left() - frame.left()), top + (client.top() - frame.top()), width, height)


def fit_on_screen(widget: QWidget) -> bool:
    """Move and, if it must, shrink `widget` to lie inside its screen's available area. True when it changed."""
    if widget.isMaximized() or widget.isFullScreen() or not widget.isVisible():
        return False
    screen = widget.screen()
    if screen is None:
        return False
    frame, client = widget.frameGeometry(), widget.geometry()
    target = fitted_geometry(frame, client, screen.availableGeometry())
    if target == client:
        return False
    widget.setGeometry(target)
    return True


class KeepDialogsOnScreen(QObject):
    """Application-wide event filter: after a dialog is shown, pull it fully onto the screen."""

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if (
            event.type() == QEvent.Type.Show
            and isinstance(watched, QDialog)
            and watched.isWindow()
            and not event.spontaneous()
        ):
            # After the show completes: the frame does not exist yet inside the event itself. A second pass catches a
            # dialog that grows once its pages are laid out (Settings opens 520 px tall and is 634 a moment later).
            for delay in (0, 350):
                QTimer.singleShot(delay, watched, lambda w=watched: fit_on_screen(w))
        return False
