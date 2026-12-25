# Explainers: Lewis acids and bases

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/lewis.py`,
`chem/lewis_adduct.py`, `chem/conceptual_dft.py` and the registry entries) or **measured** (a number
the code's own comments record, and which says so). Nothing on this page was measured for it.

## lewis_sites

### What it does
Marks the atoms of a structure that can give an electron pair (donors) or take one (acceptors), and says for each which rule found it. It answers "where could this molecule bind a Lewis partner", which a pKa cannot: carbon monoxide is a negligible proton base and still forms an isolable adduct with borane.

### How it works
Shipped, from the drawn structure alone, with no wavefunction. A donor is an atom with a lone pair, counted as valence electrons minus bonds minus formal charge, halved. A metal has no such count and is not given one, because the arithmetic would call high-spin Fe(III) a lone-pair donor when it has five unpaired d electrons. An acceptor is found by **mechanism** and not by looking only for an empty p orbital, which fits BF3 and AlCl3 and misses transition metals, SO3 and protonated carbonyls. The mechanisms are an empty valence orbital (an atom short of a filled shell, such as boron in BF3 with a deficiency of two), a vacant coordination site, a low-lying pi* (for example a carbonyl carbon), a low-lying sigma* (a sigma hole, for example in a dihalogen), and a few motif rules for hydrogen-bond donors and expandable shells. Each site lists every rule that fired, because several routinely agree on one atom. An atom that is both donor and acceptor is marked ambiphilic. A singlet carbene is the example: two bonds and a pair, so deficient and donating at once. The microspecies options protonate or deprotonate first (an ammonium has no lone pair), and one option switches the motif-based sites off. A structure that is a measured solvent from the Gutmann tables also gets its measured donor number, acceptor number and bulk donicity beside the perceived roles [source:gutmann1976].

### What the result means
Roles from the structure as drawn: connectivity, formal charge and lone-pair count. **Strength is left unknown on purpose**: nothing offline can rank two donors, and a made-up ordering is worse than none. Which lone pair actually donates depends on orbital energy and symmetry, which this cannot see; carbon monoxide gets two candidate donors, one on each atom, and the report does not pick, although the real donation is through carbon. The motif-based sites are matches of a pattern and can fire on a structure that does not behave as the pattern usually does, so the report says when any came from a motif. It refuses a structure with query or R-group atoms, one with a bonding pattern a two-centre model does not describe (three-centre bridges, metal clusters, transition-metal-carbon bonds), and one with unpaired electrons on a main-group atom, where pair arithmetic does not apply.

### When to use it, when not
Use it to see which atoms to consider for coordination or adduct formation and to see why each was flagged. Do not use it to rank donors or acceptors, to say which of two sites wins, or for open-shell and cluster chemistry. The Gutmann numbers are separate scales, not two ends of one: DN is the negative enthalpy against SbCl5 in kcal/mol and AN a dimensionless 31P shift.

### Search for
Lewis acid base, donor acceptor sites, lone pair, electron pair acceptor

### Sources
- [source:gutmann1976] -- the measured donor and acceptor numbers shown beside a recognised solvent


## lewis_hsab

### What it does
Reports the quantities Pearson's hard/soft acid-base principle is written in: chemical hardness, softness, electronegativity, chemical potential and the electrophilicity index, from the frontier orbital energies of a quantum chemistry run. It adds no calculation of its own: run any ORCA job from the Quantum Chemistry panel and they appear.

### How it works
Shipped: the ORCA parser reads the HOMO and LUMO energies printed by any job that reaches an SCF and turns them into conceptual-DFT descriptors by Koopmans' theorem, I = -E(HOMO) and A = -E(LUMO), then hardness, softness, electronegativity and the rest from I and A [source:parr_pearson1983]. A delta-SCF job reports the same descriptors from separate energies of the neutral, cation and anion, under their own ids so one molecule can carry both sets. It is a registry entry that points at the Quantum Chemistry panel and needs an ORCA install.

### What the result means
**Koopmans hardness can invert a textbook ordering.** Measured on real B3LYP/def2-SVP runs, recorded in the code: eta of ammonia 4.16 eV and phosphine 4.27 eV by Koopmans (phosphine the harder, wrong), against 7.21 and 7.02 by delta-SCF (right), and about 8.2 and 6.0 in Pearson's tabulated experimental values [source:pearson1988]. The cause is the electron affinity: these molecules have a negative one, so the "LUMO" is an unbound state whose energy depends on the basis set. Delta-SCF makes a similar error in each molecule, which is why its ordering survives; its absolute values are not exact (water 8.06 against about 9.5). The caveat travels with every Koopmans number. There is deliberately no verdict that a molecule is hard or soft: the principle is comparative, and no cutoff on the scale separates them.

### When to use it, when not
Use it to compare two molecules at one level of theory, preferring delta-SCF for hardness. Do not use Koopmans values to order bases such as ammonia and phosphine, and do not read one molecule's value as a class. To compare a pair, use Lewis Adduct.

### Search for
HSAB, hardness softness, electrophilicity index, chemical potential

### Sources
- [source:parr_pearson1983] -- absolute hardness as the companion of electronegativity
- [source:pearson1988] -- the experimental hardness values the accuracy claims are checked against


## lewis_adduct

### What it does
Asks whether this molecule and a partner you name can form a Lewis adduct, and gives what can be said about how strongly. It puts each line of evidence side by side and gives no overall score.

### How it works
Shipped. First the structure check: the acid must have an acceptor and the base a lone pair or a pi system, using the Lewis Sites analysis so there is one definition of "acceptor"; otherwise it refuses with the reason. Then up to three lines. The **Drago-Wayland enthalpy**, -dH = E_A x E_B + C_A x C_B + W in kcal/mol [source:drago1965], looked up by canonical structure in a parameter table of the species that have published calorimetry (a few dozen, not a general method). W is added, and is negative where the acid must first be freed from a dimer. The **frontier gap**, E_LUMO(acid) minus E_HOMO(base) in eV, needs quantum jobs on both; smaller means a stronger orbital interaction, the opposite direction to the enthalpy. The **HSAB match**, |eta(acid) - eta(base)| in eV, needs hardness for both; smaller is a better match. A line without its inputs says what to run. If both molecules could be either role, both orientations are reported and neither is ranked. A pi-donor base is flagged, since there is no single donor atom.

### What the result means
Three answers to three questions. Only the Drago line is an enthalpy, for a 1:1 adduct in the gas phase or a poorly coordinating solvent, where a coordinating solvent competes and lowers the value; the parameters reproduce the original paper's observed values to 0.36 kcal/mol (iodine) and 0.77 (phenol). **The lines can disagree, and that is reported, not resolved.** Measured on delta-SCF B3LYP/def2-SVP runs, recorded in the code: BH3 + CO has a frontier gap of 8.13 eV and a hardness difference of 1.63 eV; BF3 + CO has 10.90 eV and 0.89 eV. Borane binds CO strongly enough to isolate and BF3 barely does, so the frontier gap is right and the hardness match points the wrong way. Even Pearson's experimental values (CO 7.9 eV, BF3 9.7) would not rescue the match, so a single point on the hardness scale is not the soft/hard classification. An average would have split the difference on a case where one line is simply right.

### When to use it, when not
Use it to compare a pair, reading each line on its own terms, with the Drago value as the one real energy where both species are in the table. Do not use it to predict whether a reaction runs, for species outside the table without quantum data, or in a coordinating solvent without allowing for competition. It reports no electrostatic, dispersion or charge-transfer decomposition.

### Search for
Lewis adduct, Drago-Wayland, acid base enthalpy, frontier orbital gap

### Sources
- [source:drago1965] -- the E and C equation for adduct enthalpies and its original fit
- [source:pearson1988] -- the experimental hardness values behind the CO and BF3 comparison
