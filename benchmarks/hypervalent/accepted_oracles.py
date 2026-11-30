"""PREREGISTRATION and runner: the partial-charge models on hypervalent structures RDKit ACCEPTS (measurement only; stage 2 of `accepted_scan.py`).

Rule written and committed BEFORE the run. Question: is each charge model's error on a hypervalent centre or its ligands larger than its own error on ordinary closed-shell molecules?

    stars     SF6, PF5, XeF4, XeF2, SF4, IF5, PCl5 (one hypervalent centre, terminal ligands; the application's own conformer path, which builds the measured VSEPR shape)
    controls  ethanol, benzene, DMSO, trimethyl phosphate, dimethyl sulfone, methyl chloride, acetonitrile, water (ordinary elements and valences)
    models    the five of `benchmarks/open_shell/charge_models_rule.MEASURED_MODELS` (Gasteiger read RAW, so a NaN is undefined and never a zero)
    reference ORCA 6.1.1 Hirshfeld, B3LYP/def2-SVP, IntAcc 6.0, the same geometry (deciding); Loewdin beside it (sensitivity only, cannot change the verdict)

    E_stars(model)    = max over the stars' HEAVY atoms of |q_model - q_ORCA|     (hydrogens: none in the stars)
    E_controls(model) = the same over the controls' heavy atoms
    PASS          E_stars <= E_controls + 0.05 e   (the model is no worse on a hypervalent structure than on an ordinary one; the 0.05 is the tolerance of the radical measurement)
    FAIL          E_stars >  E_controls + 0.05 e
    REFUSED       the model returned no charges for a star: listed per molecule, outside the maximum (a refusal is the model's own answer, not an error)
    INCONCLUSIVE  fewer than three stars were answered, or any answered number is non-finite, or a reference table was refused

A PASS is worded 'no worse than on ordinary molecules on this panel', never 'validated'. Nothing in the application changes in this stage.

    uv run --no-sync python benchmarks/hypervalent/accepted_oracles.py D:/ORCA/orca.exe <scratch folder> [--json out.json]
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

TOLERANCE_E = 0.05
MIN_STARS_ANSWERED = 3

STARS = {
    "SF6": "FS(F)(F)(F)(F)F", "PF5": "FP(F)(F)(F)F", "XeF4": "F[Xe](F)(F)F", "XeF2": "F[Xe]F", "SF4": "FS(F)(F)F", "IF5": "FI(F)(F)(F)F", "PCl5": "ClP(Cl)(Cl)(Cl)Cl",
}
CONTROLS = {
    "ethanol": "CCO", "benzene": "c1ccccc1", "DMSO": "CS(C)=O", "TMP": "COP(=O)(OC)OC", "dimethyl_sulfone": "CS(C)(=O)=O", "methyl_chloride": "CCl", "acetonitrile": "CC#N", "water": "O",
}
PASS, FAIL, INCONCLUSIVE = "PASS", "FAIL", "INCONCLUSIVE"


def worst_error(errors: list[float]) -> float | None:
    """The largest absolute error, or None when there is none or one is not finite."""
    if not errors or any(not math.isfinite(e) for e in errors):
        return None
    return max(errors)


def verdict(star_errors: dict[str, list[float] | None], control_errors: list[float]) -> tuple[str, float | None, float | None]:
    """(verdict, E_stars, E_controls). `star_errors` maps a star to its per-atom absolute errors, or None when the model refused it."""
    answered = {name: errs for name, errs in star_errors.items() if errs is not None}
    stars = [e for errs in answered.values() for e in errs]
    e_stars, e_controls = worst_error(stars), worst_error(control_errors)
    if len(answered) < MIN_STARS_ANSWERED or e_stars is None or e_controls is None:
        return INCONCLUSIVE, e_stars, e_controls
    return (PASS if round(e_stars, 9) <= round(e_controls + TOLERANCE_E, 9) else FAIL), e_stars, e_controls


def main(orca: str, folder: str, json_path: str | None) -> None:
    spec = importlib.util.spec_from_file_location("charge_models_runner", ROOT / "benchmarks" / "open_shell" / "charge_models.py")
    runner = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = runner
    spec.loader.exec_module(runner)
    models = runner.rule.MEASURED_MODELS
    scratch = Path(folder)
    scratch.mkdir(parents=True, exist_ok=True)

    species: dict[str, dict] = {}

    def measure(key: str, smiles: str) -> dict:
        mol, source = runner.geometry(smiles)
        charge = sum(a.GetFormalCharge() for a in mol.GetAtoms())
        orca_result = runner.run_orca(orca, scratch, key, mol, charge, 1)
        species[key] = {"mol": mol, "source": source, "orca": orca_result, "models": runner.model_charges(mol)}
        print(f"{key:18} {source:28} sum={orca_result['charge_sum']} {'PROBLEMS: ' + '; '.join(orca_result['problems']) if orca_result['problems'] else 'ok'}", flush=True)
        return species[key]

    for key, smiles in {**STARS, **CONTROLS}.items():
        measure(key, smiles)

    def errors_of(key: str, model: str, scheme: str):
        item = species[key]
        reference = item["orca"][scheme]
        charges = item["models"][model]
        if reference is None or isinstance(charges, str):
            return None
        heavy = [i for i, a in enumerate(item["mol"].GetAtoms()) if a.GetAtomicNum() > 1]
        out = []
        for i in heavy:
            q = charges.get(i)
            out.append(math.nan if q is None else abs(q - reference[i]))
        return out

    results: dict = {}
    print("\n=== per-atom detail, Hirshfeld (heavy atoms; model q / ORCA q) ===")
    for key in STARS:
        item = species[key]
        heavy = [i for i, a in enumerate(item["mol"].GetAtoms()) if a.GetAtomicNum() > 1]
        ref = item["orca"]["hirshfeld"]
        print(f"{key}: ORCA {[round(ref[i], 3) for i in heavy] if ref else None}")
        for model in models:
            charges = item["models"][model]
            print(f"   {model:40} {charges if isinstance(charges, str) else [None if charges.get(i) is None else round(charges[i], 3) for i in heavy]}")
    print("\n=== VERDICTS ===")
    for scheme in ("hirshfeld", "loewdin"):
        for model in models:
            star_errors = {k: errors_of(k, model, scheme) for k in STARS}
            control_errors = [e for k in CONTROLS for e in (errors_of(k, model, scheme) or [])]
            outcome, e_stars, e_controls = verdict(star_errors, control_errors)
            refused = [k for k, v in star_errors.items() if v is None]
            results[f"{scheme}:{model}"] = {"verdict": outcome, "E_stars": e_stars, "E_controls": e_controls, "refused_stars": refused}
            fmt = lambda x: "-" if x is None else f"{x:.3f}"  # noqa: E731
            print(f"{scheme:10} {model:40} {outcome:13} E_stars={fmt(e_stars)} E_controls={fmt(e_controls)} refused={refused}")
    if json_path:
        Path(json_path).write_text(json.dumps({"verdicts": results, "orca": {k: {kk: vv for kk, vv in v["orca"].items()} for k, v in species.items()}}, indent=1, default=str))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--json")]
    json_arg = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if json_arg in args:
        args.remove(json_arg)
    main(args[0], args[1], json_arg)
