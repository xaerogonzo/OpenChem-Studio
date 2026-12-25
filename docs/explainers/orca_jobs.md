# Explainers: the ORCA jobs of the Quantum Chemistry panel

Hand-written, and merged into `docs/CALCULATOR_REFERENCE.md` by
`tools/build_calculator_reference.py`; the format is documented in
`tools/calculator_explainers.py` and guarded by
`tests/test_calculator_explainers.py`. Every claim is one of three kinds: **published** (a
registered source says it), **shipped** (what this application's code does, read from
`chem/orca_engine.py`, `chem/orca_led.py`, `chem/conceptual_dft.py`, `chem/tautomer_distribution.py` and
`services/quantum_chemistry_service.py`) or **measured** (a number the code's own comments record from a real
ORCA run, and which says so). Nothing on this page was run for it. All of these jobs need an ORCA program set up under
Settings > External tools, and are started from the Quantum Chemistry panel.

## orca.sp

### What it does
Calculates the electronic energy of the molecule at one fixed geometry with ORCA, the program you have installed. It does not move any atom. The result is one number, the self-consistent-field (SCF) energy in hartree, plus the orbital energies ORCA prints on the way, from which the panel also shows the HOMO and LUMO energies and the frontier-orbital descriptors built from them.

### How it works
Shipped: the application writes an ORCA input from the conformer the calculation is run on, with the method and basis set you chose (the presets are B3LYP def2-SVP, PBE0 def2-TZVP, M062X def2-TZVP, B3LYP 6-31G(d) and B3LYP with the pcSseg-1 or pcSseg-2 basis), your charge and spin multiplicity and, if you chose one, a CPCM solvent. It reads ORCA's `FINAL SINGLE POINT ENERGY` line. Nothing is optimized, so the energy belongs to exactly the coordinates supplied, whether or not they are a minimum.

### What the result means
The energy of one structure at one level of theory, in a vacuum unless a solvent was chosen. Only differences between energies computed at the same method, basis, charge, multiplicity and (where it matters) geometry mean anything: the absolute number is not comparable with one from another method. It carries no thermal or zero-point correction. A single point at a poor geometry is a precise answer about a poor structure.

### When to use it, when not
Use it to compare two structures at one level of theory, or to get the orbital energies of a geometry you trust. If the geometry has not been optimized at a comparable level (the conformers are first made with a force field), optimize first, since a force-field geometry puts error into the energy that no basis-set choice removes. It costs one ORCA SCF calculation. For an open-shell molecule, check the multiplicity: the default is derived from the number of unpaired electrons the drawing implies, and a wrong spin state gives a number with nothing to flag it.

### Search for
single point energy, SCF energy, ORCA energy

### Sources
- [source:orca] -- the ORCA program that runs the calculation


## orca.opt

### What it does
Moves the atoms of a conformer to the nearest energy minimum at the chosen quantum-chemical method, with ORCA. It returns a relaxed 3D geometry and its energy, and the relaxed geometry is stored as a new conformer of the molecule so that later calculations (NMR, frequencies, surfaces) can start from it.

### How it works
Shipped: the input is the ordinary method line plus ORCA's `Opt` keyword. ORCA prints the energy once per optimization cycle, so the application takes the LAST energy and the LAST Cartesian block as the final ones. (A first-match read returned the first cycle's energy, which is essentially the force-field starting geometry's; measured on RDX, HMX and PETN it was 44 to 109 kJ/mol away from the converged value.) A geometry whose atom count does not match the molecule is dropped rather than applied. While the job runs the panel reads ORCA's own convergence table (cycle, energy change and the convergence criteria) as it is printed, and **Stop and keep geometry** can end the job and keep the last complete geometry, labelled as not converged.

### What the result means
A geometry at which ORCA's gradient and step criteria were met, or, for a stopped job, the last geometry reached and nothing more. A minimum of the energy surface is not the global minimum: it is the one nearest the starting conformer, so a different starting conformer can give a different minimum and a different energy. Whether the geometry is a true minimum rather than a saddle point is not checked by this job; the frequency job does that.

### When to use it, when not
Use it before any property that depends on geometry (NMR shielding, the vertical ionization potential, a surface), and to refine the lowest conformers of a search. Do not read its energy as a conformer's population: choose the conformers first. It costs one optimization of many cycles, much more than a single point and growing steeply with size. If you also want to know that the result is a minimum, run Optimization + Frequency instead.

### Search for
geometry optimization, ORCA optimize, relax geometry

