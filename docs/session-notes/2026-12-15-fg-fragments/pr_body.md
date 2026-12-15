## Summary

- Adds shipped **Functional group fragments**: one-dummy substituents fused at the selected atom. Complete-molecule Functional groups is unchanged. User `fragments.json` is unchanged.
- `molblock_for` stays complete-molecule-only. Loader, dialog, toolbar, layout check, and draft checker share `fragment_molblock_from_entry`. No selection refuses with "No atom is selected."
- H-capped InChIKeys are identity checksums, not insertion molblocks. Duplicate H-cap keys inside the fragment catalog are refused (so n-propyl and isopropyl cannot both ship). 44 entries were PubChem-checked by InChIKey on 2026-12-15.

## Verified

- `uv run --no-sync python -m pytest tests/test_fragment_fuse.py tests/test_shipped_fragment_catalog.py tests/test_template_insert_by_id.py tests/test_template_draft_check.py tests/test_template_library_dialog.py tests/test_pinned_category_toolbar.py tests/test_template_layout_check.py` — 54 passed (earlier in the session).
- `uv run --no-sync python -m pytest tests/test_structure_templates.py::test_every_shipped_entry_makes_a_2d_molblock_without_dummy_atoms tests/test_docs_are_current.py::test_every_committed_drive_script_has_a_row_in_its_readme tests/test_template_layout_check.py::test_the_shipped_screen_runs_and_flags_the_known_bad_depiction tests/test_structure_templates.py::test_every_shipped_category_loads_with_unique_ids_and_complete_molecules tests/test_structure_templates.py::test_every_shipped_category_sits_in_exactly_one_dialog_group` — 5 passed.
- OPENCHEM_DRIVE `benchmarks/visual/fg_fragments.json` — VERDICT PASS, 0 failed of 7 (refuse without selection, methyl on benzene, undo/redo, phenyl to biphenyl, pin, toolbar methyl).
- `python tools/suite_shards.py --pin-new` pinned `tests/test_shipped_fragment_catalog.py` and `tests/test_template_insert_by_id.py`.
- Live PubChem by H-cap InChIKey: 44 of 44 found (mesyl omitted; regioisomers that share an H-cap key omitted).
