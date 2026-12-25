# Explainers: database NMR shifts, hydrogen-bond sites and the TSEI projection

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/nmr_database.py`,
`chem/hbond_sites.py`, `chem/tsei.py` and the registry entries) or **measured** (a number the
code's own comments record, and which says so). Nothing on this page was measured for it.

## nmr_database

### What it does
Predicts NMR shifts for each carbon or hydrogen by looking up its environment in a local index of assigned experimental spectra, and rates each prediction as good, medium or rough from the evidence behind it. It is instant, but only for environments the database has seen.

### How it works
Shipped: the index is built once from the nmrshiftdb2 open database [source:nmrshiftdb2] and holds, for each atom environment written as a HOSE code at depths of one to six spheres, the number of measurements, their mean and their spread. A query atom is tried at six spheres first and the search widens one sphere at a time until a depth holds at least three measurements; the mean of those measurements is the prediction, and an atom with no such depth gets no value. The rating is derived from the evidence, not asserted: an atom is rated good only if the match is at a specific depth (four spheres or more), at least three measurements back it, and they agree to within half of a limit (8 ppm for carbon, 0.5 ppm for hydrogen). It is medium if three or more measurements agree to within the full limit, and rough otherwise. Depth is part of the rating because a match found only after widening to a generic environment can pool thousands of measurements and still be wrong: chlorobenzene's para carbon falls back to three spheres, pools 5176 measurements of "a para CH on some monosubstituted benzene" and lands 2.1 ppm out. The nucleus is a choice of 13C or 1H; the default is 13C.

### What the result means
Measured, on a held-out test in which every twentieth molecule was removed from the index before it was predicted from the rest. For carbon, 24,280 atoms: atoms rated good had a mean absolute error of 1.12 ppm (median 0.50), medium 3.36 (median 2.31) and rough 10.00 (median 7.17), and 2.85 ppm over all of them, with 99.8% coverage. For hydrogen, 7,705 atoms: good 0.10 ppm, medium 0.26, rough 0.77, and 0.30 over all. That nine-fold spread between the top and bottom bands is why the rating is worth reading: a shift rated rough should be checked, not used. A spot check against literature values for common compounds gave 0.56 ppm, but those compounds are themselves in the database, so the held-out figures are the ones to believe. On well-covered environments this beats a scaled ORCA calculation (1.12 against about 1.5 ppm for carbon) and takes no time, while its overall average is worse. A learned correction on top of the lookup was tried on the same split and did not improve it, so nothing here depends on one. The held-out molecules came from the same database as the index, so the figures measure how well similar structures predict one another; a scaffold the database has never seen is rated rough or gets no value.

### When to use it, when not
Use it for a quick assignment of a 13C or 1H spectrum to a drawn structure, and look at the rating before the value. Use a calculated shift for environments the database rates rough or has never seen, and do not use it to decide between isomers whose predicted shifts differ by less than the error of the rating.

### Search for
NMR shift, nmrshiftdb, HOSE code, chemical shift prediction

### Sources
- [source:nmrshiftdb2] -- the assigned experimental spectra the index is built from


## hbond_sites

### What it does
Lists which atoms of a molecule are hydrogen-bond donors and which are acceptors, by the same definitions that give the H-Bond Donors and H-Bond Acceptors counts. Optionally it does so for the major microspecies at a chosen pH and flags each atom whose role changes when the molecule ionises.

### How it works
Shipped: the donor and acceptor definitions are written as SMARTS patterns taken from RDKit's own [source:rdkit], and a test holds them to RDKit's count over a corpus so the table and the count cannot define "donor" two ways. An amine, hydroxyl, thiol or aromatic nH is a donor atom; an oxygen or sulfur with no hydrogen, an oxyanion, an unconjugated three-valent nitrogen and a pyridine-type aromatic nitrogen are acceptors. One change was forced by the corpus: an aromatic nitrogen counts as an acceptor only with two connections, not three, so a pyrrole-type nitrogen and every N-methyl of caffeine are left out (the unmodified pattern gives 6 for caffeine against RDKit's own 3). A nitroxide nitrogen is not an acceptor. The unit is an atom, not a hydrogen: an NH2 is one donor atom. With a pH set, the major microspecies from Dimorphite-DL [source:dimorphite_dl] is used.

### What the result means
These are conventions about which atoms can take part, not a strength and not a geometry. An amide nitrogen donates and does not accept; an aniline nitrogen does both. Nothing here says whether a bond would actually form. At a pH the structure is one dominant ionisation state, and tautomers are not enumerated, so a molecule that exists as a mixture is shown as one form. For a carboxylic acid the hydroxyl donates as drawn and not at pH 7.4, where its carboxylate oxygens accept. The calculator is shown at the limited stage for these reasons.

### When to use it, when not
Use it to see which atoms the donor and acceptor counts are counting, or which atoms a change of pH switches on or off. Use Interaction Analysis on a 3D conformer for the contacts that actually occur in a geometry. Do not read the role as a strength or as a prediction of binding.

### Search for
hydrogen bond donor, hydrogen bond acceptor, H-bond sites, Lipinski counts

### Sources
- [source:rdkit] -- the donor and acceptor definitions, and the counts the table is held to
- [source:dimorphite_dl] -- the major microspecies used when a pH is set


## tsei_projection

### What it does
Reports, for every atom taken in turn as a reaction centre, a dimensionless index of how much the rest of the molecule screens an approach to that atom, read off the molecular graph. It is Cao and Liu's topological steric effect index, applied at every atom.

### How it works
Published: the index for a substituent is the sum over its atoms of the cube of the atom's covalent radius divided by the cube of the summed bond lengths from that atom to the reaction centre, scaled by a constant so that it is dimensionless [source:cao2004]. Shipped: each bond length is the two end atoms' covalent radii added, the path to each atom is the shortest one through the graph, and every atom reachable without passing back through the centre counts, so a fused ring counts whole. Hydrogens are left out by default, which is the paper's simplification and the convention of its first tables, and an option includes them. A crowding correction, on by default, counts three carbons on one carbon as 6.5 times one, as the paper concludes from SN2 rates; with it the tert-butyl value is 1.8125, as printed, and without it 1.3750. The radii are those tabulated in Lange's Handbook [source:langes15], 28 elements, and platinum from a second table [source:cordero2008] with a warning because it is on another scale. Another element is refused by name rather than given a neighbouring table's radius, which would put the paper's own chlorine example at 1.5052 against a printed 1.4190.

### What the result means
Measured, in the code's own record: the implementation reproduces 18 of the 19 values the paper prints that it can reach, and seven radii were recovered independently by inverting printed indices, agreeing to the last digit (carbon's 77.2 pm among them). The nineteenth, isopropyl in one table at 1.3752, does not reproduce: the traversal gives 1.2801, which is the paper's own 1.2500 for isopropyl without hydrogens plus its seven hydrogens, and the figure is recorded as unreproduced rather than tuned toward. The index is topological, so two conformers of one molecule score identically. Running it at every atom is OpenChem's projection of the idea, not a quantity the paper defines, and the paper validated it on alkyl, halogen and ether substituents against biphenyl twist angles, so a value for an organometallic is an extrapolation even though the arithmetic runs for all 28 elements.

### When to use it, when not
Use it to compare how crowded two positions are in a series of related structures. It is not a Taft or Charton steric constant, and "steric index" names several incompatible quantities, so quote it as the Cao-Liu index. Do not use it for conformation-dependent effects or for metals.

### Search for
steric effect, TSEI, steric hindrance, topological index

### Sources
- [source:cao2004] -- the index, its equations and the printed values checked against
- [source:langes15] -- the covalent radii used for 28 elements
- [source:cordero2008] -- the platinum radius, flagged as on another scale
