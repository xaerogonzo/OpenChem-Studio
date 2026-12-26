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
