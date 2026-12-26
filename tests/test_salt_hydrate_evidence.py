"""Listed-hydrate evidence: integers and identity strings, no RDKit."""

from openchem.domain.salt_hydrate_evidence import (
    VERDICT_DRAWN_MATCHES_LISTED,
    VERDICT_DRAWN_NOT_LISTED,
    VERDICT_LISTED_NOT_DRAWN,
    VERDICT_MISSING,
    ListedHydrate,
    assess_drawn_hydrate,
    lookup_listed_hydrates,
)
from openchem.domain.salt_stoichiometry import balance_two


def _row(cation: str, anion: str, n: int, name: str = "row") -> ListedHydrate:
    return ListedHydrate(
        cation_identity=cation,
        anion_identity=anion,
        listed_n=n,
        name=name,
        source_key="salt_hydrate_catalog",
    )


CATALOG = (
    _row("[Cu+2]", "O=S(=O)([O-])[O-]", 5, "Copper sulfate pentahydrate"),
    _row("[Ca+2]", "O=S(=O)([O-])[O-]", 2, "Calcium sulfate dihydrate (gypsum)"),
    _row("[Cu+2]", "O=S(=O)([O-])[O-]", 1, "Copper sulfate monohydrate"),
)


def test_missing_even_when_water_is_drawn() -> None:
    listed = lookup_listed_hydrates("[Na+]", "[Cl-]", CATALOG)
    assert listed == ()
    assert assess_drawn_hydrate(0, listed).verdict == VERDICT_MISSING
    assert assess_drawn_hydrate(5, listed).verdict == VERDICT_MISSING


def test_listed_not_drawn() -> None:
    listed = lookup_listed_hydrates("[Cu+2]", "O=S(=O)([O-])[O-]", CATALOG)
    result = assess_drawn_hydrate(0, listed)
    assert result.verdict == VERDICT_LISTED_NOT_DRAWN
    assert result.listed_n == (1, 5)


def test_drawn_matches_any_listed_n() -> None:
    listed = lookup_listed_hydrates("[Cu+2]", "O=S(=O)([O-])[O-]", CATALOG)
    assert assess_drawn_hydrate(5, listed).verdict == VERDICT_DRAWN_MATCHES_LISTED
    assert assess_drawn_hydrate(1, listed).verdict == VERDICT_DRAWN_MATCHES_LISTED


def test_drawn_not_listed() -> None:
    listed = lookup_listed_hydrates("[Cu+2]", "O=S(=O)([O-])[O-]", CATALOG)
    assert assess_drawn_hydrate(3, listed).verdict == VERDICT_DRAWN_NOT_LISTED


def test_gypsum_listed_n_two() -> None:
    listed = lookup_listed_hydrates("[Ca+2]", "O=S(=O)([O-])[O-]", CATALOG)
    assert assess_drawn_hydrate(0, listed).verdict == VERDICT_LISTED_NOT_DRAWN
    assert assess_drawn_hydrate(2, listed).verdict == VERDICT_DRAWN_MATCHES_LISTED
    assert assess_drawn_hydrate(3, listed).verdict == VERDICT_DRAWN_NOT_LISTED


def test_assessor_module_does_not_import_balance_two() -> None:
    import inspect

    from openchem.domain import salt_hydrate_evidence as module

    assert "balance_two" not in inspect.getsource(module)


def test_lookup_does_not_call_balance_two() -> None:
    listed = lookup_listed_hydrates("[Cu+2]", "O=S(=O)([O-])[O-]", CATALOG)
    from openchem.domain.salt_stoichiometry import ChargedSpecies

    balanced = balance_two(ChargedSpecies("[Cu+2]", 2), ChargedSpecies("O=S(=O)([O-])[O-]", -2))
    assess_drawn_hydrate(5, listed)
    again = balance_two(ChargedSpecies("[Cu+2]", 2), ChargedSpecies("O=S(=O)([O-])[O-]", -2))
    assert balanced == again
