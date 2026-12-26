## Summary

- Salt Composition Neutrals mode now composes one drawn metal hydroxide with one molecular acid (`M(OH)n` plus unique −1 conjugate, then existing `balance_two`). Water is a neutralization product on the preview, not a hydrate field.
- `compose_mode_a` / `compose_from_mols` still refuse hydroxide so two-neutral proton transfer does not silently accept NaOH. The new path is `compose_hydroxide_neutralization` plus `parse_metal_hydroxide` (connected net-charge-0 `M(OH)n` or disconnected `M^{n+} + n OH−` with `z == n`).
- Unique −1 stays the acid ionization (polyprotic acids are not fully deprotonated). Hydroxide-like junk such as FeO(OH) is `unsupported_hydroxide`, not a molecular parent. COD, 3D, hydrates-as-crystal, `balance_many`, and pharmaceutical verdict stay out.

## Cross-links

Follows salt slices 1–5 already on master (#579, #583, #585, #587, #588). No fork PR.

## Verified

`pytest tests/test_salt_stoichiometry.py tests/test_salt_mode_a.py tests/test_salt_compose.py tests/test_salt_composition_dialog.py tests/test_salt_components.py tests/test_salt_ionization.py tests/test_salt_mode_c.py tests/test_salt_evidence.py tests/test_changelog_fragments.py tests/test_layering.py tests/test_docs_are_current.py tests/test_constant_docs.py` — 278 passed. After the `compose_mode_a` reason-string tweak, the 73 salt-focused tests passed again. No new test file, so suite shards were not re-pinned.
