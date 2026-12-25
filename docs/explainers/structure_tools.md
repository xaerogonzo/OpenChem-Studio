# Explainers: the structure tools

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is one of three kinds: **published** (a
registered source says it), **shipped** (what this application's code does, read from
`chem/structure_annotation.py`, `chem/structure_generators.py`, `chem/mpo_scores.py` and `chem/substructure.py`) or
**measured** (a number the code's own comments record, and which says so). Nothing on this page was
measured for it. None of these calculators gives a property value: each shows structure, either by
marking atoms on the drawing or by listing other structures.

## ring_systems

### What it does
Colours each ring atom by the ring system it belongs to, and says what kind of system it is: a single ring, a fused system, a bridged one or a spiro one. In a fused system the shared atoms are marked, in a bridged one the bridgeheads, and in a spiro one the spiro centre. A ring system is one unit, the way it is named: naphthalene is one fused system of ten atoms, not two benzene rings.

### How it works
Shipped: the rings are perceived by the built-in nomenclature engine, the same one that names structures [source:iupac_namer], on the structure as drawn, so it needs no conformer and works offline. The engine reports the atoms of each system, its kind and its fusion atoms. The bridgeheads of a bridged system are then found from the graph (the atoms with three ring bonds), and the spiro centre of a spiro one, because the engine reports bridge sizes and not their endpoints. Each system gets a colour from a qualitative palette: the number is an identifier, so system 2 is not "more" than system 1. The label option chooses between the locant with the role (the default), the role alone, or the name of the ring system.

### What the result means
A partition of the ring atoms into systems and a statement of each one's kind. An acyclic molecule returns an empty result and not a failure, because having no rings is a fact about ethanol and not an error. The locants shown beside the roles exist only where the engine could number the structure (see IUPAC Locants); otherwise the role alone is shown. If the engine cannot perceive the structure the result fails with its message and nothing is coloured.

### When to use it, when not
Use it to see at a glance what the rings of a molecule are and how they are joined, before reading a name or a scaffold. It describes rings only: for the atoms of the substituents use Functional Groups, and for the ring-and-linker core as a structure use Structural Frameworks. The nomenclature engine's own perception is the reference, so a ring system the engine does not classify the way you would is a question for the naming benchmark and not for this view.

### Search for
ring systems, fused rings, bridged spiro, ring explorer

### Sources
- [source:iupac_namer] -- the vendored offline nomenclature engine that perceives the ring systems


## structural_frameworks

### What it does
Reduces a molecule to its core. It gives two structures: the Bemis-Murcko scaffold (every ring system plus the chain of atoms linking them, with the side groups removed) and the generic framework (that scaffold with every atom made carbon and every bond single). The scaffold says what the core is; the generic framework says what shape it has, whatever the elements and bond orders.

### How it works
Shipped: RDKit's Murcko scaffold function takes the scaffold, and its generic-scaffold function makes the framework from it, with a 2D layout computed for the drawing. Each entry carries its SMILES and its kind in the result. The generic framework is on by default and can be switched off with the option. An acyclic molecule has no ring to hold a scaffold, so it returns nothing and the result is named "no scaffold"; this is a statement about the molecule, not a failure.

### What the result means
The scaffold is the part of the structure that is the same across a series of substituent changes, and the generic framework is the part that is the same across changes of heteroatoms as well. Two molecules with the same generic framework are the same shape of core, not the same chemistry. The scaffold keeps the atoms and bond orders of the core as drawn, so two analogues that differ in a ring heteroatom have different scaffolds and the same generic framework. The definition is a convention, not a measurement: nothing here says that a core is the pharmacophore.

### When to use it, when not
Use it to group analogues by their core, to find what two structures share at the level of shape, or to see the ring skeleton without the substituents. It does not say anything about which substituents matter. RDKit's scaffold keeps an atom that is double-bonded to a ring atom, so the oxygen of a ring carbonyl stays in the core (cyclohexanone's scaffold is cyclohexanone), while a side-chain double bond is dropped (an acetyl group's oxygen goes with the acetyl). For the rings alone, with their kinds, use Ring Systems.

### Search for
scaffold, Bemis-Murcko, generic framework, core structure

### Sources
- [source:rdkit] -- the toolkit whose scaffold functions produce both structures


## locants

### What it does
Draws the IUPAC numbering onto the structure: which atom is C-3, which is N-7. The atoms are coloured by where the number came from, because the three sources have different reach.

### How it works
Shipped: the nomenclature engine names the structure [source:iupac_namer] and its naming tree is read for the numbering. A number comes from one of three places: this structure's own parent numbering (the chain or ring it was named on), the conventional numbering of a retained ring skeleton such as the one a purine or a naphthalene has, or the numbering of a substituent, taken from that prefix's own parent and carried back to the atoms of the whole molecule. The option writes the element in front of the number, so that a heterocycle reads N7 and not 7. The result's provenance carries a sentence saying what was numbered and what was not, so an empty result explains itself.

### What the result means
It is the numbering the name uses, shown on the atoms, and it is only as complete as the name's tree. A structure named by a retained name has no derived numbering, so it can show few numbers or none, and the result says that and does not draw a blank molecule. Measured on the naming corpus on 2026-09-17 (187 molecules): 111 got any locant, and the figures moved afterwards, since carrying substituent numbering back raised the heavy-atom coverage from 38.5% to 47.5%, so a coverage figure belongs to a date. It is the engine's numbering, and the engine's choice of one of several valid numberings is its own, which the naming benchmark scores against OPSIN.

### When to use it, when not
Use it to read a name against a drawing, or to check which position a substituent is on. Do not read a missing number as a missing atom or a failure, and do not take a number as authority where the structure is named by a retained name without one. For the rings and their roles without numbering, use Ring Systems. The IUPAC recommendations the numbering follows are in [source:iupac2013].

### Search for
IUPAC numbering, locants, atom numbers, position numbers

### Sources
- [source:iupac_namer] -- the vendored nomenclature engine whose naming tree supplies the numbering
- [source:iupac2013] -- the IUPAC Blue Book, which states the numbering rules the names follow


## functional_groups

### What it does
Marks the functional groups, ring systems and structural features of a structure, each coloured by kind and labelled at the atom it belongs to: carboxylic acid, ester, amide, ether, and a hundred or so more. It answers "what kinds of chemistry are on this molecule".

### How it works
Shipped: every feature is defined once in one vocabulary, each cited to an IUPAC definition (the Gold Book [source:iupac_goldbook], or the Blue Book [source:iupac2013] where the Gold Book has none), and each is detected once: Fragment Counts counts the same detections this draws, and the Atom Inspector lists them atom by atom. Overlaps are resolved by rule. Where one feature is the better description of another's atoms, the second is hidden (an acetal's two oxygens are not also shown as ethers); a more specific feature is shown beside its general one (a lactam beside its amide). Charged forms are labelled as drawn, so a carboxylate is not called a carboxylic acid, and nothing is inferred about pH. A ring system is reported as a ring system, benzene or 1H-indole, and not as a group. Colours are assigned within the molecule in a fixed order and not per group type, since a fixed colour for each of some hundred features would collide in a seven-colour palette: the label carries the meaning. The option "Suffix-eligible groups only" narrows the view to the groups the naming engine would consider for a suffix.

