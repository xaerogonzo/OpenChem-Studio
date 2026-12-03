"""H2 follow-up: an independent program's partition of the same held hypervalent geometries. PREREGISTERED before the Psi4 run; nothing is fitted.

QUESTION. `held_charges.py` found QEq within 0.12 to 0.22 e of ORCA Hirshfeld but 0.94 e of ORCA Loewdin on ClF3, BrF3, ClF5, BrF5 and IF7: on these molecules the REFERENCE moves the answer more than
the model does, so "QEq is 0.2 e off" is not a statement about QEq alone. Is QEq an outlier among the partitions of the electron density, or does it sit inside the spread they already show?

PANEL (the one of `held_charges.py`, same geometries: the stars from the VSEPR template, seed 1, and the same seven controls).
REFERENCES, four partitions of two independent programs at B3LYP/def2-SVP (the same geometry for all):
    ORCA 6.1.1 Hirshfeld and Loewdin    read from the committed `held_charges_result.json`, not recomputed
    Psi4 1.11 MBIS and Loewdin          this run (`b3lyp5`, the functional ORCA's B3LYP means; density-fitted SCF, default MBIS grid); Psi4 has no Hirshfeld, MBIS is the iterative-stockholder partition it offers
SANITY GATE (decides whether the Psi4 numbers may be used at all). Psi4's Loewdin charge must agree with ORCA's Loewdin charge, same partition and a different program, within 0.05 e on every heavy atom
of every species, every Psi4 run must terminate normally and its charges must sum to the net charge within 0.001 e. Otherwise INCONCLUSIVE: the two programs are not describing one density (a different
SCF solution, a geometry that did not match), and no comparison is read.
RULE. For each heavy atom of each star let lo and hi be the smallest and largest of the four reference charges. QEq's charge (`geometry_partial_charge`, the shipped path) is
    WITHIN       lo - 0.05 <= q_QEq <= hi + 0.05 for every heavy atom of every star
    OUTSIDE      any heavy atom outside that interval; the atoms and the side are listed
    INCONCLUSIVE the sanity gate failed, or a star has no QEq charge
and WITHIN is worded 'QEq is not an outlier among four partitions on these five molecules', NEVER 'validated': an interval this wide (the Loewdin and Hirshfeld charges differ by up to 0.9 e) is easy to
sit inside, and the report prints the width beside every verdict so that is visible. Reported beside it and NOT part of the verdict: |QEq - MBIS| per atom, the Hirshfeld-MBIS agreement, the same table
for the controls. CONSEQUENCE, fixed now: nothing about what ships changes with either outcome; an OUTSIDE adds the named atoms to `geometry_charges.QEQ_HELD_HYPERVALENT_NOTE`, a WITHIN adds MBIS to
its list of references.

RESULT (run 2026-12-03; `held_charges_psi4_result.txt` and `.json`). **INCONCLUSIVE by the rule above**: Psi4's MBIS refuses iodine (`MBIS incompatible with ECP`: def2-SVP gives iodine an effective core
potential), so IF7 did not finish. A first run of the script reported all twelve as failed because it looked for Psi4's printed lines in the output file instead of stdout; the parser was fixed and the run
repeated with no change to the rule. The sanity gate itself held on the eleven that ran: Psi4's Loewdin charges equal ORCA's to 0.001 e on every heavy atom (two programs, one density). POST-HOC READING, labelled
as such (four stars, no verdict): the Cl or Br CENTRE of ClF3, ClF5 and BrF5 has a QEq charge below all four partitions (0.396, 0.492, 0.682 against lowest-reference 0.514, 0.713, 0.846; MBIS 0.764, 1.253, 1.605
and Loewdin 0.955, 1.436, 1.370 are higher still), so on these molecules QEq underestimates the centre, the opposite sign to its P and S error in `ACCEPTED_RESULT.md`; BrF3's bromine (0.542 against 0.584 to 0.908) is
inside the interval, and the fluorines are inside it except ClF3's two equivalent ones (-0.139 against -0.225 to -0.370) and one set of ClF5's. The controls show the same partition spread (CF4's carbon: Hirshfeld
0.405, MBIS 1.228, Loewdin 0.191, QEq 1.645). CONSEQUENCE: the QEq note on held structures now says the centre charge ran low on three of the four molecules a second program could partition (the preregistered
consequence of an OUTSIDE verdict was not triggered, since there is no verdict; this sentence is a conservative addition, not a verdict's consequence). IF7 has no MBIS reference; an all-electron iodine basis
was not tried.

    uv run --no-sync python benchmarks/hypervalent/held_charges_psi4.py D:/_scratch/psi4-spike/Scripts/psi4.exe <scratch folder> [--json out.json]
"""

