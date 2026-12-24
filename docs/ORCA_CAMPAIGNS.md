# ORCA campaigns (this computer)

A multi-day ORCA job does not belong in chat. This page is the map a later session
opens first. The **records** stay on disk (gitignored). The **question, protocol,
and how to resume** stay here so an archived conversation is not the only copy.

Literature finds go in [`LITERATURE_LOG.md`](LITERATURE_LOG.md), not in a campaign
card and not only in chat.

## How to use the machine

- **One campaign at a time.** The held-out PA arm says not to share the box with
  another long ORCA batch.
- **Do not dirty `src/`** while a judged arm is writing records. Mixed commits or a
  dirty tree make the report NOT EVALUABLE.
- **Desktop vs night.** While you are using the computer, `--workers 1 --cores 4`
  (one job). Overnight, `--workers 2` or `3`. Stop the Python runner when you need
  the cores back; completed jobs are never repeated.
- **Wave, do not drain.** To pause: stop `run_pa_heldout.py` (or the campaign's
  runner) so the thread pool cannot start the next structure. Killing only *new*
  `orca.exe` processes while Python is still mapping the queue writes a 5–10 s
  failure for every remaining job. Those failures are retried on resume, but they
  clutter the log. Prefer stopping Python after the in-flight ORCA processes exit.
- **Do not start a ~20-hour batch in one sitting.** Resume is the design.

## Active: proton-affinity held-out size arm

| | |
|---|---|
| Question | Does M062X/def2-TZVPD Opt+Freq still meet the primary error bands on six Hunter–Lias bases of 11–14 heavy atoms? A PASS would later allow lifting the ten-heavy-atom warning. |
| Protocol | `benchmarks/proton_affinity/PREREGISTRATION_HELDOUT.md` (frozen 2026-11-24, `#657`) |
| Runner | `benchmarks/proton_affinity/run_pa_heldout.py` |
| Records | `benchmarks/proton_affinity/artifacts_heldout/` (local; not committed) |
| Worktree | `D:\Random Projects\OpenChem Studio\.claude\worktrees\roadmap-planning-3e73f4` |
| Records' commit | `5a56764adc1c273de71ce346c91eee15702f84d9` (`claude/hydrate-pure-component`). Resume on **this same commit** with clean `src/`. |
| Started | 2026-12-08 ~05:34 EST, `--workers 3 --cores 4` |
| Pause | 2026-12-08 ~14:12 EST: runner exited 0; no ORCA left. Desktop was free. |
| Resume | 2026-12-15 ~04:13 EST, overnight `--workers 3 --cores 4` (HEAD still `5a56764a`, `src/` clean) |
| Pause | 2026-12-15 ~13:49 EST: in-flight ORCA finished; runner stopped (wave, not drain). |

**Progress at this pause (2026-12-15 ~13:49 EST):** 11/46 accepted (guanine
except `lone_pair7`, which timed out at 4 h). Overnight added three guanine
ions. The daytime wave’s `camphor|ion|lone_pair7|0` also hit the 4 h cap;
the other two in-flight jobs did not land as accepted. Remaining camphor
through phenanthrene still have short pause stubs. Status: `46 structures,
11 completed, 11 accepted`.

Resume (from the worktree, `src/` clean, nothing else using the cores):

```text
uv run --no-sync python -u benchmarks/proton_affinity/run_pa_heldout.py status
uv run --no-sync python -u benchmarks/proton_affinity/run_pa_heldout.py run --workers 1 --cores 4
```

Use `--workers 2` or `3` only when you are not working on the machine. `report`
only after the six bases have enough accepted structures; a half-finished guanine
set cannot judge the arm.

Wall time for the full 46 is **unmeasured and longer than one evening**. Guanine
alone is 12 jobs. Camphor is 27–28 atoms and may hit the 4-hour per-job cap.

## Queued (do not start until the active card is done or abandoned)

| Campaign | Why it waits | Rough cost |
|---|---|---|
| Restart v3 numerical-vs-analytic calibration, 15 radicals of 10–14 atoms (`benchmarks/thiyl_probe/calibrate.py`, ROADMAP) | Independent of PA, but it is about a day at three jobs at a time. Do not share the machine with the PA arm. | ~1 day |

The PA DLPNO secondary arm is not this freeze and is not queued here.

## When a campaign finishes

1. `report` on the clean tree that wrote the records.
2. Put the verdict in the arm's result files / `docs/QUANTUM_PROGRAM_NOTES.md`.
3. Move this card from Active to a one-line outcome here (PASS/PARTIAL/FAIL/NOT EVALUABLE + date). Do not edit the calculator in the same commit as the result.
