"""Salt-composition preview from molecules, the path the window calls."""

from rdkit import Chem

from openchem.chem.salt_compose import compose
from openchem.domain.salt_preview import (
    DISCLAIMER,
    MODE_ANALYZE,
    MODE_ENUMERATE,
    MODE_IONS,
    MODE_NEUTRALS,
)


def _mol(smiles: str) -> Chem.Mol:
    mol = Chem.MolFromSmiles(smiles)
    assert mol is not None
    return mol


def test_disclaimer_is_on_every_preview() -> None:
    preview = compose(MODE_ANALYZE, _mol("[NH4+].[Cl-]"), None)
    assert preview.body.startswith(DISCLAIMER)
    assert "isolable salt" in DISCLAIMER


def test_ammonium_chloride_drawing_is_charge_valid() -> None:
    preview = compose(MODE_ANALYZE, _mol("[NH4+].[Cl-]"), None)
    assert preview.charge_valid is True
    assert "theoretical ratio" in preview.body


def test_ethylamine_and_acetic_acid_are_one_to_one() -> None:
    preview = compose(MODE_NEUTRALS, _mol("CCN"), _mol("CC(=O)O"))
    assert preview.charge_valid is True
    assert "1 : 1" in preview.headline
    assert "pKa evidence: missing" in preview.body
    assert "Neutralization water" not in preview.body


def test_sodium_hydroxide_and_acetic_acid_are_one_to_one() -> None:
    preview = compose(MODE_NEUTRALS, _mol("[Na]O"), _mol("CC(=O)O"))
    assert preview.charge_valid is True
    assert "1 : 1" in preview.headline
    assert "Neutralization water: 1 (product, not a hydrate field)." in preview.body
    assert preview.body.startswith(DISCLAIMER)
    assert "pKa evidence: missing" in preview.body
    assert "isolable salt" in preview.body


def test_hydroxide_and_acid_order_does_not_matter() -> None:
    forward = compose(MODE_NEUTRALS, _mol("[Na]O"), _mol("CC(=O)O"))
    reverse = compose(MODE_NEUTRALS, _mol("CC(=O)O"), _mol("[Na]O"))
    assert forward.charge_valid is True
    assert reverse.headline == forward.headline
    assert "Neutralization water: 1" in reverse.body
    assert "two-neutral" not in reverse.headline.lower()


def test_calcium_hydroxide_and_acetic_acid_are_one_to_two() -> None:
    preview = compose(MODE_NEUTRALS, _mol("[Ca](O)O"), _mol("CC(=O)O"))
    assert preview.charge_valid is True
    assert "1 : 2" in preview.headline
    assert "Neutralization water: 2 (product, not a hydrate field)." in preview.body


def test_aluminium_hydroxide_and_acetic_acid_are_one_to_three() -> None:
    preview = compose(MODE_NEUTRALS, _mol("[Al](O)(O)O"), _mol("CC(=O)O"))
    assert preview.charge_valid is True
    assert "1 : 3" in preview.headline
    assert "Neutralization water: 3 (product, not a hydrate field)." in preview.body


def test_two_hydroxides_are_refused() -> None:
    preview = compose(MODE_NEUTRALS, _mol("[Na]O"), _mol("[K]O"))
    assert preview.charge_valid is False
    assert "two_hydroxides" in preview.body


def test_hydroxide_plus_supplied_sulfate_is_refused() -> None:
    preview = compose(MODE_NEUTRALS, _mol("[Na]O"), _mol("S(=O)(=O)([O-])[O-]"))
    assert preview.charge_valid is False
    assert "unsupported_parents" in preview.body or "missing_proton_source" in preview.body


def test_iron_oxyhydroxide_is_not_two_neutral_mode_a() -> None:
    preview = compose(MODE_NEUTRALS, _mol("O=[Fe]O"), _mol("CC(=O)O"))
    assert preview.charge_valid is False
    assert "unsupported_hydroxide" in preview.body


def test_ions_mode_does_not_neutralize_hydroxide() -> None:
    preview = compose(MODE_IONS, _mol("[Na]O"), _mol("CC(=O)[O-]"))
    assert preview.charge_valid is False


def test_enumerate_does_not_become_hydroxide_neutralization() -> None:
    preview = compose(MODE_ENUMERATE, _mol("[Na]O"), _mol("CC(=O)O"))
    assert "Neutralization water" not in preview.body


def test_two_ions_as_drawn() -> None:
    preview = compose(MODE_IONS, _mol("CC[NH3+]"), _mol("CC(=O)[O-]"))
    assert preview.charge_valid is True
    assert "pKa evidence: not_assessed" in preview.body


def test_enumerate_pyridinium_acetate() -> None:
    preview = compose(MODE_ENUMERATE, _mol("c1ccncc1"), _mol("CC(=O)O"))
    assert preview.charge_valid is True
    assert "1 : 1" in preview.headline
    assert "omitted 0" in preview.body
    assert "Drawn water" not in preview.body
    assert "Listed hydrates" not in preview.body
    assert "Hydrate evidence" not in preview.body
    assert "Theoretical compositions" not in preview.body


def test_analyze_copper_sulfate_pentahydrate_matches_listed() -> None:
    preview = compose(
        MODE_ANALYZE,
        _mol("[Cu+2].O=S(=O)([O-])[O-].O.O.O.O.O"),
        None,
    )
    assert "Drawn water: 5 (count as drawn, not a crystal formula)." in preview.body
    assert "Listed hydrates:" in preview.body
    assert "Copper sulfate pentahydrate" in preview.body
    assert "Hydrate evidence: drawn_matches_listed" in preview.body
    assert "unclassified extra" not in preview.body
    assert "· 5 H2O" not in preview.body
    assert "· n H2O" not in preview.body


