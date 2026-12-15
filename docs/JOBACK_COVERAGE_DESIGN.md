# Joback group coverage

Design, 2026-12-08, **before any new increment is typed**. The calculator
already refuses rather than invent (`joback.py`: there is no `>N— (ring)` in
Joback and Reid 1987, and mapping it onto the non-ring `>N—` row is an
invention). This page is what would change that, and what must not.

## The hole (already named)

Joback’s Table III has 41 groups. The nitrogen block has `>NH (ring)` and
`—N= (ring)` and no ring tertiary amine. The sulfur block stops at `—SH` and
`—S—`. Those two facts are why N-methylpiperidine, caffeine, RDX and DMSO
are refused with the atom named, and why the chip is hidden by default.

A dash in Table III is “no contribution”, not zero. That rule stays.

## What would fill it

**Not a new Joback group of our own.** The 1987 table is closed. Filling a
missing row from the non-ring twin, or from a fit on Lange/CRC, would be a
different method (the mp/bp Candidate C already did a 41-group refit and
failed its gate).

**Stein and Brown 1994** [source:stein1994] is the published extension of Joback’s *boiling-point*
equation: same `Tb = 198.2 + Σ ni gi`, 85 groups instead of 41, including
`>N— (ring)` and `>SO` / `>SO2`, plus a high-Tb correction. It does **not**
publish the other ten Joback properties. Boddu and Redner (CRC, 2010, pp. 205–206)
state in passing that Stein–Brown took Joback’s Tc and Pc increments for
ring `>N—` from the non-ring row and only changed Tb; that is their reading
of Stein–Brown, and it is not a licence for this project to copy Tc/Pc that
way until Stein–Brown’s own pages say so.

So a coverage fix is a **second method for Tb** (and only Tb), not a 42nd
Joback row. Joback’s eleven properties stay the 1987 table. A structure
Joback cannot tile still has no Joback Tc, Hform, viscosity, and so on.

## What is in hand (2026-12-08)

`stein1994.pdf` is in Sci Downloads. Table 1 (85 Delta Tb values) and
equations (1)–(2) were read from a 300 dpi render of pages 2–3. The PDF’s
OCR layer is not a transcription source. Eq. 2 is
`Tb − 94.84 + 0.5577 Tb − 0.0007705 Tb²` at or below 700 K and
`Tb + 282.7 − 0.5209 Tb` above it — the CRC reprint’s 11.18 typesetting is
not used.

Table 1 also prints Δθ and ΔPc, including the same Joback-like values for
ring `>N—` as for non-ring `>N—`. Those columns are **not shipped**. The
calculator is Tb only. Boddu’s reading is recorded in the literature log and
is still not a licence to copy Tc/Pc into Joback.

The paper has no molecule walked through the equations. Acceptance is the
table identity plus eq. 1/2 on a complete decomposition (benzene is 6 × aaCH).

## What shipped

1. `stein_brown_groups.json` — 85 ΔTb increments from Table 1.
2. `stein_brown.py` — Stein–Brown groups, not Joback SMARTS plus a row.
3. Calculator `stein_brown_tb`, **Boiling Point (Stein–Brown)**. LIMITED,
   hidden. Not a Joback fact.
4. Joback’s refusals and preflight stay. N-methylpiperidine, DMSO and RDX
   remain Joback `UNCOVERED_ATOM` and are Stein–Brown-covered.

Marrero–Gani first-order is already in `benchmarks/thermophysical/` and was
NOT EVALUABLE on the mp/bp holdout (fit population unlisted). It is not this
Joback hole, and it is not promoted here.