### Sources
- [source:orca] -- the ORCA program that runs the optimization


## orca.opt_freq

### What it does
Optimizes the geometry, then computes the vibrational frequencies at the result. It returns the relaxed geometry, its energy, the harmonic infrared spectrum (each mode with its wavenumber), and the thermochemistry at 298.15 K: enthalpy, the entropy term T*S and the Gibbs free energy, all in hartree.

### How it works
Shipped: the input is the ordinary method line plus ORCA's `Opt Freq` keywords. The geometry and the energy are read as for an optimization (the last cycle). The frequency list is read and joined to ORCA's intensity table by mode number rather than by position, because the intensity table leaves out imaginary modes, so the two lists differ in length exactly when something has gone wrong. The count of translations and rotations is taken from ORCA's own statement, so a linear molecule (3N-5 vibrations) is handled, and any scaling factor ORCA states is recorded so that it is never applied a second time.

### What the result means
The frequencies are harmonic, at the method's level of theory, and no scaling factor is applied here beyond whatever ORCA states it applied itself. If any frequency is imaginary, the geometry is a saddle point and not a minimum, the result carries a warning saying so, and **the thermochemistry from that same job is not valid for it**. The enthalpy, entropy term and free energy come from ORCA's rigid-rotor, harmonic-oscillator, ideal-gas treatment of one structure at 298.15 K; they are not a solution free energy, and low-frequency modes (floppy torsions) make the entropy the least reliable part.

### When to use it, when not
Use it when you need to know that a structure is a minimum, a harmonic spectrum, or a thermal correction for comparing energies of isomers. It is the most expensive of the plain jobs: an optimization followed by a frequency calculation, whose cost grows faster with size than the optimization's. For an electronic-energy difference between two structures that you already trust, two single points are much cheaper. A gas-phase free energy is not a quantity that should be compared with a measured one in solution.

### Search for
frequencies, thermochemistry, infrared spectrum, Gibbs free energy

### Sources
- [source:orca] -- the ORCA program that runs the optimization and the frequency analysis


## orca.nmr

### What it does
Calculates the NMR shielding of every atom of a conformer with ORCA, and turns the carbon and hydrogen shieldings into chemical shifts in ppm. It answers "where would each carbon and each hydrogen peak sit in the spectrum of this structure".

### How it works
Shipped: the input is the method line plus ORCA's `NMR` keyword, on the conformer's geometry. ORCA prints a raw isotropic shielding (sigma) for every atom, and the panel shows those first. A shielding is not a shift and runs the opposite way, so the application then references them: it runs the reference compound tetramethylsilane once per method, basis set and ORCA version (one small job, cached) and subtracts, or, where you have run the calibration, uses a fitted line `delta = slope * sigma + intercept` for each element instead. The fitted line wins where both exist, because subtraction is the fitted line with its slope forced to -1, and that forced slope is most of the remaining error (measured at B3LYP/def2-SVP: about 1.5 ppm for carbon scaled against about 11.3 ppm subtracted). The panel preselects B3LYP with the pcSseg-1 basis for this job, a basis built for shieldings. A result with no reference cached yet is shown as the raw shielding and labelled so.

### What the result means
Predicted shifts for one conformer of one structure, in the solvent you chose (a vacuum by default). They are not an average over the conformers a real sample populates, and they do not cover hydrogens on nitrogen, oxygen or sulfur well, which exchange with solvent and with each other. A published database of experimental 1H and 13C shifts used to benchmark density-functional shifts exists [source:kwon2023]; this calculation has not been run against it here, so the size of its error for your molecule is not stated.

### When to use it, when not
Use it to assign peaks of a molecule you cannot look up, or to compare the shifts of two candidate structures. Optimize first at a comparable level of theory: shielding is sensitive to geometry. It scales with size (measured on a 59-atom molecule at B3LYP/pcSseg-1: 743 s on one core, 97 s on eight, 111 s on sixteen, which is why the automatic core count stops at eight). The database prediction, which needs no ORCA, is the faster first look.

### Search for
NMR shifts, chemical shielding, ORCA NMR, calculated shifts

### Sources
- [source:kwon2023] -- a database of experimental 1H and 13C shifts for benchmarking calculated shifts, which this calculation has not been compared with
- [source:orca] -- the ORCA program that runs the calculation


## orca.nmr_coupling

### What it does
Does what the NMR job does, and also calculates the spin-spin coupling constants J, in hertz, between the carbon and hydrogen nuclei of the molecule. The couplings are what the correlation tables of an HSQC, HMBC or COSY spectrum are built from, and they are a real calculated value, not a lookup by number of bonds.

