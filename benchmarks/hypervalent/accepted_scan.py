"""What a user actually sees for the hypervalent structures RDKit ACCEPTS, through the application's own path (measurement only; follows docs/HYPERVALENT_COVERAGE_DESIGN.md).

`defect_scan.py` calls the registry and the providers directly, which skips `DescriptorService`, and the non-finite guard (WP1) lives there: its NaN flags are the raw output the application already refuses. This runs
every calculator through the SERVICE (`tools/calculator_census.run_census`, whose `observer` hands over each stored result) for SF6, PF5, XeF4, XeF2, SF4, IF5, PCl5 and three embedded centres, with ordinary
controls, and writes one digest per (calculator, molecule): the census class (R ready, L limit, I needs input, S needs setup, F fault), the refusal code or error, and the numbers shown.

    uv run --no-sync python benchmarks/hypervalent/accepted_scan.py <output.json>

It judges nothing: a finite number that looks odd needs an oracle, which is the next stage (`accepted_oracles.py`).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["OPENCHEM_PKA_WORKER"] = "0"

import calculator_census as cc  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

ROWS = [
    ("SF6", "FS(F)(F)(F)(F)F", "star"), ("PF5", "FP(F)(F)(F)F", "star"), ("XeF4", "F[Xe](F)(F)F", "star"), ("XeF2", "F[Xe]F", "star"), ("SF4", "FS(F)(F)F", "star"),
    ("IF5", "FI(F)(F)(F)F", "star"), ("PCl5", "ClP(Cl)(Cl)(Cl)Cl", "star"),
    ("PhSF5", "FS(F)(F)(F)(F)c1ccccc1", "embedded"), ("PIDA", "CC(=O)OI(OC(C)=O)c1ccccc1", "embedded"), ("CH3PF4", "CP(F)(F)(F)F", "embedded"),
    ("sulfate", "[O-]S(=O)(=O)[O-]", "control"), ("DMSO", "CS(C)=O", "control"), ("perchlorate", "[O-]Cl(=O)(=O)=O", "control"), ("ethanol", "CCO", "control"), ("benzene", "c1ccccc1", "control"),
]


def digest(stored) -> dict:
    """The numbers and words one stored result shows, compactly."""
    result = stored.result
    out: dict = {"kind": type(result).__name__, "class": cc.classify_result(result)}
    for attribute in ("error", "error_summary"):
        value = getattr(result, attribute, None)
        if value:
            out[attribute] = str(value)[:200]
    params = getattr(getattr(result, "provenance", None), "parameters", {}) or {}
    if params.get("refusal"):
        out["refusal"] = str(params["refusal"])
    facts = []
    for fact in getattr(getattr(result, "report", result), "facts", None) or []:
        shown = getattr(fact, "display_value", None)
        facts.append([str(getattr(fact, "label", ""))[:60], str(shown)[:60] if shown is not None else str(getattr(fact, "value", ""))[:60]])
    if facts:
        out["facts"] = facts[:14]
    values = getattr(result, "values", None)
    if isinstance(values, dict) and values:
        out["values"] = {str(k): (round(v, 4) if isinstance(v, float) else v) for k, v in list(values.items())[:12]}
    value = getattr(result, "value", None)
    if isinstance(value, (int, float)):
        out["value"] = value
    return out


def _app_conformer(engine, model) -> str:
    """Attach a conformer the way the application does (`search_conformers`, which builds the measured VSEPR shape for these molecules).

    `calculator_census._with_conformer` calls the raw embedder instead, which gives SF6 bonds from 1.41 to 2.48 A and angles of 10 degrees: a geometry the application never produces for these molecules, so every
    geometry-dependent cell of the census on them is an artifact (found 2026-11-30: SF6 showed a 1.74 D dipole on it).
    """
    from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
    from openchem.domain.conformer import ConformerModel

    try:
        pool = search_conformers(RDKitConformerProvider(random_seed=1), engine.mol_from_model(model, allow_hypervalent=True), True, GenerationOptions()).pool
        if not pool:
            return "no conformer"
        mol, energy = pool[0]
        model.conformers.append(ConformerModel(molblock=engine.mol_to_molblock(mol), energy=energy if energy is not None else -1.0, method="vsepr_template" if energy is None else "etkdg"))
    except Exception as exc:  # noqa: BLE001 - recorded
        return f"{type(exc).__name__}: {exc}"[:240]
    return ""


def main(output: str) -> None:
    cc._with_conformer = _app_conformer
    app = QApplication.instance() or QApplication([])
    cc._isolated_environment()
    corpus = [cc.CensusRow(id=i, smiles=s, stratum=g, why="hypervalent scan") for i, s, g in ROWS]
    cells: dict[str, list] = {}

    def observer(column, row, stored):
        cells.setdefault(f"{column}|{row.id}", []).extend(digest(s) for s in stored)

    census = cc.run_census(app, corpus, observer=observer)
    json.dump({"census": {k: {kk: vv for kk, vv in v.items() if kk != "log"} for k, v in census["cells"].items()}, "digests": cells, "rows": census["rows"]}, open(output, "w"), indent=1)
    print(f"{len(census['cells'])} cells, {sum(len(v) for v in cells.values())} stored results -> {output}")


if __name__ == "__main__":
    main(sys.argv[1])
