# Session: Results–Properties–Quantum leftover dipoles (2026-11)

Work lived in Cursor chat, not one Claude `archive_session` worktree. Feature PRs landed on `master` before this notes folder.

## Shipped (on `master`)

| PR | What |
|----|------|
| #642 | Family suffixes |
| #645 | SCF family / conformers |
| #646 | Store `{provider}.dipole_moment` |
| #650 | Charge stamp + Quantum family dipole |
| #655 | Parse last-block XYZ with origin/frame |
| #660 | Mixed Gasteiger vs this-run QC Debye (#652 had merged into a leftover feature branch; retargeted) |
| #661 | History overlay + charged **Dipole (COM)** (#656/#659 were the overlay stacked on a leftover base; #661 included overlay) |
| #662 | Gotcha: GitHub MERGED is merge-into-**base** |
| this sweep | Design status, limitations, explainer, docs index |

## Decisions (including declined)

- QC overlay is history-owned (`qc:{run_id}`), not Show shapes, not PropertyPanel canonical conformer.
- Charged family compare uses COM hypot computed in `chem/qc_dipole.py`; stored engine Debye is not rewritten.
- Mixed compare is Gasteiger magnitude only, charge 0, origin-independent.
- **Do not** ship: Method combo, Quantum on Fill, Hückel/Miller mixed rows, extra print keywords/`--cma`, mixed vector compare, charged mixed Gasteiger-versus-QC, routing QC dipoles through Show shapes. `--cma` would risk a frame that is not the stored molblock.

## Traps

- GitHub **MERGED** is not `origin/master` unless `baseRefName` is `master`. Measured on #652 and #656. See `docs/gotchas/stacked-pr-merge-is-not-master.md`.
- UI must not import RDKit (`tests/test_layering.py`); overlay helpers live in `chem/qc_dipole.py`.
- `qc_dipole.py` is `_PROVENANCE_DEBT` (“implements no method”).

## Remaining wants

None on this track. Parked items stay parked unless a later plan reopens them.

## Extra checkouts from this programme

Scratch worktrees under `D:\_scratch\OpenChem-Studio-qc-dipole-*` and mixed-dipole trees. Other sessions' trees left alone. After this PR merges, those leftover branches are squash-merge artifacts; do not delete remotes.
