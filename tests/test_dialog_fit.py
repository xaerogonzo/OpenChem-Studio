"""A dialog never stays partly off the screen (found by the sandbox GUI tester on an 823 px screen)."""

from __future__ import annotations

from PySide6.QtCore import QRect
from PySide6.QtWidgets import QDialog, QPushButton, QVBoxLayout

from openchem.ui.dialog_fit import KeepDialogsOnScreen, fit_on_screen, fitted_geometry


def test_a_window_taller_than_the_free_area_is_shrunk_and_kept_inside():
    avail = QRect(0, 0, 1520, 775)
    frame, client = QRect(200, 100, 780, 700), QRect(201, 131, 778, 668)   # 31 px title bar
    target = fitted_geometry(frame, client, avail)
    assert target.height() + 32 <= 775                      # the frame (client + 32) fits
    assert target.top() - 31 >= 0 and target.bottom() + 1 + 1 <= 775


def test_a_window_that_only_overhangs_is_moved_not_resized():
    avail = QRect(0, 0, 1000, 700)
    frame, client = QRect(900, 500, 300, 300), QRect(901, 531, 298, 268)
    target = fitted_geometry(frame, client, avail)
    assert (target.width(), target.height()) == (298, 268)
    assert target.right() + 1 + 1 <= 1000 and target.bottom() + 1 + 1 <= 700


def test_a_window_already_inside_is_left_alone():
    avail = QRect(0, 0, 1000, 700)
    client = QRect(101, 131, 400, 300)
    assert fitted_geometry(QRect(100, 100, 402, 332), client, avail) == client


def test_a_shown_dialog_much_taller_than_the_screen_ends_inside_it(qapp):
    dialog = QDialog()
    layout = QVBoxLayout(dialog)
    layout.addWidget(QPushButton("Close"))
    dialog.resize(600, 5000)
    filt = KeepDialogsOnScreen()
    qapp.installEventFilter(filt)
    try:
        dialog.show()
        for _ in range(5):
            qapp.processEvents()
        available = dialog.screen().availableGeometry()
        assert dialog.frameGeometry().height() <= available.height()
        assert available.contains(dialog.frameGeometry())
    finally:
        qapp.removeEventFilter(filt)
        dialog.close()


def test_a_maximised_window_is_not_touched(qapp):
    dialog = QDialog()
    dialog.showMaximized()
    qapp.processEvents()
    assert fit_on_screen(dialog) is False
    dialog.close()


def test_a_dialog_that_grows_after_it_is_shown_is_fitted_too(qapp):
    """Settings opens 520 px tall and grows to 634 once its pages are laid out."""
    from PySide6.QtCore import QTimer

    dialog = QDialog()
    dialog.resize(400, 200)
    filt = KeepDialogsOnScreen()
    qapp.installEventFilter(filt)
    try:
        dialog.show()
        qapp.processEvents()
        dialog.resize(400, 5000)          # the late growth
        QTimer.singleShot(0, lambda: None)
        import time
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline:
            qapp.processEvents()
        available = dialog.screen().availableGeometry()
        assert available.contains(dialog.frameGeometry())
    finally:
        qapp.removeEventFilter(filt)
        dialog.close()
