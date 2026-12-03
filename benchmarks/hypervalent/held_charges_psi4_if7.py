"""AMENDMENT 1 to `held_charges_psi4.py`: IF7 with an all-electron iodine basis. PREREGISTERED before the IF7 runs below; nothing is fitted.

WHY. The preregistered run was INCONCLUSIVE only because Psi4's MBIS refuses an effective core potential and def2-SVP gives iodine one (`held_charges_psi4_result.txt`). The other eleven species ran and the
sanity gate held on them. This amendment gives IF7 a reference without an ECP, so the rule can be read over all five stars.
WHAT CHANGES (and only this). For IF7, iodine uses the all-electron DZVP basis of Psi4's library (`dzvp.gbs`, Godbout et al.'s DFT-orbital DZVP) in BOTH programs, and fluorine stays def2-SVP; the ORCA
reference for IF7 is therefore REPEATED with the same basis (Hirshfeld and Loewdin, `NewGTO I` and `NewECP I end` so no core potential remains; the electron count is checked to be 53 + 63 = 116). The four
other stars, the controls, the geometry (VSEPR template, seed 1), the functional (B3LYP; `b3lyp5` in Psi4), the rule (the 0.05 e sanity gate, the four-reference interval, the 0.05 e margin, WITHIN / OUTSIDE /
INCONCLUSIVE) and the words a WITHIN may carry are exactly those of `held_charges_psi4.py`. The IF7 gate compares Psi4 Loewdin with the NEW ORCA Loewdin, so it tests the two programs on the same basis.
KNOWN LIMITS, stated now: DZVP is a smaller basis than def2-SVP on iodine and has no relativistic treatment, which matters for iodine's absolute charge; this is a comparison of partitions and of QEq against
them, not a statement about IF7's true charge, and the IF7 reference is a different basis from the other four.
DEVIATION, stated after the first attempt: Psi4's MBIS stopped at 3.2e-8 against its default threshold of 1e-8 after 500 iterations and raised, so for IF7 `mbis_d_convergence` is 1e-6 (a numerical
setting the preregistration did not fix; charges to three decimals are what is read). The rule is untouched.
CONSEQUENCE. The amended verdict is the rule applied to all five stars (four from the original run, IF7 from this one). If it is WITHIN or OUTSIDE it is reported beside the original INCONCLUSIVE, never in place of
it. The shipped QEq note is changed only if an IF7 atom is OUTSIDE (the atom is named).

RESULT (run 2026-12-03; `held_charges_psi4_if7_result.txt` and `.json`). ORCA terminated normally with 116 electrons (no core potential); Psi4 finished after the stated MBIS deviation; the IF7 sanity gate held
(Psi4 Loewdin 1.652 against ORCA 1.653 on iodine, every fluorine within 0.001). **AMENDED VERDICT, the rule over all five stars: OUTSIDE.** Outside the four-reference interval plus 0.05 e: the Cl or Br CENTRE of ClF3
(QEq 0.396, lowest reference 0.514), ClF5 (0.492 against 0.713) and BrF5 (0.682 against 0.846), two fluorines of ClF3 (-0.139 against -0.225 or more negative) and four of ClF5 (-0.102 against -0.157 or more
negative); in every case QEq is on the side of less charge, never more. Inside it: BrF3 entirely, every IF7 atom (iodine QEq 1.114 against 1.035 to 2.894; MBIS puts 2.894 on iodine, Hirshfeld 1.035) and the
remaining fluorines. The interval is wide (0.11 to 0.76 e on a halogen centre, 1.86 e on iodine), which is why inside means little; outside means QEq is under-charged against every partition tried. The original
verdict (INCONCLUSIVE, `held_charges_psi4.py`) stands beside this one. The shipped QEq note is NOT changed by the preregistered consequence (no IF7 atom is outside), but its wording was already a lower bound
for the Cl or Br centre, which this result now supports by the rule instead of by a post-hoc reading; it also now says the fluorines of ClF3 and ClF5 run less negative. Limits: DZVP on iodine is a smaller,
non-relativistic basis, and the IF7 reference is a different basis from the other four.

    uv run --no-sync python benchmarks/hypervalent/held_charges_psi4_if7.py D:/ORCA/orca.exe D:/_scratch/psi4-spike/Scripts/psi4.exe <scratch folder> [--json out.json]
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

DZVP = Path("D:/_scratch/psi4-spike/Library/share/psi4/basis/dzvp.gbs")
EXPECTED_ELECTRONS = 53 + 7 * 9
ORIGINAL = ROOT / "benchmarks" / "hypervalent" / "held_charges_psi4_result.json"
ORCA_REFERENCE = ROOT / "benchmarks" / "hypervalent" / "held_charges_result.json"


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def iodine_orca_block() -> str:
    """Iodine's DZVP shells from Psi4's library file, in ORCA's `NewGTO` form (a Fortran 'D' exponent marker is read as 'E')."""
    match = re.search(r"^I +0 *\n(.*?)^\*\*\*\*", DZVP.read_text(), re.S | re.M)
    lines, out, i = match.group(1).strip().splitlines(), [], 0
    while i < len(lines):
        kind, count, _ = lines[i].split()
        i += 1
        out.append(f"  {kind} {int(count)}")
        for k in range(int(count)):
            exponent, coefficient = lines[i].split()
            i += 1
            out.append(f"   {k + 1} {exponent.replace('D', 'E')} {coefficient.replace('D', 'E')}")
    return "\n".join(out)


