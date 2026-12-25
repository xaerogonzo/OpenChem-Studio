# Explainers: formula, mass, naming, bonding and enumeration

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/elemental_analysis.py`,
`chem/mass_spectrum.py`, `chem/naming_providers.py`, `chem/substance.py`, `chem/markush.py` and
the registry entries) or **measured** (a number the code's own comments or the naming benchmark
record, and which says so). Nothing on this page was measured for it.

## elemental_analysis

### What it does
Reports what a structure is made of: its molecular formula, average and exact mass, nominal mass, atom count and the mass percentage of each element, with a picture of the molecular ion's isotope pattern beside the numbers.

### How it works
Shipped: hydrogens are added explicitly first, because RDKit [source:rdkit] keeps them implicit and an implicit hydrogen would count as no atom and give 0% hydrogen. The formula, the average mass and the exact (monoisotopic) mass come from RDKit's own periodic table. The percentages are each element's count times its standard atomic weight, divided by the total. Further lines appear only when they say something new: a dot-disconnected formula such as `C8H11NO.ClH` for a salt, and an isotope formula when an atom carries an isotope label (`C6H5[2H]` for mono-deuterated benzene). The picture is the natural-abundance envelope of the neutral molecule drawn as its radical cation, produced by the same engine as the Mass Spectrum calculator, so the two cannot disagree. The protonation-state option applies the chosen microspecies before counting, so it changes the formula by the hydrogens gained or lost.

### What the result means
Measured, in the module's own record: for tyramine hydrochloride the formula is C8H12ClNO, the exact mass 173.060742, the atom count 23 and the composition C 55.34, H 6.97, Cl 20.42, N 8.07, O 9.21, each agreeing with an independent editor's output to the two decimals it reports. The average mass came out 173.643 against that editor's 173.640, which is a difference of atomic-weight table edition, not an error in either. The exact mass is that of the most abundant isotope of each element, which is what a high-resolution instrument resolves; the average mass is what a bulk weighing sees. An element with no natural isotope has no envelope, and then the composition is still given and the picture is left out.

### When to use it, when not
Use it to check a drawn structure against an analysis report, to get the exact mass for a mass-spectrometry search, or to see the formula of each part of a salt. The percentages are calculated from the drawn formula, so they say nothing about purity or hydration unless the water is drawn.

### Search for
elemental analysis, molecular formula, exact mass, composition

### Sources
- [source:rdkit] -- the periodic table and isotope masses behind every number here


## mass_spectrum

### What it does
Calculates the isotope pattern of a chosen ion of the molecule: the m/z and relative intensity of each peak, with the monoisotopic, average and base-peak values. It is arithmetic from natural isotope abundances, not a measured spectrum, and no fragmentation is modelled.

### How it works
Shipped: the molecule's element counts are convolved over each element's natural isotope distribution, with the table taken from RDKit [source:rdkit] and its version recorded in the result. The ion comes from a closed list of eight: `[M]+.`, `[M+H]+`, `[M+2H]2+`, `[M+Na]+`, `[M+K]+`, `[M+NH4]+`, `[M-H]-` and `[M+Cl]-`. Its adduct is convolved with the molecule rather than added as a single mass, so chloride brings its 3:1 pattern and potassium its 6.7% heavy isotope. Electron mass is applied once, in one place: an adduct is a set of neutral atoms, the charge removes or adds electrons, and m/z is the total divided by the absolute charge. Nominal-mass binning is done in integer isotope space, never by rounding the exact m/z, because a doubly charged ion moves by 0.5 for each extra neutron. Peaks below a threshold of one part in a million are pruned for the reported list, but the monoisotopic, average and base-peak values are taken before pruning and do not move with it; pruning is the usual trade of speed for accuracy that polynomial methods make [source:snider2007]. The default reporting floor is 0.5% relative intensity, and the resolution is either unit (nominal) mass or exact mass.

### What the result means
A theoretical envelope is not an observed one: ion sampling, ion-ion interactions, detector response and centroiding all move a measured distribution away from the computed one [source:claesen2023]. Every line is the molecular ion's own isotope distribution; nothing here predicts which fragments form or how strongly an ion is produced. The algorithm is the plain convolution, which scales quadratically and which faster methods improve on [source:dittwald2014] [source:alves2014]; neither supplies a number used here. An element with no natural isotope data stops the calculation with a stated reason instead of returning a partial pattern.

### When to use it, when not
Use it to see what the M+1 and M+2 peaks should look like for a formula, to choose the adduct to look for, or to check that a halogen or metal pattern is what was expected. Do not use it to predict a fragmentation spectrum or relative response between compounds.

### Search for
mass spectrum, isotope pattern, adduct, m/z

### Sources
- [source:snider2007] -- exact isotope distributions, and why pruning introduces error
- [source:claesen2023] -- why a computed distribution differs from a measured one
- [source:dittwald2014] -- the cost of the plain convolution used here
- [source:alves2014] -- adjustable-accuracy alternatives, where a future version would start
- [source:rdkit] -- the isotope abundances and masses


## iupac_name

### What it does
Reports the IUPAC name of the structure from every available source, each labelled with where it came from and what kind of answer it is, instead of merging them into one string.

### How it works
Shipped: when the PubChem lookup is on (the default), the structure is sent to the public PubChem service and its curated name is shown as an exact record. The offline nomenclature engine [source:iupac_namer] then derives a name from the structure itself. A derived name is checked by reading it back with OPSIN [source:opsin] and comparing the result with the drawing: a name whose skeleton does not read back, or whose stereodescriptors contradict the drawing, is withheld, and one that reads back as another tautomer or that leaves out or adds stereochemistry is shown with a note saying so. If the checking parser is unavailable the name is shown marked "Not verified". Where the audit finds a retained name that is not the preferred one, it is listed second and labelled as acceptable in general nomenclature but not the preferred name [source:iupac2013].

### What the result means
Measured by the project's naming benchmark, and in its own terms: the success measure is that the name reads back to the same molecule, not that it equals PubChem's wording, because a molecule has many correct names. On the 181-molecule corpus the deterministic engine's names all read back (82 verbatim matches with PubChem, 98 valid alternative wordings and 1 tautomer), and after the fourth naming round all 187 regression and 40 held-out molecules read back. On the rows with a settled Blue Book target the engine gave the preferred name 28 of 30 and 14 of 16 times. A read-back proves the name denotes the molecule; it does not prove the name is the preferred one, which is why both are reported. When the engine cannot derive a name, or the name it derived is withheld, the result says so instead of guessing.

### When to use it, when not
Use it for a systematic name to paste into a manuscript or a patent draft, remembering to compare it with the preferred-name rules for anything unusual. Turn the PubChem lookup off for a confidential structure, since the lookup sends the structure to a public server. A name from either source does not replace checking the structure.

### Search for
IUPAC name, nomenclature, structure to name, PubChem

### Sources
- [source:iupac_namer] -- the offline deterministic structure-to-name engine
- [source:opsin] -- the parser used to read each derived name back
- [source:iupac2013] -- the Blue Book, the standard for preferred names


## markush_enumeration

### What it does
Lists the specific molecules a generic (Markush) structure covers, or counts them without listing. You draw the core with numbered dummy attachment points such as `[*:1]` and `[*:2]` and define what each can be, for example `R1: Cl, F, Br; R2: O, N`.

### How it works
Shipped: each substituent is a SMILES fragment, written without its attachment marker, that is joined to the core by a single bond in place of the numbered dummy atom, and the molecule is then sanitised with RDKit [source:rdkit]. The three modes answer different questions. Library size multiplies the number of choices at every variable position and builds nothing, and it ignores the valence filter because applying it would mean building every member; above 10^20 it reports the order of magnitude only. Sequential enumeration varies the first position fastest and stops at the cap (1000 by default). Random enumeration draws each position independently and uniformly, optionally from a fixed seed, never repeats a combination, and gives up after a bounded number of attempts rather than looping on a small library. Naming specific R labels enumerates only those and leaves the others as generic attachment points, so the results are still Markush structures. A label used at several positions counts as independent at each one. With the valence filter on, members with an impossible valence are dropped; with it off they are kept and labelled `[valence error]` in the list, and the number rejected is recorded either way.

### What the result means
The size is a count of combinations, not of distinct molecules: two choices of substituent can give the same compound, and no duplicate removal is done. Substituents join by a single bond, so a double-bonded substituent cannot be written, and a bare `O` becomes a hydroxyl. Shipped limits: nested R-groups and bond lists are not supported. The description also mentions atom lists, but the calculator builds its structure from the drawn core and the R-group text only and does not read atom lists from the drawing; the atom-list code exists in the module but is not reachable from this calculator.

### When to use it, when not
Use it to size a patent claim or a combinatorial library before building it, to take a reproducible sample of a class too large to walk, or to generate the compounds to feed another calculator. Do not read the size as the number of distinct compounds, and do not rely on atom lists here.

### Search for
Markush, R-group enumeration, library size, combinatorial library

### Sources
- [source:rdkit] -- the sanitisation and valence check applied to each member


## substance_analysis

### What it does
Says what kind of thing the structure is: a molecule, an ion, an ionic salt, a coordination compound, an organometallic or a mixture, with the evidence for the verdict. It is about the relationship between the parts, not about naming and not about how much of each element there is.

### How it works
Shipped: the structure is split into its connected components, each with a formula, a charge and a count. An organometallic sandwich such as a metallocene is recognised first, because its ionic drawing is three charged fragments whose charges cancel and would otherwise be called a salt. A single component with a metal bonded to something is a coordination compound, whose ligands are read off the metal's own bonds; a lone metal atom is an ion. Neutral disconnected parts are a mixture. Charged parts are an ionic salt unless two or more distinct cations and two or more distinct anions appear together, which is called "ambiguous", because nothing in the graph says whether it is two salts or four ions. An ionic association is reported as a qualitative relationship, evidenced by opposite charges, and never as a bond or a length. For a coordination compound the geometry is named only when a real 3D conformer is present: the pairwise donor-metal-donor angles, sorted, are compared with ideal polyhedra (linear, trigonal planar, tetrahedral, square planar, trigonal bipyramidal, square pyramidal, octahedral), and the nearest is named if the root-mean-square deviation is within 10 degrees. That tolerance was set from two measurements: a tris-chelate octahedron scores 7.6 degrees, and the two closest ideal shapes differ by 23.2, so the window is narrow. A 2D drawing gets no geometry. For a salt of two monatomic ions a lattice energy is estimated with the Kapustinskii equation from Shannon radii [source:shannon1976] [source:glasser1995].

### What the result means
An "ambiguous" or "mixture" verdict is a refusal that is a result, not an error: the structure does not say which ions belong together, and the calculator will not pick. A neutral disconnected drawing is not asserted to be one substance. The lattice energy is an estimate from radii alone, checked against 36 experimental Born-Haber values and inside 7.3% for all of them [source:kaya2022]; for singly charged 1:1 salts it runs 4 to 7% low, and for 2:2 salts it lands within 2%. It is not given for polyatomic ions, whose radii are a different measurement. A geometry "irregular, closest to octahedral" is a statement about a squashed shape, not a failure.

### When to use it, when not
Use it to confirm that a drawn salt is a salt and has the stoichiometry intended, to see the ligands and donor count of a complex, or to get a first estimate of the lattice energy of a simple halide or oxide. Use a real 3D structure if the geometry matters. Do not use it for bond lengths between ions or for which isomer of a complex is drawn.

### Search for
substance analysis, ionic salt, coordination compound, coordination geometry

### Sources
- [source:shannon1976] -- ionic radii behind the lattice-energy estimate
- [source:glasser1995] -- the generalised Kapustinskii equation
- [source:kaya2022] -- the 36 experimental lattice energies the estimate was checked against
