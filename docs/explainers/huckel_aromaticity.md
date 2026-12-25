# Explainers: Hückel theory and the geometric aromaticity indices

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is one of three kinds: **published** (a
registered source says it), **shipped** (what this application's code does, read from
`chem/huckel.py` and `chem/aromaticity.py`) or **measured here** (a number from running the shipped
functions for this page, which says so). Two of these calculators are quantum-mechanical in
form but cost nothing to run (Hückel); the other two read real bond lengths and refuse a drawing.

## huckel_analysis

### What it does
Treats the conjugated pi system of the molecule (the atoms in alternating double bonds or in an aromatic ring) as the simplest possible quantum problem and solves it. It returns the pi orbital energies, the total pi energy, the HOMO and LUMO and the gap between them, all in units of beta (the energy of one pi bond; beta is negative, so a larger number is a more stable orbital). It is a textbook model for seeing why benzene is stable, why butadiene's orbitals are what they are, and what the cyclopentadienyl anion and the tropylium cation have in common.

### How it works
Shipped: the pi system is every atom in an aromatic ring or a double or triple bond, plus a carbon with one radical electron (the CH2 of benzyl or allyl) and the N-O pair of a dialkyl nitroxide. A matrix is built with a 1 between bonded pi atoms and 0 elsewhere (the energy of an isolated p orbital is taken as zero) and diagonalized, so the eigenvalues are the orbital energies in beta. Electrons are one per pi atom minus the formal charge, filled two to an orbital from the most stable. The count can be overridden with the "Pi electrons" setting, and the calculation can be run on the major microspecies at a chosen pH, in which case it says so. The code was checked against closed-form answers before use: benzene gives orbital energies of 2, 1, 1, -1, -1, -2 beta, a total pi energy of 8 beta and a gap of 2 beta, and butadiene gives 1.618, 0.618, -0.618, -1.618 beta.

### What the result means
**Every atom of the pi system is treated as an identical carbon, and a ring heteroatom contributes one electron like the rest.** Measured here: pyrrole and furan come out with 5 pi electrons on 5 atoms (total pi energy 5.854 beta, gap 2.236 beta), not the aromatic sextet; the cyclopentadienyl anion, with the charge counted, gets 6 (6.472 beta). Setting the electron count to 6 for pyrrole gives 6.472 beta, the same as the anion, and a density of 1.2 on every atom, which is a property of the model and not of pyrrole. Pyridine comes out identical to benzene, and an amino group on a ring (aniline) is not in the pi system at all. The result says so where a heteroatom is present: densities on heteroatoms are indicative only, and where a pyrrole-type atom is present (an aromatic nitrogen with three connections, an aromatic oxygen or sulfur with two) a second note says that atom is counted with one electron, not two, so the electron count, energy, gap and every density are for a ring one electron short of its sextet; that note is not shown once you set the electron count yourself. The one parametrized exception is the dialkyl nitroxide group, which uses Streitwieser's printed values taken as printed and compared with ORCA (dialkyl nitroxides agreed on the N and O to within 0.09; aryl nitroxides did not, and are refused). A radical on any other atom, or a carbene, is refused. A molecule with fewer than two pi atoms has no pi system and the result says so.

### When to use it, when not
Use it to teach or to check a hydrocarbon pi system: the 4n+2 pattern of aromatic stability, a HOMO-LUMO gap, where a conjugated chain's orbitals are. It costs nothing and needs no conformer or ORCA. Do not use its numbers as energies in hartree or electron volts (the unit is beta, which the model does not fix), do not compare a heterocycle's energy with a hydrocarbon's, and do not read a heteroatom's density as a charge. For real orbital energies, run a quantum-chemistry calculation (the frontier orbitals come with every ORCA job).

### Search for
Hückel, pi energy, HOMO LUMO beta, conjugation

### Sources
- [source:streitwieser1961] -- the textbook of simple Hückel theory, and the source of the nitroxide parameters used here


## huckel_pi_density

### What it does
Shows how much pi-electron density the Hückel model puts on each atom of the conjugated system, painted onto the 2D drawing and the 3D structure. A density of 1.0 means the atom holds exactly the one pi electron a lone carbon would.

### How it works
Shipped: the same Hückel solution as the analysis above. The density on an atom is the sum, over the filled orbitals, of the electrons in that orbital times the square of the atom's coefficient in it. Only the atoms of the pi system have a value, and the result says so: aspirin gives 10 of its 13 heavy atoms, so a consumer that assumed every atom was covered would draw a mostly blank molecule and call it missing data. The densities add up to the pi electron count exactly, a closed accounting that the result states as its total. The same refusals apply (radicals other than a carbon radical or a dialkyl nitroxide, and no pi system), and the same options: the microspecies at a pH and an override for the pi-electron count.

### What the result means
For an alternant hydrocarbon in its neutral closed-shell form the model gives 1.000 on every carbon (measured here for benzene and for butadiene), so a uniform picture is the expected answer there, and the interesting cases are charged systems and odd-alternant ions, where the density departs from 1. A heteroatom is treated as a carbon (see the analysis above), so the density on a nitrogen or oxygen is not a charge on it, and a cyclopentadienyl-type ring with an overridden electron count gives the 1.2 per atom the count implies. The numbers are pi electrons per atom, not partial charges: sigma electrons are not in the model. A radical centre's singly occupied orbital is reported separately as a spin density by the analysis.

