### A failed Save no longer loses the work
- A save that failed (full disk, read-only file, protected folder) was reported as successful: the project was marked saved, its recovery copy was deleted, and choosing Save at the close prompt closed the window with nothing written. The failure is now shown, the project stays open and unsaved, and the recovery copy is kept.
- A project file that cannot be opened now says so instead of doing nothing.
- Saving no longer discards the redo history.
