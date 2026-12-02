### Calculator census attaches conformers the way the application does
- `tools/calculator_census.py` now builds its conformer with `search_conformers` instead of the raw embedder, which gave SF6 bonds of 1.41 to 2.48 A. The default census panel has no hypervalent row, so the committed baseline is unchanged (11 census tests pass); the hypervalent scan no longer needs its own override.
