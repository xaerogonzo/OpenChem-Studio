"""OS6: simple Hueckel on a nitroxide, held against ORCA's unpaired-electron distribution. PREREGISTERED before the ORCA run (rule below; the parameters are not fitted).

WHAT IS CLAIMED. `chem/huckel.py` used to refuse every radical on a heteroatom. A nitroxide R2N-O. has a three-electron, two-centre pi system (the nitrogen's lone pair and the oxygen's
unpaired electron), which simple Hueckel can describe with real heteroatom parameters. The parameters are Streitwieser's Table 3 (Molecular Orbital Theory for Organic Chemists, 1961,
p. 135), taken as printed and NOT adjusted: amine-type nitrogen h = 1.5 with k(C-N) = 0.8, one-electron oxygen h = 1.0, k(N-O) = 0.7 (`huckel.NITROXIDE_*`). The singly occupied orbital's
squared coefficient on an atom is Hueckel's spin density. (Before this file was written the two-centre values for dimethylnitroxide, N 0.332 and O 0.668, had been computed; nothing
below was chosen to make them pass.)

QUESTION. Does that spin density agree with an independent calculation's unpaired-electron distribution on the nitroxide's own N and O?

REFERENCE. ORCA 6.1.1 UKS, B3LYP/def2-SVP, IntAcc 6.0, the geometry the application builds (`search_conformers`); the Loewdin atomic spin population of each atom (deciding). The Mulliken spin
population is a sensitivity row only and cannot change the verdict. Hueckel is pi-only and ORCA's number is the whole atom's unpaired density; for a nitroxide the sigma part is small and that
mismatch is the stated limit of the comparison, not corrected for.

PANEL (fixed now): dimethylnitroxide, di-tert-butylnitroxide, TEMPO, phenyl tert-butyl nitroxide, diphenylnitroxide.

    D(atom)   = |rho_Hueckel(atom) - rho_ORCA(atom)|, for the nitroxide N and the nitroxide O
    PASS          every answered molecule has D(N) <= 0.15 and D(O) <= 0.15 (inclusive), and at least four of the five were answered
    FAIL          any answered molecule has D(N) > 0.15 or D(O) > 0.15
    INCONCLUSIVE  fewer than four were answered, or a reference was refused (not normal termination, SCF unconverged, wrong echoed charge/multiplicity, atom order differs, or the spin
                  populations do not sum to the unpaired-electron count within 0.05)
Reported beside, outside the verdict: the sum of the Hueckel spin density over atoms that are not N or O against ORCA's, and the ordering O > N in both.

On PASS the calculator reports the spin density with its note ('pi-only simple-Huckel figure, not a computed spin population'). On FAIL the nitroxide stays refused (the old `OPEN_SHELL` refusal)
and the numbers are recorded here. Nothing else in the application changes.

    uv run --no-sync python benchmarks/open_shell/huckel_nitroxide.py D:/ORCA/orca.exe <scratch folder> [--arm 2] [--json out.json]

ARM 1 RESULT (run 2026-12-03, real ORCA 6.1.1, `huckel_nitroxide_arm1_result.json`): FAIL. All five references were accepted (<S**2> 0.753 to 0.759). Dialkyl nitroxides agreed: dimethyl D(N) 0.090 and
D(O) 0.042, di-tert-butyl 0.022 and 0.027, TEMPO 0.028 and 0.024. The aryl nitroxides did not: phenyl tert-butyl D(O) 0.129 (inside the rule) and diphenyl D(O) 0.214 (outside). Hueckel puts 0.246 and 0.387
of the unpaired electron on the rings against ORCA's 0.093 and 0.158: simple Hueckel over-delocalises into the ring, and that is the measured reason. By the rule above the nitroxide stays refused.

ARM 2 (PREREGISTERED after arm 1 and before it was run, NARROWING the scope, which is a post-hoc choice and is labelled as one): a nitroxide whose nitrogen has NO substituent in the pi system, so that its pi
system is the N-O pair alone (`huckel.nitroxide_groups`, scope `pair_only`). Fresh panel, none of arm 1's: PROXYL (`CC1(C)CCC(C)(C)N1[O]`), diethylnitroxide, TEMPOL, 4-methoxy-TEMPO. The same reference and the
same D <= 0.15 on N and O; PASS needs all answered molecules inside it and at least three of four answered; INCONCLUSIVE otherwise. On PASS the calculator accepts exactly that scope (arm 1's three dialkyl
nitroxides are not counted again) and every other nitroxide stays refused; on FAIL it stays refused everywhere.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from openchem.chem.conformer_providers import GenerationOptions, RDKitConformerProvider, search_conformers  # noqa: E402
from openchem.chem.huckel import nitroxide_groups, solve_huckel  # noqa: E402
from openchem.chem.orca_engine import OrcaQuantumEngineProvider  # noqa: E402

METHOD = "B3LYP def2-SVP"
TOLERANCE = 0.15
MIN_ANSWERED = 4
ARM2_MIN_ANSWERED = 3
SPIN_SUM_TOLERANCE = 0.05
PANEL = {
    "dimethylnitroxide": "CN(C)[O]",
    "di-tert-butylnitroxide": "CC(C)(C)N([O])C(C)(C)C",
    "TEMPO": "CC1(C)CCCC(C)(C)N1[O]",
    "phenyl tert-butyl nitroxide": "CC(C)(C)N([O])c1ccccc1",
    "diphenylnitroxide": "[O]N(c1ccccc1)c1ccccc1",
}
PANEL_ARM2 = {
    "PROXYL": "CC1(C)CCC(C)(C)N1[O]",
    "diethylnitroxide": "CCN(CC)[O]",
    "TEMPOL": "CC1(C)CC(O)CC(C)(C)N1[O]",
    "4-methoxy-TEMPO": "COC1CC(C)(C)N([O])C(C)(C)C1",
}
_SPIN_HEADERS = {"loewdin": "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS", "mulliken": "MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS"}
_ROW = re.compile(r"^\s*(\d+)\s+([A-Za-z]{1,2})\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)")


def parse_spin(output_text: str, header: str) -> list[tuple[str, float]] | None:
    """(element, spin population) per atom from the first table with that header, or None."""
    lines = output_text.splitlines()
    for index, line in enumerate(lines):
        if line.strip().startswith(header):
            rows = []
            for row in lines[index + 2 :]:
                match = _ROW.match(row)
                if match is None:
                    break
                rows.append((match.group(2), float(match.group(4))))
            return rows or None
    return None


def run_orca(orca: str, folder: Path, key: str, mol) -> dict:
    """Run (or re-read) one UKS doublet and return its validated spin tables."""
    work = folder / re.sub(r"[^A-Za-z0-9]+", "_", key)
    work.mkdir(parents=True, exist_ok=True)
    text = OrcaQuantumEngineProvider().build_input(mol, 0, 2, METHOD, "sp")
    head, *rest = text.split("\n")
    text = "\n".join([head, "%method", "  IntAcc 6.0", "end", *rest])
    (work / "job.inp").write_text(text)
    output = work / "job.out"
    if not output.exists():
        done = subprocess.run([orca, "job.inp"], cwd=work, capture_output=True, text=True, timeout=3600, env={**os.environ, "PATH": str(Path(orca).parent) + os.pathsep + os.environ["PATH"]})
        output.write_text(done.stdout)
    out = output.read_text()
    problems = []
    if "ORCA TERMINATED NORMALLY" not in out:
        problems.append("did not terminate normally")
    if "SCF CONVERGED AFTER" not in out:
        problems.append("SCF did not converge")
    charge = re.search(r"Total Charge\s+Charge\s+\.\.\.\.\s+(-?\d+)", out)
    mult = re.search(r"Multiplicity\s+Mult\s+\.\.\.\.\s+(\d+)", out)
    if not charge or not mult or (int(charge.group(1)), int(mult.group(1))) != (0, 2):
        problems.append("echoed charge/multiplicity differ from the request")
    elements = [a.GetSymbol() for a in mol.GetAtoms()]
    spins = {}
    for name, header in _SPIN_HEADERS.items():
        rows = parse_spin(out, header)
        if rows is None or [e for e, _ in rows] != elements:
            problems.append(f"{name} spin table missing or its atom order differs")
            continue
        total = sum(v for _, v in rows)
        if abs(total - 1.0) > SPIN_SUM_TOLERANCE:
            problems.append(f"{name} spin populations sum to {total:.3f}, not 1")
            continue
        spins[name] = [v for _, v in rows]
    s2 = re.findall(r"Expectation value of <S\*\*2>\s+:\s+(-?\d+\.\d+)", out)
    return {"key": key, "input_sha1": hashlib.sha1(text.encode()).hexdigest()[:12], "problems": problems, "s_squared": float(s2[-1]) if s2 else None, **spins}


def judge(rows: list[dict], minimum: int = MIN_ANSWERED) -> dict:
    """The verdict from the per-molecule rows (pure: a row holds `answered`, `d_n`, `d_o`)."""
    answered = [r for r in rows if r["answered"]]
    if len(answered) < minimum:
        return {"verdict": "INCONCLUSIVE", "answered": len(answered)}
    worst = max(max(r["d_n"], r["d_o"]) for r in answered)
    return {"verdict": "PASS" if worst <= TOLERANCE else "FAIL", "answered": len(answered), "worst": worst}


def main(orca: str, folder: str, json_path: str | None, arm: int = 1) -> None:
    scratch = Path(folder)
    rows = []
    for name, smiles in (PANEL_ARM2 if arm == 2 else PANEL).items():
        mol = search_conformers(RDKitConformerProvider(random_seed=1), Chem.MolFromSmiles(smiles), True, GenerationOptions(max_embeddings=10, embedding_batch_size=5)).pool[0][0]
        (nitrogen, oxygen), = nitroxide_groups(mol)
        huckel = solve_huckel(Chem.RemoveHs(mol))
        ref = run_orca(orca, scratch, name, mol)
        row = {"molecule": name, "smiles": smiles, "orca": ref, "answered": False}
        if not ref["problems"] and huckel is not None and huckel.spin_density is not None:
            # the Hs-removed mol keeps the heavy atoms first in the same order as the embedded one, so the indices of N and O agree
            heavy = Chem.RemoveHs(mol)
            n_h, o_h = nitroxide_groups(heavy)[0]
            rho_n, rho_o = huckel.spin_density[n_h], huckel.spin_density[o_h]
            ln, lo = ref["loewdin"][nitrogen], ref["loewdin"][oxygen]
            rest_h = sum(v for k, v in huckel.spin_density.items() if k not in (n_h, o_h))
            rest_o = sum(v for k, v in enumerate(ref["loewdin"]) if k not in (nitrogen, oxygen))
            row.update(
                answered=True, huckel_n=rho_n, huckel_o=rho_o, orca_n=ln, orca_o=lo, d_n=abs(rho_n - ln), d_o=abs(rho_o - lo),
                mulliken_n=ref["mulliken"][nitrogen], mulliken_o=ref["mulliken"][oxygen], rest_huckel=rest_h, rest_orca=rest_o,
            )
        rows.append(row)
        print(json.dumps(row, indent=None), flush=True)
    verdict = judge(rows, ARM2_MIN_ANSWERED if arm == 2 else MIN_ANSWERED)
    print("VERDICT", verdict)
    if json_path:
        Path(json_path).write_text(json.dumps({"rows": rows, "verdict": verdict}, indent=1))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out_json = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    arm_number = int(sys.argv[sys.argv.index("--arm") + 1]) if "--arm" in sys.argv else 1
    for value in (out_json, str(arm_number) if "--arm" in sys.argv else None):
        if value in args:
            args.remove(value)
    main(args[0], args[1], out_json, arm_number)
