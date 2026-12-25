# Explainers: graph topology and stereochemistry

Hand-written, merged into `docs/CALCULATOR_REFERENCE.md`. Claims here are **shipped** (what this application's code does) or **measured** (a value this repository checked, named where it is). The index definitions are the standard graph-theory ones; the code is hand-written from RDKit's topological distance matrix, and no accuracy claim is made beyond the checks named below. RDKit [source:rdkit] supplies the distance matrix, the Balaban J, the stereo perception and the CIP labeller.

## topology_analysis

### What it does
Reports one block of whole-molecule counts and graph indices for the drawn structure: atoms, bonds, rings (by kind), chain and ring atoms and bonds, the cyclomatic number, eight distance- or degree-based indices (Platt, Randic, Balaban, Harary, hyper-Wiener, Wiener, Szeged, Wiener polarity), and the asymmetric-atom and chiral-centre counts. It is a function of the bond graph only: no coordinates, no charges, no electrons.

### How it works
Shipped: every index is computed from the molecule's bond graph and RDKit's topological distance matrix, except Balaban J, which is RDKit's own. Wiener is half the sum of all pairwise bond distances; hyper-Wiener adds the squared distances; Harary sums the reciprocal distances, so near pairs dominate; Wiener polarity counts atom pairs exactly three bonds apart; Platt sums, over bonds, the two end degrees minus two; Randic sums 1/sqrt(product of the end degrees); Szeged sums, over bonds, the number of atoms nearer one end times the number nearer the other (atoms equidistant from both ends count for neither). The cyclomatic number is bonds minus atoms plus components. Ring counts come from RDKit's ring set, and a ring counts as aromatic here only when every atom in it is aromatic, which is not RDKit's own bond-based count (biphenylene reads 3 here and 2 in RDKit; the BBB Score Descriptors calculator reports RDKit's). The chiral-centre count is perceived stereo elements, restricted to atoms with at most four neighbours; the asymmetric-atom count is RDKit's legacy four-different-substituents rule, and the two differ for a ring such as 1,4-dimethylcyclohexane (two stereogenic centres, no asymmetric atom).

### What the result means
A set of numbers about how the atoms are connected, not about what the molecule does. Wiener and Szeged grow with size and with how elongated the graph is; Harary falls as the graph gets more spread out; Randic and Balaban J fall with branching and ring closure in different ways. They are descriptors for comparing and correlating structures, not measurements of a physical property. The decimal-places setting only rounds the printed non-integer indices (Randic, Balaban, Harary); the stored fact keeps the number itself, so a score that reads it does not move with the setting. A structure of several fragments reports on the ChEMBL parent, the component the drawing's chooser selects.

Measured here: benzene gives Wiener 27, Randic 3.000, Platt 12 and Wiener polarity 3; n-butane gives Wiener 10, Randic 1.914, Platt 4 and Wiener polarity 1. Szeged is checked by identity, not by a reference value: it equals Wiener for any acyclic graph, and on every molecule measured with a ring of four or more atoms it exceeds it (cyclobutane 16 against 8, benzene 54 against 27). Where every ring is a triangle (cyclopropane, oxirane, aziridine, spiropentane) the two are equal.

### When to use it, when not
Use it as a quick structural fingerprint when comparing molecules, building a descriptor table, or checking that two drawings are the same graph. Do not read a graph index as a geometric or electronic quantity: two isomers with the same connectivity pattern can differ a great deal in shape and reactivity, and a conformer changes none of these numbers. The steric index of Cao and Liu is not in this report, because it needs a named reaction centre; it is its own per-atom calculator. A structure with a hypervalent centre (SF6, PF5) is not counted as having a chiral centre: five- and six-coordinate centres are reported as not assessed, never as achiral.

### Search for
topology, Wiener index, Randic, graph invariants

### Sources
- [source:rdkit] -- the distance matrix, the Balaban J, and the stereo perception behind the chiral-centre count

## topology_eccentricity

### What it does
Gives each atom its eccentricity: the greatest number of bonds between it and any other atom of the same component. Low values mark atoms near the middle of the graph; high values mark atoms at the edge. The result is a per-atom dataset that can be coloured on the 2D and 3D structure.

### How it works
Shipped: the row maximum of RDKit's topological distance matrix, taken over the atoms of the atom's own component only. RDKit marks an unreachable pair (atoms in different components) with 1e8; the maximum is taken over the reachable atoms, because across components there is no path. Taking the raw row maximum printed that sentinel as every atom's eccentricity on a salt (found on sodium acetate). A single-atom component reads 0. The unit is bonds.

### What the result means
A purely topological reading: how far, in bonds, the atom is from the farthest atom in its piece. The smallest value over a component is the graph radius and the largest is its diameter, which Topology Analysis does not list as such; they can be read off these values. No total over atoms is offered: a sum of eccentricities (65 for aspirin, for instance) is not a graph invariant, so the calculator declines to give one and says why.

### When to use it, when not
Use it to see which atoms are peripheral and which central in the bond graph, for example to colour a chain or a ring system. Do not use it as a measure of 3D exposure or accessibility: a buried atom can sit at the edge of the graph and an exposed one near its middle. Each component of a drawing with several pieces answers for itself.

### Search for
eccentricity, graph radius, peripheral atoms

### Sources
- [source:rdkit] -- the topological distance matrix the values are read from

## topology_distance_degree

### What it does
Gives each atom its distance degree: the sum of the bond distances from that atom to every other atom in its component. A small value marks an atom close to everything; a large value an atom far from most of the graph. The result is a per-atom dataset that can be coloured on the structure.

