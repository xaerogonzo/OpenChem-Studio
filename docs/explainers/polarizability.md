# Explainers: polarizability and the Crippen atom contributions

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is **published** (a registered source says
it), **shipped** (what this application's code does, read from `chem/electronic_properties.py`,
`chem/polarizability_miller.py` and `chem/descriptor_providers.py`) or **measured** (a number the
code's own comments record, and which says so). Nothing on this page was measured for it.

## polarizability

### What it does
Estimates the molecular polarizability in cubic angstroms: how easily the molecule's electron cloud is distorted by an electric field. It matters for refractive index, dispersion (van der Waals) attraction and the strength of ion-induced dipole interactions. It offers three methods, which are different quantities and not settings of one, and the result names the one used. An optional step takes the dominant protonation state at a pH first. Every method gives an isotropic average, not a tensor.

### When to use it, when not
Use it for a quick estimate of how polarisable a molecule is, or to compare related compounds under one method. Compare values only within a method. Do not use it for a tensor or anisotropy, for charged or highly unusual species, or to settle a small difference: the methods disagree by more than that. A molecule with an element or atom type outside the chosen method's table is refused for that method, with the reason.

### Search for
polarizability, refractivity, Miller, atomic additive

### Method: Atomic additive

#### How it works
Shipped, from the structure alone: one fitted value per element, summed over the atoms, hydrogens included. The element values were fitted by this project by weighted least squares on the relative error to 425 experimental solvent polarizabilities [source:bosque2002], with one further constant per molecule in a second fit that used the CRC Handbook's table of molecular polarizabilities as its data [source:crc_handbook]. Nine elements (H, C, N, O, F, S, Cl, Br, I) are well covered. P and Si were fitted to eight and six molecules, so a result containing one is flagged as less certain. Boron and selenium were not fitted, keep an unsourced value and carry a warning.

#### What the result means
**There is no hybridisation dependence.** Measured against its fitting data: within about 2% on solvents like those it was fitted to and 4% on a second, gas-phase set. Very small molecules run low (water was 28% low before the per-molecule constant and about 9% low after), fused aromatics about 11% low, and anything unlike the fitting set can be further off. Over-coordinated centres run lower still: measured against SF6, SeF6 and PF5 it was 21%, 23% and 8% low, and a result with such a centre carries that warning.

#### Sources
- [source:bosque2002] -- the solvent polarizabilities the element values were fitted to
- [source:crc_handbook] -- the molecular polarizability table used for the second fit

### Method: Miller ahp

#### How it works
Shipped: plain additivity over hybridisation-typed atoms, alpha = sum of alpha_A, using Miller's published table [source:miller1990]. It is the additive column of Miller's method, not a quantity you can sum from the other.

#### What the result means
An empirical scheme fitted by Miller to about 240 molecules, so a structure unlike those is a guess; isotropic. Squaring a sum is what makes the other Miller column not additive, so the two columns are not interchangeable and this one is the additive answer.

#### Sources
- [source:miller1990] -- the atomic-hybrid parameters

### Method: Miller ahc

#### How it works
Shipped: alpha = (4/N)(sum of tau_A)^2, summed over the whole molecule with N the total electrons [source:miller1979], with the tau parameters of Miller's table [source:miller1990]. Squaring a sum means it is not a group-additivity scheme. The pi-branched carbon type in polycyclics is not the carbon of benzene, and mixing them was the source of a +36% error recorded in the code.

#### What the result means
Measured here, ahc lands at +0.6% on benzene and +0.2% on CCl4, the two molecules an earlier reconstruction of the method missed by +27% and -50%; that is the check the table was held to. Fitted to about 240 molecules and isotropic, so a structure unlike them is a guess.

#### Sources
- [source:miller1979] -- the ahc formula
- [source:miller1990] -- the tau parameters


## atomic_polarizability

### What it does
Shows how much each atom contributes to the molecule's polarizability, in cubic angstroms, projected onto the 2D and 3D views. It answers "which atoms make this molecule polarisable".

### How it works
Shipped: the atomic additive scheme of Polarizability, atom by atom. The scheme works on the structure with hydrogens added, so every hydrogen carries its own value, and the contributions add up exactly to the molecular value because the molecular value is defined as their sum. The second fit's per-molecule constant is shared out equally over the atoms in this view. An optional step uses the dominant protonation state at a pH first. A molecule with an element the table does not cover is refused with the reason, and one that includes boron or selenium carries a warning that its value was never fitted.

### What the result means
The scheme's own limits apply: the element value does not depend on hybridisation or environment, so every carbon gets the same number apart from the shared constant. That means this shows composition and size effects, such as heavy halogens and sulfur contributing most per atom, but not that an aromatic carbon is more polarisable than a saturated one. It is not a map of where the electron cloud actually deforms, which needs a calculation, and the per-atom split is a bookkeeping choice, not a measurement. Miller's methods are not offered here.

### When to use it, when not
Use it to see which atoms or groups dominate the total, or to compare a series. Do not read the per-atom values as local physical polarisabilities or use them to explain a difference between two atoms of one element.

### Search for
atomic polarizability, per-atom polarisability, atom contribution

### Sources
- [source:bosque2002] -- the solvent polarizabilities the element values were fitted to
- [source:crc_handbook] -- the table used for the second fit


## crippen_logp_contrib

### What it does
Shows how much each atom adds to or subtracts from the Crippen logP, so you can see which parts of the molecule make it more oil-loving or more water-loving. Positive values raise logP; negative ones lower it.

### How it works
Shipped: the Wildman-Crippen atom-typing scheme [source:wildman1999] through RDKit. Each atom is assigned a type from its element and surroundings and gets that type's fixed contribution, and the molecule's logP is the sum over all atoms, **hydrogens included**, since the scheme gives every hydrogen its own increment. The structure you draw has implicit hydrogens, so those increments have no atom to sit on. The Hydrogens option decides where they go: Heavy atoms only (the default) shows the values on the atoms as drawn, with the hydrogens' share absent; Increment of Hs folds each heavy atom's hydrogens into it; Explicit hydrogens draws them and gives them their own values. The molecule's own logP is shown beside the atoms, taken from RDKit's molecular routine and not from a sum of the shown values.

### What the result means
**In the default mode the visible atoms do not add up to the molecule's logP.** Measured, recorded in the code: ethanol's heavy atoms sum to -0.3487 against its logP of -0.0014, benzene's to 0.9486 against 1.6866, and aspirin's to 0.1511 against 1.3101. The gap is the implicit hydrogens, and the calculator says so. The other two modes reproduce the molecular logP exactly (to 1e-9 on the molecules checked). The values are those of a fixed table by atom type, so they say how the model counts each atom, not what the atom does in solution, and they carry the model's own error, which the logP calculator records.

### When to use it, when not
Use it to see which groups drive a logP value, and to compare a series. Use Increment of Hs when you want each atom's value to include its hydrogens. Do not read a contribution as a measured property of the atom, or compare values across hydrogen modes.

### Search for
logP contribution, Crippen, per-atom lipophilicity, atom type

### Sources
- [source:wildman1999] -- the Wildman-Crippen atom contributions


## crippen_mr_contrib

### What it does
Shows how much each atom contributes to the Crippen molar refractivity, a measure of the molecule's volume and polarisability, in the same per-atom view as the logP contribution.

### How it works
Shipped: the molar-refractivity half of the same Wildman-Crippen scheme [source:wildman1999], read through RDKit. Each atom type has a fixed refractivity contribution and the molecule's value is the sum over all atoms, hydrogens included. The same hydrogen mode applies, with the same consequences as for the logP contribution: in the default mode the shown atoms do not add up to the molecule's value, because the hydrogens' increments have no atom to sit on. The molecule's own refractivity is shown beside the atoms.

### What the result means
A model's bookkeeping of size and polarisability by atom type, not a measured refractivity of the atom, and it carries the scheme's own error. Larger and more polarisable atoms (sulfur, the halogens beyond fluorine) contribute more. The hydrogen-mode behaviour is as measured for the logP contribution; the explicit and folded modes reproduce the molecular value, the heavy-atom mode does not. It is separate from the Polarizability calculator, which uses other tables, so the two will not agree numerically.

### When to use it, when not
Use it to see where a molecule's bulk and polarisability come from by atom type. Do not use it as a polarizability (use Polarizability for that) or compare it across hydrogen modes.

### Search for
molar refractivity, MR contribution, Crippen, per-atom refractivity

### Sources
- [source:wildman1999] -- the Wildman-Crippen atom contributions