def test_analyze_listed_not_drawn() -> None:
    preview = compose(MODE_ANALYZE, _mol("[Cu+2].O=S(=O)([O-])[O-]"), None)
    assert "Drawn water" not in preview.body
    assert "Listed hydrates:" in preview.body
    assert "Hydrate evidence: listed_not_drawn" in preview.body


def test_analyze_drawn_not_listed() -> None:
    preview = compose(
        MODE_ANALYZE,
        _mol("[Cu+2].O=S(=O)([O-])[O-].O.O.O"),
        None,
    )
    assert "Drawn water: 3 (count as drawn, not a crystal formula)." in preview.body
    assert "Hydrate evidence: drawn_not_listed" in preview.body


def test_analyze_missing_catalog_row_even_with_water() -> None:
    preview = compose(MODE_ANALYZE, _mol("[Na+].[Cl-].O"), None)
    assert "Drawn water: 1 (count as drawn, not a crystal formula)." in preview.body
    assert "Hydrate evidence: missing" in preview.body
    assert "not in the shipped catalog" in preview.body
    assert "unknown" not in preview.body.lower()
    assert "impossible" not in preview.body.lower()


def test_analyze_two_ion_pairs_has_no_catalog_evidence() -> None:
    preview = compose(
        MODE_ANALYZE,
        _mol("[Na+].[K+].[Cl-].[Br-].O"),
        None,
    )
    assert "Drawn water: 1 (count as drawn, not a crystal formula)." in preview.body
    assert "Listed hydrates" not in preview.body
    assert "Hydrate evidence" not in preview.body
    assert "Theoretical compositions (not a pairing, not a crystal):" in preview.body
    assert "Several cation and anion species" in preview.headline
    assert "not ranked" in preview.body
    assert "Primitive compositions:" in preview.body
    assert "double salt" not in preview.body.lower()


def test_analyze_water_and_ethanol_counts_water_and_keeps_extra() -> None:
    preview = compose(
        MODE_ANALYZE,
        _mol("[Na+].[Cl-].O.CCO"),
        None,
    )
    assert "Drawn water: 1 (count as drawn, not a crystal formula)." in preview.body
    assert "1 unclassified extra occurrence(s) set aside" in preview.body
    assert "hydrate field" in preview.body
    assert "Hydrate evidence: missing" in preview.body


def test_ions_lists_catalog_without_drawn_water_or_listed_not_drawn() -> None:
    copper = compose(MODE_IONS, _mol("[Cu+2]"), _mol("O=S(=O)([O-])[O-]"))
    gypsum = compose(MODE_IONS, _mol("[Ca+2]"), _mol("O=S(=O)([O-])[O-]"))
    for preview in (copper, gypsum):
        assert "Listed hydrates:" in preview.body
        assert "catalog reference; no combined hydrate drawing supplied" in preview.body
        assert "Drawn water" not in preview.body
        assert "listed_not_drawn" not in preview.body
        assert "Hydrate evidence" not in preview.body
        assert "Theoretical compositions" not in preview.body
    assert "Copper sulfate pentahydrate" in copper.body
    assert "gypsum" in gypsum.body.lower()


def test_neutrals_keep_neutralization_water_only() -> None:
    preview = compose(MODE_NEUTRALS, _mol("[Na]O"), _mol("CC(=O)O"))
    assert "Neutralization water: 1 (product, not a hydrate field)." in preview.body
    assert "Drawn water" not in preview.body
    assert "Listed hydrates" not in preview.body
    assert "Hydrate evidence" not in preview.body
    assert "Theoretical compositions" not in preview.body


def test_analyze_alum_like_lists_compositions() -> None:
    preview = compose(
        MODE_ANALYZE,
        _mol("[K+].[Al+3].O=S(=O)([O-])[O-]"),
        None,
    )
    assert "Theoretical compositions (not a pairing, not a crystal):" in preview.body
    assert "[K+] × 1" in preview.body
    assert "Listed hydrates" not in preview.body
    assert preview.charge_valid is False


def test_analyze_mixed_halide_lists_two_one_one() -> None:
    preview = compose(MODE_ANALYZE, _mol("[Na+].[Cl-].[Br-]"), None)
    assert "Theoretical compositions (not a pairing, not a crystal):" in preview.body
    assert "[Na+] × 2" in preview.body
    assert "Listed hydrates" not in preview.body


def test_analyze_empty_bounded_search_says_within_range() -> None:
    preview = compose(MODE_ANALYZE, _mol("[Na+9].[K+].[Cl-]"), None)
    assert "within 1–8 copies per identity" in preview.body
    assert "no neutral composition exists" not in preview.body.lower()
    assert "charge_valid:" in preview.body


def test_analyze_species_cap_refusal_keeps_drawn_charge() -> None:
    preview = compose(
        MODE_ANALYZE,
        _mol("[Li+].[Na+].[K+].[Rb+].[Cs+].[Ag+].[Cu+].[Zn+2].[F-]"),
        None,
    )
    assert "Many-ion search refused (too_many_identities)" in preview.body
    assert "charge_valid:" in preview.body
    assert "drawn total charge:" in preview.body