### How it works
Shipped: the row sum of RDKit's topological distance matrix, over the reachable atoms of the atom's own component (the same component rule, and the same 1e8 sentinel guard, as Eccentricity). The unit is bonds. Each pair of atoms is counted once from each end, so the sum over all atoms is twice the Wiener index; the calculator therefore declares half that sum as its molecular total and names it the Wiener index (246 for aspirin, where the raw sum 492 would belong to a quantity nobody names).

### What the result means
How central the atom is, averaged over the whole graph rather than judged by its single farthest neighbour. It rewards an atom for being near many others, so in a long chain the middle atoms read lowest and the ends highest, and it separates atoms that eccentricity ties.

### When to use it, when not
Use it, with Eccentricity, to rank atoms from the middle of the graph to its edge, or to read a molecule's Wiener index off its atoms. Do not treat it as a reactivity or accessibility measure: it knows nothing about element, bond order, charge or shape.

### Search for
distance degree, topological distance, atom centrality

### Sources
- [source:rdkit] -- the topological distance matrix the values are summed from

## stereocenters

### What it does
Marks each stereocentre and stereogenic double bond on the structure, coloured by its descriptor: R and S, the pseudo-asymmetric r and s, and E and Z, each its own colour. A centre whose configuration is not drawn is shown separately in grey instead of being left unmarked, so that a missing wedge is not read as the absence of a centre.

### How it works
Shipped: the descriptors come from the bundled nomenclature engine's own stereo perception, which reports only centres whose configuration is specified. The unassigned centres are then added from RDKit's perception and given their own category, because 2-butanol with its stereocentre undrawn comes back from the engine with none. A descriptor outside the six known ones (a relative label such as rel-R, for instance) is kept as a centre in the unassigned category with its text as the label, not dropped. The `include_unassigned` option switches the grey markers off; it is on by default. If the engine cannot read the structure the dataset is failed with its error, never an empty one.

### What the result means
A label per atom or bond saying what configuration the drawing specifies. Blue and orange mark R and S, lighter variants the lowercase pseudo-asymmetric labels, green and purple E and Z, grey a centre that exists but is not specified. A pseudo-asymmetric centre is one whose descriptor depends on the descriptors of the stereocentres around it. The labels are as good as the drawing: a flat structure shows every centre in grey.

### When to use it, when not
Use it to see at a glance which centres are defined and which are not, before enumerating isomers or naming the structure. Use Stereo Descriptors for a per-element text listing and Stereoisomers to enumerate the possibilities. Do not read a grey centre as an error: it is the honest state of an undrawn configuration. Five- and six-coordinate centres are outside the model and are not marked.

### Search for
stereocentres, CIP, R/S, chirality

### Sources
- [source:rdkit] -- the perception of centres left unspecified, which is what the grey markers come from

## stereo_descriptors

### What it does
Lists every stereo element RDKit perceives in the drawing, with its R, S, E or Z label from RDKit's CIP labeller, and states how many are undefined. Topology Analysis says how many stereocentres exist; this says which one is which.

### How it works
Shipped: elements are perceived with RDKit's potential-stereo search, not by walking the atoms' chiral tags, because a flat drawing of ibuprofen has a real stereocentre that carries no chiral tag at all and a tag walk would report nothing. Each perceived element is labelled by RDKit's new CIP labeller. An element that is not specified is listed as undefined; one that is specified but has no CIP label is listed as defined with no CIP label, not as undefined. Atoms with five or more neighbours are dropped from the list and named in a note as not assessed, because the tetrahedral model does not describe them (SF6 and PF5 used to be reported as one stereocentre each). Undefined elements are shown by default; the `show_undefined` option hides them but then says how many it hid, so a filtered list never reads as a complete one.

### What the result means
A line per element, such as `atom 3 (tetrahedral): R` or `bond 5 (double bond): E`, and a closing count of elements and of undefined ones. The indices refer to the drawing's own atoms and bonds. A label tells you what the drawn configuration is; it does not say the molecule is stable in that form, that the centre will not racemise, or that the compound exists.

### When to use it, when not
Use it to check a drawing before naming or enumerating it, and to find the centres you have not specified. Do not use the count as a measure of molecular complexity without reading the undefined ones, and do not expect a label for a centre the CIP rules cannot rank.

### Search for
stereo descriptors, CIP labels, E/Z, undefined stereo

### Sources
- [source:rdkit] -- the stereo perception and the CIP labeller

## stereoisomers

### What it does
Lists the stereoisomers of the drawn structure as structures, each with its SMILES. By default it keeps any stereochemistry that was drawn and varies only the centres left unspecified, which is what "what are the stereoisomers of this" almost always means for a partly defined drawing.

### How it works
Shipped: RDKit's stereoisomer enumerator is run on the drawing with a cap on the number of results (200 by default, the `max_structures` option). With `only_unassigned` on (the default) drawn centres are fixed; with it off they are varied too. The result says when the cap was reached, so a truncated list is not read as complete. It is run on the drawing, never on a 3D conformer: a conformer carries stereo perceived from its coordinates, so every centre is already assigned and nothing is left to vary. Measured on alanine with its centre unspecified, the drawing gives two isomers and a conformer of it gives one, whichever the embedder happened to produce.

### What the result means
The configurationally distinct ways to complete the drawing, not a ranking and not a claim that each is stable or obtainable. Enantiomers come out as separate entries, as do diastereomers. A molecule with n undrawn centres gives up to 2^n isomers, less when symmetry makes some identical, so the list is capped before it explodes.

### When to use it, when not
Use it to see how many isomers a partly drawn structure stands for, or to take each into another calculation. Do not assume every isomer can be made or is stable, and do not treat the output as a conformer or a tautomer list; those are separate calculators.

### Search for
stereoisomers, enantiomers, diastereomers, enumeration

### Sources
- [source:rdkit] -- the stereoisomer enumerator
