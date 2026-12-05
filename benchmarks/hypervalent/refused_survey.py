"""Survey: every registry calculator NOT in HYPERVALENT_VERIFIED_CALCULATORS, run on the held structures.

Question: which refused calculators are worth verifying next? This script verifies nothing. For each calculator it
records, on ClF3, BrF3, ClF5, BrF5 and IF7 handed the held (unsanitised) Mol with its VSEPR conformer:
  * what it does today through the application path (the boundary refuses: HYPERVALENT_UNSUPPORTED), and
  * what it returns when the boundary is bypassed (`registry.compute` directly): refused by itself, exception,
    non-finite number, or a number.
A number that merely exists is NOT a pass; the last column of the report is a ranking aid, not a verdict.

    uv run --no-sync python benchmarks/hypervalent/refused_survey.py [out.json]
"""
import json
import math
import os
import sys
import warnings

warnings.filterwarnings("ignore")
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[2])
sys.path.insert(0, ROOT)
sys.path.insert(0, str(Path(ROOT) / "tools"))
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["OPENCHEM_PKA_WORKER"] = "0"
from PySide6.QtWidgets import QApplication

app = QApplication.instance() or QApplication([])
import calculator_census as cc

cc._isolated_environment()

from openchem.bootstrap import build_service_container
from openchem.chem.calculation_input import HYPERVALENT_VERIFIED_CALCULATORS
from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
from openchem.domain.calculator import CalculationRefusal, RegistryExecution
from openchem.domain.molecule import MoleculeModel
from tests.test_chem_engine import _hypervalent_molblock

HELD = {"ClF3": ("Cl", "F", 3), "BrF3": ("Br", "F", 3), "ClF5": ("Cl", "F", 5), "BrF5": ("Br", "F", 5), "IF7": ("I", "F", 7)}

container = build_service_container()
engine = container.chemistry_engine
registry = container.descriptor_service._calculator_registry
defs = [d for c in registry.categories() for d in registry.by_category(c) if isinstance(d.execution, RegistryExecution)]
todo = [d for d in defs if d.calculator_id not in HYPERVALENT_VERIFIED_CALCULATORS]

mols = {}
for name, spec in HELD.items():
    model = MoleculeModel(display_name=name)
    engine.set_structure_from_molblock(model, _hypervalent_molblock(*spec), allow_hypervalent=True)
    mol = engine.mol_from_model(model, allow_hypervalent=True)
    mols[name] = search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]


def nonfinite(obj, depth=0):
    if depth > 4:
        return False
    if isinstance(obj, float):
        return not math.isfinite(obj)
    if isinstance(obj, dict):
        return any(nonfinite(v, depth + 1) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(nonfinite(v, depth + 1) for v in obj)
    return False


def summary(result):
    values = getattr(result, "values", None)
    if isinstance(values, dict) and values:
        return {k: (round(v, 4) if isinstance(v, float) else str(v)[:30]) for k, v in list(values.items())[:3]}
    report = getattr(result, "report", None)
    facts = getattr(report, "facts", None) or []
    if facts:
        return {str(f.label)[:30]: str(f.display_value)[:30] for f in facts[:3]}
    return {"repr": repr(result)[:160]}


rows = []
for d in todo:
    params = {p.name: p.default for p in d.parameters}
    row = {"id": d.calculator_id, "category": str(d.category), "per_molecule": {}}
    for name, mol in mols.items():
        try:
            result = registry.compute(d.calculator_id, mol, "u", params)
        except CalculationRefusal as e:
            row["per_molecule"][name] = {"outcome": "self_refused", "detail": str(e)[:90]}
            continue
        except Exception as e:  # noqa: BLE001
            row["per_molecule"][name] = {"outcome": "exception", "detail": f"{type(e).__name__}: {str(e)[:80]}"}
            continue
        p = getattr(getattr(result, "provenance", None), "parameters", {}) or {}
        if p.get("refusal"):
            row["per_molecule"][name] = {"outcome": "self_refused", "detail": str(p.get("refusal"))[:90]}
            continue
        bad = nonfinite(getattr(result, "values", None))
        row["per_molecule"][name] = {"outcome": "non_finite" if bad else "number", "detail": summary(result)}
    rows.append(row)

out = {"held": list(HELD), "n_registry": len(defs), "n_verified": len(HYPERVALENT_VERIFIED_CALCULATORS), "rows": rows}
print(f"registry={len(defs)} verified={len(HYPERVALENT_VERIFIED_CALCULATORS)} surveyed={len(rows)}")
for r in rows:
    outcomes = sorted({v["outcome"] for v in r["per_molecule"].values()})
    first = next(iter(r["per_molecule"].values()))
    print(f"{r['id']:38} {','.join(outcomes):24} {first['detail'] if first['outcome'] != 'number' else first['detail']}")
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
