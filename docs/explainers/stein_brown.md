# Explainers: Stein-Brown boiling point

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Claims here are **published**
([source:stein1994]) or **shipped** (what this application's code does).
Nothing on this page is a new accuracy measurement.

## stein_brown_tb

### What it does
Estimates the **normal boiling point** of a pure organic liquid from the structure alone, in kelvin. One number, plus the uncorrected group sum and the group count that produced it. It is not Joback: it does not estimate freezing point, critical constants, heat of formation, heat capacity or viscosity.

### How it works
Shipped: Stein and Brown's 85 groups partition the heavy atoms, then

    Tb = 198.2 + sum(ni gi)     (eq. 1)

and a nonlinear correction (eq. 2) that uses one branch at or below 700 K and another above it [source:stein1994]. The groups include distinctions Joback does not: aromatic vs aliphatic ring, primary/secondary/tertiary/phenolic OH, aromatic vs aliphatic halogen, sulfoxide and sulfone, and a **ring tertiary amine** (`>Nr-`) whose increment is 32.77 K, not Joback's non-ring `>N-` of 11.74 K. An atom in no group is refused by name rather than given a partial sum.

The 85 Delta Tb values were transcribed from a 300 dpi render of Table 1; the PDF's OCR layer garbles that table. Table 1 also prints Delta theta and Delta Pc; those columns are not used here.

### What the result means
**Published, not measured here.** On 4,426 Aldrich compounds used to fit the groups the mean absolute error was 15.5 K; on 6,554 HODOC compounds held out it was 20.4 K [source:stein1994]. That is a mean: the paper reports a long outlier tail and larger errors on perfluorinated compounds. Two molecules that share a group count share a boiling point, including cis/trans isomers the method cannot tell apart.

The uncorrected eq. 1 value is shown so a reader can see what the correction did. The reported boiling point is always the corrected one.

### When to use it, when not
Use it for a closed-shell neutral organic (including many ring amines and sulfoxides Joback refuses) when a rough normal boiling point is enough and the 15-20 K mean error is acceptable. Do not use it as Joback, do not copy its Tb into Joback's other equations, and do not treat a missing group as zero. A salt, a radical, a mixture or an atom the 85 groups do not name is refused.

### Search for
boiling point, Stein-Brown, group contribution, sulfoxide

### Sources
- [source:stein1994] -- Table 1 Delta Tb, equations 1 and 2, and the Aldrich/HODOC mean errors
