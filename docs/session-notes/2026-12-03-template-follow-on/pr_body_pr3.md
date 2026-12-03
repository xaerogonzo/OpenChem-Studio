## Summary

- Ketcher `addFragment` of `*C` onto a selected carbon still leaves the dummy (measured). Attach uses `fuse_fragment` then `replace_document` at the existing molfile index from `atom_selected`. Stale selection after a canvas edit is refused.
- User fragments are stored in `fragments.json` beside the complete-molecule library. `library.json` stays version 1 complete molecules. No shipped fragment catalog.

## Cross-links

Stacked on the pinned-category toolbar PR, which itself stacks on cobaltocene/nickelocene. Merge those two into master first (retargeting each child onto master after its parent lands), then retarget this PR onto master before merging.

## Verified

- `uv run --no-sync python -m pytest tests/test_fragment_fuse.py tests/test_fragment_store.py tests/test_molecule_editor_widget.py tests/test_template_library_dialog.py tests/test_structure_templates.py tests/test_changelog_fragments.py -q --tb=short` — 121 passed on the combined tree.
- `uv run --no-sync python -m pytest tests/test_ketcher_fragment_fuse.py -q --tb=short` — 4 passed, including attach + undo/redo on the vendored Ketcher bundle.
- Drive `benchmarks/visual/fragment_attach.json` VERDICT PASS 2026-12-02: attach `Cc1ccccc1` undo 2→3, undo restores benzene, redo restores toluene; 0 failed of 3.