### What the result means
Which groups are present, as the vocabulary defines them, and where. A group that is absent here is absent from the vocabulary's definition and not necessarily from the chemistry: the vocabulary is a fixed list and does not cover every group a chemist would name. The hidden and nested rules mean the count of groups is a count of descriptions of the structure, so two groups on the same atoms are not two things. No reactivity, acidity or biological role is claimed.

### When to use it, when not
Use it to see what a structure is made of, to check that a drawing has the groups intended, or to find the groups a name's suffix comes from. For a particular pattern of your own, use Substructure Search with a SMARTS. For counts, use Fragment Counts, which counts the same detection.

### Search for
functional groups, structural features, group explorer, fragment annotation

### Sources
- [source:iupac_goldbook] -- the IUPAC definitions the vocabulary's features are cited to
- [source:iupac2013] -- the IUPAC Blue Book, used where the Gold Book has no definition


## substructure_search

### What it does
Finds every place a pattern occurs in the molecule and highlights those atoms in 2D and 3D. The pattern is a SMARTS string, a standard way of writing a substructure with atom and bond conditions, and you can pick one from a list of sixteen common ones (carboxylic acid, ester, amide, primary amine, the basic-amine pattern used for hERG risk, alcohol, phenol, ether, ketone, aldehyde, nitrile, nitro, sulfonamide, halogen, aromatic ring and benzene ring) or type your own.

### How it works
Shipped: RDKit parses the pattern and returns each distinct match as a tuple of atom indices; the result names the pattern and the number of matches. Every atom gets a value, 1 for an atom inside a match and 0 for all others, so the colour scale has two values to separate and the matches show as a two-tone highlight. A typed SMARTS overrides the list, so your pattern is never silently replaced by a leftover dropdown choice. A pattern that does not parse, or no pattern at all, fails with a message saying so, because that would otherwise look the same as a valid pattern with no hits. The number of matches is reported beside the count of atoms covered, which is a different number: two overlapping matches of a three-atom pattern are two matches over fewer than six atoms.

