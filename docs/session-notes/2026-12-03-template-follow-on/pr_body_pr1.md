## Summary

- Cobaltocene and nickelocene ship as connected haptic sandwich molblocks (C10H10Co / C10H10Ni). The haptic detector is unchanged; Insert still uses `combine_to_the_right` then `setMolecule` because Ketcher `addFragment` empties these drawings.
- Catalog identity is the connected fixture (InChIKeys matching related ChEBI records), not the disconnected PubChem ion-pair SMILES. Ruthenocene and substituted sandwiches stay out.

## Cross-links

This is the first of three stacked PRs. Merge this into master when green, then retarget the toolbar PR onto master (`gh pr edit --base master`) before merging it, then the fragment-attach PR. GitHub MERGED on a stacked child is merge-into-base, not onto master.

## Verified

- `uv run --no-sync python -m pytest tests/test_ketcher_coordination_roundtrip.py tests/test_structure_templates.py tests/test_molecule_editor_widget.py -q --tb=short` was run on the combined follow-on tree before the split; haptic sandwich tests passed there.
- Drive `benchmarks/visual/cobaltocene_nickelocene_template.json` VERDICT PASS 2026-12-02: cobaltocene insert then undo restores benzene; nickelocene insert (undo count unchanged because the prior undo left a redo) then undo restores benzene; 0 failed assertions of 4.
