# Explainers: solubility, Hansen parameters and Joback properties

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/solubility.py`,
`chem/hansen.py`, `chem/joback.py` and the registry entries) or **measured** (a number the code's
own comments record, and which says so). Nothing on this page was measured for it.

## solubility

### What it does
Predicts how much of the compound dissolves in water: logS (log mol/L), mg/mL and mol/L, a Low / Moderate / High category, the value at a pH you choose, a solubility-versus-pH curve and an ICH M9 high-solubility screening estimate. It can also answer for another solvent.

### How it works
Shipped. A baseline model gives the solubility of the compound as supplied: ESOL, the Delaney regression on Crippen logP, molecular weight, rotatable bonds and the aromatic share of atoms [source:delaney2004], or a model trained on AqSolDB [source:aqsoldb] when that sidecar is set up. For an ionisable compound the baseline is treated as the neutral form's solubility, which is an added assumption, not something ESOL claims, and the Henderson-Hasselbalch relation raises it with pH using pKa values you type or pkasolver predicts. The rise is bounded two ways, and the result names which bound applied: Avdeef's "sdiff 3-4" salt-precipitation rule (about four log units for an acid, three for a base, in 0.15 M NaCl) [source:avdeef2007], and a ceiling of 1000 mg/mL, since a solute cannot outweigh its solution. An ampholyte gets a profile that weights each charged species' own predicted solubility by its fraction. The category reads the baseline, never the pH-adjusted value: Low below 0.01 mg/mL, High above 0.06. The screening estimate scans pH 1.2 to 6.8 in a 250 mL volume [source:ich_m9] and brackets the dose number between a floor (the baseline) and a ceiling (uncapped Henderson-Hasselbalch), giving PASS, FAIL or UNDETERMINED only where the bracket allows. Other solvents are reached from the aqueous value by Abraham's solvation equation, a lookup over the solvents with measured coefficients.

### What the result means
Log-unit accuracy, not milligram accuracy. Measured against Delaney's own fitting set removed by InChIKey, ESOL's mean absolute error was 0.74 log units on Solubility Challenge 1 (61 compounds) and 0.90 on the tighter second set (73), RMSE 1.26 there, against 1.18 for the General Solubility Equation, which needs a measured melting point this application does not have. **ESOL has no ionisation term and runs low for bases**: bias -0.59 and -0.42 on the two sets, so a base's value is likely low and the result says so; no correction is applied, because a preregistered held-out test could not tell the gain from noise. ESOL is also flagged outside its domain for N-nitro compounds and nitrate esters, where it overpredicted all ten checked by 0.4 to 5.4 log units (RDX reported as freely soluble against about 0.06 g/L measured), and for radicals, where it ran low on five TEMPO compounds by 0.6 to 2.6. Non-aqueous answers add the shift on top of the aqueous error (mean absolute error 0.68 log on 968 cases) and the shift itself cannot be validated independently, since Abraham's coefficients were fitted to this endpoint. A salt, a mixture, or a compound without usable pKa values gets a reasoned refusal or an intrinsic-only answer, not a guessed curve.

### When to use it, when not
Use it to rank compounds, flag likely poor solubility early, and see roughly how a weak acid or base changes with pH. Do not use the number as a measured solubility, the screening estimate as a BCS classification (that needs a measured value at 37 degrees C and a separate permeability test), or the curve for a salt, where the common-ion effect is not modelled. Where you have a measurement, use it.

### Search for
solubility, logS, aqueous solubility, ESOL

### Sources
- [source:delaney2004] -- the ESOL regression used as the default baseline
- [source:aqsoldb] -- the dataset behind the alternative trained baseline
- [source:avdeef2007] -- the salt-precipitation rule that bounds the pH rise
- [source:ich_m9] -- the high-solubility criterion the screening estimate follows


## hansen_solubility

### What it does
Gives the three Hansen solubility parameters of the molecule (dispersion, polar and hydrogen bonding) and their Hildebrand total, all in MPa^0.5, from the structure alone. They describe "like dissolves like": two substances with close parameters tend to mix.

### How it works
Shipped: Stefanis and Panayiotou's group-contribution method [source:stefanis2008]. Each parameter is a sum of first-order group contributions plus a constant (17.3231, 7.3548 and 7.9793 for d, p and hb), plus, if the molecule has any second-order conjugation group, a second sum switched on by W. The first-order groups partition the molecule exactly, every atom once. The second-order groups are corrections built from adjacent first-order groups, so they overlap what was already claimed and count without claiming. Below 3 MPa^0.5 the polar and hydrogen-bonding values come from the paper's separate low-range regression and the result says which was used. The total is the square root of the sum of squares. A structure with an atom in no group, a charge, unpaired electrons or several fragments is refused naming why, rather than given a partial sum. Only the groups that could be expressed as exact patterns are covered, so a molecule needing another is refused and never approximated.

### What the result means
Three group-contribution estimates, with the uncertainty of the method and no better. The paper states the method for three or more carbons; below that the sum is computed and labelled outside the stated domain. It is an estimate of a parameter, not a measured solubility, and it was not rerun against measured values for this page. The three numbers locate a molecule in a space; whether a particular pair dissolves needs the distance between them and a radius, which this does not give.

### When to use it, when not
Use it to compare a solute with candidate solvents or polymers, or to see how the three contributions shift between related compounds. Do not use it for ionic or charged species, for strongly specific interactions the three parameters cannot express, or as a predicted solubility in mg/mL (use Solubility for that).

### Search for
Hansen solubility parameters, Hildebrand, dispersion polar hydrogen bonding, solvent selection

### Sources
- [source:stefanis2008] -- the group-contribution method, its constants and its low-range regression


## joback_properties

### What it does
Estimates eleven properties of a pure compound from its structure alone: normal boiling and freezing points, the three critical constants, standard enthalpy and Gibbs energy of formation, ideal-gas heat capacity, enthalpies of vaporisation and fusion, and liquid viscosity. It needs no calculation, so it is instant and works on any molecule its table covers.

### How it works
Shipped: Joback and Reid's group contributions [source:joback1987]. The molecule is split into groups with every heavy atom in exactly one, the table values are summed, and each property comes from its equation in the paper. The paper prints group names, not patterns, so the patterns are this project's reading of each name, tried in a fixed order (multi-atom groups first, specific before general); the acceptance test runs the paper's own worked example from a SMILES. Critical temperature uses the boiling point, and you can supply a measured one, because estimating it first costs several times the error. A group the table gives no value for a property leaves that one property refused while the rest are answered; a dash in the table is "no contribution", never zero. A salt, mixture, charged or open-shell structure is refused before fragmentation.

### What the result means
The paper's own average absolute errors apply: 12.9 K for the boiling point, 22.6 K for the freezing point (which the paper calls only very approximate), 4.8 K for the critical temperature, 2.1 bar, 7.5 cm3/mol, 8.4 kJ/mol for both enthalpy and Gibbs energy of formation, 1.27 kJ/mol for vaporisation and 2.0 for fusion. The heat capacity is stated for 273 to 1000 K and the viscosity for reduced temperatures up to 0.7. **The table has gaps**: no group for a ring nitrogen with three heavy neighbours (a ring tertiary amine, so RDX, HMX and N-methylpiperidine are refused), and none for sulfur beyond -SH and -S-, so sulfoxides and sulfones are refused. The registry marks the calculator limited and hidden by default for this reason: on TNT, PETN and aspirin it ran, and on RDX, HMX and a diazetidine it refused. It was not rerun against measured values for this page.

### When to use it, when not
Use it for a first estimate of a property for an ordinary organic compound, and to see which groups the molecule decomposes into. Do not use it where accuracy matters, for a ring tertiary amine, hypervalent sulfur or a charged species, or for the freezing point beyond a rough guide. Use a measured value where you have one.

### Search for
Joback, group contribution, boiling point, critical properties

### Sources
- [source:joback1987] -- the groups, the equations and the stated errors