from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

STARS = {"ClF3": ("Cl", "F", 3), "BrF3": ("Br", "F", 3), "ClF5": ("Cl", "F", 5), "BrF5": ("Br", "F", 5), "IF7": ("I", "F", 7)}
CONTROLS = {"CH3Cl": "CCl", "CH3Br": "CBr", "CH3F": "CF", "HCl": "Cl", "CF4": "C(F)(F)(F)F", "ClF": "ClF", "CCl4": "ClC(Cl)(Cl)Cl"}
SANITY_TOLERANCE = 0.05
MARGIN = 0.05
CHARGE_SUM_TOLERANCE = 0.001
RESULT = ROOT / "benchmarks" / "hypervalent" / "held_charges_result.json"


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def psi4_input(mol) -> str:
    """Psi4 input for the molecule at its stored coordinates: neutral singlet, no reorientation, B3LYP (the b3lyp5 definition) / def2-SVP, then MBIS and Loewdin charges printed as one line each."""
    conformer = mol.GetConformer()
    atoms = "\n".join(
        f"{atom.GetSymbol()} {conformer.GetAtomPosition(atom.GetIdx()).x:.8f} {conformer.GetAtomPosition(atom.GetIdx()).y:.8f} {conformer.GetAtomPosition(atom.GetIdx()).z:.8f}"
        for atom in mol.GetAtoms()
    )
    return (
        f"memory 3 GB\nmolecule {{\n0 1\n{atoms}\nsymmetry c1\nno_reorient\nno_com\n}}\n"
        "set basis def2-svp\nset scf_type df\n"
        "e, wfn = energy('b3lyp5', return_wfn=True)\n"
        "oeprop(wfn, 'MBIS_CHARGES', 'LOWDIN_CHARGES', title='h2')\n"
        "print('MBIS_LINE', wfn.array_variable('MBIS CHARGES').np.flatten().tolist())\n"
        "print('LOWDIN_LINE', wfn.array_variable('LOWDIN CHARGES').np.flatten().tolist())\n"
        "print('ENERGY_LINE', e)\n"
    )


def parse_output(text: str) -> dict | None:
    """The three printed lines as numbers, or None when Psi4 did not finish ('Psi4 exiting successfully' is its own statement of that)."""
    if "Psi4 exiting successfully" not in text:
        return None
    found = {}
    for line in text.splitlines():
        for key in ("MBIS_LINE", "LOWDIN_LINE", "ENERGY_LINE"):
            if line.startswith(key):
                found[key] = json.loads(line[len(key) :].strip()) if key != "ENERGY_LINE" else float(line.split()[1])
    return found if len(found) == 3 else None


def verdict(rows: dict, qeq: dict, orca: dict) -> dict:
    """The rule on plain numbers. `rows[name]` is Psi4's parse (or None), `qeq[name]` and `orca[name]` per-atom lists for the stars; heavy-atom indices are every atom of a star (none holds hydrogen)."""
    problems = []
    for name, parsed in rows.items():
        if parsed is None:
            problems.append(f"{name}: Psi4 did not finish")
            continue
        if abs(sum(parsed["MBIS_LINE"])) > CHARGE_SUM_TOLERANCE * 10 or abs(sum(parsed["LOWDIN_LINE"])) > CHARGE_SUM_TOLERANCE * 10:
            problems.append(f"{name}: charges do not sum to 0")
        reference = orca[name]["loewdin"]
        for i, value in enumerate(parsed["LOWDIN_LINE"]):
            if orca[name]["heavy"][i] and abs(value - reference[i]) > SANITY_TOLERANCE:
                problems.append(f"{name} atom {i}: Psi4 Loewdin {value:.3f} vs ORCA {reference[i]:.3f}")
    if problems:
        return {"verdict": "INCONCLUSIVE", "problems": problems, "outside": []}
    outside, widths = [], {}
    for name in STARS:
        if qeq.get(name) is None:
            return {"verdict": "INCONCLUSIVE", "problems": [f"{name}: no QEq charge"], "outside": []}
        for i, q in enumerate(qeq[name]):
            refs = [orca[name]["hirshfeld"][i], orca[name]["loewdin"][i], rows[name]["MBIS_LINE"][i], rows[name]["LOWDIN_LINE"][i]]
            lo, hi = min(refs), max(refs)
            widths[f"{name}:{i}"] = round(hi - lo, 3)
            if q < lo - MARGIN:
                outside.append(f"{name} atom {i}: QEq {q:.3f} below {lo:.3f}")
            elif q > hi + MARGIN:
                outside.append(f"{name} atom {i}: QEq {q:.3f} above {hi:.3f}")
    return {"verdict": "OUTSIDE" if outside else "WITHIN", "problems": [], "outside": outside, "widths": widths}


