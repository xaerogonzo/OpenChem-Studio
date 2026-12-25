# Explainers: molecular docking and the regulatory screen

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/docking_providers.py`,
`chem/pose_choice.py`, `chem/pose_plausibility.py`, `chem/regulatory/` and the registry entries) or
**measured** (a number the repository's own benchmark records, and which says so). Nothing on this
page was measured for it. The regulatory section refers to rules by what they are, never by
reproducing their contents.

## docking.vina

### What it does
Docks a ligand into a receptor with AutoDock Vina and returns ranked poses with a score for each and an analysis of the contacts each makes. It is started from the Docking panel, which supplies the receptor and the search box.

### How it works
Published: Vina searches for ligand positions and conformations and scores each with an empirical function, in kcal/mol [source:trott_olson2010] [source:autodock_vina]. Shipped: the receptor and ligand are both prepared at the same declared pH (7.4 by default), so a basic amine is typed as a donor. The search effort, called exhaustiveness, defaults to 25 here rather than Vina's 8, because a study found little change above 25 and recommended 8 with 25 as an option when time allows [source:agarwal2022]; this is a choice of effort and not a claim of optimality. The default number of poses is 9. A second scoring function, Vinardo [source:quiroga2016], is offered beside Vina's; the two are not on one scale, so a stored result records which produced it. After the run, interaction analysis is attached to each pose, and four distance checks are recorded for it: a clash with the receptor, a clash inside the ligand, whether it lies in the search box and whether it touches the receptor.

### What the result means
**Pose 1 is the best-scoring pose, not a verified one.** Measured, by redocking each catalogued receptor with its own crystal ligand on real Vina 1.2.7 with a pinned seed: of 47 receptors where the distance could be measured, the top-ranked pose was within 2.0 Å of the crystal pose for 35 (74%), a pose that close existed among the nine but was not ranked first for 9 more (19%), 2 were in the right pocket with no close pose and 1 was in the wrong pocket; the best of nine was right for 44 of 47 (94%). The score cannot separate poses closer in score than its published standard error of 2.85 kcal/mol, so the panel names poses that score within that of pose 1 yet sit more than 2 Å from it and asks you to look at both. The four distance checks do not separate right poses from wrong ones: of 25 top poses that missed, none was flagged, and across all poses 6 of 527 wrong and 2 of 180 correct ones were. A pass means "not impossible", not "right", and bond lengths, angles and planarity are deliberately not checked. The column is a Vina score, not a binding affinity.

### When to use it, when not
Use it to generate candidate poses for a ligand whose site is known and to compare ligands in the same box. Do not rank unlike ligands by score, and do not trust one pose on its score alone. The redocking figures are optimistic: the box was drawn around the crystal ligand, which tests a well-aimed search and not pocket finding, the ligand's own crystal pocket is already shaped for it, the distance is a lower bound that a flipped ligand can pass, and each receptor was one run with one seed. The repository also tested a second engine, a learned rescoring and a fingerprint rescoring as ways to rank poses better, and none helped on this catalogue, so nothing replaces Vina's ranking here.

### Search for
docking, AutoDock Vina, binding pose, receptor ligand

### Sources
- [source:trott_olson2010] -- the Vina scoring function and its standard error
- [source:autodock_vina] -- the Vina 1.2 software that is run
- [source:agarwal2022] -- the study of search effort behind the exhaustiveness default
- [source:quiroga2016] -- the Vinardo scoring function offered as an alternative


## regulatory_screen

### What it does
Reports which regulatory frameworks have something to say about the drawn structure, from the rulesets that are loaded: the chemical-weapons schedules, controlled-substance and workplace-exposure lists the application ships, and any rulesets you add. It is not a compliance check and never says whether anything is legal.

### How it works
Shipped: every rule keeps the law and this application's reading of it as two separate records. The legal record holds the authority, the instrument, the section and the verbatim wording with its citation; the machine record holds the pattern and the assumptions and limitations accepted in writing it, so a reviewer can see where they diverge. Five rulesets are hand-reviewed and shipped [source:cwc_annex_on_chemicals] [source:dea_listed_chemicals] [source:osha_1910_1000]; generated data is machine-owned. A structure is compared with salts stripped, so a salt of a listed substance matches a rule written for the substance, and isomers are matched on the connectivity block of the InChIKey. A match that ignores stereochemistry is reported separately from an exact one, because the two are different claims. The jurisdiction can be narrowed to one of nine places. A date withholds rules that took effect after it, and a date that cannot be read refuses rather than falling back to a current-rules screen. Near misses, which name the rule and which of its features the structure has, are shown unless turned off. A structure the screen cannot read, such as a held hypervalent one, is refused, never screened.

### What the result means
**"No matches" is not "not regulated".** The result states the coverage of every ruleset consulted in the same breath as the findings, because the dangerous failure of a screening tool is silence read as reassurance. The vocabulary is matched rules, rulesets consulted, coverage and revision date; nothing says compliant or not controlled. An undated rule is not filtered by a date, which is narrower than "applies at every date" and deliberate, since emptying a majority of the file would look exactly like an unlisted substance. A dated screen can say when a rule started but not when it stopped, because no ruleset records repeal or expiry, so a rule since removed is still reported. Where jurisdictions disagree, each is shown.

### When to use it, when not
Use it as a first prompt to ask whether a structure needs a closer legal look, or to check a library against your own organisation's list. Do not use it to decide that something may be made, shipped or held. For that, ask someone who is accountable for the answer, with the original instruments, not this report.

### Search for
regulatory screen, controlled substance, compliance, scheduled chemical

### Sources
- [source:cwc_annex_on_chemicals] -- the chemical-weapons schedules, one of the shipped rulesets
- [source:dea_listed_chemicals] -- the controlled-chemical lists, one of the shipped rulesets
- [source:osha_1910_1000] -- the workplace air-contaminant limits, one of the shipped rulesets