### When to use it, when not
Use it as a quick qualitative picture of where a conjugated system's electrons go, mainly for hydrocarbon ions and radicals. Do not use it to predict the site of a reaction on a heterocycle or to read a charge: the Fukui job and the partial-charge calculators answer those, with real electronic structure.

### Search for
pi electron density, Hückel density, conjugated system, spin density

### Sources
- [source:streitwieser1961] -- the textbook of simple Hückel theory


## homa_aromaticity

### What it does
Measures how aromatic each ring of the molecule is from its real bond lengths. The harmonic oscillator model of aromaticity (HOMA) gives each ring a number: 1 means every bond sits at the length of an ideal aromatic bond of its type, 0 means the ring looks like the alternating single and double bonds of a Kekulé structure, and a ring more distorted than that goes negative.

### How it works
Shipped: `HOMA = 1 - (1/n) * sum over the ring's n bonds of alpha * (R_opt - R)^2`, where R is the bond's length in the conformer and R_opt and alpha are constants for the bond's pair of elements [source:krygowski1993] [source:kruszewski1972]. The constants cover C-C, C-N, C-O, C-P, C-S, N-N and N-O bonds, each bond weighted the same whatever its type, so a heterocycle mixes sets; for C-C the table's own footnote says to use the one set (R_opt 1.388, alpha 257.7) and the deprecated second set is kept in the data file for provenance and never used. It is computed for every ring of the smallest set of rings, one value each, with the bond types used listed. A ring with a bond whose element pair has no constants (for example a metal) has no value, and says why, rather than being given one. The report ends with the highest and the lowest ring value: one ring's own value, never a sum or a mean.

### What the result means
**It reads bond lengths, so it needs a real 3D conformer and refuses a drawing:** every bond in a 2D layout comes out about the same length whatever its order, which would give near-perfect HOMA to anything drawn. A force-field conformer's bond lengths are the force field's own, so the number says more about the force field than about the molecule; a geometry optimized with ORCA gives the model something real to measure. It is a geometric index: it says how equalised the bonds are, not whether the ring carries a ring current or is stable. It is per ring and never per molecule, because fusing rings changes each one's local character (the paper's own figure for perylene gives its rings values from 0.448 to 0.952), so the total is declined. A structure with no rings has nothing to measure. This implementation has not been run against measured crystal geometries here.

### When to use it, when not
Use it to compare the rings of one molecule, or one ring across analogues, from a geometry you trust. Optimize the geometry first, with ORCA if the number matters. Do not compare it numerically with Bird's index, which asks a different question of the same geometry, and do not treat a value from a force-field geometry as evidence of aromaticity: for that, the quantum geometry or a magnetic criterion is needed.

### Search for
HOMA, aromaticity index, ring aromaticity, bond length alternation

### Sources
- [source:krygowski1993] -- the HOMA parameters and the multi-bond-type form used here
- [source:kruszewski1972] -- the original definition of HOMA from the harmonic oscillator model


## bird_aromaticity

### What it does
Measures how aromatic each five- or six-membered ring is, from how uniform its bond orders are. Every bond length in the ring is converted to a bond order, and the index is high when those orders are close to equal and low when they alternate like single and double bonds. A ring scores 100 when all its bond orders are equal and about 0 for a Kekulé-type alternating ring.

### How it works
Shipped: each bond's order comes from Gordy's relation `N = a/R^2 - b`, with constants for its element pair (C-C, C-N, C-O, C-S, C-Se, C-Te, C-P, N-N, N-O, N-S, N-Se, O-S and S-S), from the paper's Table 1 [source:bird1985]. The ring's variation is `V = 100 * sqrt(sum((N - mean)^2 / n)) / mean`, the coefficient of variation of its bond orders, and `I = 100 * (1 - V/V_K)`, where V_K is the value for a non-delocalised Kekulé ring: 35 for five atoms and 33.3 for six. A ring of any other size (three, four, seven) is refused, as the paper states no reference for it, and a ring in a fused system is scored by its own size, because the fused-system value the paper also quotes belongs to the whole system. The label carries the subscript, I5 or I6, which the paper asks for.

### What the result means
**It is a different question from HOMA on the same geometry.** HOMA asks how far each bond sits from one ideal length; Bird asks how uniform the orders are, so a ring whose bonds are all equal but all wrong scores 100 here and poorly on HOMA. **Indices for different ring sizes are not comparable**: the paper says outright that they are not necessarily comparable and asks for the subscript for that reason, so an I5 and an I6 are never added, averaged or ranked against each other, and the total is declined. The paper's own spot checks put the sensitivity to substituent effects at 2 to 3 index units, so differences smaller than that carry no information. It needs a real 3D conformer and refuses a drawing, for the reason given for HOMA; a force field's bond lengths are its own, and Bird's published indices come from experimental geometries, which this implementation does not reproduce from the paper alone, since the paper prints no bond lengths. A geometry-backed check of the implementation uses a different paper [source:katritzky1990].

### When to use it, when not
Use it to compare five-membered heterocycles (the paper's subject: furan, pyrrole, thiophene and their relatives) with each other from comparable geometries, or the uniformity of bond orders in a ring. Do not compare it with the HOMA number, do not compare a five-membered ring with a six-membered one, and do not use a force-field geometry as evidence of aromaticity. Optimize the geometry first if the number matters.

### Search for
Bird index, aromaticity index, Gordy bond order, I5 I6

### Sources
- [source:bird1985] -- the aromaticity index, the Gordy constants and the Kekulé reference values
- [source:katritzky1990] -- the geometry-backed comparison used to check the implementation
