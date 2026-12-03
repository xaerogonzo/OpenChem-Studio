"""H2: partial-charge models on the hypervalent structures RDKit REFUSES (Cl(III), Br(III), Cl(V), Br(V), I(VII), Xe). PREREGISTERED before the ORCA run; nothing is fitted.

QUESTION. `accepted_oracles.py` measured the charge models on the hypervalent centres RDKit accepts (SF6, PF5, XeF4...). The ones it refuses (ClF3, BrF3, ClF5, BrF5, IF7) are held by the
application's hypervalent path and reach no charge model at all today: Gasteiger is undefined, the three EEM sets refuse the element, and QEq (Rappe and Goddard 1991, Table I: 16 elements, among
them F, Cl, Br, I, P and S, but NOT Xe) has parameters for every atom of these molecules. Is there ANY published parameter set that describes these centres, measured against an independent
calculation? The sets are: Gasteiger-Marsili (RDKit's parameters: no value for a three- or five-coordinate halogen), Bultinck 2002 and Ionescu 2013 EEM (no Cl, Br, I or F for Ionescu; no Cl(III)
type in either), Jirouskova 2009 and Ccd2016 NEEMP (typed by element and bond order: no hypervalent halogen type), QEq. The held literature (`tools/library_index.py`, 2026-12-03: `hypervalent` near `charge*`, and `electronegativity equalization | charge equilibration | EEM` near
`xenon | hypervalent | bromine`) holds no charge-model parameters for Cl(III), Br(III) or xenon (its one hypervalent-charge paper, De Proft 2002, is about the Hirshfeld REFERENCE); a fitted set
would be this project's own model and is NOT part of this measurement.

PANEL (fixed now).
    stars     ClF3, BrF3, ClF5, BrF5, IF7 (the application's own conformer path: the measured VSEPR template, `search_conformers`), one centre each
    controls  CH3Cl, CH3Br, CH3F, HCl, CF4, ClF, CCl4 (ordinary valences of the same halogens)
    reference ORCA 6.1.1 Hirshfeld, B3LYP/def2-SVP, IntAcc 6.0, the same geometry (deciding); Loewdin beside it (sensitivity only, cannot change the verdict)
    models    the five of `benchmarks/open_shell/charge_models_rule.MEASURED_MODELS`, Gasteiger read RAW (a NaN is undefined, never a zero)
RULE (the one of `accepted_oracles.py`, unchanged).
    E_stars(model)    = max over the stars' HEAVY atoms of |q_model - q_ORCA|; E_controls the same over the controls' heavy atoms
    PASS          E_stars <= E_controls + 0.05 e and at least three stars answered
    FAIL          E_stars >  E_controls + 0.05 e
    REFUSED       the model returned no charges for a star: listed, outside the maximum
    INCONCLUSIVE  fewer than three stars answered, a non-finite number, or a refused reference table
A PASS is worded 'no worse than on ordinary molecules on this panel', never 'validated'. A model that FAILS or REFUSES stays refused on these structures; xenon has no parameter in any set held and stays
refused. Nothing is added to `HYPERVALENT_VERIFIED_CALCULATORS` unless a model PASSES.

RESULT (run 2026-12-03, real ORCA 6.1.1; `held_charges_result.txt` and `.json`; all 12 references accepted, Hirshfeld charges summing to 0 within 0.0001 e). Gasteiger: undefined (None) on every atom of all five
stars. Bultinck and both Ionescu sets: refused (no Cl, Br, I or F parameter). QEq: answered all five. Against Hirshfeld, QEq's largest star error is 0.221 e (the centre of ClF5, 0.492 against 0.713); ClF3
0.118 on Cl, BrF3 0.042 on Br, BrF5 0.164, IF7 0.117. By the rule QEq is a PASS (E_stars 0.221 against E_controls 1.240). READ THAT PASS FOR WHAT IT IS: the controls' error is 1.24 e because QEq puts
1.65 e on the carbon of CF4 where Hirshfeld puts 0.41, so the bar the stars had to clear was about 1.3 e, which any answer passes. Against Loewdin (sensitivity only) the star error is 0.944 e: the answer
depends on the partition more than on the model. This is the same reference dependence `ACCEPTED_RESULT.md` found for P and S. DECISION: no published parameter set exists for Cl(III), Br(III) or xenon (QEq's
Table I stops at 16 elements without Xe); QEq alone computes on these halogens, to a measured 0.12 to 0.22 e of Hirshfeld and 0.94 e of Loewdin, which is not a validation, so the rule is not read as a validation.
OWNER DECISION, same day: ship QEq alone anyway, with that error stated beside the result (`geometry_charges.QEQ_HELD_HYPERVALENT_NOTE`), `geometry_partial_charge` added to
`HYPERVALENT_VERIFIED_CALCULATORS` and every other method refused on a held structure (`REFUSE_HELD_HYPERVALENT_METHOD`); `tests/test_held_charges.py`. Details in `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` H2.

    uv run --no-sync python benchmarks/hypervalent/held_charges.py D:/ORCA/orca.exe <scratch folder> [--json out.json]
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

STARS = {"ClF3": ("Cl", "F", 3), "BrF3": ("Br", "F", 3), "ClF5": ("Cl", "F", 5), "BrF5": ("Br", "F", 5), "IF7": ("I", "F", 7)}
CONTROLS = {"CH3Cl": "CCl", "CH3Br": "CBr", "CH3F": "CF", "HCl": "Cl", "CF4": "C(F)(F)(F)F", "ClF": "ClF", "CCl4": "ClC(Cl)(Cl)Cl"}


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main(orca: str, folder: str, json_path: str | None) -> None:
    runner = _load("benchmarks/open_shell/charge_models.py", "charge_models_runner")
    judge = _load("benchmarks/hypervalent/accepted_oracles.py", "accepted_oracles_judge")
    from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
    from openchem.chem.engine import ChemistryEngine
    from openchem.domain.molecule import MoleculeModel
    from tests.test_chem_engine import _hypervalent_molblock

    engine = ChemistryEngine()
    scratch = Path(folder)
    scratch.mkdir(parents=True, exist_ok=True)
    models = runner.rule.MEASURED_MODELS
    species: dict[str, dict] = {}

    def held(spec):
        model = MoleculeModel(display_name="held")
        engine.set_structure_from_molblock(model, _hypervalent_molblock(*spec), allow_hypervalent=True)
        mol = engine.mol_from_model(model, allow_hypervalent=True)
        return search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]

    def measure(key: str, mol, source: str) -> None:
        reference = runner.run_orca(orca, scratch, key, mol, 0, 1)
        species[key] = {"mol": mol, "source": source, "orca": reference, "models": runner.model_charges(mol)}
        print(f"{key:8} {source:24} sum={reference['charge_sum']} {'PROBLEMS: ' + '; '.join(reference['problems']) if reference['problems'] else 'ok'}", flush=True)

    for key, spec in STARS.items():
        measure(key, held(spec), "VSEPR template (held)")
    for key, smiles in CONTROLS.items():
        mol, source = runner.geometry(smiles)
        measure(key, mol, source)

    def errors_of(key: str, model: str, scheme: str):
        item = species[key]
        reference, charges = item["orca"][scheme], item["models"][model]
        if reference is None or isinstance(charges, str):
            return None
        heavy = [i for i, a in enumerate(item["mol"].GetAtoms()) if a.GetAtomicNum() > 1]
        return [math.nan if charges.get(i) is None else abs(charges[i] - reference[i]) for i in heavy]

    results: dict = {}
    print("\n=== per-atom detail, Hirshfeld (heavy atoms; ORCA, then each model) ===")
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
            outcome, e_stars, e_controls = judge.verdict(star_errors, control_errors)
            refused = [k for k, v in star_errors.items() if v is None]
            results[f"{scheme}:{model}"] = {"verdict": outcome, "E_stars": e_stars, "E_controls": e_controls, "refused_stars": refused}
            fmt = lambda x: "-" if x is None else f"{x:.3f}"  # noqa: E731
            print(f"{scheme:10} {model:40} {outcome:13} E_stars={fmt(e_stars)} E_controls={fmt(e_controls)} refused={refused}")
    if json_path:
        Path(json_path).write_text(json.dumps({"verdicts": results, "orca": {k: v["orca"] for k, v in species.items()}}, indent=1, default=str))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--json")]
    json_arg = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if json_arg in args:
        args.remove(json_arg)
    main(args[0], args[1], json_arg)
