## Summary

- Dummy canonical SMILES is fragment uniqueness; H-cap InChIKey stays a checksum. n-propyl and isopropyl may both ship. Double/triple one-dummy fuse and a separate two-dummy `fuse_linker` ship; there is no linker catalog.
- Click-to-attach: live single-atom selection fuses immediately; nonempty canvas with no live selection arms a user click (Esc cancels); empty canvas refuses. Programmatic `select_atoms` does not complete an armed attach. Ketcher forwards `atomSelectionCleared`.
- Shipped omitted substituents (isopropyl, isobutyl, sec-butyl, p-tolyl, 3-/4-pyridyl, 2-naphthyl, mesyl). User complete-molecule templates may store S-groups with explicit permission. Connected ruthenocene and ferrocenecarboxylic acid haptic molblocks. Named remainder uses `load_shipped` + `molblock_for` identity (CANDIDATES remainder empty). Homology catalog withheld: `setMolecule` keeps a query `A` atom; `addFragment` does not.

## Cross-links

Opens onto `master` after #684. Homology catalog (PR9) is not in this PR.

## Verified

- `uv run python -m pytest tests/test_fragment_fuse.py tests/test_shipped_fragment_catalog.py tests/test_template_draft_check.py tests/test_structure_templates.py tests/test_molecule_editor_widget.py tests/test_omitted_fg_fragments.py tests/test_user_sgroup_templates.py tests/test_named_template_remainder.py tests/test_ketcher_homology_roundtrip.py tests/test_ketcher_coordination_roundtrip.py tests/test_ketcher_bundle_is_current.py tests/test_template_layout_check.py tests/test_template_library_dialog.py tests/test_ketcher_fragment_fuse.py tests/test_changelog_fragments.py -q` — all passed except an earlier mesyl methyl-cap failure that was fixed (`SetNoImplicit(False)`); later re-run of that test and the homology/remainder/omitted/S-group files passed (homology: `FINDING_LOAD_KEEPS_QUERY_ATOM=True`, `FINDING_ADD_FRAGMENT_KEEPS_QUERY_ATOM=False`).
- `uv run python tools/changelog.py check` — 121 fragments ok.
- OPENCHEM_DRIVE of `benchmarks/visual/fg_fragments.json` was not run this session.
