# Explainers: ionisation, charge states and pH-dependent properties

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is one of three kinds: **published** (a
registered source says it), **shipped** (what this application's code does, read from
`chem/descriptor_providers.py`, `chem/ph_curves.py`, `chem/logd.py` and `chem/pka_providers.py`) or
**measured** (a number the code's own comments or registry text record, and which says so). Nothing on
this page was measured for it. The pKa values behind most of these come from pkasolver; the pKa
calculator itself is explained in `pka.md`.

## ionisable_sites

### What it does
Lists each acidic or basic centre the pKa model found, says whether it is an acid or a base, and gives how much of it is ionised at a pH you choose (7.4 by default). It answers "which groups on this molecule are mostly charged at this pH".

### How it works
Shipped: it reads the same pkasolver predictions as the pKa calculator [source:pkasolver], so the two cannot disagree about a value or an atom. Whether a site is an acid or a base is read from the model's own protonation state for it. For each site it applies the Henderson-Hasselbalch relation for that one site alone, giving the share deprotonated (an acid) or protonated (a base), and it counts the sites more than half ionised. Where the model reports an ensemble spread, it also gives the range the share ionised would take across that spread. A site whose prediction carried no protonation state is listed with its pKa and marked as direction not known. The refusals are the pKa calculator's: pkasolver not set up, a failed run, or a run that worked and had nothing to say.

### What the result means
**Each site is judged alone.** Neighbouring sites shift one another's pKa (a diacid's second dissociation more than its first), so this says which groups are mostly charged and is not a distribution of the species the molecule exists as; for the whole molecule's dominant form use Major Microspecies. The pKa values inherit the model's error: a 24-compound check, recorded in the calculator's own support note, found a mean error of 0.15 pKa units where the model's fifty ensemble members agreed and 0.84 where they did not, and a confident 2.7 units out on 2,4-dinitrophenol. The spread is how far the members disagreed, not a confidence interval. "None predicted" means the model has no pKa for this structure, not that nothing here ionises.

### When to use it, when not
Use it to see which groups of a drug-like molecule are charged near physiological pH, and how sensitive that is to the pKa's uncertainty. Do not use it to count the charge of a molecule with several close sites (use the charge-versus-pH curve) or for an unusual structure the model has not seen. It needs the pkasolver environment set up under Settings > External tools.

### Search for
ionisable sites, acidic basic centres, fraction ionised, pKa sites

### Sources
- [source:pkasolver] -- the model that predicts the pKa of each site


## major_microspecies

### What it does
Draws the form of the molecule that dominates at a given pH: with the acid groups deprotonated or the basic groups protonated as they would be in a solution at that pH. Carboxylic acid at pH 7.4 becomes carboxylate, an aliphatic amine becomes an ammonium.

### How it works
Shipped: Dimorphite-DL enumerates the protonation states of the structure for the pH [source:dimorphite_dl], and the calculation takes one of them. The choice is made deterministic by setting the program's pH window to a single value: it enumerates states and does not rank them, and the order once came from the hash seed, so an isobutyrylfentanyl at pH 7.4 gave three different net charges across eight processes and its logD moved from 1.68 to 4.38. One correction is applied on top: an amide, thioamide or sulfonamide nitrogen is not protonated at physiological pH, and the library's plain-amine rule protonated tertiary amides (measured over fifteen drug-like molecules with known charge states: DMF, DEET, dimethylacetamide, N-methylpyrrolidone and fentanyl were wrong, all of that class). The correction only ever removes a proton the library added, never adds one. The result is in the input's atom order, carries a net charge in its label, and keeps your atom maps out of the library and back on their own atoms.

### What the result means
One structure: the form the rules say is predominant at that pH, not a mixture, and not a statement that the other forms are absent. Near a pKa two forms are about equally populated and the one drawn is a choice between them. The rules are Dimorphite-DL's own pKa table and patterns, not a calculation; a group the library has no pattern for is left as drawn. Other calculators that offer "take the major microspecies" (charges, hydrogen-bond sites, polar surface area, the Hückel analysis) use this same form.

### When to use it, when not
Use it to see the charge state at a pH you care about, or to feed a property calculation the form that exists in solution. Do not use it for a molecule with several close pKa values, where the real species distribution is the useful answer (the microspecies distribution calculator), or for metal complexes and unusual groups. It is only as good as the library's patterns: check the charge it gives for any class you rely on.

### Search for
major microspecies, protonation state, dominant form at pH, ionisation state

### Sources
- [source:dimorphite_dl] -- the library that enumerates the protonation states at a pH


## isoelectric_point

### What it does
Draws the net charge of the molecule across pH 0 to 14 and finds the pH where it crosses zero: the isoelectric point, the pH at which the molecule carries no net charge on average. It is the quantity that tells an amino acid's behaviour in electrophoresis or ion exchange.

### How it works
Shipped: the pKa values from pkasolver [source:pkasolver] are treated as sequential dissociation constants. For each pH, the fraction of each protonation state is computed from them (a monoprotic acid is exactly 50/50 at its pKa, and the fractions of a polyprotic system sum to 1 at every pH). Each state's charge is counted from the molecule's own acidic and basic groups, the fully protonated form carrying +1 per basic centre, and the net charge is the fraction-weighted sum plus any permanent formal charge. The crossing is found by bisection. It checked against glycine: with pKa values 2.34 and 9.60 it gives 5.970 against the textbook 5.97. A molecule whose net charge never crosses zero in the range has no isoelectric point there, and the result says that instead of giving a boundary value.