### What the result means
Where the pattern matches, as RDKit's matcher defines matching, on the structure as drawn with its perceived aromaticity. Zero matches means the pattern did not match this drawing, which is not the same as the group not being in the molecule: a pattern written for one drawing convention (a carboxylate against a carboxylic acid, a nitro group drawn charge-separated or as a pentavalent nitrogen) can miss a different one, and the list's nitro pattern is written to take both drawings of it. The patterns in the list are starting points that are simple enough to check by eye or are validated elsewhere in the program, not a complete vocabulary.

### When to use it, when not
Use it to find a group by pattern, to check what a SMARTS of your own selects before using it as a filter, or to highlight a feature. For a named, defined set of groups with no pattern to write, use Functional Groups. Check a new SMARTS on a few structures where you know the answer: a pattern is code, and a pattern that is too loose highlights more than you meant.

### Search for
SMARTS, substructure, pattern match, highlight atoms

### Sources
- [source:rdkit] -- the toolkit that parses the SMARTS and finds the matches


## tautomers

### What it does
Lists the tautomers of the structure: isomers that differ in where a hydrogen sits and which bonds are double, such as the keto and enol forms of a carbonyl compound. Each is drawn, the canonical one is flagged, and the list is ordered by RDKit's own preference score.

### How it works
Shipped: RDKit's tautomer enumerator generates every form it can reach from the drawing, up to a cap (200 by default, settable). The canonical tautomer is the one its standardizer picks, and it is flagged because it is the form a database would store. The forms are ordered best first by the enumerator's scoring function, with ties broken by SMILES so the order is stable, and each carries its rank, with tied forms shown as tied. It must be given the drawing and never a 3D conformer: a conformer's explicit hydrogens send the enumerator to structures that are not tautomers of anything (measured on alanine: 4 sensible forms from the drawing against 10 from a conformer, among them forms that are not valid structures of alanine), so the result is more and worse. The result records the RDKit version and the name of the score function, since the score can change between releases.

### What the result means
**The score is a rule-of-thumb preference, not an energy and not a probability.** A form ranked first is the one the rules favour, and a tie means the rules do not separate those forms. Nothing here says which form dominates in a flask, and the list is only as complete as the enumerator's rules: a tautomer the rules do not generate is simply absent. If the cap is reached the result says it is truncated.

### When to use it, when not
Use it to see which forms exist and to spot a drawing that is a minor form of the structure; use the canonical flag when you want the form a database would hold. For an energy-based comparison of the tautomers, the Tautomer Distribution job in the Quantum Chemistry panel optimizes each one with ORCA, and it is not validated either. Do not read the ranks as populations.

### Search for
tautomers, keto enol, tautomer enumeration, canonical tautomer

### Sources
- [source:rdkit] -- the toolkit whose tautomer enumerator and scoring function produce the list


## resonance_forms

### What it does
Draws the resonance contributors of the structure: the different ways of placing the electrons (the two forms of acetate, the charge-separated forms of a nitro group or of diazomethane) that together describe one molecule. They are not isomers and none of them exists alone.

### How it works
Shipped: RDKit's resonance supplier produces the forms with a chosen set of flags. Two sets are offered. "Major contributors" allows charge separation; the wider set also allows incomplete octets and unconstrained cations and anions. The choice is exposed because RDKit's defaults return no forms at all for some molecules (measured: zero for diazomethane), and because adding the wider flags takes diazomethane from 2 forms to 6. The forms are built from the molecule objects and are never deduplicated by canonical SMILES: acetate's two forms both serialize to the same canonical SMILES, `CC(=O)[O-]`, though they have different bond orders, so deduplicating would silently halve the list. Each form is labelled by number, with a kekulized SMILES in its data. A cap on the number of forms (200 by default) is applied.

### What the result means
A list of the contributors RDKit can generate under those flags, in its own order, which is not a ranking of how much each contributes. The forms are a way of drawing delocalization, and the real molecule is the hybrid, so one form is not "the" structure. The wide set includes forms with incomplete octets that a chemist might discard, so the number of forms is not a measure of how delocalized the molecule is. A molecule with no conjugation returns itself.

### When to use it, when not
Use it to see where a charge or a double bond can move, or to check a drawing against the forms a chemist would write. Do not use the count as a stability measure. For atoms whose charge or bond order differs across forms, the charge and bond-order calculators work from one structure and do not average over these forms unless they say so.

### Search for
resonance, contributors, delocalization, resonance structures

### Sources
- [source:rdkit] -- the toolkit whose resonance supplier produces the forms
