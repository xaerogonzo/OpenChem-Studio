# Explainers: oxidation states, oxygen balance and the Kamlet-Jacobs estimate

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/oxidation_states.py`,
`chem/energetics.py` and the registry entries) or **measured** (a number the code's own comments
or tests record, and which says so). Nothing on this page was measured for it. These pages describe
what the calculators compute and where they stop; they carry no preparation, handling or
formulation information.

## oxidation_states

### What it does
Gives each atom an oxidation state by the standard electron-counting rule, as a label on the drawing. It is bookkeeping for where the bonding electrons are assigned, not a measured charge, and it describes the structure as it was drawn.

### How it works
Shipped: each bond's electrons are given to the more electronegative atom, bonds between like atoms are split evenly, and the atom's formal charge is added. Electronegativities are the Pauling values as revised by Allred [source:allred1961]. Hydrogens are left off the display by default (the option shows them) but still contribute to their neighbours. The values are drawn as categories, not a scale, because iron(+3) is not "more" of anything than iron(+2).

### What the result means
**The refusal is the feature.** The rule was checked on eight cases and then found to fail on others, so the calculator declines instead of publishing an answer it knows is unreliable, and it reports the reason. Measured in the module's own record: magnetite comes out Fe +3, +4, +3 where the real answer is one iron(II) and two iron(III), and which iron gets the wrong number depends on how the SMILES was written; chromium hexacarbonyl gives chromium +6 against an answer of 0, iron pentacarbonyl +5 against 0 (back-bonding), and diborane gives boron +4 against +3 (the bridging bonds). Four near-misses are answered, not refused, because the rule is right on them: Hg2Cl2 (+1 each), methylmagnesium bromide (Mg +2), methyllithium (Li +1) and Fe2O3 (+3 each). So the refusal falls at transition-metal to carbon bonds and at metal clusters, not at every metal-carbon or metal-metal bond. The assignment is all-or-nothing: no partial answer is published beside a molecule the rule cannot describe. One limitation is known and was deliberately not ruled on: a formal charge typed on one atom of a delocalised ring makes that ring's states depend on where the charge was placed (cyclopentadienide gives one C(-2) and four C(-1)), and a rule against it would also refuse pyridinium, where the charge really is on nitrogen.

### When to use it, when not
Use it to check the oxidation state of a metal in a simple salt, oxide or main-group compound, or to see where a redox change happens in a drawn structure. Do not use it for organometallic or back-bonded complexes, mixed-valence solids or boranes, which it refuses, and do not read a number as a measured charge.

### Search for
oxidation state, oxidation number, redox, electron bookkeeping

### Sources
- [source:allred1961] -- the Pauling-scale electronegativities used to decide where each bond's electrons go


## oxygen_balance

### What it does
Says whether a substance carries enough oxygen to burn its own carbon and hydrogen, as a percentage of its mass. It reports two conventions side by side and is a statement about composition only.

### How it works
Shipped: it reads the empirical formula, so it accepts a salt and does not need a connected molecule. For carbon, hydrogen, nitrogen and oxygen the balance is 1600 times the oxygen the substance has, less what its carbon and hydrogen would need, divided by the molecular weight [source:klapotke2017]. One convention burns carbon to carbon dioxide and the other only to carbon monoxide; both are reported, and no option collapses them to one number. Beyond C/H/N/O each further element is burned to the product a source states or prints: chlorine to HCl, bromine to HBr, fluorine to HF, sulfur to SO2, boron to B2O3, phosphorus to P2O5 and each listed metal to its oxide [source:meyer2016] [source:conkling2019], on the carbon dioxide basis only. The accounting is Jain's [source:jain1987]. Iron and copper burn to the oxide of the state they are drawn in, so they need a formal charge, and the other oxide's figure is shown beside the answer. Iodine is left as I2 and asks for no oxygen. Chlorine is the place sources disagree: ammonium perchlorate is +34.0% with HCl but other printed values leave Cl2, so where a hydrogen took a chlorine the Cl2 figure is shown too. An element with no source is refused by name.

### What the result means
Measured, from the printed tables: TNT is -74.0% to carbon dioxide and -24.7% to carbon monoxide, a factor of three, and a substance can be negative on one and positive on the other. Of the 41 compounds whose formula and balance one reference book prints, 38 agree with this accounting to its one-decimal printing; the three that do not are recorded rather than fitted. The number is a composition figure. On its own it says nothing about how powerful or how sensitive a substance is, and the sign convention is the source's: a deficiency is negative. A structure drawn with an unsupported charge on iron or copper is refused, as is carbon tetrachloride or Teflon, where there is more halogen than the sources say how to burn.

### When to use it, when not
Use it as a quick composition check on an energetic or pyrotechnic formula, or to see how far a drawn structure is from stoichiometric combustion. Do not read it as a performance or hazard rating, and do not quote it without saying which convention was meant.

### Search for
oxygen balance, combustion stoichiometry, energetic composition, oxygen deficiency

### Sources
- [source:klapotke2017] -- the definition and the closed forms for the two conventions
- [source:meyer2016] -- the products used beyond C/H/N/O and the printed balances checked against
- [source:conkling2019] -- the valence of each element's product
- [source:jain1987] -- the method behind the per-element valences


## detonation

### What it does
Estimates the detonation pressure and velocity of a carbon, hydrogen, nitrogen and oxygen explosive from the Kamlet and Jacobs correlation. It will not run unless it is given two numbers it cannot derive.

### How it works
Published: pressure in kilobar is 15.58 times the loading density squared times phi, and velocity in mm per microsecond is 1.01 times the square root of phi times (1 + 1.30 times the loading density), where phi is the number of moles of gaseous product per gram times the square root of their mean molar mass times the square root of the heat of detonation [source:kamlet1968]. Shipped: the gas composition comes from the paper's water-and-carbon-dioxide decomposition of the formula, and the heat of detonation from the supplied enthalpy of formation. The constant 15.58 is the paper's, stated four times there; a textbook prints 15.88, which gives a 1.9% different pressure and equally plausible values, so a test pins the constant by name. The paper's printed equation for mean gas mass has a typesetting error that gives RDX a negative molar mass; the code uses the form that follows from the paper's own preceding equation and reproduces the paper's tables. An opt-in correction reduces the pressure by 6% above a G of 0.93 to match one thermochemical code, which the paper says is not necessarily right for real detonations.

### What the result means
Measured against the paper's own tables: the first-stage arithmetic from the four inputs reproduces eight table rows to 0.08 kbar and 0.012 mm/us, and four mean-gas-mass values match exactly. The result is an empirical correlation that was fitted to reproduce a 1968 computer code. It is not a measurement and not a safety assessment. Two required inputs are never estimated: the loading density at which the charge is actually loaded, which is not a predicted crystal density and which pressure depends on as its square, and a measured condensed-phase enthalpy of formation. The usual route from an ideal-gas value to a condensed one excludes every classic energetic material, because the nitro groups themselves count as the rotors that put them outside its domain [source:westwell1995]. Below a loading density of 1.0 g/cm3 the paper warns of complications, which the result states rather than refuses. It refuses for any element outside C, H, N and O, for a composition whose oxygen lies outside the range the decomposition assumes (an over-oxidised compound such as nitroglycerin, or one with too little oxygen to form water), and for either missing input, naming which.

### When to use it, when not
Use it to reproduce a published estimate or to compare formulations on one scale when you hold both measured inputs. Do not use it to rank compounds from a structure alone, and do not treat it as predicting the behaviour of a real charge.

### Search for
detonation, Kamlet-Jacobs, detonation velocity, detonation pressure

### Sources
- [source:kamlet1968] -- the correlation, its constants and the tables checked against
- [source:westwell1995] -- why a condensed-phase enthalpy cannot be estimated for energetic materials by the usual rule
