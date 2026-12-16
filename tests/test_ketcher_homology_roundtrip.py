"""Spike: does Ketcher keep query/homology meaning through setMolecule and getMolfile?

FINDING_* records the first measurement. A dropped, emptied, or ordinary-atom
conversion stops the catalog (PR9). Query templates never call fuse_fragment.
"""

from __future__ import annotations

from pathlib import Path

from tests.test_ketcher_editor_backend import (
    _get_molblock_sync,
    _ready_backend,
    _wait_until,
)
from tests.test_template_insert import _wait_callback

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ketcher"

# Measured 2026-12-16 on the vendored Ketcher bundle. Update only after re-running.
FINDING_LOAD_KEEPS_QUERY_ATOM = True
FINDING_ADD_FRAGMENT_KEEPS_QUERY_ATOM = False


def _has_query_atom_label(molblock: str, label: str = "A") -> bool:
    if not molblock or not molblock.strip():
        return False
    for line in molblock.splitlines():
        if len(line) >= 34 and line[31:34].strip() == label:
            return True
    return False


def test_fixture_carries_a_query_atom():
    molblock = (FIXTURES / "query_any_atom.mol").read_text(encoding="utf-8")
    assert _has_query_atom_label(molblock)


def test_set_molecule_query_atom_round_trip_matches_finding(qapp):
    backend = _ready_backend(qapp)
    molblock = (FIXTURES / "query_any_atom.mol").read_text(encoding="utf-8")
    backend.load_molblock(molblock)
    _wait_until(qapp, lambda: False, timeout_seconds=1.0)
    returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    kept = _has_query_atom_label(returned)
    assert kept is FINDING_LOAD_KEEPS_QUERY_ATOM, (
        "Ketcher setMolecule query-atom round-trip changed. Re-run and update "
        f"FINDING_LOAD_KEEPS_QUERY_ATOM. returned={returned[:400]!r}"
    )


def test_add_fragment_query_atom_round_trip_matches_finding(qapp):
    backend = _ready_backend(qapp)
    molblock = (FIXTURES / "query_any_atom.mol").read_text(encoding="utf-8")
    backend.load_molblock("")
    error = _wait_callback(qapp, lambda cb, mb=molblock: backend.add_fragment(mb, cb))
    assert error is None, error
    returned = _get_molblock_sync(qapp, backend, timeout_seconds=10) or ""
    kept = _has_query_atom_label(returned)
    assert kept is FINDING_ADD_FRAGMENT_KEEPS_QUERY_ATOM, (
        "Ketcher addFragment query-atom round-trip changed. Re-run and update "
        f"FINDING_ADD_FRAGMENT_KEEPS_QUERY_ATOM. returned={returned[:400]!r}"
    )
