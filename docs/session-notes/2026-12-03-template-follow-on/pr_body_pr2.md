## Summary

- Template Library can pin a shipped category leaf by stable id. Pins live in `pinned_categories.json` under the user data root, not in `library.json` and not in shipped catalogs.
- A Qt toolbar (`Pinned_Template_Categories`) is visible only on the 2D Editor tab and inserts through the existing `insert_template_molblock` path. Group headings and My Templates cannot be pinned.

## Cross-links

Stacked on the cobaltocene/nickelocene PR. Merge that parent into master first, then `gh pr edit` this PR `--base master` before merging. Do not merge this while its base is still the sandwiches branch.

## Verified

- `uv run --no-sync python -m pytest tests/test_pinned_category_store.py tests/test_pinned_category_toolbar.py tests/test_template_library_dialog.py -q --tb=short` on the combined tree: those tests passed.
- Drive `benchmarks/visual/pinned_category_toolbar.json` VERDICT PASS 2026-12-02: pin Rings, toolbar insert benzene beside ethanol (`CCO.c1ccccc1`), undo restores `CCO`; 0 failed of 3.
