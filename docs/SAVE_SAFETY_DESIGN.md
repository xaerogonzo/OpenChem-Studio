# Save safety and recovery copies

Status: F1 (with a failed Open, which was silent the same way) and F2 are fixed;
F3 to F6 are not built. Written 2026-12-30.

Autosave already exists as the **recovery copy** (`services/recovery_service.py`,
`MainWindow.enable_recovery`). This page does not replace it. It lists what
was found wrong around it and what to change.

## What already works

- While the project has unsaved changes, a copy with results is written to
  `<data root>/recovery` after a short quiet period (default 5 s).
- The copy is replaced atomically, and a damaged one is never offered.
- Save and Discard remove it; a write queued before a Save is dropped.
- The next launch offers to recover it.

## Findings

Each was confirmed by a temporary probe on 2026-12-30 (offscreen, temporary
folders), except where it says "read from the code". The probes were removed
afterwards; the tests listed under each change replace them.

| # | Finding | Result of losing |
|---|---|---|
| F1 | A failed Save is reported as success | All unsaved work |
| F2 | Save writes over the project file in place | The saved project |
| F3 | A second window is offered the first window's live copy, and can delete it | The recovery copy |
| F4 | Editing a score definition marks the project unsaved but writes no copy | That edit |
| F5 | Changes closer together than the delay postpone the copy indefinitely | Everything since the last quiet period |
| F6 | Answering "No" to the recovery question deletes the copy (read from the code) | The recovery copy |

### F1: a failed Save is reported as success

`save_project_to` saves by pushing `SaveProjectCommand` onto the undo stack. An
exception raised in `redo()` is printed by PySide and does not reach the
caller. The next lines then run: the project is marked clean, its path is set,
and the recovery copy is removed.

Measured with `ProjectService.save` raising "disk full", on the close prompt:
the person chooses Save, the prompt answers "may close", no file exists, and
the recovery copy that existed beforehand is gone.

Real causes of a failed write include a full disk, a read-only file, a folder
protected by Windows (the user guide already records one), a locked file in a
synced folder and a lost network drive.

**Fixed.** Save and Open call `ProjectService` directly, and the two commands
that wrapped them are removed. `save_project_to` raises and changes nothing;
the menu paths show the error and answer `False`, which cancels close, New and
Open. A driven run logs instead of showing a dialog. Pinned by
`tests/test_save_and_save_as.py`, whose six new tests failed before the change.

### F2: Save writes in place

`ProjectService.save` uses `Path.write_text`. An interruption part way leaves a
truncated file that does not parse, in place of the last good one.

**Change.** Write to a temporary file in the same folder, flush, then
`os.replace`, as the recovery writer and the library stores already do. Resolve
the path first, so a link is followed rather than replaced. Retry the replace
briefly, since a scanner or sync client can hold the file, then report the
failure through F1's message.

**Tests.** A write that fails half way leaves the old file byte for byte and no
temporary file behind.

**Built** as `services/atomic_write.py` (`tests/test_atomic_save.py`). Two things
a rename does differently from writing in place: it would pass over a read-only
file on POSIX, so that is checked first; and the new file takes the folder's
Windows permissions, so an ACL set on the project file itself is not carried over.
A process killed between the write and the rename leaves one
`.openchem-writing-*.tmp` file in the folder, and the project file is unharmed.

### F3: two windows share one recovery folder

Nothing records who owns a copy. A second window finds the first window's live
copy and calls it unsaved work from a crash. "No" deletes it; "Yes" opens the
same project twice, and both then write the same file.

**Change.** Each running window holds a `QLockFile` beside its copy. Only copies
whose lock can be taken (the owner is gone) are offered. `QLockFile` treats a
lock from a dead process as stale, which covers the crash case; set the stale
time to 0 so a long session's lock never expires by age.

Opening the same project file in two windows is a related problem and is not
part of this change.

**Tests.** A held copy is not offered and cannot be discarded by another
service; a copy whose owner process has ended is offered.

### F4: some changes mark dirty without scheduling a copy

`_on_score_definitions_changed` calls `mark_dirty` only.
`_on_molecule_changed` does the same and relies on the undo stack to schedule.
The existing persistence test does not see F4, because adding its molecule has
already queued a write that fires after the score is made.

**Change.** One method that marks dirty and schedules, used by every caller,
with a source guard so no other `mark_dirty` call appears in the window.

### F5: the delay restarts on every change

The delay can be set as high as 600 s, where steady work may never be written.

**Change.** Keep the quiet delay and add a longest wait: if unsaved changes are
older than `max(delay, 60 s)` without a copy, write now.

### F6: "No" deletes

**Change.** Three buttons: **Recover**, **Delete it** and **Not now**. Not now
keeps the copy for the next launch, and is what Escape does. Only the newest
copy is offered per launch, as now.

## Order of work

1. F1 (done).
2. F2.
3. F4 and F5.
4. F3 and F6, which share the launch dialog.

## Not proposed

- **Writing to the real project file automatically.** A person's file changes
  only when they save. The recovery copy already covers the crash.
- **A kept previous version (`.ocsproj.bak`).** F2 covers interruption. A backup
  would protect against saving a mistake, which undo covers within a session.
  Worth revisiting if asked for.
- **Writing the copy off the UI thread.** Not measured. Time `serialise` on a
  large project with many results first, and act only if it is noticeable.
