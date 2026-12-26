"""Cited known hydrates for a binary ion pair. Evidence only, not a crystal."""

from __future__ import annotations

import json
from pathlib import Path

from rdkit import Chem

from openchem.chem.salt_components import fragment_formal_charge, fragment_key
from openchem.domain.salt_hydrate_evidence import ListedHydrate


def _catalog_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "salt_hydrates.json"


def load_salt_hydrates() -> tuple[ListedHydrate, ...]:
    payload = json.loads(_catalog_path().read_text(encoding="utf-8"))
    rows: list[ListedHydrate] = []
    seen: set[tuple[str, str, int, str]] = set()
    for item in payload["hydrates"]:
        row = _row(item)
        key = (row.cation_identity, row.anion_identity, row.listed_n, row.source_key)
        if key in seen:
            raise ValueError(
                f"duplicate hydrate {row.cation_identity}/{row.anion_identity} n={row.listed_n}"
            )
        seen.add(key)
        rows.append(row)
    return tuple(rows)


def _row(item: dict) -> ListedHydrate:
    cation = item["cation_identity"]
    anion = item["anion_identity"]
    listed_n = item["listed_n"]
    if type(listed_n) is not int or listed_n <= 0:
        raise ValueError(f"{cation}/{anion}: listed_n must be a positive integer")
    source_key = item["source_key"]
    if not source_key:
        raise ValueError(f"{cation}/{anion}: missing source_key")
    _require_ion(cation, positive=True)
    _require_ion(anion, positive=False)
    return ListedHydrate(
        cation_identity=cation,
        anion_identity=anion,
        listed_n=listed_n,
        name=item["name"],
        source_key=source_key,
    )


def _require_ion(smiles: str, *, positive: bool) -> None:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"{smiles!r} could not be read")
    key = fragment_key(mol)
    if key != smiles:
        raise ValueError(f"{smiles!r} is not the fragment_key form ({key!r})")
    charge = fragment_formal_charge(mol)
    if positive and charge <= 0:
        raise ValueError(f"{smiles!r} must be a cation")
    if not positive and charge >= 0:
        raise ValueError(f"{smiles!r} must be an anion")