### How it works
Shipped: the input is the same `NMR` job with ORCA's `%eprnmr` block, requesting the shielding and all couplings for every carbon and every hydrogen (`Nuclei = all C` and `all H`, each with `shift, ssall`). The block must come after the coordinates, or ORCA stops at startup. ORCA prints a symmetric matrix of isotropic couplings, which the application reads as one value per atom pair. The shieldings are turned into shifts exactly as for the NMR job.

### What the result means
Isotropic coupling constants for one conformer, between nuclei of C and H only. The signs and sizes depend strongly on the method and basis set, and the kind of coupling matters: couplings through one bond are large and those through three bonds depend on the dihedral angle between them, which is a property of the conformer, so a flexible molecule's measured coupling is an average over conformers that this one structure does not give. No comparison of these couplings with measured ones has been made here.

### When to use it, when not
Use it where the correlation between two nuclei matters and you can afford it. It is much more expensive than the plain NMR job because it couples every nucleus pair (the panel's own description says so), and the cost grows quickly with the number of atoms. If only shifts are wanted, use the NMR job. A coupling that needs a particular conformer needs that conformer chosen deliberately.

### Search for
spin-spin coupling, J coupling, HSQC HMBC COSY, ORCA coupling constants

### Sources
- [source:orca] -- the ORCA program that runs the calculation


## orca.delta_scf

### What it does
Calculates how tightly a molecule holds its electrons and how readily it takes another, from real energy differences: the vertical ionization potential I, the vertical electron affinity A, and from them the electronegativity, chemical potential, hardness, softness and electrophilicity index. These are the numbers behind the idea that hard acids prefer hard bases and soft acids soft bases.

### How it works
Shipped: one compound ORCA input runs three single points, with no optimization, at the geometry as supplied: the neutral, the cation (one electron removed) and the anion (one added). Because all three share one geometry the energies give *vertical* quantities: `I = E(cation) - E(neutral)` and `A = E(neutral) - E(anion)`. The descriptors are the standard ones from I and A: chi = (I + A)/2, mu = -chi, eta = (I - A)/2, S = 1/eta and omega = mu^2/(2 eta) [source:parr_pearson1983]. The softness here is 1/eta; some papers use 1/(2 eta), so a number from elsewhere can differ by exactly a factor of two without either being wrong. A closed-shell neutral gives doublet ions; for an open-shell neutral the lower spin is taken as a guess and the result says so. If the hardness comes out zero or negative the result is refused, with the reason, rather than giving a softness of 1/eta or an electrophilicity that would be meaningless. If one of the three jobs does not produce an energy the result is refused too.

### What the result means
Vertical values, which are larger than the adiabatic ones one would get by relaxing the ions, and which is the quantity these descriptors are defined against. The electron affinity is the weak half: at a basis set without diffuse functions the anion of a molecule with a negative electron affinity is an unbound state, so A depends on the basis set and the hardness inherits that. These come from energy differences, which is why they are offered beside the cheaper orbital-energy (HOMO and LUMO) versions that every calculation also reports; the orbital-energy hardness was measured to invert ammonia and phosphine, and the energy-difference version does not.

### When to use it, when not
Use it to compare the hardness or electrophilicity of related molecules at one method, with diffuse functions in the basis if the anion matters. Optimize the neutral geometry first with the Optimization job, because this job will not do it for you. It costs three single points, so about three times a single point. For where on the molecule an added or removed electron goes, use the Fukui job, which is the atom-by-atom version.

### Search for
ionization potential, electron affinity, hardness softness, electrophilicity index

### Sources
- [source:parr_pearson1983] -- absolute hardness and electronegativity from the ionization potential and electron affinity
- [source:orca] -- the ORCA program that runs the three single points


## orca.led

### What it does
Splits the interaction between two molecules held together without a covalent bond (a Lewis acid and its base, a hydrogen-bonded pair) into physical parts: electrostatics, exchange, dispersion, charge transfer and the cost of distorting each partner. It answers "why do these two stick together", not only "how strongly".

### How it works
Shipped: ORCA's Local Energy Decomposition on DLPNO-CCSD(T), a local coupled-cluster method [source:riplinger2013dlpno] [source:riplinger2013triples], written on one fixed keyword line (cc-pVDZ with its auxiliary bases and TightPNO); the method and basis you chose in the panel do not apply, since the decomposition is defined on that method. The structure must be exactly two separate species, which become the two fragments, and it refuses otherwise. One compound input runs three jobs: the complex, then each isolated fragment, all at the geometry they have in the complex and with no relaxation. Three jobs, not one, because ORCA's single-job "total interaction" is not a binding energy (for BH3 with CO it printed -428 kcal/mol against a real bond enthalpy near -25) and its summary lines decompose the complex's whole correlation energy, not the interaction. The terms are rebuilt from the pieces ORCA prints and then checked against the supermolecular energy: the residual is stored with the result (0.05 kcal/mol on BH3-CO), and if the terms differ from the interaction energy by more than 0.5 kcal/mol the result says the decomposition is unreliable. An interaction energy no chemical interaction can reach (the strongest single bonds are near -200 kcal/mol) is flagged as a wrong geometry, usually two overlapping fragments. Nothing combines the terms into a single score.

### What the result means
The interaction energy and six terms, in kcal/mol: electronic preparation (always unfavourable), electrostatics, exchange, correlation preparation, dispersion and a combined charge-transfer and non-dispersive correlation term, which cannot be separated here. It is a vertical interaction energy at the geometry given, not a bond dissociation energy. No counterpoise correction is made, so basis-set superposition error inflates it: BH3-CO at cc-pVDZ gave -36.6 kcal/mol against an experimental bond enthalpy near -25. As ORCA's own manual says, only the total energy is observable, and its decomposition is to some extent arbitrary. A warning is attached if ORCA reported that the orbital localization did not converge.

### When to use it, when not
Use it for a small pair where the *kind* of attraction is the question. It is expensive and steeply so: measured, 15 seconds for BH3-CO but about 10 minutes and 1.9 GB of scratch disk for benzene with water, and it is not usable on anything drug-sized; the panel asks before it starts and states the cost. For the strength of an interaction alone, a plain single point on the complex and on each partner at a cheaper method is the lighter route.

### Search for
energy decomposition, interaction energy, local energy decomposition, dispersion charge transfer

### Sources
- [source:riplinger2013dlpno] -- the DLPNO-CCSD local coupled-cluster method the decomposition is defined on
- [source:riplinger2013triples] -- the DLPNO treatment of the triple excitations, the (T) in DLPNO-CCSD(T)
- [source:orca] -- the ORCA program that runs the decomposition


## orca.tautomer_distribution

### What it does
Finds the tautomers of a molecule, optimizes each one with ORCA and compares their energies, so you can see which form is lowest and by how much. Tautomers are isomers that differ in where a hydrogen sits and which bonds are double, and interconvert; this calculation is the way to ask which is the more stable form of the molecule you drew.

### How it works
Shipped: RDKit enumerates the candidate tautomers (the cap is 200) and each is built in 3D afresh from the 2D structure, so no existing conformer is needed. Each stereoisomer of a candidate gets a sampled conformer search (a force-field-ranked set of distinct conformers, of which the lowest are optimized by real ORCA geometry optimizations), a mirror-image pair is calculated once and at most eight stereo jobs are queued per tautomer. A tautomer is represented by its lowest successful result. When the number of ORCA jobs would be more than eight, the person is shown the count and asked before anything is queued. The energies are Boltzmann-weighted (`chem/boltzmann.py`) at 298.15 K, from electronic energy alone.

### What the result means
Real relative energies of the lowest calculated minimum of each tautomer: gas phase, with no vibrational, thermal, entropic or solvent correction, from a sampled and not exhaustive conformer search. **It is not validated.** The population percentage is shown only for a result whose model passed both of its validation gates, and none has: every result currently carries the label "unvalidated", so the percentages are not shown, only the relative energies. If any candidate fails to converge, no percentages are shown for any of them, as a distribution over an incomplete set would be wrong. A solvent can reverse the order of tautomers that is found in a vacuum, so the answer is for the gas phase and not a measured ratio.

### When to use it, when not
Use it to rank tautomers by gas-phase electronic energy, and to feed the tautomer NMR calculation, which takes a finished distribution. Do not read a relative energy as the equilibrium ratio you would measure in a solvent. It is the most expensive job here: one optimization per tautomer, stereoisomer and chosen conformer, which can mean many ORCA jobs, and it is shown only when you ask for the experimental calculators. For a quick look without ORCA, the tautomer enumeration of the structure tools lists the candidates, with RDKit's own score, which is not an energy.

### Search for
tautomers, tautomer population, relative energy of tautomers, keto enol

### Sources
- [source:orca] -- the ORCA program that runs each optimization
