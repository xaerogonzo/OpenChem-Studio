# Homology / query spike (PR8)

Measured 2026-12-16 on the vendored Ketcher bundle with `tests/fixtures/ketcher/query_any_atom.mol` (one query `A` atom).

- `FINDING_LOAD_KEEPS_QUERY_ATOM = True` — `setMolecule` then `getMolfile` still has atom symbol `A`.
- `FINDING_ADD_FRAGMENT_KEEPS_QUERY_ATOM = False` — `addFragment` does not keep the query atom (same class of damage as haptic sandwiches and polymer STY).

No homology-group / variable-attachment fixture survived as a distinct Ketcher homology drawing in this spike, and `addFragment` already drops a lone query atom. **PR9 catalog is withheld.** Query templates must never call `fuse_fragment` or `fuse_linker`.
