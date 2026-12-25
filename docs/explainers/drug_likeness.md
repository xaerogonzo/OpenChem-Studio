# Explainers: CNS drug-likeness and ADMET predictions

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/mpo_scores.py`,
`chem/bbb_stereo.py`, `chem/admet_providers.py` and the registry entries) or **measured** (a number
the code's own comments record, and which says so). Nothing on this page was measured for it. The
bibliographic details of the three papers cited here were checked against Crossref when they were
registered; the papers themselves were not opened for this page.

## cns_mpo

### What it does
Scores how well a molecule fits the property profile typical of drugs that reach the brain, on a scale of 0 to 6. A higher score means a profile closer to successful central-nervous-system drugs; 4.0 or more is generally taken as favourable.

### How it works
Shipped: the CNS multiparameter optimisation score [source:wager2010]. Six properties are each turned into a desirability between 0 and 1 and added. Molecular weight scores 1 up to 360 and falls to 0 at 500. LogP scores 1 up to 3 and 0 at 5, using Crippen logP [source:wildman1999]. TPSA is 0 below 20 and above 120, rising to 1 at 40 and falling from 90. Hydrogen-bond donors score 1 at none and fall linearly to 0 at four. LogD at pH 7.4 scores 1 up to 2 and 0 at 4. The most basic pKa scores 1 up to 8 and 0 at 10. LogD and the pKa term need the pkasolver predictions; the breakpoints were fixed by a documented worked example of aspirin, whose total of 5.75 they reproduce exactly (the donor function in particular: a linear fall to zero at four gives 0.75 for one donor, where a 0.5 to 3.5 window gives 0.833 and does not match).

### What the result means
**Without pkasolver the score is out of 5, not 6.** The pKa term is left out and said to be, because scoring it as favourable would inflate every basic compound. LogD is then replaced by logP, which is the right limit for a non-ionisable molecule and an overestimate for an ionisable one, and the result says so. With a molecule that has no basic centre, the pKa term is also unavailable and the score is out of 5. A score near the 4.0 line is not a prediction of brain penetration; it is a property-profile heuristic, and the breakpoints checked against one worked example are not a validation on brain-exposure data.

### When to use it, when not
Use it to rank or triage compounds for a CNS project on one common scale, and to see which of the six terms costs the most. Do not read a high score as proof of brain exposure or a low one as proof of exclusion, and do not compare a score out of 5 with one out of 6.

### Search for
CNS MPO, brain penetration, multiparameter optimisation, desirability

### Sources
- [source:wager2010] -- the CNS MPO approach: six properties, 0-6, favourable at 4 or more
- [source:wildman1999] -- the Crippen logP used for the logP term


## bbb_descriptors

### What it does
Reports the five inputs of the blood-brain barrier score: aromatic ring count, heavy-atom count, MWHBN, TPSA and the most basic pKa. It does not report the composite score itself.

### How it works
Shipped: the descriptors of Gupta et al.'s BBB Score [source:gupta2019]. Aromatic rings and heavy atoms are counts; MWHBN is (hydrogen-bond donors + acceptors) divided by the square root of the molecular weight; TPSA is the topological polar surface area; the most basic pKa comes from pkasolver, taking the highest of the predicted values above the acidic ones. An option uses the dominant protonation state at a pH first. The pKa line says why it is unavailable if the predictor is not set up, and the other four inputs are unaffected.

### What the result means
Five numbers, not a score. **The composite is not computed** because its stepwise and polynomial weight functions are not available here, and one worked example cannot validate five unknown curves: a reconstruction that hit the example's total would prove nothing, since five free functions can be tuned to any single number. Checked against that worked example for sildenafil: aromatic rings 3 and heavy atoms 33 match exactly, MWHBN is 0.3672 against 0.37 (which confirms the definition above), and TPSA is 113.42 against 109.13, a real 4% difference between two TPSA implementations. The pKa does not agree: pkasolver gives 9.15 where the example gives 6.59 for the piperazine, and literature values for sildenafil cluster nearer 6.5, so the example is probably closer. It is reported as this model's value, not adjusted toward it. The score runs 0 to 6 with 4 to 6 indicating a CNS drug.

### When to use it, when not
Use it to see the size, polarity and basicity inputs that this model family says matter for brain penetration, and to compare a series. Do not treat the numbers as the BBB score or add them yourself, and do not use the pKa without checking it where a basic centre drives the answer.

### Search for
BBB score, blood-brain barrier, MWHBN, CNS penetration

### Sources
- [source:gupta2019] -- the five descriptors and the 0-6 score they feed


## admet_ml

### What it does
Predicts whole-molecule ADMET properties from a trained model: hERG blockade, inhibition of five CYP isoforms, CYP substrate status for three, and Ames mutagenicity at the default tier, and more at the Advanced and Research tiers. Each is a model probability or value, not a measurement.

### How it works
Shipped: ADMET-AI [source:swanson2024], a multi-task chemprop model trained on the Therapeutics Data Commons ADMET data [source:tdc_admet], run as a separate process in its own Python environment (it needs a large torch stack, so it lives beside the application and is set up under Settings > External tools, as pkasolver is). The structure is sent and the predictions come back. The model emits 104 columns, 52 properties and a percentile twin of each against about 2,500 approved drugs, and a tier chooses which are shown: Basic keeps the original ten; Advanced adds the ADME block (Caco-2, aqueous solubility, intestinal absorption, blood-brain barrier, plasma protein binding, drug-induced liver injury, rat LD50); Research adds endpoints shown beside the reason they are not trusted (P-glycoprotein, oral bioavailability, volume of distribution, half-life, clearance, the Tox21 panel and others). Each endpoint carries a sentence about how well it held up.

### What the result means
**These are predictions, and the application cannot measure their accuracy itself.** The shipped weights were trained on all of the TDC data, so no TDC molecule is held out; measured AUROC came out above the model authors' own published figure on 13 of 13 endpoints, mean +0.059, which is that leakage showing. The accuracy figures quoted are the authors' held-out numbers, labelled as theirs. What was measured here is whether an endpoint beats a molecular-weight-and-logP baseline, which stays valid since leakage inflates the model and not the baselines. **hERG follows size and lipophilicity:** on 19 compounds chosen to break that, 15 were right at 0.5, the false alarms were large lipophilic non-blockers (atorvastatin 0.766, fexofenadine 0.698, cetirizine 0.552) and the one miss was small and polar (sotalol 0.215). A high hERG score on a large lipophilic compound is weak evidence; a low score on a small polar one is not safety. **CYP holds up better**: the size correlation is +0.24 against hERG's +0.82, and known inhibitors average a peak of 0.696 against 0.071 for renally cleared drugs, but a low score is the one to distrust (clarithromycin and ciprofloxacin, known inhibitors, scored near zero). **Ames** tied a set of structural alerts on 26 compounds (92% each) while failing on different ones, so a hit from either is worth taking as the screen. P-glycoprotein was demoted to Research because logP alone scored 0.89 against the model's 0.97.

### When to use it, when not
Use it to flag compounds for follow-up, to compare analogues, and as a second opinion beside the rule-based hERG checklist, which says which structural factors are present. Do not report a probability as a measured result or as a validated accuracy, use a Research endpoint as an answer, or treat a clean score as a safety conclusion. It needs the external environment set up and a few seconds per molecule.

### Search for
ADMET, hERG, CYP inhibition, Ames mutagenicity

### Sources
- [source:swanson2024] -- the ADMET-AI model and platform
- [source:tdc_admet] -- the training data, and why held-out accuracy cannot be re-measured here