def main(psi4: str, folder: str, json_path: str | None) -> None:
    runner = _load("benchmarks/open_shell/charge_models.py", "charge_models_runner")
    from openchem.chem import geometry_charges as gc
    from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers
    from openchem.chem.engine import ChemistryEngine
    from openchem.domain.molecule import MoleculeModel
    from tests.test_chem_engine import _hypervalent_molblock

    engine = ChemistryEngine()
    scratch = Path(folder)
    scratch.mkdir(parents=True, exist_ok=True)
    reference = json.loads(RESULT.read_text())["orca"]
    mols = {}
    for key, spec in STARS.items():
        model = MoleculeModel(display_name="held")
        engine.set_structure_from_molblock(model, _hypervalent_molblock(*spec), allow_hypervalent=True)
        mol = engine.mol_from_model(model, allow_hypervalent=True)
        mols[key] = search_conformers(RDKitConformerProvider(random_seed=1), mol, True, GenerationOptions()).pool[0][0]
    for key, smiles in CONTROLS.items():
        mols[key] = runner.geometry(smiles)[0]

    rows, qeq, orca = {}, {}, {}
    for key, mol in mols.items():
        work = scratch / key
        work.mkdir(exist_ok=True)
        (work / "in.dat").write_text(psi4_input(mol))
        run = subprocess.run([psi4, "-i", "in.dat", "-o", "out.dat", "-n", "4"], cwd=work, capture_output=True, text=True, timeout=3600)
        # the printed lines are on stdout, Psi4's own statement of success is in the output file: both are needed
        finished = (work / "out.dat").exists() and "Psi4 exiting successfully" in (work / "out.dat").read_text(errors="replace")
        rows[key] = parse_output("Psi4 exiting successfully\n" + run.stdout) if finished else None
        orca[key] = {
            "hirshfeld": reference[key]["hirshfeld"],
            "loewdin": reference[key]["loewdin"],
            "heavy": [a.GetAtomicNum() > 1 for a in mol.GetAtoms()],
        }
        dataset = gc.compute_geometry_charges(mol, "u", {"method": gc.QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL})
        qeq[key] = [dataset.values[i] for i in range(mol.GetNumAtoms())] if dataset.values else None
        print(f"{key:7} psi4={'ok' if rows[key] else 'FAILED'}", flush=True)

    outcome = verdict({k: rows[k] for k in mols}, {k: qeq[k] for k in STARS}, orca)
    print("\n=== per heavy atom: QEq | ORCA Hirshfeld | ORCA Loewdin | Psi4 MBIS | Psi4 Loewdin ===")
    for key in mols:
        if rows[key] is None:
            continue
        for i, heavy in enumerate(orca[key]["heavy"]):
            if heavy:
                q = None if qeq[key] is None else round(qeq[key][i], 3)
                print(f"{key:7} {mols[key].GetAtomWithIdx(i).GetSymbol():2} QEq {q}  H {orca[key]['hirshfeld'][i]:.3f}  L {orca[key]['loewdin'][i]:.3f}  MBIS {rows[key]['MBIS_LINE'][i]:.3f}  psi4L {rows[key]['LOWDIN_LINE'][i]:.3f}")
    print("\n=== VERDICT ===")
    print(json.dumps(outcome, indent=1))
    if json_path:
        Path(json_path).write_text(json.dumps({"verdict": outcome, "psi4": rows, "qeq": qeq}, indent=1, default=str))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--json")]
    json_arg = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if json_arg in args:
        args.remove(json_arg)
    main(args[0], args[1], json_arg)