def main(orca: str, psi4: str, folder: str, json_path: str | None) -> None:
    runner = _load("benchmarks/open_shell/charge_models.py", "charge_models_runner")
    first = _load("benchmarks/hypervalent/held_charges_psi4.py", "held_charges_psi4_first")
    from openchem.chem import geometry_charges as gc
    from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
    from openchem.chem.engine import ChemistryEngine
    from openchem.domain.molecule import MoleculeModel
    from tests.test_chem_engine import _hypervalent_molblock

    block = iodine_orca_block()

    class AllElectronIodine(runner.OrcaQuantumEngineProvider):
        def build_input(self, *args, **kwargs):
            head, *rest = super().build_input(*args, **kwargs).split("\n")
            return "\n".join([head, "%basis", "  NewGTO I", block, "  end", "  NewECP I", "  end", "end", *rest])

    runner.OrcaQuantumEngineProvider = AllElectronIodine

    engine = ChemistryEngine()
    model = MoleculeModel(display_name="held")
    engine.set_structure_from_molblock(model, _hypervalent_molblock(*first.STARS["IF7"]), allow_hypervalent=True)
    mol = engine.mol_from_model(model, allow_hypervalent=True)
    mol = search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]
    scratch = Path(folder)
    scratch.mkdir(parents=True, exist_ok=True)

    reference = runner.run_orca(orca, scratch, "IF7_ae", mol, 0, 1)
    out = (scratch / "IF7_ae" / "job.out").read_text()
    electrons = re.search(r"Number of Electrons\s+NEL\s+\.\.\.\.\s+(\d+)", out)
    if not electrons or int(electrons.group(1)) != EXPECTED_ELECTRONS:
        reference["problems"].append(f"ORCA electron count {electrons.group(1) if electrons else None}, expected {EXPECTED_ELECTRONS}: a core potential remained")
    print("ORCA IF7 all-electron:", "ok" if not reference["problems"] else reference["problems"], flush=True)

    work = scratch / "IF7_psi4"
    work.mkdir(exist_ok=True)
    text = first.psi4_input(mol).replace("set basis def2-svp\n", "basis {\n  assign def2-svp\n  assign I dzvp\n}\nset df_basis_scf def2-universal-jkfit\nset mbis_d_convergence 1.0e-6\n")
    (work / "in.dat").write_text(text)
    run = subprocess.run([psi4, "-i", "in.dat", "-o", "out.dat", "-n", "4"], cwd=work, capture_output=True, text=True, timeout=3600)
    finished = (work / "out.dat").exists() and "Psi4 exiting successfully" in (work / "out.dat").read_text(errors="replace")
    parsed = first.parse_output("Psi4 exiting successfully\n" + run.stdout) if finished else None
    print("Psi4 IF7 all-electron:", "ok" if parsed else "FAILED", flush=True)

    original = json.loads(ORIGINAL.read_text())
    rows = dict(original["psi4"])
    rows["IF7"] = parsed
    orca_old = json.loads(ORCA_REFERENCE.read_text())["orca"]
    orca = {}
    for key in rows:
        source = reference if key == "IF7" else orca_old[key]
        heavy = [a.GetAtomicNum() > 1 for a in mol.GetAtoms()] if key == "IF7" else [True] * len(source["hirshfeld"])
        orca[key] = {"hirshfeld": source["hirshfeld"], "loewdin": source["loewdin"], "heavy": heavy}
    # controls hold hydrogens in two molecules: the stored mask is rebuilt from the original run's element order
    for key, smiles in first.CONTROLS.items():
        orca[key]["heavy"] = [a.GetAtomicNum() > 1 for a in runner.geometry(smiles)[0].GetAtoms()]
    qeq = {k: v for k, v in original["qeq"].items() if k in first.STARS}
    dataset = gc.compute_geometry_charges(mol, "u", {"method": gc.QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL})
    qeq["IF7"] = [dataset.values[i] for i in range(mol.GetNumAtoms())] if dataset.values else None
    if reference["problems"]:
        outcome = {"verdict": "INCONCLUSIVE", "problems": ["IF7 ORCA reference: " + "; ".join(reference["problems"])], "outside": []}
    else:
        outcome = first.verdict(rows, qeq, orca)
    print("\n=== IF7 (all-electron iodine): QEq | ORCA Hirshfeld | ORCA Loewdin | Psi4 MBIS | Psi4 Loewdin ===")
    for i, atom in enumerate(mol.GetAtoms()):
        if parsed and reference["hirshfeld"]:
            print(f"{atom.GetSymbol():2} QEq {qeq['IF7'][i]:.3f}  H {reference['hirshfeld'][i]:.3f}  L {reference['loewdin'][i]:.3f}  MBIS {parsed['MBIS_LINE'][i]:.3f}  psi4L {parsed['LOWDIN_LINE'][i]:.3f}")
    print("\n=== AMENDED VERDICT (all five stars) ===")
    print(json.dumps(outcome, indent=1))
    if json_path:
        Path(json_path).write_text(json.dumps({"verdict": outcome, "if7_orca": reference, "if7_psi4": parsed, "qeq_if7": qeq["IF7"]}, indent=1, default=str))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--json")]
    json_arg = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if json_arg in args:
        args.remove(json_arg)
    main(args[0], args[1], args[2], json_arg)