### What the result means
**The pKa values are treated as macroscopic, sequential constants, while pkasolver predicts per-site values closer to microscopic ones.** For a monoprotic molecule or a polyprotic one whose sites are well separated, the two coincide; for several sites with similar pKa the true speciation is more complex than this. If the model returns a different number of pKa values than the molecule has acidic and basic groups, the part that lines up is used. The pI inherits the model's pKa error (see Ionisable Sites). It needs the pkasolver environment.

### When to use it, when not
Use it for amino acids and other small molecules with a few well-separated groups, and read the curve rather than only the number. Do not use it for a permanently charged molecule, a molecule with many close pKa values, or a protein: the sequence-level isoelectric point of a protein is a different calculation.

### Search for
isoelectric point, pI, net charge vs pH, charge curve

### Sources
- [source:pkasolver] -- the model that predicts the pKa values the curve is built from


## logd

### What it does
Estimates the distribution coefficient logD of the molecule at a pH: how it partitions between octanol and water counting all its forms, ionised and not, rather than only the neutral one that logP covers. It draws the logD curve across pH and marks the chosen pH on it. For an ionisable drug it is the more relevant measure of lipophilicity in a body or a buffer.

### How it works
Shipped: three branches, and the report says which it used. With no acidic or basic centre, logD equals logP at every pH (logP from Crippen's fragment method [source:wildman1999]) and the curve is flat. With pkasolver set up and a pKa for the structure, it is Henderson-Hasselbalch: logD = logP minus the ionisation factor, where each acid contributes 10^(pH - pKa) and each base 10^(pKa - pH) and the sites compose multiplicatively, `sum(log10(1 + term))`, because only the neutral species is taken to partition. The sum form was a bug found and fixed here: it is exact for one site and wrong for more (it never reaches the doubly ionised scaling). The pKa values are assigned to acidic and basic groups by the molecule's own matched groups, the lowest to the acids and the highest to the bases. Without pkasolver, or with no prediction for the structure, the fallback is the Crippen logP of the dominant microspecies at that pH, labelled an approximation, and no curve is drawn, because logP sampled across pH would step between charge states and read as a logD curve. The charge state Dimorphite-DL gives at that pH is compared with pkasolver's predictions, and any disagreement is stated beside the number, never inside it.

### What the result means
A calculated logD, as good as the logP and the pKa behind it, and it assumes the neutral species alone partitions. **It under-predicts logD for zwitterions** (amino acids): glycine at pH 7 is nearly all zwitterion and the neutral form is vanishingly rare, so the model gives about -4.7 against a measured value near -3.2, because real zwitterions partition a little. Monoprotic acids and bases are unaffected, and ibuprofen and propranolol were checked. The fallback value is not a true logD and says so. Ion-pair partitioning into octanol is not modelled.

### When to use it, when not
Use it to see how lipophilicity of an acid or base changes with pH, and to flag a molecule whose logD at 7.4 is far from its logP. Do not use it for amino acids or other zwitterions, for permanently charged molecules, or as a replacement for a measured logD.

### Search for
logD, distribution coefficient, lipophilicity vs pH, Henderson-Hasselbalch

### Sources
- [source:wildman1999] -- the Crippen fragment method that gives the logP
- [source:pkasolver] -- the model that predicts the pKa values of the ionisable groups
- [source:dimorphite_dl] -- the library that supplies the dominant microspecies for the fallback


## hbond_vs_ph

### What it does
Counts the hydrogen-bond donors and acceptors of the molecule at each pH from 0 to 14 and draws both counts as curves. An acid's hydroxyl donates as drawn and its carboxylate oxygen accepts at pH 7.4, so the counts change as the molecule ionises.

### How it works
Shipped: at each pH, in steps of half a unit (coarser than the other curves, since each point builds a real structure), the dominant microspecies is built with Dimorphite-DL [source:dimorphite_dl], and the donors and acceptors are counted on it with RDKit's Lipinski definitions [source:rdkit]. The count at a pH is the dominant form's; a point where the library cannot build a species falls back to the drawn form for that pH only. It needs no pKa predictor, so it works without the pkasolver environment.

### What the result means
The counts of the single dominant form at each pH, not a weighted average over all forms: that would need each form's actual structure and not just its fraction, and is not what is computed. So the curves are steps, switching where the dominant form changes, and near a pKa the real molecule is a mixture the steps do not show. Donor and acceptor counts are atoms that can take part by RDKit's definition, not how strongly they hydrogen-bond. The dominant form is Dimorphite-DL's, with the amide correction described under Major Microspecies.

### When to use it, when not
Use it to see whether a molecule gains or loses hydrogen-bond donors and acceptors across the pH range it will meet, for example between stomach and blood. Do not read a step as a sharp transition, and do not use the counts as a measure of binding strength. For which atoms play which role at one pH, use Hydrogen-Bond Sites.

### Search for
hydrogen bond donors acceptors, pH dependent, H-bond curve, Lipinski vs pH

### Sources
- [source:dimorphite_dl] -- the library that gives the dominant microspecies at each pH
- [source:rdkit] -- the toolkit whose Lipinski definitions count donors and acceptors
