<!-- GENERATED FROM docs/sources.toml -- do not edit -->
<!-- SOURCE SHA256: 05b52e943a6c0a2776d48c511bf9ecea523c3cb43afc03c82c2c20d76e18d639 -->

# Sources

Every primary source, dataset, legal text, standard and bundled library this
project rests on, with what uses it and how far it has been checked.

## What this registry is, and the three things it cannot do

It is a **provenance registry**, not a bibliography page. Each entry declares
its kind, whether it is shipped, how far it is verified, and what points at
it, so that `tests/test_sources_are_current.py` can ask real questions.

1. **It does not verify scientific claims.** The guards cannot catch a
   citation pointing at the wrong paper, a wrong table or page number, a
   changed URL, a superseded source, or a source that no longer supports the
   claim resting on it.
2. **It does not prove licence compatibility.** The licence guard proves a
   file is classified, a licence file exists, and the relationship is
   declared. It says nothing about whether that text is correct, current, or
   actually covers that artifact.
3. **Its initial completeness is not mechanically proven.** The guards
   establish consistency *after* the registry was populated. That every
   source was found rests on the reconstruction sweep that built it, not on
   anything a test can re-run.

## How to read the columns

**Verification** is three-valued on purpose. A citation can be right while
the number derived from it is wrong -- this project has shipped a fixture
labelled "verbatim from a real run" whose energies were typed from memory.

| value | means |
| --- | --- |
| `unverified` | nobody has checked this entry against the source itself |
| `citation` | the reference is right |
| `citation + claim` | the **number this project uses** was checked against the source |

**Used by** is descriptive, not the dependency oracle: a stale entry there is
tolerated by design. The operational fields -- `resource_path`,
`package_manifest`, `license_files`, `third_party_globs` -- are the
authoritative ones, and every one of them is checked.

**Local** names a file in the maintainer's own paper archive. It is recorded
so a later session can verify a citation without hunting, and it is **never
checked by any guard**, because that folder is not in the repository.

## Citing a source from prose

Write `[source:key]`, never a bare backtick -- these documents contain
thousands of backticked identifiers, so a guard reading every one as a source
key would need an enormous allowlist, or would teach the prose to look like
the test. The syntax is validated before it is resolved, so a malformed
reference fails rather than being silently skipped.

## Adding to it, or raising an entry's verification

Everything is edited in `docs/sources.toml`. **Never edit this file** -- it is
generated and will be overwritten.

| what you established | field to set |
| --- | --- |
| the reference is right | `verification = "citation"` + `verified_date` |
| the **number this project uses** is right | `verification = "citation_and_claim"` + `verified_date` |
| a DOI | `identifier_type = "doi"`, `identifier` |
| a title you actually read | fold it into `citation` |
| a licence read from the artifact | `license` |
| a resolved version | `version` + `package_manifest` |
| you now hold a copy | `local` (declared only, never checked) |

Then regenerate and check:

```
uv run --no-sync python tools/build_sources_doc.py
uv run --no-sync python -m pytest -q tests/test_sources_are_current.py tests/test_docs_are_current.py
```

A `verified_date` on an `unverified` row fails the schema guard, and so does
the reverse -- the pair is enforced, so a check cannot be half-recorded. And
if a shipped data file is GENERATED, put its `_source_key` in the generator:
hand-added metadata in `lewis_parameters.json` was silently dropped by the
next run of `tools/build_lewis_parameters.py`.

## Index

Title and DOI first; the `key` is what prose and code cite (`[source:key]`) and links to the entry.

| title | DOI / identifier | key | kind | status | verification |
| --- | --- | --- | --- | --- | --- |
| The predicted (non-measured) solvent coefficients of Bradley, Abraham, Acree & Lang 2015 -- 202 solvents, of… | [10.1186/s13065-015-0085-4](https://doi.org/10.1186/s13065-015-0085-4) | [`abraham_predicted_solvents`](#abraham_predicted_solvents) | reference_table | **not shipped** | citation + claim |
| Structure, Pseudorotation, and Vibrational Mode Coupling in IF7: An Electron Diffraction Study | [10.1063/1.1673876](https://doi.org/10.1063/1.1673876) | [`adams1970`](#adams1970) | literature | shipped | citation + claim |
| Structure and vibrational assignments for PCl5. An electron diffraction study | [10.1016/0022-2860(71)80038-8](https://doi.org/10.1016/0022-2860(71)80038-8) | [`adams1971`](#adams1971) | literature | shipped | citation + claim |
| Eclipse Temurin JRE, fetched from the Adoptium API on demand. | <https://api.adoptium.net/> | [`adoptium_temurin`](#adoptium_temurin) | software | shipped | citation |
| Speed vs accuracy: Effect on ligand pose accuracy of varying box size and exhaustiveness in AutoDock Vina | [10.1002/minf.202200188](https://doi.org/10.1002/minf.202200188) | [`agarwal2022`](#agarwal2022) | literature | shipped | citation + claim |
| Ranking metrics conceal pose errors in blind docking with AutoDock Vina, a cross-target benchmark | [10.1016/j.rineng.2026.112651](https://doi.org/10.1016/j.rineng.2026.112651) | [`agboola2026`](#agboola2026) | literature | shipped | citation + claim |
| The Chemistry of Explosives | 978-1-84973-330-4 | [`akhavan2011`](#akhavan2011) | literature | shipped | citation + claim |
| Secondary bonding. Part 5. The crystal and molecular structures of phenyliodine(III) diacetate and bis(dichloroacetate) | [10.1039/DT9790000854](https://doi.org/10.1039/DT9790000854) | [`alcock1979`](#alcock1979) | literature | shipped | citation + claim |
| CFM-ID: a web server for annotation, spectrum prediction and metabolite identification from tandem mass spectra | [10.1093/nar/gku436](https://doi.org/10.1093/nar/gku436) | [`allen2014`](#allen2014) | literature | reference only | citation |
| Computational prediction of electron ionization mass spectra to assist in GC-MS compound identification | [10.1021/acs.analchem.6b01622](https://doi.org/10.1021/acs.analchem.6b01622) | [`allen2016`](#allen2016) | literature | reference only | citation |
| Electronegativity values from thermochemical data |  | [`allred1961`](#allred1961) | reference_table | shipped | citation |
| The Molecular Structure of Disiloxane, (SiH3)2O | [10.3891/acta.chem.scand.17-2455](https://doi.org/10.3891/acta.chem.scand.17-2455) | [`almenningen1963`](#almenningen1963) | literature | **not shipped** | citation + claim |
| A cartography of the van der Waals territories | [10.1039/C3DT50599E](https://doi.org/10.1039/C3DT50599E) | [`alvarez2013`](#alvarez2013) | literature | reference only | citation |
| Molecular Isotopic Distribution Analysis (MIDAs) with Adjustable Mass Accuracy | [10.1007/s13361-013-0733-7](https://doi.org/10.1007/s13361-013-0733-7) | [`alves2014`](#alves2014) | literature | reference only | citation |
| Engineering Design Handbook: Military Pyrotechnics Series, Part Three: Properties of Materials Used in Pyrotechnic Compositions |  | [`amcp706187`](#amcp706187) | standard | shipped | citation |
| Binding Energies in Atomic Negative Ions: III | [10.1063/1.556047](https://doi.org/10.1063/1.556047) | [`andersen1999`](#andersen1999) | literature | shipped | citation + claim |
| Correlated molecular orbital theory predictions of hydrogen-containing halomethane thermochemistry: Heats of formation, C-H bond dissociation energies, and pKa values | [10.1021/acs.jpca.5c08066](https://doi.org/10.1021/acs.jpca.5c08066) | [`andress2026`](#andress2026) | literature | reference only | citation + claim |
| AqSolDB, a curated reference set of aqueous solubility and 2D descriptors for a diverse set of compounds | [10.1038/s41597-019-0151-1](https://doi.org/10.1038/s41597-019-0151-1) | [`aqsoldb`](#aqsoldb) | dataset | shipped | citation |
| Strategy-first synthesis planning for complex natural products | [10.48550/arXiv.2608.07454](https://doi.org/10.48550/arXiv.2608.07454) | [`armstrong2026synthex`](#armstrong2026synthex) | literature | reference only | citation + claim |
| Active Thermochemical Tables (ATcT), Thermochemical Network version 1.228: enthalpies of formation of 3,455… | <https://atct.anl.gov/Thermochemical%20Data/version%201.228/index.php> | [`atct1228`](#atct1228) | dataset | reference only | citation |
| AutoDock Vina 1.2.0: New Docking Methods, Expanded Force Field, and Python Bindings | <https://github.com/ccsb-scripps/AutoDock-Vina> | [`autodock_vina`](#autodock_vina) | software | shipped | citation + claim |
| Solubility of sparingly-soluble ionizable drugs | [10.1016/j.addr.2007.05.008](https://doi.org/10.1016/j.addr.2007.05.008) | [`avdeef2007`](#avdeef2007) | literature | shipped | citation + claim |
| Prediction of aqueous intrinsic solubility of druglike molecules using Random Forest regression trained with Wiki-pS0 database | [10.5599/admet.766](https://doi.org/10.5599/admet.766) | [`avdeef2020`](#avdeef2020) | literature | shipped | citation + claim |
| Computing Fukui functions without differentiating with respect to electron number. I. Fundamentals | [10.1063/1.2736697](https://doi.org/10.1063/1.2736697) | [`ayers2007`](#ayers2007) | literature | reference only | citation |
| New Substructure Filters for Removal of Pan Assay Interference Compounds (PAINS) from Screening Libraries and for Their Exclusion in Bioassays | [10.1021/jm901137j](https://doi.org/10.1021/jm901137j) | [`baell2010`](#baell2010) | literature | shipped | citation |
| Pentafluorphenylioddifluorid: alternative Darstellungsmethoden, Molekuelstruktur und Eigenschaften | [10.1002/(sici)1521-3749(200006)626:6<1406::aid-zaac1406>3.0.co;2-9](https://doi.org/10.1002/(sici)1521-3749(200006)626:6<1406::aid-zaac1406>3.0.co;2-9) | [`bailly2000`](#bailly2000) | literature | shipped | citation + claim |
| Addition of Carbon-Fluorine Bonds to a Mg(I)-Mg(I) Bond: An Equivalent of Grignard Formation in Solution | [10.1021/jacs.6b08104](https://doi.org/10.1021/jacs.6b08104) | [`bakewell2016`](#bakewell2016) | literature | reference only | citation |
| Semiempirical Treatment of Electrostatic Potentials and Partial Charges in Combined Quantum Mechanical and Molecular Mechanical Approaches | [10.1002/(SICI)1096-987X(19960115)17:1<87::AID-JCC8>3.0.CO;2-X](https://doi.org/10.1002/(SICI)1096-987X(19960115)17:1<87::AID-JCC8>3.0.CO;2-X) | [`bakowies1996`](#bakowies1996) | literature | **not shipped** | citation + claim |
| Tautomeric equilibrium and hydrogen shifts in tetrazole and triazoles: Focal-point analysis and ab initio limit | [10.1063/1.3249968](https://doi.org/10.1063/1.3249968) | [`balabin2009`](#balabin2009) | literature | reference only | citation + claim |
| A machine learning approach to predicting protein-ligand binding affinity with applications to molecular docking | [10.1093/bioinformatics/btq112](https://doi.org/10.1093/bioinformatics/btq112) | [`ballester2010`](#ballester2010) | literature | **not shipped** | citation |
| C. Bannwarth, E. Caldeweyher, S. Ehlert, A. Hansen, P. Pracht, J. Seibert, S. Spicher & S. Grimme, WIREs… | [10.1002/wcms.1493](https://doi.org/10.1002/wcms.1493) | [`bannwarth2021xtb`](#bannwarth2021xtb) | literature | shipped | citation |
| DFT Meets Wave-Function Composite Methods for Characterizing Cytosine Tautomers in the Gas Phase | [10.1021/acs.jctc.3c00465](https://doi.org/10.1021/acs.jctc.3c00465) | [`barone2023`](#barone2023) | literature | reference only | citation |
| Structure and bonding in CH3PF4 and (CH3)2PF3. An electron diffraction study | [10.1021/ic50034a024](https://doi.org/10.1021/ic50034a024) | [`bartell1965`](#bartell1965) | literature | shipped | citation + claim |
| Molecular structure of XeF6. II. Internal motion and mean geometry deduced by electron diffraction | [10.1063/1.1669471](https://doi.org/10.1063/1.1669471) | [`bartell1968`](#bartell1968) | literature | shipped | citation + claim |
| Electron diffraction analysis of charge redistribution model and structure of SeF6 | [10.1016/0022-2860(84)85178-9](https://doi.org/10.1016/0022-2860(84)85178-9) | [`bartell1984`](#bartell1984) | literature | shipped | citation + claim |
| Van der Waals Radii of Elements | [10.1023/a:1011625728803](https://doi.org/10.1023/a:1011625728803) | [`batsanov2001`](#batsanov2001) | literature | reference only | citation |
| High-resolution rotation-vibration spectroscopy of difluorophosphorane: a combined theoretical and experimental study | [10.1063/1.458700](https://doi.org/10.1063/1.458700) | [`beckers1990`](#beckers1990) | literature | shipped | citation + claim |
| Tautomeric Properties and Gas-Phase Structure of Acetylacetone | [10.1021/jo402814c](https://doi.org/10.1021/jo402814c) | [`belova2014`](#belova2014) | literature | shipped | citation + claim |
| An open source chemical structure curation pipeline using RDKit | [10.1186/s13321-020-00456-1](https://doi.org/10.1186/s13321-020-00456-1) | [`bento2020`](#bento2020) | literature | shipped | citation + claim |
| The First General Index of Molecular Complexity | [10.1021/ja00402a071](https://doi.org/10.1021/ja00402a071) | [`bertz1981`](#bertz1981) | literature | shipped | citation |
| Exploring the structural and electronic characteristics of phenethylamine derivatives: a density functional theory approach | [10.1186/s44147-024-00461-3](https://doi.org/10.1186/s44147-024-00461-3) | [`bhaskarapillai2024`](#bhaskarapillai2024) | literature | reference only | citation |
| Quantifying the chemical beauty of drugs | [10.1038/nchem.1243](https://doi.org/10.1038/nchem.1243) | [`bickerton2012`](#bickerton2012) | literature | shipped | citation |
| Exact ligand cone angles | [10.1002/jcc.23217](https://doi.org/10.1002/jcc.23217) | [`bilbrey2013`](#bilbrey2013) | literature | shipped | citation |
| A new aromaticity index and its application to five-membered ring heterocycles | [10.1016/S0040-4020(01)96543-3](https://doi.org/10.1016/S0040-4020(01)96543-3) | [`bird1985`](#bird1985) | literature | shipped | citation |
| Bond Dissociation Energies of Organic Molecules | [10.1021/ar020230d](https://doi.org/10.1021/ar020230d) | [`blanksby2003`](#blanksby2003) | literature | shipped | citation + claim |
| Microwave Spectrum, Nuclear Quadrupole Coupling Constants, Dipole Moment, and Structure of Chlorine Pentafluoride, ClF5 | [10.1515/zna-1976-1227](https://doi.org/10.1515/zna-1976-1227) | [`bodenseh1976`](#bodenseh1976) | literature | shipped | citation + claim |
| Absolute vacuum ultraviolet absorption spectra of some gaseous azabenzenes | [10.1016/0022-2852(84)90051-1](https://doi.org/10.1016/0022-2852(84)90051-1) | [`bolovinos1984`](#bolovinos1984) | literature | shipped | citation + claim |
| van der Waals Volumes and Radii | [10.1021/j100785a001](https://doi.org/10.1021/j100785a001) | [`bondi1964`](#bondi1964) | literature | shipped | citation + claim |
| S-H bond dissociation enthalpies in thiophenols: A time-resolved photoacoustic calorimetry and quantum chemistry study | [10.1021/jp025677i](https://doi.org/10.1021/jp025677i) | [`borgesdossantos2002`](#borgesdossantos2002) | literature | reference only | citation + claim |
| Polarizabilities of Solvents from the Chemical Composition, R. Bosque and J. Sales, J. Chem. Inf. Comput.… | [10.1021/ci025528x](https://doi.org/10.1021/ci025528x) | [`bosque2002`](#bosque2002) | literature | shipped | citation + claim |
| The Microwave Spectrum, Dipole Moment, and Structure Analysis of Selenium Tetrafluoride | [10.1016/0022-2852(68)90178-1](https://doi.org/10.1016/0022-2852(68)90178-1) | [`bowater1968`](#bowater1968) | literature | shipped | citation + claim |
| Compounds with known Abraham descriptors | [10.6084/m9.figshare.1176994](https://doi.org/10.6084/m9.figshare.1176994) | [`bradley2014`](#bradley2014) | dataset | shipped | citation + claim |
| Predicting Abraham model solvent coefficients | [10.1186/s13065-015-0085-4](https://doi.org/10.1186/s13065-015-0085-4) | [`bradley2015`](#bradley2015) | literature | shipped | citation + claim |
| Leucopterin, the white pigment in butterfly wings: structural analysis by PDF fit, FIDEL fit, Rietveld refinement, solid-state NMR and DFT-D | [10.1107/S2052252523004281](https://doi.org/10.1107/S2052252523004281) | [`bravetti2023`](#bravetti2023) | literature | shipped | citation |
| How Well Can We Predict Mass Spectra from Structures? Benchmarking Competitive Fragmentation Modeling for Metabolite Identification on Untrained Tandem Mass Spectra | [10.1021/acs.jcim.2c00936](https://doi.org/10.1021/acs.jcim.2c00936) | [`bremer2022`](#bremer2022) | literature | reference only | citation |
| Lessons Learnt from Assembling Screening Libraries for Drug Discovery for Neglected Diseases | [10.1002/cmdc.200700139](https://doi.org/10.1002/cmdc.200700139) | [`brenk2008`](#brenk2008) | literature | shipped | citation |
| XeOF2, F2OXeN=CCH3, and XeOF2.nHF: Rare Examples of Xe(IV) Oxide Fluorides | [10.1021/ja0673480](https://doi.org/10.1021/ja0673480) | [`brock2007`](#brock2007) | literature | reference only | citation |
| The determination of the structures of the hexafluorides of sulfur, selenium and tellurium by the electron diffraction method | [10.1073/pnas.19.1.68](https://doi.org/10.1073/pnas.19.1.68) | [`brockway1933`](#brockway1933) | literature | reference only | citation |
| Prototropic tautomerism and basic molecular principles of hypoxanthine mutagenicity: an exhaustive quantum-chemical analysis | [10.1080/07391102.2012.715041](https://doi.org/10.1080/07391102.2012.715041) | [`brovarets2013`](#brovarets2013) | literature | reference only | citation |
| Intensity of diffracted intensities |  | [`brown2006`](#brown2006) | literature | **not shipped** | citation |
| The Electronegativity Equalization Method I: Parametrization and Validation for Atomic Charge Calculations | [10.1021/jp0205463](https://doi.org/10.1021/jp0205463) | [`bultinck2002a`](#bultinck2002a) | literature | shipped | citation + claim |
| The Electronegativity Equalization Method II: Applicability of Different Atomic Charge Schemes | [10.1021/jp020547v](https://doi.org/10.1021/jp020547v) | [`bultinck2002b`](#bultinck2002b) | literature | reference only | citation + claim |
| Critical thoughts on computing atom condensed Fukui functions | [10.1063/1.2749518](https://doi.org/10.1063/1.2749518) | [`bultinck2007`](#bultinck2007) | literature | shipped | citation + claim |
| Xenon hexafluoride: structure of a cubic phase at -80 C | [10.1126/science.168.3928.248](https://doi.org/10.1126/science.168.3928.248) | [`burbank1970`](#burbank1970) | literature | reference only | citation |
| Xenon hexafluoride: structural crystallography of tetrameric phases | [10.1126/science.171.3970.485](https://doi.org/10.1126/science.171.3970.485) | [`burbank1971`](#burbank1971) | literature | reference only | citation |
| Structure of the cubic phase of xenon hexafluoride at 193 K | [10.1021/ja00808a007](https://doi.org/10.1021/ja00808a007) | [`burbank1974`](#burbank1974) | literature | reference only | citation |
| Topological Steric Effect Index and Its Application | [10.1021/ci034266b](https://doi.org/10.1021/ci034266b) | [`cao2004`](#cao2004) | literature | shipped | citation + claim |
| D. M. P. Carey, P. S. Chaloner, P. B. Hitchcock, D. Neugebauer & K. R. Seddon, low-temperature crystal… |  | [`carey1996`](#carey1996) | literature | reference only | citation |
| Importance of aromaticity on the relative stabilities of indazole annular tautomers: an ab initio study | [10.1039/P29960000057](https://doi.org/10.1039/P29960000057) | [`catalan1996`](#catalan1996) | literature | reference only | citation + claim |
| Electrical response in chemical potential equalization schemes | [10.1063/1.480198](https://doi.org/10.1063/1.480198) | [`chelli1999`](#chelli1999) | literature | reference only | citation |
| ChEMBL 37 schema documentation, table COMPOUND_PROPERTIES (EMBL-EBI). | <https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/schema_documentation.txt> | [`chembl_schema`](#chembl_schema) | dataset | shipped | citation + claim |
| ChEMBL Structure Pipeline, vendored in part under `src/openchem/vendor/chembl_structure_pipeline/` -- the… | <https://github.com/chembl/ChEMBL_Structure_Pipeline> | [`chembl_structure_pipeline`](#chembl_structure_pipeline) | software | shipped | citation |
| QTPIE: Charge transfer with polarization current equalization. A fluctuating charge model with correct asymptotics | [10.1016/j.cplett.2007.02.065](https://doi.org/10.1016/j.cplett.2007.02.065) | [`chen2007`](#chen2007) | literature | reference only | citation + claim |
| Erratum to QTPIE: Charge transfer with polarization current equalization. A fluctuating charge model with correct asymptotics | [10.1016/j.cplett.2008.08.060](https://doi.org/10.1016/j.cplett.2008.08.060) | [`chen2008erratum`](#chen2008erratum) | literature | reference only | citation + claim |
| A unified theoretical framework for fluctuating-charge models in atom-space and in bond-space | [10.1063/1.3021400](https://doi.org/10.1063/1.3021400) | [`chen2008framework`](#chen2008framework) | literature | reference only | citation |
| Revisiting van der Waals radii: from comprehensive structural analysis to knowledge-based classification of interatomic contacts | [10.1002/cphc.201901083](https://doi.org/10.1002/cphc.201901083) | [`chernyshov2020`](#chernyshov2020) | literature | reference only | citation |
| Experimental and quantum-chemical studies on photoionization and dissociative photoionization of CH2Br2 | [10.1063/1.1641010](https://doi.org/10.1063/1.1641010) | [`chiang2004`](#chiang2004) | literature | reference only | citation + claim |
| Tetrafluorobromate(III) anion, BrF4- | [10.1021/ic50090a015](https://doi.org/10.1021/ic50090a015) | [`christe1970`](#christe1970) | literature | reference only | citation |
| The tetrafluoroiodate(III) anion, IF4- | [10.1021/ic50119a016](https://doi.org/10.1021/ic50119a016) | [`christe1973`](#christe1973) | literature | reference only | citation |
| The Pentafluoroxenate(IV) Anion, XeF5-: The First Example of a Pentagonal Planar AX5 Species | [10.1021/ja00009a021](https://doi.org/10.1021/ja00009a021) | [`christe1991`](#christe1991) | literature | shipped | citation + claim |
| Heptacoordination: pentagonal bipyramidal XeF7+ and TeF7- ions | [10.1021/ja00074a011](https://doi.org/10.1021/ja00074a011) | [`christe1993`](#christe1993) | literature | reference only | citation |
| Pentagonal planar AX5 species: synthesis and characterization of the iodine(III) pentafluoride dianion, IF52- | [10.1021/ja980057+](https://doi.org/10.1021/ja980057+) | [`christe1998`](#christe1998) | literature | shipped | citation + claim |
| Crystal Structure of ClF4+SbF6-, Normal Coordinate Analyses of ClF4+, BrF4+, IF4+, SF4, SeF4, and TeF4, and Simple Method for Calculating the Effects of Fluorine Bridging... | [10.1021/ja003347a](https://doi.org/10.1021/ja003347a) | [`christe2001`](#christe2001) | literature | shipped | citation + claim |
| A New Population Analysis Based on Atomic Polar Tensors | [10.1021/ja00204a001](https://doi.org/10.1021/ja00204a001) | [`cioslowski1989`](#cioslowski1989) | literature | reference only | citation |
| General and Unique Partitioning of Molecular Electronic Properties into Atomic Contributions | [10.1103/PhysRevLett.62.1469](https://doi.org/10.1103/PhysRevLett.62.1469) | [`cioslowski1989prl`](#cioslowski1989prl) | literature | reference only | citation + claim |
| The isotope distribution: A rose with thorns | [10.1002/mas.21820](https://doi.org/10.1002/mas.21820) | [`claesen2023`](#claesen2023) | literature | reference only | citation |
| Percent buried volume for phosphine and N-heterocyclic carbene ligands: steric properties in organometallic chemistry | [10.1039/b922984a](https://doi.org/10.1039/b922984a) | [`clavier2010`](#clavier2010) | literature | shipped | citation |
| Molecular Structures of Arsenic Trifluoride and Arsenic Pentafluoride as Determined by Electron Diffraction | [10.1021/ic50086a022](https://doi.org/10.1021/ic50086a022) | [`clippard1970`](#clippard1970) | literature | shipped | citation + claim |
| Crystallography Open Database (COD). | <https://www.crystallography.net/cod/> | [`cod`](#cod) | dataset | shipped | citation |
| Chemistry of Pyrotechnics: Basic Principles and Theory | [10.1201/9780429262135](https://doi.org/10.1201/9780429262135) | [`conkling2019`](#conkling2019) | literature | shipped | citation + claim |
| The structure factor |  | [`coppens2006`](#coppens2006) | literature | **not shipped** | citation |
| Covalent radii revisited, B. Cordero, V. Gomez, A. E. Platero-Prats, M. Reves, J. Echeverria, E. Cremades, F.… | [10.1039/b801115j](https://doi.org/10.1039/b801115j) | [`cordero2008`](#cordero2008) | literature | shipped | citation + claim |
| The molecular energy levels of the azoles: a study by photoelectron spectroscopy and ab initio molecular orbital calculations | [10.1016/0040-4020(73)80161-9](https://doi.org/10.1016/0040-4020(73)80161-9) | [`cradock1973`](#cradock1973) | literature | shipped | citation + claim |
| CRC Handbook of Chemistry and Physics, 97th edition. | CRC Handbook of Chemistry and Physics, 97th edition | [`crc_handbook`](#crc_handbook) | reference_table | shipped | citation + claim |
| Assessment of Gaussian-3 and density-functional theories on the G3/05 test set of experimental energies | [10.1063/1.2039080](https://doi.org/10.1063/1.2039080) | [`curtiss2005`](#curtiss2005) | literature | reference only | citation + claim |
| Convention on the Prohibition of the Development, Production, Stockpiling and Use of Chemical Weapons and on… | CWC Annex on Chemicals (entered into force 1997-04-29) | [`cwc_annex_on_chemicals`](#cwc_annex_on_chemicals) | legal | shipped | citation + claim |
| US Drug Enforcement Administration, List I and List II chemicals (21 CFR 1310.02). | 21 CFR 1310.02 | [`dea_listed_chemicals`](#dea_listed_chemicals) | legal | shipped | citation |
| ESOL: Estimating Aqueous Solubility Directly from Molecular Structure | [10.1021/ci034243x](https://doi.org/10.1021/ci034243x) | [`delaney2004`](#delaney2004) | literature | shipped | citation + claim |
| Valence one-electron and shake-up ionization bands of polycyclic aromatic hydrocarbons. I. Benzene, naphthalene, anthracene, naphthacene, and pentacene | [10.1063/1.1386414](https://doi.org/10.1063/1.1386414) | [`deleuze2001`](#deleuze2001) | literature | reference only | citation |
| Valence one-electron and shake-up ionization bands of polycyclic aromatic hydrocarbons. II. Azulene, phenanthrene, pyrene, chrysene, triphenylene, and perylene | [10.1063/1.1462615](https://doi.org/10.1063/1.1462615) | [`deleuze2002`](#deleuze2002) | literature | reference only | citation |
| Atomic Charges, Dipole Moments, and Fukui Functions Using the Hirshfeld Partitioning of the Electron Density | [10.1002/jcc.10067](https://doi.org/10.1002/jcc.10067) | [`deproft2002`](#deproft2002) | literature | shipped | citation + claim |
| Synthesis, In Silico Analysis, Antibacterial, Radical Scavenging and Antidiabetic Activities of Certain Bis-Azetidinones and Bis-Thiazolidinones | [10.1007/s11094-024-03119-9](https://doi.org/10.1007/s11094-024-03119-9) | [`deshpande2024`](#deshpande2024) | literature | reference only | unverified |
| Near-Ultraviolet Photodissociation of Thiophenol | [10.1021/jp802019v](https://doi.org/10.1021/jp802019v) | [`devine2008`](#devine2008) | literature | reference only | citation + claim |
| Photoelectron Spectra of Molecules. II. The Ionization Potentials of Azabenzenes and Azanaphthalenes | [10.1063/1.1671718](https://doi.org/10.1063/1.1671718) | [`dewar1969`](#dewar1969) | literature | reference only | citation |
| Dimorphite-DL: An open-source program for enumerating the ionization states of drug-like small molecules | <https://github.com/durrantlab/dimorphite_dl> | [`dimorphite_dl`](#dimorphite_dl) | software | shipped | citation |
| BRAIN 2.0: Time and Memory Complexity Improvements in the Algorithm for Calculating the Isotope Distribution | [10.1007/s13361-013-0796-5](https://doi.org/10.1007/s13361-013-0796-5) | [`dittwald2014`](#dittwald2014) | literature | reference only | citation |
| Stereochemistry of fluorophosphoranes-II. The vibrational spectra and molecular structures of dimethyltrifluorophosphorane and trimethyldifluorophosphorane | [10.1016/0584-8539(67)80323-4](https://doi.org/10.1016/0584-8539(67)80323-4) | [`downs1967`](#downs1967) | literature | reference only | citation |
| Structure of difluorotriphenylphosphorane | [10.1107/S0108270191014889](https://doi.org/10.1107/S0108270191014889) | [`doxsee1992`](#doxsee1992) | literature | shipped | citation + claim |
| A Double-Scale Equation for Correlating Enthalpies of Lewis Acid-Base Interactions | [10.1021/ja01094a008](https://doi.org/10.1021/ja01094a008) | [`drago1965`](#drago1965) | literature | shipped | citation + claim |
| A method for the analysis and prediction of gas-phase ion-molecule enthalpies | [10.1021/ja00180a047](https://doi.org/10.1021/ja00180a047) | [`drago1990`](#drago1990) | literature | shipped | citation |
| Addition of new donors to the E and C model | [10.1021/ic00063a045](https://doi.org/10.1021/ic00063a045) | [`drago1993`](#drago1993) | literature | shipped | citation |
| Single crystal X-ray structural features of aromatic compounds having a pentafluorosulfuranyl (SF5) functional group | [10.1007/s11224-016-0854-2](https://doi.org/10.1007/s11224-016-0854-2) | [`du2016`](#du2016) | literature | shipped | citation + claim |
| Investigation of Next-Generation Visible Light-Producing Pyrotechnics | <https://edoc.ub.uni-muenchen.de/37604/> | [`dufter2026`](#dufter2026) | literature | shipped | citation + claim |
| Organic Fluorine Hardly Ever Accepts Hydrogen Bonds | [10.1002/chem.19970030115](https://doi.org/10.1002/chem.19970030115) | [`dunitz1997`](#dunitz1997) | literature | shipped | citation + claim |
| Organic Fluorine: Odd Man Out | [10.1002/cbic.200300801](https://doi.org/10.1002/cbic.200300801) | [`dunitz2004`](#dunitz2004) | literature | shipped | citation + claim |
| Fluoride crystal structures. Part VIII. Neutron diffraction studies of potassium tetrafluorobromate(III) and potassium tetrafluoroaurate(III) | [10.1039/j19690001936](https://doi.org/10.1039/j19690001936) | [`edwards1969`](#edwards1969) | literature | shipped | citation + claim |
| The Crystal Structures of ClF3O, BrF3O, and [NO][BrF4O] | [10.1002/1521-3749(200209)628:9/10<1991::AID-ZAAC1991>3.0.CO;2-1](https://doi.org/10.1002/1521-3749(200209)628:9/10<1991::AID-ZAAC1991>3.0.CO;2-1) | [`ellern2002`](#ellern2002) | literature | reference only | citation |
| Fast Calculation of Molecular Polar Surface Area as a Sum of Fragment-Based Contributions and Its Application to the Prediction of Drug Transport Properties | [10.1021/jm000942e](https://doi.org/10.1021/jm000942e) | [`ertl2000`](#ertl2000) | literature | shipped | citation |
| Natural Product-likeness Score and Its Application for Prioritization of Compound Libraries | [10.1021/ci700286x](https://doi.org/10.1021/ci700286x) | [`ertl2008`](#ertl2008) | literature | shipped | citation |
| Estimation of synthetic accessibility score of drug-like molecules based on molecular complexity and fragment contributions | [10.1186/1758-2946-1-8](https://doi.org/10.1186/1758-2946-1-8) | [`ertl2009`](#ertl2009) | literature | shipped | citation |
| An algorithm to identify functional groups in organic molecules | [10.1186/s13321-017-0225-z](https://doi.org/10.1186/s13321-017-0225-z) | [`ertl2017`](#ertl2017) | literature | reference only | citation |
| Anchoring the gas-phase acidity scale from hydrogen sulfide to pyrrole. Experimental bond dissociation energies of nitromethane, ethanethiol, and cyclopentadiene | [10.1021/jp510137g](https://doi.org/10.1021/jp510137g) | [`ervin2015`](#ervin2015) | literature | reference only | citation + claim |
| Structural characterization and Hirshfeld surface analysis of 2-iodo-4-(pentafluoro-lambda6-sulfanyl)benzonitrile | [10.1107/S2056989020000365](https://doi.org/10.1107/S2056989020000365) | [`espiet2020`](#espiet2020) | literature | shipped | citation + claim |
| Theoretical C-H bond dissociation enthalpies for CH3Br and CH2ClBr | [10.1021/jp9834614](https://doi.org/10.1021/jp9834614) | [`espinosagarcia1999`](#espinosagarcia1999) | literature | reference only | citation + claim |
| Anchoring the gas-phase acidity scale: From formic acid to methanethiol | [10.1016/j.ijms.2009.01.001](https://doi.org/10.1016/j.ijms.2009.01.001) | [`eyet2009`](#eyet2009) | literature | reference only | citation + claim |
| Calculating an optimal box size for ligand docking and virtual screening against experimental and predicted binding pockets | [10.1186/s13321-015-0067-5](https://doi.org/10.1186/s13321-015-0067-5) | [`feinstein2015`](#feinstein2015) | literature | shipped | citation + claim |
| Targeting Tyrosinase: Development and Structural Insights of Novel Inhibitors Bearing Arylpiperidine and Arylpiperazine Fragments | [10.1021/acs.jmedchem.7b01745](https://doi.org/10.1021/acs.jmedchem.7b01745) | [`ferro2018`](#ferro2018) | literature | reference only | citation + claim |
| Calculation of Fukui Functions Without Differentiating to the Number of Electrons. 3. Local Fukui Function and Dual Descriptor | [10.1021/ct800027e](https://doi.org/10.1021/ct800027e) | [`fievez2008`](#fievez2008) | literature | reference only | citation |
| U. Floerke, o-fluorophenyl-iodine difluoride dichloromethane solvate, CSD private communication, CCDC 938893… |  | [`floerke2013`](#floerke2013) | literature | shipped | citation |
| Studies on tautomerism: Benchmark quantum chemical calculations on formamide and formamidine | [10.1016/j.molstruc.2010.02.065](https://doi.org/10.1016/j.molstruc.2010.02.065) | [`fogarasi2010`](#fogarasi2010) | literature | shipped | citation + claim |
| Dichlorotrifluorophosphorane (PCl2F3): molecular structure by gas-phase electron diffraction and quadratic force field | [10.1021/ic00212a014](https://doi.org/10.1021/ic00212a014) | [`french1985`](#french1985) | literature | shipped | citation + claim |
| Pentafluorphenyliod(V)-Verbindungen. 2. Pentafluorphenyliodtetrafluorid C6F5IF4 | [10.1002/zaac.19956210725](https://doi.org/10.1002/zaac.19956210725) | [`frohn1995`](#frohn1995) | literature | shipped | citation + claim |
| First isolation and structural characterization of N-base adducts of mono- and perfluoroaryliodine(III) compounds, ArfIX2 (X = F, CN) | [10.1002/zaac.200900169](https://doi.org/10.1002/zaac.200900169) | [`frohn2009`](#frohn2009) | literature | reference only | citation |
| Thermochemistry of Uracil, Thymine, Cytosine, and Adenine | [10.1021/acs.jpca.9b02061](https://doi.org/10.1021/acs.jpca.9b02061) | [`ganyecz2019`](#ganyecz2019) | literature | reference only | citation |
| Iterative Partial Equalization of Orbital Electronegativity -- A Rapid Access to Atomic Charges | [10.1016/0040-4020(80)80168-2](https://doi.org/10.1016/0040-4020(80)80168-2) | [`gasteiger1980`](#gasteiger1980) | literature | shipped | citation + claim |
| Calculation of the Charge Distribution in Conjugated Systems by a Quantification of the Resonance Concept | [10.1002/anie.198506871](https://doi.org/10.1002/anie.198506871) | [`gasteiger1985`](#gasteiger1985) | literature | **not shipped** | citation |
| The calculation of molecular volumes and the use of volume analysis in the investigation of structured media and of solid-state organic reactivity | [10.1021/ja00354a007](https://doi.org/10.1021/ja00354a007) | [`gavezzotti1983`](#gavezzotti1983) | literature | reference only | citation + claim |
| Molecular structure of XeF6. I. Analysis of electron-diffraction intensities | [10.1063/1.1669470](https://doi.org/10.1063/1.1669470) | [`gavin1968`](#gavin1968) | literature | reference only | citation |
| High-quality and universal empirical atomic charges for chemoinformatics applications | [10.1186/s13321-015-0107-1](https://doi.org/10.1186/s13321-015-0107-1) | [`geidl2015`](#geidl2015) | literature | reference only | citation |
| AiZynthFinder: a fast, robust and flexible open-source software for retrosynthetic planning | [10.1186/s13321-020-00472-1](https://doi.org/10.1186/s13321-020-00472-1) | [`genheden2020aizynthfinder`](#genheden2020aizynthfinder) | literature | reference only | citation + claim |
| Clustering of synthetic routes using tree edit distance | [10.1021/acs.jcim.1c00232](https://doi.org/10.1021/acs.jcim.1c00232) | [`genheden2021ted`](#genheden2021ted) | literature | reference only | citation |
| PaRoutes: towards a framework for benchmarking retrosynthesis route predictions | [10.1039/D2DD00015F](https://doi.org/10.1039/D2DD00015F) | [`genheden2022paroutes`](#genheden2022paroutes) | literature | reference only | citation + claim |
| Lattice Energies of Crystals with Multiple Ions: A Generalized Kapustinskii Equation |  | [`glasser1995`](#glasser1995) | literature | shipped | citation |
| Photoelectron Spectra of Azabenzenes and Azanaphthalenes: I. Pyridine, diazines, s-triazine and s-tetrazine | [10.1002/hlca.19720550130](https://doi.org/10.1002/hlca.19720550130) | [`gleiter1972`](#gleiter1972) | literature | shipped | citation + claim |
| A look at the density functional theory zoo with the advanced GMTKN55 database for general main group thermochemistry, kinetics and noncovalent interactions | [10.1039/c7cp04913g](https://doi.org/10.1039/c7cp04913g) | [`goerigk2017`](#goerigk2017) | literature | reference only | citation + claim |
| Reliable gas-phase tautomer equilibria of drug-like molecule scaffolds and the issue of continuum solvation | [10.1007/s10822-022-00480-3](https://doi.org/10.1007/s10822-022-00480-3) | [`goller2022`](#goller2022) | literature | shipped | citation + claim |
| Molecular structures of PCl4F, PCl3F2, PCl2F3, and PF5: infrared and low-temperature Raman vibrational spectra | [10.1063/1.1725974](https://doi.org/10.1063/1.1725974) | [`griffiths1964`](#griffiths1964) | literature | shipped | citation + claim |
| Molecular structure of xenon tetroxide, XeO4 | [10.1063/1.1673060](https://doi.org/10.1063/1.1673060) | [`gundersen1970`](#gundersen1970) | literature | reference only | citation |
| Calculation of hydrophile-lipophile balance for polyethoxylated surfactants by group contribution method | [10.1016/j.jcis.2005.12.009](https://doi.org/10.1016/j.jcis.2005.12.009) | [`guo2006`](#guo2006) | literature | reference only | citation + claim |
| Bridging Chemists and AI: An Expert-Augmented Framework for Interpretable Route Evaluation | [10.48550/arXiv.2605.29108](https://doi.org/10.48550/arXiv.2605.29108) | [`guo2026routeevaluation`](#guo2026routeevaluation) | literature | reference only | citation |
| The Blood-Brain Barrier (BBB) Score | [10.1021/acs.jmedchem.9b01220](https://doi.org/10.1021/acs.jmedchem.9b01220) | [`gupta2019`](#gupta2019) | literature | shipped | citation |
| Solvent effects on the reactivities of organometallic compounds | [10.1016/S0010-8545(00)82045-7](https://doi.org/10.1016/S0010-8545(00)82045-7) | [`gutmann1976`](#gutmann1976) | literature | shipped | citation + claim |
| Gutmann's Donor and Acceptor Numbers for Ionic Liquids and Deep Eutectic Solvents | [10.3389/fchem.2022.861379](https://doi.org/10.3389/fchem.2022.861379) | [`gutmann_frontiers2022`](#gutmann_frontiers2022) | literature | **not shipped** | citation |
| Substituent-controlled, mild oxidative fluorination of iodoarenes: synthesis and structural study of aryl I(III)- and I(V)-fluorides | [10.1039/c9sc02162k](https://doi.org/10.1039/c9sc02162k) | [`haefliger2019`](#haefliger2019) | literature | shipped | citation + claim |
| Merck Molecular Force Field. I. Basis, Form, Scope, Parameterization, and Performance of MMFF94 |  | [`halgren1996_mmff1`](#halgren1996_mmff1) | literature | shipped | citation |
| Merck Molecular Force Field. II. MMFF94 van der Waals and Electrostatic Parameters for Intermolecular Interactions |  | [`halgren1996_mmff2`](#halgren1996_mmff2) | literature | shipped | citation + claim |
| Space-Group Notation with an Explicit Origin | [10.1107/S0567739481001228](https://doi.org/10.1107/S0567739481001228) | [`hall1981`](#hall1981) | literature | shipped | citation |
| Hard and Soft Acid-Base Behavior in Aqueous Solution: Steric Effects Make Some Metal Ions Hard; A Quantitative Scale of Hardness-Softness for Acids and Bases | [10.1021/ed073p654](https://doi.org/10.1021/ed073p654) | [`hancock1996`](#hancock1996) | literature | reference only | citation |
| New stereochemical descriptors for the validation of structures proposed for assignments of absolute configuration: the CIP Validation Suite | [10.1021/acs.jcim.8b00324](https://doi.org/10.1021/acs.jcim.8b00324) | [`hanson2018cip_suite`](#hanson2018cip_suite) | literature | reference only | citation |
| Correlated ab Initio Study of Nucleic Acid Bases and Their Tautomers in the Gas Phase, in a Microhydrated Environment, and in Aqueous Solution. Part 3. Adenine | [10.1021/jp036090m](https://doi.org/10.1021/jp036090m) | [`hanus2004`](#hanus2004) | literature | reference only | citation + claim |
| The geometry of metal-ligand interactions relevant to proteins | [10.1107/S0907444999007374](https://doi.org/10.1107/S0907444999007374) | [`harding1999`](#harding1999) | literature | shipped | citation + claim |
| The geometry of metal-ligand interactions relevant to proteins. II. Angles at the metal atom, additional weak metal-donor interactions | [10.1107/S0907444900005849](https://doi.org/10.1107/S0907444900005849) | [`harding2000`](#harding2000) | literature | reference only | citation |
| Geometry of metal-ligand interactions in proteins | [10.1107/S0907444900019168](https://doi.org/10.1107/S0907444900019168) | [`harding2001`](#harding2001) | literature | shipped | citation + claim |
| Metal-ligand geometry relevant to proteins and in proteins: sodium and potassium | [10.1107/S0907444902003712](https://doi.org/10.1107/S0907444902003712) | [`harding2002`](#harding2002) | literature | shipped | citation + claim |
| Small revisions to predicted distances around metal sites in proteins | [10.1107/S0907444906014594](https://doi.org/10.1107/S0907444906014594) | [`harding2006`](#harding2006) | literature | shipped | citation + claim |
| Metal-ligand geometry relevant to proteins and in proteins: sodium and potassium. Corrigendum | [10.1107/S0907444913019859](https://doi.org/10.1107/S0907444913019859) | [`harding2013`](#harding2013) | literature | reference only | citation + claim |
| Molecular Structures of Gas-Phase Polyatomic Molecules Determined by Spectroscopic Methods | [10.1063/1.555605](https://doi.org/10.1063/1.555605) | [`harmony1979`](#harmony1979) | literature | reference only | citation + claim |
| Iodine-Rich Imidazolium Iodate and Periodate Salts: En Route to Single-Based Biocidal Agents | [10.1021/acs.inorgchem.6b02195](https://doi.org/10.1021/acs.inorgchem.6b02195) | [`he2016`](#he2016) | literature | shipped | citation + claim |
| On the structure of gaseous XeF6 | [10.1063/1.1726928](https://doi.org/10.1063/1.1726928) | [`hedberg1966`](#hedberg1966) | literature | reference only | citation |
| Thionyl tetrafluoride. Reanalysis of the molecular structure and resolution of the multiple model problem | [10.1021/j100394a004](https://doi.org/10.1021/j100394a004) | [`hedberg1982`](#hedberg1982) | literature | shipped | citation + claim |
| Evidence of a molecular dimeric form of antimony pentachloride at low temperature using Raman spectroscopy | [10.1016/0584-8539(75)80060-2](https://doi.org/10.1016/0584-8539(75)80060-2) | [`heimburger1975`](#heimburger1975) | literature | reference only | citation |
| The Thermodynamic and Kinetic Properties of 2-Hydroxypyridine/2-Pyridone Tautomerization: A Theoretical and Computational Revisit | [10.3390/ijms17111893](https://doi.org/10.3390/ijms17111893) | [`hejazi2016`](#hejazi2016) | literature | reference only | citation |
| G. Herzberg, Molecular Spectra and Molecular Structure III: Electronic Spectra and Electronic Structure of… |  | [`herzberg1966`](#herzberg1966) | literature | reference only | citation |
| The deferral of HLB -- OVERTURNED. See [source:schott1989]. |  | [`hlb`](#hlb) | reference_table | reference only | citation |
| A study of the valence shell electronic states of pyridazine by photoabsorption spectroscopy and time-dependent density functional theory calculations | [10.1088/0953-4075/46/17/175103](https://doi.org/10.1088/0953-4075/46/17/175103) | [`holland2013`](#holland2013) | literature | shipped | citation + claim |
| A study of the valence shell electronic states of s-triazine by photoabsorption spectroscopy and ab initio calculations | [10.1016/j.chemphys.2016.07.019](https://doi.org/10.1016/j.chemphys.2016.07.019) | [`holland2016`](#holland2016) | literature | reference only | citation |
| An experimental and theoretical study of the valence shell photoelectron spectra of 2-chloropyridine and 3-chloropyridine | [10.1063/1.4999433](https://doi.org/10.1063/1.4999433) | [`holland2017`](#holland2017) | literature | shipped | citation + claim |
| Findings of the challenge to predict aqueous solubility |  | [`hopfinger2009`](#hopfinger2009) | dataset | shipped | citation |
| The structure of IF3 | [10.1002/(SICI)1521-3773(20000417)39:8<1448::AID-ANIE1448>3.0.CO;2-G](https://doi.org/10.1002/(SICI)1521-3773(20000417)39:8<1448::AID-ANIE1448>3.0.CO;2-G) | [`hoyer2000`](#hoyer2000) | literature | shipped | citation + claim |
| Phenyliodine(V) fluorides | [10.1016/j.jfluchem.2003.12.004](https://doi.org/10.1016/j.jfluchem.2003.12.004) | [`hoyer2004`](#hoyer2004) | literature | shipped | citation + claim |
| The structure of xenon hexafluoride in the solid state | [10.1016/j.jfluchem.2006.04.014](https://doi.org/10.1016/j.jfluchem.2006.04.014) | [`hoyer2006`](#hoyer2006) | literature | reference only | citation |
| Molecular Spectra and Molecular Structure IV. Constants of Diatomic Molecules |  | [`huber1979`](#huber1979) | literature | reference only | citation + claim |
| Evaluated Gas Phase Basicities and Proton Affinities of Molecules: An Update | [10.1063/1.556018](https://doi.org/10.1063/1.556018) | [`hunter1998`](#hunter1998) | literature | reference only | citation + claim |
| Structures of Bromine Oxygen Compounds | [10.1002/zaac.19976230160](https://doi.org/10.1002/zaac.19976230160) | [`hwang1997`](#hwang1997) | literature | shipped | citation + claim |
| Biopharmaceutics Classification System-Based Biowaivers M9 | ICH M9 (Step 4, 20 November 2019) | [`ich_m9`](#ich_m9) | standard | shipped | citation + claim |
| Exploiting the 1-(4-fluorobenzyl)piperazine fragment for the development of novel tyrosinase inhibitors as anti-melanogenic agents: Design, synthesis, structural insights and biological profile | [10.1016/j.ejmech.2019.06.019](https://doi.org/10.1016/j.ejmech.2019.06.019) | [`ielo2019`](#ielo2019) | literature | reference only | citation + claim |
| Rapid Calculation of Accurate Atomic Charges for Proteins via the Electronegativity Equalization Method | [10.1021/ci400448n](https://doi.org/10.1021/ci400448n) | [`ionescu2013`](#ionescu2013) | literature | shipped | citation + claim |
| Efficient Calculation of Exact Fine Structure Isotope Patterns via the Multidimensional Fourier Transform | [10.1021/ac500108n](https://doi.org/10.1021/ac500108n) | [`ipsen2014`](#ipsen2014) | literature | reference only | citation |
| IUPAC, Nomenclature of Organic Chemistry: Recommendations and Preferred Names 2013 (the Blue Book). | IUPAC Recommendations and Preferred Names 2013 | [`iupac2013`](#iupac2013) | standard | shipped | citation + claim |
| IUPAC, Compendium of Chemical Terminology (the Gold Book), version 2.3.1, 2012-03-23. | IUPAC Compendium of Chemical Terminology, version 2.3.1 | [`iupac_goldbook`](#iupac_goldbook) | standard | shipped | citation + claim |
| open-iupac-namer, vendored under `src/openchem/vendor/iupac_namer/` -- the offline deterministic… | <https://github.com/leehiufung911/open-iupac-namer> | [`iupac_namer`](#iupac_namer) | software | shipped | citation |
| An electron-diffraction study of the structure and pseudorotation of antimony pentachloride in the vapor state | [10.1007/BF00790775](https://doi.org/10.1007/BF00790775) | [`ivashkevich1982`](#ivashkevich1982) | literature | shipped | citation + claim |
| Structure analyses combining electron diffraction and microwave data. I. Study of XeOF4 | [10.1016/0022-2860(71)80016-9](https://doi.org/10.1016/0022-2860(71)80016-9) | [`jacob1971`](#jacob1971) | literature | shipped | citation + claim |
| Vibrational and Electronic Energy Levels of Polyatomic Transient Molecules. Supplement A | [10.1063/1.556017](https://doi.org/10.1063/1.556017) | [`jacox1998`](#jacox1998) | literature | reference only | citation |
| Vibrational and Electronic Energy Levels of Polyatomic Transient Molecules. Supplement B | [10.1063/1.1497629](https://doi.org/10.1063/1.1497629) | [`jacox2003`](#jacox2003) | literature | reference only | citation |
| Energetics of Propellants, Fuels and Explosives; a Chemical Valence Approach | [10.1002/prep.19870120603](https://doi.org/10.1002/prep.19870120603) | [`jain1987`](#jain1987) | literature | shipped | citation + claim |
| Electron photodetachment from mercaptyl anions (RS-). Electron affinities of mercaptyl radicals and the S-H bond strength in mercaptans | [10.1021/ja00529a040](https://doi.org/10.1021/ja00529a040) | [`janousek1980`](#janousek1980) | literature | reference only | citation + claim |
| Relationships among Ionic Lattice Energies, Molecular (Formula Unit) Volumes, and Thermochemical Radii |  | [`jenkins1999`](#jenkins1999) | literature | shipped | citation + claim |
| The potential surface and stretching frequencies of X 3B1 methylene (CH2) determined from experiment using the Morse oscillator-rigid bender internal dynamics Hamiltonian | [10.1063/1.455184](https://doi.org/10.1063/1.455184) | [`jensen1988`](#jensen1988) | literature | reference only | citation + claim |
| A remarkable large effect of spin contamination on calculated vibrational frequencies | [10.1016/0009-2614(90)85641-O](https://doi.org/10.1016/0009-2614(90)85641-O) | [`jensen1990`](#jensen1990) | literature | reference only | citation |
| Electronegativity Equalization Method: Parameterization and Validation for Organic Molecules using the Merz-Kollman-Singh Charge Distribution Scheme | [10.1002/jcc.21142](https://doi.org/10.1002/jcc.21142) | [`jirouskova2009`](#jirouskova2009) | literature | shipped | citation + claim |
| Estimation of Pure-Component Properties from Group-Contributions | [10.1080/00986448708960487](https://doi.org/10.1080/00986448708960487) | [`joback1987`](#joback1987) | literature | shipped | citation + claim |
| Chemistry of Detonations. I. A Simple Method for Calculating Detonation Properties of C-H-N-O Explosives | [10.1063/1.1667908](https://doi.org/10.1063/1.1667908) | [`kamlet1968`](#kamlet1968) | literature | shipped | citation + claim |
| Chemistry of Detonations. II. Buffered Equilibria | [10.1063/1.1667930](https://doi.org/10.1063/1.1667930) | [`kamlet1968_ii`](#kamlet1968_ii) | literature | reference only | citation |
| Chemistry of Detonations. III. Evaluation of the Simplified Calculational Method for Chapman-Jouguet Detonation Pressures on the Basis of Available Experimental Information | [10.1063/1.1667939](https://doi.org/10.1063/1.1667939) | [`kamlet1968_iii`](#kamlet1968_iii) | literature | shipped | citation |
| Chemistry of Detonations. IV. Evaluation of a Simple Predictional Method for Detonation Velocities of C-H-N-O Explosives | [10.1063/1.1669671](https://doi.org/10.1063/1.1669671) | [`kamlet1968_iv`](#kamlet1968_iv) | literature | shipped | citation |
| Aromaticity as a Quantitative Concept. Part V: A Comparison of Semi-empirical Methods for the Calculation of Molecular Geometries of Heteroaromatic Compounds | [10.1016/0898-5529(90)90102-E](https://doi.org/10.1016/0898-5529(90)90102-E) | [`katritzky1990`](#katritzky1990) | literature | shipped | citation + claim |
| On the Prediction of Lattice Energy with the Fukui Potential: Some Supports on Hardness Maximization in Inorganic Solids | [10.1021/acs.jpca.1c09898](https://doi.org/10.1021/acs.jpca.1c09898) | [`kaya2022`](#kaya2022) | literature | shipped | citation + claim |
| J. Kendall, R. McDonald, M. J. Ferguson & R. R. Tykwinski, Org. Lett. 2008, 10, 2163. | [10.1021/ol800583r](https://doi.org/10.1021/ol800583r) | [`kendall2008`](#kendall2008) | literature | shipped | citation |
| Ketcher, EPAM Systems -- the 2D structure editor bundled as `resources/ketcher/dist`. | <https://github.com/epam/ketcher> | [`ketcher`](#ketcher) | software | shipped | citation |
| The microwave spectrum of sulphur chloride pentafluoride | [10.1039/TF9605601732](https://doi.org/10.1039/TF9605601732) | [`kewley1960`](#kewley1960) | literature | shipped | citation + claim |
| Chemistry of High-Energy Materials | [10.1515/9783110536515](https://doi.org/10.1515/9783110536515) | [`klapotke2017`](#klapotke2017) | literature | shipped | citation + claim |
| Energetic Materials Encyclopedia |  | [`klapotke2021`](#klapotke2021) | literature | shipped | citation + claim |
| Photoelectron Angular Distribution Study of Some Isoxazoles Combined with Perturbation Theoretic Approach | [10.1246/bcsj.55.3915](https://doi.org/10.1246/bcsj.55.3915) | [`kobayashi1982`](#kobayashi1982) | literature | shipped | citation + claim |
| Lessons Learned in Empirical Scoring with smina from the CSAR 2011 Benchmarking Exercise | [10.1021/ci300604z](https://doi.org/10.1021/ci300604z) | [`koes2013`](#koes2013) | literature | **not shipped** | citation |
| Mutual Activation of Two Radical Trapping Agents: Unusual Win-Win Synergy of Resveratrol and TEMPO during Scavenging of dpph radical in Methanol | [10.1021/acs.joc.2c02080](https://doi.org/10.1021/acs.joc.2c02080) | [`konopko2022`](#konopko2022) | literature | reference only | citation + claim |
| Gas-phase vibrational spectrum and molecular geometry of TeCl4 | [10.1039/A605574E](https://doi.org/10.1039/A605574E) | [`kovacs1997`](#kovacs1997) | literature | shipped | citation + claim |
| Definition of aromaticity basing on the harmonic oscillator model | [10.1016/S0040-4039(01)94175-9](https://doi.org/10.1016/S0040-4039(01)94175-9) | [`kruszewski1972`](#kruszewski1972) | literature | shipped | citation |
| Crystallographic Studies of Inter- and Intramolecular Interactions Reflected in Aromatic Character of pi-Electron Systems | [10.1021/ci00011a011](https://doi.org/10.1021/ci00011a011) | [`krygowski1993`](#krygowski1993) | literature | shipped | citation + claim |
| A New Split Charge Equilibration Model and REPEAT Electrostatic Potential Fitted Charges for Periodic Frameworks with a Net Charge | [10.1021/acs.jctc.6b00998](https://doi.org/10.1021/acs.jctc.6b00998) | [`krykunov2017`](#krykunov2017) | literature | reference only | citation + claim |
| Structure of Free Polyatomic Molecules: Basic Data | [10.1007/978-3-642-45748-7](https://doi.org/10.1007/978-3-642-45748-7) | [`kuchitsu1998`](#kuchitsu1998) | literature | reference only | citation + claim |
| Coordination chemistry of halocarbons | [10.1016/0010-8545(90)80061-W](https://doi.org/10.1016/0010-8545(90)80061-W) | [`kulawiec1990`](#kulawiec1990) | literature | reference only | citation + claim |
| Polarizable Charge Equilibration Model for Transition-Metal Elements | [10.1021/acs.jpca.8b07290](https://doi.org/10.1021/acs.jpca.8b07290) | [`kwon2018`](#kwon2018) | literature | reference only | citation |
| DELTA50: A Highly Accurate Database of Experimental 1H and 13C NMR Chemical Shifts Applied to DFT Benchmarking | [10.3390/molecules28062449](https://doi.org/10.3390/molecules28062449) | [`kwon2023`](#kwon2023) | dataset | shipped | citation + claim |
| J. A. Dean (ed.), Lange's Handbook of Chemistry, 15th ed.; McGraw-Hill: New York, 1999; p 4.35 (covalent… | 978-0070163843 | [`langes15`](#langes15) | reference_table | shipped | citation + claim |
| Halogenated PETN derivatives: interplay between physical and chemical factors in explosive sensitivity | [10.1039/D3SC01627G](https://doi.org/10.1039/D3SC01627G) | [`lease2023`](#lease2023) | literature | shipped | citation + claim |
| Iodobenzene diacetate | [10.1107/S0567740877006694](https://doi.org/10.1107/S0567740877006694) | [`lee1977`](#lee1977) | literature | shipped | citation + claim |
| Laser photoelectron spectroscopy of vibrationally relaxed CH2-: a reinvestigation of the singlet-triplet splitting in methylene | [10.1063/1.447741](https://doi.org/10.1063/1.447741) | [`leopold1984`](#leopold1984) | literature | reference only | citation + claim |
| Reinvestigation of the elementary chemical kinetics of the reaction C2H5 + HBr (HI) = C2H6 + Br (I) in the range 293-623 K and its implication on the thermochemical parameters of C2H5 free radical | [10.1021/jp403761r](https://doi.org/10.1021/jp403761r) | [`leplat2013`](#leplat2013) | literature | reference only | citation + claim |
| Design, Synthesis, and Biological Evaluation of 3,4-Dihydroisoquinolin-1(2H)-one Derivatives as Protein Arginine Methyltransferase 5 Inhibitors for the Treatment of Non-Hodgkin’s Lymphoma | [10.1021/acs.jmedchem.4c01548](https://doi.org/10.1021/acs.jmedchem.4c01548) | [`li2024_prmt5`](#li2024_prmt5) | literature | reference only | citation |
| Retro-BLEU: quantifying chemical plausibility of retrosynthesis routes through reaction template sequence analysis | [10.1039/D3DD00219E](https://doi.org/10.1039/D3DD00219E) | [`li2024retrobleu`](#li2024retrobleu) | literature | reference only | citation |
| Experimental and theoretical study of the photodissociation reaction of thiophenol at 243 nm: Intramolecular orbital alignment of the phenylthiyl radical | [10.1063/1.2424939](https://doi.org/10.1063/1.2424939) | [`lim2007`](#lim2007) | literature | reference only | citation + claim |
| Solubility Challenge: Can You Predict Solubilities of 32 Molecules Using a Database of 100 Reliable Measurements? |  | [`llinas2008`](#llinas2008) | dataset | shipped | citation |
| Solubility Challenge Revisited after Ten Years, with Multilab Shake-Flask Data, Using Tight (SD ~0.17 log) and Loose (SD ~0.62 log) Test Sets | [10.1021/acs.jcim.9b00345](https://doi.org/10.1021/acs.jcim.9b00345) | [`llinas2019`](#llinas2019) | dataset | reference only | citation |
| Findings of the Second Challenge to Predict Aqueous Solubility | [10.1021/acs.jcim.0c00701](https://doi.org/10.1021/acs.jcim.0c00701) | [`llinas2020`](#llinas2020) | dataset | shipped | citation + claim |
| A CASPT2 study of the valence and lowest Rydberg electronic states of benzene and phenol | [10.1007/BF01113865](https://doi.org/10.1007/BF01113865) | [`lorentzon1995`](#lorentzon1995) | literature | reference only | citation + claim |
| Escape from Flatland: Increasing Saturation as an Approach to Improving Clinical Success | [10.1021/jm901241e](https://doi.org/10.1021/jm901241e) | [`lovering2009`](#lovering2009) | literature | shipped | citation |
| Comprehensive Handbook of Chemical Bond Energies |  | [`luo2007`](#luo2007) | reference_table | reference only | citation |
| The chlorofluorophosphoranes PCl(n)F(5-n) (n = 1-4). Gas-phase structures and vibrational analyses | [10.1021/ic00236a034](https://doi.org/10.1021/ic00236a034) | [`macho1986`](#macho1986) | literature | shipped | citation + claim |
| Preparation and structure of the IOF6- and TeF7- anions | [10.1039/C39910000840](https://doi.org/10.1039/C39910000840) | [`mahjoub1991`](#mahjoub1991) | literature | reference only | citation |
| Protonated nitroxide radicals | [10.1021/ja00800a041](https://doi.org/10.1021/ja00800a041) | [`malatesta1973`](#malatesta1973) | literature | reference only | citation + claim |
| On a Test of Whether one of Two Random Variables is Stochastically Larger than the Other |  | [`mann1947`](#mann1947) | literature | shipped | citation + claim |
| Consistent van der Waals Radii for the Whole Main Group | [10.1021/jp8111556](https://doi.org/10.1021/jp8111556) | [`mantina2009`](#mantina2009) | literature | shipped | citation + claim |
| Thirty years of density functional theory in computational chemistry: an overview and extensive assessment of 200 density functionals | [10.1080/00268976.2017.1333644](https://doi.org/10.1080/00268976.2017.1333644) | [`mardirossian2017`](#mardirossian2017) | literature | reference only | citation + claim |
| pi-Charge Distribution from Molecular Topology and pi-Orbital Electronegativity |  | [`marsili1980`](#marsili1980) | literature | shipped | citation + claim |
| Microwave Spectrum of Xenon Oxytetrafluoride | [10.1063/1.1725910](https://doi.org/10.1063/1.1725910) | [`martins1964`](#martins1964) | literature | reference only | citation |
| Split charge equilibration method with correct dissociation limits | [10.1063/1.2803060](https://doi.org/10.1063/1.2803060) | [`mathieu2007`](#mathieu2007) | literature | reference only | citation + claim |
| Structures of Anhydrous and Hydrated Copper(II) Hexafluoroacetylacetonate | [10.1021/ic020448w](https://doi.org/10.1021/ic020448w) | [`maverick2002`](#maverick2002) | literature | reference only | citation + claim |
| The acceptor number - a quantitative empirical parameter for the electrophilic properties of solvents | [10.1007/BF00913599](https://doi.org/10.1007/BF00913599) | [`mayer1975`](#mayer1975) | literature | reference only | citation |
| DREIDING: A Generic Force Field for Molecular Simulations |  | [`mayo1990`](#mayo1990) | literature | shipped | citation + claim |
| Re-evaluating retrosynthesis algorithms with Syntheseus | [10.1039/D4FD00093E](https://doi.org/10.1039/D4FD00093E) | [`maziarz2025syntheseus`](#maziarz2025syntheseus) | literature | reference only | citation |
| GNINA 1.0: molecular docking with deep learning | [10.1186/s13321-021-00522-2](https://doi.org/10.1186/s13321-021-00522-2) | [`mcnutt2021`](#mcnutt2021) | literature | **not shipped** | citation |
| Explosives | [10.1002/9783527689583](https://doi.org/10.1002/9783527689583) | [`meyer2016`](#meyer2016) | literature | shipped | citation + claim |
| A new empirical method to calculate average molecular polarizabilities | [10.1021/ja00518a014](https://doi.org/10.1021/ja00518a014) | [`miller1979`](#miller1979) | literature | shipped | citation + claim |
| Additivity methods in molecular polarizability | [10.1021/ja00179a044](https://doi.org/10.1021/ja00179a044) | [`miller1990`](#miller1990) | literature | shipped | citation + claim |
| The deferral of Miller polarizability -- OVERTURNED. See [source:miller1990]. |  | [`miller_polarizability`](#miller_polarizability) | reference_table | reference only | citation |
| Mol* (molstar), the macromolecular structure viewer bundled as `resources/molstar/`. | <https://molstar.org/> | [`molstar`](#molstar) | software | shipped | citation |
| Ionization Potentials and Ionization Limits Derived from the Analyses of Optical Spectra | [10.6028/NBS.NSRDS.34](https://doi.org/10.6028/NBS.NSRDS.34) | [`moore1970`](#moore1970) | literature | shipped | citation + claim |
| Photoelectron spectroscopy of sulfur ions | [10.1021/j100318a021](https://doi.org/10.1021/j100318a021) | [`moran1988`](#moran1988) | literature | reference only | citation + claim |
| 13C Nuclear Magnetic Resonance Spectra of Cinchona Alkaloids | [10.1021/jo00930a020](https://doi.org/10.1021/jo00930a020) | [`moreland1974`](#moreland1974) | literature | shipped | citation |
| Procrustean Bed for AI-Driven Retrosynthesis: A Unified Framework for Reproducible Evaluation | [10.48550/arXiv.2512.07079](https://doi.org/10.48550/arXiv.2512.07079) | [`morgunov2025retrocast`](#morgunov2025retrocast) | literature | reference only | citation + claim |
| Electronegativity Equalization Method for the Calculation of Atomic Charges in Molecules | [10.1021/ja00275a013](https://doi.org/10.1021/ja00275a013) | [`mortier1986`](#mortier1986) | literature | reference only | citation |
| Accurate Proton Affinity and Gas-Phase Basicity Values for Molecules Important in Biocatalysis | [10.1021/jp107450n](https://doi.org/10.1021/jp107450n) | [`moser2010`](#moser2010) | literature | shipped | citation + claim |
| Glossary of class names of organic compounds and reactive intermediates based on structure (IUPAC Recommendations 1995) | [10.1351/pac199567081307](https://doi.org/10.1351/pac199567081307) | [`moss1995`](#moss1995) | literature | reference only | citation |
| Fluorotellurates | [10.1021/ja01561a067](https://doi.org/10.1021/ja01561a067) | [`muetterties1957`](#muetterties1957) | literature | reference only | citation |
| Intermolecular interactions of the carbon-fluorine bond: the crystallographic environment of fluorinated carboxylic acids and related structures | [10.1021/ja00348a041](https://doi.org/10.1021/ja00348a041) | [`murrayrust1983`](#murrayrust1983) | literature | shipped | citation + claim |
| The chemical hardness of molecules and the band gap of solids within charge equilibration formalisms. Toward force field-based simulations of redox reactions | [10.1140/epjb/e2012-21081-8](https://doi.org/10.1140/epjb/e2012-21081-8) | [`muser2012`](#muser2012) | literature | reference only | citation + claim |
| Polarizable Charge Equilibration Model for Predicting Accurate Electrostatic Interactions in Molecules and Solids | [10.1063/1.4978891](https://doi.org/10.1063/1.4978891) | [`naserifar2017`](#naserifar2017) | literature | reference only | citation + claim |
| NEEMP: software for validation, accurate calculation and fast parameterization of EEM charges, J. Cheminform.… | [10.1186/s13321-016-0171-1](https://doi.org/10.1186/s13321-016-0171-1) | [`neemp2016`](#neemp2016) | literature | shipped | citation + claim |
| DSX: A Knowledge-Based Scoring Function for the Assessment of Protein-Ligand Complexes | [10.1021/ci200274q](https://doi.org/10.1021/ci200274q) | [`neudert2011`](#neudert2011) | literature | **not shipped** | citation |
| Autodock Vina Adopts More Accurate Binding Poses but Autodock4 Forms Better Binding Affinity | [10.1021/acs.jcim.9b00778](https://doi.org/10.1021/acs.jcim.9b00778) | [`nguyen2020`](#nguyen2020) | literature | shipped | citation + claim |
| Temperature-dependent kinetics studies of the reactions Br(2P3/2) + H2S = SH + HBr and Br(2P3/2) + CH3SH = CH3S + HBr. Heats of formation of SH and CH3S radicals | [10.1021/j100185a025](https://doi.org/10.1021/j100185a025) | [`nicovich1992`](#nicovich1992) | literature | reference only | citation + claim |
| NIST Computational Chemistry Comparison and Benchmark Database (CCCBDB), NIST Standard Reference Database… | <https://cccbdb.nist.gov/> | [`nist_cccbdb_geometries`](#nist_cccbdb_geometries) | dataset | shipped | citation + claim |
| A generalization of the charge equilibration method for nonmetallic materials | [10.1063/1.2346671](https://doi.org/10.1063/1.2346671) | [`nistor2006`](#nistor2006) | literature | reference only | citation + claim |
| Facilitating quality control for spectra assignments of small organic molecules: nmrshiftdb2 - a free in-house NMR database with integrated LIMS for academic service laboratories | [10.1002/mrc.4263](https://doi.org/10.1002/mrc.4263) | [`nmrshiftdb2`](#nmrshiftdb2) | dataset | shipped | citation |
| npscorer.py | <https://github.com/rdkit/rdkit/tree/master/Contrib/NP_Score> | [`npscorer2015`](#npscorer2015) | software | shipped | citation |
| The NUBASE2020 evaluation of nuclear physics properties | [10.1088/1674-1137/abddae](https://doi.org/10.1088/1674-1137/abddae) | [`nubase2020`](#nubase2020) | dataset | shipped | citation + claim |
| Gas-phase structure of chlorine trifluoride oxide, ClF3O | [10.1021/ic00131a050](https://doi.org/10.1021/ic00131a050) | [`oberhammer1982`](#oberhammer1982) | literature | shipped | citation + claim |
| Geometry-dependent atomic charge calculations using charge equilibration method with empirical two-center Coulombic terms | [10.1016/S0166-1280(03)00338-5](https://doi.org/10.1016/S0166-1280(03)00338-5) | [`oda2003`](#oda2003) | literature | reference only | citation |
| The crystal structure of antimony pentachloride at -30 degrees | [10.1021/ja01513a015](https://doi.org/10.1021/ja01513a015) | [`ohlberg1959`](#ohlberg1959) | literature | reference only | citation |
| Condensed Fukui Functions Derived from Stockholder Charges: Assessment of Their Performance as Local Reactivity Descriptors | [10.1021/jp014039h](https://doi.org/10.1021/jp014039h) | [`olah2002`](#olah2002) | literature | shipped | citation + claim |
| Evaluating Charge Equilibration Methods To Generate Electrostatic Fields in Nanoporous Materials | [10.1021/acs.jctc.8b00669](https://doi.org/10.1021/acs.jctc.8b00669) | [`ongari2018`](#ongari2018) | literature | reference only | citation + claim |
| Open Notebook Science Challenge Solubility Dataset | [10.6084/m9.figshare.1514952](https://doi.org/10.6084/m9.figshare.1514952) | [`ons_solubility`](#ons_solubility) | dataset | shipped | citation |
| Open Babel: An open chemical toolbox. | <https://openbabel.org/> | [`openbabel`](#openbabel) | software | shipped | citation |
| Extension of the Polarizable Charge Equilibration Model to Higher Oxidation States with Applications to Ge, As, Se, Br, Sn, Sb, Te, I, Pb, Bi, Po, and At Elements | [10.1021/acs.jpca.7b06612](https://doi.org/10.1021/acs.jpca.7b06612) | [`oppenheim2018`](#oppenheim2018) | literature | reference only | citation |
| OPSIN: Open Parser for Systematic IUPAC Nomenclature, reached through the `py2opsin` wrapper, which bundles… | <https://github.com/dan2097/opsin> | [`opsin`](#opsin) | software | shipped | citation |
| Software Update: The ORCA Program System - Version 6.0 | [10.1002/wcms.70019](https://doi.org/10.1002/wcms.70019) | [`orca`](#orca) | software | shipped | citation |
| United States Code of Federal Regulations, Title 29, Part 1910, Section 1910.1000, Table Z-1 (Limits for Air… | 29 CFR 1910.1000 | [`osha_1910_1000`](#osha_1910_1000) | legal | shipped | citation + claim |
| Absolute Hardness: Companion Parameter to Absolute Electronegativity |  | [`parr_pearson1983`](#parr_pearson1983) | literature | shipped | citation |
| Valence shell photoelectron angular distributions and vibrationally resolved spectra of imidazole: A combined experimental-theoretical study | [10.1063/5.0058983](https://doi.org/10.1063/5.0058983) | [`patanen2021`](#patanen2021) | literature | shipped | citation + claim |
| Review of Particle Physics | [10.1103/PhysRevD.110.030001](https://doi.org/10.1103/PhysRevD.110.030001) | [`pdg2024`](#pdg2024) | literature | shipped | citation + claim |
| Hard and Soft Acids and Bases | [10.1021/ja00905a001](https://doi.org/10.1021/ja00905a001) | [`pearson1963`](#pearson1963) | literature | reference only | citation |
| Hard and soft acids and bases, HSAB, part 1: Fundamental principles | [10.1021/ed045p581](https://doi.org/10.1021/ed045p581) | [`pearson1968`](#pearson1968) | literature | reference only | citation |
| Absolute Electronegativity and Hardness: Application to Inorganic Chemistry | [10.1021/ic00277a030](https://doi.org/10.1021/ic00277a030) | [`pearson1988`](#pearson1988) | literature | shipped | citation + claim |
| Taming Tautomerism in Organic Crystal Structure Prediction | [10.1021/jacs.5c08442](https://doi.org/10.1021/jacs.5c08442) | [`perry2025`](#perry2025) | literature | reference only | citation |
| Rock Blasting and Explosives Engineering | [10.1201/9780203740514](https://doi.org/10.1201/9780203740514) | [`persson1994`](#persson1994) | literature | shipped | citation + claim |
| Analysis of CH2 a 1A1 (1,0,0) and (0,0,1) Coriolis-coupled states, a 1A1-X 3B1 spin-orbit coupling, and the equilibrium structure of CH2 a 1A1 state | [10.1063/1.457375](https://doi.org/10.1063/1.457375) | [`petek1989`](#petek1989) | literature | reference only | citation + claim |
| Structure of XeO2F2 | [10.1063/1.1679827](https://doi.org/10.1063/1.1679827) | [`peterson1973`](#peterson1973) | literature | shipped | citation + claim |
| Angular distribution parameter as a function of photon energy for some mono- and diazabenzenes and its use for orbital assignment | [10.1021/ja00351a019](https://doi.org/10.1021/ja00351a019) | [`piancastelli1983`](#piancastelli1983) | literature | shipped | citation + claim |
| Improving Small Molecule pKa Prediction Using Transfer Learning with Graph Neural Networks | <https://github.com/mayrf/pkasolver> | [`pkasolver`](#pkasolver) | software | shipped | citation |
| Estimation of molecular linear free energy relation descriptors using a group contribution approach | [10.1021/ci980339t](https://doi.org/10.1021/ci980339t) | [`platts1999`](#platts1999) | literature | **not shipped** | citation + claim |
| The Coordination Chemistry of the CF Unit in Fluorocarbons | [10.1021/cr970465g](https://doi.org/10.1021/cr970465g) | [`plenio1997`](#plenio1997) | literature | shipped | citation + claim |
| The Coordination Chemistry of Fluorine in Fluorocarbons | [10.1002/cbic.200300752](https://doi.org/10.1002/cbic.200300752) | [`plenio2004`](#plenio2004) | literature | shipped | citation + claim |
| PLIP: fully automated protein-ligand interaction profiler | [10.1093/nar/gkv315](https://doi.org/10.1093/nar/gkv315) | [`plip2015`](#plip2015) | literature | reference only | citation |
| SambVca: A Web Application for the Calculation of the Buried Volume of N-Heterocyclic Carbene Ligands | [10.1002/ejic.200801160](https://doi.org/10.1002/ejic.200801160) | [`poater2009`](#poater2009) | literature | shipped | citation |
| On the activation of PhICl2 with pyridine | [10.1039/d1cc01567b](https://doi.org/10.1039/d1cc01567b) | [`poynder2021`](#poynder2021) | literature | shipped | citation + claim |
| PSI4 1.4: Open-source software for high-throughput quantum chemistry | [10.1063/5.0006002](https://doi.org/10.1063/5.0006002) | [`psi42020`](#psi42020) | literature | shipped | citation |
| Qt for Python (PySide6). | <https://doc.qt.io/qtforpython/> | [`pyside6`](#pyside6) | software | shipped | citation |
| Vinardo: A Scoring Function Based on Autodock Vina Improves Scoring, Docking, and Virtual Screening | [10.1371/journal.pone.0155183](https://doi.org/10.1371/journal.pone.0155183) | [`quiroga2016`](#quiroga2016) | literature | shipped | citation + claim |
| Toward an Understanding of Zeolite Y as a Cracking Catalyst with the Use of Periodic Charge Equilibration | [10.1021/jp952864q](https://doi.org/10.1021/jp952864q) | [`ramachandran1996`](#ramachandran1996) | literature | **not shipped** | citation + claim |
| K. I. Ramachandran, G. Deepa & K. Namboori, Computational Chemistry and Molecular Modeling: Principles and… | [10.1007/978-3-540-77304-7](https://doi.org/10.1007/978-3-540-77304-7) | [`ramachandran2008`](#ramachandran2008) | literature | reference only | citation + claim |
| Estimation of aqueous solubility of organic compounds by using the general solubility equation | [10.1016/S0045-6535(02)00118-2](https://doi.org/10.1016/S0045-6535(02)00118-2) | [`ran2002`](#ran2002) | literature | reference only | citation |
| Vertical valence ionization potential benchmarks from equation-of-motion coupled cluster theory and QTP functionals | [10.1063/1.5084728](https://doi.org/10.1063/1.5084728) | [`ranasinghe2019`](#ranasinghe2019) | literature | shipped | citation + claim |
| Charge Equilibration for Molecular Dynamics Simulations | [10.1021/j100161a070](https://doi.org/10.1021/j100161a070) | [`rappe1991`](#rappe1991) | literature | shipped | citation + claim |
| UFF, a Full Periodic Table Force Field for Molecular Mechanics and Molecular Dynamics Simulations | [10.1021/ja00051a040](https://doi.org/10.1021/ja00051a040) | [`rappe1992`](#rappe1992) | literature | **not shipped** | citation |
| RCSB Protein Data Bank. | <https://www.rcsb.org/> | [`rcsb_pdb`](#rcsb_pdb) | dataset | shipped | citation |
| RDKit: Open-source cheminformatics. | <https://www.rdkit.org/> | [`rdkit`](#rdkit) | software | shipped | citation |
| RDKit, `rdkit.Chem.GraphDescriptors.BertzCT` -- an implementation of Bertz's index that deliberately changes… | <https://github.com/rdkit/rdkit/blob/master/rdkit/Chem/GraphDescriptors.py> | [`rdkit_bertz`](#rdkit_bertz) | software | shipped | citation + claim |
| Distributed data parallel coupled-cluster algorithm: Application to the 2-hydroxypyridine/2-pyridone tautomerism | [10.1002/jcc.540141204](https://doi.org/10.1002/jcc.540141204) | [`rendell1993`](#rendell1993) | literature | reference only | unverified |
| An efficient and near linear scaling pair natural orbital based local coupled cluster method | [10.1063/1.4773581](https://doi.org/10.1063/1.4773581) | [`riplinger2013dlpno`](#riplinger2013dlpno) | literature | reference only | citation + claim |
| Natural triple excitations in local coupled cluster calculations with pair natural orbitals | [10.1063/1.4821834](https://doi.org/10.1063/1.4821834) | [`riplinger2013triples`](#riplinger2013triples) | literature | reference only | citation + claim |
| Gas-phase molecular structures of BrF5 and IF5: information from electron diffraction and rotational constant data | [10.1039/c29710001567](https://doi.org/10.1039/c29710001567) | [`robiette1971`](#robiette1971) | literature | shipped | citation + claim |
| Intermolecular Nonbonded Contact Distances in Organic Crystal Structures: Comparison with Distances Expected from van der Waals Radii |  | [`rowland1996`](#rowland1996) | literature | shipped | citation + claim |
| On non-negativity of Fukui function indices | [10.1063/1.478792](https://doi.org/10.1063/1.478792) | [`roy1999`](#roy1999) | literature | shipped | citation + claim |
| Introduction to Active Thermochemical Tables: Several 'Key' Enthalpies of Formation Revisited | [10.1021/jp047912y](https://doi.org/10.1021/jp047912y) | [`ruscic2004`](#ruscic2004) | literature | reference only | citation |
| Active Thermochemical Tables: Sequential Bond Dissociation Enthalpies of Methane, Ethane, and Methanol and the Related Thermochemistry | [10.1021/acs.jpca.5b01346](https://doi.org/10.1021/acs.jpca.5b01346) | [`ruscic2015`](#ruscic2015) | literature | reference only | citation |
| MetFrag relaunched: incorporating strategies beyond in silico fragmentation | [10.1186/s13321-016-0115-9](https://doi.org/10.1186/s13321-016-0115-9) | [`ruttkies2016`](#ruttkies2016) | literature | reference only | citation |
| Computing Fukui functions without differentiating with respect to electron number. II. Calculation of condensed molecular Fukui functions | [10.1063/1.2736698](https://doi.org/10.1063/1.2736698) | [`sablon2007`](#sablon2007) | literature | shipped | citation + claim |
| AiZynthFinder 4.0: developments based on learnings from 3 years of industrial application | [10.1186/s13321-024-00860-x](https://doi.org/10.1186/s13321-024-00860-x) | [`saigiridharan2024aizynthfinder4`](#saigiridharan2024aizynthfinder4) | literature | reference only | citation |
| OpenChem Studio v1 salt hydrate catalog: listed water counts for two binary ion pairs (copper sulfate… |  | [`salt_hydrate_catalog`](#salt_hydrate_catalog) | dataset | shipped | citation |
| OpenChem Studio v1 salt ion catalog: named common ions as canonical SMILES for composition, not a… |  | [`salt_ion_catalog`](#salt_ion_catalog) | dataset | shipped | citation |
| A proposal for coherent nomenclature of multicomponent crystals | [10.1107/S2052520618015858](https://doi.org/10.1107/S2052520618015858) | [`salt_multicomponent_nomenclature`](#salt_multicomponent_nomenclature) | literature | shipped | citation |
| Deconstructing the catalytic, vicinal difluorination of alkenes: HF-free synthesis and structural study of p-TolIF2 | [10.1021/acs.joc.7b01671](https://doi.org/10.1021/acs.joc.7b01671) | [`sarie2017`](#sarie2017) | literature | shipped | citation + claim |
| Reversal in the Sequence of Two Highest Occupied Molecular Orbitals in the Series Thiophen, Selenophen, and Tellurophen | [10.1039/c39730000541](https://doi.org/10.1039/c39730000541) | [`schafer1973`](#schafer1973) | literature | shipped | citation + claim |
| Synthesis and Characterization of the Tetrafluoridochlorates(III) A[ClF4] (A = K, Rb, Cs) | [10.1002/ejic.202000106](https://doi.org/10.1002/ejic.202000106) | [`scheibe2020`](#scheibe2020) | literature | shipped | citation + claim |
| Optimized SQE atomic charges for peptides accessible via a web application | [10.1186/s13321-021-00528-w](https://doi.org/10.1186/s13321-021-00528-w) | [`schindler2021`](#schindler2021) | literature | reference only | citation |
| Correction to: Optimized SQE atomic charges for peptides accessible via a web application | [10.1186/s13321-021-00531-1](https://doi.org/10.1186/s13321-021-00531-1) | [`schindler2021_correction`](#schindler2021_correction) | literature | reference only | citation |
| Comments on Hydrophile-Lipophile Balance Systems |  | [`schott1989`](#schott1989) | literature | shipped | citation + claim |
| Alex's local paper archive, `D:\Xaero Stuff\Documents\Sci Downloads\`. |  | [`sci_downloads_note`](#sci_downloads_note) | reference_table | reference only | citation |
| Ab initio study of the transition states for determining the enthalpies of formation of alkyl and halogenated alkyl free radicals | [10.1039/b001350l](https://doi.org/10.1039/b001350l) | [`seetula2000`](#seetula2000) | literature | reference only | citation |
| Kinetics of the R + HBr = RH + Br (R = CH2Br, CHBrCl or CCl3) equilibrium. Thermochemistry of the CH2Br and CHBrCl radicals | [10.1039/b210787m](https://doi.org/10.1039/b210787m) | [`seetula2003`](#seetula2003) | literature | reference only | citation + claim |
| Kinetics of the R + HBr = RH + Br (CH3CHBr, CHBr2 or CDBr2) equilibrium. Thermochemistry of the CH3CHBr and CHBr2 radicals | [10.1016/j.chemphys.2008.04.008](https://doi.org/10.1016/j.chemphys.2008.04.008) | [`seetula2008`](#seetula2008) | literature | reference only | citation + claim |
| Dynamic Charge Equilibration-Morse Stretch Force Field: Application to Energetics of Pure Silica Zeolites | [10.1002/jcc.10130](https://doi.org/10.1002/jcc.10130) | [`sefcik2002`](#sefcik2002) | literature | reference only | citation + claim |
| Alkali fluorotellurates(VI) | [10.1021/ic50136a051](https://doi.org/10.1021/ic50136a051) | [`selig1974`](#selig1974) | literature | reference only | citation |
| Kinetics and mechanism for acid-catalyzed disproportionation of 2,2,6,6-tetramethylpiperidine-1-oxyl | [10.1002/poc.1439](https://doi.org/10.1002/poc.1439) | [`sen2008`](#sen2008) | literature | reference only | citation + claim |
| Reactions of Bromine Fluoride Dioxide, BrO2F, for the Generation of the Mixed-Valent Bromine Oxygen Cations Br3O4+ and Br3O6+ | [10.1002/anie.201912271](https://doi.org/10.1002/anie.201912271) | [`seppelt2019`](#seppelt2019) | literature | shipped | citation + claim |
| Synthesis of metal iodates from an energetic salt | [10.1039/d0ra02250k](https://doi.org/10.1039/d0ra02250k) | [`shancita2020`](#shancita2020) | literature | shipped | citation |
| Revised effective ionic radii and systematic studies of interatomic distances in halides and chalcogenides |  | [`shannon1976`](#shannon1976) | literature | shipped | citation + claim |
| Fireworks: The Art, Science and Technique | 0-929388-05-4 | [`shimizu1996`](#shimizu1996) | literature | shipped | citation |
| Electron Momentum Spectroscopy of pyrimidine at the benchmark ADC(3) level | [10.1016/j.cplett.2010.08.055](https://doi.org/10.1016/j.cplett.2010.08.055) | [`shojaei2010`](#shojaei2010) | literature | shipped | citation + claim |
| Environment and exposure to solvent of protein atoms. Lysozyme and insulin | [10.1016/0022-2836(73)90011-9](https://doi.org/10.1016/0022-2836(73)90011-9) | [`shrake1973`](#shrake1973) | literature | shipped | citation |
| The crystal structure of KBrF4 | [10.1107/S0365110X56001340](https://doi.org/10.1107/S0365110X56001340) | [`siegel1956`](#siegel1956) | literature | reference only | citation |
| A note on the structure of KBrF4 | [10.1107/S0365110X57001139](https://doi.org/10.1107/S0365110X57001139) | [`sly1957`](#sly1957) | literature | reference only | citation |
| Efficient Calculation of Exact Mass Isotopic Distributions | [10.1016/j.jasms.2007.05.016](https://doi.org/10.1016/j.jasms.2007.05.016) | [`snider2007`](#snider2007) | literature | reference only | citation |
| Space groups and their descriptions | [10.1107/97809553602060000922](https://doi.org/10.1107/97809553602060000922) | [`souvignier2016`](#souvignier2016) | literature | shipped | citation |
| Prediction of Hansen Solubility Parameters with a New Group-Contribution Method | [10.1007/s10765-008-0415-z](https://doi.org/10.1007/s10765-008-0415-z) | [`stefanis2008`](#stefanis2008) | literature | shipped | citation + claim |
| Estimation of Normal Boiling Points from Group Contributions | [10.1021/ci00019a016](https://doi.org/10.1021/ci00019a016) | [`stein1994`](#stein1994) | literature | shipped | citation + claim |
| A study of the valence shell electronic states of pyrimidine and pyrazine by photoabsorption spectroscopy and time-dependent density functional theory calculations | [10.1088/0953-4075/44/7/075203](https://doi.org/10.1088/0953-4075/44/7/075203) | [`stener2011`](#stener2011) | literature | shipped | citation + claim |
| Prediction of organic homolytic bond dissociation enthalpies at near chemical accuracy with sub-second computational cost | [10.1038/s41467-020-16201-z](https://doi.org/10.1038/s41467-020-16201-z) | [`stjohn2020`](#stjohn2020) | literature | reference only | citation + claim |
| Abraham model correlations for estimating solute transfer of neutral molecules into anhydrous acetic acid from water and from the gas phase | [10.1016/j.molliq.2015.08.042](https://doi.org/10.1016/j.molliq.2015.08.042) | [`stovall2015`](#stovall2015) | literature | shipped | citation + claim |
| A. Streitwieser Jr., Molecular Orbital Theory for Organic Chemists, Wiley, New York, 1961 |  | [`streitwieser1961`](#streitwieser1961) | literature | reference only | citation |
| Comparative Assessment of Scoring Functions: The CASF-2016 Update | [10.1021/acs.jcim.8b00545](https://doi.org/10.1021/acs.jcim.8b00545) | [`su2019`](#su2019) | literature | shipped | citation + claim |
| ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries | [10.1093/bioinformatics/btae416](https://doi.org/10.1093/bioinformatics/btae416) | [`swanson2024`](#swanson2024) | literature | shipped | citation |
| A computer simulation method for the calculation of equilibrium constants for the formation of physical clusters of molecules: Application to small water clusters | [10.1063/1.442716](https://doi.org/10.1063/1.442716) | [`swope1982`](#swope1982) | literature | shipped | citation + claim |
| Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug Discovery and Development | <https://tdcommons.ai/> | [`tdc_admet`](#tdc_admet) | dataset | reference only | citation |
| Crystal and molecular structure of xenon trioxide | [10.1021/ja00889a037](https://doi.org/10.1021/ja00889a037) | [`templeton1963`](#templeton1963) | literature | shipped | citation + claim |
| Influence of Protonation, Tautomeric, and Stereoisomeric States on Protein-Ligand Docking Results | [10.1021/ci800420z](https://doi.org/10.1021/ci800420z) | [`tenbrink2009`](#tenbrink2009) | literature | shipped | citation + claim |
| Chemical reactivity and selectivity using Fukui functions: basis set and population scheme dependence in the framework of B3LYP theory | [10.1007/s00214-002-0352-z](https://doi.org/10.1007/s00214-002-0352-z) | [`thanikaivelan2002`](#thanikaivelan2002) | literature | shipped | citation + claim |
| More reliable partial atomic charges when using diffuse basis sets | [10.1039/B206369G](https://doi.org/10.1039/B206369G) | [`thompson2002`](#thompson2002) | literature | reference only | citation |
| 3Dmol.js, the WebGL molecular viewer bundled as `resources/viewer3d/3Dmol-min.js`. | <https://3dmol.csb.pitt.edu/> | [`threedmol`](#threedmol) | software | shipped | citation |
| Steric effects of phosphorus ligands in organometallic chemistry and homogeneous catalysis | [10.1021/cr60307a002](https://doi.org/10.1021/cr60307a002) | [`tolman1977`](#tolman1977) | literature | shipped | citation |
| Models Matter: the impact of single-step retrosynthesis on synthesis planning | [10.1039/D3DD00252G](https://doi.org/10.1039/D3DD00252G) | [`torrenperaire2024`](#torrenperaire2024) | literature | reference only | citation + claim |
| Open3DALIGN: an open-source software aimed at unsupervised ligand alignment | [10.1007/s10822-011-9462-9](https://doi.org/10.1007/s10822-011-9462-9) | [`tosco2011`](#tosco2011) | literature | shipped | citation + claim |
| Bringing the MMFF force field to the RDKit: implementation and validation | [10.1186/s13321-014-0037-3](https://doi.org/10.1186/s13321-014-0037-3) | [`tosco2014`](#tosco2014) | literature | reference only | citation |
| Theoretical investigation of photoelectron spectra of furan, pyrrole, thiophene, and selenole [sic] | [10.1007/s10593-008-0159-5](https://doi.org/10.1007/s10593-008-0159-5) | [`trofimov2008`](#trofimov2008) | literature | shipped | citation + claim |
| Ionization of pyridine: Interplay of orbital relaxation and electron correlation | [10.1063/1.4986405](https://doi.org/10.1063/1.4986405) | [`trofimov2017`](#trofimov2017) | literature | shipped | citation + claim |
| AutoDock Vina: Improving the Speed and Accuracy of Docking with a New Scoring Function, Efficient Optimization, and Multithreading | [10.1002/jcc.21334](https://doi.org/10.1002/jcc.21334) | [`trott_olson2010`](#trott_olson2010) | literature | shipped | citation + claim |
| Correlated ab initio study of nucleic acid bases and their tautomers in the gas phase, in a microhydrated environment and in aqueous solution. Part 1. Cytosine | [10.1039/b202156k](https://doi.org/10.1039/b202156k) | [`trygubenko2002`](#trygubenko2002) | literature | shipped | citation + claim |
| An Appraisal of Methods for Estimating Self-Reaction Hazards |  | [`tsang1974`](#tsang1974) | literature | shipped | citation + claim |
| The deferral of a bare "steric index" -- PARTLY OVERTURNED. See [source:cao2004]. |  | [`tsei`](#tsei) | reference_table | reference only | citation |
| Computer "Experiments" on Classical Fluids. I. Thermodynamical Properties of Lennard-Jones Molecules | [10.1103/PhysRev.159.98](https://doi.org/10.1103/PhysRev.159.98) | [`verlet1967`](#verlet1967) | literature | shipped | citation + claim |
| The electronegativity equalization method and the split charge equilibration applied to organic systems: Parametrization, validation, and comparison | [10.1063/1.3187034](https://doi.org/10.1063/1.3187034) | [`verstraelen2009`](#verstraelen2009) | literature | reference only | citation + claim |
| The Significance of Parameters in Charge Equilibration Models | [10.1021/ct200006e](https://doi.org/10.1021/ct200006e) | [`verstraelen2011`](#verstraelen2011) | literature | reference only | citation + claim |
| ACKS2: Atom-condensed Kohn-Sham DFT approximated to second order | [10.1063/1.4791569](https://doi.org/10.1063/1.4791569) | [`verstraelen2013`](#verstraelen2013) | literature | reference only | citation + claim |
| Calculating bond dissociation energies of X-H (X = C, N, O, S) bonds of aromatic systems via density functional theory: a detailed comparison of methods | [10.1098/rsos.220177](https://doi.org/10.1098/rsos.220177) | [`vo2022`](#vo2022) | literature | reference only | citation + claim |
| The ECW Model |  | [`vogel_drago1996`](#vogel_drago1996) | literature | shipped | citation + claim |
| Structure Data of Free Polyatomic Molecules | [10.1007/978-3-030-29430-4](https://doi.org/10.1007/978-3-030-29430-4) | [`vogt2019`](#vogt2019) | literature | **not shipped** | citation |
| Measuring local pH at interfaces from molecular tumbling: a concept for designing EPR-active pH-sensitive labels and probes | [10.1039/d4ob00167b](https://doi.org/10.1039/d4ob00167b) | [`voinov2024`](#voinov2024) | literature | reference only | citation + claim |
| New Analytical Scattering-Factor Functions for Free Atoms and Ions | [10.1107/S0108767394013292](https://doi.org/10.1107/S0108767394013292) | [`waasmaier1995`](#waasmaier1995) | literature | shipped | citation + claim |
| Moving beyond Rules: The Development of a Central Nervous System Multiparameter Optimization (CNS MPO) Approach To Enable Alignment of Druglike Properties | [10.1021/cn100008c](https://doi.org/10.1021/cn100008c) | [`wager2010`](#wager2010) | literature | shipped | citation |
| A comparative study to predict regioselectivity, electrophilicity and nucleophilicity with Fukui function and Hirshfeld charge | [10.1007/s00214-019-2515-1](https://doi.org/10.1007/s00214-019-2515-1) | [`wang2019`](#wang2019) | literature | shipped | citation + claim |
| CFM-ID 4.0: More Accurate ESI-MS/MS Spectral Prediction and Compound Identification | [10.1021/acs.analchem.1c01465](https://doi.org/10.1021/acs.analchem.1c01465) | [`wang2021`](#wang2021) | literature | reference only | citation |
| Beyond the Ground State: Predicting Electron Ionization Mass Spectra Using Excited-State Molecular Dynamics | [10.1021/acs.jcim.2c00597](https://doi.org/10.1021/acs.jcim.2c00597) | [`wang2022`](#wang2022) | literature | reference only | citation |
| A high density and low sensitivity carrier explosive promising to replace TNT: 3-Bromo-5-fluoro-2,4,6-trinitroanisole | [10.1016/j.enmf.2024.06.003](https://doi.org/10.1016/j.enmf.2024.06.003) | [`wang2024`](#wang2024) | literature | shipped | citation + claim |
| Thermochemistry of Proton-Coupled Electron Transfer Reagents and its Implications | [10.1021/cr100085k](https://doi.org/10.1021/cr100085k) | [`warren2010`](#warren2010) | literature | reference only | citation |
| Uber die Reaktionen von Phosphaniminatokomplexen des Niobs, Molybdans und Wolframs mit Natriumfluorid. Die Kristallstrukturen von [PPh2NH2]Cl und PPh3F2 | [10.1002/zaac.19916020102](https://doi.org/10.1002/zaac.19916020102) | [`weller1991`](#weller1991) | literature | shipped | citation + claim |
| Charge Equilibration Based on Atomic Ionization in Metal-Organic Frameworks | [10.1021/jp510415h](https://doi.org/10.1021/jp510415h) | [`wells2014`](#wells2014) | literature | reference only | citation |
| Empirical Correlations between Thermodynamic Properties and Intermolecular Forces | [10.1021/ja00123a001](https://doi.org/10.1021/ja00123a001) | [`westwell1995`](#westwell1995) | literature | **not shipped** | citation |
| Microwave spectrum of bromine pentafluoride | [10.1039/tf9716702505](https://doi.org/10.1039/tf9716702505) | [`whittle1971`](#whittle1971) | literature | reference only | citation |
| Prediction of Physicochemical Parameters by Atomic Contributions | [10.1021/ci990307l](https://doi.org/10.1021/ci990307l) | [`wildman1999`](#wildman1999) | literature | shipped | citation |
| Synthesis and Electrochemistry of Copper(I) Complexes with Weakly Basic, Fluorinated, and Multicyclic Arenes | [10.1002/chem.202501134](https://doi.org/10.1002/chem.202501134) | [`willrett2025`](#willrett2025) | literature | reference only | citation + claim |
| Towards rapid computational screening of metal-organic frameworks for carbon dioxide capture: Calculation of framework charges via charge equilibration | [10.1016/j.cej.2010.10.035](https://doi.org/10.1016/j.cej.2010.10.035) | [`wilmer2011`](#wilmer2011) | literature | reference only | citation |
| An Extended Charge Equilibration Method | [10.1021/jz3008485](https://doi.org/10.1021/jz3008485) | [`wilmer2012`](#wilmer2012) | literature | shipped | citation + claim |
| Correction to 'An Extended Charge Equilibration Method' | [10.1021/jz301439a](https://doi.org/10.1021/jz301439a) | [`wilmer2012_correction`](#wilmer2012_correction) | literature | reference only | citation |
| Near ultraviolet photolysis of methanethiol studied by H atom photofragment translational spectroscopy | [10.1063/1.468248](https://doi.org/10.1063/1.468248) | [`wilson1994`](#wilson1994) | literature | reference only | citation + claim |
| Ultraviolet photodissociation of methanethiol (CH3SH): revealing an S(1D) atom elimination channel | [10.1039/D5SC04716A](https://doi.org/10.1039/D5SC04716A) | [`wu2025`](#wu2025) | literature | reference only | citation + claim |
| Aqueous Solubility: Methods of Estimation for Organic Compounds | 978-0-8247-8615-1 | [`yalkowsky_banerjee1992`](#yalkowsky_banerjee1992) | dataset | shipped | citation |
| Diode laser study of the nu2 band of the methyl radical | [10.1063/1.441991](https://doi.org/10.1063/1.441991) | [`yamada1981`](#yamada1981) | literature | reference only | citation + claim |
| Straightforward syntheses of hypervalent iodine(III) reagents mediated by Selectfluor | [10.1021/ol051446t](https://doi.org/10.1021/ol051446t) | [`ye2005`](#ye2005) | literature | shipped | citation + claim |
| Density-Corrected Density Functional Theory for Open Shells: How to Deal with Spin Contamination | [10.1021/acs.jpclett.3c02017](https://doi.org/10.1021/acs.jpclett.3c02017) | [`yu2023`](#yu2023) | literature | reference only | citation |
| PaRoutes 2.0 and USPTO-based models | [10.5281/zenodo.7341155](https://doi.org/10.5281/zenodo.7341155) | [`zenodo7341155`](#zenodo7341155) | dataset | reference only | citation + claim |
| USPTO-based ONNX models | [10.5281/zenodo.7797465](https://doi.org/10.5281/zenodo.7797465) | [`zenodo7797465`](#zenodo7797465) | dataset | reference only | citation + claim |
| Guanidine-thermite igniter composition for use in gas generators | <https://patents.google.com/patent/US6599380B2/en> | [`zeuner2003`](#zeuner2003) | literature | shipped | citation + claim |
| Preparation and Structures of Salts with the Anions of IF2-, ClF4-, IF4-, TeF7-, and AsF4- | [10.1002/zaac.19976230178](https://doi.org/10.1002/zaac.19976230178) | [`zhang1997`](#zhang1997) | literature | shipped | citation + claim |
| Self-Consistent Charge Equilibration Method and Its Application to Au13Nan (n = 1, 10) Clusters | [10.1021/jp8063273](https://doi.org/10.1021/jp8063273) | [`zhang2009`](#zhang2009) | literature | reference only | citation |
| Fast calculation of van der Waals volume as a sum of atomic and bond contributions and its application to drug compounds | [10.1021/jo034808o](https://doi.org/10.1021/jo034808o) | [`zhao2003`](#zhao2003) | literature | reference only | citation + claim |
| The M06 suite of density functionals for main group thermochemistry, thermochemical kinetics, noncovalent interactions, excited states, and transition elements: two new functionals and systematic testing of four M06-class functionals and 12 other functionals | [10.1007/s00214-007-0310-x](https://doi.org/10.1007/s00214-007-0310-x) | [`zhao2008`](#zhao2008) | literature | reference only | citation + claim |
| CheckMyMetal: a macromolecular metal-binding validation tool | [10.1107/S2059798317001061](https://doi.org/10.1107/S2059798317001061) | [`zheng2017`](#zheng2017) | literature | shipped | citation + claim |
| Fundamental properties of TEMPO-based catholytes for aqueous redox flow batteries: effects of substituent groups and electrolytes on electrochemical properties, solubilities and battery performance | [10.1039/d0ra03424j](https://doi.org/10.1039/d0ra03424j) | [`zhou2020`](#zhou2020) | literature | shipped | citation + claim |
| Rapid Approximate Subset-Based Spectra Prediction for Electron Ionization-Mass Spectrometry | [10.1021/acs.analchem.2c02093](https://doi.org/10.1021/acs.analchem.2c02093) | [`zhu2023`](#zhu2023) | literature | reference only | citation |
| Molecular recognition of morphine and fentanyl by the human mu-opioid receptor | [10.1016/j.cell.2022.09.041](https://doi.org/10.1016/j.cell.2022.09.041) | [`zhuang2022`](#zhuang2022) | literature | shipped | citation + claim |

## Primary literature

### allen2016 — Computational prediction of electron ionization mass spectra to assist in GC-MS compound identification

<a id="allen2016"></a>

> F. Allen, A. Pon, R. Greiner & D. S. Wishart, 'Computational prediction of electron ionization mass spectra to assist in GC-MS compound identification', Anal. Chem. (2016).

| | |
| --- | --- |
| Identifier | [10.1021/acs.analchem.6b01622](https://doi.org/10.1021/acs.analchem.6b01622) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `allen2016.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** CFM-EI: THE METHOD AN EI GATE WOULD BE MEASURED AGAINST. It is the
directly applicable thing -- forward prediction of electron-ionization
spectra from a structure, which is exactly what this application does not
do and says it does not do.

The copy held is the "Just Accepted Manuscript" version, which its own
first page states is peer-reviewed and not the version of record. Recorded
rather than glossed, for the reason three other pre-publication copies in
this registry are.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### wang2022 — Beyond the Ground State: Predicting Electron Ionization Mass Spectra Using Excited-State Molecular Dynamics

<a id="wang2022"></a>

> S. Wang, T. Kind, P. L. Bremer, D. J. Tantillo & O. Fiehn, 'Beyond the Ground State: Predicting Electron Ionization Mass Spectra Using Excited-State Molecular Dynamics', J. Chem. Inf. Model. 2022, 62, pp. 4403-4410.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.2c00597](https://doi.org/10.1021/acs.jcim.2c00597) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `wang2022.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** **THE ARGUMENT THAT EI PREDICTION IS PHYSICS AND NOT BOND-CUTTING**, which
is why the roadmap gate is written the way it is. This predicts 70 eV
spectra with excited-state molecular dynamics, deciding the contribution of
electronic states from ionization cross sections -- and reports that the
excited-state corrections recover fragmentation reactions BOTH ground-state
methods missed entirely.

A plausible set of cleavage rules would produce a plausible spectrum and
would not be this. Anybody tempted to ship the quick version should read
the paragraph about true-positive ion counts first.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### zhu2023 — Rapid Approximate Subset-Based Spectra Prediction for Electron Ionization-Mass Spectrometry

<a id="zhu2023"></a>

> R. L. Zhu & E. Jonas, 'Rapid Approximate Subset-Based Spectra Prediction for Electron Ionization-Mass Spectrometry', Anal. Chem. 2023, 95, pp. 2653-2663.

| | |
| --- | --- |
| Identifier | [10.1021/acs.analchem.2c02093](https://doi.org/10.1021/acs.analchem.2c02093) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `Rapid-Approximate-Subset-Based-Spectra-Prediction-for-Electron-Ionization-Mass-Spectrometry.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** **THE KEY SAYS 2023 AND A RECOMMENDATION SAID 2022.** Its DOI carries `2c`,
which is an ACS submission-year code and not a publication year; the paper's
own citation line reads "Anal. Chem. 2023, 95, 2653-2663". The second such
correction in this batch -- `alves2014` is the other -- and the same lesson
each time: the paper decides, never the DOI and never the filename.

Substance: a third EI forward-prediction approach (RASSP), combining
substructure enumeration with deep learning and evaluated against the NIST
2017 library. Useful to the gate as the benchmark vocabulary -- weighted
Stein dot product and top-10 database lookup recall are the numbers an EI
predictor here would have to report.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### allen2014 — CFM-ID: a web server for annotation, spectrum prediction and metabolite identification from tandem mass spectra

<a id="allen2014"></a>

> F. Allen, A. Pon, M. Wilson, R. Greiner & D. Wishart, 'CFM-ID: a web server for annotation, spectrum prediction and metabolite identification from tandem mass spectra', Nucleic Acids Research, 2014, Vol. 42, Web Server issue, pp. W94-W99.

| | |
| --- | --- |
| Identifier | [10.1093/nar/gku436](https://doi.org/10.1093/nar/gku436) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `allen2014.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** COMPETITIVE FRAGMENTATION MODELING, for the MS/MS gate rather than the EI
one. Its three tasks -- annotate the peaks of a known structure, predict a
spectrum, rank candidates for an observed one -- are the shape a tandem
feature would take, and none of them is reachable from the isotope
arithmetic this application ships.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### wang2021 — CFM-ID 4.0: More Accurate ESI-MS/MS Spectral Prediction and Compound Identification

<a id="wang2021"></a>

> F. Wang, J. Liigand, S. Tian, D. Arndt, R. Greiner & D. S. Wishart, 'CFM-ID 4.0: More Accurate ESI-MS/MS Spectral Prediction and Compound Identification', Anal. Chem. 2021, 93, pp. 11692-11700.

| | |
| --- | --- |
| Identifier | [10.1021/acs.analchem.1c01465](https://doi.org/10.1021/acs.analchem.1c01465) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `wang2021.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** The current CFM-ID, and the one an MS/MS gate would actually be held
against. Worth having beside `allen2014` rather than instead of it: the
2014 paper is the method's statement and this is where it stands now.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### ruttkies2016 — MetFrag relaunched: incorporating strategies beyond in silico fragmentation

<a id="ruttkies2016"></a>

> C. Ruttkies, E. L. Schymanski, S. Wolf, J. Hollender & S. Neumann, 'MetFrag relaunched: incorporating strategies beyond in silico fragmentation', J. Cheminform. (2016) 8:3.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-016-0115-9](https://doi.org/10.1186/s13321-016-0115-9) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `ruttkies2016.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** **AN ARCHITECTURAL CONTRAST, NOT AN EI JUSTIFICATION.** MetFrag does in
silico fragmentation and then combines it with everything else available --
reference and patent information, suspect lists, retention times -- which is
a different design from predicting a spectrum and comparing it. Recorded
under the MS/MS gate for that contrast; citing it as evidence that an EI
simulator is buildable would be reading it as something it is not.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### bremer2022 — How Well Can We Predict Mass Spectra from Structures? Benchmarking Competitive Fragmentation Modeling for Metabolite Identification on Untrained Tandem Mass Spectra

<a id="bremer2022"></a>

> P. L. Bremer, A. Vaniya, T. Kind, S. Wang & O. Fiehn, 'How Well Can We Predict Mass Spectra from Structures? Benchmarking Competitive Fragmentation Modeling for Metabolite Identification on Untrained Tandem Mass Spectra', J. Chem. Inf. Model. 2022, 62, pp. 4049-4056.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.2c00936](https://doi.org/10.1021/acs.jcim.2c00936) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `bremer2022.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** **THE PAPER THE GATE'S WORDING COMES FROM.** Its title asks the question --
how well can we predict mass spectra from structures -- and its subject is
evaluation on UNTRAINED spectra, which is precisely the difference between
a validated predictor and one that reproduces what it was fitted to.

That is why the EI and MS/MS gates in `docs/ROADMAP.md` demand held-out
evaluation on untrained compounds rather than a validation corpus alone. It
aligns exactly with this project's standing rule that plausible output is
not validation.

**A ROADMAP REFERENCE, AND NOTHING HERE IMPLEMENTS IT.** `status` is
`reference_only` and `verification` is `citation`: the entry says the
reference is right, not that any number in this application came from it.
Registered because `docs/ROADMAP.md` names the paper as part of a gate's
evidence requirement, and this project's DOI backstop treats a DOI cited
in the tree with no registry row as a citation that bypassed the registry.

Every field is off the PDF's own first page.

### dittwald2014 — BRAIN 2.0: Time and Memory Complexity Improvements in the Algorithm for Calculating the Isotope Distribution

<a id="dittwald2014"></a>

> P. Dittwald & D. Valkenborg, 'BRAIN 2.0: Time and Memory Complexity Improvements in the Algorithm for Calculating the Isotope Distribution', J. Am. Soc. Mass Spectrom. (2014).

| | |
| --- | --- |
| Identifier | [10.1007/s13361-013-0796-5](https://doi.org/10.1007/s13361-013-0796-5) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `dittwald2014.pdf` (not checked) |
| Used by | `src/openchem/chem/mass_spectrum.py` |

**Why it is reference only.** METHOD CONTEXT FOR THE ISOTOPE ENGINE, AND NOT ITS ORACLE. `citation`
rather than `citation_and_claim` deliberately: no number this project
ships comes from this paper. The envelope is convolved from RDKit's own
abundance table and checked against binomial expansions of that same
table, so the acceptance oracles are arithmetic rather than a value read
off a page.

What it IS here for is the lineage of the aggregated-distribution
approach and the complexity question behind it -- this is the algorithm
that improves on the classic polynomial method's time and memory cost.
The engine here does the naive convolution with a pruning threshold,
which is fine at the sizes a drawn molecule reaches and is exactly what
this paper's abstract describes scaling quadratically. If a future
version needs to compute a protein's envelope, this is where to start
rather than re-deriving it.

Every field above is off the PDF's own first page. The journal line reads
2014 while the DOI carries 2013, which is the ordinary online-first split.

### alves2014 — Molecular Isotopic Distribution Analysis (MIDAs) with Adjustable Mass Accuracy

<a id="alves2014"></a>

> G. Alves, A. Y. Ogurtsov & Y.-K. Yu, 'Molecular Isotopic Distribution Analysis (MIDAs) with Adjustable Mass Accuracy', J. Am. Soc. Mass Spectrom. (2014) 25, pp. 57-70.

| | |
| --- | --- |
| Identifier | [10.1007/s13361-013-0733-7](https://doi.org/10.1007/s13361-013-0733-7) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `alves2013.pdf` (not checked) |
| Used by | `src/openchem/chem/mass_spectrum.py` |

**Why it is reference only.** **THE KEY SAYS 2014 AND THE FILE SAYS 2013, AND THE PAPER DECIDES.** The
local filename is `alves2013.pdf`; the journal line on its own first page
reads "J. Am. Soc. Mass Spectrom. (2014) 25:57Y70", and the DOI carries
2013 because it was published online in November 2013. The ordinary
online-first split -- recorded here rather than left for somebody to
"correct" the key back to the filename, and exactly why this project's
rule is that the citation comes off the paper and never off the locator.

METHOD CONTEXT, NOT AN ORACLE, for the reason `dittwald2014` gives. Its
relevance is the ADJUSTABLE ACCURACY axis: it implements both a
polynomial and a Fourier-transform algorithm with a tunable accuracy, and
benchmarks eight other packages on coarse- and fine-grained
distributions. This engine has one accuracy knob -- the pruning threshold
-- and if that ever stops being enough, this paper is the survey of what
the alternatives cost.

### snider2007 — Efficient Calculation of Exact Mass Isotopic Distributions

<a id="snider2007"></a>

> R. K. Snider, 'Efficient Calculation of Exact Mass Isotopic Distributions', J. Am. Soc. Mass Spectrom. 2007, 18, pp. 1511-1515.

| | |
| --- | --- |
| Identifier | [10.1016/j.jasms.2007.05.016](https://doi.org/10.1016/j.jasms.2007.05.016) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `snider2007.pdf` (not checked) |
| Used by | `src/openchem/chem/mass_spectrum.py` |

**Why it is reference only.** **THE PAPER THAT DESCRIBES THE TRADE THIS ENGINE MAKES.** Its
introduction states the pruning problem in the terms this module's
docstring had to reach independently: polynomial methods "rely on pruning
to reduce the complexity", the strategies "use a threshold to eliminate
permutations whose contribution falls below some preset value", and this
"creates errors in the isotopic distribution profile since a significant
number of terms are eliminated".

That is why `prune_threshold` is a declared parameter recorded in
provenance, why the summary values are computed BEFORE pruning, and why
`threshold = 0` is called the unpruned theoretical distribution rather
than "exact". The paper is the reason to keep those three rules rather
than the source of any number here.

It also names the fine-structure problem: the number of exact masses
grows exponentially with molecular size, so isoDalton keeps only the most
probable. This engine collapses isotopologues into nominal bins instead
and therefore CANNOT say whether a peak is 81Br or 13C + 79Br -- see the
roadmap's fine-structure entry, where this paper and `ipsen2014` are the
references.

### ipsen2014 — Efficient Calculation of Exact Fine Structure Isotope Patterns via the Multidimensional Fourier Transform

<a id="ipsen2014"></a>

> A. Ipsen, 'Efficient Calculation of Exact Fine Structure Isotope Patterns via the Multidimensional Fourier Transform', Anal. Chem. 2014, 86, pp. 5316-5322.

| | |
| --- | --- |
| Identifier | [10.1021/ac500108n](https://doi.org/10.1021/ac500108n) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `ipsen2014.pdf` (not checked) |
| Used by | `docs/ROADMAP.md` |

**Why it is reference only.** A ROADMAP REFERENCE, FOR SOMETHING THIS PROJECT DOES NOT DO. The engine
here computes a NOMINAL envelope: isotopologues sharing a mass-number
shift are collapsed into one bin, so a peak knows its shift and not its
composition. This paper is about the opposite -- calculating the exact
sets of masses and abundances that constitute the fine isotope pattern,
which is what a peak would need to answer "am I 81Br or 13C + 79Br".

Recorded now rather than when that work starts, because the roadmap entry
naming the gap is written now and a gap with no route out of it reads as
an oversight rather than a decision.

### claesen2023 — The isotope distribution: A rose with thorns

<a id="claesen2023"></a>

> J. Claesen, A. Rockwood, M. Gorshkov & D. Valkenborg, 'The isotope distribution: A rose with thorns', Mass Spectrometry Reviews (2023).

| | |
| --- | --- |
| Identifier | [10.1002/mas.21820](https://doi.org/10.1002/mas.21820) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-08 |
| Local copy | `Mass Spectrometry Reviews - 2023 - Claesen - The isotope distribution A rose with thorns.pdf` (not checked) |
| Used by | `src/openchem/chem/mass_spectrum.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

**Why it is reference only.** **THE SOURCE FOR THE CAPTION'S SECOND SENTENCE.** A calculated envelope
is not what an instrument records, and this review is the modern account
of why: ion sampling, ion-ion interactions, detector response,
centroiding and related processing all move a measured distribution away
from the theoretical one. That distinction is what `SpectrumBasis` exists
to carry and what the chart's caption says in words -- so this is the one
of the five whose content reaches a user-facing string.

**THE YEAR IS RECORDED AS THE PDF STATES IT, WHICH IS NOT THE ONLY YEAR
THIS PAPER HAS.** Its own first page reads "Received: 2 June 2022 |
Revised: 3 October 2022 | Accepted: 21 October 2022" and its copyright
line reads "(c) 2023 The Authors. Mass Spectrometry Reviews published by
John Wiley"; the version of record has since been assigned to a 2025
issue. A recommendation that reached this project cited it as 2025. The
copy we hold says 2023 and that is what is recorded, with the ambiguity
written down rather than resolved from memory.

METHOD CONTEXT, like the other four: no number here comes from it.

### waasmaier1995 — New Analytical Scattering-Factor Functions for Free Atoms and Ions

<a id="waasmaier1995"></a>

> D. Waasmaier & A. Kirfel, 'New Analytical Scattering-Factor Functions for Free Atoms and Ions', Acta Crystallographica A51, 1995, pp. 416-431.

| | |
| --- | --- |
| Identifier | [10.1107/S0108767394013292](https://doi.org/10.1107/S0108767394013292) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-07 |
| Local copy | `waasmaier1995.pdf` (not checked) |
| Used by | `src/openchem/chem/data/atomic_scattering_factors.json`, `src/openchem/chem/powder_xrd.py`, `tools/build_scattering_factors.py` |

### coppens2006 — The structure factor

<a id="coppens2006"></a>

> P. Coppens, 'The structure factor', International Tables for Crystallography Volume B, ch. 1.2, 2006, pp. 10-24.

| | |
| --- | --- |
| Identifier | International Tables for Crystallography (2006). Vol. B, Chapter 1.2, pp. 10-24 |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `coppens2006.pdf` (not checked) |

**Why it is not shipped.** The structure-factor FORMALISM an intensity calculation would rest on.
Read, and not implemented: `chem/powder_xrd.py` computes no structure
factor, because the scattering factors it would need are refused -- see
`waasmaier1995`.

DELIBERATELY NOT CITED AS BACKING THE SYSTEMATIC-ABSENCE RULE, which
this project does ship. That rule was derived from the invariance of a
reflection under a symmetry operation and verified against the
F-centring parity rule; searching this chapter finds no occurrence of
"systematic", "absence" or "extinction condition", so citing it would
be the "a citation-level entry does not authorize an implementation
merely because its title matches" trap. Reflection conditions are Vol. A
material, not Vol. B.

Citation read off the file's own header line on page 1.

### brown2006 — Intensity of diffracted intensities

<a id="brown2006"></a>

> P. J. Brown, A. G. Fox, E. N. Maslen, M. A. O'Keefe & B. T. M. Willis, 'Intensity of diffracted intensities', International Tables for Crystallography Volume C, sec. 6.1.1, 2006, pp. 554-590.

| | |
| --- | --- |
| Identifier | International Tables for Crystallography (2006). Vol. C, Section 6.1.1, pp. 554-590 |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `brown2006.pdf` (not checked) |

**Why it is not shipped.** Where diffracted INTENSITY is defined -- the Lorentz-polarization and
Debye-Waller terms a powder pattern's heights would carry. Read, and not
implemented, for the reason `waasmaier1995` records: without trustworthy
scattering factors there is nothing for these terms to multiply.

The title reads oddly and is printed exactly so on the page.

ITS TEXT LAYER IS UNUSABLE -- page 1 extracts as whitespace and stray
punctuation -- so the citation, the section number and the author list
were read from a 350 dpi RENDER of the page rather than from the text.
No DOI is printed in the file.

### pdg2024 — Review of Particle Physics

<a id="pdg2024"></a>

> S. Navas et al. (Particle Data Group), 'Review of Particle Physics', Physical Review D 110, 030001, 2024.

| | |
| --- | --- |
| Identifier | [10.1103/PhysRevD.110.030001](https://doi.org/10.1103/PhysRevD.110.030001) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-27 |
| Used by | `src/openchem/domain/particle.py`, `src/openchem/ui/dialogs/particle_dialog.py` |

THE AUTHORITY FOR EVERY MEASURED NUMBER IN THE PARTICLE EDITOR, and for
the quantum-number CONVENTIONS the arithmetic rests on.

`citation_and_claim` rather than `citation`, because the numbers this
project uses were read out of the 2024 summary tables themselves rather
than recalled. There is no local copy in `Sci Downloads`, so the tables
were fetched from the PDG's own site -- they are free -- and read with
pymupdf. Every page of the fetched PDF carries the citation line above
verbatim, which is where it comes from.

WHAT WAS READ, AND THE CROSS-CHECK. Masses and mean lives for the
spin-1/2 baryon octet, Omega minus, the charged pions and the charged
kaons. Each agreed with an independent expectation before being written
down -- proton 938.27208816 MeV, neutron 939.5654205 MeV and 878.4 s,
Lambda 1115.683 MeV, Sigma+ 1189.37, Sigma0 1192.642, Sigma- 1197.449,
Xi0 1314.86, Xi- 1321.71, Omega- 1672.45, pi+ 139.57039, K+ 493.677.
Two routes agreeing is what makes the transcription checkable; the
source supplies the value and the expectation only screens for a
transcription failure.

THE SIGN CONVENTIONS CAME FROM THE SOURCE'S OWN SECTION HEADERS, which
is the part most easily got wrong from memory:

    Lambda BARYONS (S = -1, I = 0)   above   Lambda0 = uds
    Xi BARYONS     (S = -2, I = 1/2) above   Xi0 = uss, Xi- = dss
    Omega BARYONS  (S = -3, I = 0)   above   Omega- = sss

...which is the strange quark carrying S = -1, and it is asserted in
`test_particle.py` by name because it is the classic trap.

AND THE REFUSAL IS THE SOURCE'S POSITION TOO. The light-unflavoured
meson section is headed "for I = 1 (pi, b, rho, a): ud, (uu-dd)/sqrt(2),
du; for I = 0 (eta, eta', h, h', omega, phi, f, f'): c1(uu + dd) +
c2(ss)". So pi0 is a superposition rather than a quark-antiquark pair,
and the editor declines to name any quark-plus-own-antiquark composition
on the PDG's own authority rather than on a judgement of ours.

NOT A MIRROR OF THE TABLES. Thirteen states are carried, chosen because
the summary tables print their quark content unambiguously beside the
name. Nothing here should be read as a claim about states that are
absent.

### souvignier2016 — Space groups and their descriptions

<a id="souvignier2016"></a>

> B. Souvignier, H. Wondratschek, M. I. Aroyo, G. Chapuis & A. M. Glazer, 'Space groups and their descriptions', International Tables for Crystallography Volume A, ch. 1.4, 2016, pp. 42-74.

| | |
| --- | --- |
| Identifier | [10.1107/97809553602060000922](https://doi.org/10.1107/97809553602060000922) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `souvignier2016.pdf` (not checked) |
| Used by | `tools/build_space_groups.py`, `src/openchem/chem/data/space_groups.json`, `src/openchem/chem/space_groups.py` |

The AUTHORITY for what a space group is and how its settings are named.
Confirmed from page 1 with pymupdf: "1.4. Space groups and their
descriptions -- B. Souvignier, H. Wondratschek, M. I. Aroyo, G. Chapuis and
A. M. Glazer".

**`citation` AND NOT `citation_and_claim`, deliberately.** The shipped
operations are not checked against this chapter's tables -- they are
checked by CLOSURE UNDER COMPOSITION, which is mathematics rather than a
lookup and is non-circular in a way comparing counts against a list
derived from the same source would not be. Claiming the stronger value
would assert a page-by-page comparison that was not made.

The operations themselves come from Open Babel's `space-groups.txt`, which
is a data DEPENDENCY rather than the scientific authority -- the same
distinction the TSEI radii were held to.

### hall1981 — Space-Group Notation with an Explicit Origin

<a id="hall1981"></a>

> S. R. Hall, 'Space-Group Notation with an Explicit Origin', Acta Cryst. 1981, A37, 517-525.

| | |
| --- | --- |
| Identifier | [10.1107/S0567739481001228](https://doi.org/10.1107/S0567739481001228) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `hall1981.pdf` (not checked) |
| Used by | `src/openchem/chem/space_groups.py`, `src/openchem/chem/data/space_groups.json` |

Hall notation, which is what pins a SETTING rather than merely a space
group -- 13 IT numbers carry settings whose operation counts differ, so the
number alone does not identify the operations and `SpaceGroupSetting`
carries the Hall symbol for that reason.

Confirmed from the PDF's own first page: "Acta Cryst. (1981). A37, 517-525
-- Space-Group Notation with an Explicit Origin -- BY S. R. HALL". The DOI
is NOT present anywhere in the file, which is ordinary for a paper typeset
long before DOIs existed -- so the volume/page line is what identifies it,
and the DOI recorded here comes from the publisher rather than the file.

### mayo1990 — DREIDING: A Generic Force Field for Molecular Simulations

<a id="mayo1990"></a>

> S. L. Mayo, B. D. Olafson & W. A. Goddard III, 'DREIDING: A Generic Force Field for Molecular Simulations', J. Phys. Chem. 1990, 94, 8897-8909.

| | |
| --- | --- |
| Identifier | J. Phys. Chem. 1990, 94, 8897-8909 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `mayo1990.pdf` (not checked) |
| Used by | `src/openchem/chem/dreiding/parameters.py`, `src/openchem/chem/dreiding/energy.py`, `src/openchem/chem/dreiding/typer.py`, `docs/DREIDING_ASSESSMENT.md` |

Read from the PDF with pymupdf; all eight published torsion barriers are
reproduced, which is what `tests/test_dreiding_barriers.py` asserts. The
PDF's text layer corrupts the atom-type labels the parameters key on
(`C_3`, `C_R`), so those were read from the rendered page.

This project asserted for months that DREIDING was simply unavailable.
That was the absence of a finding rather than one -- see
[source:sci_downloads_note].

### shannon1976 — Revised effective ionic radii and systematic studies of interatomic distances in halides and chalcogenides

<a id="shannon1976"></a>

> R. D. Shannon, 'Revised effective ionic radii and systematic studies of interatomic distances in halides and chalcogenides', Acta Cryst. 1976, A32, 751-767, Table 1.

| | |
| --- | --- |
| Identifier | Acta Cryst. 1976, A32, 751-767 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `shannon1976.pdf` (not checked) |
| Used by | `src/openchem/chem/data/ionic_radii.json`, `src/openchem/chem/lattice_energy.py` |

The shipped column is `IR` (effective ionic radius), NOT the adjacent `CR`
(crystal radius). The two differ by 0.14 A and the SIGN of that offset
flips between cations and anions, so reading the wrong column is not a
constant error and a spot-check cannot catch the transposition. Every
entry is six-coordinate, which is a requirement of Kapustinskii's equation
rather than a simplification of the table.

The PDF's text layer is OCR and mangles the ion labels (`AC?3`, `AG?I`),
so values were read from a rendered image and cross-checked.

### drago1965 — A Double-Scale Equation for Correlating Enthalpies of Lewis Acid-Base Interactions

<a id="drago1965"></a>

> R. S. Drago & B. B. Wayland, 'A Double-Scale Equation for Correlating Enthalpies of Lewis Acid-Base Interactions', J. Am. Chem. Soc. 1965, 87, 3571.

| | |
| --- | --- |
| Identifier | [10.1021/ja01094a008](https://doi.org/10.1021/ja01094a008) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `Drago & Wayland EC 1965.pdf` (not checked) |
| Used by | `src/openchem/chem/lewis_adduct.py`, `src/openchem/chem/data/lewis_parameters.json`, `tools/build_lewis_parameters.py` |

The ORIGINAL MODEL, and NOT the source of the shipped numbers -- see
[source:vogel_drago1996]. Its parameters are on a different scale, and that
is now READ FROM THE PAPER rather than taken from this project's notes: it
says "E A = 1.00 and CA = 1.00. Iodine was selected because", where the
shipped table has iodine at E = 0.50, C = 2.0. That sentence is what
`test_lewis_parameters_match_the_declared_parameter_scale` ultimately rests
on. Title, authors and pages 3571-3577 all confirmed; note the PDF's first
page is the tail of the PRECEDING article, so a check that reads only page
one concludes the file is the wrong paper. Mixing the two silently is a real hazard, which
is why `lewis_parameters.json` declares `parameter_scale` and a guard
derives it from the iodine entry rather than trusting the label.

Its observed enthalpies ARE scale-free and are used as a second,
independent validation set (12 values across three acid series). The
F-strain measurements in it are the model's best test because they are one
it must FAIL: an E/C equation has no steric term, so it necessarily
over-predicts trimethylborane's adducts with the two bulkiest amines.

### vogel_drago1996 — The ECW Model

<a id="vogel_drago1996"></a>

> G. C. Vogel & R. S. Drago, 'The ECW Model', J. Chem. Educ. 1996, 73(8), 701-707, Table 1.

| | |
| --- | --- |
| Identifier | J. Chem. Educ. 1996, 73, 701 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-17 |
| Local copy | `vogel1996.pdf` (not checked) |
| Used by | `src/openchem/chem/data/lewis_parameters.json`, `tools/build_lewis_parameters.py` |

CLOSED, AND IT FOUND A DEFECT. This was the weakest link in the project:
`lewis_parameters.json` said its numbers came "via the Wikipedia ECW model
compilation of Vogel & Drago", so the chain ran Wikipedia -> this repo ->
here with no step touching the paper.

The paper is now read. **Every shipped parameter was checked against Table
1, and 52 of 53 matched exactly.** The one that did not was methylamine's
C_B, shipped as 3.13 where the table prints 3.12 -- a transcription slip
inherited from the compilation, fixed in `tools/build_lewis_parameters.py`.
It does not move the validation, which stays at 0.272 kcal/mol over the
eight iodine adducts.

The scan has NO TEXT LAYER (7 pages, one image each), so this was read from
a 520-dpi render -- the same route `shannon1976` needed, and the reason a
text-extraction check would have reported the file as empty rather than as
unreadable.

Iodine reads E_A = 0.50, C_A = 2.00, which is what
`_parameter_scale = "modern_ecw"` asserts and what
`test_lewis_parameters_match_the_declared_parameter_scale` derives. That was
previously inferred from [source:drago1965] stating the OTHER scale; it is
now confirmed from the paper that states ours.

**The paper's own footnote 1 is the argument for that guard existing**: its
parameters "should not be mixed with those parameters found in the
literature prior to 1991". Equation 1 also confirms the sign this project
once had wrong -- `-dH = E_A E_B + C_A C_B + W`, with W ADDED.

### drago1993 — Addition of new donors to the E and C model

<a id="drago1993"></a>

> R. S. Drago, A. P. Dadmun & G. C. Vogel, 'Addition of new donors to the E and C model', Inorg. Chem. 1993, 32, 2473-2479.

| | |
| --- | --- |
| Identifier | [10.1021/ic00063a045](https://doi.org/10.1021/ic00063a045) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `drago1993.pdf` (not checked) |
| Used by | `src/openchem/chem/data/lewis_parameters.json`, `tools/build_lewis_parameters.py` |

CONFIRMED FROM THE PAPER ITSELF, whose header reads "Inorg. Chem. 1993, 32,
2473-2479 ... Addition of New Donors to the E and C Model ... Russell S.
Drago, Department of Chemistry, University of Florida ... Andrew P. Dadmun
and Glenn C. Vogel, Department of Chemistry, Ithaca College".

THIS ENTRY WAS UNFINDABLE UNTIL IT WAS CHECKED, AND THE KEY USED TO SAY
1992. **Inorganic Chemistry volume 32 is 1993** -- volume 31 is 1992 -- so
"Inorg. Chem. 1992, 32, 2473" is internally impossible and resolves to
nothing in any index. Searching for it failed exactly as it had to.

The real reference came from the Literature Cited of [source:vogel_drago1996]
(entry 8) and was then confirmed against CrossRef, which also supplied the
title and corrected the author spelling from "Dadman" to **Dadmun**.

The title says what it contributes: it ADDS donors to the model, which is
why it is a supplementary source for the shipped table rather than the
source of it.

**A citation can be wrong in a way that makes it unresolvable rather than
merely imprecise**, and an internally inconsistent volume/year pair is the
cheapest kind to detect -- had anyone checked that volume 32 is 1993.

### drago1990 — A method for the analysis and prediction of gas-phase ion-molecule enthalpies

<a id="drago1990"></a>

> R. S. Drago, D. C. Ferris & N. Wong, 'A method for the analysis and prediction of gas-phase ion-molecule enthalpies', J. Am. Chem. Soc. 1990, 112, 8953-8961.

| | |
| --- | --- |
| Identifier | [10.1021/ja00180a047](https://doi.org/10.1021/ja00180a047) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `drago1990.pdf` (not checked) |
| Used by | `src/openchem/chem/data/lewis_parameters.json`, `tools/build_lewis_parameters.py` |

Confirmed from the paper's own header: "J. Am. Chem. Soc. 1990, 112,
8953-8961 ... A Method for the Analysis and Prediction of Gas-Phase
Ion-Molecule Enthalpies ... Russell S. Drago, Donald C. Ferris, and Ngai
Wong ... University of Florida".

**WHERE THE SHIPPED IODINE SCALE COMES FROM, named at last.** Reference 6b
of [source:vogel_drago1996] states that the E and C values were transformed
to eliminate negative numbers in this paper, and that "in the process E_A
and C_A values of I2 were changed from 1 and 1 to 0.5 and 2, respectively.
One must not mix parameters from earlier fits with the transformed
parameters used since 1990."

That sentence is the whole justification for `_parameter_scale` and for
`test_lewis_parameters_match_the_declared_parameter_scale`. Until it was
read, the scale distinction rested on [source:drago1965] stating the OTHER
convention -- which establishes that two scales exist but not which paper
created ours, nor that mixing them is explicitly forbidden by the authors.

Registered although nothing in the repository cites it by name: it is the
provenance of a number every Drago adduct calculation uses.

### parr_pearson1983 — Absolute Hardness: Companion Parameter to Absolute Electronegativity

<a id="parr_pearson1983"></a>

> R. G. Parr & R. G. Pearson, 'Absolute Hardness: Companion Parameter to Absolute Electronegativity', J. Am. Chem. Soc. 1983, 105, 7512.

| | |
| --- | --- |
| Identifier | J. Am. Chem. Soc. 1983, 105, 7512 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Local copy | `Parr & Pearson absolute hardness 1983.pdf` (not checked) |
| Used by | `src/openchem/chem/conceptual_dft.py` |

### pearson1988 — Absolute Electronegativity and Hardness: Application to Inorganic Chemistry

<a id="pearson1988"></a>

> R. G. Pearson, 'Absolute Electronegativity and Hardness: Application to Inorganic Chemistry', Inorg. Chem. 1988, 27, 734, Table II.

| | |
| --- | --- |
| Identifier | [10.1021/ic00277a030](https://doi.org/10.1021/ic00277a030) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `Pearson, hardness in inorganic chemistry 1988.pdf` (not checked) |
| Used by | `src/openchem/chem/conceptual_dft.py`, `tests/test_conceptual_dft.py` |

Table II ('Experimental Parameters for Molecules, eV') is READ FROM THE
PAPER and asserted in `tests/test_conceptual_dft.py`, so the accuracy
claims resting on it are checked rather than described. Its rows round to
+-0.1 -- H2S's (I-A)/2 gives 6.3 against a printed eta of 6.2 -- so a
transcription self-check needs a tolerance of 0.15, not 0.05.

### olah2002 — Condensed Fukui Functions Derived from Stockholder Charges: Assessment of Their Performance as Local Reactivity Descriptors

<a id="olah2002"></a>

> J. Oláh, C. Van Alsenoy & A. B. Sannigrahi, 'Condensed Fukui Functions Derived from Stockholder Charges: Assessment of Their Performance as Local Reactivity Descriptors', J. Phys. Chem. A 2002, 106, 3885-3890, Tables 1-3.

| | |
| --- | --- |
| Identifier | [10.1021/jp014039h](https://doi.org/10.1021/jp014039h) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `olah2002.pdf` (not checked) |
| Used by | `src/openchem/chem/fukui.py`, `docs/explainers/reactivity.md`, `benchmarks/fukui_gate/PREREGISTRATION.md` |

THE LARGEST PUBLISHED TABLE OF HIRSHFELD (STOCKHOLDER) CONDENSED FUKUI
FUNCTIONS THIS PROJECT HAS: f+ and f- of CO, CO2, H2CO, acetone, CN-, NCO-,
CNO-, the boranes, anilines and four more, at B3LYP and HF with 6-311+G** and
6-31G**, four decimals, Gaussian 98, geometries optimized at each level, the
ions as single-annihilated UHF, f+ = Q(N+1) - Q(N) and f- = Q(N) - Q(N-1)
(its eq 3). The local-softness columns are not used.

**THE TABLES WERE CHECKED AGAINST THEMSELVES BEFORE ANY NUMBER WAS TRUSTED.**
A column of f values over ALL the atoms of a molecule must sum to 1. Of the 40
such columns (CO, CO2, CN-, NCO-, CNO-; two attacks; four models) 37 do, to
within 0.001, and three do not: CO2 f- at B3LYP/6-31G** (sums to 1.0119),
CNO- f+ at B3LYP/6-31G** (1.0241; its oxygen value 0.2501 is also the one
NCO- prints at the same place) and NCO- f- at HF/6-31G** (0.9960). Those
three are a misprint in the source, not a result about the method, and are not
used as targets. Columns that list only some atoms (formaldehyde, acetone, the
boranes, the anilines) cannot be summed and are used only where a second
source agrees. The text also reads against its own tables in places read from
the text layer (acetone's f+ at B3LYP/6-31G** prints the oxygen above the
carbon where the text says the carbon), so a site statement is used only where
the paper's own numbers support it.

Agreement with two independent sources was measured: formaldehyde at HF/6-31G**
against `bultinck2007` (largest difference 0.0041 over six values) and at
B3LYP/6-31G** against `thanikaivelan2002` (BLYP/dnd; largest 0.0080).

### deproft2002 — Atomic Charges, Dipole Moments, and Fukui Functions Using the Hirshfeld Partitioning of the Electron Density

<a id="deproft2002"></a>

> F. De Proft, C. Van Alsenoy, A. Peeters, W. Langenaeker & P. Geerlings, 'Atomic Charges, Dipole Moments, and Fukui Functions Using the Hirshfeld Partitioning of the Electron Density', J. Comput. Chem. 2002, 23, 1198-1209, Tables 4-6.

| | |
| --- | --- |
| Identifier | [10.1002/jcc.10067](https://doi.org/10.1002/jcc.10067) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `deproft2002_hirshfeld_fukui_jcc.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_2.py`, `tests/test_fukui_gate_2.py`, `benchmarks/fukui_gate_2/PREREGISTRATION.md` |

THE PUBLISHED TABLES OF THE SECOND FUKUI GATE (`benchmarks/fukui_gate_2/`):
Hirshfeld condensed Fukui functions for molecules the first gate never ran.
Table 4, f- of CO, H2CO, HCN, N2O, SCN-, NO2- and the enolate ion (printed
"CH2CO-"); Table 5, f- of the ring carbons of eight monosubstituted benzenes,
phenolate and three five-membered rings, with the experimental selectivity
column; Table 6, f+ of formaldehyde, acrolein, maleic anhydride and maleimide.
Gaussian 98, B3LYP/6-31G* geometries and densities (6-31+G* for the anions,
read off the page image: the text layer drops the plus), Hirshfeld populations
with the Yang-Mortier finite differences, three decimals, hydrogens averaged
over the hydrogens of a heavy atom. Whether the ions use the neutral geometry
is not stated. The LUMO and HOMO density columns are not used.

THE TABLES WERE CHECKED AGAINST THEMSELVES AND AGAINST A SECOND PRINTING BEFORE
ANY NUMBER WAS TRUSTED. They were transcribed from the page images (the text
layer scrambles them) and read again against the images on 2026-10-18. Every
complete column sums to 1 within 0.001 (HCN 1.000, N2O 1.000, CO 1.001,
H2CO f- 1.000 and f+ 0.999, SCN- 1.000, NO2- 1.000). Ten of the eleven rings
and acrolein's three carbons are reprinted by `sablon2007` and every reprinted
number agrees (phenolate is not reprinted). Carbon monoxide and formaldehyde
agree with the first gate's `olah2002` values at B3LYP/6-31G** to 0.0023 at
most (published against published, neighbouring levels): that gap is one of the
two pieces of evidence the second gate's tolerance rests on.

THE CAVEATS THE GATE CARRIES: it is Gaussian 98 again, as `olah2002` is, so a
reproduction is not independent of the first gate's source in program; the
enolate's formula is printed "CH2CO-" and is read as the enolate of acetaldehyde
with its carbons in formula order, which is a reading; thiophene's published
values put the largest ring value on position 3 where experiment says 2, and the
gate's statement is about the published ordering only.

### gleiter1972 — Photoelectron Spectra of Azabenzenes and Azanaphthalenes: I. Pyridine, diazines, s-triazine and s-tetrazine

<a id="gleiter1972"></a>

> R. Gleiter, E. Heilbronner & V. Hornung, 'Photoelectron Spectra of Azabenzenes and Azanaphthalenes: I. Pyridine, diazines, s-triazine and s-tetrazine', Helv. Chim. Acta 1972, 55, 255-274, Table 2.

| | |
| --- | --- |
| Identifier | [10.1002/hlca.19720550130](https://doi.org/10.1002/hlca.19720550130) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `gleiter1972.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE ASSIGNED VERTICAL IONIZATION POTENTIALS OF THE THREE DIAZINES, the reference of the fourth Fukui gate (`benchmarks/fukui_gate_4/`). Table 2 (page 265) lists, for
pyridazine, pyrimidine and pyrazine, each observed vertical IP beside its orbital: pyridazine 9.31 (b2, sigma n-), 10.61 (a2, pi), 11.3 and 11.3, 13.9; pyrimidine 9.73 (b2,
sigma n-), 10.41 (b1, pi), 11.23 (a1, sigma n+), 11.39 (a2, pi), 13.9; pyrazine 9.63 (ag, sigma n+), 10.18 (b2g, pi), 11.35 (b2u, sigma n-), 11.77 (b1g, pi), 13.9. The gate
uses the first two of each. THE NUMBERS WERE READ OFF THE PAGE IMAGE, not the text layer, whose columns run into the calculated orbital energies. The file's first page opens on the
tail of the preceding article (its bibliography), as the repository's research README warns can happen; the paper begins on the same page.

### piancastelli1983 — Angular distribution parameter as a function of photon energy for some mono- and diazabenzenes and its use for orbital assignment

<a id="piancastelli1983"></a>

> M. N. Piancastelli, P. R. Keller, J. W. Taylor, F. A. Grimm & T. A. Carlson, 'Angular distribution parameter as a function of photon energy for some mono- and diazabenzenes and its use for orbital assignment', J. Am. Chem. Soc. 1983, 105, 4235-4239.

| | |
| --- | --- |
| Identifier | [10.1021/ja00351a019](https://doi.org/10.1021/ja00351a019) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `piancastelli1983.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE EXPERIMENTAL CONFIRMATION OF THE n, pi, n, pi ORDER of pyrazine (bands at 9.63, 10.18, 11.35, 11.77 eV) and pyrimidine (9.73, 10.41, 11.23, 11.39), from the photon-energy
dependence of the angular distribution parameter beta: flat for the n bands, rising for the pi bands, even where two bands overlap (pyrimidine's third and fourth). The band
energies are the ones Gleiter 1972 printed, so this paper confirms the CHARACTER of the states and is not a second measurement of their energies. The gate uses it for the
characters only.

### shojaei2010 — Electron Momentum Spectroscopy of pyrimidine at the benchmark ADC(3) level

<a id="shojaei2010"></a>

> S. H. R. Shojaei, B. Hajgato & M. S. Deleuze, 'Electron Momentum Spectroscopy of pyrimidine at the benchmark ADC(3) level', Chem. Phys. Lett. 2010, 498, 45-51, Table 1.

| | |
| --- | --- |
| Identifier | [10.1016/j.cplett.2010.08.055](https://doi.org/10.1016/j.cplett.2010.08.055) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `shojaei2010.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

PYRIMIDINE'S IONIZATION SPECTRUM AT THE BENCHMARK LEVEL. Table 1 (page 47): ADC(3)/cc-pVDZ++ 9.991 (7b2, n), 10.473 (2b1, pi), 11.364 (1a2, pi), 11.471 (11a1, n); OVGF/aug-cc-pVTZ
9.880, 10.482, 11.282, 11.406; the photoelectron spectrum 9.8, 10.5, 11.2, 11.5 and the electron-momentum spectrum 9.8, 10.5, 11.3 (a column of the table). The gate takes the
gap between the first two bands from the largest basis of each method (0.48 and 0.60 eV) and from the PES column (0.70 eV). Read off the page image.

### holland2013 — A study of the valence shell electronic states of pyridazine by photoabsorption spectroscopy and time-dependent density functional theory calculations

<a id="holland2013"></a>

> D. M. P. Holland, D. A. Shaw, S. Coriani, M. Stener & P. Decleva, 'A study of the valence shell electronic states of pyridazine by photoabsorption spectroscopy and time-dependent density functional theory calculations', J. Phys. B 2013, 46, 175103, Table 1.

| | |
| --- | --- |
| Identifier | [10.1088/0953-4075/46/17/175103](https://doi.org/10.1088/0953-4075/46/17/175103) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `holland2013.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

PYRIDAZINE'S OUTER-VALENCE VERTICAL IONIZATION ENERGIES, CAS-SCF and NEVPT2 at cc-pVTZ with the experiment. Table 1 (page 4): 8b2 (nN) 8.260 (CAS), 9.182 (SC-NEVPT2), 9.141 (PC-NEVPT2),
experiment 9.27; 1a2 (pi) 9.692, 10.683, 10.659, 10.61; 2b1 (pi) 10.059, 11.092, 11.079, 11.2; 10a1 (nN) 10.512, 11.264, 11.232, 11.3. The sequence is n, pi, pi, n. The gate takes the
gap between the first two states from the experiment (1.34 eV) and the two NEVPT2 columns (1.50 and 1.52 eV), never from the CAS-SCF column, which has no dynamic correlation.

### stener2011 — A study of the valence shell electronic states of pyrimidine and pyrazine by photoabsorption spectroscopy and time-dependent density functional theory calculations

<a id="stener2011"></a>

> M. Stener, P. Decleva, D. M. P. Holland & D. A. Shaw, 'A study of the valence shell electronic states of pyrimidine and pyrazine by photoabsorption spectroscopy and time-dependent density functional theory calculations', J. Phys. B 2011, 44, 075203, Table 1.

| | |
| --- | --- |
| Identifier | [10.1088/0953-4075/44/7/075203](https://doi.org/10.1088/0953-4075/44/7/075203) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `stener2011.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE SECOND EXPERIMENTAL TABLE OF THE DIAZINES' LOWEST BANDS, taken from Asbrink et al. for pyrimidine and Fridh et al. for pyrazine. Table 1 (page 3), the Experiment columns: pyrimidine 9.7 (7b2, nN), 10.5 (2b1, pi), 11.2 (11a1, nN), 11.5 (1a2, pi); pyrazine 9.4 (6ag, nN), 10.2 (1b1g, pi), 11.4 (5b1u, nN), 11.7 (1b2g, pi). Their
Theory column is LB94 orbital eigenvalues and is not used. The gap between the first two bands is 0.8 eV in both, where Gleiter's is 0.68 and 0.55: the spread between sources
of one gap that the gate's tolerance has to cover. The two Asbrink et al. papers themselves are held (`asbrink1972_pyrimidine.pdf`, `asbrink1972_pyridazine.pdf`) but were not read for the gate.

### patanen2021 — Valence shell photoelectron angular distributions and vibrationally resolved spectra of imidazole: A combined experimental-theoretical study

<a id="patanen2021"></a>

> M. Patanen, A. R. Abid, S. T. Pratt, A. Kivimaki, A. B. Trofimov, A. D. Skitnevskaya, E. K. Grigoricheva, E. V. Gromov, I. Powis & D. M. P. Holland, 'Valence shell photoelectron angular distributions and vibrationally resolved spectra of imidazole: A combined experimental-theoretical study', J. Chem. Phys. 2021, 155, 054304, Table II.

| | |
| --- | --- |
| Identifier | [10.1063/5.0058983](https://doi.org/10.1063/5.0058983) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `patanen2021.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

IMIDAZOLE'S OUTER-VALENCE STATES AT SEVEN LEVELS OF THEORY. Table II (page 5), vertical ionization energies at cc-pVTZ: X 2A'' (3a'', pi) HF 8.63, OVGF 8.82, IP-ADC(3) 8.85, Dyson ADC(3) 8.89, CCSD 8.91, CC3 8.85, best
theoretical estimate 9.02, experiment 9.1; A 2A' (15a', n sigma) 11.85, 10.27, 10.47, 10.56, 10.15, 10.08, 10.30, 10.4; B 2A'' (2a'', pi) 10.85, 10.25, 10.34, 10.40, 10.32, 10.30, 10.51, 10.4. The
lowest state is the pi hole and the lowest sigma state lies 1.2 to 1.7 eV above it. The Koopmans (HF) column is not used. Read off the page image. The licence is exclusive
(AIP Publishing), so only the numbers the gate uses are transcribed.

### cradock1973 — The molecular energy levels of the azoles: a study by photoelectron spectroscopy and ab initio molecular orbital calculations

<a id="cradock1973"></a>

> S. Cradock, R. H. Findlay & M. H. Palmer, 'The molecular energy levels of the azoles: a study by photoelectron spectroscopy and ab initio molecular orbital calculations', Tetrahedron 1973, 29, 2173-2181, Table 1.

| | |
| --- | --- |
| Identifier | [10.1016/0040-4020(73)80161-9](https://doi.org/10.1016/0040-4020(73)80161-9) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `cradock1973.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE ONLY SOURCE IN HAND FOR PYRAZOLE'S ASSIGNED BANDS. Table 1 (page 2177), vertical ionization potentials and assigned levels: pyrazole 9.15 (3a'', pi), 9.88 (2a'', pi), 10.7 (15a', n sigma), then 11.1 and 13.6. An older (1973) He I
assignment supported by ab initio eigenvalues, with a single value per band: the gate uses the gap from the lowest pi state to the lowest sigma state (1.55 eV) and is therefore
only as good as one old table. Read off the page image (the text layer is a poor OCR).

### kobayashi1982 — Photoelectron Angular Distribution Study of Some Isoxazoles Combined with Perturbation Theoretic Approach

<a id="kobayashi1982"></a>

> T. Kobayashi, T. Kubota, K. Ezumi & C. Utsunomiya, 'Photoelectron Angular Distribution Study of Some Isoxazoles Combined with Perturbation Theoretic Approach', Bull. Chem. Soc. Jpn. 1982, 55, 3915-3919, Table 1.

| | |
| --- | --- |
| Identifier | [10.1246/bcsj.55.3915](https://doi.org/10.1246/bcsj.55.3915) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `kobayashi1982.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

OXAZOLE'S FIRST THREE BANDS, SECOND-HAND. Table 1 (page 3917) gives oxazole's observed vertical ionization energies 9.83, 11.19 and 11.80 eV, marked "taken from Ref. 2", which is Palmer, Findlay and Egdell (1977, not
held). The paper's own contribution is the ASSIGNMENT: a perturbation-theoretic reading against furan agrees with Palmer's ab initio assignment of the first and third bands to pi and the second to n sigma, and the band shapes agree. The gate
uses the order and the gap from the first band to the second (1.36 eV). The file is a scan with no text layer; the table was read from the page image.

### trofimov2008 — Theoretical investigation of photoelectron spectra of furan, pyrrole, thiophene, and selenole [sic]

<a id="trofimov2008"></a>

> A. B. Trofimov, I. L. Zaitseva, T. E. Moskovskaya & N. M. Vitkovskaya, 'Theoretical investigation of photoelectron spectra of furan, pyrrole, thiophene, and selenole [sic]', Chem. Heterocycl. Compd. 2008, 44, 1101, Table 2.

| | |
| --- | --- |
| Identifier | [10.1007/s10593-008-0159-5](https://doi.org/10.1007/s10593-008-0159-5) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `trofimov2008.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE FIVE-MEMBERED RINGS' OUTER PI BANDS AT THE ADC(3) LEVEL, with the experiment. Table 2 (page 1104): 1a2 (pi3) and 2b1 (pi2) energies, ADC(3)/6-311G* and experiment: furan 8.7 and 10.2, 9.0 and 10.4;
pyrrole 8.1 and 8.8, 8.3 and 9.3; thiophene 8.7 and 9.0, 9.0 and 9.5; selenophene 2b1 8.7 and 1a2 8.7 (OVGF 8.7 and 8.6), experiment 9.0 and 9.1. THE TITLE IS PRINTED "SELENOLE" and the abstract says selenophene.
Table 1 gives each orbital's population on each atom: 1a2 has none on the heteroatom (selenophene's 0.01) and 2b1 much (0.56). Used for the gate's calibration (thiophene, pyrrole, furan) and for selenophene's reference.

### trofimov2017 — Ionization of pyridine: Interplay of orbital relaxation and electron correlation

<a id="trofimov2017"></a>

> A. B. Trofimov, D. M. P. Holland, I. Powis, R. C. Menzies, A. W. Potts, L. Karlsson, E. V. Gromov, I. L. Badsyuk & J. Schirmer, 'Ionization of pyridine: Interplay of orbital relaxation and electron correlation', J. Chem. Phys. 2017, 146, 244307, Table V.

| | |
| --- | --- |
| Identifier | [10.1063/1.4986405](https://doi.org/10.1063/1.4986405) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `trofimov2017.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

PYRIDINE'S FOUR LOWEST CATION STATES AT THE HIGHEST LEVEL, the calibration of the fourth Fukui gate. Table V (page 9), vertical ionization energies at cc-pVTZ for 7a1 (sigma N lone pair), 1a2 (pi), 2b1 (pi), 5b2 (sigma): RHF/delta-SCF 8.64, 8.59, 9.46, 13.24; UHF/delta-SCF 8.34, 8.17, 8.83, 12.89;
ADC(3) 10.06, 9.65, 10.39, 13.06; EOM-IP-CCSD 9.69, 9.72, 10.43, 12.87; EOM-IP-CCSDT 9.57, 9.72, 10.42, 12.74. THE LOWEST STATE DEPENDS ON THE METHOD: delta-SCF and ADC(3) put the pi state lowest, EOM-IP-CCSD(T) and CASPT2
the sigma state, by 0.15 eV at the highest level, so the gate does not decide pyridine's order and uses its ladder only to check the reading. The supplement (`trofimov2017_si.pdf`) is figures only (the relaxation, correlation and
combined effect of each state on the density).

### holland2017 — An experimental and theoretical study of the valence shell photoelectron spectra of 2-chloropyridine and 3-chloropyridine

<a id="holland2017"></a>

> D. M. P. Holland, I. Powis, A. B. Trofimov, R. C. Menzies, A. W. Potts, L. Karlsson, I. L. Badsyuk, T. E. Moskovskaya, E. V. Gromov & J. Schirmer, 'An experimental and theoretical study of the valence shell photoelectron spectra of 2-chloropyridine and 3-chloropyridine', J. Chem. Phys. 2017, 147, 164307.

| | |
| --- | --- |
| Identifier | [10.1063/1.4999433](https://doi.org/10.1063/1.4999433) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `holland2017.pdf` (not checked) |
| Used by | `docs/explainers/reactivity.md`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE STATEMENT THE DOCUMENTATION CITES, not a number: on page 164307-8, explaining why the relaxation of two chlorine lone-pair orbitals was estimated with second-order perturbation theory and not with
delta-SCF, the paper says that only the lowest state of each symmetry can be treated within the delta-SCF framework. It is the literature's statement of the limit the fourth Fukui gate found (a hole start cannot hold two
states of one symmetry). The paper also gives EOM-IP-CCSD and CC3 vertical ionization energies of 2- and 3-chloropyridine with symmetry labels, not used here; the supplement is `holland2017_si.pdf`.

### schafer1973 — Reversal in the Sequence of Two Highest Occupied Molecular Orbitals in the Series Thiophen, Selenophen, and Tellurophen

<a id="schafer1973"></a>

> W. Schafer, A. Schweig, S. Gronowitz, A. Taticchi & F. Fringuelli, 'Reversal in the Sequence of Two Highest Occupied Molecular Orbitals in the Series Thiophen, Selenophen, and Tellurophen', J. Chem. Soc., Chem. Commun. 1973, 541-542.

| | |
| --- | --- |
| Identifier | [10.1039/c39730000541](https://doi.org/10.1039/c39730000541) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `schafer1973_chalcogenophene_reversal.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_4.py`, `tests/test_fukui_gate_4.py`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

THE QUALITATIVE REFERENCE FOR SELENOPHENE: the two highest pi orbitals reverse from thiophene (1a2 above 2b1) through selenophene, where "both MOs are nearly degenerate", to tellurophene (2b1 above 1a2). The 1a2 orbital has a node at the heteroatom and so
is little affected by it; the 2b1 orbital is about 80 % on sulphur in thiophene (a CNDO/2 value) and its band is narrow. The gate takes from it the CHARACTER of the two selenophene states (a2: no spin on the heteroatom; b1: much) and that they are
near-degenerate; the numbers are Trofimov 2008's. It prints no energies.

### sablon2007 — Computing Fukui functions without differentiating with respect to electron number. II. Calculation of condensed molecular Fukui functions

<a id="sablon2007"></a>

> N. Sablon, F. De Proft, P. W. Ayers & P. Geerlings, 'Computing Fukui functions without differentiating with respect to electron number. II. Calculation of condensed molecular Fukui functions', J. Chem. Phys. 2007, 126, 224108, Table III and Fig. 1.

| | |
| --- | --- |
| Identifier | [10.1063/1.2736698](https://doi.org/10.1063/1.2736698) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `sablon2007_condensed_fukui_II_jcp.pdf` (not checked) |
| Used by | `src/openchem/app/fukui_gate_2.py`, `tests/test_fukui_gate_2.py`, `benchmarks/fukui_gate_2/PREREGISTRATION.md` |

USED ONLY AS A SECOND PRINTING of `deproft2002`'s finite-difference values: the
column "f_N^- (finite difference)" of its Table III (ten of De Proft's eleven
rings; no phenolate) and the finite-difference column beside its Fig. 1
(acrolein's three carbons), each footnoted in the paper as the Hirshfeld
B3LYP/6-31G* values of its reference 35, which is `deproft2002`. Read from the
page images on 2026-10-18; every number agrees with the first printing. IT IS
THE SAME GROUP'S DATA: it guards against a misprint and a transcription error,
not against a difference of method.

The paper's own method (point-charge perturbations of the density, condensed
without a finite difference) is not used, and its Table III columns for that
method are not compared with anything. One statement is relevant to the
calculator's help: that finite differences of the N+1 state are "quite
complicated or even impossible" for the many molecules whose anion is
metastable, and that even for a stable anion the LUMO may be unbound in a
practical basis set, which is an independent statement of what the first gate's
follow-up measured (the unbound anion's SCF solutions, and f+ that does not
reproduce at a diffuse basis).

### bultinck2007 — Critical thoughts on computing atom condensed Fukui functions

<a id="bultinck2007"></a>

> P. Bultinck, S. Fias, C. Van Alsenoy, P. W. Ayers & R. Carbó-Dorca, 'Critical thoughts on computing atom condensed Fukui functions', J. Chem. Phys. 2007, 127, 034102, Table I.

| | |
| --- | --- |
| Identifier | [10.1063/1.2749518](https://doi.org/10.1063/1.2749518) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `bultinck2007.pdf` (not checked) |
| Used by | `src/openchem/chem/fukui.py`, `docs/explainers/reactivity.md`, `benchmarks/fukui_gate/PREREGISTRATION.md` |

TWO THINGS ARE TAKEN FROM IT. (1) Table I, formaldehyde at RHF/6-31G**
(geometry) and UHF/6-31G** (ions), plain Hirshfeld: f- C 0.226, H 0.146 (each),
O 0.482; f+ C 0.402, H 0.146, O 0.306. Each column sums to 1.000 with two
hydrogens. (2) The statement the calculator's help rests on: in the classical
Hirshfeld scheme the promolecular density, and so the weight function, is the
same whatever the number of electrons (its eqs 15-16), so the population
difference IS the fragment-of-molecular-response value; the table prints
identical Hirshfeld FMR and RMF rows. Where the weights depend on the number of
electrons (Hirshfeld-I, Bader) the two differ, and the paper reports about 20%
of the Hirshfeld-I RMF values negative against about 2% for FMR. Its conclusion
that the choices behind an atom-condensed value are arbitrary is quoted in the
help, not argued with.

### thanikaivelan2002 — Chemical reactivity and selectivity using Fukui functions: basis set and population scheme dependence in the framework of B3LYP theory

<a id="thanikaivelan2002"></a>

> P. Thanikaivelan, J. Padmanabhan, V. Subramanian & T. Ramasami, 'Chemical reactivity and selectivity using Fukui functions: basis set and population scheme dependence in the framework of B3LYP theory', Theor. Chem. Acc. 2002, 107, 326-335, Table 5.

| | |
| --- | --- |
| Identifier | [10.1007/s00214-002-0352-z](https://doi.org/10.1007/s00214-002-0352-z) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `thanikaivelan2002.pdf` (not checked) |
| Used by | `src/openchem/chem/fukui.py`, `docs/explainers/reactivity.md`, `benchmarks/fukui_gate/PREREGISTRATION.md` |

Table 5 is used: formaldehyde, Hirshfeld, DMol3 with BLYP/dnd (a numerical
basis the paper calls comparable to 6-31G*): C f+ 0.395, f- 0.236; O 0.303,
0.426; H (each) 0.150, 0.169. Its columns sum to 0.998 (f+) and 1.000 (f-).
The paper defines f+ = q(N+1) - q(N) in gross electronic populations, f0 as
[q(N+1) - q(N-1)]/2 (its eqs 9-11), the same definitions as `fukui.py` with
the sign of a charge difference.

**TABLES 7 AND 9 (acetaldehyde, acetone) ARE NOT USED.** Table 7's f+ column
sums to 0.971, and Table 9 gives the two equivalent methyl carbons of acetone
different values (0.068 and 0.236); neither can be a target. The paper itself
says its Hirshfeld values fail to pick the carbonyl carbon there.

### roy1999 — On non-negativity of Fukui function indices

<a id="roy1999"></a>

> R. K. Roy, S. Pal & K. Hirao, 'On non-negativity of Fukui function indices', J. Chem. Phys. 1999, 110, 8236-8245.

| | |
| --- | --- |
| Identifier | [10.1063/1.478792](https://doi.org/10.1063/1.478792) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `roy1999.pdf` (not checked) |
| Used by | `src/openchem/chem/fukui.py`, `docs/explainers/reactivity.md` |

The claim taken: Hirshfeld's stockholder charge partitioning produces
non-negative condensed Fukui values, which other partitionings (Mulliken,
Loewdin, electrostatic-potential-derived, natural) turn negative in some cases
(its abstract). It is evidence for the choice of scheme, and is not a numeric
target: the tables report local softness s+ and s- in atomic units for the
protonation-site atoms of anilines only, which need the global softness to
become f.

### wang2019 — A comparative study to predict regioselectivity, electrophilicity and nucleophilicity with Fukui function and Hirshfeld charge

<a id="wang2019"></a>

> B. Wang, C. Rong, P. K. Chattaraj & S. Liu, 'A comparative study to predict regioselectivity, electrophilicity and nucleophilicity with Fukui function and Hirshfeld charge', Theor. Chem. Acc. 2019, 138, 124, Tables 1-3.

| | |
| --- | --- |
| Identifier | [10.1007/s00214-019-2515-1](https://doi.org/10.1007/s00214-019-2515-1) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-18 |
| Local copy | `wang2019.pdf` (not checked) |
| Used by | `docs/explainers/reactivity.md` |

THE BENCHMARK THAT BOUNDS WHAT THE CALCULATOR MAY CLAIM. Seven molecules with
experimentally established reaction sites (four electrophilic attacks, three
nucleophilic), and 43 systems with experimental electrophilicity and
nucleophilicity scales (21 and 22), at M06-2X/6-311+G(d) in CPCM
dichloromethane with Multiwfn, 15 charge schemes. Its definitions are this
application's, in charges: f- = q(N-1) - q(N), f+ = q(N) - q(N+1),
f0 = [q(N-1) - q(N+1)]/2 (its eqs 5-7).

Taken from it: Table 3's Hirshfeld row (electrophilicity R = 0.995 with the charge and 0.905
with the Fukui function; nucleophilicity 0.988 and 0.344); the statement that the
Hirshfeld charge placed the site in all seven systems and the Fukui function from
none of the 15 schemes did; and, read from its Tables 1 and 2, that Hirshfeld-charge
Fukui values matched the Hirshfeld charge's (established) site for three of four
electrophilic attacks (systems a, c, d) and one of three nucleophilic (f). The
atom numbers behind Tables 1 and 2 are in Scheme 1, a picture, so the count is
read from the two tables' rows, not from the structures.

It does not test intramolecular ranking of atoms as the small-molecule tables of
`olah2002` do; it tests whether the largest value is the experimental site and
whether the value tracks an experimental scale between molecules.

### avdeef2007 — Solubility of sparingly-soluble ionizable drugs

<a id="avdeef2007"></a>

> A. Avdeef, 'Solubility of sparingly-soluble ionizable drugs', Adv. Drug Deliv. Rev. 2007, 59, 568-590.

| | |
| --- | --- |
| Identifier | [10.1016/j.addr.2007.05.008](https://doi.org/10.1016/j.addr.2007.05.008) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `avdeef2007.pdf` (not checked) |
| Used by | `src/openchem/chem/solubility.py`, `src/openchem/chem/logd.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

Two separate things come from this paper and both were checked against it.

Section 2.2's 'sdiff 3-4' approximation bounds the pH adjustment: in
0.15 M NaCl the counter-ion salt precipitates once solubility exceeds
intrinsic by about four orders for a weak acid and three for a weak base.
Asymmetric on purpose. The reading was verified against the paper's own
worked example -- amiodarone, intrinsic 7.9e-9 M and Ksp 1.2e-6 M^2 --
where 7.9e-9 x 10^3 x 0.15 = 1.19e-6 reproduces the printed Ksp. That is
what says the rule was understood rather than merely quoted.

Table 1 is the ionization arithmetic, and reading it corrected a bug this
codebase had carried for years: ionization sites MULTIPLY,
sum(log10(1 + term)), not log10(1 + sum of terms). Monoprotic answers are
identical under both, which is why it survived so long.

### avdeef2020 — Prediction of aqueous intrinsic solubility of druglike molecules using Random Forest regression trained with Wiki-pS0 database

<a id="avdeef2020"></a>

> A. Avdeef, 'Prediction of aqueous intrinsic solubility of druglike molecules using Random Forest regression trained with Wiki-pS0 database', ADMET & DMPK 8(1) (2020) 29-77.

| | |
| --- | --- |
| Identifier | [10.5599/admet.766](https://doi.org/10.5599/admet.766) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `avdeef2020.pdf` (not checked) |
| Used by | `benchmarks/solubility/extract_avdeef_sets.py`, `benchmarks/solubility/base_bias.py` |

Five appendix tables, of which only A1 and A2 are independent data. A3 and
A4 ARE the Solubility Challenge 2 sets under other names
([source:llinas2020]) and A5 likewise -- so a bulk extractor over those
pages would double-count data the project already had and INFLATE the power
of the experiment it was meant to strengthen. A naive row count over pages
35-44 gives 172 compounds; the honest independent gain is 49.
`extract_avdeef_sets.py` refuses A3/A4/A5 by name and says why.

THIS ENTRY CARRIED THE WRONG TITLE UNTIL IT WAS CHECKED, and was marked
verified while it did -- the worst combination, and the reason the
verification pass audited entries that already claimed to be checked rather
than only the unverified ones. The title recorded here was
"Multi-lab intrinsic solubility measurement reproducibility in CheqSol and
shake-flask methods", which is a DIFFERENT Avdeef paper: ADMET & DMPK 2019,
7, 210-219, reference (5) of [source:llinas2020]. The volume, pages and DOI
were right throughout, because those came from the repository rather than
from memory. Its abstract's "6355 entries ... for 3014 different molecules"
matches what `benchmarks/solubility/README.md` says about Wiki-pS0.

### miller1990 — Additivity methods in molecular polarizability

<a id="miller1990"></a>

> K. J. Miller, 'Additivity methods in molecular polarizability', Journal of the American Chemical Society 1990;112(23):8533-8542, Table I.

| | |
| --- | --- |
| Identifier | [10.1021/ja00179a044](https://doi.org/10.1021/ja00179a044) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Local copy | `miller1990.pdf` (not checked) |
| Used by | `src/openchem/chem/data/miller_polarizability.json`, `src/openchem/chem/polarizability_miller.py`, `tools/build_miller_parameters.py` |

THE PARAMETERS ARE PUBLISHED, WHICH IS THE DEFERRAL THIS CLOSES.
docs/VALIDATION.md recorded "The parameters are unpublished. A
reconstruction missed benzene by +27% and CCl4 by -50%, so there was
nothing to validate against." The first sentence was a claim about
The vendor's documentation, not about the literature: Table I,
"Parameters for Atoms in Hybrid Configurations", prints all twenty rows.

READ OFF A 400 DPI RENDER. The text layer gives `0.392 0.31 1 0.3 13
0.387` for a row of four numbers, `3 .000` for 3.000, `TA` for tau_A and
`A312` for A^(3/2) -- the Drago E/C case again, where an audit found one
value in 53 out by 0.01. Each row keeps the paper's own `symbol` and
`hybrid` columns so a future audit runs against the page line by line.

THE `CBR` ROW IS A TRAP AND IS ALMOST CERTAINLY THE RECORDED +27%. Its
symbol reads as "carbon in a benzene ring" and means the opposite;
[source:miller1979] says the trouble "was traced to the two kinds of
carbon atoms present in the pi-electronic system. In ethylene and
benzene the pi system is directed only along two bonds, whereas in the 9
and 10 positions of naphthalene it is directed along all three bonds."
Measured here: assigning benzene to CBR gives 13.99 against an
experimental 10.39, i.e. +36%.

WITH THE ROW ASSIGNED CORRECTLY, benzene lands at 10.45 (+0.6%) and CCl4
at 10.53 (+0.2%) -- the two the earlier attempt failed. Naphthalene
assigns exactly two CBR carbons and lands at +1.7%.

### miller1979 — A new empirical method to calculate average molecular polarizabilities

<a id="miller1979"></a>

> K. J. Miller & J. A. Savchik, 'A new empirical method to calculate average molecular polarizabilities', Journal of the American Chemical Society 1979;101(24):7206-7213.

| | |
| --- | --- |
| Identifier | [10.1021/ja00518a014](https://doi.org/10.1021/ja00518a014) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Local copy | `miller1979.pdf` (not checked) |
| Used by | `src/openchem/chem/polarizability_miller.py`, `tools/build_miller_parameters.py` |

THE METHOD, and the two things about it that are easy to get wrong.

    alpha(ahc) = (4/N) * (SUM_A tau_A)^2,  N = the TOTAL NUMBER OF
    ELECTRONS in the molecule

Read from the abstract and confirmed in the introduction. SQUARING A SUM
IS WHAT MAKES IT NOT A GROUP-ADDITIVITY SCHEME, so feeding the additive
alpha column into this form, or summing tau, gives plausible and wrong
answers -- which is the shape of the -50% recorded against CCl4.

Its Table X supplies the acceptance oracle: benzene alpha(ahc) 10.40
against alpha(exp) 10.39, naphthalene 16.59 against 17.48. And page 6
carries the sentence that explains the CBR row -- see
[source:miller1990].

### gutmann1976 — Solvent effects on the reactivities of organometallic compounds

<a id="gutmann1976"></a>

> V. Gutmann, 'Solvent effects on the reactivities of organometallic compounds', Coordination Chemistry Reviews 1976;18:225-255, Tables 1 and 2.

| | |
| --- | --- |
| Identifier | [10.1016/S0010-8545(00)82045-7](https://doi.org/10.1016/S0010-8545(00)82045-7) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Local copy | `gutmann1976.pdf` (not checked) |
| Used by | `src/openchem/chem/data/gutmann_solvents.json`, `src/openchem/chem/gutmann.py`, `tools/build_gutmann_tables.py` |

THE CLASSICAL TABLES, which is what the earlier assessment lacked.
CLAUDE.md records Gutmann donor/acceptor numbers being assessed and NOT
shipped because the accessible source was [source:gutmann_frontiers2022]
-- ionic liquids and deep eutectics, reporting its own acceptor-number
model failing outright. That paper was correctly rejected; this is the
molecular scale it is not.

TRANSCRIBED FROM A 300 DPI RENDER, NOT THE TEXT LAYER. This is a scanned
1976 journal and its OCR is actively wrong: "Dimethylsulphoxitie",
"Acetonitriie", "l.o.0" where 10.0 belongs, ";:Z" where a number belongs,
and the names and numbers extracted as two separate runs needing
positional alignment. THE RENDER ALREADY CAUGHT ONE: the text layer gives
t-butylamine 57.6, the page says 57.5.

TWO SCALES, KEPT APART:

  DN  donor number, kcal/mol, DILUTE in 1,2-dichloroethane;
      DN = -dH for the donor's adduct with SbCl5. 53 solvents.
  AN  acceptor number, DIMENSIONLESS, from the 31P shift of Et3P=O,
      anchored at hexane = 0 and SbCl5/DCE = 100. 32 solvents.

They are not one ordering: HMPA outranks water on DN and is far below it
on AN.

AND BULK DONICITY IS A THIRD QUANTITY. The paper's footnote a marks
values measured "in the associated liquid"; seven rows carry only that,
and WATER carries both -- 18.0 dilute against 33.0 bulk. Merging the
columns would be wrong for water by more than the whole range from
benzene to acetonitrile.

NOT VALIDATED AGAINST THE DRAGO E/C TABLE, deliberately. DN is defined
as -dH against SbCl5, which [source:vogel_drago1996]'s parameters can
also predict, so the scales are related -- but they are distinct
parameterisations with distinct experimental bases, and making
cross-scale agreement a correctness criterion would let a transcription
error hide behind a legitimate difference. The oracle is the published
values.

### mayer1975 — The acceptor number - a quantitative empirical parameter for the electrophilic properties of solvents

<a id="mayer1975"></a>

> U. Mayer, V. Gutmann & W. Gerger, 'The acceptor number - a quantitative empirical parameter for the electrophilic properties of solvents', Monatshefte fuer Chemie 1975;106:1235-1257.

| | |
| --- | --- |
| Identifier | [10.1007/BF00913599](https://doi.org/10.1007/BF00913599) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-20 |
| Licence | publisher |
| Local copy | `mayer1975.pdf` (not checked) |
| Used by | `src/openchem/chem/gutmann.py` |

**Why it is reference only.** The acceptor-number scale's original paper, and the corroborating source
for the AN column rather than the one transcribed. Its own text layer is
a degraded 1975 Springer scan ("Monatshefte ffir Chemie"), and
[source:gutmann1976] carries the same values in a table that renders
cleanly, so that is what was read.

Consulted and confirmed to be the paper it claims: 34 solvents'
acceptor numbers from 31P NMR of triethylphosphine oxide, which is the
measurement [source:gutmann1976]'s Table 2 reports.

### cao2004 — Topological Steric Effect Index and Its Application

<a id="cao2004"></a>

> C. Cao & L. Liu, 'Topological Steric Effect Index and Its Application', Journal of Chemical Information and Computer Sciences 2004;44(2):678-687.

| | |
| --- | --- |
| Identifier | [10.1021/ci034266b](https://doi.org/10.1021/ci034266b) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Used by | `src/openchem/chem/tsei.py`, `src/openchem/chem/data/tsei_radii.json`, `tools/build_tsei_radii.py`, `tests/test_tsei.py` |

THE DEFERRAL THIS HALF-CLOSES. `chem/topology_analysis.py` records that a
"topological steric effect index" was deliberately absent because
"'steric index' genuinely names several mutually incompatible quantities
in the literature, there is no identity to check an implementation
against, and no reference value was found".

The second and third clauses are answered here: this paper defines ONE
quantity and prints reference values for it. THE FIRST STILL STANDS AND
SHAPES THE DESIGN -- Taft's Es, Hancock's Esc and Charton's nu are all
"steric parameters" and none is this one, so it ships as Cao-Liu TSEI and
never as a bare "steric index", the same call `chem/hlb.py` makes about
Griffin.

**EQ 7 IS NOT THE DEFINITION, AND THIS ENTRY SAID IT WAS.** The first
version of this note recorded

    TSEI = SUM over the substituent's heavy atoms of 1 / L_i^3

which the paper derives one line after "For any alkyl, it only contains
carbon and hydrogen atoms. When its hydrogen atoms are ignored, eq 4 also
can be simplified to eq 6". The general quantity is eq 4, with the atom's
covalent radius over the SUMMED BOND LENGTHS to the reaction centre, and
eq 8a states it in the relative form the paper prints. The two agree
exactly on an all-carbon path and nowhere else: the paper's own worked
example puts a first-tier chlorine at 1.4190, where eq 7 gives 1.000.
Corrected in `chem/tsei.py`; the account is in that module's docstring.

THE ORACLE IS THE PRINTED TABLES, NOT THE CORRELATIONS. The paper reports
r = 0.9912 against photoelectron-spectroscopy dihedral angles for 7
alkylbiphenyls and 0.9845 against force-field angles for 78, which is a
behavioural check worth having -- but a correlation is weak against a
transcription error, since a systematically wrong implementation can
still correlate. Table 1 prints exact TSEI for normal alkyls n = 1..20
converging on 1.2009; Table 6 prints values for the halogens, the ethers
and the branched alkyls. **18 of the 19 reachable printed values
reproduce.**

THE NINETEENTH IS RECORDED RATHER THAN CHASED. Table 6 gives i-Pr as
1.3752 where the traversal gives 1.2801; the paper's own text, Table 2
and every i-Pr-bearing row of Table 4 all say 1.2500 with hydrogens
ignored, which plus its seven hydrogens is 1.2801. 1.3752 is within
0.0002 of 1.3750, t-Bu's plain-additivity value in the table above it.

TWO CONVENTIONS AND TWO VARIANTS, EACH LABELLED BY THE PAPER ITSELF.
Tables 1, 2 and 4 ignore hydrogens (eq 6's simplification) while Table 6
includes them and its footnote c says so. And the paper's second-tier
figures "0.1250, 0.2500, and 0.3750" are a STRAW MAN it then rejects,
concluding that three carbons on one carbon contribute 6.5 times one
rather than three times -- t-Bu is 1.8125 in Table 2 and 1.8395 in Table
6, never 1.3750. Both choices are exposed as named options with the
paper's own preference as the default.

THE RADII COME FROM THE PAPER'S OWN REF 18, [source:langes15] Table 4.7,
which is held now. Seven of the 28 are ALSO recoverable by inverting a
TSEI value this paper prints, and the two routes agree to the last digit
-- including carbon's 77.2 rather than a rounded 77, which is the digit
this paper writes. `tools/build_tsei_radii.py` records which per element,
and `tests/test_tsei.py` keeps the inversion as a live cross-check.

### schott1989 — Comments on Hydrophile-Lipophile Balance Systems

<a id="schott1989"></a>

> H. Schott, 'Comments on Hydrophile-Lipophile Balance Systems', Journal of Colloid and Interface Science 1989;133(2):527-529.

| | |
| --- | --- |
| Identifier | J. Colloid Interface Sci. 133(2), December 1989, 527-529 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Used by | `src/openchem/chem/hlb.py`, `tests/test_hlb.py` |

**NO DOI.** The PDF carries none in its text layer and the article
predates routine assignment, so it is cited by volume and issue rather
than by an invented identifier -- the rule this registry adopted after
six citation errors all landed in the one field nothing could check.

IT SUPPLIES BOTH THE FORMULA AND THE REASON THE NAME IS AMBIGUOUS, which
is why one source closes a deferral recorded as "no formulas published,
no worked example... nothing to check a result against".

  Griffin, Eq. [1]   HLB = E / 5, E = weight percentage ethylene oxide
  Griffin, Eq. [2]   HLB = 881 p / (44.05 p + A), with A = 206.3 for
                     octylphenol and 186.3 for dodecanol -- the closed
                     form `tests/test_hlb.py` checks against
  Davies,  Eq. [3]   group values 0.33 (-CH2CH2O-), 1.9 (-OH), 0.475
                     (hydrocarbon carbons)

AND ITS CONCLUSION SHAPES THE IMPLEMENTATION rather than merely being
quoted: for surfactants whose sole hydrophilic moiety is polyoxyethylene
-- over 73% of US nonionic surfactant production -- "the Davies scale
differs substantially from the Griffin scale in the entire range of
practical applications", and "the Davies scale is unsuitable for most
nonionic surfactants". So "HLB" names two incompatible quantities, and
only Griffin ships, under that name.

Its opening sentence is also the applicability predicate: Griffin defined
HLB "for nonionic surfactants with polyoxyethylene as the sole
hydrophilic moiety". That is a structural condition, and `hlb.py` answers
it per molecule instead of carrying it as prose.

### guo2006 — Calculation of hydrophile-lipophile balance for polyethoxylated surfactants by group contribution method

<a id="guo2006"></a>

> X. Guo, Z. Rong & X. Ying, 'Calculation of hydrophile-lipophile balance for polyethoxylated surfactants by group contribution method', Journal of Colloid and Interface Science 2006;298:441-450.

| | |
| --- | --- |
| Identifier | [10.1016/j.jcis.2005.12.009](https://doi.org/10.1016/j.jcis.2005.12.009) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Used by | `src/openchem/chem/hlb.py` |

**Why it is reference only.** It is a Davies/ECL treatment and mentions Griffin ZERO times, so it
cannot serve as the acceptance oracle for the Griffin implementation that
ships -- see the note below. Consulted, and deliberately not scored
against.

**REFERENCE ONLY, AND DELIBERATELY NOT THE ACCEPTANCE ORACLE.**

This paper was the obvious validation set -- 224 nonionic surfactants
across its Tables 3 to 5, including the classic Span and Tween series --
and using it that way would have been wrong. It mentions Griffin ZERO
times: it is a Davies/ECL group-contribution treatment, and its reference
column is manufacturer data, its own footnotes reading "The HLB values
are obtained from the data reported by BASF Corp." and "...by ICI
Americas Inc.", with Table 3's citing an unnamed reference.

Scoring a Griffin implementation against it would compare two scales that
[source:schott1989] shows differ substantially, and produce a
disagreement that reads as an implementation bug. `hlb.py` checks against
Schott's closed form instead.

What it is cited FOR: that the scales are not interchangeable (its Table
2 gives Davies-vs-ECL error), its group-number tables, and as the source
a Davies implementation would start from if one is ever wanted.

### stovall2015 — Abraham model correlations for estimating solute transfer of neutral molecules into anhydrous acetic acid from water and from the gas phase

<a id="stovall2015"></a>

> D. M. Stovall, A. Schmidt, C. Dai, S. Zhang, W. E. Acree Jr & M. H. Abraham, 'Abraham model correlations for estimating solute transfer of neutral molecules into anhydrous acetic acid from water and from the gas phase', Journal of Molecular Liquids 2015;212:16-22, Eq. (6).

| | |
| --- | --- |
| Identifier | [10.1016/j.molliq.2015.08.042](https://doi.org/10.1016/j.molliq.2015.08.042) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Used by | `src/openchem/chem/data/abraham_solvents.json`, `tools/build_abraham_tables.py` |

THIS ENTRY EXISTS BECAUSE A DEFERRAL'S REASON ROTTED, and the reason is
worth keeping beside the numbers.

Acetic acid was asked for by name during the solubility work and was
REFUSED, on two recorded grounds: only PREDICTED coefficients existed
([source:bradley2015] predicts 202 further solvents and says of them they
should not be taken "as gospel"), and propagating that paper's own
out-of-bag errors put ordinary drugs at 1.34-2.04 log against this
module's 1.0 ceiling -- caffeine a factor of 110. The predicted table is
also the `c = 0` refit, which is the wrong parameterisation for the
solubility equation because it carries no intercept.

Both grounds are answered here. Eq. (6) is MEASURED over 68 compounds,
prints a standard error on every coefficient, and carries an intercept:

    log P = 0.175 + 0.174 E - 0.454 S - 1.073 A - 2.789 B + 3.725 V
    N = 68, SD = 0.182, R2 = 0.980, F = 612.4

Propagated the same way the refusal was, the measured errors give
aspirin 0.55, ibuprofen 0.47, paracetamol 0.61, benzene 0.19 -- against
1.57, 1.34, 1.76 and 0.51 for the predicted set.

TYPED FROM THE PDF, NOT FETCHED. It is not open access, which is why the
standard errors are carried in `solvent_standard_errors` rather than left
in prose: a future reader can check the transcription against the paper
without re-deriving which propagation was meant.

THE PAPER'S SD IS NOT THIS MODULE'S BOUND, and the two must not be
conflated. SD = 0.182 describes the FIT; `worst_case_uncertainty`
propagates the SOLUTE's own measurement disagreement. Caffeine is still
refused in acetic acid -- and in ethanol, toluene, hexane and chloroform
too, because its descriptors come from two literature sources that
disagree. That refusal is about caffeine and predates this entry.

### bradley2015 — Predicting Abraham model solvent coefficients

<a id="bradley2015"></a>

> J-C. Bradley, M. H. Abraham, W. E. Acree Jr & A. S. I. D. Lang, 'Predicting Abraham model solvent coefficients', Chemistry Central Journal / BMC Chemistry 2015;9:12, Table 1.

| | |
| --- | --- |
| Identifier | [10.1186/s13065-015-0085-4](https://doi.org/10.1186/s13065-015-0085-4) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Licence | CC BY 4.0 |
| Used by | `src/openchem/chem/data/abraham_solvents.json`, `src/openchem/chem/abraham.py`, `tools/build_abraham_tables.py` |

ONLY THE 91 MEASURED SOLVENTS SHIP. The paper also predicts coefficients
for the rest and says of those they should not be taken 'as gospel' -- see
[source:abraham_predicted_solvents], which is refused with that reason.

The paper considers 293 solvents in TOTAL (sustainable, classic and
measured), of which 91 are measured, so 202 are predicted-only and the
article tabulates 118 of them. '293 further solvents' appeared in four
documents here and was wrong in all four: it was written from memory of the
abstract rather than from the sentence.

### delaney2004 — ESOL: Estimating Aqueous Solubility Directly from Molecular Structure

<a id="delaney2004"></a>

> J. S. Delaney, 'ESOL: Estimating Aqueous Solubility Directly from Molecular Structure', J. Chem. Inf. Comput. Sci. 2004, 44, 1000-1005.

| | |
| --- | --- |
| Identifier | [10.1021/ci034243x](https://doi.org/10.1021/ci034243x) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `delaney2004.pdf` (not checked) |
| Used by | `src/openchem/chem/solubility.py`, `benchmarks/solubility/score.py`, `benchmarks/solubility/fetch.py` |

VERIFIED AGAINST THE PDF, which also supplied the DOI this entry lacked
while it was reconstructed from how the repo refers to it. The paper's own
running header reads "J. Chem. Inf. Comput. Sci., Vol. 44, No. 3, 2004" and
it self-cites as 44, 1000-1005 with doi 10.1021/ci034243x.

THE LOAD-BEARING CLAIM HOLDS EXACTLY, counted over the full text: the words
ionization, ionisation, amine, salt and pKa occur **zero** times, and so
does "pH". That is why ESOL cannot tell a base from a neutral of the same
size and lipophilicity, and why the base bias measured against it is a
domain limit rather than a fixable defect.

Its fitting set is `dataset-G` inside AqSolDB ([source:aqsoldb]), which is
what makes the de-leaking in `benchmarks/solubility/` necessary.

### jenkins1999 — Relationships among Ionic Lattice Energies, Molecular (Formula Unit) Volumes, and Thermochemical Radii

<a id="jenkins1999"></a>

> H. D. B. Jenkins, H. K. Roobottom, J. Passmore & L. Glasser, 'Relationships among Ionic Lattice Energies, Molecular (Formula Unit) Volumes, and Thermochemical Radii', Inorg. Chem. 1999, 38, 3609.

| | |
| --- | --- |
| Identifier | Inorg. Chem. 1999, 38, 3609 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `jenkins1999.pdf` (not checked) |
| Used by | `src/openchem/chem/lattice_energy.py` |

The volume-based correlation `U = 2I(alpha/V^(1/3) + beta)`, which needs
only the formula-unit volume and so answers for polyatomic ions that
Kapustinskii refuses by name. Validated over Tables 2 and 3 taking the CRC
Handbook column as the target ([source:crc_handbook]) and the
crystallographic volume as the input, so neither side is the paper's own
estimate: 26 salts, mean deviation 3.3%, worst 7.7%.

The MX2 and M2X coefficient sets CROSS near V^(1/3) = 0.34, so a test point
chosen there proves nothing -- pick from where the data lives.

### bolovinos1984 — Absolute vacuum ultraviolet absorption spectra of some gaseous azabenzenes

<a id="bolovinos1984"></a>

> A. Bolovinos, P. Tsekeris, J. Philis, E. Pantos & G. Andritsopoulos, 'Absolute vacuum ultraviolet absorption spectra of some gaseous azabenzenes', J. Mol. Spectrosc. 1984, 103, 240-256, Tables I and III.

| | |
| --- | --- |
| Identifier | [10.1016/0022-2852(84)90051-1](https://doi.org/10.1016/0022-2852(84)90051-1) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `bolovinos1984.pdf` (not checked) |
| Used by | `benchmarks/uvvis/reference.json`, `benchmarks/uvvis/README.md` |

Direct absolute measurements, used as the UV-Vis reference where they exist.

### lorentzon1995 — A CASPT2 study of the valence and lowest Rydberg electronic states of benzene and phenol

<a id="lorentzon1995"></a>

> J. Lorentzon, P-A. Malmqvist, M. Fulscher & B. O. Roos, 'A CASPT2 study of the valence and lowest Rydberg electronic states of benzene and phenol', Theor. Chim. Acta 1995, 91, 91-108.

| | |
| --- | --- |
| Identifier | [10.1007/BF01113865](https://doi.org/10.1007/BF01113865) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `lorentzon1995.pdf` (not checked) |
| Used by | `benchmarks/uvvis/README.md` |

**Why it is reference only.** Consulted for a benzene oscillator strength and found NOT to contain the
value that had been attributed to it, so nothing from it is scored.

A NEAR MISS WORTH KEEPING. A value of 1.25 was about to be written into the
UV-Vis reference citing this paper; the string does not occur anywhere in
it. What it says is that experimental values are 'scattered in the range
0.6-1.05', that its own graphical integration gives 0.80, and that the 0.80
includes the A2u Rydberg band.

Refusing to write 1.25 in is the only reason this did not become a wrong
number with a citation attached -- which is worse than an unsourced one,
because it stops looking like a question. The benzene entry in
`benchmarks/uvvis/reference.json` is marked `unsourced` instead, and
`tests/test_docs_are_current.py` has a predicate that fails if that ever
silently changes.

### moreland1974 — 13C Nuclear Magnetic Resonance Spectra of Cinchona Alkaloids

<a id="moreland1974"></a>

> C. G. Moreland, A. Philip & F. I. Carroll, '13C Nuclear Magnetic Resonance Spectra of Cinchona Alkaloids', J. Org. Chem. 1974, 39, 2413.

| | |
| --- | --- |
| Identifier | [10.1021/jo00930a020](https://doi.org/10.1021/jo00930a020) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Local copy | `moreland1974.pdf` (not checked) |
| Used by | `src/openchem/chem/nmr_hybrid.py`, `benchmarks/nmr/literature_shifts.py` |

The assigned CDCl3 quinine table, which is the stress case for the NMR hybrid predictor.

### kendall2008 — J. Kendall, R. McDonald, M. J. Ferguson & R. R. Tykwinski, Org. Lett. 2008, 10, 2163.

<a id="kendall2008"></a>

> J. Kendall, R. McDonald, M. J. Ferguson & R. R. Tykwinski, Org. Lett. 2008, 10, 2163.

| | |
| --- | --- |
| Identifier | [10.1021/ol800583r](https://doi.org/10.1021/ol800583r) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `tests/test_crystal.py`, `tests/fixtures/cif/1504676.cif` |

The publication behind COD 1504676, one of the six CIF fixtures. See [source:cod].

### bravetti2023 — Leucopterin, the white pigment in butterfly wings: structural analysis by PDF fit, FIDEL fit, Rietveld refinement, solid-state NMR and DFT-D

<a id="bravetti2023"></a>

> F. Bravetti, L. Tapmeyer, K. Skorodumov, E. Alig, S. Habermehl, R. Huhn, S. Bordignon, A. Gallo, C. Nervi, M. R. Chierotti & M. U. Schmidt, 'Leucopterin, the white pigment in butterfly wings: structural analysis by PDF fit, FIDEL fit, Rietveld refinement, solid-state NMR and DFT-D', IUCrJ 2023, 10, 448-463.

| | |
| --- | --- |
| Identifier | [10.1107/S2052252523004281](https://doi.org/10.1107/S2052252523004281) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `tests/fixtures/cif/1569411.cif`, `tests/fixtures/cif/SOURCES.md` |

A REQUIRED ATTRIBUTION, not merely a courtesy. Unlike the other five CIF
fixtures, COD 1569411's header states that the original data were provided
by IUCr Journals and that the file 'may be used within the scientific
community so long as proper attribution is given to the journal article
from which the data were obtained'. That article is this one.

It is registered here deliberately: the DOI sweep excludes
`tests/fixtures/cif/*.cif`, because those DOIs belong to the depositors
rather than to us, and this is the one that carries an obligation anyway.

### kaya2022 — On the Prediction of Lattice Energy with the Fukui Potential: Some Supports on Hardness Maximization in Inorganic Solids

<a id="kaya2022"></a>

> S. Kaya, A. Robles-Navarro, E. Mejia, T. Gomez & C. Cardenas, 'On the Prediction of Lattice Energy with the Fukui Potential: Some Supports on Hardness Maximization in Inorganic Solids', J. Phys. Chem. A 2022, 126, 4507-4516, Table 3.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpca.1c09898](https://doi.org/10.1021/acs.jpca.1c09898) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-17 |
| Local copy | `kaya2022.pdf` (not checked) |
| Used by | `tests/test_lattice_energy.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

Table 3's "Exp U" column is the target every Kapustinskii estimate in this
project is scored against. **Verified value by value: 35 of the 36 shipped
salts were located in the paper and all 35 match exactly.**

FOUND BY BEING WRONG ABOUT IT TWICE. `kaya2022.pdf` was first assumed to be
[source:gutmann_frontiers2022] because the filename matched that DOI's year;
on discovering it was not, it was written off as unrelated -- when it is in
fact cited by `tests/test_lattice_energy.py` and by
`docs/SCIENTIFIC_LIMITATIONS.md`. A file can be the wrong answer to one
question and the right answer to another.

**AND THE AUTHOR-YEAR SWEEP COULD NOT HAVE CAUGHT IT.** That check (in
CLAUDE.md, under the sources section) greps a fixed alternation of surnames,
and "Kaya" was not in it -- so it finds only sources whose authors somebody
already thought of. That is the real limit of the non-DOI half of the
coverage story, and the reason this entry exists is that the CRC Handbook's
provenance was being chased for an unrelated reason.

### ran2002 — Estimation of aqueous solubility of organic compounds by using the general solubility equation

<a id="ran2002"></a>

> Y. Ran, Y. He, G. Yang, J. L. H. Johnson & S. H. Yalkowsky, 'Estimation of aqueous solubility of organic compounds by using the general solubility equation', Chemosphere 48 (2002) 487-509.

| | |
| --- | --- |
| Identifier | [10.1016/S0045-6535(02)00118-2](https://doi.org/10.1016/S0045-6535(02)00118-2) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `ran2002.pdf` (not checked) |
| Used by | `docs/VALIDATION.md`, `benchmarks/solubility/score.py` |

**Why it is reference only.** Nothing here implements the General Solubility Equation. It is registered
because `docs/VALIDATION.md` PUBLISHES a "GSE (published baseline)" row and
`benchmarks/solubility/score.py` reports against it, so a reader is owed a
way to find out what the GSE is. The numbers themselves come from
[source:llinas2020]'s own GSE column, not from this paper.

**THIS PAPER EVALUATES THE GSE, IT DOES NOT DEFINE IT**, and the
distinction is the paper's own: its abstract says "the general solubility
equation (GSE) proposed by Jain and Yalkowsky was used to estimate aqueous
solubility of ...". So citing it as the origin of the GSE would be one
attribution too far -- it is a large-scale test of the method by a group
including Yalkowsky.

The DOI is DERIVED from the PII printed in the paper (S0045-6535(02)00118-2)
via Elsevier's deterministic mapping, rather than read off the page; the
journal, volume, pages and year are read directly.

Note the GSE needs a MEASURED MELTING POINT, which this project does not
have and cannot supply -- which is why the baseline is reported rather than
reproduced.

### trott_olson2010 — AutoDock Vina: Improving the Speed and Accuracy of Docking with a New Scoring Function, Efficient Optimization, and Multithreading

<a id="trott_olson2010"></a>

> O. Trott & A. J. Olson, 'AutoDock Vina: Improving the Speed and Accuracy of Docking with a New Scoring Function, Efficient Optimization, and Multithreading', J. Comput. Chem. 2010, 31(2), 455-461.

| | |
| --- | --- |
| Identifier | [10.1002/jcc.21334](https://doi.org/10.1002/jcc.21334) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-17 |
| Used by | `src/openchem/ui/panels/docking_panel.py`, `docs/USER_GUIDE.md` |

**THE SCORING-FUNCTION ERROR THE POSE TABLE'S TOOLTIP QUOTES.** Read from
the open-access copy at PMC3041641 (NIH-funded, so no paywall), Results
and Discussion, verbatim:

    "Vina achieves a comparatively low standard error of 2.85 kcal/mol"

It is the standard error of PREDICTED AGAINST EXPERIMENTAL free energies
of binding -- Figure 7 plots exactly that -- over the paper's own
190-complex set, using the predicted bound conformations. The same
paragraph gives 2.75 kcal/mol for the 116 complexes not in PDBbind.

**IT IS THE AUTHORS' FIGURE FOR THEIR SET AND THEIR PROTOCOL, not a
universal error bar**, which is why the tooltip attributes it rather than
stating it flatly. Vina's own accuracy on this project's redocking set is
a different measurement and is recorded in `chem/binding_site.py`.

**THIS ENTRY EXISTS BECAUSE THE NUMBER WAS NEARLY SHIPPED FROM MEMORY.**
It was written into a draft tooltip with no source, spotted, and removed
on the grounds that no `2.85` anywhere in this tree was a docking figure
(every one is NMR ppm or unrelated) and `[source:autodock_vina]` recorded
no error. Checking afterwards showed the remembered number was RIGHT --
which is the point rather than a reprieve: it was unverifiable at the time
and a tooltip is exactly where an unsourced figure acquires false
authority. Being correct by luck is not a method. See
[source:sci_downloads_note] for the same lesson from the other direction.

`[source:autodock_vina]` is the software; this is the paper that carries
the claim.

### gasteiger1980 — Iterative Partial Equalization of Orbital Electronegativity -- A Rapid Access to Atomic Charges

<a id="gasteiger1980"></a>

> J. Gasteiger & M. Marsili, 'Iterative Partial Equalization of Orbital Electronegativity -- A Rapid Access to Atomic Charges', Tetrahedron 1980, 36, 3219-3228.

| | |
| --- | --- |
| Identifier | [10.1016/0040-4020(80)80168-2](https://doi.org/10.1016/0040-4020(80)80168-2) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `gasteiger1980.pdf` (not checked) |
| Used by | `src/openchem/chem/electronic_properties.py`, `src/openchem/chem/dipole.py`, `src/openchem/chem/descriptor_providers.py` |

CHECKED AGAINST THE PAPER'S OWN TABLE 3, which is the upgrade from
`citation`. That table prints PEOE charges on carbon in millielectrons for
17 compounds and 22 values; `tests/test_gasteiger_charges.py` holds all 22.
RDKit's implementation reproduces them:

    mean -1.9 me    MAE 2.1 me    max |diff| 8.6 me

The paper prints whole millielectrons, so +-0.5 me is rounding before
anything else. The three largest deviations (H2CO, *CH3CF3, CH3*CHO) are
pi-containing or heavily fluorinated -- where the abstract itself scopes
the method to "sigma-bonded and nonconjugated pi-systems".

THAT AGREEMENT WAS NOT ASSUMED. A library's implementation is not always
the paper's -- RDKit's own SA and NP scores document divergences from Ertl
in their headers -- so both outcomes were written down first: disagreement
would have been recorded as a finding with numbers and this entry left at
`citation`.

TABLE 3 WAS READ FROM A 320 dpi RENDER. This scan's text layer is badly
damaged; it gives the paper's own page range as "3219 to 3288" where ten
pages from 3219 is 3228, which is what `citation` above says.

PEOE, reached through RDKit's rdPartialCharges.ComputeGasteigerCharges. It
backs `gasteiger_charge_at_ph`, the dipole calculator's charge model and
`orbital_electronegativity`.

THE SIGMA COMPONENT. `orbital_electronegativity` offers a pi one as well now,
on [source:marsili1980]'s own parameters rather than by relabelling this one
-- they are different quantities on different tables, and nitrogen's two rows
alone are 7.95 against 4.54. What is still not offered is the pi-charge
ITERATION; see that entry and [source:gasteiger1985].

REGISTERED IN A BACKFILL, AND THE HOLE IT CLOSES IS THE INTERESTING PART.
This method has backed shipped calculators for the life of the project and
had NO registry entry, because the coverage sweep greps a fixed alternation
of surnames and Gasteiger was never in it -- that check finds only authors
somebody already thought of. Wildman, Ertl, Baell and Brenk were missing for
the same reason; all five landed together.

### halgren1996_mmff2 — Merck Molecular Force Field. II. MMFF94 van der Waals and Electrostatic Parameters for Intermolecular Interactions

<a id="halgren1996_mmff2"></a>

> T. A. Halgren, 'Merck Molecular Force Field. II. MMFF94 van der Waals and Electrostatic Parameters for Intermolecular Interactions', J. Comput. Chem. 1996, 17(5-6), 520-552.

| | |
| --- | --- |
| Identifier | Journal of Computational Chemistry, Vol. 17, Nos. 5 & 6, 520-552 (1996) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-13 |
| Local copy | `halgren1996_II.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

CHECKED AGAINST THE PAPER'S OWN TABLE V (pp. 533-534), which prints MMFF94
atom types and charges for 20 small molecules and ions. Every row is in
`tests/fixtures/mmff94_halgren1996_table5.csv`, transcribed from a 200-400
dpi render, and RDKit's `GetMMFFPartialCharge` reproduces every charge AND
every atom type of 19 of the 20 to the three decimals printed. The charge
model is this paper's eq. (7): formal charge plus bond-charge increments.

TWO DEFECTS ARE THE PAGE'S, and both are kept as printed and asserted:
- imidazole's ring hydrogens are printed as type 15; RDKit types them 5,
  like every other aromatic C-H in the table, and the charge agrees.
- the zwitterion -O2C(CH2)6NH3+ prints its carboxylate carbon as 0.900,
  where the same table's acetate row prints 0.906 for the same types in the
  same bonding, and eq. (7) makes those one number. RDKit gives 0.906.
  NOT flagged by the paper: the row's footnote (o) sits on the Abraham
  column. That was first misread as marking the MMFF value "inferred", and
  caught by rendering the row at 400 dpi.

It backs the MMFF94 method of `gasteiger_charge_at_ph`. The table's
Gasteiger column is SYBYL 5.5's implementation and differs from RDKit's
(methanol O -0.398 against -0.400, acetic acid C +0.256 against +0.300), so
it is not used to check anything; see [source:gasteiger1980] for the check
that is. Its QEq column is Cerius 3.2 on MP2 geometries, and is no oracle
for any QEq this application might add.

The PDF carries no DOI (typeset 1996); the identifier is what page 1 prints.

### halgren1996_mmff1 — Merck Molecular Force Field. I. Basis, Form, Scope, Parameterization, and Performance of MMFF94

<a id="halgren1996_mmff1"></a>

> T. A. Halgren, 'Merck Molecular Force Field. I. Basis, Form, Scope, Parameterization, and Performance of MMFF94', J. Comput. Chem. 1996, 17(5-6), 490-519.

| | |
| --- | --- |
| Identifier | Journal of Computational Chemistry, Vol. 17, Nos. 5 & 6, 490-519 (1996) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `halgren1996_I.pdf` (not checked) |
| Used by | `src/openchem/chem/geometry_analysis.py` |

CHECKED: the paper's identity, from page 1 of the PDF: title, author, journal, volume and issue
and pages 490-519 are printed there, and so is the abstract that the explainer for Geometry quotes
from (MMFF94 derived primarily from high-quality computational data: ca. 500 structures optimized at
HF/6-31G*, 475 at MP2/6-31G*, and further sets evaluated at higher levels; intended as a combined
organic/protein force field).

NOT CHECKED: any number in the paper, and the energy this application reports. The MMFF94 energy in
`Geometry` is computed by RDKit's port (see [source:tosco2014]), whose agreement with MMFF94 reference
energies is not re-measured here. `verification` stays `citation` for that reason, and it is the
charge paper, [source:halgren1996_mmff2], whose numbers were checked against its own Table V.

The PDF carries no DOI (typeset 1996); the identifier is what page 1 prints.

### bondi1964 — van der Waals Volumes and Radii

<a id="bondi1964"></a>

> A. Bondi, 'van der Waals Volumes and Radii', J. Phys. Chem. 1964, 68(3), 441-451.

| | |
| --- | --- |
| Identifier | [10.1021/j100785a001](https://doi.org/10.1021/j100785a001) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `bondi1964.pdf` (not checked) |
| Used by | `src/openchem/chem/vdw_radii.py`, `src/openchem/chem/steric.py`, `src/openchem/chem/surface_analysis.py`, `src/openchem/chem/projection_geometry.py` |

THE PDF PRINTS NO DOI (typeset 1964, before DOIs existed), so the identifier is not read from the file: it is Crossref's DOI for this journal, volume and first page (queried 2026-10-11), and its title, author, journal, volume and pages match what page 1 of the PDF prints.

CHECKED, AND THE NUMBERS THE APPLICATION USES: Table I (the nonmetals' mean radii, single-bonded forms) was read from
the page image, and Table XIV (the main-group metals from critical volumes) from its page; every value in
`chem/vdw_radii.py` is held to them by `tests/test_vdw_radii.py`. Cross-checked against Poater et al.'s Table 1
([source:poater2009]), which prints the same Bondi column and its x 1.17 values, and against Mantina et al.'s Table 9
([source:mantina2009]), which differs from the paper in two places that the paper settles (bromine: Table I 1.85,
Mantina 1.83; lithium: Table XIV 1.82, Mantina 1.81). Bondi's running text says 1.97 for iodine where his Table I says
1.98; the table is used. The paper also gives aromatic carbon 1.77 and aromatic hydrogen 1.00, which a single radius
per element does not carry, and says outright that its radii "have been selected for the calculation of volumes"
and "may not always be suitable for the calculation of contact distances in crystals" (quoted by Rowland and Taylor).

**RDKIT'S TABLE IS NOT THIS LIST, AND THE APPLICATION CALLS IT "BONDI".** `rdkit.Chem.GetPeriodicTable().GetRvdw` gives
H 1.20, C 1.70, S 1.80 (equal to the paper) but N 1.60, O 1.55, F 1.50 and P 1.95 (larger than the paper's 1.55, 1.52,
1.47 and 1.80). Measured 2026-10-11 on small molecules, the difference in a van der Waals or accessible area is at
most about 2% (trifluoromethane +2.3% at probe 0, +1.4% at probe 1.4; benzene, which has only C and H, 0.0%), so
the numbers are close but the label is not exact. This row records what the paper says; the application's
`radii = "bondi"` provenance label and the code comments that say "Bondi" are a separate question left open.

NOT CHECKED: Bondi's group increments for volume and area (the paper's later tables), which this application does
not use.

### shrake1973 — Environment and exposure to solvent of protein atoms. Lysozyme and insulin

<a id="shrake1973"></a>

> A. Shrake & J. A. Rupley, 'Environment and exposure to solvent of protein atoms. Lysozyme and insulin', J. Mol. Biol. 1973, 79(2), 351-371.

| | |
| --- | --- |
| Identifier | [10.1016/0022-2836(73)90011-9](https://doi.org/10.1016/0022-2836(73)90011-9) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `Environment-and-exposure-to-solvent-of-protein-atoms-Lysozyme-and-insulin.pdf` (not checked) |
| Used by | `src/openchem/chem/sasa.py`, `src/openchem/chem/surface_analysis.py` |

THE PDF PRINTS NO DOI (typeset 1973, before DOIs existed), so the identifier is not read from the file: it is Crossref's DOI for this journal, volume and first page (queried 2026-10-11), and its title, author, journal, volume and pages match what page 1 of the PDF prints.

The PDF is a scan whose text layer is OCR: it reads the first page number as "361", where the paper's pages are
351-371, so numbers were checked against the printed page and Crossref, not the OCR alone.

CHECKED: the method. Like Lee and Richards (1971) it describes the protein as a set of solvated van der Waals
spheres, represents each sphere's surface by a set of 92 nearly equally spaced test points, and takes an atom's
exposure to be the part of its solvated sphere whose test points are not occluded by other atoms; the solvated
radius is the atom's van der Waals radius plus the solvent's (1.4 A). That paper used Pauling's radii, where Lee
and Richards had used Bondi's.

NOT CHECKED: any of the paper's results for lysozyme and insulin. The application uses a different point set (a
Fibonacci spiral of 2000 points per atom, measured to about 0.3% from a 200,000-point reference) and a different
radius table; what it shares with the paper is the idea.

### tolman1977 — Steric effects of phosphorus ligands in organometallic chemistry and homogeneous catalysis

<a id="tolman1977"></a>

> C. A. Tolman, 'Steric effects of phosphorus ligands in organometallic chemistry and homogeneous catalysis', Chem. Rev. 1977, 77(3), 313-348.

| | |
| --- | --- |
| Identifier | [10.1021/cr60307a002](https://doi.org/10.1021/cr60307a002) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `tolman1977.pdf` (not checked) |
| Used by | `src/openchem/chem/steric.py` |

THE PDF PRINTS NO DOI (typeset 1977, before DOIs existed), so the identifier is not read from the file: it is Crossref's DOI for this journal, volume and first page (queried 2026-10-11), and its title, author, journal, volume and pages match what page 1 of the PDF prints.

CHECKED: the definition of the ligand cone angle (the apex angle of a cylindrical cone centred 2.28 A from the
centre of the phosphorus atom that just touches the van der Waals radii of the outermost atoms of a space-filling
model, with substituents folded back to the smallest cone; for an unsymmetrical ligand the angle is the average of its
three substituents' cone angles, written as 2/3 of the sum of the half-angles) and Appendix B's list of values, which includes PH3 87, PMe3 118, PEt3 132, PPh3 145, PCy3
170 and P(t-Bu)3 182 degrees. The application's free-ligand values (86.4, 117.2, 146.3, 163.8, 169.6, 193.7) have the
same ordering and correlate with these at r = 0.977 (measured 2026-10-11).

NOT CHECKED: the paper's electronic parameter and its equilibrium data. The application computes the EXACT cone angle
([source:bilbrey2013]), not Tolman's, and uses Tolman only as the ranking reference.

### bilbrey2013 — Exact ligand cone angles

<a id="bilbrey2013"></a>

> J. A. Bilbrey, A. H. Kazez, J. Locklin & W. D. Allen, 'Exact ligand cone angles', J. Comput. Chem. 2013, 34(14), 1189-1197.

| | |
| --- | --- |
| Identifier | [10.1002/jcc.23217](https://doi.org/10.1002/jcc.23217) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `bilbrey2013.pdf` (not checked) |
| Used by | `src/openchem/chem/steric.py` |

THE PDF PRINTS ITS OWN DOI on its first page (10.1002/jcc.23217), which matches Crossref's record (queried 2026-10-11).

CHECKED: the method (the exact cone angle is the apex angle of the most acute right circular cone, with its apex at
the metal, that contains the entire ligand), why it replaces Tolman's (a fixed 2.28 A bond length, an assumed
tetrahedral phosphorus, free folding of the ligand), and that for PPh3 the exact angle is 25 degrees larger than
Tolman's 145, i.e. about 170, which is the 'published' value the application's own tests compare against.

NOT CHECKED: the paper's tables of computed angles beyond PPh3 and P(i-Bu)3, and the optimisation algorithm's
details; the application's solver is its own and is checked by its tests.

### poater2009 — SambVca: A Web Application for the Calculation of the Buried Volume of N-Heterocyclic Carbene Ligands

<a id="poater2009"></a>

> A. Poater, B. Cosenza, A. Correa, S. Giudice, F. Ragone, V. Scarano & L. Cavallo, 'SambVca: A Web Application for the Calculation of the Buried Volume of N-Heterocyclic Carbene Ligands', Eur. J. Inorg. Chem. 2009, 1759-1766.

| | |
| --- | --- |
| Identifier | [10.1002/ejic.200801160](https://doi.org/10.1002/ejic.200801160) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `poater2009.pdf` (not checked) |
| Used by | `src/openchem/chem/steric.py` |

THE PDF PRINTS ITS OWN DOI on its first page (10.1002/ejic.200801160), which matches Crossref's record (queried 2026-10-11).

CHECKED: the definition of the buried volume (%VBur), the share of the space occupied by the ligand in the first
coordination sphere of the metal; Table 1's Bondi and Bondi x 1.17 radii (H 1.40, C 1.99, N 1.81, O 1.78, F 1.72,
P 2.11 scaled); and the paper's recommendation to use the Bondi radii scaled by 1.17 with a sphere radius of 3.5 A.
It sets the metal-NHC distance at 2.00 A and notes 2.28 A is Tolman's value for phosphines.

NOT CHECKED: the web application itself, or the paper's correlation study. This application's %Vbur follows these
conventions but is its own grid calculation, and uses RDKit's radii times 1.17 (see [source:bondi1964] for how
RDKit's table differs from Bondi's).

### clavier2010 — Percent buried volume for phosphine and N-heterocyclic carbene ligands: steric properties in organometallic chemistry

<a id="clavier2010"></a>

> H. Clavier & S. P. Nolan, 'Percent buried volume for phosphine and N-heterocyclic carbene ligands: steric properties in organometallic chemistry', Chem. Commun. 2010, 46, 841-861.

| | |
| --- | --- |
| Identifier | [10.1039/b922984a](https://doi.org/10.1039/b922984a) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `clavier2010.pdf` (not checked) |
| Used by | `src/openchem/chem/steric.py` |

THE PDF PRINTS ITS OWN DOI on its first page (10.1039/b922984a), which matches Crossref's record (queried 2026-10-11).

CHECKED: the parameters it states for SambVca calculations: a sphere radius of 3.50 A, metal-ligand distances of both
2.00 and 2.28 A, hydrogen atoms omitted, and scaled Bondi radii as Cavallo recommends; and its finding that the cone
angle and the buried volume are linearly related for phosphines (R2 = 0.96 at 2.28 A, for the set it studied).

NOT CHECKED: the review's tables for individual ligands. The application's own correlation with Tolman's angles is
measured separately (see [source:tolman1977]).

### batsanov2001 — Van der Waals Radii of Elements

<a id="batsanov2001"></a>

> S. S. Batsanov, 'Van der Waals Radii of Elements', Inorganic Materials 2001, 37(9), 871-885 (translated from Neorganicheskie Materialy 37(9), 1031-1046).

| | |
| --- | --- |
| Identifier | [10.1023/a:1011625728803](https://doi.org/10.1023/a:1011625728803) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `batsanov2001.pdf` (not checked) |
| Used by | `tests/test_vdw_radii_provenance.py`, `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** It is not what the application implements. It is the table RDKit's van der Waals radii turned out to equal, which is why the surface and steric calculators' radii are not Bondi's (see docs/VDW_RADII_ASSESSMENT.md). Nothing here is built from it; a test holds RDKit's table equal to it so a dependency upgrade cannot change the radii unnoticed.

CHECKED: the paper's Table 9 ("System of the van der Waals radii of elements"; upper figures crystallographic, lower
figures equilibrium) and Table 1 (the radii of Pauling, Bondi, Zefirov, Gavezzotti, Wiberg and Rowland side by side),
read from the text layer of a publicly hosted copy, with title, author, journal, volume and pages matching
Crossref's record (queried 2026-10-11). The crystallographic figures were compared by program with RDKit's
`GetRvdw` for every element the table lists, 65 in all, and are equal in every case (fixture
`tests/fixtures/vdw/batsanov2001_table9.csv`). Table 1's Bondi row repeats Bondi's own values: F 1.47, Cl 1.75,
Br 1.85, I 1.98, O 1.52, S 1.80, N 1.55, C 1.70.

NOT CHECKED: the paper's argument and the other nine tables; hydrogen is not in Table 9. Alex's own copy was supplied
afterwards (`batsanov2001.pdf`, 15 pages) and matches the public copy read first. That RDKit's table IS Batsanov's is
an identification by exact agreement, not something RDKit or the Blue Obelisk Data Repository says.

### mantina2009 — Consistent van der Waals Radii for the Whole Main Group

<a id="mantina2009"></a>

> M. Mantina, A. C. Chamberlin, R. Valero, C. J. Cramer & D. G. Truhlar, 'Consistent van der Waals Radii for the Whole Main Group', J. Phys. Chem. A 2009, 113(19), 5806-5812.

| | |
| --- | --- |
| Identifier | [10.1021/jp8111556](https://doi.org/10.1021/jp8111556) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `mantina2009.pdf` (not checked) |
| Used by | `src/openchem/chem/vdw_radii.py` |

CHECKED: read. The sixteen radii the application uses for main-group elements Bondi gave none for (Be 1.53, B 1.92,
Al 1.84, Ca 2.31, Ge 2.11, Rb 3.03, Sr 2.49, Sb 2.06, Cs 3.43, Ba 2.68, Bi 2.07, Po 1.97, At 2.02, Rn 2.20, Fr 3.48,
Ra 2.83) are the abstract's own, held to it by `tests/test_vdw_radii.py`. The paper says its radii were determined
"in a way designed to be compatible with Bondi's scale" by correlating Bondi's radii with repulsive-wall distances from
relativistic coupled-cluster calculations. Its Table 9 lists Bondi's main-group radii beside its own correlation, and
its introduction records that Bondi's hydrogen 1.2 "describes well the size of H in H...H contacts, but for
interactions with other elements, the smaller value is more appropriate. Bondi had drawn similar conclusions, but he
favored using the higher value as a standard", and that it adopts Rowland and Taylor's 1.1 ([source:rowland1996]).

NOT CHECKED: the quantum-chemical method; the application uses only the sixteen results. Two of Table 9's "Bondi radius"
entries disagree with Bondi's paper (bromine 1.83, lithium 1.81; see [source:bondi1964]) and were not used.

### rowland1996 — Intermolecular Nonbonded Contact Distances in Organic Crystal Structures: Comparison with Distances Expected from van der Waals Radii

<a id="rowland1996"></a>

> R. S. Rowland & R. Taylor, 'Intermolecular Nonbonded Contact Distances in Organic Crystal Structures: Comparison with Distances Expected from van der Waals Radii', J. Phys. Chem. 1996, 100(18), 7384-7391.

| | |
| --- | --- |
| Identifier | J. Phys. Chem. 1996, 100(18), 7384-7391; the paper prints its code as S0022-3654(95)03141-8, so its DOI ends in jp953141 followed by a plus sign (10.1021/jp953141+), which the repository's DOI pattern cannot carry |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `rowland1996.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py` |

CHECKED, AND THE NUMBER THE APPLICATION USES: hydrogen 1.10, the value the docking module's contact table carries
(`pose_analysis._VDW_RADII`). The paper analyses intermolecular contacts in 28,403 organic crystal structures from the
Cambridge Structural Database, with hydrogen positions "normalized" to neutron C-H, N-H and O-H lengths (1.083, 1.009
and 0.983 angstrom), and finds Bondi's radii consistent with the data for every element "with the single exception of
hydrogen, for which his radius is higher ... by about 0.1 A". It resolves the apparent paradox itself: H...H contacts in
neutron structures support about 1.19, close to Bondi's value (Bondi's hydrogen was based largely on H...H contacts), and
only the H...O and H...N contacts, shortened by electrostatic attraction, require a smaller radius; 1.1 is "a weighted
average over several different types of H...X distribution" and is offered as "a better compromise" for transferability.
For O, F, S, Cl, Br and I the differences from Bondi are 0.04 A or less ("we will continue to use the Bondi values"); for
carbon and nitrogen they see "no reason to move away from Bondi's data" apart from N...N contacts.

THE CAVEAT THAT DECIDES WHERE IT APPLIES: this is a radius for CONTACT DISTANCES. Bondi chose his "for the calculation of
volumes" and warned they "may not always be suitable for the calculation of contact distances in crystals", so the
surface, volume and projection calculators keep hydrogen at 1.20 and only the contact table uses 1.10
(`docs/VDW_RADII_ASSESSMENT.md`).

NOT CHECKED: the paper's Tables 2 and 4 in detail.

### plip2015 — PLIP: fully automated protein-ligand interaction profiler

<a id="plip2015"></a>

> S. Salentin, S. Schreiber, V. J. Haupt, M. F. Adasme & M. Schroeder, 'PLIP: fully automated protein-ligand interaction profiler', Nucleic Acids Res. 2015, 43(W1), W443-W447.

| | |
| --- | --- |
| Identifier | [10.1093/nar/gkv315](https://doi.org/10.1093/nar/gkv315) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-11 |
| Used by | `docs/explainers/interaction_dynamics.md` |

**Why it is reference only.** Cited in the Interaction Analysis explainer for how rule-based interaction detection describes its own thresholds; no value or rule of the application comes from it.

CHECKED: identity against Crossref (title, five authors, journal, volume, issue, pages, year). The open-access full text
on PubMed Central was read through a page fetch on 2026-10-11, not from a PDF, and the explainer takes two statements
from it and nothing numeric: that PLIP is "rule-based" with geometric constraints, and that its thresholds "are taken
from literature and are thus knowledge based" and, "to account for low-quality structures and structural errors", some
"have been modified to be more permissive".

NOT CHECKED, AND NOT USED: any distance or angle. The paper's text gives none; they are in its supplementary data, which
was not read. The cutoffs of `interaction_analysis` are therefore NOT claimed to come from PLIP, and the explainer says
that no source is recorded for any individual number.

### tosco2011 — Open3DALIGN: an open-source software aimed at unsupervised ligand alignment

<a id="tosco2011"></a>

> P. Tosco, T. Balle & F. Shiri, 'Open3DALIGN: an open-source software aimed at unsupervised ligand alignment', J. Comput. Aided Mol. Des. 2011, 25(8), 777-783.

| | |
| --- | --- |
| Identifier | [10.1007/s10822-011-9462-9](https://doi.org/10.1007/s10822-011-9462-9) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `tosco2011_open3dalign.pdf` (not checked) |
| Used by | `src/openchem/chem/alignment.py` |

CHECKED: read in full (7 pages; the DOI is printed on page 1 and matches Crossref). The explainer's account of the
atom-based method is the paper's own: a cost matrix per heavy-atom pair from MMFF94 partial charges, an empirical
MMFF94 atom-type similarity matrix (1 = identity, 20 = maximum dissimilarity) and K = 20 binned distance histograms
(Eq. 1); minimisation by the Jonker-Volgenant linear assignment; ranking by how well intramolecular distances are
respected; alignment by Kearsley's RMS method weighted by atom-type similarity; a Gaussian-weighted score over the pairs
(Eq. 2, coefficients 2.0 and 5.0); iterative tuning of w1, w2, t and p; validation on Sutherland's eight datasets
(average RMSD below 0.8 angstrom for the mixed scheme, below 0.2 for half of them, roughly double with conformer
databases); misalignments on condensed heteroaromatics; the closing remark that highly flexible, diverse sets are not the
best fit for rigid superposition of precomputed conformations.

NOT CHECKED, AND NOT CLAIMED: that RDKit's `GetO3A` reproduces the paper's score (Eq. 2) or its cost function in
detail. RDKit documents its class as the "Open3DALIGN object", matched on "MMFF atom types and charges", with a
`Score()` called the "O3AScore". The application measured perfect self-overlay scores of 27.58 (ethanol), 45.00
(benzene) and 138.20 (caffeine), which are not values Eq. 2 would give for MMFF94 charges, so the two scores are treated as
different quantities. The Crippen-contribution variant the application falls back to for elements MMFF cannot type is
RDKit's own addition and is not in this paper. The mixed (pharmacophore) scheme, which gave the paper's best figures, is
not what the application calls.

### verlet1967 — Computer "Experiments" on Classical Fluids. I. Thermodynamical Properties of Lennard-Jones Molecules

<a id="verlet1967"></a>

> L. Verlet, 'Computer "Experiments" on Classical Fluids. I. Thermodynamical Properties of Lennard-Jones Molecules', Phys. Rev. 1967, 159, 98-103.

| | |
| --- | --- |
| Identifier | [10.1103/PhysRev.159.98](https://doi.org/10.1103/PhysRev.159.98) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `verlet1967_classical_fluids.pdf` (not checked) |
| Used by | `src/openchem/chem/molecular_dynamics.py` |

CHECKED: identity from page 1 (title, author, Physical Review volume 159, July 1967) and against Crossref; the PDF prints
no DOI, so the DOI is Crossref's. What the explainer takes from it: the integration scheme of Eq. 4,
r(t+h) = -r(t-h) + 2r(t) + f h^2 (for a system of 864 Lennard-Jones particles, in reduced units), with velocities from the
central difference of Eq. 6 (the paper says its error, about 1/1000, "gives rise to small irregularities in the total
energy which should be otherwise strictly constant"); that the starting velocities were chosen at random from a Gaussian
law with 300 steps needed to reach equilibrium, so the temperature is measured and not imposed; and that conservation of
the total energy was used as a check on the procedure.

NOT CHECKED: the thermodynamic results (the paper's subject), which the explainer does not use.

### swope1982 — A computer simulation method for the calculation of equilibrium constants for the formation of physical clusters of molecules: Application to small water clusters

<a id="swope1982"></a>

> W. C. Swope, H. C. Andersen, P. H. Berens & K. R. Wilson, 'A computer simulation method for the calculation of equilibrium constants for the formation of physical clusters of molecules: Application to small water clusters', J. Chem. Phys. 1982, 76, 637-649.

| | |
| --- | --- |
| Identifier | [10.1063/1.442716](https://doi.org/10.1063/1.442716) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `swope1982_water_clusters.pdf` (not checked) |
| Used by | `src/openchem/chem/molecular_dynamics.py` |

CHECKED: identity from page 1 (title, four authors, J. Chem. Phys. 76, 637, doi printed) and against Crossref. The
integration scheme the application uses is the one in this paper's APPENDIX, "Velocity form of the Verlet algorithm":
r(n+1) = r(n) + h v(n) + h^2 f(r(n))/2 and v(n+1) = v(n) + h [f(r(n+1)) + f(r(n))]/2, which the paper says are equivalent to
Verlet's equations and "retain the superior numerical precision of the summed form". The application's half-kick form
(v += a h/2; r += v h; new a; v += a h/2) reduces to exactly those two lines, checked algebraically.

NOT CHECKED: the paper's own subject (cluster equilibrium constants for water), which the explainer does not use. The paper
does not say the scheme is symplectic or name its error; the explainer claims neither on its authority.

### alvarez2013 — A cartography of the van der Waals territories

<a id="alvarez2013"></a>

> S. Alvarez, 'A cartography of the van der Waals territories', Dalton Trans. 2013, 42(24), 8617-8636.

| | |
| --- | --- |
| Identifier | [10.1039/C3DT50599E](https://doi.org/10.1039/C3DT50599E) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `alvarez2013_cartography.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** The most complete published set of van der Waals radii for the whole periodic table, read to settle what the docking contact table's metal entries mean; no value of the application comes from it.

CHECKED: identity against Crossref and the printed running head (Dalton Trans., 2013, 42, 8617-8636); the 20-page open-access
copy (CC BY-NC 3.0, deposited by the University of Barcelona) was downloaded and read through its text layer, Table 1 and
sections 4.1 and 5.1 and the discussion of Bondi's radii, not every page. Table 1 (radii in angstrom, with Bondi's and
Batsanov's beside it): Fe 2.44 (Bondi none, Batsanov 2.05), Zn 2.39 (Bondi 1.39, Batsanov 2.1), Mg 2.51 (1.73, 2.2), Na 2.50
(2.27, 2.4), K 2.73 (2.75, 2.8), Ca 2.62 (Batsanov 2.4), H 1.20 (from D...D contacts in neutron structures, O and N
excluded), C 1.77, N 1.66, O 1.50, F 1.46, P 1.90, S 1.89, Cl 1.82, Br 1.86, I 2.04. The paper defines its radius as the
leading edge of the van der Waals peak in the distribution of contact distances, a few tenths of an angstrom above the cutoff
for contacts, and says some of Bondi's radii (it names Mg, Ga, In, Tl, Sn, Pb, I, Kr, Xe, Cd, La, Pd, Pt, Hg and U) correspond to
a cutoff distance instead. It says differences of 0.1 angstrom or less should not be considered significant; that groups 6 to
12 have similar radii of about 2.4 in the 3d and 4d series; that no different van der Waals regions for high- and low-spin
Mn, Fe and Co could be found; and, on hydrogen, that Bondi's 1.20 "represents very well" the contacts in crystals, "without
modifying it as proposed by Rowland and Taylor".

NOT CHECKED: the fitting equations, the supplementary data, the f-block discussion and the comparison with ionic radii. The
file is not in the maintainer's library until it is added there under the name above.

### harding1999 — The geometry of metal-ligand interactions relevant to proteins

<a id="harding1999"></a>

> M. M. Harding, 'The geometry of metal-ligand interactions relevant to proteins', Acta Crystallogr. D 1999, 55, 1432-1443.

| | |
| --- | --- |
| Identifier | [10.1107/S0907444999007374](https://doi.org/10.1107/S0907444999007374) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `harding1999.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: identity against Crossref (title, volume 55, pages 1432-1443, 1999) and the printed running head; the whole text
layer of the 12-page copy was read, including Tables 1 to 7. What the application takes from it, each checked against the
printed table: the shortest metal-N/O/S distance in the survey is 1.81 angstrom (Table 5a, Cu-phenolate, "8 outliers,
1.81-1.95"), with Mn-phenolate 1.83, Fe-phenolate 1.84 and Fe-thiolate (sulfur's own shortest) 2.18, which is why
`METAL_DONOR_MIN_DISTANCE` is 1.8; the mean M-N-C angle at a coordinated imidazole is 126 (2), 131 (6) and 126 (3) degrees
for the paper's three search queries and 128 (5) over all 201 observations (range 113-149; Table 6b); the geometry that
follows from it (the metal 3.0-3.4 angstrom from the donor's neighbouring carbons) was measured here on an MMFF94 imidazole,
not read from the paper; Ca...O up to 2.80 angstrom and Mg...O up to 2.45 were accepted as
bonds when the structures were retrieved (section 2). The distances the tests use are the paper's means: Zn-N(imidazole)
2.00, Fe-N 2.08, Mn-N 2.19, Cu-N 1.99 and Ca-N 2.44 (one observation) from Table 6a, and Mg-O(water) 2.07 from Table 2.

NOT CHECKED: the figures, the search queries, and the discussion of oxidation state and coordination number beyond what the
tables say. The paper covers Ca, Mg, Mn, Fe, Cu and Zn with N, O and S donors only: it has nothing on Na, K, Co or Ni, nor
on fluorine as a donor, so those are not supported by it. Magnesium's imidazole-nitrogen distance is not in this paper (Table
6a lists none); the Mg tests use its water oxygen distance.

### harding2000 — The geometry of metal-ligand interactions relevant to proteins. II. Angles at the metal atom, additional weak metal-donor interactions

<a id="harding2000"></a>

> M. M. Harding, 'The geometry of metal-ligand interactions relevant to proteins. II. Angles at the metal atom, additional weak metal-donor interactions', Acta Crystallogr. D 2000, 56, 857-867.

| | |
| --- | --- |
| Identifier | [10.1107/S0907444900005849](https://doi.org/10.1107/S0907444900005849) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-11 |
| Local copy | `harding2000.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read to see whether a donor between the normal bond length and a van der Waals contact is a contact; its abstract says it is neither, which supports leaving donors up to the 2.8 angstrom cutoff out of the clash test. No number of the application comes from it.

CHECKED: identity against Crossref (title, volume 56, pages 857-867, 2000) and the printed running head; the abstract and
introduction were read, and the whole text layer was extracted and searched. The abstract states that for four- and
five-coordinate Zn and Cu "it is quite common to find additional weakly coordinated ligands, usually with N or O donor
atoms and with M...N,O distances longer than a normal bond length but shorter than a van der Waals contact, e.g. in the
range 2.4-3.0 angstrom for Zn and 2.6-3.0 angstrom for Cu".

NOT CHECKED: the tables of those weak interactions, the angle analysis, and the Ca discussion; nothing here was used beyond
the abstract's statement.

### harding2001 — Geometry of metal-ligand interactions in proteins

<a id="harding2001"></a>

> M. M. Harding, 'Geometry of metal-ligand interactions in proteins', Acta Crystallogr. D 2001, 57, 401-411.

| | |
| --- | --- |
| Identifier | [10.1107/S0907444900019168](https://doi.org/10.1107/S0907444900019168) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `harding2001.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: identity from page 1 and against Crossref; Table 1 read FROM THE PAGE IMAGE (the text layer would have served, but
tables are where it fails). Metal-donor target distances in angstrom, columns O water / O Asp or Glu (monodentate) / O Ser or
Thr / O Tyr / N His / S Cys: Ca 2.39 2.36 2.43 (2.20) (2.38) (2.56); Mg 2.07 2.26 2.10 (1.87) (2.05) (2.23); Mn 2.21 2.21 2.25
1.88 2.19 2.35; Fe 2.09 2.01 2.13 1.93 2.08 2.27; Cu(II) 1.97 1.96 2.00 1.90 1.99 (2.17); Zn 2.09 2.04 2.14 1.95 2.00 2.29.
Values in parentheses are estimates for want of data. The Asp and Glu values for Ca, Mg, Mn and Zn come from PDB structures at
1.6 A or better, the rest from the CSD. A donor is in the primary coordination sphere if it is within target + 0.5 A, in the
secondary within target + 0.5 to + 1.0 A. The paper also remarks that N,O...N,O donor-donor distances in metal complexes
correspond closely to the sum of Bondi's radii, while for N,O...S,Cl and S,Cl...S,Cl Bondi's sums (3.3 and 3.6 A) are longer
than the distances found.

NOT CHECKED: the PDB survey, the angle restraints, and any metal other than the six (there is no sodium, potassium, cobalt
or nickel, which the docking module also lists).

THE APPLICATION: the primary-sphere rule (target + 0.5 A) and the Mg and Ca nitrogen and sulfur ESTIMATES of its Table 1
(parenthesised there) are used by `pose_analysis.metal_bond_window`; every other distance of this table is superseded by
[source:harding2006].

### gavezzotti1983 — The calculation of molecular volumes and the use of volume analysis in the investigation of structured media and of solid-state organic reactivity

<a id="gavezzotti1983"></a>

> A. Gavezzotti, 'The calculation of molecular volumes and the use of volume analysis in the investigation of structured media and of solid-state organic reactivity', J. Am. Chem. Soc. 1983, 105, 5220-5225.

| | |
| --- | --- |
| Identifier | [10.1021/ja00354a007](https://doi.org/10.1021/ja00354a007) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `gavezzotti1983.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read as an independent molecular-volume convention to set beside Bondi's; no value of the application comes from it.

CHECKED: identity from page 1 (the typeset paper prints no DOI; Crossref's matches title, author, volume and pages); Table I
and Table II read FROM THE PAGE IMAGES. His radii (angstrom): H 1.17, C 1.75, N 1.55, O 1.40, F 1.30, Cl 1.77, Br 1.95, I 2.10,
set beside the ranges he reads Bondi's as giving (H 1.00-1.20, C 1.70-1.77, N 1.60, O 1.50, F 1.40-1.47, Cl 1.73-1.77, Br
1.84-1.92, I 2.01-2.06). His molecular volumes are computed by counting random points inside the fused spheres (Vm =
Venv Nocc / N), the method used here to check the radii tables, and he reports that his volumes differ from Bondi's by under
10% "in spite of the sometimes relevant differences in molecular geometries, atomic radii, and method of calculation":
methane 28.01 against 28.42, benzene 85.39 against 80.28, acetone 62.86 against 64.81, chloroethane 59.45 against 58.96.

NOT CHECKED: the volume-analysis applications (cage compounds, inclusion compounds, solid-state reactivity).

### zhao2003 — Fast calculation of van der Waals volume as a sum of atomic and bond contributions and its application to drug compounds

<a id="zhao2003"></a>

> Y. H. Zhao, M. H. Abraham & A. M. Zissimos, 'Fast calculation of van der Waals volume as a sum of atomic and bond contributions and its application to drug compounds', J. Org. Chem. 2003, 68(19), 7368-7373.

| | |
| --- | --- |
| Identifier | [10.1021/jo034808o](https://doi.org/10.1021/jo034808o) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-11 |
| Local copy | `zhao2003.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md`, `benchmarks/vdw_radii/radii_study.py` |

**Why it is reference only.** Its Tables 1 and 3 are a second, published transcription of Bondi's group-contribution volumes, used as a check on the radii tables; no value of the application comes from it.

CHECKED: read in full (6 pages; the DOI is printed on page 1). What is used: Tables 1 and 3, Bondi's volumes in cubic
angstrom per molecule converted from his group increments by dividing by 0.602 (46 molecules entered in
`benchmarks/vdw_radii/radii_study.py`); they agree with the application's own hand transcription of Bondi's Tables XV and XVI
to within 0.1 cubic angstrom (chloromethane 42.0, nitromethane 50.6, trimethylamine 75.3). Also read: Table 2, atomic volumes from Bondi
radii (H 7.24, C 20.58, N 15.60, O 14.71, F 13.31, Cl 22.45, Br 26.52, I 32.52, P and S 24.43) and the paper's remark that
programs disagree: ethanol's van der Waals volume is 76, 41 or 52 cubic angstrom from three programs, and carbon's radius is
1.70 in one and 1.90 to 1.94 in another.

NOT CHECKED: the paper's own formula, V = sum of atomic volumes - 5.92 N_B - 14.7 R_A - 3.8 R_NA (eq 4), against 677
compounds, beyond noting that it was fitted to Bondi's group volumes and to TSAR's values (slope 0.80 against TSAR), so it is not
used as an oracle; and the aromatic-ring correction, which a single radius per element cannot reproduce.

### harding2002 — Metal-ligand geometry relevant to proteins and in proteins: sodium and potassium

<a id="harding2002"></a>

> M. M. Harding, 'Metal-ligand geometry relevant to proteins and in proteins: sodium and potassium', Acta Crystallogr. D 2002, 58, 872-874.

| | |
| --- | --- |
| Identifier | [10.1107/S0907444902003712](https://doi.org/10.1107/S0907444902003712) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `harding2002.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: read in full (3 pages). From the Cambridge Structural Database, mean Na+...O 2.42 A (sample sd 0.09, 4315
observations) and K+...O 2.84 A (sd 0.12, 4277); Table 2(a) targets for protein use: Na 2.42 and K 2.84 for O in water,
carboxylate, Ser, Thr and main-chain carbonyl; phenolate O [2.20] and [2.62]; imidazole N [2.38] and [2.80]; Cys S [2.56] and
[2.98] (square brackets are estimates for want of data). The interactions are "predominantly electrostatic" and the author says
it is not really appropriate to speak of ligands or donor bonds; the primary coordination sphere is taken to the target
+ 0.75 A and the secondary to + 0.95 A (for the other six metals it is + 0.5 A, see [source:harding2001]); a standard
deviation of about 0.3 A is advised and the target should be asymmetric, since a distance 0.5 A shorter is not acceptable
but one 0.5 A longer is possible. Six coordination is the commonest for Na+, eight for K+.

THE CONCLUSIONS HAD TWO NUMBERS INTERCHANGED, and the 2013 corrigendum ([source:harding2013]) says so: the first sentence of
section 4 should read K+...O 2.84 and Na+...O 2.42; the tables were right. Harding 2006 revises these targets to Na 2.41 and
K 2.81 for water ([source:harding2006]).

NOT CHECKED: the PDB survey in Table 2(b) and the coordination-number counts.

THE APPLICATION: the sodium and potassium margins (+ 0.75 A bond, + 0.95 A secondary sphere, - 0.5 A floor) and their N and S
estimates are used by `pose_analysis.metal_bond_window` and `is_metal_contact`.

### harding2013 — Metal-ligand geometry relevant to proteins and in proteins: sodium and potassium. Corrigendum

<a id="harding2013"></a>

> M. M. Harding, 'Metal-ligand geometry relevant to proteins and in proteins: sodium and potassium. Corrigendum', Acta Crystallogr. D 2013, 69, 1864.

| | |
| --- | --- |
| Identifier | [10.1107/S0907444913019859](https://doi.org/10.1107/S0907444913019859) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `harding2013_addena_and_errata.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** The correction to a sentence of Harding 2002 that had two numbers interchanged; read so that the error is not copied.

CHECKED: read in full (one paragraph; the DOI is printed on page 1). The first sentence of section 4 of [source:harding2002]
should begin "Target distances for K+...O and Na+...O can be set (usually 2.84 and 2.42 A, respectively; see Table 2a)". The
author thanks Peter Artymiuk for pointing it out.

### harding2006 — Small revisions to predicted distances around metal sites in proteins

<a id="harding2006"></a>

> M. M. Harding, 'Small revisions to predicted distances around metal sites in proteins', Acta Crystallogr. D 2006, 62, 678-682.

| | |
| --- | --- |
| Identifier | [10.1107/S0907444906014594](https://doi.org/10.1107/S0907444906014594) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `harding2006.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: Table 4 read FROM THE PAGE IMAGE. Revised target metal-donor distances in angstrom, columns O water / O Asp or Glu
monodentate / O main-chain carbonyl / N His / S Cys, with the paper's reliability marks (*** the most reliable, sd about
0.05 or less; ** sd 0.10; * sd 0.15-0.20; none the least reliable): Na 2.41** 2.41** 2.38** - -; Mg 2.07*** 2.07** 2.26 - -;
K 2.81* 2.82* 2.74* - -; Ca 2.39** 2.36*** 2.36** - -; Mn 2.19*** 2.15*** 2.19 2.21** 2.35; Fe 2.09** 2.04** 2.04 2.16* 2.30***;
Co 2.09** 2.05*** 2.08 2.14** 2.25*; Cu 2.13 1.99* 2.04 2.02** 2.15; Zn 2.09*** 1.99*** 2.07 2.03*** 2.31**. The analysis is
of protein structures at 1.25 A or better and the CSD; it covers Na, Mg, K, Ca, Mn, Fe, Co, Cu and Zn, and adds cobalt to
[source:harding2001]; there is NO nickel. For monodentate carboxylate the distance is well defined, for bidentate a wide range
is allowed, and for Co, Cu and Zn the two M-O distances of a carboxylate are inversely correlated.

Several distances differ from Harding 2001's Table 1 (Zn-N His 2.03 against 2.00, Fe-N His 2.16 against 2.08, Fe-S 2.30 against
2.27, Mg-O carboxylate 2.07 against 2.26): use these, not those.

NOT CHECKED: the supporting tables 1 to 3 (observation counts and the coordination-number breakdown).

THE APPLICATION: `pose_analysis.METAL_DONOR_TARGETS` is this table (the longest of the three oxygen columns, then N and S);
`tests/test_pose_analysis_metals.py` holds it transcribed a second time and fails on any difference.

### zheng2017 — CheckMyMetal: a macromolecular metal-binding validation tool

<a id="zheng2017"></a>

> H. Zheng, D. R. Cooper, P. J. Porebski, I. G. Shabalin, K. B. Handing & W. Minor, 'CheckMyMetal: a macromolecular metal-binding validation tool', Acta Crystallogr. D 2017, 73, 223-233.

| | |
| --- | --- |
| Identifier | [10.1107/S2059798317001061](https://doi.org/10.1107/S2059798317001061) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `zheng2017_metal-binding_validation.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: identity from page 1 (the DOI is printed); Table 3 read FROM THE PAGE IMAGE: metal-ligand distances in angstrom for
fourth-period transition metals from the CSD, with sample standard deviations. Co: M-O carbon 1.90 (2) and 2.10 (9), M-OH2 2.10
(5), M-N 1.95 (5) and 2.14 (6), M-S 2.26 (11). Ni: M-O carbon 1.86 (4) and 2.07 (7), M-OH2 2.08 (6), M-N 1.89 (4) and 2.09 (7),
M-S 2.18 (3) and 2.46 (10). Where two values are given, the table does not say what distinguishes them. The text adds that
cobalt and nickel are usually six-coordinate with octahedral geometry, that a typical Co-NH3 distance is about 2.0 A, and
that fourth-period transition-metal distances are characteristically smaller than those of K, Na and Ca.

NOT CHECKED: the other metals' sections, the validation server itself, and Tables 1 and 2.

THE APPLICATION: nickel's entries in `pose_analysis.METAL_DONOR_TARGETS` (O 2.08, N 2.09, S 2.46, the larger where two values are
printed) are this table's.

### plenio1997 — The Coordination Chemistry of the CF Unit in Fluorocarbons

<a id="plenio1997"></a>

> H. Plenio, 'The Coordination Chemistry of the CF Unit in Fluorocarbons', Chem. Rev. 1997, 97, 3363-3384.

| | |
| --- | --- |
| Identifier | [10.1021/cr970465g](https://doi.org/10.1021/cr970465g) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `plenio1997_cf_unit_coordination.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: the review's own criteria and three sections, read from the extracted text of the PDF (22 pages); the identity is from
Crossref. (1) Pages 3364-3365: sums of van der Waals radii are rejected as a distance criterion for hard cations (Li 327,
Na 377, K 427 pm); the acceptance limits are the metal's ionic radius plus fluorine's van der Waals radius (147 pm) at the short
end and Kollman's ionic van der Waals radius plus 147 pm at the long end. Table 1 gives them in pm: Li 206-247, Na 249-307,
K 298-347, Rb 313-367, Cs 328-387, Ca 253-313, Sr 273-330, Ba 299-348. A search of the CSD (to June 1997) was made with these
limits. (2) Sodium: CF...Na+ contacts of 237.5-267.1 pm in fluoro-macrocycle complexes, the shortest 229.8 and 235.7 pm.
(3) Calcium: the only crystal structure with a short CF...Ca2+ contact is [Ca(hfa)(H2O)2]2 at 252.4 pm. (4) Section IV,
transition metals: with the exception of zirconium and silver, evidence is "limited to very few examples"; the search
threshold was CF...metal under 270 pm (first row) and 300 pm (second and third); in the first row only titanium (215.1 pm) and
vanadium (230.6 and 237.8 pm) are convincing, and weak contacts are listed for Co (265 pm, intramolecular) and Zn (253.2-273.3 pm
in two organometallic structures and 265.2 pm in a tetrakis(pentafluorophenyl)porphyrin zinc). Intramolecular contacts count
only with at least four bonds between the atoms.
Magnesium appears only as a six-membered chelate proposed for an organomagnesium reaction (section III.I), with no distance.

NOT CHECKED: the lithium, rubidium, cesium, silver, zirconium, lanthanide and heavy main-group sections, the force-field
discussion of Hay and Rustad behind Table 1's other columns, the NMR sections, and the hydrogen-bond section.

THE APPLICATION: `pose_analysis._ORGANIC_FLUORINE_DONOR_METALS` (sodium, potassium, calcium) and the absence of a window for a
carbon-bound fluorine to zinc, iron, cobalt, manganese, copper, nickel and magnesium; this paper has no magnesium distance.

### plenio2004 — The Coordination Chemistry of Fluorine in Fluorocarbons

<a id="plenio2004"></a>

> H. Plenio, 'The Coordination Chemistry of Fluorine in Fluorocarbons', ChemBioChem 2004, 5, 650-655.

| | |
| --- | --- |
| Identifier | [10.1002/cbic.200300752](https://doi.org/10.1002/cbic.200300752) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `plenio2004_cf_in_fluorocarbons.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: read in full (6 pages; the DOI is printed on page 1). A mini-review of [source:plenio1997] by the same author. The
CSD histogram for CF...Na+ (79 contacts, the most of any group I or II metal) has its maximum at 250-270 pm and tails off
to longer distances; CF...Na+ distances in fluorinated macrocycle complexes run 229.8-267.1 pm against Na...O 224.9-285.7 pm
(Table 2). For Li(OMe2)4 against Li(OMe2)3(C6H5F), DFT gives a CF...Li+ binding energy of about 64% of the O...Li+ one and a
bond length of 198.0 pm. Stability constants of the F-[2.2.1]cryptand against its hydrogen analogue are higher by 0.1 to 2.2 log units (Na+ +2.1, Ca2+ +2.2,
Cs+ +0.1; Table 1). The author concludes organic fluorine is an efficient donor to alkali and
alkaline earth ions, and that it "remains to be shown" whether this matters for the biochemistry of fluorinated drugs. Fluorine
hydrogen bonding is left to Dunitz's companion review in the same issue.

NOT CHECKED: the references and the individual stability constants beyond Table 1.

THE APPLICATION: the claim that the interaction is weaker than oxygen's (about 64% of Li...O) in the comment on
`pose_analysis._ORGANIC_FLUORINE_DONOR_METALS`.

### dunitz1997 — Organic Fluorine Hardly Ever Accepts Hydrogen Bonds

<a id="dunitz1997"></a>

> J. D. Dunitz & R. Taylor, 'Organic Fluorine Hardly Ever Accepts Hydrogen Bonds', Chem. Eur. J. 1997, 3, 89-98.

| | |
| --- | --- |
| Identifier | [10.1002/chem.19970030115](https://doi.org/10.1002/chem.19970030115) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `dunitz1997_organic_fluorine.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: the methods, the overall statistics, the two unequivocal cases, the PDB survey and the conclusions, from the extracted
text of the PDF (10 pages); the DOI is from Crossref. CSD version 5.09 (April 1995), error-free structures with R under 10%, hydrogen
coordinates present. A hydrogen bond to fluorine was defined by F...H under 2.3 angstrom and an X-H...F angle over 90 degrees (the
authors call even that relaxed criterion open to criticism; nearly all O-H...O=C and N-H...N bonds have H...O or H...N under 2.2).
Of 5,947 C-F bonds in 1,218 structures with an O-H or N-H group, 37 (0.6%) make such a contact, against 42% of carbonyl groups
(17,718 of 42,301) and 32% of aromatic nitrogens (1,060 of 3,354). Of the 37, only two are unequivocal (CEVGUF, calcium
bis(2-fluorobenzoate) dihydrate, O-H...F 2.02 angstrom, and KOVCAZ), one an anionic fluorine; some of the rest are incidental because the
hydrogen is nearer a conventional acceptor. Organometallic cases were set aside. In protein-ligand structures from the PDB (October 1994)
the few possible cases are all on an inhibitor with a formal negative charge, and contacts of 2.9 angstrom or more are
"not conclusive". The conclusion is that covalently bonded fluorine "hardly ever" accepts a hydrogen bond, and then only in
exceptional molecular and crystal environments.

NOT CHECKED: the discussion of each of the 37 contacts beyond those two, the intermolecular perturbation theory section (read only
for its conclusion that the evidence agrees), and the water-octanol and basicity tables beyond their direction.

THE APPLICATION: `pose_analysis.is_weak_acceptor_fluorine`, which both analysers use to leave a C-F fluorine out of the
hydrogen-bond acceptors.

### bakewell2016 — Addition of Carbon-Fluorine Bonds to a Mg(I)-Mg(I) Bond: An Equivalent of Grignard Formation in Solution

<a id="bakewell2016"></a>

> C. Bakewell, A. J. P. White & M. R. Crimmin, 'Addition of Carbon-Fluorine Bonds to a Mg(I)-Mg(I) Bond: An Equivalent of Grignard Formation in Solution', J. Am. Chem. Soc. 2016, 138, 12763-12766.

| | |
| --- | --- |
| Identifier | [10.1021/jacs.6b08104](https://doi.org/10.1021/jacs.6b08104) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-12 |
| Local copy | `bakewell2016_mgi_cf_addition.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for the only measured Mg...F distances found (a C-F fluorine near magnesium, 3.2 to 3.5 angstrom); no value of the application comes from it.

CHECKED: the four-page paper, and the crystallographic information file of its supporting information (seven data blocks), from
which the distances below were COMPUTED FROM THE FRACTIONAL COORDINATES and the cell, with no symmetry operations. The authors
report close Mg...F contacts of 3.2 and 3.4 angstrom to the two ortho fluorines of one magnesium fluoroaryl (compound 2b) and call the
interaction weak. The coordinates give Mg...F 3.216 and 3.370 (2b), 3.319 and 3.339 (2c), 3.487 (2d) and, for two molecules of 2a,
3.201 and 3.393 / 3.201 and 3.369 angstrom; a magnesium bound to a fluoride ion (the mu-fluoride dimer) has Mg-F 1.953 angstrom.
So a fluorine on carbon sits 3.2 to 3.5 angstrom from magnesium here, well outside a bond, while a fluoride ion bonds at 1.95.

NOT CHECKED: the chemistry (the C-F bond addition), the NMR and DFT, and the supporting information's experimental sections. The
fluorines here are 3 bonds from the magnesium (Mg-C-C-C-F), under Plenio's four-bond rule for intramolecular contacts
([source:plenio1997]).

### dunitz2004 — Organic Fluorine: Odd Man Out

<a id="dunitz2004"></a>

> J. D. Dunitz, 'Organic Fluorine: Odd Man Out', ChemBioChem 2004, 5, 614-621.

| | |
| --- | --- |
| Identifier | [10.1002/cbic.200300801](https://doi.org/10.1002/cbic.200300801) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `dunitz2004_organic_fluorine_odd_man_out.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: the opening section (page 1 of 8; the DOI is printed on it). A review by the author of [source:dunitz1997]. It repeats
that a CSD search with inspection of the individual structures and ab initio model calculations showed organic fluorine "hardly
ever" accepts hydrogen bonds, that is only in the absence of a better acceptor (even ammonium trifluoroacetate, with four donors per
anion, shows no N-H...F bonding), and that the evidence for it in protein-ligand complexes is "unconvincing". It then takes B-F:
hydrogen bonding to a boron-bound fluorine "should be stronger", yet even crystalline ammonium tetrafluoroborate shows no short
N-H...F length, and a CSD search finds only very few structures with short X-H...F-B contacts (4,4,8,8-tetrafluoropyrazabole and a
difluorodiazaborine are given as genuine but rare). The author attributes this to fluorine's low polarizability and tightly
contracted lone pairs. Pauling's third edition (1960) is quoted conceding that fluorine on carbon has no significant power to accept.

NOT CHECKED: the remaining pages (fluorocarbon properties, packing, and the rest of the review).

THE APPLICATION: the boron half of `pose_analysis.is_weak_acceptor_fluorine`.

### maverick2002 — Structures of Anhydrous and Hydrated Copper(II) Hexafluoroacetylacetonate

<a id="maverick2002"></a>

> A. W. Maverick, F. R. Fronczek, E. F. Maverick, D. R. Billodeaux, Z. T. Cygan & R. A. Isovitsch, 'Structures of Anhydrous and Hydrated Copper(II) Hexafluoroacetylacetonate', Inorg. Chem. 2002, 41(24), 6488-6492.

| | |
| --- | --- |
| Identifier | [10.1021/ic020448w](https://doi.org/10.1021/ic020448w) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `maverick2002_cu_hfac_structures.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for the only direct measurements of copper(II) to trifluoromethyl-fluorine contacts found (2.71 to 3.11 angstrom); no value of the application comes from it.

CHECKED: the paper and the CIF of its supporting information (three structures). Anhydrous Cu(hfac)2 has centrosymmetric square-planar
molecules with an intermolecular Cu...F3 contact of 2.709(2) angstrom; the monohydrate (square-pyramidal, apical water) has a close
Cu...F in the sixth site of 2.895(2) angstrom, against 2.817 and 3.106 in the two earlier polymorphs; the five-coordinate adducts
[Cu(hfac)2]2(mu-pyrazine) and [Cu(hfac)2]3(mu-5-methylpyrimidine)2 have 3.069 and 2.962; the trihydrate has none. Cu-O(hfac) is
1.91 to 1.98 angstrom. RECOMPUTED FROM THE CIF with its symmetry operators and one cell of translations: Cu...F 2.709 (anhydrous), 2.895
and next 3.463 (monohydrate), and no Cu...F under 3.5 in the trihydrate, which agrees with the paper.

NOT CHECKED: the discussion of volatility and chemical vapour deposition, the other M(hfac)2(H2O)2 structures from a CSD search, and
the packing figures of the supporting information.

### ferro2018 — Targeting Tyrosinase: Development and Structural Insights of Novel Inhibitors Bearing Arylpiperidine and Arylpiperazine Fragments

<a id="ferro2018"></a>

> S. Ferro, B. Deri, M. P. Germano, R. Gitto, L. Ielo, M. R. Buemi, G. Certo, S. Vittorio, A. Rapisarda, Y. Pazy, A. Fishman & L. De Luca, 'Targeting Tyrosinase: Development and Structural Insights of Novel Inhibitors Bearing Arylpiperidine and Arylpiperazine Fragments', J. Med. Chem. 2018, 61(9), 3908-3917.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jmedchem.7b01745](https://doi.org/10.1021/acs.jmedchem.7b01745) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `ferro2018_tyrosinase_inhibitors.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for how its authors describe the fluorine of the tyrosinase-inhibitor complex 6EI4 (PDB), which puts a fluorine near copper; no value of the application comes from it.

CHECKED: the text and the supporting information (two figures with polder maps, and a CSV of the compounds' SMILES). The crystal structure of
amide 3 in Bacillus megaterium tyrosinase (TyBm) was solved at 2.7 angstrom (PDB 5OAE) and benzamide 16 at 2.0 angstrom (PDB 6EI4, the
ligand B5N). The authors write that the 4-fluorobenzyl moiety is "oriented toward CuA at a distance of 1.9 A" and stabilised by
hydrophobic pi-pi interaction with His208, like the substrates, with a hydrogen bond from the carbonyl oxygen to Arg209; they do not call
the fluorine a ligand of the copper. The supporting information shows mFo-DFc polder maps contoured at 3 sigma (amide 3) and 2.0 sigma
(compound 16). The PDB's own validation gives the B5N ligands a real-space correlation of 0.689 and 0.724.

NOT CHECKED: the synthesis, the enzyme kinetics, the docking, and the crystallographic tables beyond the resolutions.

### ielo2019 — Exploiting the 1-(4-fluorobenzyl)piperazine fragment for the development of novel tyrosinase inhibitors as anti-melanogenic agents: Design, synthesis, structural insights and biological profile

<a id="ielo2019"></a>

> L. Ielo, B. Deri, M. P. Germano, S. Vittorio, S. Mirabile, R. Gitto, A. Rapisarda, S. Ronsisvalle, S. Floris, Y. Pazy, A. Fais, A. Fishman & L. De Luca, 'Exploiting the 1-(4-fluorobenzyl)piperazine fragment for the development of novel tyrosinase inhibitors as anti-melanogenic agents: Design, synthesis, structural insights and biological profile', Eur. J. Med. Chem. 2019, 178, 380-389.

| | |
| --- | --- |
| Identifier | [10.1016/j.ejmech.2019.06.019](https://doi.org/10.1016/j.ejmech.2019.06.019) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `ielo2019_fluorobenzylpiperazine_tyrosinase.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for how its authors describe the fluorine of the tyrosinase-inhibitor complex 6QXD (PDB), which puts a fluorine near copper; no value of the application comes from it.

CHECKED: the accepted-manuscript text (26 pages), section 2.5. A crystal structure of TyBm with compound 25 (PDB 6QXD, ligand JKB) at
2.3 angstrom: "the 4-fluorobenzyl moiety of 25 is stabilized by pi-pi interactions with His208 and is oriented toward CuA at a
distance of 1.9 A, similar to tyrosinase substrates", plus a polar interaction between Arg209 and the carbonyl oxygen. The fluorine is
not called a copper ligand. The PDB's validation gives JKB a real-space correlation of 0.787 and an occupancy of 0.9.

NOT CHECKED: the synthesis, the kinetics and the docking.

### kulawiec1990 — Coordination chemistry of halocarbons

<a id="kulawiec1990"></a>

> R. J. Kulawiec & R. H. Crabtree, 'Coordination chemistry of halocarbons', Coord. Chem. Rev. 1990, 99, 89-115.

| | |
| --- | --- |
| Identifier | [10.1016/0010-8545(90)80061-W](https://doi.org/10.1016/0010-8545(90)80061-W) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `kulawiec1990_halocarbon_coordination.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for whether a transition-metal to fluorine-on-carbon distance for copper is reported; none is, and no value of the application comes from it.

CHECKED: the s-block section and the passages that mention copper and fluorine. The review restates Glusker's contacts (Na 2.470,
Rb 2.979 and 3.095 angstrom) and the further alkali-metal examples (Na 2.47 to 2.55, K 2.87 to 3.21, Rb 2.88 to 3.22). For
transition metals it gives a cobalt(II) pentafluorothiophenoxide with an ortho fluorine at Co...F 2.64(2) angstrom, which its
authors took as a ligand-induced non-bonding contact though "a secondary bond seems likely", and, for chlorocarbons, copper(II)
complexes with short Cu...Cl distances (2.85 to 3.07 angstrom). It reports no copper to fluorine distance.

NOT CHECKED: the sections on silver, mercury, the platinum metals and the spectroscopy.

### willrett2025 — Synthesis and Electrochemistry of Copper(I) Complexes with Weakly Basic, Fluorinated, and Multicyclic Arenes

<a id="willrett2025"></a>

> J. Willrett, M. Sellin, M. Lapersonne, M. Seiler & I. Krossing, 'Synthesis and Electrochemistry of Copper(I) Complexes with Weakly Basic, Fluorinated, and Multicyclic Arenes', Chem. Eur. J. 2025, 31(29), e202501134.

| | |
| --- | --- |
| Identifier | [10.1002/chem.202501134](https://doi.org/10.1002/chem.202501134) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `willrett2025_cu_i_fluoroarene_complexes.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for how copper(I) binds fluorinated arenes (through the pi system); no value of the application comes from it.

CHECKED: the main text. Copper(I) complexes of benzene and mono- to tetrafluorobenzene with a weakly coordinating alkoxyaluminate
anion; the crystal structures show eta-2 coordination of the arene ligands in the tris-arene complexes and eta-3 in the bis-arene ones,
and more fluorination gives weaker binding and a higher Cu+/Cu potential; in the most fluorinated case studied (4FB) the anion
acts as an auxiliary ligand in a contact ion pair. The arene binds through the pi system, not through a fluorine.

NOT CHECKED: the supporting information's crystallographic tables (59 pages) and the quantum-chemical energies.

### murrayrust1983 — Intermolecular interactions of the carbon-fluorine bond: the crystallographic environment of fluorinated carboxylic acids and related structures

<a id="murrayrust1983"></a>

> P. Murray-Rust, W. C. Stallings, C. T. Monti, R. K. Preston & J. P. Glusker, 'Intermolecular interactions of the carbon-fluorine bond: the crystallographic environment of fluorinated carboxylic acids and related structures', J. Am. Chem. Soc. 1983, 105, 3206-3214.

| | |
| --- | --- |
| Identifier | [10.1021/ja00348a041](https://doi.org/10.1021/ja00348a041) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-12 |
| Local copy | `murrayrust1983_cf_interactions.pdf` (not checked) |
| Used by | `src/openchem/chem/pose_analysis.py`, `docs/VDW_RADII_ASSESSMENT.md` |

CHECKED: the discussion and conclusions (pages 4 to 8) from the extracted text; the DOI is from Crossref (a ChemInform abstract,
10.1002/chin.198335066, is a different record). Two crystal structures of alkali-metal salts of fluoro acids: Na-F 2.470 A in
sodium fluoropyruvate and Rb-F 2.979 and 3.095 A in a fluorocitrate. A CSD search (January 1982) of about 260 structures with
C-F bonds found only seven with C-F and an alkali metal; all seven have M-F contacts about as long as M...F in ionic compounds;
the only intermolecular C-F...X contacts under 2.7 A were to Na+; C-F-M angles of 108-120 degrees in six of them. A later
potassium fluoromalonate has K-F 2.80 A. Of the non-alkali metals only an organomercurial (2.96 A) comes under 3.2 A, and the
one cobalt contact (2.445 A, intramolecular) was put down by its authors to torsion. The only transition-metal complexes of
fluoroalkanecarboxylic acids are Cu(II) fluoroacetates with the usual dimeric acetate structure, whose sixth site quinoline or
urea fills ("presumably stronger ligands than C-F"). C-F...O contacts under 3.2 A have a minimum at
about 2.85 A with no preferred direction, which the authors read as no C-F...O interaction; C-F...H-X hydrogen bonds are
"very weak" and appear only where proton donors outnumber acceptors. The authors conclude that C-F can interact significantly
with alkali metals and "presumably" other hard acids.

TABLE IV (the bond-valence table) WAS NOT USED: its numbers come out of the PDF text scrambled, so no value was taken from it.

The supporting information (34 pages) was read for what it holds: Table A (atomic parameters of the fluorocitrate ester), B (structure
factors), C (fluorocitrate dimensions) and Tables D and E, which are lists of the structures with C-F...O and C-F...N contacts by
CSD refcode with their literature references, and no distances. Table D includes copper(II) hexafluoroacetylacetonate (FACECU10) and
the urea copper(II) fluoroacetate (UFACCU10).

NOT CHECKED: the structure determinations beyond what the text states, Tables I to III and the B-F section.

THE APPLICATION: the sodium and potassium fluorine distances (2.470 and 2.80 A) and the absence of transition-metal evidence behind
`pose_analysis._ORGANIC_FLUORINE_DONOR_METALS`.

### chernyshov2020 — Revisiting van der Waals radii: from comprehensive structural analysis to knowledge-based classification of interatomic contacts

<a id="chernyshov2020"></a>

> I. Yu. Chernyshov, I. V. Ananyev & E. A. Pidko, 'Revisiting van der Waals radii: from comprehensive structural analysis to knowledge-based classification of interatomic contacts', ChemPhysChem 2020, 21(5), 370-376.

| | |
| --- | --- |
| Identifier | [10.1002/cphc.201901083](https://doi.org/10.1002/cphc.201901083) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-12 |
| Local copy | `chernyshov2020_vdw_radii.pdf` (not checked) |
| Used by | `docs/VDW_RADII_ASSESSMENT.md` |

**Why it is reference only.** Read for how contact-based radii relate to Bondi's and why they are not used for volumes; no value of the application comes from it.

CHECKED: the Accepted Article PDF (9 pages, DOI cphc.201901083 on page 1), not the version of record, so the page range comes
from Crossref. Three statements are used. (1) The paper notes that sums of tabulated van der Waals radii, Bondi's among
them, fall short of the position of the energy minimum by as much as 0.3 to 0.4 angstrom, with hexachloroethane as the
example, and that about 2% of the organic crystals in the CSD have no contact shorter than the sum of Bondi's radii. (2) Its own
Line-of-Sight radii are substantially larger for the light elements. (3) The concept of a van der Waals radius should be
applied with special care to atoms in confined tetrahedral or octahedral environments (it names Si, Bi, most d and f elements
and those Alvarez treats), whose effective size is increased by steric effects.

NOT CHECKED: the Line-of-Sight method itself, the density functional validation, the radii table and the supporting
information. The cover profile with a similar title (10.1002/cphc.202000089, page 359) is a different record.

### tosco2014 — Bringing the MMFF force field to the RDKit: implementation and validation

<a id="tosco2014"></a>

> P. Tosco, N. Stiefl & G. Landrum, 'Bringing the MMFF force field to the RDKit: implementation and validation', J. Cheminform. 2014, 6:37.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-014-0037-3](https://doi.org/10.1186/s13321-014-0037-3) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-13 |
| Local copy | `tosco2014.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

**Why it is reference only.** The implementation this application reaches MMFF94 through, and the record
that it was validated on the original Merck suite's atom types and charges.
Cited for that, not for a number: the numbers were checked directly against
[source:halgren1996_mmff2]'s Table V rather than taken on this paper's word.

DOI and title read off the PDF.

### bultinck2002a — The Electronegativity Equalization Method I: Parametrization and Validation for Atomic Charge Calculations

<a id="bultinck2002a"></a>

> P. Bultinck, W. Langenaeker, P. Lahorte, F. De Proft, P. Geerlings, M. Waroquier & J. P. Tollenaere, 'The Electronegativity Equalization Method I: Parametrization and Validation for Atomic Charge Calculations', J. Phys. Chem. A 2002, 106, 7887-7894.

| | |
| --- | --- |
| Identifier | [10.1021/jp0205463](https://doi.org/10.1021/jp0205463) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `bultinck2002.pdf` (not checked) |
| Used by | `src/openchem/chem/charge_equilibration.py`, `src/openchem/chem/geometry_charges.py` |

THE PARAMETERS ARE THIS PAPER'S OWN TABLE 1 ("present study" column), read
from the page rendered at 300 dpi into
`tests/fixtures/charges/bultinck2002a_table1.csv`: chi* and eta* in eV for H,
C, N, O and F, and nothing else, so every other element is refused.

The equation is eq 3 (p. 7888): 2 eta* on the diagonal, 1/R off it, -chi* on
the right. It carries no conversion constant, so it holds in atomic units,
and the paper's own "8.5 eV (0.3124 au)" confirms it works in them.
`tests/test_charge_equilibration.py` pins the convention two ways: a
closed-form diatomic from eq 3 matches the solver to 1e-12 e, and a build
with eta* where 2 eta* belongs fails.

OPEN BABEL'S `eem.txt` IS NOT THIS SET, although it is labelled "Bultinck
B3LYP/6-31G*/MPA". Its C eta* (8.97) and its O pair do not appear in any table
of this paper, and it gives every unlisted element hydrogen's parameters. See
`benchmarks/charges/README.md` and `benchmarks/charges/rappe_goddard/`.

The charges are fitted to B3LYP/6-31G* Mulliken charges on optimized
geometries; this application computes them on force-field conformers.

DOI and title read off the PDF.

### rappe1991 — Charge Equilibration for Molecular Dynamics Simulations

<a id="rappe1991"></a>

> A. K. Rappé & W. A. Goddard III, 'Charge Equilibration for Molecular Dynamics Simulations', J. Phys. Chem. 1991, 95, 3358-3363.

| | |
| --- | --- |
| Identifier | [10.1021/j100161a070](https://doi.org/10.1021/j100161a070) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `rappe1991.pdf` (not checked) |
| Used by | `src/openchem/chem/charge_equilibration.py`, `src/openchem/chem/geometry_charges.py` |

SHIPPED UNDER A NARROWER, RECORDED SCOPE (amendment A8), AFTER ITS ORIGINAL
GATE FAILED. The original O4/O5 gate stays failed, with its strict xfails
kept. "Partial Charge (3D)" offers QEq as
`qeq_rg1991_lambda_half_h_experimental`: the lambda = 1/2 reading (eq 17'),
the experimental hydrogen set only, and a refusal whenever the loop does not
converge or a bound is active in the final solution. EEM stays the default.

Checked against the paper's own tables, transcribed from 300 dpi renders into
`tests/fixtures/charges/rappe1991_table1..4.csv`:
- Table II (20 alkali halides, no hydrogen) is reproduced in both lambda
  columns to 0.0005 e.
- Under the adopted reading with the experimental set, 36 of 38 polyatomic
  cells pass; the misses are formamide C (0.001 past tolerance) and SiH4, whose
  printed row is inconsistent with Rappe's group's later program (Ramachandran
  1996).
- LiH's printed charge is not a fixed point of the equations (A7), and the
  HF-fitted hydrogen set misses seven cells. Amendment A10 repeats the paper's
  own hydrogen fit (section IV; weights in its ref 20) to test readings that
  might explain both.

Also recorded from the page: oxygen's printed zeta (0.9745) does not follow
from its printed radius; Table III's footnote and section IV's text describe
different hydrogen procedures; and the text contradicts Table IV twice. See
`benchmarks/charges/rappe_goddard/README.md`.

The paper's polyatomic geometries come from Harmony et al. 1979 (J. Phys.
Chem. Ref. Data 8, 619), which is not held.

### harmony1979 — Molecular Structures of Gas-Phase Polyatomic Molecules Determined by Spectroscopic Methods

<a id="harmony1979"></a>

> M. D. Harmony, V. W. Laurie, R. L. Kuczkowski, R. H. Schwendeman, D. A. Ramsay, F. J. Lovas, W. J. Lafferty & A. G. Maki, 'Molecular Structures of Gas-Phase Polyatomic Molecules Determined by Spectroscopic Methods', J. Phys. Chem. Ref. Data 1979, 8, 619-722.

| | |
| --- | --- |
| Identifier | [10.1063/1.555605](https://doi.org/10.1063/1.555605) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `harmony1979.pdf` (not checked) |
| Used by | `tests/fixtures/charges/harmony1979_structures.csv`, `tests/qeq_geometries.py` |

**Why it is reference only.** THE POLYATOMIC GEOMETRIES THE QEQ ORACLES RUN AT, and nothing the
application computes. Rappe & Goddard cite it (their reference 15) for Table
III and IV's experimental geometries.

Every printed structural parameter of the 15 molecules the oracles need was
read from 200 dpi renders -- the PDF's text layer is OCR and was not used --
into `tests/fixtures/charges/harmony1979_structures.csv`, all structure
types included. Which one is used, and how each molecule is built, is
pre-registration amendment A4.

ETHANE IS NOT IN IT: the C2H6 formulas run from C2H5P to C2H6BN. The PDF prints
no DOI; the identifier was confirmed against Crossref's record for this
volume and page.

### kuchitsu1998 — Structure of Free Polyatomic Molecules: Basic Data

<a id="kuchitsu1998"></a>

> K. Kuchitsu (ed.), 'Structure of Free Polyatomic Molecules: Basic Data', Springer, Berlin, 1998.

| | |
| --- | --- |
| Identifier | [10.1007/978-3-642-45748-7](https://doi.org/10.1007/978-3-642-45748-7) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `structure-of-free-polyatomic-molecules-1998.pdf` (not checked) |
| Used by | `tests/fixtures/charges/kuchitsu1998_ethane.csv`, `tests/qeq_geometries.py` |

**Why it is reference only.** ETHANE'S GEOMETRY FOR ONE QEQ ORACLE ROW, and nothing the application
computes. Rappe & Goddard took ethane from Landolt-Bornstein II/7 (1976),
which is not held; this 1998 volume digests II/7, II/15 and II/23, and its
ethane entry (p. 138) is tagged II/7(3,274).

It prints three ethane determinations. Pre-registration amendment A5 uses
only Iijima's 1973 electron-diffraction r_z structure, the one that predates
II/7. That II/7 carried exactly these numbers is an inference. All three were
transcribed from a 220 dpi render into
`tests/fixtures/charges/kuchitsu1998_ethane.csv`.

DOI read off the PDF.

### vogt2019 — Structure Data of Free Polyatomic Molecules

<a id="vogt2019"></a>

> N. Vogt & J. Vogt, 'Structure Data of Free Polyatomic Molecules', Springer Nature, Cham, 2019.

| | |
| --- | --- |
| Identifier | [10.1007/978-3-030-29430-4](https://doi.org/10.1007/978-3-030-29430-4) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `vogt2019.pdf` (not checked) |

**Why it is not shipped.** READ, AND NOT USABLE FOR THE QEQ ORACLES. Its introduction scopes it to gas-
phase structures "published in the literature between 2009 and 2017" (972
molecules), as an update to the Landolt-Bornstein structure volumes. Nothing
in it can be a geometry Rappe & Goddard used in 1991, and amendment A5 says so.

Kept on record because it is the newest experimental gas-phase structure
compilation held, should a later check need modern reference geometries.

DOI read off the PDF.

### rappe1992 — UFF, a Full Periodic Table Force Field for Molecular Mechanics and Molecular Dynamics Simulations

<a id="rappe1992"></a>

> A. K. Rappé, C. J. Casewit, K. S. Colwell, W. A. Goddard III & W. M. Skiff, 'UFF, a Full Periodic Table Force Field for Molecular Mechanics and Molecular Dynamics Simulations', J. Am. Chem. Soc. 1992, 114, 10024-10035.

| | |
| --- | --- |
| Identifier | [10.1021/ja00051a040](https://doi.org/10.1021/ja00051a040) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `rappe1992.pdf` (not checked) |

**Why it is not shipped.** READ FOR QEQ'S SILICON, AND NOT USABLE. Opened because SiH4 is the one Table
IV hydride QEq gets wrong in sign under every reading, and UFF is the same
group's full-periodic-table parameterisation a year later.

Its Table I ("Atomic Data") holds bond radius, angle, van der Waals distance
and energy, scale and effective charge only. It prints no electronegativity,
hardness or QEq radius: the GMP electronegativities are cited to Rappe &
Goddard, J. Phys. Chem., "submitted" (its ref 13), the same unpublished paper
the 1991 QEq paper cites, and partial charges to the 1991 paper itself.
Amendment A6 of benchmarks/charges/rappe_goddard/preregistration.md says so.

DOI and page range from Crossref's record (10024-10035); the PDF's first page
carries a banner for the preceding article.

### ramachandran1996 — Toward an Understanding of Zeolite Y as a Cracking Catalyst with the Use of Periodic Charge Equilibration

<a id="ramachandran1996"></a>

> S. Ramachandran, T. G. Lenz, W. M. Skiff & A. K. Rappé, 'Toward an Understanding of Zeolite Y as a Cracking Catalyst with the Use of Periodic Charge Equilibration', J. Phys. Chem. 1996, 100, 5898-5907.

| | |
| --- | --- |
| Identifier | [10.1021/jp952864q](https://doi.org/10.1021/jp952864q) |
| Status | **not shipped** |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `ramachandran1996.pdf` (not checked) |

**Why it is not shipped.** READ FOR QEQ'S SILICON, AND IT IS THE STRONGEST LEAD: Rappe's own group, five
years after the QEq paper, running QEq. Its Table 2 gives O(SiH3)2 QEq
charges O -0.636, Si +0.420, H1 -0.021, H2 -0.040 -- silyl hydrogen NEGATIVE,
the sign this application's QEq gives SiH4 under every reading, where the
1991 Table IV prints +0.13. Its Table 8 gives water's QEq H as 0.353 at a
geometry it states (0.9572 A, 104.52 deg), which QEq here reproduces (0.3532).

Two defects, measured: its Table 3 QEq column for Si(OH)4 repeats Table 2's
numbers and sums to -2.208 e while every reference column conserves charge;
and its parameter citations do not point where the text says ("follow the
earlier work", ref 6, is a catalysis paper; aluminium's parameters are cited
to the 1991 paper, whose Table I has no aluminium). So that its silicon is
1991 Table I's is an inference. Transcribed into
tests/fixtures/charges/ramachandran1996_tables.csv; amendment A7.

DOI and pages confirmed against Crossref.

### almenningen1963 — The Molecular Structure of Disiloxane, (SiH3)2O

<a id="almenningen1963"></a>

> A. Almenningen, O. Bastiansen, V. Ewing, K. Hedberg & M. Traetteberg, 'The Molecular Structure of Disiloxane, (SiH3)2O', Acta Chem. Scand. 1963, 17, 2455.

| | |
| --- | --- |
| Identifier | [10.3891/acta.chem.scand.17-2455](https://doi.org/10.3891/acta.chem.scand.17-2455) |
| Status | **not shipped** |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `acta_vol_17_p2455-2460.pdf` (not checked) |

**Why it is not shipped.** THE DISILOXANE GEOMETRY FOR THE QEQ SILICON CHECK. Ramachandran et al. 1996
give O(SiH3)2 QEq charges without a geometry; this electron-diffraction
structure (Table 1 final results: Si-H 1.486, Si-O 1.634 A, Si-O-Si 144.1,
O-Si-H 109.9, H-Si-H 109.1 deg) supplies it, transcribed from a scan with no
text layer into tests/fixtures/charges/almenningen1963_disiloxane.csv.

The paper does NOT fix the silyl conformation: C2v with one hydrogen nearest
the 2-fold axis is "the most obvious interpretation", "not ... a firm
conclusion". At that conformation QEq here misses Ramachandran's H1 (the
pre-registered test failed); at the other C2v conformation it reproduces all
four printed charges within 0.002 e, a post-hoc finding recorded as such.
Checksum: a C3v silyl with O-Si-H 109.9 implies H-Si-H 109.04; 109.1 printed.

### bakowies1996 — Semiempirical Treatment of Electrostatic Potentials and Partial Charges in Combined Quantum Mechanical and Molecular Mechanical Approaches

<a id="bakowies1996"></a>

> D. Bakowies & W. Thiel, 'Semiempirical Treatment of Electrostatic Potentials and Partial Charges in Combined Quantum Mechanical and Molecular Mechanical Approaches', J. Comput. Chem. 1996, 17, 87-108.

| | |
| --- | --- |
| Identifier | [10.1002/(SICI)1096-987X(19960115)17:1<87::AID-JCC8>3.0.CO;2-X](https://doi.org/10.1002/(SICI)1096-987X(19960115)17:1<87::AID-JCC8>3.0.CO;2-X) |
| Status | **not shipped** |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `bakowies1996.pdf` (not checked) |

**Why it is not shipped.** USED AS A TRANSCRIPTION CROSS-CHECK, NOT AS A METHOD. Its QEq/PD model
replaces Rappe-Goddard's Slater integrals with Klopman-Ohno and refits H, C, N
and O only (no silicon), so it cannot bear on SiH4.

Its Table VIII reprints Rappe-Goddard's chi and J for H, C, N, O, and its
Table X reprints 23 comparable QEqHF charges ("exp. geometries"); every one
agrees with this application's transcription of the 1991 tables, including
two cells that match amendment A4's label inferences. Transcribed into
tests/fixtures/charges/bakowies1996_table8_parameters.csv and
bakowies1996_table10_charges.csv; amendment A7.

DOI and pages confirmed against Crossref.

### cioslowski1989prl — General and Unique Partitioning of Molecular Electronic Properties into Atomic Contributions

<a id="cioslowski1989prl"></a>

> J. Cioslowski, 'General and Unique Partitioning of Molecular Electronic Properties into Atomic Contributions', Phys. Rev. Lett. 1989, 62, 1469-1471.

| | |
| --- | --- |
| Identifier | [10.1103/PhysRevLett.62.1469](https://doi.org/10.1103/PhysRevLett.62.1469) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `cioslowski1989(General and Unique Partitioning of Molecular Electronic Properties into Atomic Contributions).pdf` (not checked) |

**Why it is reference only.** THE SOURCE OF RAPPE-GODDARD TABLE III'S LIH HF CHARGE, identified. Their
footnote e cites this paper, and its Table I prints LiH Q_H = -0.6819 (APT
charge, RHF/6-31++G** at an optimised geometry), which is Table III's -0.682.
It is one of the targets amendment A10's refit fits the HF-set hydrogen
parameters to.

It prints no LiH bond length, so it cannot supply a geometry variant, and A10
has none. The text also gives LiH's APT charge in two smaller basis sets
(0.6513 for 4-31G, 0.6470 for 6-31G**).

DOI and pages confirmed against Crossref.

### cioslowski1989 — A New Population Analysis Based on Atomic Polar Tensors

<a id="cioslowski1989"></a>

> J. Cioslowski, 'A New Population Analysis Based on Atomic Polar Tensors', J. Am. Chem. Soc. 1989, 111, 8333-8336.

| | |
| --- | --- |
| Identifier | [10.1021/ja00204a001](https://doi.org/10.1021/ja00204a001) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `cioslowski1989.pdf` (not checked) |

**Why it is reference only.** REQUESTED BY MISTAKE, AND NOT THE PAPER RAPPE-GODDARD CITE. Their Table III
footnote e is Phys. Rev. Lett. 1989, 62, 1469 (`cioslowski1989prl`); this JACS
paper was found by a web search and requested before the footnote was read.
Kept on record so the mix-up is not repeated.

Its Table II gives LiH GAPT charges at optimised geometries (H -0.4578,
-0.6513, -0.6470 for STO-3G, 4-31G, 6-31G**). None is the -0.682 Table III
prints, which is consistent with that value being the PRL's 6-31++G** result.

DOI and pages confirmed against Crossref.

### ongari2018 — Evaluating Charge Equilibration Methods To Generate Electrostatic Fields in Nanoporous Materials

<a id="ongari2018"></a>

> D. Ongari, P. G. Boyd, O. Kadioglu, A. K. Mace, S. Keskin & B. Smit, 'Evaluating Charge Equilibration Methods To Generate Electrostatic Fields in Nanoporous Materials', J. Chem. Theory Comput. 2019, 15, 382-401.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jctc.8b00669](https://doi.org/10.1021/acs.jctc.8b00669) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `ongari2018.pdf` (not checked) |

**Why it is reference only.** A REVIEW THAT RESTATES QEQ'S HYDROGEN PROCEDURE, and nothing it computes is
used. It states that chi_H and J_HH "were fitted to reproduce the experimental
partial charge of five small molecules (HF, H2O, NH3, CH4, and LiH)", that the
exponent comes from lambda = 0.5, and that Q_H is iterated "starting from the
initial guess of null partial charge". The last is why amendment A10's
truncated-iteration variants start at zero.

It prints no LiH charge and compares QEq variants on metal-organic frameworks,
so it is not an oracle for anything here.

Online 2018; the volume is 2019. DOI and pages confirmed against Crossref.

### naserifar2017 — Polarizable Charge Equilibration Model for Predicting Accurate Electrostatic Interactions in Molecules and Solids

<a id="naserifar2017"></a>

> S. Naserifar, D. J. Brooks, W. A. Goddard III & V. Cvicek, 'Polarizable Charge Equilibration Model for Predicting Accurate Electrostatic Interactions in Molecules and Solids', J. Chem. Phys. 2017, 146, 124117.

| | |
| --- | --- |
| Identifier | [10.1063/1.4978891](https://doi.org/10.1063/1.4978891) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `naserifar2017.pdf` (not checked) |

**Why it is reference only.** GODDARD'S GROUP ON THE 1991 HYDROGEN TREATMENT, and a different model. It says
the original QEq's charge-dependent hydrogen "leads to a nonharmonic
dependence of energy, which in our experience can lead to unstable systems, so
PQEq eschews this complication". That is independent support for the
instability amendment A7 measured in LiH (map slope -14). PQEq's own
parameters and shell model are not implemented here.

Six papers downloaded from its "articles you might be interested in" list
(Vitale, Xiao, Pastorczak, Nocito, Sieradzan and Sundararaman, all J. Chem.
Phys. 2017) were searched in full text and contain nothing on LiH or QEq's
hydrogen; they are not registered.

ITS SUPPLEMENTARY MATERIAL IS HELD (`SupplementaryMaterial-PQEq.pdf`, 76 pp,
plus `SupplementaryMaterial-PQEq-par.txt` and `-PQEq1-par.txt`). Tables S1
and S2 give PQEq and PQEq1 parameters for the whole periodic table; hydrogen
has J = 12.98410 eV and no charge dependence. The 30 test structures (S5) are
schematic images and every charge and energy comparison (S6-S8) is a plot, so
no numeric oracle was found. See benchmarks/charges/models/TRIAGE.md.

DOI and pages confirmed against Crossref.

### chen2007 — QTPIE: Charge transfer with polarization current equalization. A fluctuating charge model with correct asymptotics

<a id="chen2007"></a>

> J. Chen & T. J. Martinez, 'QTPIE: Charge transfer with polarization current equalization. A fluctuating charge model with correct asymptotics', Chem. Phys. Lett. 2007, 438, 315-320.

| | |
| --- | --- |
| Identifier | [10.1016/j.cplett.2007.02.065](https://doi.org/10.1016/j.cplett.2007.02.065) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `chen2007.pdf` (not checked) |

**Why it is reference only.** QTPIE, TRIAGED AND HELD (benchmarks/charges/models/TRIAGE.md). Charge-transfer
variables attenuated by the ns Slater overlap (eqs 5-10), with Rappe-Goddard's
parameters unchanged and no hydrogen correction ("QEq(-H)"). Table 1 gives
polarizability eigenvalues for NaCl, water and phenol; ITS QTPIE COLUMN IS
RETRACTED by `chen2008erratum` and must never be a benchmark. Charges appear
only in figures, so no charge-level numeric oracle was found.

DOI and pages confirmed against Crossref.

### chen2008erratum — Erratum to QTPIE: Charge transfer with polarization current equalization. A fluctuating charge model with correct asymptotics

<a id="chen2008erratum"></a>

> J. Chen & T. J. Martinez, 'Erratum to QTPIE: Charge transfer with polarization current equalization. A fluctuating charge model with correct asymptotics', Chem. Phys. Lett. 2008, 463, 288.

| | |
| --- | --- |
| Identifier | [10.1016/j.cplett.2008.08.060](https://doi.org/10.1016/j.cplett.2008.08.060) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `chen2008.pdf` (not checked) |

**Why it is reference only.** THE CURRENT AUTHORITY ON QTPIE'S TABLE 1. One page: the QTPIE polarizability
eigenvalues "are incorrect due to a programming error"; QEq(-H) and QTPIE
"should have identical polarizabilities given the same parameters"; the
charge distributions are unaffected.

DOI and page confirmed against Crossref.

### chen2008framework — A unified theoretical framework for fluctuating-charge models in atom-space and in bond-space

<a id="chen2008framework"></a>

> J. Chen, D. Hundertmark & T. J. Martinez, 'A unified theoretical framework for fluctuating-charge models in atom-space and in bond-space', J. Chem. Phys. 2008, 129, 214113.

| | |
| --- | --- |
| Identifier | [10.1063/1.3021400](https://doi.org/10.1063/1.3021400) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `chen2008framework.pdf` (not checked) |

**Why it is reference only.** THEORY ONLY. Relates atom-space and bond-space fluctuating-charge models; no
numeric table, and its EPAPS concerns the combinatorics of the bond-space
hardness matrix.

DOI and article number confirmed against Crossref.

### verstraelen2013 — ACKS2: Atom-condensed Kohn-Sham DFT approximated to second order

<a id="verstraelen2013"></a>

> T. Verstraelen, P. W. Ayers, V. Van Speybroeck & M. Waroquier, 'ACKS2: Atom-condensed Kohn-Sham DFT approximated to second order', J. Chem. Phys. 2013, 138, 074108.

| | |
| --- | --- |
| Identifier | [10.1063/1.4791569](https://doi.org/10.1063/1.4791569) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `verstraelen2013.pdf` (not checked) |

**Why it is reference only.** ACKS2, NOT PURSUED AS A MOLECULAR CALCULATOR. Its only parameters are a pair
fitted to H-F dissociation (Table I), and its comparison is a figure, so there
are neither transferable parameters nor a numeric oracle.

DOI and article number confirmed against Crossref.

### nistor2006 — A generalization of the charge equilibration method for nonmetallic materials

<a id="nistor2006"></a>

> R. A. Nistor, J. G. Polihronov, M. H. Muser & N. J. Mosey, 'A generalization of the charge equilibration method for nonmetallic materials', J. Chem. Phys. 2006, 125, 094108.

| | |
| --- | --- |
| Identifier | [10.1063/1.2346671](https://doi.org/10.1063/1.2346671) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `nistor2006.pdf` (not checked) |

**Why it is reference only.** SPLIT-CHARGE EQUILIBRATION, THE FIRST GO-CANDIDATE (TRIAGE.md). Methods i-iv
of eq 4, fitted to B3LYP/6-31G(d,p) ESP charges "constrained ... to have net
zero charge" over 41 H/C/O/Si molecules; Table IV lists hexamethyldisiloxane's
charges under all four methods.

ITS SUPPLEMENT IS HELD as `nistor2006_si.pdf` (first saved as `nistor2006_si.pdf.pdf`;
same 50-page capture): its reference 39 names EPAPS
E-JCPSA6-125-520627 and the group site, and the held file is that site
archived (50 pp): every parameter list, Slater orbital exponents (H 2.315,
C 1.618, O 1.842, Si 1.818 per angstrom, credited to Sefcik et al. 2002), and
per-molecule tables of coordinates, ESP charges and methods i-iv charges. Its
pages state: "All information is licenced under the GNU: Reproduction by
nonprofit organizations or for academic use."

THE PUBLISHER'S SUPPLEMENT HOLDS NO GEOMETRY FILES. Alex downloaded the
supplementary material from the AIP article page (2026-09-15): it is this same
PDF (Acrobat Web Capture, 2006-05-23), and nothing else. The site's
`molecules/Mnnn.xyz` files are not in the Internet Archive either, so every
known route to the missing hydrogen coordinates is exhausted.

DOI and article number confirmed against Crossref.

### mathieu2007 — Split charge equilibration method with correct dissociation limits

<a id="mathieu2007"></a>

> D. Mathieu, 'Split charge equilibration method with correct dissociation limits', J. Chem. Phys. 2007, 127, 224103.

| | |
| --- | --- |
| Identifier | [10.1063/1.2803060](https://doi.org/10.1063/1.2803060) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `mathieu2007.pdf` (not checked) |

**Why it is reference only.** SPLIT-CHARGE EQUILIBRATION WITH A PAIR PENALTY, A GO-CANDIDATE (TRIAGE.md),
AND AN EXTERNAL TEST OF THE SHIPPED EEM. Table II's model B uses Bultinck et
al.'s chi and eta, identical to `bultinck2002a`'s table (measured); Table I
prints R^2 per element and sigma_q for "EEM EQ" against B3LYP/6-31G* Mulliken
charges.

ITS EPAPS (E-JCPSA6-127-509743) IS HELD as the `mathieu2007_si` folder: a
README and 194 EQ plus 55 TS .xyz files, each atom's coordinates followed by
its Mulliken charge. The deposit is exactly those files; there is no
supplement PDF. The README lists the deposit as "README.TXT,
A6.11.108.EPAPS.ZIP"; the ZIP itself is not held, only its extracted EQ and
TS directories. The deposit number is deposit metadata, not a second DOI.
TRIAGE.md's manifests hash every extracted file and the README.

CHECK 2.4 USES BOTH DIRECTORIES, AND EQ 13 CONTRADICTS EQ 8. Differentiating
eq 8's energy (with eqs 6 and 10) gives a kernel whose eta and Coulomb block
is the negative of eq 13's as printed, while eq 13 keeps +K_ij. The check
builds its system from eq 8 and keeps the literal eq 13 as a diagnostic.

DOI and article number confirmed against Crossref.

### verstraelen2011 — The Significance of Parameters in Charge Equilibration Models

<a id="verstraelen2011"></a>

> T. Verstraelen, P. Bultinck, V. Van Speybroeck, P. W. Ayers, D. Van Neck & M. Waroquier, 'The Significance of Parameters in Charge Equilibration Models', J. Chem. Theory Comput. 2011, 7, 1750-1764.

| | |
| --- | --- |
| Identifier | [10.1021/ct200006e](https://doi.org/10.1021/ct200006e) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-15 |
| Local copy | `verstraelen2011.pdf` (not checked) |

**Why it is reference only.** PARAMETER IDENTIFIABILITY, NOT AN ORACLE. It compares six EEM/SQE calibrations
(two training sets, three procedures) and states that the conventional
least-squares cost function based solely on atomic charges "is in general
ill-conditioned and not capable of fixing all parameters". Section II notes
the charges are invariant to shifting every electronegativity by the same
amount, and eq 10 writes the SQE energy in split charges with the
nonnegative kernel U^T J U + J'. Context for A10's non-unique refits and for
check 2.4's use of chi differences; its SQE is the bond-hardness form of
Nistor et al., not Mathieu's, and its supplement is not held.

DOI, pages and authors confirmed against Crossref.

### verstraelen2009 — The electronegativity equalization method and the split charge equilibration applied to organic systems: Parametrization, validation, and comparison

<a id="verstraelen2009"></a>

> T. Verstraelen, V. Van Speybroeck & M. Waroquier, 'The electronegativity equalization method and the split charge equilibration applied to organic systems: Parametrization, validation, and comparison', J. Chem. Phys. 2009, 131, 044127.

| | |
| --- | --- |
| Identifier | [10.1063/1.3187034](https://doi.org/10.1063/1.3187034) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-15 |
| Local copy | `verstraelen2009.pdf` (not checked) |

**Why it is reference only.** EEM AGAINST SQE ON ORGANIC MOLECULES, NOT AN ORACLE. It describes SQE as
introduced by Nistor et al., combining the EEM and atom-atom charge transfer
models. Its EPAPS supplement (not held) lists atom and bond types, the
training molecules, the optimised parameters and Z-matrices only for the chain
molecules of its applications, so it gives no geometry set to reproduce.

DOI and article number confirmed against Crossref.

### muser2012 — The chemical hardness of molecules and the band gap of solids within charge equilibration formalisms. Toward force field-based simulations of redox reactions

<a id="muser2012"></a>

> M. H. Muser, 'The chemical hardness of molecules and the band gap of solids within charge equilibration formalisms. Toward force field-based simulations of redox reactions', Eur. Phys. J. B 2012, 85, 135.

| | |
| --- | --- |
| Identifier | [10.1140/epjb/e2012-21081-8](https://doi.org/10.1140/epjb/e2012-21081-8) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-15 |
| Local copy | `10.1140@epjb@e2012-21081-8.pdf` (not checked) |

**Why it is reference only.** WHY SPLIT CHARGES, NOT AN ORACLE. Its abstract compares regular charge
equilibration, atom-atom charge transfer and SQE: in QE the hardness of
molecules and the band gap of solids approach zero with size, AACT can give
negative hardness, and SQE reproduces the generic behaviour of dielectrics.
It cites Mathieu 2007. The local filename is the DOI as downloaded; it is on
the deferred renaming list.

DOI and article number confirmed against Crossref.

### krykunov2017 — A New Split Charge Equilibration Model and REPEAT Electrostatic Potential Fitted Charges for Periodic Frameworks with a Net Charge

<a id="krykunov2017"></a>

> M. Krykunov, C. Demone, J. W.-H. Lo & T. K. Woo, 'A New Split Charge Equilibration Model and REPEAT Electrostatic Potential Fitted Charges for Periodic Frameworks with a Net Charge', J. Chem. Theory Comput. 2017, 13, 2858-2869.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jctc.6b00998](https://doi.org/10.1021/acs.jctc.6b00998) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-15 |
| Local copy | `krykunov2017.pdf` (not checked) |

**Why it is reference only.** PERIODIC SQE WITH A NET CHARGE, FOR THE DEFERRED ROADMAP ENTRY. Its abstract
states the original SQE formulation cannot be applied to systems with a net
charge, and reformulates it by transforming split charges into an atomic
charge basis. THE HELD COPY IS THE "JUST ACCEPTED" MANUSCRIPT (39 pages, no
journal pagination); the citation's pages come from Crossref, not the file.

DOI, pages and authors confirmed against Crossref.

### chelli1999 — Electrical response in chemical potential equalization schemes

<a id="chelli1999"></a>

> R. Chelli, P. Procacci, R. Righini & S. Califano, 'Electrical response in chemical potential equalization schemes', J. Chem. Phys. 1999, 111, 8569-8575.

| | |
| --- | --- |
| Identifier | [10.1063/1.480198](https://doi.org/10.1063/1.480198) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-15 |
| Local copy | `chelli1999.pdf` (not checked) |

**Why it is reference only.** RESPONSE AND POLARIZABILITY IN EQUALIZATION SCHEMES, HELD FOR LATER. Only the
title page has been read, so no claim is recorded; it bears on Mathieu's eq
18 polarizabilities, which check 2.4 leaves out of scope.

DOI, pages and authors confirmed against Crossref.

### sefcik2002 — Dynamic Charge Equilibration-Morse Stretch Force Field: Application to Energetics of Pure Silica Zeolites

<a id="sefcik2002"></a>

> J. Sefcik, E. Demiralp, T. Cagin & W. A. Goddard III, 'Dynamic Charge Equilibration-Morse Stretch Force Field: Application to Energetics of Pure Silica Zeolites', J. Comput. Chem. 2002, 23, 1507-1514.

| | |
| --- | --- |
| Identifier | [10.1002/jcc.10130](https://doi.org/10.1002/jcc.10130) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `sefcik2002.pdf` (not checked) |

**Why it is reference only.** CONTEXT FOR THE SILANE DISCREPANCY, NOT AN ORACLE. Goddard's group re-fitted
QEq's silicon and hydrogen to B3LYP ESP charges over a training set including
SiH4, replacing the iterated hydrogen with a quadratic one (Table 1: Si chi
5.204, J/2 3.876, R 0.9455; H chi 5.580, J/2 6.923, R 0.3184). It prints no
SiH4 charge (Figure 2 is a plot). Nistor et al. 2006 take their Si and H
Slater parameters from it.

DOI and pages confirmed against Crossref.

### oda2003 — Geometry-dependent atomic charge calculations using charge equilibration method with empirical two-center Coulombic terms

<a id="oda2003"></a>

> A. Oda & S. Hirono, 'Geometry-dependent atomic charge calculations using charge equilibration method with empirical two-center Coulombic terms', J. Mol. Struct. THEOCHEM 2003, 634, 159-170.

| | |
| --- | --- |
| Identifier | [10.1016/S0166-1280(03)00338-5](https://doi.org/10.1016/S0166-1280(03)00338-5) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `oda2003.pdf` (not checked) |

**Why it is reference only.** BACKGROUND ON LATER QEQ VARIANTS, AND NOT EVIDENCE ABOUT SPEED. It replaces the
two-centre Slater integrals with five empirical formulas and takes "original
QEq" charges from ArgusLab 3.0. It reports no timings and no per-atom charges
from the literal method, so it says nothing about why this application's
literal QEq takes 13-202 s; that is measured to be its numerical quadrature.

DOI and pages confirmed against Crossref.

### zhang2009 — Self-Consistent Charge Equilibration Method and Its Application to Au13Nan (n = 1, 10) Clusters

<a id="zhang2009"></a>

> M. Zhang & R. Fournier, 'Self-Consistent Charge Equilibration Method and Its Application to Au13Nan (n = 1, 10) Clusters', J. Phys. Chem. A 2009, 113, 3162-3170.

| | |
| --- | --- |
| Identifier | [10.1021/jp8063273](https://doi.org/10.1021/jp8063273) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `zhang2009.pdf` (not checked) |

**Why it is reference only.** A HIGHER-ORDER QEQ FOR METAL CLUSTERS, NOT A SOURCE FOR THE 1991 METHOD.
Suggested as evidence that QEq implementations use charge mixing; read, and
every one of its "mixing" hits is an alloy mixing index (how Au and Na atoms
mix in a cluster), not iteration mixing. Recorded so the claim is not
repeated.

DOI and pages confirmed against Crossref.

### thompson2002 — More reliable partial atomic charges when using diffuse basis sets

<a id="thompson2002"></a>

> J. D. Thompson, J. D. Xidos, T. M. Sonbuchner, C. J. Cramer & D. G. Truhlar, 'More reliable partial atomic charges when using diffuse basis sets', PhysChemComm 2002, 5, 117-134.

| | |
| --- | --- |
| Identifier | [10.1039/B206369G](https://doi.org/10.1039/B206369G) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `10.1039@B206369G.pdf` (not checked) |

**Why it is reference only.** CHARGE-MODEL BENCHMARKING (CM3), SILANES INCLUDED, AND NO QEQ. Suggested for the
SiH4 sign; it shows that what an atomic charge "is" depends on the partition,
which is true and does not bear on the question actually open here: whether
Rappe-Goddard's own parameters and equations reproduce their own printed
number.

DOI read off the PDF; Crossref's record carries the first page only.

### wells2014 — Charge Equilibration Based on Atomic Ionization in Metal-Organic Frameworks

<a id="wells2014"></a>

> B. A. Wells, C. De Bruin-Dickason & A. L. Chaffee, 'Charge Equilibration Based on Atomic Ionization in Metal-Organic Frameworks', J. Phys. Chem. C 2015, 119, 456-466.

| | |
| --- | --- |
| Identifier | [10.1021/jp510415h](https://doi.org/10.1021/jp510415h) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `wells2014.pdf` (not checked) |

**Why it is reference only.** LATER QEQ VARIANTS FOR MOFs, NOT A SOURCE FOR THE 1991 METHOD. It uses
DasGupta-Huzinaga integrals, Materials Studio's QEq parameters and a new
hydrogen treatment. Its description of Rappe-Goddard's hydrogen values does
not match their Table I, so it is not relied on for the 1991 details.

The PDF held is the December 2014 ASAP manuscript; the issue is 2015.
DOI and pages confirmed against Crossref.

### wilmer2012 — An Extended Charge Equilibration Method

<a id="wilmer2012"></a>

> C. E. Wilmer, K. C. Kim & R. Q. Snurr, 'An Extended Charge Equilibration Method', J. Phys. Chem. Lett. 2012, 3, 2506-2511.

| | |
| --- | --- |
| Identifier | [10.1021/jz3008485](https://doi.org/10.1021/jz3008485) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-16 |
| Local copy | `wilmer2012.pdf` (not checked) |

### ionescu2013 — Rapid Calculation of Accurate Atomic Charges for Proteins via the Electronegativity Equalization Method

<a id="ionescu2013"></a>

> C.-M. Ionescu, S. Geidl, R. Svobodová Vařeková & J. Koča, 'Rapid Calculation of Accurate Atomic Charges for Proteins via the Electronegativity Equalization Method', J. Chem. Inf. Model. 2013, 53, 2548-2558.

| | |
| --- | --- |
| Identifier | [10.1021/ci400448n](https://doi.org/10.1021/ci400448n) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-16 |
| Local copy | `ionescu2013.pdf` (not checked) |
| Used by | `src/openchem/chem/charge_equilibration.py`, `src/openchem/chem/geometry_charges.py`, `src/openchem/chem/data/eem_ionescu2013.json` |

### andersen1999 — Binding Energies in Atomic Negative Ions: III

<a id="andersen1999"></a>

> T. Andersen, H. K. Haugen & H. Hotop, 'Binding Energies in Atomic Negative Ions: III', J. Phys. Chem. Ref. Data 1999, 28, 1511-1533.

| | |
| --- | --- |
| Identifier | [10.1063/1.556047](https://doi.org/10.1063/1.556047) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-16 |
| Local copy | `andersen1999.pdf` (not checked) |

### moore1970 — Ionization Potentials and Ionization Limits Derived from the Analyses of Optical Spectra

<a id="moore1970"></a>

> C. E. Moore, 'Ionization Potentials and Ionization Limits Derived from the Analyses of Optical Spectra', NSRDS-NBS 34, National Bureau of Standards, 1970.

| | |
| --- | --- |
| Identifier | [10.6028/NBS.NSRDS.34](https://doi.org/10.6028/NBS.NSRDS.34) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-16 |
| Local copy | `Moore1970.pdf` (not checked) |

### wilmer2011 — Towards rapid computational screening of metal-organic frameworks for carbon dioxide capture: Calculation of framework charges via charge equilibration

<a id="wilmer2011"></a>

> C. E. Wilmer & R. Q. Snurr, 'Towards rapid computational screening of metal-organic frameworks for carbon dioxide capture: Calculation of framework charges via charge equilibration', Chem. Eng. J. 2011, 171, 775-781.

| | |
| --- | --- |
| Identifier | [10.1016/j.cej.2010.10.035](https://doi.org/10.1016/j.cej.2010.10.035) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-15 |
| Local copy | `wilmer2011.pdf` (not checked) |

**Why it is reference only.** THE PRIOR REPORT WILMER 2012's SI CITES FOR ITS ORBITAL-OVERLAP TERM. Read for
TRIAGE check 2.9 to resolve that term's printed form, and it does NOT resolve
it: it gives the two-centre Coulomb integral in two ALTERNATIVE forms -- a 1s
Slater solution (its eq 6) and a Gaussian one (eq 7) -- neither of which is the
2012 SI's eq 64. The published source code settles the model instead (3.9).

It also states the hydrogen treatment the later paper replaced: chi_H = 4.528
eV and J_H = 13.8904 eV with a charge-dependent idempotential, iterated.

DOI VERIFIED AGAINST CROSSREF AFTER A WRONG ONE WAS CIRCULATED: an earlier
note in this session gave 10.1016/j.cej.2011.02.023, which is Mariz, Leiza and
de la Cal on latex particle growth, Chem. Eng. J. 168, 938 -- a different
paper entirely. The identifier here resolves to the title above.

### wilmer2012_correction — Correction to 'An Extended Charge Equilibration Method'

<a id="wilmer2012_correction"></a>

> C. E. Wilmer, K. C. Kim & R. Q. Snurr, 'Correction to 'An Extended Charge Equilibration Method'', J. Phys. Chem. Lett. 2012, 3, 2897.

| | |
| --- | --- |
| Identifier | [10.1021/jz301439a](https://doi.org/10.1021/jz301439a) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-15 |
| Local copy | `wilmer2012_si/jz301439a_si_001/` (not checked) |

**Why it is reference only.** THE CORRECTION THAT CARRIES EQEQ'S SOURCE CODE. Its entire content is that
"additional Supporting Information files should have been included in the
original paper", and its SI holds what the 2012 paper's own SI page 1 listed
but did not ship: EQeq_v1_00.cpp, ionizationdata.dat, chargecenters.dat and a
sample NaCl.cif.

WITHOUT IT, CHECK 2.9 COULD NOT HAVE REPRODUCED THE PUBLISHED CHARGES. Four
things it settles that the article does not state: the orbital term's first
coefficient is 2J/k where eq 64 prints J/K; the constants are k = 14.4 with a
scaling lambda = 1.2 (so 8.64 eV A per pair, not 14.399645/1.67 = 8.6226);
direct summation is the default rather than Ewald; and the published charges
are rounded to three digits with the first |sum| x 1000 atoms nudged to restore
neutrality. Section 3.9 records the reproduction those four made possible.

The code is read, never vendored: it carries the publisher's SI terms, and
this repository is GPL-3.0-or-later.

### mortier1986 — Electronegativity Equalization Method for the Calculation of Atomic Charges in Molecules

<a id="mortier1986"></a>

> W. J. Mortier, S. K. Ghosh & S. Shankar, 'Electronegativity Equalization Method for the Calculation of Atomic Charges in Molecules', J. Am. Chem. Soc. 1986, 108, 4315-4320.

| | |
| --- | --- |
| Identifier | [10.1021/ja00275a013](https://doi.org/10.1021/ja00275a013) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-14 |
| Local copy | `mortier1986.pdf` (not checked) |
| Used by | `src/openchem/chem/charge_equilibration.py` |

**Why it is reference only.** WHERE EEM COMES FROM, and not what this application computes. Bultinck 2002
part I builds its equation (its eq 1-3) on this paper's formalism, and its
Table 1 prints Mortier's parameters beside its own for comparison.

Read for an oracle and found unusable as one: it prints the corrections
Delta chi and Delta eta (its Table I) and calibration statistics, but no
per-molecule charges with the geometries they were computed on, so no
number here can be checked against it. The PDF prints no DOI; the identifier
was confirmed against Crossref.

### huber1979 — Molecular Spectra and Molecular Structure IV. Constants of Diatomic Molecules

<a id="huber1979"></a>

> K. P. Huber & G. Herzberg, 'Molecular Spectra and Molecular Structure IV. Constants of Diatomic Molecules', Van Nostrand Reinhold, New York, 1979.

| | |
| --- | --- |
| Identifier | Molecular Spectra and Molecular Structure IV. Constants of Diatomic Molecules (Huber & Herzberg, 1979) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-14 |
| Local copy | `huber1979.pdf` (not checked) |
| Used by | `tests/fixtures/charges/geometries.csv`, `src/openchem/chem/open_shell.py`, `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`, `src/openchem/chem/open_shell_geometry.py` |

**Why it is reference only.** THE EXPERIMENTAL BOND LENGTHS THE QEQ ORACLES RUN AT, and nothing the
application computes. Rappé & Goddard cite this book (their reference 10) for
their diatomic geometries.

The ground-state r_e of 23 diatomics (the 20 alkali halides of their Table II,
plus HF, LiH and HCl) were read from each table page rendered upright, with
book page and PDF page recorded per row in the fixture. Huber & Herzberg print
the last, least certain digit as a subscript; the fixture says where, and uses
that digit.

The held PDF's title page names Springer Science+Business Media; the citation
above is the edition the paper cites.

READ AGAIN 2026-11-15 FOR THE OPEN-SHELL WORK (`chem/open_shell.py`, `TRIPLET_GROUND_STATES`): the ground-state r_e of NO 1.15077 A (PDF page 489, X 2Pi), O2 1.20752 A (page 511, X 3Sigma-g-), OH 0.96966 A (page 521), S2 1.8892 A (page 577, X 3Sigma-g-), Se2 2.1660 A (page 595; the X1 spin-orbit component, with 2.1628 A for X2 on the same page) and SO 1.481087 A (page 635, X 3Sigma-). Located by searching the text layer for each value, then each line read in place. The ground-state triplet assignment of O2, SO and S2 is therefore backed by this book, in addition to the measured ORCA energies.

### marsili1980 — pi-Charge Distribution from Molecular Topology and pi-Orbital Electronegativity

<a id="marsili1980"></a>

> M. Marsili & J. Gasteiger, 'pi-Charge Distribution from Molecular Topology and pi-Orbital Electronegativity', Croatica Chemica Acta 1980, 53, 601-614.

| | |
| --- | --- |
| Identifier | Croat. Chem. Acta 53 (4) 601-614 (1980), CCA-1246 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-26 |
| Local copy | `cca1246.pdf` (not checked) |
| Used by | `src/openchem/chem/electronic_properties.py`, `src/openchem/chem/data/pi_orbital_electronegativity.json` |

PRE-DOI AND MARKED "Conference Paper" ON ITS OWN FIRST PAGE, which is worth
recording because a conference paper and a journal article are not the same
kind of claim. The PDF confirms itself as CROATICA CHEMICA ACTA CCACAA 53
(4) 601-614 (1980) CCA-1246.

TABLE I (p 606) SHIPS, all 11 rows, as the pi component of
`orbital_electronegativity`. chi_pi = a + b*q + c*q^2 is the paper's eq (7),
evaluated at the converged PEOE SIGMA charge -- what the paper calls the
starting POE values.

**READ OFF A 300 dpi RENDER, AND THAT CAUGHT ONE ERROR IN 33 VALUES.** The
scan's OCR text layer gives b = 11.13 for O-sp2 where the page prints 11.73.
Same one-in-fifty-three the Drago E/C audit found at 3.13 against 3.12, and a
validation that averages would never have seen it. The shipped JSON records
the paper's own row labels so a future audit runs line by line.

WHAT DOES NOT SHIP IS THE PI-CHARGE ITERATION. eqs (8)-(10) were implemented
and measured against the dipole table of [source:gasteiger1985] and came out
WORSE than no pi term at all -- 0.834 D against 0.794 D. See
docs/VALIDATION.md; the shipped values are the starting POE and say so.

### gasteiger1985 — Calculation of the Charge Distribution in Conjugated Systems by a Quantification of the Resonance Concept

<a id="gasteiger1985"></a>

> J. Gasteiger & H. Saller, 'Calculation of the Charge Distribution in Conjugated Systems by a Quantification of the Resonance Concept', Angew. Chem. Int. Ed. Engl. 1985, 24, 687-689.

| | |
| --- | --- |
| Identifier | [10.1002/anie.198506871](https://doi.org/10.1002/anie.198506871) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `gasteiger1985.pdf` (not checked) |

**Why it is not shipped.** PEPE -- partial equalization of pi-electronegativity. MEASURED AND REFUSED
2026-08-26, which is a stronger statement than the "held for that work" this
field carried before.

The paper specifies the WEIGHTING completely -- eqs (d)-(j) and all six
factors, f_a 0.65, f_b 0.30, f_c 0.133, f_e 1.00, f_sp 0.50, f_s 0.33, over
8 cycles -- and does NOT specify the resonance-structure ENUMERATION, which
lived in the PL/1 program the paper describes. A reconstruction of it scores
0.693 D against the paper's own 0.164 D on its Table I, and closing that gap
means tuning an unspecified enumeration until 15 numbers agree, which is
fitting rather than reconstructing. docs/VALIDATION.md carries the table.

ITS TABLE I IS STILL USED, as the ORACLE that refused the reconstruction --
15 molecules with experimental and calculated dipole moments. That is a
different thing from backing a shipped number, which is why this stays
assessed_not_shipped.

THE PDF OPENS ON A DIFFERENT ARTICLE -- page 1 carries the tail of an
oligonucleotide paper's reference list, and the Gasteiger-Saller article
begins partway down it. Same trap as the Drago & Wayland 1965 scan; confirmed
present by full-text search rather than by reading page 1.

### wildman1999 — Prediction of Physicochemical Parameters by Atomic Contributions

<a id="wildman1999"></a>

> S. A. Wildman & G. M. Crippen, 'Prediction of Physicochemical Parameters by Atomic Contributions', J. Chem. Inf. Comput. Sci. 1999, 39, 868-873.

| | |
| --- | --- |
| Identifier | [10.1021/ci990307l](https://doi.org/10.1021/ci990307l) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `wildman1999.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py`, `src/openchem/chem/alignment.py`, `src/openchem/chem/mpo_scores.py`, `src/openchem/chem/ph_curves.py` |

The atom typing behind RDKit's Crippen.MolLogP, Crippen.MolMR and
rdMolDescriptors._CalcCrippenContribs -- so it backs `crippen_logp_contrib`,
`crippen_mr_contrib`, the `mol_logp` descriptor, the logD curve's LogP term,
CNS MPO and the alignment overlay's colouring.

68 atomic contributions to log P fitted on 9920 molecules (r2 = 0.918), and a
separate 3412-molecule set for MR (r2 = 0.997).

### ertl2000 — Fast Calculation of Molecular Polar Surface Area as a Sum of Fragment-Based Contributions and Its Application to the Prediction of Drug Transport Properties

<a id="ertl2000"></a>

> P. Ertl, B. Rohde & P. Selzer, 'Fast Calculation of Molecular Polar Surface Area as a Sum of Fragment-Based Contributions and Its Application to the Prediction of Drug Transport Properties', J. Med. Chem. 2000, 43, 3714-3717.

| | |
| --- | --- |
| Identifier | [10.1021/jm000942e](https://doi.org/10.1021/jm000942e) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `ertl2000.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py`, `src/openchem/chem/mpo_scores.py`, `src/openchem/chem/bbb_stereo.py` |

TPSA, reached through RDKit's rdMolDescriptors.CalcTPSA. It backs
`polar_surface_area`, CNS MPO's polarity term and the BBB descriptors.

TOPOLOGICAL, NOT GEOMETRIC, AND THAT IS THE WHOLE POINT OF THE PAPER: 43
polar fragment contributions fitted to single-conformer 3D PSA over 34810
molecules, giving practically identical results 2-3 orders of magnitude
faster. So it needs no conformer, which is why the calculator is a DRAWING
one.

### baell2010 — New Substructure Filters for Removal of Pan Assay Interference Compounds (PAINS) from Screening Libraries and for Their Exclusion in Bioassays

<a id="baell2010"></a>

> J. B. Baell & G. A. Holloway, 'New Substructure Filters for Removal of Pan Assay Interference Compounds (PAINS) from Screening Libraries and for Their Exclusion in Bioassays', J. Med. Chem. 2010, 53, 2719-2740.

| | |
| --- | --- |
| Identifier | [10.1021/jm901137j](https://doi.org/10.1021/jm901137j) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `baell2010.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

The PAINS catalogue, reached through RDKit's
FilterCatalogParams.FilterCatalogs.PAINS. One of the four `AlertResult`
producers this project classes as a genuine warning rather than an
information carrier.

A PAINS HIT IS NOT A VERDICT ON A COMPOUND. The paper's filters identify
substructures that appear as frequent hitters across unrelated assays; that
is a statement about assay interference, not about toxicity or activity.

### brenk2008 — Lessons Learnt from Assembling Screening Libraries for Drug Discovery for Neglected Diseases

<a id="brenk2008"></a>

> R. Brenk, A. Schipani, D. James, A. Krasowski, I. H. Gilbert, J. Frearson & P. G. Wyatt, 'Lessons Learnt from Assembling Screening Libraries for Drug Discovery for Neglected Diseases', ChemMedChem 2008, 3, 435-444.

| | |
| --- | --- |
| Identifier | [10.1002/cmdc.200700139](https://doi.org/10.1002/cmdc.200700139) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `brenk2008.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

The BRENK catalogue, reached through RDKit's
FilterCatalogParams.FilterCatalogs.BRENK. Distinct from PAINS: these are
substructures excluded when assembling screening libraries for neglected
diseases, on toxicity, reactivity and metabolic grounds rather than on assay
interference.

Volume and pages read from the PDF's own running footer,
ChemMedChem 2008, 3, 435 - 444, since page 1 carries only the DOI.

### bickerton2012 — Quantifying the chemical beauty of drugs

<a id="bickerton2012"></a>

> G. R. Bickerton, G. V. Paolini, J. Besnard, S. Muresan & A. L. Hopkins, 'Quantifying the chemical beauty of drugs', Nature Chemistry 2012, 4, 90-98.

| | |
| --- | --- |
| Identifier | [10.1038/nchem.1243](https://doi.org/10.1038/nchem.1243) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `bickerton2012.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

QED, reached through RDKit's QED.qed. It backs the `qed` descriptor.

A DESIRABILITY AGGREGATE, NOT A PROBABILITY. QED combines eight
asymmetric-double-sigmoidal desirability functions over molecular
properties; a value near 1 says a molecule sits where oral drugs
concentrate, not that it is one, and not that a low scorer cannot be a drug.

RDKit's implementation carries no stated deviation from the paper, unlike
[source:ertl2009] -- which is why this one may be validated against the
paper's printed values and that one may not.

### ertl2009 — Estimation of synthetic accessibility score of drug-like molecules based on molecular complexity and fragment contributions

<a id="ertl2009"></a>

> P. Ertl & A. Schuffenhauer, 'Estimation of synthetic accessibility score of drug-like molecules based on molecular complexity and fragment contributions', Journal of Cheminformatics 2009, 1, 8.

| | |
| --- | --- |
| Identifier | [10.1186/1758-2946-1-8](https://doi.org/10.1186/1758-2946-1-8) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `ertl2009.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

The SA score, reached through RDKit's bundled Contrib/SA_Score/sascorer.py.
It backs the `sa_score` descriptor. 1 is easy to make, 10 is very hard, and
it scores EASE OF SYNTHESIS rather than whether a route is known to exist.

**THE SHIPPED IMPLEMENTATION IS NOT THE PAPER'S, AND SAYS SO ITSELF.**
sascorer.py's own header records "several small modifications to the
original paper ... particularly slightly different formula for macrocyclic
penalty and taking into account also molecule symmetry (fingerprint
density)", and puts the agreement with Ertl's original PipelinePilot
implementation at **r2 = 0.97** over 10k diverse molecules -- not 1.0.

So the paper is the scientific DEFINITION and RDKit is the IMPLEMENTATION
UNDER TEST, and validating the shipped number against the paper's printed
values would be an acceptance test that fails against correct code. This is
the same split [source:vogel_drago1996] records with `_parameter_scale`: a
table on one normalisation must not be cited to a paper on another.

`verification` stays at `citation` for exactly that reason. It cannot become
`citation_and_claim` against this paper, because the number this project
ships is not this paper's number.

### joback1987 — Estimation of Pure-Component Properties from Group-Contributions

<a id="joback1987"></a>

> K. G. Joback & R. C. Reid, 'Estimation of Pure-Component Properties from Group-Contributions', Chemical Engineering Communications 1987, 57, 233-243.

| | |
| --- | --- |
| Identifier | [10.1080/00986448708960487](https://doi.org/10.1080/00986448708960487) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-25 |
| Local copy | `joback1987.pdf` (not checked) |
| Used by | `src/openchem/chem/joback.py`, `src/openchem/chem/data/joback_groups.json`, `tests/test_joback_table.py`, `tests/test_joback_fragmenter.py` |

Table III's 41 group contributions, for eleven properties: Tb, Tf, Tc, Pc,
Vc, dHf298, dGf298, ideal-gas Cp(T), dHvap, dHfus and liquid viscosity.
Table II carries the estimation equations.

**TRANSCRIBED FROM A 300 dpi RENDER, NOT THE TEXT LAYER**, and the reason is
measured rather than precautionary. The OCR substitutes PLAUSIBLE characters,
so a junk-character metric scores those pages at 0.1% and calls them clean:
on p235 five of 119 values are corrupted ('0.011]' for 0.0111, '0.0]68' for
0.0168, '0.00]9' for 0.0019, and '0.0076' with a MIDDLE DOT for its decimal
point), and on p236 every heat-capacity exponent is wrong the same way --
'1.95E + I' for 1.95E+1, 'l.53E - 4' for 1.53E-4.

**TWO INDEPENDENT ROUTES AGREE ON 563 OF 564 VALUES.** Every transcribed
number was searched for in the whitespace-stripped text layer; the single
value not found is '>CH-' Cp coefficient a = -23.0, and the text layer holds
'-2.30E+I' in that position -- the diagnosed corruption, confirmed rather
than assumed. Same shape as the TSEI radii, where a transcription and a
back-calculation sharing no step agreed seven times for seven.

**citation_and_claim BECAUSE THE PAPER'S OWN WORKED EXAMPLE REPRODUCES.**
Tables IV and V estimate all eleven properties for p-dichlorobenzene and
print every intermediate summation; `tests/test_joback_table.py` reproduces
them.

**AND THAT ACCEPTANCE TEST FOUND AN INCONSISTENCY IN THE PAPER.** Table III
prints the -Cl heat-capacity 'c' coefficient as 1.87E-4 while Table IV's
worked example uses 1.874e-4 -- verified from the text layer ('1.874' occurs
on p239 and not on p237) and settled by arithmetic, since only the
four-digit value reproduces the printed sum(c) = 8.42e-5. This table ships
Table III's rounded value, because Table III is the reference table and the
fourth digit is known for exactly one group out of 41. The consequence is
about 0.1-0.3% on Cp for chlorinated compounds, asserted rather than
tolerated.

One printed artifact recorded rather than silently corrected: p238's nitrogen
block prints '>H- (nonring)' where '>N- (nonring)' belongs, recoverable from
the same table's other three pages.

Table VI (p240) carries the paper's own regression errors, which become the
declared uncertainty per property: Tb 12.9 K over 438 compounds, Tf 22.6 K,
Tc 4.8 K, Pc 2.1 bar, Vc 7.5 cm3/mol, dHf 8.4 kJ/mol, dGf 8.4 kJ/mol,
dHvap 1.27 kJ/mol, dHfus 2.0 kJ/mol. The paper says outright that Tb and
especially Tf "are not accurate and should be considered as only very
approximate".

### stein1994 — Estimation of Normal Boiling Points from Group Contributions

<a id="stein1994"></a>

> S. E. Stein & R. L. Brown, 'Estimation of Normal Boiling Points from Group Contributions', Journal of Chemical Information and Computer Sciences 1994, 34, 581-587.

| | |
| --- | --- |
| Identifier | [10.1021/ci00019a016](https://doi.org/10.1021/ci00019a016) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-12-08 |
| Local copy | `stein1994.pdf` (not checked) |
| Used by | `src/openchem/chem/stein_brown.py`, `src/openchem/chem/data/stein_brown_groups.json`, `tests/test_stein_brown_table.py`, `tests/test_stein_brown_fragmenter.py`, `docs/explainers/stein_brown.md`, `docs/JOBACK_COVERAGE_DESIGN.md`, `docs/LITERATURE_LOG.md` |

Table 1's 85-group Delta Tb column and equations (1)-(2) on p582. Shipped as
a boiling-point calculator only. Table 1 also prints Delta theta and Delta Pc
(for Lee-Kesler); those columns are not used.

**TRANSCRIBED FROM A 300 dpi RENDER, NOT THE TEXT LAYER.** The PDF is an
Acrobat Capture scan. Its OCR garbles Table 1 (plausible wrong digits). Same
bar as joback1987.

**citation_and_claim BECAUSE THE TABLE AND THE TWO EQUATIONS WERE READ FROM
THE PAGE IMAGE.** The paper does not walk a molecule. Acceptance is the 85
printed Delta Tb values plus eq. 1/2 applied to a complete decomposition
(benzene is 6 x aaCH -> uncorrected 369.38 K). Parentheticals in Table 1 are
the Joback-start (SIc) increments and are stored as joback_sic where printed;
they are not the Stein-Brown sum.

**NOT A JOBACK EXTENSION IN THIS APPLICATION.** Joback and Reid 1987 stays 41
groups and eleven properties. Ring >N- is Stein-Brown's own 32.77 K row, not
Joback's non-ring 11.74 K.

Paper errors quoted on the result: Aldrich MAE 15.5 K (fitting set), HODOC
MAE 20.4 K (holdout).

### klapotke2017 — Chemistry of High-Energy Materials

<a id="klapotke2017"></a>

> T. M. Klapoetke, 'Chemistry of High-Energy Materials', 4th edition, De Gruyter, Berlin/Boston, 2017. ISBN 978-3-11-053631-7.

| | |
| --- | --- |
| Identifier | [10.1515/9783110536515](https://doi.org/10.1515/9783110536515) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-25 |
| Local copy | `chemistry-of-high-energy-materials 4th.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_energetics.py` |

The oxygen-balance definition (p127) and its reference table (Table 4.1,
p128). Both closed forms are printed and BOTH ARE SHIPPED, because they are
different quantities for the same substance -- TNT is -74.0% to CO2 and
-24.7% to CO -- and the book subscripts them for that reason.

    Omega_CO2 = [d - (2a) - (b/2)] x 1600 / M
    Omega_CO  = [d -   a  - (b/2)] x 1600 / M

**THE EDITION DECIDES THE DOI.** The 6th edition is 10.1515/9783110739503;
this is the 4th, whose e-ISBN 978-3-11-053651-5 is the 9783110536515 the
page's own chapter DOI carries. Registering the edition actually read.

**citation_and_claim BECAUSE TABLE 4.1'S NINE ROWS ALL REPRODUCE**, worst
deviation 0.08 percentage points, which is the book's own one-decimal
printing. The table prints a FORMULA beside each value, and that is what
caught a wrong fixture: the first hexanitrostilbene SMILES was a dinitro
compound, C14H10N2O4 against the printed C14H6N6O12, which would have read
as a 104 percentage-point failure of the code.

**AND READING IT SETTLED A SIGN A REVIEW GOT BACKWARDS.** A review of this
work supplied the expression with a leading minus while quoting TNT at -74%
in the same sentence; the negated form gives TNT +73.97 and nitroglycerin
-3.52, both exactly inverted. The book's form has no leading minus.

TWO PLACES WHERE THIS BOOK DEPARTS FROM ITS OWN PRIMARY SOURCES, both found
by reading those sources and both recorded so nobody "corrects" the code
toward the textbook:

- **The Kamlet-Jacobs constant.** p253 and the Appendix give K = 15.88;
  [source:kamlet1968], which is this book's own ref [17], states 15.58
  three times -- the abstract, Eq. (8), and as the slope of its Fig. 1. The
  string '15.88' does not occur in that paper.
- **The sublimation rule.** The Appendix prints `dHsub = 188 Tm`; its ref
  [25], Westwell et al., fits `y = mx + c` with c = 0.522 kJ/mol, which the
  book drops. See [source:westwell1995] for why that rule is not used here
  at all.

The book also carries the Springall-Roberts rules and a worked TNT
decomposition (Table 4.2), which is the fixture the detonation work will
need.

### akhavan2011 — The Chemistry of Explosives

<a id="akhavan2011"></a>

> J. Akhavan, 'The Chemistry of Explosives', 3rd edition, Royal Society of Chemistry, Cambridge, 2011. ISBN 978-1-84973-330-4.

| | |
| --- | --- |
| Identifier | 978-1-84973-330-4 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-23 |
| Local copy | `the-chemistry-of-explosives_V3.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

The independent check on [source:meyer2016]'s products. Chapter 5 (p86)
defines the balance in the same words -- "complete conversion of the
explosive material to carbon dioxide, water, sulfur dioxide, aluminium
oxide, etc." -- and Table 5.2 (p88) prints three compounds beyond C/H/N/O.
Silver azide 0.00 (silver left as the metal), lead azide -5.49 and lead
styphnate -18.79 (lead to PbO, the water of the monohydrate included) all
agree with Meyer's products to 0.01.

**MERCURY IS THE ONE DISAGREEMENT.** Table 5.2's mercury fulminate is -16.86,
which is mercury to HgO; Meyer prints -11.2, mercury left as the metal. The
calculator follows Meyer and states Akhavan's value for the structure in
its limitations.

The book prints no DOI; the ISBN is the one on its imprint page. The text
layer drops minus signs (Table 5.2 reads "73.96" for TNT); the signs are
the book's, read from its Eq. 5.1. Its Eq. 5.2 and the TNT example are the
C/H/N/O form [source:klapotke2017] already supplies.

### tsang1974 — An Appraisal of Methods for Estimating Self-Reaction Hazards

<a id="tsang1974"></a>

> W. Tsang & E. S. Domalski, 'An Appraisal of Methods for Estimating Self-Reaction Hazards', NBSIR 74-551, National Bureau of Standards, Washington, D.C., June 1974 (interim report for the Department of Transportation).

| | |
| --- | --- |
| Identifier | NBSIR 74-551 (National Bureau of Standards, 1974) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `An Appraisal of Methods for Estimating Self-Reaction Hazards_1974.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

**THE ONLY SOURCE FOUND THAT STATES A BROMINE PRODUCT.** After Meyer, Conkling,
Persson, Cooper, Akhavan, Klapoetke's textbook and three-volume Encyclopedia, a
brominated-TNT preprint and 68 LMU dissertations printed no bromine balance,
this US Government report (so freely redistributable) does. Section C, "Oxygen
Balance" (p13, read from the page image), writes the reaction and the formula
for each composition class, the halogen ones being

    C(a)H(b)Cl(e) + (a + b/4 - e/4) O2 -> a CO2 + (b/2 - e/2) H2O + e HCl
    C(a)H(b)Br(f) + (a + b/4 - f/4) O2 -> a CO2 + (b/2 - f/2) H2O + f HBr
    oxygen balance = -1600 (2a + b/2 - f/2) / (formula wt.)

so bromine goes to HBr, sparing half an oxygen exactly as chlorine does to
HCl. Table 4 (p14) prints propargyl bromide C3H3Br at -94.1%, which the
formula gives (-94.15), and vinyl chloride -128.0 and ethyl chloride -148.8,
which it gives too. The tests reproduce those three.

Not every row of its Table 4 is used. Its nitromethane (-13.1) is one third of
the formula's -39.3, its mercury fulminate (-16.9) burns mercury to HgO where
Meyer leaves it as the metal, and its silver azide (-10.7) follows neither
convention here; none of those rows is a halogen compound.

The report's formulas are printed for hydrocarbons (and the chloro and bromo
ones for C/H/X only); the extension to oxygen and nitrogen is the same as for
every other element here. It prints no metal bromide, no balance for a bromine
compound that also holds oxygen or nitrogen, and no Br2 figure, so none of
those is given; a bromine a metal takes follows the chlorides.

### wang2024 — A high density and low sensitivity carrier explosive promising to replace TNT: 3-Bromo-5-fluoro-2,4,6-trinitroanisole

<a id="wang2024"></a>

> Y. Wang, X. Song, Z. Yu, D. Song, C. An & F. Li, 'A high density and low sensitivity carrier explosive promising to replace TNT: 3-Bromo-5-fluoro-2,4,6-trinitroanisole', Energetic Materials Frontiers 5, 131-140 (2024).

| | |
| --- | --- |
| Identifier | [10.1016/j.enmf.2024.06.003](https://doi.org/10.1016/j.enmf.2024.06.003) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `A high density and low sensitivity carrier explosive promising to replace TNT 3-Bromo-5-fluoro-2,4,6-trinitroanisole.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

Open access (CC BY-NC-ND). Table 1 prints OB(CO2), "all C element is oxidized
to CO2", for three halogenated trinitroanisoles and for the carriers beside
them: 3-bromo-5-fluoro-2,4,6-trinitroanisole -35.3%, 3-bromo-2,4,6-trinitroanisole
(TNBA) -42.2%, 3,5-difluoro-2,4,6-trinitroanisole -43.0%, TNT -74.0%, DNAN
-96.9%. Each reproduces to the printed digit with bromine going to HBr and
fluorine to HF (-35.29, -42.23, -42.99, -73.97, -96.90), so this is a third
independent statement of the bromine convention (after [source:tsang1974] and
[source:lease2023]) and the first for a compound with BOTH halogens.

**THE SAME COMPOUND'S PATENT PRINTS -40.00%, WHICH IS THE HALOGENS IGNORED.**
The applicants' Chinese patent application CN 117447330 A (2024) states an
oxygen balance of -40.00% for the same bromofluorotrinitroanisole. That is the
plain C/H/N/O formula with no halogen term (the CO2 balance with every
halogen left as the element and no hydrogen spared), where the peer-reviewed
paper of the same group prints -35.3. The paper is used; the patent is
recorded as the disagreement. Its Table 5 mixtures (-31 and -44%) are
formulations and are not used.

### lease2023 — Halogenated PETN derivatives: interplay between physical and chemical factors in explosive sensitivity

<a id="lease2023"></a>

> N. Lease, K. D. Spielvogel, J. V. Davis, J. T. Tisdale, L. M. Klamborowski, M. J. Cawkwell & V. W. Manner, 'Halogenated PETN derivatives: interplay between physical and chemical factors in explosive sensitivity', Chemical Science 14, 7044-7056 (2023).

| | |
| --- | --- |
| Identifier | [10.1039/D3SC01627G](https://doi.org/10.1039/D3SC01627G) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `Lease2023.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

Open access. Table 3 prints the oxygen balance of three brominated pentaerythritol
tetranitrate (PETN) derivatives, "calculated ... using stoichiometry": the
mono-, di- and tri-bromo compounds (one, two or three nitrate ester groups
replaced by bromine) at -21.6, -32.0 and -41.4%. HBr reproduces them to
0.3 points (-21.55, -31.82, -41.10), where Br2 left over would give -24.0,
-36.4 and -47.6, so it is a second, independent statement that bromine goes to
HBr, and the only printed value for a bromine compound that holds oxygen and
nitrogen. The 0.3 is not hidden: the paper does not give its atomic masses.

**ITS CHLORINE AND IODINE ROWS LOOK SWAPPED, SO THEY ARE NOT USED.** The printed
chloro row (-21.0, -28.7, -34.5) reproduces the IODO compounds with iodine
left as I2, and the printed iodo row (-24.9, -42.8, -64.7) reproduces the chloro
compounds with HCl. A heavier halogen cannot make the balance more negative at
the same oxygen deficit, so the labels, not the numbers, look wrong. The bromine
rows do not depend on it.

### dufter2026 — Investigation of Next-Generation Visible Light-Producing Pyrotechnics

<a id="dufter2026"></a>

> A. M. W. Dufter-Muenster, 'Investigation of Next-Generation Visible Light-Producing Pyrotechnics', Dissertation, Ludwig-Maximilians-Universitaet Muenchen, Fakultaet fuer Chemie und Pharmazie, 2026 (Klapoetke group).

| | |
| --- | --- |
| Identifier | <https://edoc.ub.uni-muenchen.de/37604/> |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

States cerium's product with a value that reproduces: "Ceric ammonium nitrate
(CAN) has an oxygen balance of 35.02% assuming combustion to cerium(IV)
oxide". (NH4)2Ce(NO3)6 gives +35.02 to the printed digit with Ce to CeO2. The
same passage prints stearic acid at -292.46% (C/H/O) and a 15:1 CAN/stearic
acid mixture at 14.55%, which is the mass-weighted sum; both reproduce.

**ITS LITHIUM BORATE TABLES DO NOT FOLLOW ITS OWN FOOTNOTE.** The footnote says
"oxygen balance with respect to formation of CO2, Li2O and B2O3", but the
printed values (lithium 5-aminotetrazolate -52.75, lithium
dihydrobis(tetrazol-1-yl)borate monohydrate -54.58) reproduce only with the
lithium and the boron left UNOXIDISED. So its statements of Li2O and B2O3 are
not used as evidence, and none of its table values is a test.

Open-access thesis, found while searching the Klapoetke group's LMU
dissertations for a bromine balance: eighteen were read and none prints one.

### persson1994 — Rock Blasting and Explosives Engineering

<a id="persson1994"></a>

> P.-A. Persson, R. Holmberg & J. Lee, 'Rock Blasting and Explosives Engineering', CRC Press, Boca Raton, 1994 (ISBN 0-8493-8978-X); reprinted 2018.

| | |
| --- | --- |
| Identifier | [10.1201/9780203740514](https://doi.org/10.1201/9780203740514) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `Rock Blasting and Explosives Engineering -- Per-Anders Persson (Author); Roger Holmberg (Author); Jaimin -- 1, 2018 may 04.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

An independent statement of the whole accounting for the eleven elements it
covers, in one closed form. Section 4.4.6 defines the balance as the oxygen
needed to take hydrogen to water, carbon to CO2 "and all other fuel components
to their highest degree of oxidation (e.g., aluminum to Al2O3)", and Eq. 4.43
gives it for Al, B, C, Ca, Cl, F, H, K, N, Na and O:

    OB = -32 (3/4 al + 3/4 b + 1 c + 1/2 ca - 1/4 cl - 1/4 f + 1/4 h + 1/4 k
              + 0 n + 1/4 na - 1/2 o) / M x 100%

read from the page image, since the text layer garbles it. Each coefficient
is this module's valence over four: Al3 and B3 (to Al2O3 and B2O3), Ca2 (CaO),
K1 and Na1 (K2O, Na2O), H1, C4, N0, O-2, and **Cl and F -1: each halogen spares
half an oxygen**, "assumed ... enough hydrogen in the formulation to bind
chlorine and fluorine to hydrochloric and hydrofluoric acids". It is the
statement of the chlorine and fluorine convention that [source:meyer2016] and
[source:conkling2019] make by example, and a third statement that boron goes
to B2O3 (with [source:conkling2019] and [source:zeuner2003]).

The tests run the closed form beside the calculator on every structure that
meets its hydrogen assumption. It prints TNT -73.98% and nitroglycerine +3.52%,
and says the balance is "calculated with carbon dioxide as the product", with
the CO basis "often" used in rocket propellant treatises.

**WHERE IT DISAGREES WITH THE CALCULATOR, ON PURPOSE.** "Highest degree of
oxidation" read literally burns every metal to its highest oxide: iron to
Fe2O3, copper to CuO, mercury to HgO, lead to PbO2. The calculator follows
the printed values instead: Meyer's ferrocene is FeO (-223.6%) and his
mercury fulminate leaves the metal. The other oxide's figure is printed beside
the answer, which is the "highest" reading in every case where the two
differ. Persson prints no bromine, iodine, sulfur, phosphorus, magnesium or
transition-metal term, and no balance for any compound containing them.

### he2016 — Iodine-Rich Imidazolium Iodate and Periodate Salts: En Route to Single-Based Biocidal Agents

<a id="he2016"></a>

> C. He, J. P. Hooper & J. M. Shreeve, 'Iodine-Rich Imidazolium Iodate and Periodate Salts: En Route to Single-Based Biocidal Agents', Inorg. Chem. 2016, 55, 12844-12850.

| | |
| --- | --- |
| Identifier | [10.1021/acs.inorgchem.6b02195](https://doi.org/10.1021/acs.inorgchem.6b02195) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `Shreeve_Iodine-Rich_2016.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

The statement and the numbers behind iodine being left as I2. Table 2's
footnote gives the formula, "Oxygen balance for CaHbOcNdIe: OB = 1600(c - b/2
- a)/MW", with no iodine term, and the table prints a balance for each of the
eleven salts.

**THAT FORMULA IS THE CO BASIS** (carbon takes ONE oxygen, where
[source:klapotke2017]'s CO2 form takes two). The tests therefore add a x
1600/MW to this module's CO2 figure before comparing, and seven of the
eleven reproduce to the paper's whole-number printing: 13 -12, 14 -17, 17
-12, 18 -8, 19 -13, 22 -9, 23 -4 (worst miss 0.4). The other four (15, 16,
20, 21) are the dimeric salts, one of them drawn with three waters, and were
not used.

Its CHEETAH decomposition products are 70 to 80 wt% I2 and about 0.1 wt% HI,
which is why iodine takes no hydrogen here although chlorine does. The paper
prints no balance for its two bromide salts, so it settles nothing for
bromine.

### shancita2020 — Synthesis of metal iodates from an energetic salt

<a id="shancita2020"></a>

> I. Shancita, K. K. Miller, P. D. Silverstein, J. Kalman & M. L. Pantoya, 'Synthesis of metal iodates from an energetic salt', RSC Adv. 2020, 10, 14403-14409.

| | |
| --- | --- |
| Identifier | [10.1039/d0ra02250k](https://doi.org/10.1039/d0ra02250k) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-24 |
| Local copy | `Shancita2020.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py` |

Supports iodine to I2 from the other side: metal iodates decompose to the
metal oxide and I2 (Cu(IO3)2 to CuO, Fe(IO3)3 to Fe2O3, BiO(IO3) to Bi2O3,
Al(IO3)3 to Al2O3). It states no oxygen balance, so `verification` is the
citation only.

**ITS EQUATIONS (R8) TO (R11) ARE NOT BALANCED AS PRINTED** (R8 has twelve
oxygens on the left and six on the right), so they name products and are
used for nothing else. They are decompositions of copper(II) and iron(III)
compounds that name CuO and Fe2O3, which is what the charge-matched rule for
iron and copper gives (see [source:meyer2016]): the oxide of the state the
metal is drawn in.

### klapotke2021 — Energetic Materials Encyclopedia

<a id="klapotke2021"></a>

> T. M. Klapoetke, 'Energetic Materials Encyclopedia', 2nd, completely revised and updated edition, 3 volumes, De Gruyter, Berlin/Boston, 2021.

| | |
| --- | --- |
| Identifier | Klapoetke, Energetic Materials Encyclopedia, 2nd ed., De Gruyter, 2021, volumes 1 (A-D), 2 (E-N) and 3 (O-Z) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `Energetic Materials Encyclopedia, Volume 2, E - N -- Thomas M_ Klapötke -- 2nd, completely revised and updated edition, 2021.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

All three volumes were scanned for every entry whose formula goes beyond
C/H/N/O. Few do (about two dozen), and **none is bromine, iodine, phosphorus,
copper or iron with a printed balance** (the copper azide entries print none;
DBX-1's table is an image). What it gives instead is a second convention for
chlorine.

**IT LEAVES CHLORINE AS Cl2 WHERE MEYER AND CONKLING USE HCl.** Guanidinium
perchlorate is -10.0% (HCl: -5.0), hydrazinium perchlorate +18.1% (HCl:
+24.1) and trinitrochlorobenzene -45.24% (HCl: -42.0; Meyer prints -45.3 for
the same compound). The calculator's HCl answer is shown, and the Cl2 figure
is reported beside it whenever a hydrogen took a chlorine. Where a metal took
it the two conventions agree: potassium and sodium perchlorate (+46.2,
+52.3) and potassium chlorate (+39.2) equal this module's numbers, as do the
hexanitrodiphenyl sulfide (-56) and sulfone (-46).

**ITS METAL CONVENTIONS VARY BY ENTRY**, so none of its metal values is used
as a test: barium nitrate +36.7 and calcium potassium styphnate -23.8 leave
the metals unoxidised, barium chlorate +26.3 oxidises barium to BaO, lead
styphnate -22.2 reproduces only with lead to PbO2 (Meyer and Akhavan: PbO,
-18.8), and mercury fulminate -16.86 burns mercury to HgO (Meyer: the metal,
-11.2).

### jain1987 — Energetics of Propellants, Fuels and Explosives; a Chemical Valence Approach

<a id="jain1987"></a>

> S. R. Jain, 'Energetics of Propellants, Fuels and Explosives; a Chemical Valence Approach', Propellants, Explosives, Pyrotechnics 1987, 12, 188-195.

| | |
| --- | --- |
| Identifier | [10.1002/prep.19870120603](https://doi.org/10.1002/prep.19870120603) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `jain1987.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py` |

The origin of the valence method [source:conkling2019] teaches as the "Pyro
Valence Method": a mixture balances when its oxidizing and reducing valences
sum to zero, hydrogen and carbon being reducing (+1, +4 here) and oxygen and
chlorine oxidizing, nitrogen neutral. Its worked examples agree with this
module's table (ammonium perchlorate +5 in the paper's sign, glucose -24,
methanol -6, nitric acid +5; 24 AP + 5 glucose -> 30 CO2 + 24 HCl + 12 N2 + 66
H2O).

**IT COVERS C, H, O, N AND Cl ONLY** ("involving C, H, O, N and Cl atoms"),
with one passing mention of aluminised AP. The paper was read in full for a
per-element table covering bromine, iodine, copper or iron, as the likeliest
place for one; there is none. Its signs are the opposite of Conkling's.

### shimizu1996 — Fireworks: The Art, Science and Technique

<a id="shimizu1996"></a>

> T. Shimizu, 'Fireworks: The Art, Science and Technique', 3rd edition, Pyrotechnica Publications, Austin, Texas, 1996 (first published 1981). ISBN 0-929388-05-4.

| | |
| --- | --- |
| Identifier | 0-929388-05-4 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-24 |
| Local copy | `vdoc.pub_fireworks-the-art-science-and-technique.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

An independent statement of two products the oxygen balance relies on, in
the smoke chapter (printed p80): "Phosphorus or metalic sodium burn in the air
generating dense white smoke ... 4 P + 5 O2 --> 2 P2O5 + ca.700 kcal, 4 Na + O2
--> 2 Na2O + ca. 200 kcal". It agrees with [source:conkling2019]'s Table 3.5
(phosphorus to P2O5) and with [source:meyer2016]'s sodium oxide.

The book states no oxygen balance and no per-element valence, and it was
searched for bromine, iodine, copper and iron products without result, so
`verification` is the citation only: nothing here is a balance computed from
it. The file is a text copy of the third edition's contents.

### conkling2019 — Chemistry of Pyrotechnics: Basic Principles and Theory

<a id="conkling2019"></a>

> J. A. Conkling & C. J. Mocella, 'Chemistry of Pyrotechnics: Basic Principles and Theory', 3rd edition, CRC Press (Taylor & Francis), Boca Raton, 2019. ISBN 978-1-138-07992-2.

| | |
| --- | --- |
| Identifier | [10.1201/9780429262135](https://doi.org/10.1201/9780429262135) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Local copy | `Chemistry of Pyrotechnics - Basic Principles and Theory 3 -- Conkling John A_; Mocella Christopher J_ -- 3rd Edition, 2019.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

The per-element statement the oxygen balance beyond C/H/N/O rests on where
[source:meyer2016] only prints values. Chapter 2's "Pyro Valence Method"
(after Jain 1987), Table 2.5 (p22): each element's valence is the oxidation
state of its assumed product -- Al +3 Al2O3, Ba +2 BaO, B +3 B2O3, Ca +2 CaO,
C +4 CO2, Cl -1 HCl or metal chlorides, Cr +3 Cr2O3, F -1 HF or metal
fluorides, H +1 H2O, Fe 0 in an oxidizer or +3 as a fuel, Mg +2 MgO, N 0,
O -2, K +1 K2O or KCl, Si +4 SiO2, S +4 SO2, Ti +4 TiO2, Zr +4 ZrO2 -- so a
molecule's net valence is its oxygen demand in half-oxygens and the balance
is -800 x valence / M. TNT +21 is -73.97%.

**IT AGREES WITH MEYER WHEREVER THE TWO OVERLAP**, and its net valences in
Tables 2.6 and 2.7 (KClO4 -8, KClO3 -6, KNO3 -5, AP -5, Ba(NO3)2 -10,
BaCrO4 -3, NH4NO3 -2, TNT +21, RDX +6, EGDN 0, NG -1, glucose +24, PVC +10,
Viton +8 per unit in Table 3.7) all come out of the calculator's table.
What it adds, each with the worked values the tests hold it to: boron;
fluorine (Viton); magnesium (NaNO3/Mg stoichiometric at 41.6% Mg; 35 g Mg
at +2.88 valence per 100 g); titanium (KClO4/Ti 80/20 at -2.95, and
60/35/5 with PMMA at +0.66). Silicon and zirconium are accepted on the
statement alone (Table 2.5, plus Eq. 3.24 for SiO2 and the metal-fuel
table's oxide column for ZrO2): no printed balance uses them.

**THREE MORE ELEMENTS COME FROM OUTSIDE TABLE 2.5.** Phosphorus burns to
P2O5 in Table 3.5 (red and white, 0.78 g of fuel per g of O); molybdenum to
MoO3 in the worked answer to Exercise 4, where BaCrO4/KClO4/Mo at
67.9/10.0/22.1 is stoichiometric with a Mo valence of +6 "obtained by
analysis of the formula of the reaction product"; tungsten to WO3 in Table
3.4 (3.83 g per g of O). Tables 3.4 and 3.5 print "grams of fuel consumed per
gram of O" for every element they list, and the calculator reproduces it for
Al, B, C, Mg, P, Si, S, Ti, W, Zn and Zr to the printed two places (phosphorus
by one unit in the last place: the book used 31.0, which gives 0.775).
Copper is printed as "Cu2O/CuO" with a figure for each (7.94 and 3.97 g of
copper per g of O), which are copper(I) and copper(II): see the charge-matched
rule below. Phosphorus, molybdenum and tungsten halides are refused: no source
says how many halogens they hold.

**WHERE IT DEPENDS ON ROLE, AND SO IS NOT USED:** iron is the metal in an
oxidizer and Fe2O3 as a fuel; red lead goes to the metal (valence -8, "-2 if
PbO is formed"); sodium azide's sodium is left as the metal. A drawn
compound does not say which role it plays, so lead and sodium follow Meyer and
Akhavan (PbO, Na2O), and iron follows its drawn charge instead (below). Teflon is printed at -4
with its carbon left as C; the calculator refuses it, having no hydrogen or
metal for its fluorine.

**ONE ARITHMETIC SLIP:** Eq. 3.24, 2Fe2O3 + 3Si -> 4Fe + 3SiO2, is printed
as "stoichiometric at 83% iron(III) oxide and 17% silicon"; the equation
gives 79.1% and 20.9%. The products are not in question.

The DOI resolves to the publisher's page for the e-book (ISBN
9781351626569); the file is the hardback's text, ISBN 978-1-138-07992-2.

### zeuner2003 — Guanidine-thermite igniter composition for use in gas generators

<a id="zeuner2003"></a>

> S. Zeuner, A. Hofmann, R. Schropp & K.-H. Roedig (TRW Airbag Systems GmbH), 'Guanidine-thermite igniter composition for use in gas generators', US patent 6,599,380 B2, granted 2003-07-29.

| | |
| --- | --- |
| Identifier | <https://patents.google.com/patent/US6599380B2/en> |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-24 |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

The one source that STATES boron's product in the definition itself: oxygen
balance is the oxygen "released upon complete reaction of the fuel to form
CO2, H2O, Al2O3, B2O3 or other metal oxides". Its Comparative Example 1, 26
parts boron to 74 potassium nitrate, is printed at -28.4%; boron to B2O3 and
potassium to K2O, weighted by mass, give -28.44. [source:conkling2019]'s
Table 2.5 says B2O3 too, and [source:klapotke2017]'s two borate esters
(-59.70%, +13.07%) are reproduced by it (-59.79, +13.07; leaving the boron
out gives -51.2).

### meyer2016 — Explosives

<a id="meyer2016"></a>

> R. Meyer, J. Koehler & A. Homburg, 'Explosives', 7th, completely revised and updated edition, Wiley-VCH, Weinheim, 2016. ISBN 978-3-527-33776-7.

| | |
| --- | --- |
| Identifier | [10.1002/9783527689583](https://doi.org/10.1002/9783527689583) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-23 |
| Local copy | `meyer2016_explosives_7th.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_oxygen_balance_extended.py` |

What the oxygen balance burns each element TO beyond C/H/N/O. The Oxygen
Balance entry (p247) defines it as the oxygen left after "complete conversion
of the explosive material to CO2, H2O, SO2, Al2O3, etc." and prints Table 21;
the Thermodynamic Calculation entry (p321) adds "Chlorine will be converted
into HCl; sulfur into SO2" and the alkaline-earth metals to their oxides.

**WHICH OXIDE EVERY OTHER METAL FORMS IS NOT WRITTEN; IT IS READ OFF THE
BOOK'S PRINTED BALANCES.** Every compound entry prints a formula and a
balance, and the 41 beyond C/H/N/O were run through one valence per element
before any code existed: 38 agree to the book's own printing (worst 0.08
percentage points). The edition is identified by the oBook ISBN
978-3-527-68958-3 printed in the file, which is this DOI.

Two products are not what a reader would guess and both are the book's:
mercury and silver are left as the METAL (mercury fulminate -11.2%, silver
azide 0%, silver acetylide -26.7%), and the cobalt of BNCP, a cobalt(III)
complex, goes to CoO (-8.8%). A chlorine counts the same whether hydrogen
(HCl) or a metal (its chloride) takes it, so the book needs no stated order.

THREE PLACES WHERE THE BOOK DISAGREES WITH ITSELF, recorded so nobody fits
the code to them:

- **Picryl chloride, -45.3%**, is the value with its chlorine left as Cl2.
  Its stated rule, HCl, gives -42.0, and five other chlorine compounds
  (ammonium chloride and perchlorate, chlorodinitrobenzene, guanidinium and
  hydrazinium perchlorate) follow the rule. [source:klapotke2021] prints the
  Cl2 figure for trinitrochlorobenzene (-45.24, the same compound) and for
  guanidinium (-10.0) and hydrazinium (+18.1) perchlorates, so the sources
  split on chlorine and the result shows both numbers.
- **Hydrates.** Barium chlorate monohydrate (+31.55%) and barium
  perchlorate trihydrate (+38.1%) are printed for the anhydrous salt; lead
  styphnate monohydrate (-18.8%) and lead acetylsalicylate monohydrate
  (-98.7%) include their water.

**ONE THAT ONLY LOOKED LIKE A DISAGREEMENT, AND IS THE IRON AND COPPER RULE.**
Ferrocene (-223.6%) is burned to FeO and iron acetylacetonate (printed
"+163.1%": the sign is a misprint, the magnitude is Fe2O3 to the digit, FeO
gives 160.8) to Fe2O3. They are iron(II) and iron(III). **No source states
the rule**, but every value any of them prints follows it, so iron and
copper burn to the oxide of the charge they are drawn with: Fe(II) to FeO,
Fe(III) to Fe2O3, Cu(I) to Cu2O, Cu(II) to CuO ([source:conkling2019]'s
Table 3.4 prints both copper oxides, 7.94 and 3.97 g of copper per g of O;
[source:shancita2020]'s iron(III) and copper(II) iodates give Fe2O3 and
CuO). A structure drawn with another charge, or none, is refused naming
the atom, and the other oxide's figure is reported beside the answer, as for
mercury. The rule is this project's, resting on those values; ferrocene and
the acetylacetonate are its only printed iron checks, and copper has the
two numeric columns and no printed balance.

Boron does not occur in the book's balances at all; its product comes from
[source:conkling2019] and [source:zeuner2003].
Table 21's element rows were computed with whole atomic masses (sulfur
-100.0 is 32/32; 32.06 gives -99.8).

**Its Kamlet-Jacobs entry extends nothing beyond C/H/N/O** and prints
K = 15.88, the textbook value that [source:kamlet1968] contradicts.

### westwell1995 — Empirical Correlations between Thermodynamic Properties and Intermolecular Forces

<a id="westwell1995"></a>

> M. S. Westwell, M. S. Searle, D. J. Wales & D. H. Williams, 'Empirical Correlations between Thermodynamic Properties and Intermolecular Forces', J. Am. Chem. Soc. 1995, 117, 5013-5015.

| | |
| --- | --- |
| Identifier | [10.1021/ja00123a001](https://doi.org/10.1021/ja00123a001) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `westwell1995.pdf` (not checked) |

**Why it is not shipped.** The primary source for the `dHsub = 188 Tm` sublimation rule -- and the
reason that rule is NOT used to bridge Joback's ideal-GAS enthalpy of
formation to the condensed-phase value Kamlet-Jacobs needs.

**ITS DOMAIN EXCLUDES EVERY CLASSIC ENERGETIC MATERIAL.** The paper states
the restriction three times, including in its abstract: the correlation
"only becomes apparent after removing those substances which possess
internal rotors", and "all long-chain organic molecules (with more than two
internal rotations) have been excluded from the data set together with the
12 compounds which were found to deviate from Trouton's rule". It holds for
compounds that "obey Trouton's rule, have few or zero internal rotors, and
do not possess the high symmetry which allows an overall rotation in the
crystal". r = 0.95 over 160 points, and the paper calls its own scatter
enough that the relation is "only a crude guide".

Measured against that criterion, 0 of 8:

    TNT   3 rotatable > 2      RDX   3 > 2      HMX  4 > 2
    PETN 12 rotatable > 2      NG    8 > 2      HNS  4 > 2
    picric acid     3 > 2, and an H-bond donor
    nitroguanidine  3 H-bond donors

The nitro groups ARE the rotors. So this is not a rule to apply with a
caveat; it is one whose published domain excludes the compound class the
calculation is for.

**AND THE FIRST DOI WRITTEN HERE WAS INVENTED AND WRONG.** The PDF prints
none -- a 1995 article whose identifier was assigned retroactively -- and
`10.1021/ja00122a049` was written from the shape of an ACS identifier
rather than from a record. The real one is `10.1021/ja00123a001`, confirmed
at pubs.acs.org against the title, volume 117, issue 18 and pages
5013-5015. Caught because the schema refuses `unverified` beside a
`verified_date`, which forced the question rather than letting a
plausible-looking string through.

Registered although nothing ships from it, which is the exception rather
than the rule here -- a source that establishes a REFUSAL is doing work,
and the next person to propose estimating a sublimation enthalpy in this
project needs the measurement rather than a second run at it.

Its domain test is computable: more than two internal rotations, an H-bond
donor, or crystal-rotation symmetry puts a substance outside.

### kamlet1968 — Chemistry of Detonations. I. A Simple Method for Calculating Detonation Properties of C-H-N-O Explosives

<a id="kamlet1968"></a>

> M. J. Kamlet & S. J. Jacobs, 'Chemistry of Detonations. I. A Simple Method for Calculating Detonation Properties of C-H-N-O Explosives', J. Chem. Phys. 1968, 48, 23-35.

| | |
| --- | --- |
| Identifier | [10.1063/1.1667908](https://doi.org/10.1063/1.1667908) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-25 |
| Local copy | `kamlet1968.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_energetics.py` |

Eqs. (8) and (9) for detonation pressure and velocity, Eq. (12)'s H2O-CO2
arbitrary decomposition with the closed forms (13) and (14) for N and M,
Eq. (15b) for the heat of detonation, and Eq. (16)'s RUBY-matching
correction.

**K = 15.58, AND THE TEXTBOOK THAT SUPPLIES THIS PROJECT'S OXYGEN BALANCE
SAYS 15.88.** This paper states 15.58 FOUR times -- the abstract, Eq. (8),
the slope of its Fig. 1, and the Table III page -- and '15.88' occurs nowhere
in it. [source:klapotke2017] prints 15.88 at p253 and in its Appendix, citing
this paper as its ref [17]. The difference is 1.9% on every pressure and BOTH
VALUES LOOK ENTIRELY PLAUSIBLE (HMX comes out 392.1 against the paper's own
384.7), so no check on an output can separate them. Mutated by name.

**EQUATION (14) IS MISPRINTED IN THIS PAPER, AND ITS OWN TABLES PROVE IT.**
It appears as `M = (56c - 88d - 8b)/(2c + 2d + b)`, read at 3x magnification
where the typeface makes a minus plainly distinct from the bold plus of
Eq. (13) directly above it, with the text layer agreeing. That form is
impossible -- it gives RDX a detonation gas of -8.0 g/mol. The form derived
from Eq. (12) is `(56c + 88d - 8b)/(2c + 2d + b)`, and it reproduces the M
values Table VI prints:

    TATB 27.20   R-salt 23.00   TNB 32.00   TNA 30.00
    printed form: -8.00, 1.00, -18.29, -14.00

Four for four, so this is a typesetting error in the source. Recorded rather
than silently corrected, and asserted from BOTH directions in the tests.

**citation_and_claim, FROM TWO ORACLES AT OPPOSITE ENDS.** Table III prints
N, M, Q, rho0 AND the P and D that Eqs. (8) and (9) give from them, so it
gates the arithmetic with no thermochemistry involved -- 8 rows, worst
deviation 0.08 kbar and 0.012 mm/us. Table VI gates the path from a
structure: TATB at seven loading densities, within 0.1%, with N, M, Q and G
each matching independently so a compensating pair of errors could not pass.

**Eq. (15b)'s constants are standard heats of formation already folded in**
-- 28.9 per hydrogen is half of 57.8 for water(g), 47.0 is half of 94.1 for
CO2, carbon nil, nitrogen zero. So no enthalpy of formation is typed into
this project from memory. The factor of 1000 is the kcal/g-to-cal/g
conversion, checked by inverting the paper's own printed Q: TATB's 1075
implies -37.05 kcal/mol against a literature -36.9.

**Eq. (16)'s -6% correction is an OPT-IN and never a default.** The paper
offers it "for purposes of achieving closer correspondence with RUBY" and
says outright it is "not necessarily applicable for the prediction of actual
detonation parameters".

TWO INPUTS ARE REQUIRED AND NEITHER IS ESTIMATED: the initial loading density
of the charge, which is not a crystal density and which P depends on as its
square, and the condensed-phase enthalpy of formation -- see
[source:westwell1995] for why the published bridge from an ideal-gas value
cannot be used for this compound class.

### kamlet1968_ii — Chemistry of Detonations. II. Buffered Equilibria

<a id="kamlet1968_ii"></a>

> M. J. Kamlet & J. E. Ablard, 'Chemistry of Detonations. II. Buffered Equilibria', J. Chem. Phys. 1968, 48, 36-42.

| | |
| --- | --- |
| Identifier | [10.1063/1.1667930](https://doi.org/10.1063/1.1667930) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `kamlet1968_2.pdf` (not checked) |

**Why it is reference only.** NOTHING SHIPS FROM THIS ONE, and it is registered anyway because a
four-part series with parts I, III and IV recorded and II silently absent
reads as an oversight rather than as a decision. This entry IS the
decision.

Registered at `citation` and no further: the citation was read off the
paper's own AIP cover sheet -- title, both authors, J. Chem. Phys. 48, 36
(1968), and the DOI -- and NOTHING ELSE ABOUT IT HAS BEEN CHECKED. Its
argument is not summarised here, because summarising a paper from its
title is the [source:avdeef2020] error, and this project has made it
twice.

The H2O-CO2 arbitrary and its low-density caution both come from
[source:kamlet1968]'s own text and footnote 19, not from here, so no
limitation in `chem/energetics.py` rests on this paper.

### kamlet1968_iii — Chemistry of Detonations. III. Evaluation of the Simplified Calculational Method for Chapman-Jouguet Detonation Pressures on the Basis of Available Experimental Information

<a id="kamlet1968_iii"></a>

> M. J. Kamlet & C. Dickinson, 'Chemistry of Detonations. III. Evaluation of the Simplified Calculational Method for Chapman-Jouguet Detonation Pressures on the Basis of Available Experimental Information', J. Chem. Phys. 1968, 48, 43-50.

| | |
| --- | --- |
| Identifier | [10.1063/1.1667939](https://doi.org/10.1063/1.1667939) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `kamlet1968part3.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_formulations.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

**THIS IS WHY A FORMULATION IS NOT AN EXTENSION THIS PROJECT INVENTED.**
Applying Kamlet-Jacobs to a MIXTURE looks like a liberty taken with a
single-substance method, and it is not: the authors' own evaluation does
it. Read directly from p45, the 80 data sets of its Table I "represent
measurements at loading densities from 0.95 to 1.90 g/cc on 13 explosive
compounds and 14 binary mixtures of three general types", and the same
paragraph says the values used in those calculations "were estimated from
the H2O-CO2 arbitrary according to Eqs. (13)-(15) of Ref. 1" -- i.e. the
mixtures go through the identical arbitrary that `arbitrary_gas`
implements. RDX/TNT mixtures are named on the same page.

So the composite-formula path has a source for its APPLICABILITY. What it
does not have from here is a checked NUMBER, which is why this is
`citation` and not `citation_and_claim`.

**WHAT IS DELIBERATELY NOT CLAIMED.** Table I's own measured pressures
have NOT been transcribed, and the three published formulations that
`tests/test_formulations.py` uses as its oracle are NOT taken from this
paper -- they carry their own provenance problem, recorded in that file.
Reading a printed table off this scan needs the render-at-magnification
treatment CLAUDE.md requires, since its text layer is visibly OCR-damaged
("4S" for 45, "1. 632k" for 1.632k). Anyone wanting to gate a number on
this paper starts there.

### kamlet1968_iv — Chemistry of Detonations. IV. Evaluation of a Simple Predictional Method for Detonation Velocities of C-H-N-O Explosives

<a id="kamlet1968_iv"></a>

> M. J. Kamlet & H. Hurwitz, 'Chemistry of Detonations. IV. Evaluation of a Simple Predictional Method for Detonation Velocities of C-H-N-O Explosives', J. Chem. Phys. 1968, 48, 3685-3692.

| | |
| --- | --- |
| Identifier | [10.1063/1.1669671](https://doi.org/10.1063/1.1669671) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-27 |
| Local copy | `kamlet1968_IV.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py`, `tests/test_formulations.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

The VELOCITY half of the series' evaluation, and this feature reports a
velocity -- `detonation_of_formulation` returns `velocity_mm_per_us` and
`build_formulation_report` puts it on the face of the report -- so the
paper that evaluates Eq. (9) against experiment belongs beside
[source:kamlet1968_iii], which does the same for the pressure.

Note the KEY says `iv` while the local file says `_IV`: registry keys are
constrained to `^[a-z][a-z0-9_]*$` so that `Kamlet1968_IV` and
`kamlet1968_iv` cannot become two identifiers for one paper. The filename
is a locator and the key is the identity, which is the split
`f05be33` already made for the PDF library.

Citation read off the paper's own AIP cover sheet: both authors,
J. Chem. Phys. 48, 3685 (1968), and the DOI. That cover sheet also prints
Part I's own DOI as 10.1063/1.1667908, which is an independent
confirmation of the [source:kamlet1968] row above -- a second route to a
field this project has recorded getting wrong when only one route existed.

`citation` rather than `citation_and_claim`: no number this project
computes has been gated against this paper's tables.

### ertl2008 — Natural Product-likeness Score and Its Application for Prioritization of Compound Libraries

<a id="ertl2008"></a>

> P. Ertl, S. Roggo & A. Schuffenhauer, 'Natural Product-likeness Score and Its Application for Prioritization of Compound Libraries', J. Chem. Inf. Model. 2008, 48, 68-74.

| | |
| --- | --- |
| Identifier | [10.1021/ci700286x](https://doi.org/10.1021/ci700286x) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `ertl2007.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

The METHOD behind the `np_likeness` descriptor: a naive-Bayes sum of fragment
contributions over Morgan environments, normalised by atom count.

**THE LOCAL FILENAME SAYS 2007 AND THE CITATION SAYS 2008, AND BOTH ARE
RIGHT.** The paper is *Received August 3, 2007* and published in JCIM volume
48 in 2008; the file is named for submission. Recorded rather than renamed,
because an entry whose `local` does not match its `citation` reads as the
wrong-document error this project has made twice -- [source:avdeef2020]
carried another paper's title, and `gutmann_frontiers2022` claimed a PDF that
was an unrelated paper sharing only a year in its filename.

**THIS PAPER'S NUMBERS ARE NOT THE SHIPPED NUMBERS.** RDKit bundles a 2015
re-fit on a public corpus -- see [source:npscorer2015], which is the entry
describing what actually runs. The paper defines the method; the model decides
what the number means, and for a Bayesian score those are different claims. Do
not gate the shipped value on anything printed here.

### bertz1981 — The First General Index of Molecular Complexity

<a id="bertz1981"></a>

> S. H. Bertz, 'The First General Index of Molecular Complexity', J. Am. Chem. Soc. 1981, 103, 3599-3601.

| | |
| --- | --- |
| Identifier | [10.1021/ja00402a071](https://doi.org/10.1021/ja00402a071) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `bertz1981.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

The METHOD behind the `bertz_ct` descriptor: a sum of two information-content
terms, one for the complexity of the bonding and one for the distribution of
heteroatoms.

**THE PDF OPENS ON A DIFFERENT ARTICLE** -- page 1 is the tail of a
polyoxometalate paper sharing the sheet, which is the trap already recorded
for `Drago & Wayland EC 1965.pdf`. Confirmed by full-text search: "The First
General Index of Molecular Complexity, Steven H. Bertz, Bell Laboratories" IS
inside. A first page is not a paper.

**RDKit'S IMPLEMENTATION DELIBERATELY DEPARTS FROM THIS PAPER FOR ANY AROMATIC
MOLECULE** -- see [source:rdkit_bertz]. So a printed value here is a valid
oracle only for a NON-AROMATIC structure, and an aromatic one would be testing
the wrong thing. That scoping is the whole reason the implementation has an
entry of its own.

### lovering2009 — Escape from Flatland: Increasing Saturation as an Approach to Improving Clinical Success

<a id="lovering2009"></a>

> F. Lovering, J. Bikker & C. Humblet, 'Escape from Flatland: Increasing Saturation as an Approach to Improving Clinical Success', J. Med. Chem. 2009, 52, 6752-6756.

| | |
| --- | --- |
| Identifier | [10.1021/jm901241e](https://doi.org/10.1021/jm901241e) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Local copy | `lovering2009.pdf` (not checked) |
| Used by | `src/openchem/chem/descriptor_providers.py` |

The source for the `fsp3` descriptor -- sp3-hybridised carbons over all
carbons, the paper's measure of three-dimensionality, correlated there with
clinical success and with solubility.

**THE DOI IS READ OFF THE PDF'S OWN FIRST PAGE** (`DOI: 10.1021/jm901241e`),
which is a stronger check than any index and is why this entry needed no
publisher lookup.

Fsp3 is arithmetic over hybridisation with no fitted parameter, so there is no
table to transcribe and nothing to get wrong in one -- which is why this stays
`citation`: the paper supplies the CONCEPT and its interpretation, not a
number this project reproduces. **A carbon-free molecule is 0.0 rather than
undefined**, RDKit's own convention for the zero denominator, recorded because
it returns rather than raising.

### stefanis2008 — Prediction of Hansen Solubility Parameters with a New Group-Contribution Method

<a id="stefanis2008"></a>

> E. Stefanis & C. Panayiotou, 'Prediction of Hansen Solubility Parameters with a New Group-Contribution Method', Int. J. Thermophys. 2008, 29, 568-585.

| | |
| --- | --- |
| Identifier | [10.1007/s10765-008-0415-z](https://doi.org/10.1007/s10765-008-0415-z) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-26 |
| Local copy | `stefanis2008.pdf` (not checked) |
| Used by | `src/openchem/chem/hansen.py`, `src/openchem/chem/data/hansen_groups.json`, `tools/build_hansen_tables.py`, `tests/test_hansen_table.py`, `tests/test_hansen_fragmenter.py` |

Tables 3-6, and Eqs. 4 and 23-26. The shipped table is
`chem/data/hansen_groups.json`, generated by `tools/build_hansen_tables.py`.

**citation_and_claim, FROM THE PAPER'S OWN TWO WORKED EXAMPLES.** It works
1-hexanal end to end at W=0 (Tables 7-9) and alizarin at W=1 (Tables 11-16),
printing the group assignments, the per-group contributions AND the totals --
so the transcription is gated on numbers the paper printed rather than on a
spot comparison. All six first-order totals and the one printed second-order
total reproduce; see `tests/test_hansen_table.py`.

    delta_d  = sum(Ni*Ci) + W*sum(Mj*Dj) + 17.3231     Eq. 24
    delta_p  = sum(Ni*Ci) + W*sum(Mj*Dj) +  7.3548     Eq. 25
    delta_hb = sum(Ni*Ci) + W*sum(Mj*Dj) +  7.9793     Eq. 26
    delta_t  = sqrt(delta_d^2 + delta_p^2 + delta_hb^2)  Eq. 4, in (MPa)^0.5

**W IS A SWITCH, NOT A TIER.** Eq. 23 defines it as 0 for a compound with NO
second-order groups and 1 for one with any, so a first-order-only answer is
the method rather than a degraded fallback, and there is no "unresolved
correction" refusal to design. Second-order groups DELIBERATELY OVERLAP the
first-order ones -- principle (ii), p573, requires a second-order group to
"have adjacent first-order groups as building blocks" -- so the two passes
cannot share the claim-and-skip rule a single-pass fragmenter uses.

**BORN-DIGITAL IS NOT THE SAME AS CLEAN.** The text layer extracts real
characters, unlike the scanned sources here, and still carries six hazards --
all of them about NAMING or CELL SHAPE rather than about digits, and every one
found by running the worked examples rather than by reading the output:

    a DIGIT ZERO for a letter O in one group name, `>C=0`
    one group spelled `Ccyclic=O` in Table 4 and `C(cyclic)=O` in the example
    THREE different Unicode dashes for the same bond stroke, so `-CH3` in
      Table 3 (U+2212) is not equal to `-CH3` in Table 5 (U+2013) while
      LOOKING identical in every rendering
    case varying between tables for one group
    four to six decimal places, plus bare integers
    superscript scientific notation flattened to `10-8` and `2 10-8`

The last two are the dangerous pair: rows are recognised by shape, so one
unparsed cell slides the walk and empties a table rather than shortening it.
Measured: Table 6 extracted 0 rows of 11, then 10 of 11.

**THE TWO TABLES ARE NOT SUBSETS OF EACH OTHER**, verified against the raw
page rather than inferred from a failed lookup. Table 5 lists four first-order
groups Table 3 does not -- ACCH<, CHNH, CCl2F and a bare CHO -- so a
low-delta contribution can exist for a group with no main-table one. And that
bare CHO is AMBIGUOUS against Table 3's `CHO (aldehydes)` and `CHO (ethers)`,
which carry different contributions, so a consumer must refuse the low-delta
branch there rather than pick.

TWO LIMITS THE PAPER STATES ABOUT ITSELF: the model is applicable to organic
compounds with THREE OR MORE CARBON ATOMS excluding the characteristic group's
own atom (p574), and Eqs. 25 and 26 are valid only above 3 (MPa)^0.5 -- which
is what Tables 5 and 6 exist to cover.

TWO TYPOGRAPHICAL ERRORS IN THE PAPER, recorded rather than corrected
silently. Section 2.4.1 heads the worked example "1-Hexanal (CH3CH2CHO)",
which is propanal; the group assignment in Tables 7-9 is 1 CH3 + 4 CH2 + 1
CHO = C6H12O, so the tables are right and the inline formula is wrong. And
Table 3's `>C=0` is a ketone carbonyl, not a group containing a zero.

**NO LOCAL ORACLE EXISTS FOR THIS ENDPOINT.** Lange's Handbook covers
critical properties, thermodynamics, viscosity and dipole moments and
tabulates no solubility parameters, so unlike Joback the validation set comes
from the paper itself. Table 10 additionally gives experimental values with
the Hoy method as a baseline, which is worth using when the calculator lands:
a number without a baseline says nothing.

### krygowski1993 — Crystallographic Studies of Inter- and Intramolecular Interactions Reflected in Aromatic Character of pi-Electron Systems

<a id="krygowski1993"></a>

> T. M. Krygowski, 'Crystallographic Studies of Inter- and Intramolecular Interactions Reflected in Aromatic Character of pi-Electron Systems', J. Chem. Inf. Comput. Sci. 1993, 33, 70-78.

| | |
| --- | --- |
| Identifier | [10.1021/ci00011a011](https://doi.org/10.1021/ci00011a011) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-26 |
| Local copy | `krygowski1993.pdf` (not checked) |
| Used by | `src/openchem/chem/aromaticity.py`, `src/openchem/chem/data/homa_parameters.json`, `tests/test_homa.py` |

Table I (p71) and Eqs. 3, 6, 7 and 8. The shipped parameters are
`chem/data/homa_parameters.json`.

**READ FROM A 320 dpi RENDER, NOT THE TEXT LAYER.** This is a scan whose OCR
substitutes PLAUSIBLE characters: the title's pi renders as '%', 'J. Chem.
Inf:' for 'Inf.', and Eq. 7 comes out as "(Y = ~([R(s) -R,,I2 + [R(d)
-RoptI2)-'" -- readable as a shape and useless as a transcription.

**citation_and_claim, FROM A THREE-POINT ORACLE IN ONE SENTENCE.** p73 reads
"values for benzene itself 0.969 for electron diffraction geometry, 0.979 for
MW geometry, and 0.996 for X-ray geometry". Each back-solves to a real
benzene C-C length -- 1.399, 1.397 and 1.392 A -- and a regular hexagon at
each reproduces the printed value to better than 6e-4. The same parameters
and the same formula have to hit all three, so a wrong R_opt, a wrong alpha
and a wrong formula each miss differently.

**THE TABLE IS INTERNALLY INCONSISTENT IN TWO PLACES**, checked against the
paper's own Eqs. 6 and 7 rather than assumed:

    CO      Eq. 6 gives R_opt = 1.2670; the table prints 1.265. The printed
            alpha of 157.38 agrees with the PRINTED 1.265, so the two printed
            columns agree with each other and the derivation agrees with
            neither. Reaching 1.265 needs R_s = 1.361 against a printed 1.367.
    CCb     Eq. 7 on the printed R_opt gives 99.51 against a printed 98.89 --
            THE ONLY ROW WHOSE ALPHA DOES NOT RECONCILE, and the row the
            paper's own footnote i tells you not to use.

The printed values ship, because they are what the literature uses and are
mutually consistent everywhere except the deprecated row. Both exceptions
are named in the guards rather than tolerated by a loosened bound.

**FOOTNOTE i IS WHY CCb IS UNREACHABLE**: "This parametrization had been used
in older papers, and it is recommended now to use parameters CCa." It stays
in the JSON for provenance and is excluded from the element-pair lookup,
because two rows claiming CC would make the answer depend on dict ordering.

HOMA NEEDS REAL BOND LENGTHS and this project already records what a 2D
depiction's are worth: aspirin's 2D C=O reads 1.5 "units" against a real
1.264 A. A molecule without a 3D conformer is refused.

### kruszewski1972 — Definition of aromaticity basing on the harmonic oscillator model

<a id="kruszewski1972"></a>

> J. Kruszewski & T. M. Krygowski, 'Definition of aromaticity basing on the harmonic oscillator model', Tetrahedron Lett. 1972, 13, 3839-3842.

| | |
| --- | --- |
| Identifier | [10.1016/S0040-4039(01)94175-9](https://doi.org/10.1016/S0040-4039(01)94175-9) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-26 |
| Local copy | `kruszewski1972.pdf` (not checked) |
| Used by | `src/openchem/chem/aromaticity.py` |

The ORIGINAL definition of the harmonic-oscillator model that
[source:krygowski1993] reparameterises. Cited for the method's origin; every
number this project ships comes from the 1993 paper's Table I.

**ITS TEXT LAYER IS THE WORST IN THIS PROJECT'S ARCHIVE**, which is why no
value is taken from it: the title extracts as "DEFIBITION OF AROMATICITY
BASING OX THE HARMOHIC OSCILLATQR MODDL" and the running header as
"Tetrahedron Letter6 Ro. 36, pp 3839 - 3642, lY72", with the page range
corrupted from 3842.

**THE IDENTIFIER IS RETROACTIVE**, as for the other pre-DOI papers here, so
it does not appear in the PDF. Recorded from an index rather than confirmed
at the publisher, which is a weaker provenance than the three DOIs read off
their own first pages elsewhere in this registry -- and is why this entry is
`citation` rather than `citation_and_claim`.

### bird1985 — A new aromaticity index and its application to five-membered ring heterocycles

<a id="bird1985"></a>

> C. W. Bird, 'A new aromaticity index and its application to five-membered ring heterocycles', Tetrahedron 1985, 41, 1409-1414.

| | |
| --- | --- |
| Identifier | [10.1016/S0040-4020(01)96543-3](https://doi.org/10.1016/S0040-4020(01)96543-3) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-26 |
| Local copy | `bird1985.pdf` (not checked) |
| Used by | `src/openchem/chem/aromaticity.py`, `src/openchem/chem/data/bird_parameters.json`, `tests/test_bird.py` |

THE METHOD DEFINITION for the `bird_aromaticity` calculator: Gordy's
`N = a/R^2 - b` with the constants of Table 1 (p1410), the coefficient of
variation of the ring's bond orders, and `I = 100(1 - V/V_K)` with V_K = 35
for a five-membered ring, 33.3 for a six-membered one and 35 for a fused
five-and-six system.

**verification = citation, DELIBERATELY NOT `citation_and_claim`, AND THE
REASON IS STRUCTURAL.** This paper prints indices -- Table 2 and Figure 1 --
and NO BOND LENGTHS. Pages 4-6 contain none and page 6 is the reference list,
so every printed value came from an experimental geometry in a cited
reference and NONE of them is reproducible from this paper alone. The
geometry-backed validation comes from [source:katritzky1990] instead.

**TABLE 1 WAS READ FROM A 340 dpi RENDER, for two independent reasons.** The
text layer corrupts a digit -- `o-s 17.05 5.5a+`, where the `a` is the digit
8 -- and its two-column layout interleaves the rows so the bond-to-(a,b)
pairing is destroyed:

    Bond c-c C-N c-o c-s C-Se C-Te C-P a b Bond a b - - 6.80 1.71* N-N ...

Either alone would have required the render.

**THE SUBSCRIPT IS THIS PAPER'S REQUIREMENT, NOT A PRESENTATION CHOICE.**
p1411: index values "are not necessarily comparable for differing ring
systems", so "it seems desirable to attach a guiding subscript as I5, I6 or
I5,6, to discourage inappropriate comparisons." The fact LABEL carries it,
because HOMA sits in the same panel section and DOES share one scale across
ring sizes -- an unlabelled Bird number beside it would invite exactly the
comparison this paper warns against.

I5,6 is NOT computed. It is an index of a fused two-ring SYSTEM, and this
implementation walks rings individually; reporting a per-ring number under
that label would be a different quantity wearing the name.

The paper's own stated sensitivity is +-2 to 3 index units from substituent
effects, and nothing here is pinned tighter than that.

TWO FURTHER PAPERS IN THIS LINEAGE ARE HELD LOCALLY AND ARE NOT REGISTERED,
because the registry records what this project RESTS ON and an unused source
inflates it: Bird's own 1986 six-membered-ring follow-up, and Kotelevskii &
Prezhdo's 2001 refinement, which RECALIBRATES the Gordy relationship and is
therefore a different method rather than a check on this one. Their DOIs are
deliberately not written down anywhere in the tree, so the DOI backstop does
not demand entries for them. Named here so a later reader knows they exist
and why they were left out.

### katritzky1990 — Aromaticity as a Quantitative Concept. Part V: A Comparison of Semi-empirical Methods for the Calculation of Molecular Geometries of Heteroaromatic Compounds

<a id="katritzky1990"></a>

> A. R. Katritzky, M. Szafran, N. Malhotra, S. U. Chaudry & E. Anders, 'Aromaticity as a Quantitative Concept. Part V: A Comparison of Semi-empirical Methods for the Calculation of Molecular Geometries of Heteroaromatic Compounds', Tetrahedron Computer Methodology 1990, 3, 247-269.

| | |
| --- | --- |
| Identifier | [10.1016/0898-5529(90)90102-E](https://doi.org/10.1016/0898-5529(90)90102-E) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-26 |
| Local copy | `katritzky1990.pdf` (not checked) |
| Used by | `src/openchem/chem/data/bird_oracle.json`, `tests/test_bird.py` |

**THE GEOMETRY-BACKED ORACLE FOR BIRD'S INDEX**, which [source:bird1985]
cannot supply. This paper tabulates experimental bond lengths (Tables 1 and
2) AND the Bird indices computed from them (Table 6, `Exp.` column) for the
SAME compounds, and states its purpose in those terms: "The Bird I6 and I5
aromaticity indices calculated from semiempirical and ab initio geometries
are compared with those calculated from experimental bond lengths."

**THE CLAIM IS SCOPED, AND THE SCOPE IS THE POINT.** What is verified is:
this project reproduces KATRITZKY'S experimentally-derived Bird indices from
KATRITZKY'S OWN tabulated experimental geometries. It is NOT a reproduction
of Bird 1985's printed indices, which remains impossible.

Five compounds, both ring sizes, five bond types, all to better than 0.2
against a one-decimal printed value:

    pyridine    I6  85.73  against  85.7   (Table 1 row 1, ref 10m)
    thiophene   I5  65.48  against  65.5   (Table 2 row 1, ref 41b,m)
    pyrrole     I5  69.26  against  69.3   (Table 2 row 5, ref 41b,m)
    furan       I5  43.44  against  43.4   (Table 2 row 6, ref 41b,m)
    pyrazole    I5  74.60  against  74.6   (Table 2 row 7, ref 41a,m)

**THE PAIRING IS CONFIRMED BY THE REFERENCE TAG, not by row order.**
Thiophene's geometry row is tagged `41b,m` and its Table 6 value is printed
`65.5(41b)m` -- same reference, same method letter. Row order alone would
have been an assumption.

**AND THE TWO PAPERS DISAGREE WHERE THEY CHOSE DIFFERENT GEOMETRIES.** Bird's
Table 2 gives pyrrole 59; this paper's Exp. column gives 69.3, for the same
compound. Furan (43 against 43.4) and thiophene (66 against 65.5) happen to
agree closely and pyrrole does not, which is exactly why the claim above is
scoped to this paper rather than to Bird's.

**TABLE 6 HAS FIVE COLUMNS AND ONLY ONE IS EXPERIMENTAL.** `Exp.`, MNDO, AM1,
MINDO/3 and 3-21G sit side by side, and the optimised ones are plausible
numbers computed from geometries this project does not have. A fixture keyed
on AM1 would look like a passing test, so the shipped oracle records every
column and `test_the_oracle_reads_the_EXPERIMENTAL_column_and_not_another`
asserts they are far enough apart to tell.

The index column was read from a 330 dpi RENDER because its text layer lists
every compound NAME first and then a wall of numbers, destroying the
name-to-value pairing. The geometries in Tables 1-2 extract cleanly, each row
being one line -- except isoxazole, whose row comes out `1.399 i.309 i.425
i.356 i.344` with the digit 1 read as a letter i three times, and which is
excluded for that reason.

FIVE COMPOUNDS IS DELIBERATELY SMALL. The full corpus is 42 six-membered and
dozens of five-membered rings; transcribing it is a validation-expansion
task, not a prerequisite. This paper also states the problem that made it
necessary: "Only for a limited number of compounds has a precisely defined
experimental geometry been measured."

### geidl2015 — High-quality and universal empirical atomic charges for chemoinformatics applications

<a id="geidl2015"></a>

> S. Geidl, T. Bouchal, T. Raček, R. Svobodová Vařeková, V. Hejret, A. Křenek, R. Abagyan & J. Koča, 'High-quality and universal empirical atomic charges for chemoinformatics applications', J. Cheminform. 2015, 7, 59.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-015-0107-1](https://doi.org/10.1186/s13321-015-0107-1) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-17 |
| Local copy | `geidl2015.pdf` (not checked) |

**Why it is reference only.** A DRUG-LIKE (G2) EEM CANDIDATE, ASSESSED FOR WHAT WOULD UNBLOCK IT AND NOT
IMPLEMENTED. Open access (CC BY). Read 2026-09-17 with its additional files 1,
2, 3 and 6; identity from the PDF's own DOI line and Crossref.
- Six EEM parameter sets (B3LYP and HF / 6-311G / MPA, NPA, AIM), 17 atom
  types by highest bond order, every B positive (minimum 0.1508). All six are
  value-for-value equal to ChargeFW2's EEM_10_Cheminf parameter files at commit
  19e73b248cc3983853892d3b42ca0e967a09954a.
- The training set is 4475 NSC numbers with summary formulas; its 3D
  structures came from CORINA 3.60 and are not deposited. The charge details
  hold per-atom QM and EEM charges for 691 molecules, also without coordinates.
  So a source reproduction cannot use the paper's exact structures.
The record is `benchmarks/charges/models/unblock_inventory.csv` and TRIAGE §5.
The PDF is in Sci Downloads; additional files 1, 2, 3 and 6 are in
`geidl2015_si/`.

### schindler2021 — Optimized SQE atomic charges for peptides accessible via a web application

<a id="schindler2021"></a>

> O. Schindler, T. Raček, A. Maršavelski, J. Koča, K. Berka & R. Svobodová, 'Optimized SQE atomic charges for peptides accessible via a web application', J. Cheminform. 2021, 13, 45.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-021-00528-w](https://doi.org/10.1186/s13321-021-00528-w) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-17 |
| Local copy | `schindler2021.pdf` (not checked) |

**Why it is reference only.** A DRUG-LIKE (G2) SQE CANDIDATE, AND THE MOST REPRODUCIBLE ROUTE FOUND. Open
access (CC BY). Read 2026-09-17 with additional files 2, 3, 4 and 7; identity
from the PDF's own DOI line and Crossref.
- Deposited: 3D SDF for CCD_gen (4443 molecules), DTP_small (1956) and
  PUB_pept (60); QM charge files; the train/test split; every parameter set.
- ChargeFW2's SQE_10_Schindler2021_CCD_gen parameter file (commit
  19e73b248cc3983853892d3b42ca0e967a09954a) equals the published CCD_gen set to
  4 decimals, 15 atom rows and 66 bond rows.
- Measured, not concluded: 9 X–H bond hardnesses sit near −33 against a
  hydrogen hardness of 36.3, so the solve's conditioning is the first thing any
  study must measure. The 7 negative widths enter the kernel squared.
See also `schindler2021_correction`, TRIAGE §5 and the unblock inventory.
Additional files 2, 3, 4 and 7 are in Sci Downloads under `schindler2021_si/`.

### schindler2021_correction — Correction to: Optimized SQE atomic charges for peptides accessible via a web application

<a id="schindler2021_correction"></a>

> O. Schindler, T. Raček, A. Maršavelski, J. Koča, K. Berka & R. Svobodová, 'Correction to: Optimized SQE atomic charges for peptides accessible via a web application', J. Cheminform. 2021, 13, 52.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-021-00531-1](https://doi.org/10.1186/s13321-021-00531-1) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-17 |
| Local copy | `schindler2021_correction.pdf` (not checked) |

**Why it is reference only.** Read in full 2026-09-17. It corrects the misaligned heading of Table 2, which is
a table of fit metrics (R², RMSD, RMSDat, parameterisation time), NOT a
parameter table. So it does not bear on the published parameter values,
including CCD_gen's chlorine row, which the parameter file prints as it is.

### bultinck2002b — The Electronegativity Equalization Method II: Applicability of Different Atomic Charge Schemes

<a id="bultinck2002b"></a>

> P. Bultinck, W. Langenaeker, P. Lahorte, F. De Proft, P. Geerlings, C. Van Alsenoy & J. P. Tollenaere, 'The Electronegativity Equalization Method II: Applicability of Different Atomic Charge Schemes', J. Phys. Chem. A 2002, 106, 7895-7901.

| | |
| --- | --- |
| Identifier | [10.1021/jp020547v](https://doi.org/10.1021/jp020547v) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-09-17 |
| Local copy | `bultinck2002_II.pdf` (not checked) |

**Why it is reference only.** Part II, distinct from `bultinck2002a` (Part I, which the shipped EEM uses).
Held since 2026-09-17; identity from the PDF's own DOI line, authors and pages.
Every ChargeFW2 Bultinck 2002 parameter file cites this paper.

THE CLAIM CHECKED: Table 2 (p 7898, read from the rendered page), Mulliken
column, prints carbon chi* 5.26 eV. Part I's Table 1 prints 5.25 for what its
atom counts (930, 602, 105, 101, 65) show is the same training set. So the two
papers disagree by 0.01 eV; ChargeFW2 transcribed Part II correctly, and the
shipped fixture transcribed Part I correctly. Substituting 5.26 moves EEM
charges by at most 0.0017 e on six drug-like molecules. The shipped Part I
value stays, since it is the one Mathieu's published correlations were
reproduced with. TRIAGE §5.1.

### oppenheim2018 — Extension of the Polarizable Charge Equilibration Model to Higher Oxidation States with Applications to Ge, As, Se, Br, Sn, Sb, Te, I, Pb, Bi, Po, and At Elements

<a id="oppenheim2018"></a>

> J. J. Oppenheim, S. Naserifar & W. A. Goddard, 'Extension of the Polarizable Charge Equilibration Model to Higher Oxidation States with Applications to Ge, As, Se, Br, Sn, Sb, Te, I, Pb, Bi, Po, and At Elements', J. Phys. Chem. A 2018, 122, 639-645.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpca.7b06612](https://doi.org/10.1021/acs.jpca.7b06612) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-17 |

**Why it is reference only.** NOT HELD; checked on Crossref only (published online 2017-11-28, volume 122).
A PQEq parameter extension found by the bounded search recorded in the charge
unblock inventory. Context for PQEq's G2 feasibility, not read.

### kwon2018 — Polarizable Charge Equilibration Model for Transition-Metal Elements

<a id="kwon2018"></a>

> S. Kwon, S. Naserifar, H. M. Lee & W. A. Goddard, 'Polarizable Charge Equilibration Model for Transition-Metal Elements', J. Phys. Chem. A 2018, 122, 9350-9358.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpca.8b07290](https://doi.org/10.1021/acs.jpca.8b07290) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-17 |

**Why it is reference only.** NOT HELD; checked on Crossref only. A PQEq parameter extension found by the
same bounded search. Context for PQEq's G2 feasibility, not read.

### trygubenko2002 — Correlated ab initio study of nucleic acid bases and their tautomers in the gas phase, in a microhydrated environment and in aqueous solution. Part 1. Cytosine

<a id="trygubenko2002"></a>

> S. A. Trygubenko, T. V. Bogdan, M. Rueda, M. Orozco, F. J. Luque, J. Sponer, P. Slavicek & P. Hobza, 'Correlated ab initio study of nucleic acid bases and their tautomers in the gas phase, in a microhydrated environment and in aqueous solution. Part 1. Cytosine', Phys. Chem. Chem. Phys. 2002, 4, 4192-4203.

| | |
| --- | --- |
| Identifier | [10.1039/b202156k](https://doi.org/10.1039/b202156k) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `trygubenko2002.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation.json`, `src/openchem/chem/data/tautomer_validation_v2.json`, `src/openchem/chem/tautomer_validation.py`, `tools/tautomer_validation.py` |

### belova2014 — Tautomeric Properties and Gas-Phase Structure of Acetylacetone

<a id="belova2014"></a>

> N. V. Belova, H. Oberhammer, N. H. Trang & G. V. Girichev, 'Tautomeric Properties and Gas-Phase Structure of Acetylacetone', J. Org. Chem. 2014, 79, 5412-5419.

| | |
| --- | --- |
| Identifier | [10.1021/jo402814c](https://doi.org/10.1021/jo402814c) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `belova2014.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation.json`, `src/openchem/chem/data/tautomer_validation_v2.json`, `src/openchem/chem/tautomer_validation.py`, `tools/tautomer_validation.py` |

### fogarasi2010 — Studies on tautomerism: Benchmark quantum chemical calculations on formamide and formamidine

<a id="fogarasi2010"></a>

> G. Fogarasi, 'Studies on tautomerism: Benchmark quantum chemical calculations on formamide and formamidine', J. Mol. Struct. 2010, 978, 257-262.

| | |
| --- | --- |
| Identifier | [10.1016/j.molstruc.2010.02.065](https://doi.org/10.1016/j.molstruc.2010.02.065) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `fogarasi2010.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation.json`, `src/openchem/chem/data/tautomer_validation_v2.json`, `src/openchem/chem/tautomer_validation.py`, `tools/tautomer_validation.py` |

### goller2022 — Reliable gas-phase tautomer equilibria of drug-like molecule scaffolds and the issue of continuum solvation

<a id="goller2022"></a>

> A. H. Goller, 'Reliable gas-phase tautomer equilibria of drug-like molecule scaffolds and the issue of continuum solvation', J. Comput.-Aided Mol. Des. 2022, 36, 805-824.

| | |
| --- | --- |
| Identifier | [10.1007/s10822-022-00480-3](https://doi.org/10.1007/s10822-022-00480-3) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `goller2022.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation.json`, `src/openchem/chem/data/tautomer_validation_v2.json`, `src/openchem/chem/tautomer_validation.py`, `tools/tautomer_validation.py` |

### rendell1993 — Distributed data parallel coupled-cluster algorithm: Application to the 2-hydroxypyridine/2-pyridone tautomerism

<a id="rendell1993"></a>

> A. P. Rendell, M. F. Guest & R. A. Kendall, 'Distributed data parallel coupled-cluster algorithm: Application to the 2-hydroxypyridine/2-pyridone tautomerism', J. Comput. Chem. 1993, 14, 1429-1439.

| | |
| --- | --- |
| Identifier | [10.1002/jcc.540141204](https://doi.org/10.1002/jcc.540141204) |
| Status | reference only |
| Verification | unverified |
| Local copy | `rendell1993.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation.json` |

**Why it is reference only.** CORROBORATION FOR THE 2-PYRIDONE ROW, NOT A ROW. CCSD(T) in two small bases on
SCF geometries: 2-pyridone above 2-hydroxypyridine by 5.9 and 3.2 kJ/mol (1.41
and 0.76 kcal/mol), and a "best estimate" of 4.7 kJ/mol that ADDS a SCF
zero-point correction, so it is not an electronic energy. Title, authors, journal,
volume, issue and pages (J. Comput. Chem. 14(12), 1429-1439) were read off the file; the DOI is NOT
printed in it and came from a review, so this entry stays `unverified` until the DOI is checked
against Crossref.

### hejazi2016 — The Thermodynamic and Kinetic Properties of 2-Hydroxypyridine/2-Pyridone Tautomerization: A Theoretical and Computational Revisit

<a id="hejazi2016"></a>

> S. A. Hejazi, O. I. Osman, A. O. Alyoubi, S. G. Aziz & R. H. Hilal, 'The Thermodynamic and Kinetic Properties of 2-Hydroxypyridine/2-Pyridone Tautomerization: A Theoretical and Computational Revisit', Int. J. Mol. Sci. 2016, 17, 1893.

| | |
| --- | --- |
| Identifier | [10.3390/ijms17111893](https://doi.org/10.3390/ijms17111893) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-03 |
| Local copy | `Hejazi 2016.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation.json` |

**Why it is reference only.** CORROBORATION FOR THE 2-PYRIDONE ROW, NOT A ROW. The DOI is printed in the file.
Its tautomerization energies are ZERO-POINT-INCLUSIVE totals (CCSD/6-311++G** and
aug-cc-pVDZ put 2-hydroxypyridine 5-9 kJ/mol below 2-pyridone), so they are not the
declared electronic quantity. DOI, title, authors, journal, volume and article number
were read off the file's own first pages.

### balabin2009 — Tautomeric equilibrium and hydrogen shifts in tetrazole and triazoles: Focal-point analysis and ab initio limit

<a id="balabin2009"></a>

> R. M. Balabin, 'Tautomeric equilibrium and hydrogen shifts in tetrazole and triazoles: Focal-point analysis and ab initio limit', J. Chem. Phys. 131, 154307 (2009).

| | |
| --- | --- |
| Identifier | [10.1063/1.3249968](https://doi.org/10.1063/1.3249968) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `Balabin2009.pdf` (not checked) |
| Used by | `benchmarks/tautomer_validation/heldout_manifest_v2.json`, `src/openchem/chem/data/tautomer_validation_v2.json` |

**Why it is reference only.** REFERENCE FOR TWO HELD-OUT ROWS of the criteria-v2 preregistration. The DOI, title, journal, volume and article number are
printed on the file's first page. Table III was read in full: valence focal-point
analysis, CCSD(T)/CBS with core correction, MP2/aug-cc-pVTZ geometries, energy
differences relative to the most stable tautomer. The two numbers used are the
bracketed CBS finals, 3.98 kcal/mol for 1H-1,2,3-triazole above 2H and 6.25 kcal/mol for
4H-1,2,4-triazole above 1H. The 3.98 also equals Goller 2022's implied gas value for
the same pair (2.93 + 1.05), which is what identifies Goller's printed 4.36 as the typo.

### hanus2004 — Correlated ab Initio Study of Nucleic Acid Bases and Their Tautomers in the Gas Phase, in a Microhydrated Environment, and in Aqueous Solution. Part 3. Adenine

<a id="hanus2004"></a>

> M. Hanus, M. Kabelac, J. Rejnek, F. Ryjacek & P. Hobza, 'Correlated ab Initio Study of Nucleic Acid Bases and Their Tautomers in the Gas Phase, in a Microhydrated Environment, and in Aqueous Solution. Part 3. Adenine', J. Phys. Chem. B 108, 2087-2097 (2004).

| | |
| --- | --- |
| Identifier | [10.1021/jp036090m](https://doi.org/10.1021/jp036090m) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `hanus2004.pdf` (not checked) |
| Used by | `benchmarks/tautomer_validation/heldout_manifest_v2.json` |

**Why it is reference only.** WHY ADENINE IS NOT A HELD-OUT ROW. Table 1 gives 7H-adenine 7.63 kcal/mol above 9H at
RI-MP2/TZVPP (electronic, gas; zero-point is a separate column), and the authors argue
higher-order correlation is negligible. That is a careful MP2 value, not a
coupled-cluster one, so it fails the frozen selection rule's first criterion and is
recorded only as corroboration. Title, authors, journal, volume and pages were read off
the file's first page.

### catalan1996 — Importance of aromaticity on the relative stabilities of indazole annular tautomers: an ab initio study

<a id="catalan1996"></a>

> J. Catalan, J. L. G. de Paz & J. Elguero, 'Importance of aromaticity on the relative stabilities of indazole annular tautomers: an ab initio study', J. Chem. Soc., Perkin Trans. 2, 57 (1996).

| | |
| --- | --- |
| Identifier | [10.1039/P29960000057](https://doi.org/10.1039/P29960000057) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-03 |
| Local copy | `Catalán1996.pdf` (not checked) |
| Used by | `benchmarks/tautomer_validation/heldout_manifest_v2.json`, `src/openchem/chem/data/tautomer_validation_v2.json` |

**Why it is reference only.** LOW-LEVEL CORROBORATION FOR INDAZOLE. MP2/6-31G** puts 1H-indazole 3.6 kcal/mol below
2H (abstract); the 4.08 in its Table 2 is the thermochemical value and is deliberately not
used, since it includes thermal terms. The DOI is printed on the file; the last page of
the article was not read off the file.

### brovarets2013 — Prototropic tautomerism and basic molecular principles of hypoxanthine mutagenicity: an exhaustive quantum-chemical analysis

<a id="brovarets2013"></a>

> O. O. Brovarets' & D. M. Hovorun, 'Prototropic tautomerism and basic molecular principles of hypoxanthine mutagenicity: an exhaustive quantum-chemical analysis', J. Biomol. Struct. Dyn. (first published online 10 September 2012).

| | |
| --- | --- |
| Identifier | [10.1080/07391102.2012.715041](https://doi.org/10.1080/07391102.2012.715041) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-03 |
| Local copy | `Brovarets2013.pdf` (not checked) |
| Used by | `benchmarks/tautomer_validation/heldout_manifest_v2.json`, `src/openchem/chem/data/tautomer_validation_v2.json` |

**Why it is reference only.** ORDERING-ONLY CORROBORATION FOR HYPOXANTHINE. 21 planar tautomers at
MP2/6-311++G(2df,pd)//B3LYP/6-311++G(d,p); the keto-N1H,N7H form is the vacuum global
minimum, below keto-N1H,N9H, which agrees with Goller's pair. No number was transcribed.
The volume and page range are not printed in the file's text, so the citation gives the
online-first date and the DOI (printed in the file) instead of guessing them.

### perry2025 — Taming Tautomerism in Organic Crystal Structure Prediction

<a id="perry2025"></a>

> C. J. Perry, S. A. Ramos, M. C. Phelps, L. J. Mueller & G. J. O. Beran, 'Taming Tautomerism in Organic Crystal Structure Prediction', J. Am. Chem. Soc. (2025), author manuscript.

| | |
| --- | --- |
| Identifier | [10.1021/jacs.5c08442](https://doi.org/10.1021/jacs.5c08442) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-04 |
| Local copy | `Perry2025.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation_v2.json`, `benchmarks/tautomer_validation/method_screen/README.md` |

**Why it is reference only.** WHY TWO FUNCTIONALS WERE SCREENED BESIDE M06-2X, NOT A REFERENCE. A gas-phase
DLPNO-CCSD(T1) benchmark over 18 large drug-like crystal-tautomer systems that finds routine
GGA and hybrid functionals poor, and names omega-B97M-V and the double hybrid
revDSD-PBEP86-D4 as the best approximate methods (rms about 3 kJ/mol, up to 7-8). The file
is an author manuscript: the title, authors and DOI are printed in it, but the volume and
pages are not, so the citation does not give them. The paper does not mention M06-2X.

### ganyecz2019 — Thermochemistry of Uracil, Thymine, Cytosine, and Adenine

<a id="ganyecz2019"></a>

> A. Ganyecz, M. Kallay & J. Csontos, 'Thermochemistry of Uracil, Thymine, Cytosine, and Adenine', J. Phys. Chem. A 2019, 123, 4057-4067.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpca.9b02061](https://doi.org/10.1021/acs.jpca.9b02061) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-04 |
| Local copy | `ganyecz2019.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation_v2.json` |

**Why it is reference only.** CYTOSINE CORROBORATION, NOT A ROW. Heats of formation by the diet-HEAT-F12 protocol;
the tautomer study is cytosine only. Adenine appears only as its canonical form, so this
paper does NOT supply the adenine reference that the held-out manifest lacks. Journal,
volume, pages and DOI are printed on the file's first page.

### barone2023 — DFT Meets Wave-Function Composite Methods for Characterizing Cytosine Tautomers in the Gas Phase

<a id="barone2023"></a>

> V. Barone, 'DFT Meets Wave-Function Composite Methods for Characterizing Cytosine Tautomers in the Gas Phase', J. Chem. Theory Comput. 2023, 19, 4970-4981.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jctc.3c00465](https://doi.org/10.1021/acs.jctc.3c00465) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-04 |
| Local copy | `Barone2023.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tautomer_validation_v2.json` |

**Why it is reference only.** CYTOSINE CORROBORATION, NOT A ROW. CCSD(T)-F12/cc-pVTZ-F12 composite results for cytosine
tautomers and rotamers, relative electronic energies tabulated in cm-1. No number was
transcribed. Journal, volume, pages and DOI are printed on the file's first page.

### holland2016 — A study of the valence shell electronic states of s-triazine by photoabsorption spectroscopy and ab initio calculations

<a id="holland2016"></a>

> D. Holland et al., 'A study of the valence shell electronic states of s-triazine by photoabsorption spectroscopy and ab initio calculations', Chemical Physics 477, 96-104 (2016).

| | |
| --- | --- |
| Identifier | [10.1016/j.chemphys.2016.07.019](https://doi.org/10.1016/j.chemphys.2016.07.019) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Listed among the cation-state literature leads in docs/QUANTUM_PROGRAM_NOTES.md (valence-shell electronic states of s-triazine, Chem. Phys. 477, 96 (2016)). Backs nothing shipped; recorded because that page cites it.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### dewar1969 — Photoelectron Spectra of Molecules. II. The Ionization Potentials of Azabenzenes and Azanaphthalenes

<a id="dewar1969"></a>

> M. J. S. Dewar & S. D. Worley, 'Photoelectron Spectra of Molecules. II. The Ionization Potentials of Azabenzenes and Azanaphthalenes', The Journal of Chemical Physics 51, 263-267 (1969).

| | |
| --- | --- |
| Identifier | [10.1063/1.1671718](https://doi.org/10.1063/1.1671718) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Listed among the cation-state literature leads in docs/QUANTUM_PROGRAM_NOTES.md (Dewar and Worley, J. Chem. Phys. 51, 263 (1969), ionization potentials of azabenzenes). Backs nothing shipped; recorded because that page cites it.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### deleuze2001 — Valence one-electron and shake-up ionization bands of polycyclic aromatic hydrocarbons. I. Benzene, naphthalene, anthracene, naphthacene, and pentacene

<a id="deleuze2001"></a>

> M. S. Deleuze, A. B. Trofimov & L. S. Cederbaum, 'Valence one-electron and shake-up ionization bands of polycyclic aromatic hydrocarbons. I. Benzene, naphthalene, anthracene, naphthacene, and pentacene', The Journal of Chemical Physics 115, 5859-5882 (2001).

| | |
| --- | --- |
| Identifier | [10.1063/1.1386414](https://doi.org/10.1063/1.1386414) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Listed among the cation-state literature leads in docs/QUANTUM_PROGRAM_NOTES.md (polycyclic aromatic hydrocarbons, part I, J. Chem. Phys. 115, 5859 (2001)). Backs nothing shipped; recorded because that page cites it.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### deleuze2002 — Valence one-electron and shake-up ionization bands of polycyclic aromatic hydrocarbons. II. Azulene, phenanthrene, pyrene, chrysene, triphenylene, and perylene

<a id="deleuze2002"></a>

> M. S. Deleuze, 'Valence one-electron and shake-up ionization bands of polycyclic aromatic hydrocarbons. II. Azulene, phenanthrene, pyrene, chrysene, triphenylene, and perylene', The Journal of Chemical Physics 116, 7012-7026 (2002).

| | |
| --- | --- |
| Identifier | [10.1063/1.1462615](https://doi.org/10.1063/1.1462615) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Listed among the cation-state literature leads in docs/QUANTUM_PROGRAM_NOTES.md (polycyclic aromatic hydrocarbons, part II, J. Chem. Phys. 116, 7012 (2002)). Backs nothing shipped; recorded because that page cites it.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### ayers2007 — Computing Fukui functions without differentiating with respect to electron number. I. Fundamentals

<a id="ayers2007"></a>

> P. W. Ayers, F. De Proft, A. Borgoo & P. Geerlings, 'Computing Fukui functions without differentiating with respect to electron number. I. Fundamentals', The Journal of Chemical Physics 126, 224107 (2007).

| | |
| --- | --- |
| Identifier | [10.1063/1.2736697](https://doi.org/10.1063/1.2736697) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Cited in docs/QUANTUM_PROGRAM_NOTES.md among the sources on computing Fukui functions without differentiating with respect to electron number (Part I of the series, J. Chem. Phys. 126, 224107 (2007)). Backs nothing shipped.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### fievez2008 — Calculation of Fukui Functions Without Differentiating to the Number of Electrons. 3. Local Fukui Function and Dual Descriptor

<a id="fievez2008"></a>

> T. Fievez et al., 'Calculation of Fukui Functions Without Differentiating to the Number of Electrons. 3. Local Fukui Function and Dual Descriptor', Journal of Chemical Theory and Computation 4, 1065-1072 (2008).

| | |
| --- | --- |
| Identifier | [10.1021/ct800027e](https://doi.org/10.1021/ct800027e) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Cited in docs/QUANTUM_PROGRAM_NOTES.md among the sources on computing Fukui functions without differentiating with respect to electron number (Part III of the series, J. Chem. Theory Comput. 4, 1065 (2008)). Backs nothing shipped.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### bhaskarapillai2024 — Exploring the structural and electronic characteristics of phenethylamine derivatives: a density functional theory approach

<a id="bhaskarapillai2024"></a>

> A. Bhaskarapillai et al., 'Exploring the structural and electronic characteristics of phenethylamine derivatives: a density functional theory approach', Journal of Engineering and Applied Science 71, 136 (2024).

| | |
| --- | --- |
| Identifier | [10.1186/s44147-024-00461-3](https://doi.org/10.1186/s44147-024-00461-3) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/QUANTUM_PROGRAM_NOTES.md` |

**Why it is reference only.** Cited in docs/QUANTUM_PROGRAM_NOTES.md as a paper that applies Fukui functions to large flexible molecules and was looked at for a usable table of Hirshfeld condensed values (the note's verdict: applied, large flexible molecules, not a reference table). Backs nothing shipped.

Checked against the Crossref record on 2026-10-29: authors, title, journal, volume, pages and year are the record's, and match how the assistant notes cite it.

### li2024_prmt5 — Design, Synthesis, and Biological Evaluation of 3,4-Dihydroisoquinolin-1(2H)-one Derivatives as Protein Arginine Methyltransferase 5 Inhibitors for the Treatment of Non-Hodgkin’s Lymphoma

<a id="li2024_prmt5"></a>

> Q. Q. Li et al., 'Design, Synthesis, and Biological Evaluation of 3,4-Dihydroisoquinolin-1(2H)-one Derivatives as Protein Arginine Methyltransferase 5 Inhibitors for the Treatment of Non-Hodgkin’s Lymphoma', Journal of Medicinal Chemistry 68, 108-134 (2025; Crossref gives 2024 as the online date).

| | |
| --- | --- |
| Identifier | [10.1021/acs.jmedchem.4c01548](https://doi.org/10.1021/acs.jmedchem.4c01548) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-29 |
| Used by | `docs/PRODUCT_PLANNING_NOTES.md` |

**Why it is reference only.** Cited in docs/PRODUCT_PLANNING_NOTES.md as paper ID 1 of the synthesis planner benchmark's protocol 2 wider-frame sample, matched to its reference by the PDF text layer when the paper was obtained (2026-10-24). The benchmark results are under benchmarks/synthesis/; this paper backs nothing shipped.

Checked against the Crossref record on 2026-10-29 and again on 2026-10-30: authors, title, journal, volume (68), issue (1) and pages (108-134) are the record's; the record dates it online 2024-12-26 and in print 2025-01-09, so 2025 (the issue year) in the citation and 2024 for the online date are both right; the title names protein arginine methyltransferase 5, which is the PRMT5 paper the assistant notes describe.

### deshpande2024 — Synthesis, In Silico Analysis, Antibacterial, Radical Scavenging and Antidiabetic Activities of Certain Bis-Azetidinones and Bis-Thiazolidinones

<a id="deshpande2024"></a>

> S. R. Deshpande, M. T. Mandalamari, P. V. Malagi & Chandrashekhar V. M., 'Synthesis, In Silico Analysis, Antibacterial, Radical Scavenging and Antidiabetic Activities of Certain Bis-Azetidinones and Bis-Thiazolidinones', Pharmaceutical Chemistry Journal 58, 62-73 (2024).

| | |
| --- | --- |
| Identifier | [10.1007/s11094-024-03119-9](https://doi.org/10.1007/s11094-024-03119-9) |
| Status | reference only |
| Verification | unverified |
| Used by | `docs/PRODUCT_PLANNING_NOTES.md` |

**Why it is reference only.** Cited in docs/PRODUCT_PLANNING_NOTES.md as the DOI of spare 2 in the synthesis planner benchmark's protocol 2 wider-frame sample, a spare whose PDF was not obtained. The DOI resolves in Crossref to the paper recorded here; whether it is the paper the draw meant was not checked. Backs nothing shipped.

Crossref on 2026-10-30: the DOI resolves to this journal article (Pharmaceutical Chemistry Journal 58(1), 62-73; online 2024-05-15, print 2024-04; four authors, the last recorded as Chandrashekhar, family name V. M.). It meets the draw's own criteria (title contains 'synthes', year inside 2017 and 2023-2025, a journal on stratum 3's list in benchmarks/synthesis/artifacts_protocol3/frame.json), so it is a possible member of the frame. That it is spare 2 specifically cannot be checked from the repository, because the frame lists are kept outside it; that is why this stays unverified.

### glasser1995 — Lattice Energies of Crystals with Multiple Ions: A Generalized Kapustinskii Equation

<a id="glasser1995"></a>

> L. Glasser, 'Lattice Energies of Crystals with Multiple Ions: A Generalized Kapustinskii Equation', Inorg. Chem. 1995, 34, 4935-4936.

| | |
| --- | --- |
| Identifier | Inorg. Chem. 1995, 34, 4935-4936 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Local copy | `glasser1995.pdf` (not checked) |
| Used by | `src/openchem/chem/lattice_energy.py`, `CLAUDE.md` |

Where the identity `2I = sum(n_k z_k^2)` equals Kapustinskii's
`nu |z+ z-|` is noted, which is what makes the volume-based route
([source:jenkins1999]) strictly backward compatible with the existing
36-salt Kapustinskii validation. This project verified the identity itself
over 1:1, 1:2, 2:1 and 2:3 rather than taking it on the paper's word, so the
claim resting on this citation is ours; the citation is the attribution.

MISSED BY THE ORIGINAL SWEEP because it carries no DOI and is named only in
prose. See [source:hopfinger2009] and [source:yalkowsky_banerjee1992], found
the same way.

### moss1995 — Glossary of class names of organic compounds and reactive intermediates based on structure (IUPAC Recommendations 1995)

<a id="moss1995"></a>

> G. P. Moss, P. A. S. Smith & D. Tavernier, 'Glossary of class names of organic compounds and reactive intermediates based on structure (IUPAC Recommendations 1995)', Pure Appl. Chem. 1995, 67, 1307-1375.

| | |
| --- | --- |
| Identifier | [10.1351/pac199567081307](https://doi.org/10.1351/pac199567081307) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-18 |
| Local copy | `moss1995.pdf` (not checked) |
| Used by | `src/openchem/chem/feature_vocabulary.py` |

**Why it is reference only.** THE GOLD BOOK'S OWN SOURCE FOR CLASS NAMES, READ TO CONFIRM AN ABSENCE. Most
class-name entries in [source:iupac_goldbook] cite this glossary, so where
the Gold Book has no entry (ureas, guanidines, carbonates, organohalides) this
was checked too, and it has none either. That is all it backs.

Not quoted from: the copy is an OCR scan ("Acrobat Paper Capture") whose text
layer misreads on its first page ("App/. Chem.", "DMSION"). Volume, pages and
year are off its first page; the DOI is not printed on a 1995 paper and is
the publisher's.

### ertl2017 — An algorithm to identify functional groups in organic molecules

<a id="ertl2017"></a>

> P. Ertl, 'An algorithm to identify functional groups in organic molecules', Journal of Cheminformatics 2017, 9, 36.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-017-0225-z](https://doi.org/10.1186/s13321-017-0225-z) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-18 |
| Local copy | `ertl2017.pdf` (not checked) |
| Used by | `src/openchem/chem/feature_vocabulary.py`, `tools/ertl_crosscheck.py`, `tests/fixtures/structural_features/ertl_si_representatives.json` |

**Why it is reference only.** AN INDEPENDENT ORACLE, NEVER A DEFINITION. The v2 vocabulary is cross-checked
against Ertl's algorithm both ways (every Ertl group mapped to a feature or
justified), through the implementation RDKit ships as Contrib/IFG/ifg.py
(sha256 92b97a341b5b0ca3a774ed89d7d2ee3b1d06f23ec30055bccb849f4cfde9ba60 in
RDKit 2025.09.6). The paper supplies the marking rules (p. 2) and the
three-step generalisation (p. 4) the implementation does not perform; its
Additional file 1 (ERTL2017_si.md) lists 768 ChEMBL groups with prevalence.

**THE PROSE AND THE TABLE DISAGREE ON THE SECOND GROUP.** The results section
says "followed by the ester group (37.8%)"; the additional file gives 37.75%
to [R]O[R], an ether, and 7.45% to the ester [R]OC([R])=O. The table is
followed.

### bento2020 — An open source chemical structure curation pipeline using RDKit

<a id="bento2020"></a>

> A. P. Bento, A. Hersey, E. Felix, G. Landrum, A. Gaulton, F. Atkinson, L. J. Bellis, M. De Veij, A. R. Leach, 'An open source chemical structure curation pipeline using RDKit', Journal of Cheminformatics 2020, 12, 51.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-020-00456-1](https://doi.org/10.1186/s13321-020-00456-1) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-19 |
| Used by | `src/openchem/chem/components.py`, `src/openchem/vendor/chembl_structure_pipeline/getparent.py` |

THE RULE A SALT'S COMPOUND PROPERTIES ARE COMPUTED UNDER (round 5, branch
S2). Read in full from Europe PMC (PMC7458899, CC-BY 4.0), because the
publisher's page redirects to a login. The claims this project relies on,
each checked in the text:

- GetParent "removes any salts and solvents from the compound to create its
  parent", matching fragments against the salt and solvent lists;
- where every component is in the salt list ("sodium chloride and sodium
  citrate") nothing is removed, and where none is, the parent is the mixture;
- the parent is re-neutralised, except a quaternary nitrogen, which "remains
  as the positively charged cation";
- a 2:1 salt's identical components collapse to one parent;
- "The GetParent module is applied to just those compounds that match one or
  both of these criteria" -- multicomponent or isotopic -- which is why
  `chem/components.py` never applies it to one component (it would
  neutralise a drawn zwitterion).

The paper does NOT say which properties are computed on the parent; that is
[source:chembl_schema] below.

### platts1999 — Estimation of molecular linear free energy relation descriptors using a group contribution approach

<a id="platts1999"></a>

> J. A. Platts, D. Butina, M. H. Abraham & A. Hersey, 'Estimation of molecular linear free energy relation descriptors using a group contribution approach', J. Chem. Inf. Comput. Sci. 1999, 39, 835-845.

| | |
| --- | --- |
| Identifier | [10.1021/ci980339t](https://doi.org/10.1021/ci980339t) |
| Status | **not shipped** |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `platts1999.pdf` (not checked) |
| Used by | `docs/SOLVENT_SOLUBILITY_ASSESSMENT.md`, `docs/VALIDATION.md` |

**Why it is not shipped.** It would work -- Table 2 gives all 81 fragment definitions, Table 4 their
coefficients, Table 5 a separate 51-fragment set for H-bond acidity -- and
it is roughly 480 coefficients and 132 hand-written SMARTS patterns, every
one a place for a silent error, carrying 0.7-1.0 log of its own error.
Fragments 59-67 are defined in a FIGURE rather than in text, so they cannot
be read from the PDF's text layer at all.

Looking the descriptors up instead ([source:bradley2014]) costs neither,
and that is what shipped.

Kept because THIS PROJECT'S REASONS FOR DEFERRING NON-AQUEOUS SOLUBILITY
WERE THREE, AND TWO WERE FALSE. 'E is derivable from Crippen molar
refractivity' -- measured and killed, hexane's Crippen-derived value is
0.805 against a defined E of 0.000. 'Ethanol is structurally unreachable
because it is miscible with water' -- false, Abraham's coefficients come
from solubility ratios, so neat ethanol is in the measured table. Only this
one was real. A deferral's reasons rot independently of its verdict.

### gutmann_frontiers2022 — Gutmann's Donor and Acceptor Numbers for Ionic Liquids and Deep Eutectic Solvents

<a id="gutmann_frontiers2022"></a>

> B. Sanchez, P. R. Campodonico & R. Contreras, 'Gutmann's Donor and Acceptor Numbers for Ionic Liquids and Deep Eutectic Solvents', Frontiers in Chemistry 2022.

| | |
| --- | --- |
| Identifier | [10.3389/fchem.2022.861379](https://doi.org/10.3389/fchem.2022.861379) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `gutmann_frontiers2022.pdf` (not checked) |
| Used by | `CLAUDE.md` |

**Why it is not shipped.** The accessible source tabulates ionic liquids and deep eutectic solvents
rather than the classical molecular table, and reports its own
acceptor-number model failing outright ('no correlation could be found'),
concluding it supports 'qualitative and relative criteria but not an
absolute and quantitative model'.

THE AUTHORS WERE INVENTED ONCE AND ARE NOW READ FROM THE PAPER, AND THE
GUESS WAS WRONG. This entry claimed "S. Kaya et al." and a local copy at
`kaya2022.pdf`, both from matching the DOI's year against a filename;
`kaya2022.pdf` is "On the Prediction of Lattice Energy with the Fukui
Potential", J. Phys. Chem. A 2022, 126, 4507-4516. The real authors are
Sanchez, Campodonico and Contreras, of Universidad de Chile.

The title settles the scope objection outright: these are Gutmann's numbers
**for ionic liquids and deep eutectic solvents**, which is precisely why the
paper does not supply the classical molecular table this project needed.

Partly available by another route anyway: the donor number is DEFINED as
-dH against SbCl5, which is already in the Drago table
([source:vogel_drago1996]).

### agarwal2022 — Speed vs accuracy: Effect on ligand pose accuracy of varying box size and exhaustiveness in AutoDock Vina

<a id="agarwal2022"></a>

> R. Agarwal & J. C. Smith, 'Speed vs accuracy: Effect on ligand pose accuracy of varying box size and exhaustiveness in AutoDock Vina', Mol. Inf. 2022, doi 10.1002/minf.202200188.

| | |
| --- | --- |
| Identifier | [10.1002/minf.202200188](https://doi.org/10.1002/minf.202200188) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `agarwal2022.pdf` (not checked) |
| Used by | `src/openchem/chem/docking_providers.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

**WHY `DEFAULT_EXHAUSTIVENESS` IS 25 AND NOT A ROUNDER NUMBER.** Read from
the paper rather than summarised, because the number it justifies is a
shipped default:

    "The results show that the default exhaustiveness value of 8 performs
     well overall for most box sizes."
    "The docking power was slightly improved with an exhaustiveness of 25,
     but the mRMSD changes little with values higher than 25."
    "...this study recommends Autodock Vina users to choose an
     exhaustiveness value of 8 with, if the computational resources are
     available, a value of 25 also being an option."

So 25 is the paper's resources-available recommendation and the point its
median-RMSD curve converges. **32 was this branch's first choice and was
revised on reading the source** -- it sits past that convergence point, so
it could not honestly have been described as more accurate. It stays
selectable.

**NOT A CLAIM OF OPTIMALITY FOR THIS APPLICATION.** The study measured its
own benchmark set with cubic boxes of 15-30 A, not this project's receptor
family. What it supports is "a documented engineering choice", which is what
the constant's own comment and the control's tooltip say.

It also couples the two parameters -- it recommends increasing exhaustiveness
with box size -- which is why the exhaustiveness default and the
ligand-extent warning in `binding_site` are documented together.

**THIS COPY IS AN ACCEPTED ARTICLE, NOT THE VERSION OF RECORD**, and says so
on its own first page: "may be different to this Accepted Article as a result
of editing". Recorded rather than glossed.

### su2019 — Comparative Assessment of Scoring Functions: The CASF-2016 Update

<a id="su2019"></a>

> M. Su, Q. Yang, Y. Du, G. Feng, Z. Liu, Y. Li & R. Wang, 'Comparative Assessment of Scoring Functions: The CASF-2016 Update', J. Chem. Inf. Model. 2019, 59(2), 895-913.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.8b00545](https://doi.org/10.1021/acs.jcim.8b00545) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `su2018.pdf` (not checked) |
| Used by | `docs/SCIENTIFIC_LIMITATIONS.md` |

**THE SOURCE FOR "GOOD POSES, WEAK RANKING", which is what this application
now tells the user about Vina.** CASF-2016 evaluates four separate abilities
-- scoring, ranking, docking and screening power -- rather than one number,
and places Vina strong at one and weak at another. Verbatim:

    "some not-so-good scoring functions in the scoring/ranking power tests
     exhibit good performance in the docking power test, such as AutoDock
     Vina, GlideScore-SP, and GlideScore-XP."
    "AutoDock Vina and delta-VinaRF20 even produce success rates close to
     90%."   [docking power]

Ranking power is the average Spearman correlation over 57 target clusters.
The practical consequence, and the reason this is cited in the limitations
document: a small spread in Vina scores across close congeners is a RANKING
question, and this is the published statement that Vina is not strong there.

Note the filename says 2018 (the online year) and the issue is 2019 -- the
same online-versus-issue split as [source:trott_olson2010], and not a
discrepancy.

### quiroga2016 — Vinardo: A Scoring Function Based on Autodock Vina Improves Scoring, Docking, and Virtual Screening

<a id="quiroga2016"></a>

> R. Quiroga & M. A. Villarreal, 'Vinardo: A Scoring Function Based on Autodock Vina Improves Scoring, Docking, and Virtual Screening', PLoS ONE 2016, 11(5), e0155183.

| | |
| --- | --- |
| Identifier | [10.1371/journal.pone.0155183](https://doi.org/10.1371/journal.pone.0155183) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-03 |
| Local copy | `quiroga2016.pdf` (not checked) |
| Used by | `src/openchem/chem/docking_providers.py`, `src/openchem/chem/rescoring.py`, `src/openchem/ui/panels/docking_panel.py` |

Backs Vinardo being OFFERED, never a claim that it is better here. The
paper's own sentence is unambiguous and is also exactly as far as it goes:

    "Vinardo outperforms Vina in all tests performed, for all datasets
     analyzed."

That is a statement about the authors' datasets. Whether it helps on any
particular receptor is a measurement, and the tooltip says so rather than
repeating the claim as though it transferred.

**IT ESTABLISHES THE SCORING FUNCTION, NOT THAT OUR ADAPTER WIRED IT UP.**
A result LABELLED Vinardo that silently ran plain Vina is indistinguishable
from the real thing in any table, so the guard asserts the requested function
reaches the engine invocation rather than only the stored result.

Vinardo and Vina scores are NOT on a common scale and must never share a
ranking, which is why the scoring function travels on every stored result.

**READ THROUGH ITS METHODS ON 2026-09-03, for the rescoring work, and four
things in it change what may be claimed.**

*Its scoring and ranking evaluation is SCORE-ONLY on the benchmark's own
poses, not on generated ones.* Section 2.3: "Dk_scoring, Vina and Vinardo
were run in the 'score-only' mode of Smina, where no docking is performed...
The poses analyzed are the same poses generated and used in Li et al." So a
CASF-style comparison and a rescore of our own poses are two different
experiments, and only the first may carry the CASF name.

*Its parameters were selected on the CASF-2013 core set.* Section 3.1: "The
selected dataset was the PDBBIND 2013 dataset (195 structures)... only
retaining ligands with 7 or less rotatable bonds, which makes up a total of
122 structures." Any benchmark of Vinardo against CASF-2016 therefore has a
NAMED, computable overlap to check rather than a hypothetical one.

*And so was Vina's, differently.* The same page: "Vina was trained on the
PDBBIND 2007 dataset." Both arms of a Vina-versus-Vinardo comparison have a
training-overlap question; reporting it as clean-baseline-versus-
contaminated-challenger would be its own distortion.

*The paper's implementation is smina, not Vina.* Section 2.2. Vina 1.2 added
`--scoring vinardo` later, so "our Vinardo is that Vinardo" is a check, and
it was made: Table 1's published weights (w1 -0.045, w2 0.000, w3 0.800,
w4 -0.035, w5 -0.600) match Vina 1.2.7's own `--weight_vinardo_*` defaults
exactly, and Vina exposes no vinardo gauss2 weight at all, consistent with
the paper's removal of that term. The atomic radii (Table 3: C 2.0, C_A 1.9,
N 1.7, O 1.6) are NOT exposed by the CLI and remain unverified from outside.

**THE CROSS-CHECK AGAINST smina RAN ON 2026-09-12, AND THE TWO VINARDOS ARE
NOT ONE QUANTITY.** smina is the paper's own implementation, so this is a
reference-implementation check -- not an independent one, which the earlier
wording here ("the independent cross-check") wrongly called it. On nine
fentanyl poses in 5C1M, identical receptor and pose files, score-only
(`benchmarks/docking/smina_oracles.json`, oracle b):

    smina vinardo minus Vina 1.2.7 vinardo     -1.53 to -2.10 kcal/mol,
                                               every pose, deterministic

One component is measured exactly: Vina 1.2.7 divides its Vinardo by 1.3507
on every pose (= 1 + 6 x 0.05846), because `--weight_vinardo_rot` defaults to
Vina's own N_rot weight, while smina weights `num_tors_div` at 0. The paper's
TEXT does not settle which is right -- its Eq 1 sits in the section describing
Vina, which applies that normalisation, so it writes it for neither. With the
term zeroed in Vina a residual of -0.28 to +0.62 kcal/mol remains,
pose-dependent and in both signs, and is UNEXPLAINED; the radii above are the
obvious candidate and nothing here measured them. So what this application
labels Vinardo is Vina 1.2.7's implementation, which differs from the
paper's implementation by up to 2.1 kcal/mol on one pose.

**AND IT IS WHY X-SCORE IS NOT AN INDEPENDENT SECOND OPINION.** Section 1:
"Vina uses an empirical scoring function which is inspired by the X-score
function". The roadmap named X-Score as the rescoring candidate partly for
being non-ML; this paper is what says it is also Vina's own ancestor.

### feinstein2015 — Calculating an optimal box size for ligand docking and virtual screening against experimental and predicted binding pockets

<a id="feinstein2015"></a>

> W. P. Feinstein & M. Brylinski, 'Calculating an optimal box size for ligand docking and virtual screening against experimental and predicted binding pockets', J. Cheminform. 2015, 7, 18.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-015-0067-5](https://doi.org/10.1186/s13321-015-0067-5) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `feinstein2015.pdf` (not checked) |
| Used by | `src/openchem/chem/binding_site.py` |

**THE PRINCIPLE BEHIND THE LIGAND-EXTENT WARNING, AND EXPLICITLY NOT ITS
PREDICATE.** What the paper establishes, verbatim:

    "we found a correlation between the size of the optimal search space and
     the radius of gyration of a docking ligand"
    "the optimal box size is calculated directly from the Rg of a docking
     ligand, thus it can be obtained for an arbitrary compound"

That is what says box sizing must follow the DOCKED ligand rather than only
the reference ligand the box was derived from. It does NOT define
`ligand_extent_exceeds_box`, which compares maximum extent against the box's
shortest side -- a different, directly checkable condition on the box that
exists right now. Citing this as the source of that threshold would borrow
the paper's authority for a rule it never states, which this project already
records as a trap ("a citation-level entry does not authorize an
implementation merely because its title matches").

The exact Rg multiplier is deliberately NOT transcribed here: this copy is a
Provisional PDF whose text layer mangles its own abstract, and nothing in
this project uses the number.

**THIS COPY IS A PROVISIONAL PDF** -- "corresponds to the article as it
appeared upon acceptance" -- recorded rather than presented as final.

### zhuang2022 — Molecular recognition of morphine and fentanyl by the human mu-opioid receptor

<a id="zhuang2022"></a>

> Y. Zhuang, Y. Wang, B. He, ... M.-W. Wang, X. Xie & H. E. Xu, 'Molecular recognition of morphine and fentanyl by the human mu-opioid receptor', Cell 2022, 185, 4361-4375.

| | |
| --- | --- |
| Identifier | [10.1016/j.cell.2022.09.041](https://doi.org/10.1016/j.cell.2022.09.041) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `Molecular-recognition-of-morphine-and-fentanyl-by-the-human-opioid-receptor.pdf` (not checked) |
| Used by | `src/openchem/chem/receptor_library.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

Primary provenance for **8EF5**, the fentanyl-bound human mu-opioid receptor
in this project's receptor catalogue. The paper's own text lists 8EF5, 8EF6,
8EFB, 8EFL and 8EFO.

**THE ANCHOR INTERACTION, READ RATHER THAN RECALLED**, verbatim:

    "Both the amine groups in the piperidine ring of fentanyl and in the
     morphinan group of morphine form salt bridges with the carboxylate
     group of D149(3.32)."

That is the interaction a ligand prepared at neutral pH cannot make, because
its amine reaches Vina typed as an ACCEPTOR rather than a donor.

**AND IT CORRECTED A NUMBER THIS PROJECT WAS ABOUT TO WRITE FROM MEMORY.**
The residue was assumed to be Asp147, which is correct for the MOUSE
receptor and wrong here. Read out of the deposited files:

    5C1M   ASP 147   chain A   mouse
    4DKL   ASP 147   chain A   mouse
    8EF5   ASP 149   chain R   human

Same residue by Ballesteros-Weinstein number (3.32); different sequence
number AND different chain. Any code or test naming this residue must derive
it from the structure -- this project already has a chain-qualified
residue-key bug class on record, and 8EF5's chain R is a good adversarial
case for it.

### tenbrink2009 — Influence of Protonation, Tautomeric, and Stereoisomeric States on Protein-Ligand Docking Results

<a id="tenbrink2009"></a>

> T. ten Brink & T. E. Exner, 'Influence of Protonation, Tautomeric, and Stereoisomeric States on Protein-Ligand Docking Results', J. Chem. Inf. Model. 2009, 49(6), 1535-1546.

| | |
| --- | --- |
| Identifier | [10.1021/ci800420z](https://doi.org/10.1021/ci800420z) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `tenbrink2009.pdf` (not checked) |
| Used by | `tests/test_ligand_preparation.py`, `docs/SCIENTIFIC_LIMITATIONS.md` |

Supporting evidence that the ligand's prepared state reaches the result at
all. The paper describes itself, verbatim:

    "In this work, we present a systematical investigation of the influence
     of ligand protonation states, stereoisomers, and tautomers on results
     obtained with the two protein-ligand docking [programs]..."

**SUPPORTING, NOT LOAD-BEARING.** The ligand-preparation fix is accepted on
chemical correctness -- the ligand is represented at the declared pH or it is
not -- so it ships whether or not any benchmark moves. This source says the
question matters in general; it is not the reason the fix is right.

It is also why stereochemistry is guarded alongside protonation in
`tests/test_ligand_preparation.py`: this paper treats stereoisomeric state as
one of the same family of docking-input variables, and a PDBQT conversion can
preserve coordinates while losing a stereochemical assignment.

### agboola2026 — Ranking metrics conceal pose errors in blind docking with AutoDock Vina, a cross-target benchmark

<a id="agboola2026"></a>

> O. E. Agboola, S. S. Agboola, T. C. Aribigbola, A. B. Shaleye, O. S. Adedeji, Z. A. Ayinla & I. O. Omotuyi, 'Ranking metrics conceal pose errors in blind docking with AutoDock Vina, a cross-target benchmark', Results in Engineering 2026, doi 10.1016/j.rineng.2026.112651.

| | |
| --- | --- |
| Identifier | [10.1016/j.rineng.2026.112651](https://doi.org/10.1016/j.rineng.2026.112651) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `1-s2.0-S2590123026036674-main.pdf` (not checked) |
| Used by | `docs/SCIENTIFIC_LIMITATIONS.md` |

Secondary corroboration that ranking and pose correctness are separate
acceptance dimensions -- the same split [source:su2019] establishes, measured
a different way. Eleven targets, 30 actives and roughly 240 property-matched
decoys each, docked twice under identical settings:

    ranking      ROC-AUC 0.69 site-directed -> 0.62 blind
    placement    96% -> 48% of actives within 8 A of the site
    correlation  Pearson r = -0.03 between the two

    "good blind-docking ranking told us nothing about pose correctness"

**ITS SITE-DIRECTED ARM IS THIS APPLICATION'S REGIME AND PLACES 96%
CORRECTLY.** Every box here is derived from a co-crystallised ligand, so this
paper is reassuring about the setup and is a warning about BLIND docking,
which this application does not do. It must not be cited as evidence that
poses produced here are suspect.

**ITS EXHAUSTIVENESS RESULT IS WHY SEARCH EFFORT IS NOT A CURE FOR A BAD
BOX.** Misplaced actives re-docked at an exhaustiveness of sixteen, twice
Vina's default, left "six of eight gross misplacements unresolved", with a
control target taken to thirty-two.

**KEPT EXPLICITLY SECONDARY: this copy is a Journal Pre-proof**, not the
Version of Record.

**AND IT IS THE REASON THIS FILE'S OWN VERIFICATION RULE EXISTS.** Two
attempts to retrieve this DOI returned unrelated papers from the same journal
(10.1016/j.rineng.2026.110745, subway-station digital twins, and
10.1016/j.rineng.2025.104139, construction governance), and it was concluded
from those two failures that the citation was fabricated. It was not. Two
failed downloads are evidence about the downloads, not about the paper.

### mann1947 — On a Test of Whether one of Two Random Variables is Stochastically Larger than the Other

<a id="mann1947"></a>

> H. B. Mann & D. R. Whitney, 'On a Test of Whether one of Two Random Variables is Stochastically Larger than the Other', Ohio State University, The Annals of Mathematical Statistics, pp. 50-60.

| | |
| --- | --- |
| Identifier | Ann. Math. Statist., pp. 50-60 (Mann & Whitney) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `mann1947.pdf` (not checked) |
| Used by | `src/openchem/domain/affinity_range.py` |

**THE TEST THE REPLICATE REFUSAL RULE IMPLEMENTS, NAMED RATHER THAN
REINVENTED.** `domain/affinity_range.py` orders two ligands only when their
observed affinity ranges separate completely, which is the extreme outcome
U = 0 of this paper's rank-sum test. Inventing a name for a known test costs a
reviewer the ability to check it.

**THE COMBINATORIAL CLAIM WAS READ OFF THE PAGE, not recalled.** Section 4, on
the paper's own p. 51:

    "Under the null hypothesis each of the (m + n)!/m!n! sequences of n 0's
     and m 1's is equally likely."

That is exactly `comb(n_a + n_b, n_a)`, and it is the whole derivation the
shipped `separation_p_value` rests on: of those equally likely arrangements,
one puts all of A below all of B and one more puts all of B below all of A, so
a procedure that reports a separation in EITHER direction has rate
2/comb(n_a+n_b, n_a). The earlier one-sided reading of this, 1/comb(2n, n),
would have licensed orderings at n = 3 while claiming 0.05.

**THE SCAN HAS NO USABLE TEXT LAYER AND WAS READ AS RENDERED PAGES**, which is
this project's standing rule for a scanned source. `pdftotext` returns only the
JSTOR cover boilerplate for the whole file.

**WHAT IS NOT RECORDED, BECAUSE THE PAGES DO NOT PRINT IT.** No volume, no
issue and no year appears anywhere in this scan -- the article's own first page
carries the title, the two authors, "Ohio State University" and the page number
50, and the JSTOR footer names the journal. A search of the whole extracted
text for "1947" and for "Vol" returns nothing. Volume 18 (1947) is what the
filename and the general record say, and it was NOT verified here, so it is
absent from the citation rather than stated as read. There is no DOI: the paper
predates them.

### nguyen2020 — Autodock Vina Adopts More Accurate Binding Poses but Autodock4 Forms Better Binding Affinity

<a id="nguyen2020"></a>

> N. T. Nguyen, T. H. Nguyen, T. N. H. Pham, N. T. Huy, M. V. Bay, M. Q. Pham, P. C. Nam, V. V. Vu & S. T. Ngo, 'Autodock Vina Adopts More Accurate Binding Poses but Autodock4 Forms Better Binding Affinity', J. Chem. Inf. Model. 2020, 60, 204-211.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.9b00778](https://doi.org/10.1021/acs.jcim.9b00778) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Local copy | `nguyen2019.pdf` (not checked) |
| Used by | `src/openchem/domain/affinity_range.py` |

**AN INDEPENDENT CORROBORATION OF THE RANKING CEILING, ON A DIFFERENT
BENCHMARK FROM [source:su2019].** Over 800 protein-ligand complexes with both
a PDB structure and an experimental affinity, this reports Vina at a
correlation coefficient of

    R_Vina(long) = 0.498 +/- 0.026

which sits beside CASF-2016's "around 0.6" ranking figure without sharing its
data. `domain/affinity_range.py` cites both, because the module's whole reason
for existing is that a separation between two Vina scores is evidence about the
SEARCH separating them and not about the affinities being different.

The figure was read out of the paper rather than from its abstract: the string
"0.498" occurs twice in the extracted text, both times as R_Vina for the long
docking option.

**THE FILENAME SAYS 2019 AND THE CITATION SAYS 2020, AND THE CITATION WINS.**
Received 13 September 2019, published online 30 December 2019, and the paper's
own "Cite This" line reads `J. Chem. Inf. Model. 2020, 60, 204-211`. The
registry key is therefore `nguyen2020` while the local file is `nguyen2019.pdf`
-- the same online-versus-issue split [source:su2019] already records, and not
a discrepancy. The DOI was read from the file rather than reconstructed.

### koes2013 — Lessons Learned in Empirical Scoring with smina from the CSAR 2011 Benchmarking Exercise

<a id="koes2013"></a>

> D. R. Koes, M. P. Baumgartner & C. J. Camacho, 'Lessons Learned in Empirical Scoring with smina from the CSAR 2011 Benchmarking Exercise', J. Chem. Inf. Model. 2013, 53(8), 1893-1904.

| | |
| --- | --- |
| Identifier | [10.1021/ci300604z](https://doi.org/10.1021/ci300604z) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-09-03 |
| Local copy | `koes2013.pdf` (not checked) |

**Why it is not shipped.** **REGISTERED AHEAD OF THE ENGINE IT DESCRIBES.** smina is the planned second
docking engine AND second rescorer, and this is its methodology paper. Read
from its own first page: the authors, title, journal, volume, pages and DOI
above are the paper's own, and its abstract describes "smina, a version of
AutoDock Vina specially optimized to support high-throughput scoring and
user-specified custom scoring functions".

That sentence is why smina is the arm that would test whether `PoseRescorer`
is a real abstraction: it is both an engine and a rescorer, so one binary
exercises both seams.

It is also where `dkoes_scoring` comes from -- [source:quiroga2016] describes
it as selected by forward selection with weights fitted by linear regression
against the CSAR 2012 set, and compares Vinardo against it.

**THE SPIKE IS RUN, AND SMINA IS OBTAINABLE ON WINDOWS.** Measured 2026-09-07
against the conda-forge API rather than reasoned about:

    conda-forge/smina   latest 2020.12.10
    platforms           linux-64, linux-aarch64, linux-ppc64le,
                        osx-64, osx-arm64, WIN-64
    win-64 artifacts    3, newest smina-2020.12.10-he0c23c2_2.conda
                        0.4 MB, REBUILT 2025-07-15

**The upstream VERSION is pinned at 2020.12.10 and the FEEDSTOCK is live** --
build 2 was rebuilt in July 2025, five years after the release it packages. So
"unmaintained upstream" and "unobtainable" are different claims and only the
first is true. The sentence this replaces read "smina is Linux-first and ships
no official Windows binary"; that is still true of the SourceForge
distribution, whose `smina.static` is a Linux static build, and it is not true
of the platform as a whole.

**AN ARTIFACT EXISTING IS NOT A BINARY THAT RUNS**, which is the next thing to
measure and is deliberately not claimed here. This project already records
that a conda-forge PyTorch needed a missing MSVC-named OpenMP DLL before it
would import at all, and that a package's CHANNEL is a fact about the solve
rather than about the command that started it.

**THE BINARY RUNS, AND THE SPIKE IS DONE -- 2026-09-12, branch smina-spike.**
`smina 2020.12.10 conda-forge:b08c07c`, "Based on AutoDock Vina 1.1.2", runs
directly from `<env>\Library\bin\smina.exe` with no PATH change and docked
fentanyl into 5C1M in 3.6 s. What it established, in
`benchmarks/docking/smina_oracles.json`, `smina_seam_ledger.json` and
`smina_docking_power.json`:

    default vs Vina 1.2.7 vina     AGREE, max 0.004 kcal/mol over 9 poses
    vinardo vs Vina 1.2.7 vinardo  1.53-2.10 apart -- see quiroga2016
    same-seed re-dock              byte-identical
    --minimize vs Vina --local_only  different operations (0.126 A apart)
    docking power, 8 targets       no difference detectable at n = 8
    seam ledger                    2 held, 3 adapter workaround,
                                   3 interface change required

**`dkoes_scoring` IS this paper's function, and its number is not kcal/mol.**
smina's printed weights equal Table 3's docked-trained coefficients (vdw
-0.00990, ad4_solvation -0.04893, hydrogen_bond 0.15305, #torsions^2 -0.31726,
constant 2.46902) with every sign negated, and Table 3's footnote says they
"were trained against pK binding affinities". smina prints "(kcal/mol)" beside
it anyway. Its training set, per this paper, is CSAR-NRC HiQ 2010 (343
structures from Binding MOAD), with CSAR 2012 an independent test set "not
available when the scoring function was created"; [source:quiroga2016] names
both sets as training data. The sources disagree and this entry records both.

`assessed_not_shipped`: nothing in `src/` uses smina, by decision after the
spike -- it tests the abstraction and is not an independent second opinion.
Promote to `shipped` with a `used_by` if an engine ever lands.

### neudert2011 — DSX: A Knowledge-Based Scoring Function for the Assessment of Protein-Ligand Complexes

<a id="neudert2011"></a>

> G. Neudert & G. Klebe, 'DSX: A Knowledge-Based Scoring Function for the Assessment of Protein-Ligand Complexes', J. Chem. Inf. Model. 2011, 51(10), 2731-2745.

| | |
| --- | --- |
| Identifier | [10.1021/ci200274q](https://doi.org/10.1021/ci200274q) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-09-03 |
| Local copy | `neudert2011.pdf` (not checked) |

**Why it is not shipped.** **A CANDIDATE THAT DISPLACED THE ROADMAP'S NAMED ONE.** `docs/ROADMAP.md`
named X-Score as the rescoring candidate; this paper is the better fit and
the reasons are all read off first pages rather than reasoned about.

DSX is KNOWLEDGE-BASED -- "distance-dependent pair potentials, novel torsion
angle potentials, and newly defined solvent accessible surface-dependent
potentials" -- so it is a genuinely different family from Vina, where X-Score
is Vina's own ancestor ([source:quiroga2016] section 1: "Vina uses an
empirical scoring function which is inspired by the X-score function").

Its abstract states both a ranking claim and its availability: "DSX features
superior performance with respect to docking- and ranking power and runtime
requirements", and "The program is freely available to the scientific
community and can be downloaded from our Web site www.agklebe.de". X-Score by
contrast is distributed behind a licence agreement, a registration and a
server login, with a public release tested on "UNIX and LINUX" only.

**THE AVAILABILITY IS A 2011 STATEMENT AND NOT A 2026 MEASUREMENT. THE SPIKE
IS RUN, AND THE ANSWER IS NO.** Measured 2026-09-07:

    www.agklebe.de              302 -> agklebe.pharmazie.uni-marburg.de
    that homepage               200, 17 KB, still the Klebe group, and it
                                still LINKS to a Download-Bereich, a
                                Registrieren/Login area and DSX-Online
    /download/                  404
    /register/                  404
    /login                      404
    /drugscore  (DSX-Online)    404

**The group's site is alive and its navigation is a stale template**: every
endpoint it advertises for obtaining DSX is gone. Nor is it mirrored --
conda-forge has no `dsx`, `drugscorex` or `drugscore` package (404 on all
three) and a GitHub repository search returns **zero** results.

**THE IRONY IS WORTH RECORDING, because it is the same barrier twice.** DSX
displaced X-Score in this project's own reasoning partly on obtainability --
X-Score being "behind a licence agreement, a registration and a server login".
The Klebe site now advertises exactly a registration and a login, and behind
them serves 404s. The displacement was correct on the SCIENTIFIC argument,
which stands: DSX is knowledge-based and X-Score is Vina's ancestor.

So the 2011 sentence quoted above is a citation-level fact about the paper and
**must not be read as a 2026 statement about availability**. That distinction
is the whole reason this registry separates `citation` from
`citation_and_claim`.

Its introduction is also a clean statement of the decomposition this project
relies on, attributing it to Cheng et al.: docking power, ranking power and
scoring power are different abilities, and "high ranking power is rather
useless without high docking power".

`assessed_not_shipped`: nothing in `src/` uses DSX.

### mcnutt2021 — GNINA 1.0: molecular docking with deep learning

<a id="mcnutt2021"></a>

> A. T. McNutt, P. Francoeur, R. Aggarwal, T. Masuda, R. Meli, M. Ragoza, J. Sunseri & D. R. Koes, 'GNINA 1.0: molecular docking with deep learning', J. Cheminform. 2021, 13, 43.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-021-00522-2](https://doi.org/10.1186/s13321-021-00522-2) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-09-03 |
| Licence | CC BY 4.0 |
| Local copy | `mcnutt2021.pdf` (not checked) |

**Why it is not shipped.** **RECORDED WITH ITS OWN SCOPE, SO NOBODY LATER CITES IT AS A RANKING FIX.**
GNINA rescores poses with an ensemble of convolutional neural networks, which
makes it an obvious future `PoseRescorer` -- and the numbers its abstract
reports are DOCKING POWER, not ranking or scoring power:

    "Gnina, utilizing a CNN scoring function to rescore the output poses,
     outperforms AutoDock Vina scoring on redocking and cross-docking tasks
     when the binding pocket is defined (Top1 increases from 58% to 73% and
     from 27% to 37%, respectively)"

Top1 is the fraction of targets whose best-scored pose is within 2 A of the
crystal pose. This project's measured gap is RANKING, where [source:su2019]
puts Vina weak and where nothing above says GNINA helps.

It is also an ML model, so this project's own rule applies before any number
of ours is believed: ask the leakage question first, of the CNN's training
set against whatever it is evaluated on.

`assessed_not_shipped`. It is CC BY 4.0 and open access, and the software is
CUDA/Linux-oriented, which is a heavier dependency story than Vinardo's zero.

### ballester2010 — A machine learning approach to predicting protein-ligand binding affinity with applications to molecular docking

<a id="ballester2010"></a>

> P. J. Ballester & J. B. O. Mitchell, 'A machine learning approach to predicting protein-ligand binding affinity with applications to molecular docking', Bioinformatics 2010, 26(9), 1169-1175.

| | |
| --- | --- |
| Identifier | [10.1093/bioinformatics/btq112](https://doi.org/10.1093/bioinformatics/btq112) |
| Status | **not shipped** |
| Verification | citation |
| Verified | 2026-09-03 |
| Local copy | `ballester2010.pdf` (not checked) |

**Why it is not shipped.** RF-Score, a random-forest scoring function, recorded as a future rescoring
candidate from a third family (neither empirical nor knowledge-based).

**ITS OWN ABSTRACT NAMES THE LEAKAGE QUESTION.** "RF-Score is compared with
the state of the art on the demanding PDBbind benchmark", and PDBbind is
where CASF's core sets come from -- so evaluating RF-Score against CASF-2016
has a training-overlap question at least as sharp as Vinardo's, which
[source:quiroga2016] puts at 122 of the 195 PDBbind Core 2013 structures.

This project has been bitten by exactly this class once already (Delaney's
ESOL set sitting inside AqSolDB), so the rule is that the overlap is CHECKED
by identifier and reported before any score is quoted, never assumed absent.

`assessed_not_shipped`: nothing in `src/` uses RF-Score.

### pearson1963 — Hard and Soft Acids and Bases

<a id="pearson1963"></a>

> R. G. Pearson, 'Hard and Soft Acids and Bases', J. Am. Chem. Soc. 1963, 85(22), 3533-3539.

| | |
| --- | --- |
| Identifier | [10.1021/ja00905a001](https://doi.org/10.1021/ja00905a001) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-09 |
| Local copy | `pearson1963.pdf` (not checked) |
| Used by | `src/openchem/chem/lewis_adduct.py` |

**Why it is reference only.** THE PAPER HSAB COMES FROM, cited for the vocabulary and NOT as backing for
any number this project computes. `_hsab_line` reports an absolute hardness
difference and says in its own docstring that a single point on the eta axis
gets BH3/BF3 against CO backwards; nothing here licenses more than that.

**IT IS EMPHATICALLY NOT VALIDATION FOR AN AUTOMATIC ACID/BASE ASSIGNMENT.**
`resolve_roles` decides an ORIENTATION from structural admissibility and from
the Drago table's own published pairings, and describes itself that way. If
an assignment algorithm is ever built it needs its own validation corpus,
not a citation promoted to `citation_and_claim`.

Title, author and volume/issue/date read off p1.

### pearson1968 — Hard and soft acids and bases, HSAB, part 1: Fundamental principles

<a id="pearson1968"></a>

> R. G. Pearson, 'Hard and soft acids and bases, HSAB, part 1: Fundamental principles', J. Chem. Educ. 1968, 45(9), 581.

| | |
| --- | --- |
| Identifier | [10.1021/ed045p581](https://doi.org/10.1021/ed045p581) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-09 |
| Local copy | `pearson1968.pdf` (not checked) |
| Used by | `src/openchem/chem/lewis_adduct.py` |

**Why it is reference only.** The tutorial statement of the same principles as [source:pearson1963], kept
separate because it is the one a reader is most likely to be sent to. Same
scope: vocabulary, not a number.

Title, author and affiliation read off p1.

### hancock1996 — Hard and Soft Acid-Base Behavior in Aqueous Solution: Steric Effects Make Some Metal Ions Hard; A Quantitative Scale of Hardness-Softness for Acids and Bases

<a id="hancock1996"></a>

> R. D. Hancock & A. E. Martell, 'Hard and Soft Acid-Base Behavior in Aqueous Solution: Steric Effects Make Some Metal Ions Hard; A Quantitative Scale of Hardness-Softness for Acids and Bases', J. Chem. Educ. 1996, 73(7), 654.

| | |
| --- | --- |
| Identifier | [10.1021/ed073p654](https://doi.org/10.1021/ed073p654) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-09-09 |
| Local copy | `hancock1996.pdf` (not checked) |
| Used by | `src/openchem/chem/lewis_adduct.py` |

**Why it is reference only.** **ATTRIBUTION CORRECTED: HANCOCK & MARTELL, NOT PEARSON.** A review offered
this paper as Pearson's. It is not, and the correction is kept here rather
than quietly applied because the wrong attribution is the plausible one --
the subject is HSAB and Pearson is the name attached to that.

No text layer on any page; the citation was read at 350 dpi.

**WHAT IT SUPPORTS, PRECISELY.** Its central claim is that HSAB behaviour is
MEDIUM-DEPENDENT -- gas-phase stability ordering makes every metal ion look
hard and aqueous reverses it -- so `_hsab_line` must not present a
medium-free classification. That, and nothing about orientation selection.

Its eq (1) is `-dH = E_A E_B + C_A C_B`, the Drago relation this project
already ships as `lewis_parameters.json`; see [source:vogel_drago1996],
which is where those numbers were verified.

**AND IT IS THE STRONGEST ARGUMENT AGAINST PROMOTING ANY OF THE THREE.** Its
own opening states that HSAB "has remained qualitative and largely intuitive"
and that attempts at a general hardness-softness measure "have so far not
been successful". A citation saying the field is qualitative cannot back a
quantitative claim.

### ranasinghe2019 — Vertical valence ionization potential benchmarks from equation-of-motion coupled cluster theory and QTP functionals

<a id="ranasinghe2019"></a>

> D. S. Ranasinghe, J. T. Margraf, A. Perera & R. J. Bartlett, 'Vertical valence ionization potential benchmarks from equation-of-motion coupled cluster theory and QTP functionals', J. Chem. Phys. 2019, 150, 074108.

| | |
| --- | --- |
| Identifier | [10.1063/1.5084728](https://doi.org/10.1063/1.5084728) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `ranasinghe2019.pdf` (not checked) |
| Used by | `docs/explainers/reactivity.md`, `benchmarks/fukui_gate_4/PREREGISTRATION.md` |

WHAT IS CITED, from the supplementary workbook (`ranasinghe2019_si/`, Table S4): IP-EOM-CCSD/cc-pVTZ vertical ionization energies of pyrimidine (9.724, 10.530, 11.174, 11.372 eV) and pyrazine (9.709, 10.185, 11.443, 11.757, 13.730 eV) at MP2/def2-TZVP geometries, and Table S3's pyridine at the CGB set's geometry (9.627, 9.887, 10.311, 12.862 eV). It is NOT a CCSDT reference for the diazines: IP-EOM-CCSDT/cc-pVTZ was run for 41 molecules, mostly of the CGB set (Table S3), and neither diazine is in Table S3; the diazines are in the NIST set (Table S4), which has IP-EOM-CCSD only.

### psi42020 — PSI4 1.4: Open-source software for high-throughput quantum chemistry

<a id="psi42020"></a>

> D. G. A. Smith, L. A. Burns, A. C. Simmonett, R. M. Parrish, M. C. Schieber, R. Galvelis, P. Kraus, H. Kruse, R. Di Remigio, A. Alenaizan, A. M. James, S. Lehtola, J. P. Misiewicz, M. Scheurer, R. A. Shaw, J. B. Schriber, Y. Xie, Z. L. Glick, D. A. Sirianni, J. S. O'Brien, J. M. Waldrop, A. Kumar, E. G. Hohenstein, B. P. Pritchard, B. R. Brooks, H. F. Schaefer III, A. Yu. Sokolov, K. Patkowski, A. E. DePrince III, U. Bozkaya, R. A. King, F. A. Evangelista, J. M. Turney, T. D. Crawford & C. D. Sherrill, 'PSI4 1.4: Open-source software for high-throughput quantum chemistry', J. Chem. Phys. 2020, 152, 184108.

| | |
| --- | --- |
| Identifier | [10.1063/5.0006002](https://doi.org/10.1063/5.0006002) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-19 |
| Used by | `src/openchem/chem/psi4_engine.py` |

THE ENGINE THE PSI4 PROVIDER RUNS: a program this app calls, not a method it reimplements. The reference is the one Psi4 1.11 prints in the banner of every output (checked against the fixtures in `tests/fixtures/psi4/`, which are real
outputs); the paper itself was NOT read, so this entry makes no claim about a number. The functional definitions the engine relies on (B3LYP with VWN5 as `b3lyp5`, and so on) were checked against ORCA by running both, not taken from this paper
(`docs/PSI4_ENGINE_DESIGN.md`, `chem/psi4_engine.py`).

### bannwarth2021xtb — C. Bannwarth, E. Caldeweyher, S. Ehlert, A. Hansen, P. Pracht, J. Seibert, S. Spicher & S. Grimme, WIREs…

<a id="bannwarth2021xtb"></a>

> C. Bannwarth, E. Caldeweyher, S. Ehlert, A. Hansen, P. Pracht, J. Seibert, S. Spicher & S. Grimme, WIREs Comput. Mol. Sci. 2020, 11, e01493 (the reference xtb prints in its banner).

| | |
| --- | --- |
| Identifier | [10.1002/wcms.1493](https://doi.org/10.1002/wcms.1493) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-27 |
| Used by | `src/openchem/chem/xtb_engine.py` |

THE ENGINE THE XTB PROVIDER RUNS: a program this app calls, not a method it reimplements. The reference is the one xtb 6.7.1pre prints in the banner of every output (checked against the fixtures in `tests/fixtures/xtb/`, which are real outputs), so the entry
records only what the banner says (authors, journal, volume, year, DOI); the paper itself was NOT read, and this entry makes no claim about a number. The banner also names the GFN2-xTB and GFN1-xTB method papers, which are not registered because no method is reimplemented here.
Nothing about xtb's accuracy against ORCA or Psi4 has been measured (`docs/EXTERNAL_TOOL_CANDIDATES.md`).

### hunter1998 — Evaluated Gas Phase Basicities and Proton Affinities of Molecules: An Update

<a id="hunter1998"></a>

> E. P. L. Hunter & S. G. Lias, 'Evaluated Gas Phase Basicities and Proton Affinities of Molecules: An Update', J. Phys. Chem. Ref. Data 1998, 27, 413-656.

| | |
| --- | --- |
| Identifier | [10.1063/1.556018](https://doi.org/10.1063/1.556018) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `hunter1998_pa_gb.pdf` (not checked) |
| Used by | `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md` |

**Why it is reference only.** THE REFERENCE VALUES OF THE PROTON-AFFINITY BENCHMARK: the evaluation behind every NIST WebBook 'Proton affinity (review)' and 'Gas basicity' value. Read for three statements the benchmark's rule rests on: the uncertainty assigned to most molecules is about 8 kJ/mol (their Sec. 5.4), the scale is 'not yet well established' below propene (PA 751.6 kJ/mol; Sec. 5.5), and several protonation sites are tabulated separately (CO at C and at O). The DOI is the Crossref match; the PDF carries no printed DOI.

### moser2010 — Accurate Proton Affinity and Gas-Phase Basicity Values for Molecules Important in Biocatalysis

<a id="moser2010"></a>

> A. Moser, K. Range & D. M. York, 'Accurate Proton Affinity and Gas-Phase Basicity Values for Molecules Important in Biocatalysis', J. Phys. Chem. B 2010, 114, 13911-13921.

| | |
| --- | --- |
| Identifier | [10.1021/jp107450n](https://doi.org/10.1021/jp107450n) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Used by | `src/openchem/chem/proton_affinity.py`, `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md` |

### riplinger2013dlpno — An efficient and near linear scaling pair natural orbital based local coupled cluster method

<a id="riplinger2013dlpno"></a>

> C. Riplinger & F. Neese, 'An efficient and near linear scaling pair natural orbital based local coupled cluster method', J. Chem. Phys. 2013, 138, 034106.

| | |
| --- | --- |
| Identifier | [10.1063/1.4773581](https://doi.org/10.1063/1.4773581) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `riplinger2013_dlpno.pdf` (not checked) |
| Used by | `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md`, `benchmarks/bde/PREREGISTRATION.md` |

**Why it is reference only.** THE DLPNO-CCSD METHOD of the benchmark's secondary arm: default thresholds (TCutPNO 3.33e-7, TCutPairs 1e-4, TCutMKN 1e-3), more than 99.9% of the correlation energy recovered, and a mean absolute deviation of about 0.5 kcal/mol from canonical on a test set of medium-sized organic molecules.

### riplinger2013triples — Natural triple excitations in local coupled cluster calculations with pair natural orbitals

<a id="riplinger2013triples"></a>

> C. Riplinger, B. Sandhoefer, A. Hansen & F. Neese, 'Natural triple excitations in local coupled cluster calculations with pair natural orbitals', J. Chem. Phys. 2013, 139, 134101.

| | |
| --- | --- |
| Identifier | [10.1063/1.4821834](https://doi.org/10.1063/1.4821834) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `riplinger2013_triples.pdf` (not checked) |
| Used by | `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md`, `benchmarks/bde/PREREGISTRATION.md` |

**Why it is reference only.** THE DLPNO-(T) TRIPLES of the secondary arm: the default TCutTNO 1e-7, the statement that the triples correction can reach 4 kcal/mol, and the accuracy of the approximation against canonical (about 0.5 kcal/mol).

### goerigk2017 — A look at the density functional theory zoo with the advanced GMTKN55 database for general main group thermochemistry, kinetics and noncovalent interactions

<a id="goerigk2017"></a>

> L. Goerigk, A. Hansen, C. Bauer, S. Ehrlich, A. Najibi & S. Grimme, 'A look at the density functional theory zoo with the advanced GMTKN55 database for general main group thermochemistry, kinetics and noncovalent interactions', Phys. Chem. Chem. Phys. 2017, 19, 32184-32215.

| | |
| --- | --- |
| Identifier | [10.1039/c7cp04913g](https://doi.org/10.1039/c7cp04913g) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `goerigk2017.pdf` (not checked) |
| Used by | `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md` |

**Why it is reference only.** THE PA26 SET AND THE PER-FUNCTIONAL ERRORS FOR PROTON AFFINITIES (the SI, held as goerigk2017_si.pdf): 26 adiabatic proton affinities against W2-F12, W1-F12 and CCSD(T)/CBS references, zero-point-exclusive, def2-QZVP. M06-2X(-D3(0)) MAD 1.23 kcal/mol (checked against the page image of Table S89), B3LYP 2.28, PBE0 2.56, the double hybrids about 1. The SI's plain text layer interleaves neighbouring rows; the values used were read by word coordinates.

### zhao2008 — The M06 suite of density functionals for main group thermochemistry, thermochemical kinetics, noncovalent interactions, excited states, and transition elements: two new functionals and systematic testing of four M06-class functionals and 12 other functionals

<a id="zhao2008"></a>

> Y. Zhao & D. G. Truhlar, 'The M06 suite of density functionals for main group thermochemistry, thermochemical kinetics, noncovalent interactions, excited states, and transition elements: two new functionals and systematic testing of four M06-class functionals and 12 other functionals', Theor. Chem. Acc. 2008, 120, 215-241.

| | |
| --- | --- |
| Identifier | [10.1007/s00214-007-0310-x](https://doi.org/10.1007/s00214-007-0310-x) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `zhao2007.pdf` (not checked) |
| Used by | `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md`, `docs/BDE_DESIGN.md`, `benchmarks/bde/PREREGISTRATION.md` |

**Why it is reference only.** THE PA8 DATABASE ERRORS AGAINST EXPERIMENT (Table 4, read from the page image): eight small-molecule proton affinities, zero-point-exclusive; M06-2X MSE -0.19 and MUE 1.75 kcal/mol, B3LYP 0.18 and 1.02, PBE 0.04 and 1.35, HF 2.75 and 3.19. ALSO TABLE 5, THE ABDE4 DATABASE (read from the page image): four alkyl bond energies (R-CH3, R-OCH3; R = methyl, isopropyl), De not an enthalpy, 6-311+G(3df,2p) on B3LYP/6-31G(d) geometries; M06-2X MSE +0.27 and MUE 0.74 kcal/mol, M05-2X -0.18 and 0.61, B3LYP -8.62 and 8.62.

### curtiss2005 — Assessment of Gaussian-3 and density-functional theories on the G3/05 test set of experimental energies

<a id="curtiss2005"></a>

> L. A. Curtiss, P. C. Redfern & K. Raghavachari, 'Assessment of Gaussian-3 and density-functional theories on the G3/05 test set of experimental energies', J. Chem. Phys. 2005, 123, 124107.

| | |
| --- | --- |
| Identifier | [10.1063/1.2039080](https://doi.org/10.1063/1.2039080) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `curtiss2005.pdf` (not checked) |
| Used by | `docs/PROTON_AFFINITY_DESIGN.md`, `benchmarks/proton_affinity/PREREGISTRATION.md` |

**Why it is reference only.** THE G3/05 PROTON-AFFINITY ERRORS AGAINST EXPERIMENT (Table IV, read from the page image): ten proton affinities, mean absolute deviation G3 1.14, G3X 1.04 and B3LYP 1.39 kcal/mol (B3LYP single points 6-311+G(3df,2p) at MP2/6-31G* geometries with scaled HF zero-point energies).

### blanksby2003 — Bond Dissociation Energies of Organic Molecules

<a id="blanksby2003"></a>

> S. J. Blanksby & G. B. Ellison, 'Bond Dissociation Energies of Organic Molecules', Acc. Chem. Res. 2003, 36, 255-263.

| | |
| --- | --- |
| Identifier | [10.1021/ar020230d](https://doi.org/10.1021/ar020230d) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `blanksby2003.pdf` (not checked) |
| Used by | `src/openchem/chem/bond_dissociation.py`, `docs/explainers/thermochemistry.md`, `docs/BDE_DESIGN.md`, `benchmarks/bde/PREREGISTRATION.md` |

### vo2022 — Calculating bond dissociation energies of X-H (X = C, N, O, S) bonds of aromatic systems via density functional theory: a detailed comparison of methods

<a id="vo2022"></a>

> N. Q. Trung, A. Mechler, N. T. Hoa & Q. V. Vo, 'Calculating bond dissociation energies of X-H (X = C, N, O, S) bonds of aromatic systems via density functional theory: a detailed comparison of methods', R. Soc. Open Sci. 2022, 9, 220177.

| | |
| --- | --- |
| Identifier | [10.1098/rsos.220177](https://doi.org/10.1098/rsos.220177) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `vo2022_xh_bde.pdf` (not checked) |
| Used by | `docs/BDE_DESIGN.md`, `benchmarks/bde/PREREGISTRATION.md` |

**Why it is reference only.** M06-2X'S ERROR ON X-H BOND DISSOCIATION ENTHALPIES AGAINST EXPERIMENT (text of Sec. 3 and Table 5): aromatic X-H, 6-311+G(3df,2p) on B3LYP/6-31G(d) geometries; M06-2X MUE 1.3 (C-H, max 3.2), 1.2 (N-H, max 2.9), 1.2 to 1.4 (O-H, max 3.2 to 3.4), 1.1 (S-H, max 5.4); average MUE 1.2 and MaxAE 3.7 kcal/mol.

### stjohn2020 — Prediction of organic homolytic bond dissociation enthalpies at near chemical accuracy with sub-second computational cost

<a id="stjohn2020"></a>

> P. C. St. John, Y. Guan, Y. Kim, S. Kim & R. S. Paton, 'Prediction of organic homolytic bond dissociation enthalpies at near chemical accuracy with sub-second computational cost', Nat. Commun. 2020, 11, 2328.

| | |
| --- | --- |
| Identifier | [10.1038/s41467-020-16201-z](https://doi.org/10.1038/s41467-020-16201-z) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `stjohn2020_bde_db.pdf` (not checked) |
| Used by | `docs/explainers/thermochemistry.md`, `docs/BDE_DESIGN.md`, `benchmarks/bde/PREREGISTRATION.md` |

**Why it is reference only.** THE CLOSEST PUBLISHED MATCH TO THE BDE BENCHMARK'S PROTOCOL: gas-phase enthalpies at 298 K and 1 atm with unscaled ZPE and thermal corrections after a conformer search; against 368 experimental iBond bond enthalpies M06-2X/def2-TZVP has an MAE of about 2.1 kcal/mol (Fig. 1a, text layer), equal to DLPNO-CCSD(T)/cc-pVTZ and better than B3LYP-D3 and wB97X-D; about 2.5 kcal/mol for large molecules outside the training set.

### mardirossian2017 — Thirty years of density functional theory in computational chemistry: an overview and extensive assessment of 200 density functionals

<a id="mardirossian2017"></a>

> N. Mardirossian & M. Head-Gordon, 'Thirty years of density functional theory in computational chemistry: an overview and extensive assessment of 200 density functionals', Mol. Phys. 2017, 115, 2315-2372.

| | |
| --- | --- |
| Identifier | [10.1080/00268976.2017.1333644](https://doi.org/10.1080/00268976.2017.1333644) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `mardirossian2017_mgcdb84.pdf` (not checked) |
| Used by | `docs/explainers/thermochemistry.md`, `docs/BDE_DESIGN.md`, `benchmarks/bde/PREREGISTRATION.md` |

**Why it is reference only.** PER-SET ERRORS OF 200 FUNCTIONALS (the SI file MADValues.csv, against CCSD(T)/CBS-type references): M06-2X MAD 1.83 kcal/mol on BDE99nonMR and 2.50 on HAT707nonMR, 6.32 and 5.08 on the multireference sets BDE99MR and HAT707MR; B3LYP 3.19 and 3.08 on the non-multireference sets.

### genheden2022paroutes — PaRoutes: towards a framework for benchmarking retrosynthesis route predictions

<a id="genheden2022paroutes"></a>

> S. Genheden & E. Bjerrum, 'PaRoutes: towards a framework for benchmarking retrosynthesis route predictions', Digital Discovery 2022, 1, 527-539.

| | |
| --- | --- |
| Identifier | [10.1039/D2DD00015F](https://doi.org/10.1039/D2DD00015F) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Local copy | `genheden2022_paroutes.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md`, `benchmarks/synthesis/PREREGISTRATION.md` |

**Why it is reference only.** THE ROUTE-PREDICTION BENCHMARK THE SYNTHESIS SPIKE'S QUALITY PROTOCOL IS BUILT ON: two sets of 10,000 USPTO reference routes (set-n1, set-n5; at most 10 reactions; no route's leaf is another's intermediate) with the reference routes' leaves as the stock; AiZynthFinder MCTS with the benchmark's own one-step model (reference reactions excluded), 500 iterations, no time limit: set-n1 9,714 of 10,000 targets solved, top-1 / top-5 / top-10 route accuracy 0.20 / 0.55 / 0.61 by tree edit distance, set-n5 9,676 solved and 0.09 / 0.34 / 0.42; about 45% of targets have a shorter top-1 route than the reference and the leaf overlap is 0.63 to 0.68. States that a one-step model trained on the whole USPTO set, reference reactions included, is biased ("literature-lookup"). Numbers read from the text layer of Tables 1 and 2; the page images were not checked.

### genheden2020aizynthfinder — AiZynthFinder: a fast, robust and flexible open-source software for retrosynthetic planning

<a id="genheden2020aizynthfinder"></a>

> S. Genheden, A. Thakkar, V. Chadimova, J.-L. Reymond, O. Engkvist & E. Bjerrum, 'AiZynthFinder: a fast, robust and flexible open-source software for retrosynthetic planning', J. Cheminform. 2020, 12, 70.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-020-00472-1](https://doi.org/10.1186/s13321-020-00472-1) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** THE PLANNER'S OWN PUBLISHED RESULT AND ITS WARNINGS (read from the open-access full text, PMC7672904): on 100 random ChEMBL compounds with the ZINC-subset stock and the then USPTO policy, AiZynthFinder found a route for 55 and ASKCOS for 62 (47 in common, 30 neither), average search 38.7 s and first solution 7.1 s; the stock, the template library and the target's complexity decide whether a route is found; the route score 'was designed to support the tree search and is rather indiscriminate with regard to the quality of the route'. No reference-route comparison, no feasibility check of the 55 routes and no random seed are reported. The training data it cites is Lowe's USPTO extraction. Author list from the PMC record.

### torrenperaire2024 — Models Matter: the impact of single-step retrosynthesis on synthesis planning

<a id="torrenperaire2024"></a>

> P. Torren-Peraire, A. K. Hassen, S. Genheden, J. Verhoeven, D.-A. Clevert, M. Preuss & I. V. Tetko, 'Models Matter: the impact of single-step retrosynthesis on synthesis planning', Digital Discovery 2024, 3, 558-572.

| | |
| --- | --- |
| Identifier | [10.1039/D3DD00252G](https://doi.org/10.1039/D3DD00252G) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-20 |
| Licence | CC BY 3.0 |
| Local copy | `torrenperaire2024_models_matter.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md`, `benchmarks/synthesis/RESULT.md` |

**Why it is reference only.** THE ONLY PUBLISHED NUMBER FOR AiZynthFinder ON PaRoutes SET-N1 WITH A MODEL THAT EXCLUDES THE REFERENCE ROUTES: AiZynthFinder (template model trained on USPTO-PaRoutes-1M) recovers the gold-standard route for 23.7% of targets at top-1 and 60.7% at top-10 (61.8% at top-50), checked in the main text and in the supporting information Table S7 (top-3 48.5, top-5 56.5), with 200 iterations, the top 50 reactions added at every iteration and an 8-hour limit; the same paper reports success rates of at least 91% for every model and no relationship between success rate and route accuracy. The supporting information (torrenperaire2024_models_matter_si.pdf) was read for Table S7 only. The authors, journal, volume, pages and DOI were checked against the paper's own first page and Crossref. Only the open-access full text and its supporting information were read; the paper's own definition of 'route accuracy' is the PaRoutes one (the reference found among the first n routes), not restated.

### maziarz2025syntheseus — Re-evaluating retrosynthesis algorithms with Syntheseus

<a id="maziarz2025syntheseus"></a>

> K. Maziarz, A. Tripp, G. Liu et al., 'Re-evaluating retrosynthesis algorithms with Syntheseus', Faraday Discussions 2025, 256.

| | |
| --- | --- |
| Identifier | [10.1039/D4FD00093E](https://doi.org/10.1039/D4FD00093E) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-20 |
| Local copy | `maziarz2025_syntheseus.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** THE NEXT CANDIDATE PLANNER AND EVALUATION FRAMEWORK, NOT USED: a benchmarking library for single-step models and multi-step planners that argues inconsistent comparisons have hidden weaknesses. Read for its best-practice list (the leakage pitfall S5 on atom mapping and the dataset-selection pitfall S6, which warns against unrealistic assumptions on pre-training data) and its abstract; the experiments were not read in full. The arXiv version (2310.19796) is the same text with the supporting information inside.

### saigiridharan2024aizynthfinder4 — AiZynthFinder 4.0: developments based on learnings from 3 years of industrial application

<a id="saigiridharan2024aizynthfinder4"></a>

> L. Saigiridharan, A. K. Hassen, H. Lai, P. Torren-Peraire, O. Engkvist & S. Genheden, 'AiZynthFinder 4.0: developments based on learnings from 3 years of industrial application', J. Cheminform. 2024, 16, 57.

| | |
| --- | --- |
| Identifier | [10.1186/s13321-024-00860-x](https://doi.org/10.1186/s13321-024-00860-x) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-20 |
| Licence | CC BY 4.0 |
| Local copy | `saigiridharan2024_aizynthfinder4.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** THE VERSION OF THE PLANNER THE SPIKE INSTALLED (4.4.1 is the later release): the paper describes the filter policy, support for any one-step model, the scoring framework (the default scorer rests on tree depth and the fraction of starting material in stock; Badowski's route cost is one alternative) and a large-scale analysis in which the number of routes found is above 100 for every target set while solved routes are fewer than 100. The authors, journal, volume and article number were checked against the paper's own first page. The run-time defaults the benchmark depends on (routes returned: at least 5 and at most 25 unless all solved routes are requested) were read from the installed package's source, not from this paper. The supporting information (saigiridharan2024_aizynthfinder4_si.docx) was not opened.

### li2024retrobleu — Retro-BLEU: quantifying chemical plausibility of retrosynthesis routes through reaction template sequence analysis

<a id="li2024retrobleu"></a>

> J. Li, L. Fang & J.-G. Lou, 'Retro-BLEU: quantifying chemical plausibility of retrosynthesis routes through reaction template sequence analysis', Digital Discovery 2024, 3, 482-490.

| | |
| --- | --- |
| Identifier | [10.1039/D3DD00219E](https://doi.org/10.1039/D3DD00219E) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-20 |
| Licence | CC BY 3.0 |
| Local copy | `li2024_retro_bleu.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** A POSSIBLE SOFTER ROUTE-AGREEMENT MEASURE, NOT USED: adapts BLEU to a route's sequence of reaction templates, evaluated on routes from PaRoutes made with AiZynthFinder and Retro*. Only the abstract and the evaluation set-up were read. The authors, journal, volume and pages were checked against the paper's own first page; the DOI is the one the publisher's page carries.

### hanson2018cip_suite — New stereochemical descriptors for the validation of structures proposed for assignments of absolute configuration: the CIP Validation Suite

<a id="hanson2018cip_suite"></a>

> R. M. Hanson, P. A. Mayfield, J. M. Swanson & S. J. B. Brown, 'New stereochemical descriptors for the validation of structures proposed for assignments of absolute configuration: the CIP Validation Suite', J. Chem. Inf. Model. 2018, 58(9), 1755-1763.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.8b00324](https://doi.org/10.1021/acs.jcim.8b00324) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Used by | `benchmarks/naming/CIP_VALIDATION_SUITE.md`, `docs/NAMING_LIMITATIONS_PLAN.md`, `tools/naming_cip_suite_probe.py`, `tests/test_naming_cip_suite_probe.py` |

**Why it is reference only.** THE CIP VALIDATION SUITE oracle inventory in benchmarks/naming: second stereo oracle beside the Blue Book; suite files live on the maintainer machine, not in git.

### genheden2021ted — Clustering of synthetic routes using tree edit distance

<a id="genheden2021ted"></a>

> S. Genheden, O. Engkvist & E. Bjerrum, 'Clustering of synthetic routes using tree edit distance', J. Chem. Inf. Model. 2021, 61, 3899-3907.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.1c00232](https://doi.org/10.1021/acs.jcim.1c00232) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-20 |
| Local copy | `genheden2021_ted_clustering.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md`, `benchmarks/synthesis/RESULT.md` |

**Why it is reference only.** THE ROUTE-SIMILARITY MEASURE PaRoutes SCORES WITH: a tree edit distance between two routes using molecule and reaction fingerprint similarity. The DOI was confirmed through the registered supporting-information record (10.1021/acs.jcim.1c00232.s002) and the ChemRxiv preprint; the authors, volume and pages were checked against the paper's own first page. That the PaRoutes top-n scripts count a reference as found only when this distance is below 1e-6 is from the PaRoutes repository's analysis/route_quality.py (read 2026-10-20), not from this paper.

### morgunov2025retrocast — Procrustean Bed for AI-Driven Retrosynthesis: A Unified Framework for Reproducible Evaluation

<a id="morgunov2025retrocast"></a>

> A. Morgunov & V. S. Batista, 'Procrustean Bed for AI-Driven Retrosynthesis: A Unified Framework for Reproducible Evaluation', arXiv:2512.07079 (2025), preprint.

| | |
| --- | --- |
| Identifier | [10.48550/arXiv.2512.07079](https://doi.org/10.48550/arXiv.2512.07079) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-20 |
| Local copy | `morgunov2025_retrocast.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** A PREPRINT (not peer reviewed). Two statements were checked against its text: that PaRoutes showed models with over 97% stock-termination rate reproducing the ground-truth route with only 35 to 50% top-10 accuracy (the range our measured 0.373 falls in, though the figure is the authors' summary of other work and its sources were not traced), and that rank-dependent metrics such as top-K depend on which population of outputs is ranked (they filter for structure and stock before ranking). It also proposes that the whole PaRoutes n1 and n5 sets be excluded from any training corpus. The 'complexity cliff' claim was read in the abstract only.

### guo2026routeevaluation — Bridging Chemists and AI: An Expert-Augmented Framework for Interpretable Route Evaluation

<a id="guo2026routeevaluation"></a>

> Y. Guo, M. Kabeshov, T. H. D. Le, S. Genheden, M. V. Mijangos, V. Voinarvoska, G. Bergonzini, O. Engkvist & S. Kaski, 'Bridging Chemists and AI: An Expert-Augmented Framework for Interpretable Route Evaluation', arXiv:2605.29108 (2026), preprint.

| | |
| --- | --- |
| Identifier | [10.48550/arXiv.2605.29108](https://doi.org/10.48550/arXiv.2605.29108) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-20 |
| Local copy | `guo2026_route_evaluation.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** A PREPRINT (not peer reviewed). Argues data-driven route evaluators lean on patent routes as proxies for expert-validated routes, and trains a route scorer on tree edit distances fine-tuned with expert chemists' ratings. Only the abstract and introduction were read; its numbers were not checked.

### armstrong2026synthex — Strategy-first synthesis planning for complex natural products

<a id="armstrong2026synthex"></a>

> D. Armstrong, X.-V. Nguyen, O. Susanu et al., 'Strategy-first synthesis planning for complex natural products', arXiv:2608.07454 (2026), preprint.

| | |
| --- | --- |
| Identifier | [10.48550/arXiv.2608.07454](https://doi.org/10.48550/arXiv.2608.07454) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-20 |
| Local copy | `armstrong2026_synthex.pdf` (not checked) |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md` |

**Why it is reference only.** A PREPRINT (not peer reviewed). Its own statement about AiZynthFinder as a baseline was checked in the text: on 1,098 natural products from the authors' NP set, with a depth limit of 25 and 30 minutes per target, AiZynthFinder solved 13.8% (151 of 1,098), and 80% of structurally undemanding targets. It also says that patent-derived benchmarks (USPTO-190, PaRoutes, Pistachio-Hard) are close to saturated. These are the authors' claims about their own comparison and were not reproduced; the rest was not read in full. Relevant to the limits of what a USPTO-trained planner can say about complex targets, not to the PaRoutes result.

### ruscic2004 — Introduction to Active Thermochemical Tables: Several 'Key' Enthalpies of Formation Revisited

<a id="ruscic2004"></a>

> B. Ruscic, R. E. Pinzon, M. L. Morton, G. von Laszevski, S. J. Bittner, S. G. Nijsure, K. A. Amin, M. Minkoff & A. F. Wagner, 'Introduction to Active Thermochemical Tables: Several 'Key' Enthalpies of Formation Revisited', J. Phys. Chem. A 2004, 108, 9979-9997.

| | |
| --- | --- |
| Identifier | [10.1021/jp047912y](https://doi.org/10.1021/jp047912y) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-22 |
| Local copy | `ruscic2004.pdf` (not checked) |
| Used by | `benchmarks/restart_v2/PREREGISTRATION.md` |

**Why it is reference only.** THE METHOD BEHIND THE HELD-OUT REFERENCES: the thermochemical-network approach by which ATcT enthalpies of formation, and so the held-out bond enthalpies, are obtained, and the statement of its uncertainties. Cited for what the numbers are; the arm uses the tables, not this paper's values.

### ruscic2015 — Active Thermochemical Tables: Sequential Bond Dissociation Enthalpies of Methane, Ethane, and Methanol and the Related Thermochemistry

<a id="ruscic2015"></a>

> B. Ruscic, 'Active Thermochemical Tables: Sequential Bond Dissociation Enthalpies of Methane, Ethane, and Methanol and the Related Thermochemistry', J. Phys. Chem. A 2015, 119, 7810-7837.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpca.5b01346](https://doi.org/10.1021/acs.jpca.5b01346) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-22 |
| Local copy | `ruscic2015.pdf` (not checked) |
| Used by | `benchmarks/restart_v2/PREREGISTRATION.md`, `benchmarks/restart_v2/second_column.py` |

**Why it is reference only.** THE ATcT BOND ENTHALPIES OF THE METHANE, ETHANE AND METHANOL SYSTEMS, in print: the second reference column the held-out arm's preregistration asks for where the first run's bonds overlap, and a check on how a bond enthalpy is formed from enthalpies of formation. Read by table for the six first-run bonds of the methane, ethane and methanol systems (`benchmarks/restart_v2/second_column.py`): they agree with the ATcT 1.228 values the held-out references come from to within 0.24 kcal/mol, the ethane C-H (version 1.122 lower by 0.24) the largest.

### seetula2003 — Kinetics of the R + HBr = RH + Br (R = CH2Br, CHBrCl or CCl3) equilibrium. Thermochemistry of the CH2Br and CHBrCl radicals

<a id="seetula2003"></a>

> J. A. Seetula, 'Kinetics of the R + HBr = RH + Br (R = CH2Br, CHBrCl or CCl3) equilibrium. Thermochemistry of the CH2Br and CHBrCl radicals', Phys. Chem. Chem. Phys. 5, 849-855 (2003).

| | |
| --- | --- |
| Identifier | [10.1039/b210787m](https://doi.org/10.1039/b210787m) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `seetula2003_CH2Br_CHBrCl.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md` |

**Why it is reference only.** A BROMINE REFERENCE FOR THE REPORTED-ONLY ARM C-Br (decision D5 of the restart-v3 preregistration, taken 2026-10-27; it decides nothing, because the R + HBr kinetics method is disputed, see leplat2013, and a coupled-cluster calculation, andress2026, puts these bonds 2 to 7 kJ/mol lower): the paper reports the C-H bond energies of bromomethane (427.2 +- 2.4 kJ/mol) and bromochloromethane (406.0 +- 2.4) and the formation enthalpies of CH2Br (171.1 +- 2.7) and CHBrCl (143 +- 6), all from one laboratory's second-law kinetics, not an evaluated value. The four numbers were read from the PDF's text; the extraction drops minus signs, so no signed enthalpy is taken from it.

### seetula2008 — Kinetics of the R + HBr = RH + Br (CH3CHBr, CHBr2 or CDBr2) equilibrium. Thermochemistry of the CH3CHBr and CHBr2 radicals

<a id="seetula2008"></a>

> J. A. Seetula & A. J. Eskola, 'Kinetics of the R + HBr = RH + Br (CH3CHBr, CHBr2 or CDBr2) equilibrium. Thermochemistry of the CH3CHBr and CHBr2 radicals', Chemical Physics 351, 141-146 (2008).

| | |
| --- | --- |
| Identifier | [10.1016/j.chemphys.2008.04.008](https://doi.org/10.1016/j.chemphys.2008.04.008) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `seetula2008_CHBr2_CH3CHBr.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md` |

**Why it is reference only.** A BROMINE REFERENCE FOR THE REPORTED-ONLY ARM C-Br (decision D5 of the restart-v3 preregistration, taken 2026-10-27; it decides nothing: the bromoethane value sits about 2 kcal/mol above the other determinations in Luo's Table 3.5, and the R + HBr method is disputed, see leplat2013): the paper reports the alpha C-H bond energies of bromoethane (415.0 +- 2.7 kJ/mol) and dibromomethane (412.6 +- 2.7) and the formation enthalpies of CH3CHBr (133.4 +- 3.4) and CHBr2 (199.1 +- 2.7), and compares the CHBr2 value with three theoretical studies (196.9 to 201.3) and a fourth that is lower (191.7). It supersedes the same author's 2000 ab initio estimate for CHBr2. One laboratory's second-law kinetics, not an evaluated value.

### seetula2000 — Ab initio study of the transition states for determining the enthalpies of formation of alkyl and halogenated alkyl free radicals

<a id="seetula2000"></a>

> J. A. Seetula, 'Ab initio study of the transition states for determining the enthalpies of formation of alkyl and halogenated alkyl free radicals', Phys. Chem. Chem. Phys. 2, 3807-3812 (2000).

| | |
| --- | --- |
| Identifier | [10.1039/b001350l](https://doi.org/10.1039/b001350l) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-27 |
| Local copy | `seetula2000_abinitio_TS.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md` |

**Why it is reference only.** WHY TRIBROMOMETHYL HAS NO USABLE REFERENCE VALUE: this is the only source found for a CBr3 formation enthalpy, an ab initio estimate (195 +- 5 kJ/mol, plus 2.4 for the method) whose uncertainty fails the 1.0 kcal/mol rule for a deciding bond, and the paper itself warns that values for radicals with several bromine atoms are of low accuracy. Its CHBr2 estimate (180 +- 5) was superseded by the 2008 paper.

### nicovich1992 — Temperature-dependent kinetics studies of the reactions Br(2P3/2) + H2S = SH + HBr and Br(2P3/2) + CH3SH = CH3S + HBr. Heats of formation of SH and CH3S radicals

<a id="nicovich1992"></a>

> J. M. Nicovich, K. D. Kreutter, C. A. van Dijk & P. H. Wine, 'Temperature-dependent kinetics studies of the reactions Br(2P3/2) + H2S = SH + HBr and Br(2P3/2) + CH3SH = CH3S + HBr. Heats of formation of SH and CH3S radicals', J. Phys. Chem. 96, 2518-2528 (1992).

| | |
| --- | --- |
| Identifier | [10.1021/j100185a025](https://doi.org/10.1021/j100185a025) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `nicovich1992.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** THE METHANETHIOL S-H VALUE THE FIRST RUN USED, AND THE ANCHOR THE S-H ARM SHARES WITH IT: Table IX gives D(CH3S-H) = 87.35 +- 0.58 kcal/mol at 298 K (85.96 +- 0.68 at 0 K; 2 sigma), from second- and third-law analyses of the Br + CH3SH equilibrium, and the CH3S formation enthalpy 29.78 +- 0.44 kcal/mol. Ervin 2015 takes the same kinetics value as one of two routes to the CH3SH anchor of its acidity network, so the ethanethiol and propanethiol S-H references of Arm D are not independent of it.

### chiang2004 — Experimental and quantum-chemical studies on photoionization and dissociative photoionization of CH2Br2

<a id="chiang2004"></a>

> S.-Y. Chiang, Y.-S. Fang, K. Sankaran & Y.-P. Lee, 'Experimental and quantum-chemical studies on photoionization and dissociative photoionization of CH2Br2', J. Chem. Phys. 120, 3270-3276 (2004).

| | |
| --- | --- |
| Identifier | [10.1063/1.1641010](https://doi.org/10.1063/1.1641010) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `chiang2004.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** WHY IT IS NOT A REFERENCE: it measures the CH2Br+ appearance energy from CH2Br2 (11.22 eV) and the adiabatic ionization energy of CH2Br2 (10.25 eV), which give ion enthalpies, not a bond energy of a neutral radical. Its Table IV does list the radicals' formation enthalpies it compares with (CH2Br 40.4 +- 1.0 and CHBr2 45.0 +- 2.2 kcal/mol, taken from an earlier reference), which are context for the bromine arm and not new data.

### leplat2013 — Reinvestigation of the elementary chemical kinetics of the reaction C2H5 + HBr (HI) = C2H6 + Br (I) in the range 293-623 K and its implication on the thermochemical parameters of C2H5 free radical

<a id="leplat2013"></a>

> N. Leplat, A. Wokaun & M. J. Rossi, 'Reinvestigation of the elementary chemical kinetics of the reaction C2H5 + HBr (HI) = C2H6 + Br (I) in the range 293-623 K and its implication on the thermochemical parameters of C2H5 free radical', J. Phys. Chem. A 117, 11383-11402 (2013).

| | |
| --- | --- |
| Identifier | [10.1021/jp403761r](https://doi.org/10.1021/jp403761r) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `leplat2013.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** WHY THE BROMINE ARM IS REPORTED ONLY: the paper shows that the R + HBr equilibrium method behind the bromine C-H values is itself disputed. Two sets of kinetics disagree (high rates with a negative activation energy, which include Seetula's, against low rates with a positive one, which include this paper's), giving C2H5 formation enthalpies of 120.7 (Seetula) against 117.3 +- 3.1 kJ/mol (third law, this paper); its own second-law treatment gives an entropy 19.9 J/K/mol below the accepted value, so the authors distrust second-law results here. It tests ethyl only, not a bromoalkyl radical.

### ervin2015 — Anchoring the gas-phase acidity scale from hydrogen sulfide to pyrrole. Experimental bond dissociation energies of nitromethane, ethanethiol, and cyclopentadiene

<a id="ervin2015"></a>

> K. M. Ervin, A. A. Nickel, J. G. Lanorio & S. B. Ghale, 'Anchoring the gas-phase acidity scale from hydrogen sulfide to pyrrole. Experimental bond dissociation energies of nitromethane, ethanethiol, and cyclopentadiene', J. Phys. Chem. A (Just Accepted manuscript, 29 December 2014).

| | |
| --- | --- |
| Identifier | [10.1021/jp510137g](https://doi.org/10.1021/jp510137g) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `ervin2015.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md`, `tests/test_restart_v3_references.py` |

**Why it is reference only.** THE S-H REFERENCE OF ARM D: D298(C2H5S-H) = 364.7 +- 2.2 kJ/mol (87.16 +- 0.53 kcal/mol, about the 95% level), from the paper's re-anchored gas-phase acidity network (anchors H2S, CH3SH and pyrrole) and the C2H5S electron affinity of Moran and Ellison; its Table 3 also holds the absolute acidities of 1- and 2-propanethiol and tert-butanethiol, which with Janousek's electron affinities give three more S-H references (derived in benchmarks/restart_v3/references.json and recomputed by tests/test_restart_v3_references.py; the thermal correction for them is borrowed from ethanethiol, which the paper does not publish for them). The copy held is the Just Accepted manuscript, whose abstract numbers are the ones the published article carries; the SI (ervin2015_SI.pdf) holds the DFT thermal-correction details for the paper's own species only.

### eyet2009 — Anchoring the gas-phase acidity scale: From formic acid to methanethiol

<a id="eyet2009"></a>

> N. Eyet, S. M. Villano & V. M. Bierbaum, 'Anchoring the gas-phase acidity scale: From formic acid to methanethiol', Int. J. Mass Spectrom. 283, 26-29 (2009).

| | |
| --- | --- |
| Identifier | [10.1016/j.ijms.2009.01.001](https://doi.org/10.1016/j.ijms.2009.01.001) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `eyet2009.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** A CHECK ON THE THIOL ACIDITIES, SUPERSEDED BY ERVIN 2015: Table 1 gives gas-phase acidities of methane-, ethane-, 1- and 2-propane- and tert-butanethiol to +-0.5 kcal/mol (ethanethiol acidH298 356.0), which agree with Ervin's re-anchored values within error (1489.5 against 1487.6 +- 1.8 kJ/mol). Its supplementary data (Appendix A of the article) could not be fetched.

### janousek1980 — Electron photodetachment from mercaptyl anions (RS-). Electron affinities of mercaptyl radicals and the S-H bond strength in mercaptans

<a id="janousek1980"></a>

> B. K. Janousek, K. J. Reed & J. I. Brauman, 'Electron photodetachment from mercaptyl anions (RS-). Electron affinities of mercaptyl radicals and the S-H bond strength in mercaptans', J. Am. Chem. Soc. 102, 3125-3129 (1980).

| | |
| --- | --- |
| Identifier | [10.1021/ja00529a040](https://doi.org/10.1021/ja00529a040) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `janousek1980.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md`, `tests/test_restart_v3_references.py` |

**Why it is reference only.** THE ELECTRON AFFINITIES BEHIND THE PROPANETHIOL S-H REFERENCES: EA(C2H5S) = 1.953 +- 0.006, EA(n-C3H7S) = 2.00 +- 0.02, EA(i-C3H7S) = 2.02 +- 0.02 and EA(t-C4H9S) = 2.07 +- 0.02 eV by laser photodetachment of the mercaptyl anions. Its own S-H bond strengths (88.6, 88.7 and 88.4 +- 2 kcal/mol) rest on older bracketed acidities and are superseded by the re-anchored ones of Ervin 2015.

### moran1988 — Photoelectron spectroscopy of sulfur ions

<a id="moran1988"></a>

> S. Moran & G. B. Ellison, 'Photoelectron spectroscopy of sulfur ions', J. Phys. Chem. 92, 1794-1803 (1988).

| | |
| --- | --- |
| Identifier | [10.1021/j100318a021](https://doi.org/10.1021/j100318a021) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `moran1988.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** THE ETHANETHIOL ELECTRON AFFINITY ERVIN USED: EA(CH3CH2S) = 1.947 +- 0.013 eV (final value, Table VIII), also EA(CH3S) 1.873 +- 0.011. The paper has no propylthiyl radical, so the propanethiol references take their electron affinities from Janousek 1980. Its own S-H value for ethanethiol (88.9 +- 2 kcal/mol) rests on a bracketed acidity and is superseded.

### borgesdossantos2002 — S-H bond dissociation enthalpies in thiophenols: A time-resolved photoacoustic calorimetry and quantum chemistry study

<a id="borgesdossantos2002"></a>

> R. M. Borges dos Santos, V. S. F. Muralha, C. F. Correia, R. C. Guedes, B. J. Costa Cabral & J. A. Martinho Simoes, 'S-H bond dissociation enthalpies in thiophenols: A time-resolved photoacoustic calorimetry and quantum chemistry study', J. Phys. Chem. A 106, 9883-9889 (2002).

| | |
| --- | --- |
| Identifier | [10.1021/jp025677i](https://doi.org/10.1021/jp025677i) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `borgesdossantos2002.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** WHY THIOPHENOL IS NOT IN ARM D: gas-phase DH(PhS-H) = 349.4 +- 4.5 kJ/mol (83.5 +- 1.1 kcal/mol), derived from a solution measurement with solvation corrections, so it fails the 1.0 kcal/mol rule, and it disagrees with the gas-phase imaging value of Lim 2007 (D0 76.8 +- 0.3 at 0 K) by about 5 kcal/mol. The paper itself says the literature values range from 331 to 349 kJ/mol.

### lim2007 — Experimental and theoretical study of the photodissociation reaction of thiophenol at 243 nm: Intramolecular orbital alignment of the phenylthiyl radical

<a id="lim2007"></a>

> I. S. Lim, J. S. Lim, Y. S. Lee & S. K. Kim, 'Experimental and theoretical study of the photodissociation reaction of thiophenol at 243 nm: Intramolecular orbital alignment of the phenylthiyl radical', J. Chem. Phys. 126, 034306 (2007).

| | |
| --- | --- |
| Identifier | [10.1063/1.2424939](https://doi.org/10.1063/1.2424939) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `lim2007.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** WHY THIOPHENOL IS NOT IN ARM D: D0(S-H) = 76.8 +- 0.3 kcal/mol (Table II) is a 0 K value from H-atom velocity-map imaging, the authors say it is at least 2 kcal/mol below earlier values, and a 298 K conversion would still leave it about 5 kcal/mol under the solution-derived value of Borges dos Santos 2002. The uncertainty convention of the +-0.3 is not stated in the text read.

### andress2026 — Correlated molecular orbital theory predictions of hydrogen-containing halomethane thermochemistry: Heats of formation, C-H bond dissociation energies, and pKa values

<a id="andress2026"></a>

> T. D. Andress, C. Seely, M. Miele, L. Castoldi, V. Pace & D. A. Dixon, 'Correlated molecular orbital theory predictions of hydrogen-containing halomethane thermochemistry: Heats of formation, C-H bond dissociation energies, and pKa values', J. Phys. Chem. A 130, 1790-1803 (2026).

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpca.5c08066](https://doi.org/10.1021/acs.jpca.5c08066) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `andress2026.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** A CALCULATED CHECK ON THE BROMINE KINETICS VALUES, NEVER A REFERENCE: Table 2 gives 298 K C-H bond dissociation energies from Feller-Peterson-Dixon and G3(MP2) calculations, with no uncertainty stated: CH3Br 420.5 / 420.8, CH2Br2 407.4 / 406.5, CH2BrCl 403.8 / 404.4 and CHBr3 392.4 / 391.0 kJ/mol, against the experimental column (Luo's compilation, ATcT where marked) 427.2, 417.1, 406.0 and 401.7. On the three bonds whose reference is ATcT (CH4, CHF3, CH2Cl2) the calculation runs 1.0 to 2.7 kJ/mol low, so the roughly 4 kJ/mol it sits below the bromine kinetics values is beyond that offset. The SI (andress2026_SI.pdf) was not used.

### espinosagarcia1999 — Theoretical C-H bond dissociation enthalpies for CH3Br and CH2ClBr

<a id="espinosagarcia1999"></a>

> J. Espinosa-Garcia & S. Dobe, 'Theoretical C-H bond dissociation enthalpies for CH3Br and CH2ClBr', J. Phys. Chem. A 103, 6387-6393 (1999).

| | |
| --- | --- |
| Identifier | [10.1021/jp9834614](https://doi.org/10.1021/jp9834614) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-27 |
| Local copy | `espinosagarcia1999.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/LITERATURE_LOG.md` |

**Why it is reference only.** A CALCULATED COMPARISON, NOT A REFERENCE: ab initio isodesmic estimates give DH298(BrH2C-H) = 101.7 +- 1.4 and DH298(BrClHC-H) = 98.7 +- 1.9 kcal/mol, in agreement with the kinetics value for bromomethane and 1.7 kcal/mol above the kinetics value for bromochloromethane. Both uncertainties exceed the 1.0 kcal/mol rule and they are calculated.

### wu2025 — Ultraviolet photodissociation of methanethiol (CH3SH): revealing an S(1D) atom elimination channel

<a id="wu2025"></a>

> Y. Wu, S. Zhou, Z. Luo, S. Yang, Z. Li, Y. Dong, W. Hua, Q. Shuai, D. Dai, M. N. R. Ashfold, K. Yuan & X. Yang, 'Ultraviolet photodissociation of methanethiol (CH3SH): revealing an S(1D) atom elimination channel', Chem. Sci. 16, 17165-17175 (2025).

| | |
| --- | --- |
| Identifier | [10.1039/D5SC04716A](https://doi.org/10.1039/D5SC04716A) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-28 |
| Local copy | `wu2025_ch3sh_s1d_photodissociation.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md`, `tests/test_restart_v3_references.py` |

**Why it is reference only.** THE THIRD METHANETHIOL ANCHOR: the paper quotes D0(H3CS-H) = 30 250 +- 100 cm-1 (361.87 +- 1.20 kJ/mol) from Wilson, Ashfold and Dixon, J. Chem. Phys. 101, 7538 (1994), 2.17 kJ/mol above the 359.7 +- 1.5 that Ervin 2015 anchors the acidity scale on, which is the anchor all three Arm D S-H references share. Read for that quotation and its citation only; it measures nothing about the S-H bond. The value is a sensitivity of Arm D, not a correction (restart-v3 preregistration section 7, references.json methanethiol_anchor).

### wilson1994 — Near ultraviolet photolysis of methanethiol studied by H atom photofragment translational spectroscopy

<a id="wilson1994"></a>

> S. H. S. Wilson, M. N. R. Ashfold & R. N. Dixon, 'Near ultraviolet photolysis of methanethiol studied by H atom photofragment translational spectroscopy', J. Chem. Phys. 101, 7538-7547 (1994).

| | |
| --- | --- |
| Identifier | [10.1063/1.468248](https://doi.org/10.1063/1.468248) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-28 |
| Local copy | `wilson1994_ch3sh_h_atom_pts.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md`, `tests/test_restart_v3_references.py` |

**Why it is reference only.** THE THIRD METHANETHIOL ANCHOR AT ITS SOURCE: D0(CH3S-H) = 30 250 +- 100 cm-1 (361.87 kJ/mol) as the dissociation threshold for the lower 2E3/2 spin-orbit state of CH3S, from a fit of the resolved v = 0 doublet in the 274.0 nm H-atom time-of-flight spectrum; the authors call it in good agreement with Nicovich's 85.96 +- 0.68 kcal/mol (30 065 +- 240 cm-1). Ervin 2015 did not use it. Used for the sensitivity of Arm D's three S-H references to their shared anchor (restart-v3 preregistration section 7, references.json methanethiol_anchor).

### devine2008 — Near-Ultraviolet Photodissociation of Thiophenol

<a id="devine2008"></a>

> A. L. Devine, M. G. D. Nix, R. N. Dixon & M. N. R. Ashfold, 'Near-Ultraviolet Photodissociation of Thiophenol', J. Phys. Chem. A 112, 9563-9574 (2008).

| | |
| --- | --- |
| Identifier | [10.1021/jp802019v](https://doi.org/10.1021/jp802019v) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-28 |
| Local copy | `devine2008_thiophenol_photodissociation.pdf` (not checked) |
| Used by | `benchmarks/restart_v3/PREREGISTRATION.md`, `benchmarks/restart_v3/references.json`, `benchmarks/restart_v3/LITERATURE_LOG.md`, `tests/test_restart_v3_references.py` |

**Why it is reference only.** WHY THIOPHENOL STAYS OUT OF ARM D: D0(C6H5S-H) <= 28 030 +- 100 cm-1 (335.3 +- 1.2 kJ/mol, 80.15 kcal/mol at 0 K), which the authors call an upper limit; it lies 3.3 kcal/mol above Lim 2007's 76.8 +- 0.3 kcal/mol, so no thiophenol reference passes the 1.0 kcal/mol rule (restart-v3 preregistration section 7, references.json thiophenol_context).

### cordero2008 — Covalent radii revisited, B. Cordero, V. Gomez, A. E. Platero-Prats, M. Reves, J. Echeverria, E. Cremades, F.…

<a id="cordero2008"></a>

> Covalent radii revisited, B. Cordero, V. Gomez, A. E. Platero-Prats, M. Reves, J. Echeverria, E. Cremades, F. Barragan and S. Alvarez, Dalton Trans. 2008, 2832-2838

| | |
| --- | --- |
| Identifier | [10.1039/b801115j](https://doi.org/10.1039/b801115j) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-05 |
| Used by | `src/openchem/chem/data/tsei_radii.json`, `src/openchem/chem/tsei.py` |

### bosque2002 — Polarizabilities of Solvents from the Chemical Composition, R. Bosque and J. Sales, J. Chem. Inf. Comput.…

<a id="bosque2002"></a>

> Polarizabilities of Solvents from the Chemical Composition, R. Bosque and J. Sales, J. Chem. Inf. Comput. Sci. 2002, 42, 1154-1163

| | |
| --- | --- |
| Identifier | [10.1021/ci025528x](https://doi.org/10.1021/ci025528x) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-05 |
| Used by | `src/openchem/chem/data/polarizability_refit.json`, `src/openchem/chem/electronic_properties.py` |

### jirouskova2009 — Electronegativity Equalization Method: Parameterization and Validation for Organic Molecules using the Merz-Kollman-Singh Charge Distribution Scheme

<a id="jirouskova2009"></a>

> Z. Jiroušková, R. Svobodová Vařeková, J. Vaněk & J. Koča, 'Electronegativity Equalization Method: Parameterization and Validation for Organic Molecules using the Merz-Kollman-Singh Charge Distribution Scheme', J. Comput. Chem. 2009, 30, 1174-1178.

| | |
| --- | --- |
| Identifier | [10.1002/jcc.21142](https://doi.org/10.1002/jcc.21142) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-30 |
| Local copy | `Jiroušková 2009.pdf` (not checked) |
| Used by | `src/openchem/chem/typed_eem.py`, `src/openchem/chem/data/eem_second_models.json` |

### neemp2016 — NEEMP: software for validation, accurate calculation and fast parameterization of EEM charges, J. Cheminform.…

<a id="neemp2016"></a>

> NEEMP: software for validation, accurate calculation and fast parameterization of EEM charges, J. Cheminform. 2016, 8, 57 (Svobodová Vařeková's group, Masaryk University); Additional files 1 (source code) and 6 (parameter sets).

| | |
| --- | --- |
| Identifier | [10.1186/s13321-016-0171-1](https://doi.org/10.1186/s13321-016-0171-1) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-10-30 |
| Used by | `src/openchem/chem/typed_eem.py`, `src/openchem/chem/data/eem_second_models.json`, `src/openchem/chem/geometry_charges.py` |

### salt_multicomponent_nomenclature — A proposal for coherent nomenclature of multicomponent crystals

<a id="salt_multicomponent_nomenclature"></a>

> M. Gryl, M. Kozieł & K. M. Stadnicka, 'A proposal for coherent nomenclature of multicomponent crystals', Acta Cryst. B 75, 53–58 (2019).

| | |
| --- | --- |
| Identifier | [10.1107/S2052520618015858](https://doi.org/10.1107/S2052520618015858) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-12-26 |
| Used by | `docs/SALT_COMPOSITION_DESIGN.md` |

Background for listing multicomponent compositions as component counts,
not an inferred pairing. Not a derivation of the bounded integer search.

### robiette1971 — Gas-phase molecular structures of BrF5 and IF5: information from electron diffraction and rotational constant data

<a id="robiette1971"></a>

> A. G. Robiette, R. H. Bradley & P. N. Brier, 'Gas-phase molecular structures of BrF5 and IF5: information from electron diffraction and rotational constant data', J. Chem. Soc. D (Chem. Commun.) 1971, (23), 1567-1568.

| | |
| --- | --- |
| Identifier | [10.1039/c29710001567](https://doi.org/10.1039/c29710001567) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `robiette1971.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read in full (two pages). The table's gas-phase column ("this work") is what ships: BrF5 apical 1.689 (0.008),
basal 1.774 (0.003) A and F(apical)-Br-F(basal) 84.8 (0.1) degrees; IF5 apical 1.844 (0.025), basal 1.869 (0.005) A and
81.9 (0.1) degrees (distances are ra, with perpendicular amplitude corrections). The paper says the IF5 apical-basal
difference is "poorly determined" (0.025 +/- 0.024 A), and that the crystal values agree (BrF5 crystal 84.5 degrees,
IF5 crystal 80.9). Its BrF5 row matches NIST CCCBDB's listing (which cites Gurvich), so the two sources agree.

### bodenseh1976 — Microwave Spectrum, Nuclear Quadrupole Coupling Constants, Dipole Moment, and Structure of Chlorine Pentafluoride, ClF5

<a id="bodenseh1976"></a>

> H. K. Bodenseh, W. Huttner & P. Nowicki, 'Microwave Spectrum, Nuclear Quadrupole Coupling Constants, Dipole Moment, and Structure of Chlorine Pentafluoride, ClF5', Z. Naturforsch. A 31, 1638-1643 (1976).

| | |
| --- | --- |
| Identifier | [10.1515/zna-1976-1227](https://doi.org/10.1515/zna-1976-1227) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `bodenseh1976.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read in full, structure section included. **The paper does NOT determine ClF5's two bond lengths**: with two rotational
constants and three parameters (r Cl-F apical, r Cl-F basal, the apical-basal angle) it states that "a complete structure
determination is not possible", finds F(apical)-Cl-F(basal) = 86.5 (1.0) degrees, and says both distances are about
1.65 A (the other root, about 145 degrees, is rejected as unreasonable; moving the angle by more than 1 degree separates
the distances by more than 0.15 A). NIST CCCBDB lists the same 86.5 and a single 1.650 A, which is this and not an
apical/basal pair. The shipped row therefore uses 1.65 A for BOTH classes and says so in its `method`.
A real ORCA B3LYP/def2-SVP optimisation from that start gives apical 1.664, basal 1.709 A and 85.6 degrees
(tests/test_hypervalent_orca.py). Also gives the same procedure for BrF5: 85 (1) degrees against 84.8 from electron
diffraction.

### adams1970 — Structure, Pseudorotation, and Vibrational Mode Coupling in IF7: An Electron Diffraction Study

<a id="adams1970"></a>

> W. J. Adams, H. B. Thompson & L. S. Bartell, 'Structure, Pseudorotation, and Vibrational Mode Coupling in IF7: An Electron Diffraction Study', J. Chem. Phys. 53, 4040-4046 (1970).

| | |
| --- | --- |
| Identifier | [10.1063/1.1673876](https://doi.org/10.1063/1.1673876) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `adams1970.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract and the structure statement read (identity + abstract; the radial-distribution analysis was not worked
through). Free IF7 molecules are pentagonal bipyramids with axial bonds 1.786 (0.007) A shorter than equatorial bonds
1.858 (0.004) A (esd), deformed from D5h on average by 7.5 degrees of ring puckering and 4.5 degrees of axial bend, with
essentially free pseudorotation. The shipped geometry is the IDEAL D5h shape with these two lengths; the puckering and
bend are averages over a vibrating molecule and are not placed.

### whittle1971 — Microwave spectrum of bromine pentafluoride

<a id="whittle1971"></a>

> M. J. Whittle, R. H. Bradley & P. N. Brier, 'Microwave spectrum of bromine pentafluoride', Trans. Faraday Soc. 67, 2505 (1971).

| | |
| --- | --- |
| Identifier | [10.1039/tf9716702505](https://doi.org/10.1039/tf9716702505) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-13 |
| Local copy | `whittle1971.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read for whether it gives a structure: it does not. It reports rotational, centrifugal-distortion and quadrupole
constants of BrF5 and confirms C4v symmetry from the nuclear-spin statistical weights. Robiette, Bradley and Brier
(1971) combine its rotational constants with electron diffraction to get the geometry that ships, so this paper is the
other half of that result and backs no number in this application on its own.

### clippard1970 — Molecular Structures of Arsenic Trifluoride and Arsenic Pentafluoride as Determined by Electron Diffraction

<a id="clippard1970"></a>

> F. B. Clippard Jr. & L. S. Bartell, 'Molecular Structures of Arsenic Trifluoride and Arsenic Pentafluoride as Determined by Electron Diffraction', Inorg. Chem. 9, 805-811 (1970).

| | |
| --- | --- |
| Identifier | [10.1021/ic50086a022](https://doi.org/10.1021/ic50086a022) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `clippard1970.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract and the parameter table read. AsF5 is a trigonal bipyramid with axial bonds 0.055 (0.010) A longer than
equatorial: rg(As-F axial) 1.711 (0.005), rg(As-F equatorial) 1.656 (0.004), mean 1.678 (0.002) A. NIST CCCBDB lists the
same two numbers and cites this paper, so the compilation and the source agree. Also gives AsF3 (1.706 A, F-As-F 96.2
degrees), which is not hypervalent and not used.

### bowater1968 — The Microwave Spectrum, Dipole Moment, and Structure Analysis of Selenium Tetrafluoride

<a id="bowater1968"></a>

> I. C. Bowater, R. D. Brown & F. R. Burden, 'The Microwave Spectrum, Dipole Moment, and Structure Analysis of Selenium Tetrafluoride', J. Mol. Spectrosc. 28, 454-460 (1968).

| | |
| --- | --- |
| Identifier | [10.1016/0022-2852(68)90178-1](https://doi.org/10.1016/0022-2852(68)90178-1) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `bowater1968.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract and the results table read. From the rotational constants of two isotopologues: r(Se-F equatorial) 1.6821,
r(Se-F axial) 1.7713 A, F(eq)-Se-F(eq) 100.55 and F(ax)-Se-F(ax) 169.20 degrees, dipole moment 1.779 D. The same
seesaw form as SF4 (the paper compares them). NIST CCCBDB lists the same numbers and cites this paper.

### martins1964 — Microwave Spectrum of Xenon Oxytetrafluoride

<a id="martins1964"></a>

> J. Martins & E. B. Wilson Jr., 'Microwave Spectrum of Xenon Oxytetrafluoride', J. Chem. Phys. 41, 570-571 (1964).

| | |
| --- | --- |
| Identifier | [10.1063/1.1725910](https://doi.org/10.1063/1.1725910) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-13 |
| Local copy | `martins1964.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read in full (a two-page Letter). XeOF4 is a C4v square pyramid: r(Xe-O) 1.70 (0.05), r(Xe-F) 1.95 (0.05) A and
O-Xe-F 91 (2) degrees, from the rotational constants of five xenon isotopologues. **The authors call it preliminary**:
the xenon atom lies only 0.1 (0.03) A from the centre of mass, so its position and everything else carry large
uncertainties, and "more precise measurements are being undertaken". Nothing ships from it yet because XeOF4 has two
kinds of ligand and a Xe=O bond, which `chem/vsepr_geometry.py` does not handle; the numbers are kept here so the next
session does not look them up again.

### christe1991 — The Pentafluoroxenate(IV) Anion, XeF5-: The First Example of a Pentagonal Planar AX5 Species

<a id="christe1991"></a>

> K. O. Christe, E. C. Curtis, D. A. Dixon, H. P. Mercier, J. C. P. Sanders & G. J. Schrobilgen, 'The Pentafluoroxenate(IV) Anion, XeF5-: The First Example of a Pentagonal Planar AX5 Species', J. Am. Chem. Soc. 113, 3351-3361 (1991).

| | |
| --- | --- |
| Identifier | [10.1021/ja00009a021](https://doi.org/10.1021/ja00009a021) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `christe1991.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract and the crystal-structure table read (identity + abstract + structural data; the vibrational analysis and the
computations were not worked through). In [N(CH3)4][XeF5] (-86 C) the five Xe-F distances are 1.979, 2.001, 2.030, 2.018
and 2.034 A (esd 0.002), mean 2.012 (0.002), and the F-Xe-F angles 71.5 to 72.3, mean 72.0 (0.4) degrees: a planar
pentagon, D5h, the first AX5E2 species with all six atoms coplanar. The paper compares the mean with XeF4 (1.953 in
the crystal) and IF7 (equatorial 1.858). A CRYSTAL structure: the anion is in a lattice, and its distances depend on the
counter-ion.

### scheibe2020 — Synthesis and Characterization of the Tetrafluoridochlorates(III) A[ClF4] (A = K, Rb, Cs)

<a id="scheibe2020"></a>

> B. Scheibe, S. I. Ivlev, A. J. Karttunen & F. Kraus, 'Synthesis and Characterization of the Tetrafluoridochlorates(III) A[ClF4] (A = K, Rb, Cs)', Eur. J. Inorg. Chem. 2020, 1319-1324.

| | |
| --- | --- |
| Identifier | [10.1002/ejic.202000106](https://doi.org/10.1002/ejic.202000106) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `scheibe2020.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**The copy held is the Accepted Article** (a peer-reviewed manuscript the journal states may differ from the version of
record), recorded rather than glossed, as for other pre-publication copies in this registry. Read for the structure of
the anion: in K[ClF4] it is almost square but planar, Cl-F 1.7982 (0.0006) A and F-Cl-F 89.79 (0.04) and 90.21 (0.04)
degrees; the Rb and Cs salts give 1.7930 (0.0009) and 1.792 (0.004) A. The paper cites other [ClF4]- salts spanning
1.73 to 1.87 A (NO[ClF4]: 1.727 and 1.874 A), so the value depends on the counter-ion. A CRYSTAL structure, not a
gas-phase one.

### adams1971 — Structure and vibrational assignments for PCl5. An electron diffraction study

<a id="adams1971"></a>

> W. J. Adams & L. S. Bartell, 'Structure and vibrational assignments for PCl5. An electron diffraction study', J. Mol. Struct. 8, 23-30 (1971)

| | |
| --- | --- |
| Identifier | [10.1016/0022-2860(71)80038-8](https://doi.org/10.1016/0022-2860(71)80038-8) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `adams1971.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read for Table 3: gas-phase rg axial P-Cl 2.124 (0.009) and equatorial 2.020 (0.007) A, mean 2.061 (0.002), trigonal bipyramid. These are the figures NIST CCCBDB lists from Gurvich's compilation, so the primary paper now backs the PCl5 row.

### bartell1984 — Electron diffraction analysis of charge redistribution model and structure of SeF6

<a id="bartell1984"></a>

> L. S. Bartell & A. Jin, 'Electron diffraction analysis of charge redistribution model and structure of SeF6', J. Mol. Struct. 118, 47-52 (1984)

| | |
| --- | --- |
| Identifier | [10.1016/0022-2860(84)85178-9](https://doi.org/10.1016/0022-2860(84)85178-9) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `bartell1984.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read for the abstract and results: gas-phase SeF6 is an octahedron with rg(3a) = 1.685 (0.002) A. Only the bond length is used.

### kovacs1997 — Gas-phase vibrational spectrum and molecular geometry of TeCl4

<a id="kovacs1997"></a>

> A. Kovacs, K.-G. Martinsen & R. J. M. Konings, 'Gas-phase vibrational spectrum and molecular geometry of TeCl4', J. Chem. Soc., Dalton Trans. 1037-1042 (1997)

| | |
| --- | --- |
| Identifier | [10.1039/A605574E](https://doi.org/10.1039/A605574E) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `Kovács1997.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read for Table 5 (gas electron diffraction, ra): Te-Cl axial 243.0 (0.6) and equatorial 229.8 (0.6) pm, Cl-Te-Cl axial 175.9 (0.6) and equatorial 103.0 (0.7) degrees, seesaw (the second column, with the thermal D term included, gives 243.5, 229.4, 176.4 and 103.7). The first column is used. The vapour held some TeCl2 (mole fraction 0.16 to 0.18), which the refinement allowed for.

### peterson1973 — Structure of XeO2F2

<a id="peterson1973"></a>

> S. W. Peterson, J. H. Holloway, B. A. Coyle & J. M. Williams, 'Structure of XeO2F2' (neutron diffraction), J. Chem. Phys. 58, 456 (1973)

| | |
| --- | --- |
| Identifier | [10.1063/1.1679827](https://doi.org/10.1063/1.1679827) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `peterson1973.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table III read. Neutron diffraction of the CRYSTAL at room temperature: Xe-F 1.899 (3), Xe-O 1.714 (4) A, O-Xe-F 91.6 (1), O-Xe-O 105.7 (3), F-Xe-F 174.7 (4) degrees (thermal-motion corrected 1.92 and 1.74 A). Layers are joined by weak Xe...O bridges, which the built molecule omits. Shipped as the XeO2F2 row, labelled a crystal.

### jacob1971 — Structure analyses combining electron diffraction and microwave data. I. Study of XeOF4

<a id="jacob1971"></a>

> E. J. Jacob, H. B. Thompson & L. S. Bartell, 'Structure analyses combining electron diffraction and microwave data. I. Study of XeOF4', J. Mol. Struct. 8, 383 (1971)

| | |
| --- | --- |
| Identifier | [10.1016/0022-2860(71)80016-9](https://doi.org/10.1016/0022-2860(71)80016-9) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `jacob1971.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 1 read. The spectroscopic (rz) column is used: r(Xe=O) 1.7053, r(Xe-F) 1.9040 A, O-Xe-F 91.66 degrees; the electron-diffraction columns give Xe=O 1.708 to 1.711, Xe-F 1.901 to 1.902 A and 91.6 to 91.9. It refines the preliminary 1964 microwave values (martins1964). Shipped as the XeOF4 row.

### hedberg1982 — Thionyl tetrafluoride. Reanalysis of the molecular structure and resolution of the multiple model problem

<a id="hedberg1982"></a>

> L. Hedberg & K. Hedberg, 'Thionyl tetrafluoride. Reanalysis of the molecular structure and resolution of the multiple model problem', J. Phys. Chem. 86, 598-602 (1982)

| | |
| --- | --- |
| Identifier | [10.1021/j100394a004](https://doi.org/10.1021/j100394a004) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `hedberg1982.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract read. Best-compromise model, ra at room temperature: S=O 1.409 (3), S-F equatorial 1.539 (3), S-F axial 1.596 (3) A, F(eq)-S-F(eq) 112.8 (4), F(ax)-S-O 97.7 (1) degrees; the paper's F(ax)-S-F(eq) 85.7 and F(eq)-S-O 123.6 follow from those and are checked by a test. Shipped as the SOF4 row.

### kewley1960 — The microwave spectrum of sulphur chloride pentafluoride

<a id="kewley1960"></a>

> R. Kewley, K. S. R. Murty & T. M. Sugden, 'The microwave spectrum of sulphur chloride pentafluoride', Trans. Faraday Soc. 56, 1732 (1960)

| | |
| --- | --- |
| Identifier | [10.1039/TF9605601732](https://doi.org/10.1039/TF9605601732) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `kewley1960.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract read. C4v: S-Cl 2.0301 (0.0019), S-F 1.576 (0.010) A, Cl-S-F 88 degrees 22 minutes (10 minutes); all S-F lengths assumed equal. Shipped as the SF5Cl row.

### oberhammer1982 — Gas-phase structure of chlorine trifluoride oxide, ClF3O

<a id="oberhammer1982"></a>

> H. Oberhammer & K. O. Christe, 'Gas-phase structure of chlorine trifluoride oxide, ClF3O', Inorg. Chem. 21, 273-275 (1982)

| | |
| --- | --- |
| Identifier | [10.1021/ic00131a050](https://doi.org/10.1021/ic00131a050) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Local copy | `oberhammer1982.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract read. Gas electron diffraction, r-alpha: Cl=O 1.405 (3), Cl-F equatorial 1.603 (4), Cl-F axial 1.713 (3) A, F(eq)-Cl-O 108.9 (0.9), F(ax)-Cl-F(eq) 87.9 (1.2), F(ax)-Cl-O 94.7 (2.0) degrees; a distorted trigonal bipyramid with the lone pair equatorial. Shipped as the ClF3O row.

### gundersen1970 — Molecular structure of xenon tetroxide, XeO4

<a id="gundersen1970"></a>

> G. Gundersen, K. Hedberg & J. L. Huston, 'Molecular structure of xenon tetroxide, XeO4', J. Chem. Phys. 52, 812 (1970)

| | |
| --- | --- |
| Identifier | [10.1063/1.1673060](https://doi.org/10.1063/1.1673060) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-13 |
| Local copy | `gundersen1970.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Abstract read. Gas electron diffraction: tetrahedral, r(Xe-O) 1.736 (0.0023) A. Not shipped: all four ligands are Xe=O double bonds, outside the single-bond terminal-ligand rule.

### brockway1933 — The determination of the structures of the hexafluorides of sulfur, selenium and tellurium by the electron diffraction method

<a id="brockway1933"></a>

> L. O. Brockway & L. Pauling, 'The determination of the structures of the hexafluorides of sulfur, selenium and tellurium by the electron diffraction method', Proc. Natl. Acad. Sci. USA 19, 68-73 (1933)

| | |
| --- | --- |
| Identifier | [10.1073/pnas.19.1.68](https://doi.org/10.1073/pnas.19.1.68) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-13 |
| Local copy | `brockway1933.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. Octahedral SF6, SeF6 and TeF6 by visual-era electron diffraction; the paper's own corrected S-F is 1.58 A (the modern value is about 1.56) and its TeF6 average is 1.84 A. Not shipped: no uncertainty and a method superseded by modern work (SeF6 is taken from Bartell and Jin 1984).

### christe1973 — The tetrafluoroiodate(III) anion, IF4-

<a id="christe1973"></a>

> K. O. Christe & D. Naumann, 'The tetrafluoroiodate(III) anion, IF4-', Inorg. Chem. 12, 59 (1973)

| | |
| --- | --- |
| Identifier | [10.1021/ic50119a016](https://doi.org/10.1021/ic50119a016) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-13 |
| Local copy | `christe1973.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Abstract read. The infrared and Raman spectra of IF4- fit a square-planar D4h anion (the earlier nonplanar assignment was IF6-). No bond lengths, so nothing can be built from it; IF4- stays unsupported until a structure is found. The held PDF begins with an unrelated page and was identified by its abstract.

### hoyer2000 — The structure of IF3

<a id="hoyer2000"></a>

> S. Hoyer & K. Seppelt, 'The structure of IF3', Angew. Chem. Int. Ed. 39, 1448-1449 (2000)

| | |
| --- | --- |
| Identifier | [10.1002/(SICI)1521-3773(20000417)39:8<1448::AID-ANIE1448>3.0.CO;2-G](https://doi.org/10.1002/(SICI)1521-3773(20000417)39:8<1448::AID-ANIE1448>3.0.CO;2-G) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `hoyer2000.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read from the rendered pages (the text layer is garbled). Single-crystal X-ray at -135 C, Pcmn: I-F1 198.3 (3) twice and I-F2 187.2 (4) pm, F1-I-F2 80.2 (1), F1-I-F1' 160.3 (2) degrees, bridging I...F 276.9 (3) pm. A planar T in a polymeric solid; the bridges are omitted from the built molecule. IF3 has no gas-phase structure (it decomposes above -28 C). The same paper gives the I(OTeF5)3 crystal (not used).

### christe2001 — Crystal Structure of ClF4+SbF6-, Normal Coordinate Analyses of ClF4+, BrF4+, IF4+, SF4, SeF4, and TeF4, and Simple Method for Calculating the Effects of Fluorine Bridging...

<a id="christe2001"></a>

> K. O. Christe, X. Zhang, J. A. Sheehy & R. Bau, 'Crystal Structure of ClF4+SbF6-, Normal Coordinate Analyses of ClF4+, BrF4+, IF4+, SF4, SeF4, and TeF4, and Simple Method for Calculating the Effects of Fluorine Bridging...', J. Am. Chem. Soc. 123, 6338-6349 (2001)

| | |
| --- | --- |
| Identifier | [10.1021/ja003347a](https://doi.org/10.1021/ja003347a) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `christe2001.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Distances and angles table read. ClF4+ in ClF4+SbF6- (crystal): Cl-F 1.617 (2) axial, 1.527 (2) and 1.532 (2) equatorial; F-Cl-F 173.92 (13) axial, 103.08 (12) equatorial, 88.16 (6) and 88.06 (6) between them; two Cl...F contacts of 2.41 and 2.43 A to the anions, omitted. Those contacts compress the equatorial angle; the free cation calculates near 109.7 degrees, which is not used.

### ellern2002 — The Crystal Structures of ClF3O, BrF3O, and [NO][BrF4O]

<a id="ellern2002"></a>

> A. Ellern, J. A. Boatz, K. O. Christe, T. Drews & K. Seppelt, 'The Crystal Structures of ClF3O, BrF3O, and [NO][BrF4O]', Z. Anorg. Allg. Chem. 628, 1991-1999 (2002)

| | |
| --- | --- |
| Identifier | [10.1002/1521-3749(200209)628:9/10<1991::AID-ZAAC1991>3.0.CO;2-1](https://doi.org/10.1002/1521-3749(200209)628:9/10<1991::AID-ZAAC1991>3.0.CO;2-1) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `ellern2002.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Tables 1 and 4 read. BrF3O crystal (two independent molecules, pm): Br-F axial 182.0 and 183.9 (I), 182.2 and 183.6 (II); Br-F equatorial 172.5 and 169.2; Br=O 156.9 and 160.6; F(ax)-Br-F(ax) 169.8 and 174.4; F(eq)-Br-O 103.3 and 105.0. [BrF4O]- in [NO][BrF4O]: Br=O 157.5 (3), Br-F 184.6 (2) and 191.2 (2) pm in the table but 193.6 pm in the text for the bridged bond, F-Br-O about 93. NOT shipped: the paper does not give the angle that places the axial pair of BrF3O, so it would be assumed, and the two Br-F values of [BrF4O]- disagree between text and table. The ClF3O crystal values are not used either: the gas-phase structure (oberhammer1982) is better.

### brock2007 — XeOF2, F2OXeN=CCH3, and XeOF2.nHF: Rare Examples of Xe(IV) Oxide Fluorides

<a id="brock2007"></a>

> D. S. Brock, V. Bilir, H. P. A. Mercier & G. J. Schrobilgen, 'XeOF2, F2OXeN=CCH3, and XeOF2.nHF: Rare Examples of Xe(IV) Oxide Fluorides', J. Am. Chem. Soc. 129, 3598-3611 (2007)

| | |
| --- | --- |
| Identifier | [10.1021/ja0673480](https://doi.org/10.1021/ja0673480) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `brock2007.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read for structure. XeOF2 itself is characterised by Raman spectra and calculation as a weakly associated planar T-shaped monomer; the X-ray structure determined is that of the CH3CN adduct F2OXeNCCH3 (Xe=O 1.778 and 1.782 (4), Xe-F 1.952 to 1.981 (3) A, F-Xe-F 174.2 (2) and 171.9 (1) degrees, with a long Xe...N contact). No measured geometry of free XeOF2 exists, so it is not built.

### templeton1963 — Crystal and molecular structure of xenon trioxide

<a id="templeton1963"></a>

> D. H. Templeton, A. Zalkin, J. D. Forrester & S. M. Williamson, 'Crystal and molecular structure of xenon trioxide', J. Am. Chem. Soc. 85, 817 (1963)

| | |
| --- | --- |
| Identifier | [10.1021/ja00889a037](https://doi.org/10.1021/ja00889a037) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `templeton1963.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read. XeO3 is a trigonal pyramid in the crystal: Xe-O 1.74, 1.76 and 1.77 (0.03) A, O-Xe-O 108, 100 and 101 (2) degrees, deviations from threefold symmetry of doubtful significance; thermal-motion-corrected means 1.76 A and 103 degrees. Shipped as the XeO3 row of the trigonal pyramid template.

### zhang1997 — Preparation and Structures of Salts with the Anions of IF2-, ClF4-, IF4-, TeF7-, and AsF4-

<a id="zhang1997"></a>

> X. Zhang & K. Seppelt, 'Preparation and Structures of Salts with the Anions of IF2-, ClF4-, IF4-, TeF7-, and AsF4-', Z. Anorg. Allg. Chem. 623, 491-500 (1997)

| | |
| --- | --- |
| Identifier | [10.1002/zaac.19976230178](https://doi.org/10.1002/zaac.19976230178) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `zhang1997.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 1 read from the rendered page. Single-crystal X-ray of 1,1,3,3,5,5-hexamethylpiperidinium salts (chosen because their contacts with the anion are weak). IF2-: I-F 207.5 (3) and 208.2 (3) pm, F-I-F 177.8 (1). IF4- (two independent ions, H2F3- salt): I-F 200.6 (3), 201.8 (3), 200.3 (4), 200.0 (4) pm, angles 90 and 180 within 0.3. AsF4-: As-F 187.8 (2), 186.2 (3) axial and 172.4 (2), 172.7 (3) equatorial pm, F-As-F 165.7 (1) and 97.5 (1), the others 84.5 to 86.1. ClF4-: 175.9, 181.4, 177.1, 181.3 pm in the pip salt (two elongated by cation contacts), 172.7 and 187.4 in the NO+ salt; not used (the K salt of scheibe2020 is already a row). TeF7- (a distorted pentagonal bipyramid) IS used: the deposited CIF (ROLSOA, 130 K, R 0.035, `zhang1997_SI/`) labels every fluorine, which settles the printed table's six equatorial lines for five atoms: axial Te-F 1.8249 and 1.8303 (mean 1.8276), equatorial 1.8705 to 1.8975 (mean 1.8820) A; the pentagon is placed regular although the crystal's is puckered. The paper quotes Br-F 189 pm for BrF4- in a Rb salt.

### edwards1969 — Fluoride crystal structures. Part VIII. Neutron diffraction studies of potassium tetrafluorobromate(III) and potassium tetrafluoroaurate(III)

<a id="edwards1969"></a>

> A. J. Edwards & G. R. Jones, 'Fluoride crystal structures. Part VIII. Neutron diffraction studies of potassium tetrafluorobromate(III) and potassium tetrafluoroaurate(III)', J. Chem. Soc. A, 1936-1940 (1969)

| | |
| --- | --- |
| Identifier | [10.1039/j19690001936](https://doi.org/10.1039/j19690001936) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `edwards1969.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 4 read. Neutron powder diffraction of KBrF4: Br-F 1.89 (0.02) A, F-Br-F 90.9 and 89.1 (2.0) degrees, a square planar anion; KAuF4 Au-F 1.95 A. It settles the question Siegel's 1956 tetrahedral model (Br-F 1.81 A) and Sly and Marsh's square planar alternative left open.

### siegel1956 — The crystal structure of KBrF4

<a id="siegel1956"></a>

> S. Siegel, 'The crystal structure of KBrF4', Acta Cryst. 9, 493-495 (1956)

| | |
| --- | --- |
| Identifier | [10.1107/S0365110X56001340](https://doi.org/10.1107/S0365110X56001340) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `siegel1956.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. X-ray powder photographs of KBrF4 interpreted with a TETRAHEDRAL BrF4 group, Br-F 1.81 (0.04) A. Superseded: neutron diffraction (edwards1969) showed the anion is square planar with 1.89 A. Not used.

### sly1957 — A note on the structure of KBrF4

<a id="sly1957"></a>

> W. G. Sly & R. E. Marsh, 'A note on the structure of KBrF4', Acta Cryst. 10, 378-379 (1957)

| | |
| --- | --- |
| Identifier | [10.1107/S0365110X57001139](https://doi.org/10.1107/S0365110X57001139) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `sly1957.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. Shows a square planar BrF4- fits Siegel's powder data as well as his tetrahedral one; the data cannot choose. Not used for a length (edwards1969 and zhang1997 give the values).

### christe1970 — Tetrafluorobromate(III) anion, BrF4-

<a id="christe1970"></a>

> K. O. Christe & C. J. Schack, 'Tetrafluorobromate(III) anion, BrF4-', Inorg. Chem. 9, 1852-1858 (1970)

| | |
| --- | --- |
| Identifier | [10.1021/ic50090a015](https://doi.org/10.1021/ic50090a015) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `christe1970.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held. Vibrational spectra of BrF4- salts fitting a square planar D4h anion; no bond lengths, so nothing is built from it. Read for identity and abstract only.

### christe1998 — Pentagonal planar AX5 species: synthesis and characterization of the iodine(III) pentafluoride dianion, IF52-

<a id="christe1998"></a>

> K. O. Christe, W. W. Wilson, G. W. Drake, D. A. Dixon, J. A. Boatz & R. Z. Gnann, 'Pentagonal planar AX5 species: synthesis and characterization of the iodine(III) pentafluoride dianion, IF52-', J. Am. Chem. Soc. 120, 4711-4716 (1998)

| | |
| --- | --- |
| Identifier | [10.1021/ja980057+](https://doi.org/10.1021/ja980057+) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `Christe1998.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 4 and its text read. IF52- is established by infrared and Raman spectra, ab initio calculation and comparison with XeF5-; NO structure has been measured. The HF/ECP/DZP optimisation gives a planar D5h pentagon with I-F 2.094 A (LDFT 2.163 A), and the paper's predicted 2.11 A applies the correction found for IF4- (calculated 1.994 against 2.007 observed). Shipped as the IF5(2-) row with evidence tier CALCULATED, which the conformer note states.

### hwang1997 — Structures of Bromine Oxygen Compounds

<a id="hwang1997"></a>

> I. C. Hwang, R. Kuschel & K. Seppelt, 'Structures of Bromine Oxygen Compounds', Z. Anorg. Allg. Chem. 623, 379-383 (1997)

| | |
| --- | --- |
| Identifier | [10.1002/zaac.19976230160](https://doi.org/10.1002/zaac.19976230160) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `hwang1997.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read. BrO2F crystal with O and F disordered over six positions: only the average Br-(O,F) distance 167.4 (0.6) pm is determined, and the all-equal C3v model has angles of 103.8 (0.3) degrees. Shipped as the BrO2F row with that one mean length for all three ligands and said to be a mean (the Br=O is really shorter and the Br-F longer). The same paper's Br2O (bent, Br-O-Br 114.2 degrees, Br-O 187.5 pm) and O2BrOTeF5 are not used.

### ivashkevich1982 — An electron-diffraction study of the structure and pseudorotation of antimony pentachloride in the vapor state

<a id="ivashkevich1982"></a>

> L. S. Ivashkevich, A. A. Ishchenko, V. P. Spiridonov, T. G. Strand, A. A. Ivanov & A. N. Nikolaev, 'An electron-diffraction study of the structure and pseudorotation of antimony pentachloride in the vapor state', J. Struct. Chem. 23, 295-298 (1982)

| | |
| --- | --- |
| Identifier | [10.1007/BF00790775](https://doi.org/10.1007/BF00790775) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `ivashkevich1982.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 3 read from the rendered page. Gas electron diffraction, nozzle temperature about 25 C: re(Sb-Cl axial) 2.338 (7), re(Sb-Cl equatorial) 2.277 (5) A, D3h, Berry pseudorotation barrier 1.8 (6) kcal/mol. The 1940 diffraction values (2.43 and 2.31 A) and Ohlberg's crystal (2.34 and 2.29 A) are quoted for comparison. Shipped as the SbCl5 row.

### french1985 — Dichlorotrifluorophosphorane (PCl2F3): molecular structure by gas-phase electron diffraction and quadratic force field

<a id="french1985"></a>

> R. J. French, K. Hedberg, J. M. Shreeve & K. D. Gupta, 'Dichlorotrifluorophosphorane (PCl2F3): molecular structure by gas-phase electron diffraction and quadratic force field', Inorg. Chem. 24, 2774-2777 (1985)

| | |
| --- | --- |
| Identifier | [10.1021/ic00212a014](https://doi.org/10.1021/ic00212a014) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `french1985.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract and Table II read. Gas electron diffraction at 22 to 24 C: rg P-F equatorial 1.546 (9), P-F axial 1.593 (4), P-Cl 2.004 (2) A, F(ax)-P-F(eq) 89.3 (3), Cl-P-Cl 122.0 (5) degrees; the chlorines are equatorial (a Berry exchange would give axial isomers, which the data neither show nor rule out). Shipped as the PCl2F3 row with the ideal 90 and 120 degrees; its lengths were first TRANSFERRED to PCl3F2 as an estimate, until macho1986 measured that molecule.

### ohlberg1959 — The crystal structure of antimony pentachloride at -30 degrees

<a id="ohlberg1959"></a>

> S. M. Ohlberg, 'The crystal structure of antimony pentachloride at -30 degrees', J. Am. Chem. Soc. 81, 811-813 (1959)

| | |
| --- | --- |
| Identifier | [10.1021/ja01513a015](https://doi.org/10.1021/ja01513a015) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `ohlberg1959.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. Molecular crystal of trigonal bipyramidal SbCl5 at -30 (2) C: Sb-Cl axial 2.34, equatorial 2.29 A, no esds in the accessible text; not a dimer. Used only as the comparison value for the gas-phase electron diffraction row.

### gavin1968 — Molecular structure of XeF6. I. Analysis of electron-diffraction intensities

<a id="gavin1968"></a>

> R. M. Gavin Jr. & L. S. Bartell, 'Molecular structure of XeF6. I. Analysis of electron-diffraction intensities', J. Chem. Phys. 48, 2460-2465 (1968)

| | |
| --- | --- |
| Identifier | [10.1063/1.1669470](https://doi.org/10.1063/1.1669470) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `gavin1968.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Abstract read. Gas electron diffraction: a mean Xe-F bond length of 1.890 (0.005) A, a radial distribution that is a composite of nonequivalent bonds, and no regular octahedron. The mean is not itself built (it would be six equal bonds); the model row comes from bartell1968.

### bartell1968 — Molecular structure of XeF6. II. Internal motion and mean geometry deduced by electron diffraction

<a id="bartell1968"></a>

> L. S. Bartell & R. M. Gavin Jr., 'Molecular structure of XeF6. II. Internal motion and mean geometry deduced by electron diffraction', J. Chem. Phys. 48, 2466-2483 (1968)

| | |
| --- | --- |
| Identifier | [10.1063/1.1669471](https://doi.org/10.1063/1.1669471) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `bartell1968.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table II rendered and read (the text layer is scrambled). Shipped as a MODEL, not as a measured geometry: the authors fit three models (C2v, Cs, C3v) equally well to a radial distribution that is a composite of nonequivalent bonds, and call the parameters rough guides. Model C (C3v), Analysis I, rg: three long Xe-F 1.912 and three short 1.862 A (mean 1.887 (0.005)), the long triple 100.6 and the short triple 91.0 degrees apart. The paper's own nonbonded F...F distances for this model (2.939, 2.652, 2.525 and 3.765 A) are NOT inputs and are reproduced by the built geometry (tested). Analysis II lists inconsistent angles for the same distances, so Analysis I is used.

### burbank1974 — Structure of the cubic phase of xenon hexafluoride at 193 K

<a id="burbank1974"></a>

> R. D. Burbank & G. R. Jones, 'Structure of the cubic phase of xenon hexafluoride at 193 K', J. Am. Chem. Soc. 96, 43-48 (1974)

| | |
| --- | --- |
| Identifier | [10.1021/ja00808a007](https://doi.org/10.1021/ja00808a007) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `burbank1974.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held (the PDF's first page belongs to another article). The cubic crystal is built of XeF5+ and F- units in tetramers and hexamers, not isolated XeF6 molecules. Not used.

### hoyer2006 — The structure of xenon hexafluoride in the solid state

<a id="hoyer2006"></a>

> S. Hoyer, T. Emmler & K. Seppelt, 'The structure of xenon hexafluoride in the solid state', J. Fluorine Chem. 127, 1415-1422 (2006)

| | |
| --- | --- |
| Identifier | [10.1016/j.jfluchem.2006.04.014](https://doi.org/10.1016/j.jfluchem.2006.04.014) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `hoyer2006.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held. Solid XeF6 modifications (tetramers, hexamers) by X-ray, neutron and NMR work; bridged oligomers, not an isolated molecule. Not used.

### mahjoub1991 — Preparation and structure of the IOF6- and TeF7- anions

<a id="mahjoub1991"></a>

> A.-R. Mahjoub & K. Seppelt, 'Preparation and structure of the IOF6- and TeF7- anions', J. Chem. Soc., Chem. Commun. 840-841 (1991)

| | |
| --- | --- |
| Identifier | [10.1039/C39910000840](https://doi.org/10.1039/C39910000840) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `mahjoub1991.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. IOF6- and TeF7- are prepared as tetramethylammonium salts; the crystallographic analysis of the IOF6- salt suffers from a fourfold disorder or systematic twinning. No usable refined TeF7- geometry (zhang1997 has it). Not used.

### selig1974 — Alkali fluorotellurates(VI)

<a id="selig1974"></a>

> H. Selig, S. Sarig & S. Abramowitz, 'Alkali fluorotellurates(VI)', Inorg. Chem. 13, 1508-1511 (1974)

| | |
| --- | --- |
| Identifier | [10.1021/ic50136a051](https://doi.org/10.1021/ic50136a051) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `selig1974.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read for the abstract. CsF/RbF adducts of TeF6; the spectra are interpreted as D5h TeF7- and D4d TeF8(2-). No structure. Not used.

### doxsee1992 — Structure of difluorotriphenylphosphorane

<a id="doxsee1992"></a>

> K. M. Doxsee, E. M. Hanawalt & T. J. R. Weakley, 'Structure of difluorotriphenylphosphorane', Acta Cryst. C48, 1288-1290 (1992)

| | |
| --- | --- |
| Identifier | [10.1107/S0108270191014889](https://doi.org/10.1107/S0108270191014889) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `doxsee1992.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 2 read: P-F 1.663 (2), P-C 1.825 (4) and 1.824 (6) A, F-P-F 178.3 (2), F-P-C 90.6, 90.2 and 89.2 (1), C-P-C 119.6 (2) and 120.2 (1) degrees at 294 K. Shipped with weller1991 as the (C6H5)3PF2 core row (the phenyl groups are grown by the hybrid builder).

### bartell1965 — Structure and bonding in CH3PF4 and (CH3)2PF3. An electron diffraction study

<a id="bartell1965"></a>

> L. S. Bartell & K. W. Hansen, 'Structure and bonding in CH3PF4 and (CH3)2PF3. An electron diffraction study', Inorg. Chem. 4, 1777-1782 (1965)

| | |
| --- | --- |
| Identifier | [10.1021/ic50034a024](https://doi.org/10.1021/ic50034a024) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `bartell1965.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Abstract read: CH3PF4 (rg P-F axial 1.612 (4), equatorial 1.543 (4), P-C 1.780 (5) A, F(ax)-P-C 91.8 (4), F(eq)-P-C 122.2) and (CH3)2PF3 (P-F axial 1.643 (3), equatorial 1.553 (6), P-C 1.798 (4) A, F(ax)-P-F(eq) 89.9 (3), F(eq)-P-C 118.0 (8)), distorted trigonal bipyramids with the methyls equatorial. Shipped as the two methylphosphorane core rows of the hybrid builder.

### beckers1990 — High-resolution rotation-vibration spectroscopy of difluorophosphorane: a combined theoretical and experimental study

<a id="beckers1990"></a>

> H. Beckers, J. Breidung, H. Burger, R. Kuna, A. Rahner, W. Schneider & W. Thiel, 'High-resolution rotation-vibration spectroscopy of difluorophosphorane: a combined theoretical and experimental study', J. Chem. Phys. 93, 4603-4614 (1990)

| | |
| --- | --- |
| Identifier | [10.1063/1.458700](https://doi.org/10.1063/1.458700) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `beckers1990.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Structure listing read (not the full table): PH3F2 r0 P-H 1.394 (2) and P-F axial 1.6468 (2) A, D3h from rotation-vibration spectra. Shipped as the PH3F2 core row (the hydrogens are ligands of the centre).

### heimburger1975 — Evidence of a molecular dimeric form of antimony pentachloride at low temperature using Raman spectroscopy

<a id="heimburger1975"></a>

> R. Heimburger & M. J. F. Leroy, 'Evidence of a molecular dimeric form of antimony pentachloride at low temperature using Raman spectroscopy', Spectrochim. Acta A 31, 653-660 (1975)

| | |
| --- | --- |
| Identifier | [10.1016/0584-8539(75)80060-2](https://doi.org/10.1016/0584-8539(75)80060-2) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `heimburger1975.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read for the abstract. Raman evidence of a dimer below about 212 K; spectroscopy, no distances.

### downs1967 — Stereochemistry of fluorophosphoranes-II. The vibrational spectra and molecular structures of dimethyltrifluorophosphorane and trimethyldifluorophosphorane

<a id="downs1967"></a>

> A. J. Downs & R. Schmutzler, 'Stereochemistry of fluorophosphoranes-II. The vibrational spectra and molecular structures of dimethyltrifluorophosphorane and trimethyldifluorophosphorane', Spectrochim. Acta A 23, 681-701 (1967)

| | |
| --- | --- |
| Identifier | [10.1016/0584-8539(67)80323-4](https://doi.org/10.1016/0584-8539(67)80323-4) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `downs1967.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held. Vapour infrared and liquid Raman evidence for the structures of (CH3)2PF3 and (CH3)3PF2; spectroscopy, no distances.

### seppelt2019 — Reactions of Bromine Fluoride Dioxide, BrO2F, for the Generation of the Mixed-Valent Bromine Oxygen Cations Br3O4+ and Br3O6+

<a id="seppelt2019"></a>

> K. Seppelt, 'Reactions of Bromine Fluoride Dioxide, BrO2F, for the Generation of the Mixed-Valent Bromine Oxygen Cations Br3O4+ and Br3O6+', Angew. Chem. Int. Ed. 58, 18928-18930 (2019)

| | |
| --- | --- |
| Identifier | [10.1002/anie.201912271](https://doi.org/10.1002/anie.201912271) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `seppelt2019.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Now HELD (seppelt2019.pdf, an Accepted Article, and seppelt2019_SI.pdf). The Supporting Information's Table S4 gives the individual values of (BrO2F)3.4 acetone at 100.03 K: Br1: Br=O 1.606 and 1.620, Br-F 1.781, O-Br-O 107.4 (1), O-Br-F 99.8 (1) and 100.3 (1); Br3: Br=O 1.587 and 1.594, Br-F 1.822, the same angles (Br3-F1 as printed, probably F3); Br2, where oxygen and fluorine are disordered: Br=O 1.622 and 1.671, Br-F 1.7037, O-Br-O 104.2, O-Br-F 102.5 and 99.4. The main text calls Br1 and Br3 undisturbed (Br=O 1.587 to 1.620 (2), Br-F 1.781 to 1.822 (2) A). The BrO2F row uses the Br1 and Br3 means: Br=O 1.6018, Br-F 1.8015 A, O-Br-O 107.4, O-Br-F 100.05 degrees. Each Br also has about 2.6 A contacts to acetone oxygens, omitted.

### hedberg1966 — On the structure of gaseous XeF6

<a id="hedberg1966"></a>

> K. Hedberg, S. H. Peterson, R. R. Ryan & B. Weinstock, 'On the structure of gaseous XeF6', J. Chem. Phys. 44, 1726 (1966)

| | |
| --- | --- |
| Identifier | [10.1063/1.1726928](https://doi.org/10.1063/1.1726928) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `hedberg1966.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read (a one-page letter). A preliminary electron diffraction comparison of XeF6 with TeF6 (a regular octahedron) at a nozzle temperature of about 22 C: the two patterns differ conclusively, so XeF6 is not a regular octahedron. It gives no distances or angles and says the analysis is continuing. Nothing to ship; it independently supports the distorted-structure reading of Bartell and Gavin (bartell1968).

### griffiths1964 — Molecular structures of PCl4F, PCl3F2, PCl2F3, and PF5: infrared and low-temperature Raman vibrational spectra

<a id="griffiths1964"></a>

> J. E. Griffiths, R. P. Carter Jr. & R. R. Holmes, 'Molecular structures of PCl4F, PCl3F2, PCl2F3, and PF5: infrared and low-temperature Raman vibrational spectra', J. Chem. Phys. 41, 863-876 (1964)

| | |
| --- | --- |
| Identifier | [10.1063/1.1725974](https://doi.org/10.1063/1.1725974) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `griffiths1964.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Read for the shape only (the held PDF's first page belongs to another article; the paper is inside). The vapour infrared and low-temperature Raman spectra of PCl3F2 are fully in agreement with D3h, a trigonal bipyramid with the fluorines axial and three equatorial chlorines. It gives no distances. Cited for the SHAPE of the PCl3F2 row, whose lengths are now measured (macho1986, electron diffraction, which confirms the shape); they were first transferred from PCl2F3 (french1985) as an estimate.

### weller1991 — Uber die Reaktionen von Phosphaniminatokomplexen des Niobs, Molybdans und Wolframs mit Natriumfluorid. Die Kristallstrukturen von [PPh2NH2]Cl und PPh3F2

<a id="weller1991"></a>

> F. Weller, D. Nusshar, K. Dehnicke, F. Gingl & J. Strahle, 'Uber die Reaktionen von Phosphaniminatokomplexen des Niobs, Molybdans und Wolframs mit Natriumfluorid. Die Kristallstrukturen von [PPh2NH2]Cl und PPh3F2', Z. Anorg. Allg. Chem. 602, 7-16 (1991)

| | |
| --- | --- |
| Identifier | [10.1002/zaac.19916020102](https://doi.org/10.1002/zaac.19916020102) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `weller1991.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 3 read (German; decimal commas). PPh3F2 at 20 C, Pbcn, trigonal bipyramid with axial fluorines: P-F 166.5 (2), P-C(11) 181.5 (3), P-C(21) 182.6 (4) pm, F-P-F' 178.58 (8), F-P-C 89.29 to 90.5 (1), C-P-C 119.8 (1) and 120.9 (8) degrees. Shipped, with Doxsee 1992 (a second crystal that agrees), as the (C6H5)3PF2 core row of the hybrid builder, which grows the phenyl groups.

### alcock1979 — Secondary bonding. Part 5. The crystal and molecular structures of phenyliodine(III) diacetate and bis(dichloroacetate)

<a id="alcock1979"></a>

> N. W. Alcock, R. M. Countryman, S. Esperas & J. F. Sawyer, 'Secondary bonding. Part 5. The crystal and molecular structures of phenyliodine(III) diacetate and bis(dichloroacetate)', J. Chem. Soc., Dalton Trans., 854-860 (1979)

| | |
| --- | --- |
| Identifier | [10.1039/DT9790000854](https://doi.org/10.1039/DT9790000854) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `alcock1979.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 2 read. PhI(OAc)2 at -60 C, Pnn2, R 0.021: I-O 2.159 (5) and 2.153 (5), I-C 2.090 (6) A, O-I-O 164.0 (2), O-I-C 81.4 (2) and 82.6 (3) degrees, T-shaped; the carbonyl oxygens make intramolecular secondary contacts (O(2)-I-O(4) 95.2 degrees). Shipped as the PhI(OAc)2 core row of the hybrid builder.

### lee1977 — Iodobenzene diacetate

<a id="lee1977"></a>

> C.-K. Lee, T. C. W. Mak, W.-K. Li & J. F. Kirner, 'Iodobenzene diacetate', Acta Cryst. B33, 1620-1622 (1977)

| | |
| --- | --- |
| Identifier | [10.1107/S0567740877006694](https://doi.org/10.1107/S0567740877006694) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `lee1977.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 2 read. The first structure of PhI(OAc)2, independent of Alcock 1979: I-C 2.093 (9), I-O 2.186 (9) and 2.143 (8) A, C-I-O 81.6 (4) twice, O-I-O 163.2 (3) degrees. Agrees with Alcock within the esds; used as the cross-check of the PhI(OAc)2 core row.

### poynder2021 — On the activation of PhICl2 with pyridine

<a id="poynder2021"></a>

> T. B. Poynder, A. I. Chamorro Orue, Tania, L. Sharp-Bucknall, M. T. Flynn, D. J. D. Wilson, K. S. Athukorala Arachchige, J. K. Clegg & J. L. Dutton, 'On the activation of PhICl2 with pyridine', Chem. Commun. 57, 4970-4973 (2021)

| | |
| --- | --- |
| Identifier | [10.1039/d1cc01567b](https://doi.org/10.1039/d1cc01567b) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `poynder2021.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The Supporting Information's CIF (data block PhICl2_IAM, 100 (2) K) read: I-Cl 2.50592 (11) and 2.48319 (12), I-C 2.0977 (4) A; Cl-I-Cl 176.701 (4), C-I-Cl 88.900 (10) and 88.035 (10) degrees. A T with the chlorines axial. Shipped as the PhICl2 core row of the hybrid builder.

### du2016 — Single crystal X-ray structural features of aromatic compounds having a pentafluorosulfuranyl (SF5) functional group

<a id="du2016"></a>

> J. Du, G. Hua, P. Beier, A. M. Z. Slawin & J. D. Woollins, 'Single crystal X-ray structural features of aromatic compounds having a pentafluorosulfuranyl (SF5) functional group', Struct. Chem. 28, 723-733 (2017; online 2016)

| | |
| --- | --- |
| Identifier | [10.1007/s11224-016-0854-2](https://doi.org/10.1007/s11224-016-0854-2) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `du2016.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Text read, and now the nine deposited CIFs (CCDC 1497382 to 1497390, 125 K, one at 273 K; `du2016_SI/`) read for the individual values: the means over twelve SF5 groups are S-F axial 1.5868, S-F equatorial 1.5859, S-C 1.8036 A and C-S-F equatorial 92.35 degrees (computed here). Nine aryl-SF5 crystals: S-F axial 1.568 (4) to 1.607 (3), S-F equatorial 1.572 (3) to 1.618 (3), S-C 1.785 (3) to 1.823 (4) A, C-S-F equatorial 91.3 (2) to 93.50 (13), C-S-F axial 178.9 to 180 degrees; the SF5 group is an umbrella, staggered with respect to the ring. Used with espiet2020 for the aryl-SF5 core row; it first used the MIDPOINTS of the printed ranges and now uses the CIF means (the equatorial S-F midpoint was 0.009 A too long).

### espiet2020 — Structural characterization and Hirshfeld surface analysis of 2-iodo-4-(pentafluoro-lambda6-sulfanyl)benzonitrile

<a id="espiet2020"></a>

> J. A. Gonzalez Espiet, J. A. Cintron Cruz & D. M. Pinero Cruz, 'Structural characterization and Hirshfeld surface analysis of 2-iodo-4-(pentafluoro-lambda6-sulfanyl)benzonitrile', Acta Cryst. E76, 231-234 (2020)

| | |
| --- | --- |
| Identifier | [10.1107/S2056989020000365](https://doi.org/10.1107/S2056989020000365) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `Espiet2020.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 1 and the geometry listing read (300 K): S-F equatorial 1.561 (4) and 1.572 (3), S-F axial 1.582 (5), S-C 1.823 (7) A, F(ax)-S-C 179.4 (3), C-S-F(eq) 92.0 and 92.2 (2) degrees. One more aryl-SF5 crystal, inside the ranges of du2016; used for the aryl-SF5 core row.

### christe1993 — Heptacoordination: pentagonal bipyramidal XeF7+ and TeF7- ions

<a id="christe1993"></a>

> K. O. Christe, D. A. Dixon, J. C. P. Sanders, G. J. Schrobilgen & W. W. Wilson, 'Heptacoordination: pentagonal bipyramidal XeF7+ and TeF7- ions', J. Am. Chem. Soc. 115, 9461-9467 (1993)

| | |
| --- | --- |
| Identifier | [10.1021/ja00074a011](https://doi.org/10.1021/ja00074a011) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `christe1993.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read for the abstract. TeF7- by vibrational and 19F/125Te NMR spectroscopy plus ab initio and density-functional calculations on TeF7-, IF7 and XeF7+: all three are pentagonal bipyramids at equilibrium. No measured structure, so nothing is added to the TeF7- row (zhang1997 has the crystal).

### burbank1970 — Xenon hexafluoride: structure of a cubic phase at -80 C

<a id="burbank1970"></a>

> R. D. Burbank & G. R. Jones, 'Xenon hexafluoride: structure of a cubic phase at -80 C', Science 168, 248-249 (1970)

| | |
| --- | --- |
| Identifier | [10.1126/science.168.3928.248](https://doi.org/10.1126/science.168.3928.248) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `burbank1970.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held (the PDF's first page is another article). The crystal structure of a cubic phase of XeF6 at -80 C: XeF5+ and F- in tetrameric and hexameric rings, no simple molecules. Not a molecular geometry; not used.

### burbank1971 — Xenon hexafluoride: structural crystallography of tetrameric phases

<a id="burbank1971"></a>

> R. D. Burbank & G. R. Jones, 'Xenon hexafluoride: structural crystallography of tetrameric phases', Science 171, 485-487 (1971)

| | |
| --- | --- |
| Identifier | [10.1126/science.171.3970.485](https://doi.org/10.1126/science.171.3970.485) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `burbank1971.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held (the PDF's first page is another article). Further solid XeF6 phases built of tetramers; not a molecular geometry; not used.

### muetterties1957 — Fluorotellurates

<a id="muetterties1957"></a>

> E. L. Muetterties, 'Fluorotellurates', J. Am. Chem. Soc. 79, 1004 (1957)

| | |
| --- | --- |
| Identifier | [10.1021/ja01561a067](https://doi.org/10.1021/ja01561a067) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `muetterties1957.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held (a one-page letter on a page shared with another article). Preparation of 2MF.TeF6 fluorotellurates and X-ray powder patterns; no structure. Not used.

### carey1996 — D. M. P. Carey, P. S. Chaloner, P. B. Hitchcock, D. Neugebauer & K. R. Seddon, low-temperature crystal…

<a id="carey1996"></a>

> D. M. P. Carey, P. S. Chaloner, P. B. Hitchcock, D. Neugebauer & K. R. Seddon, low-temperature crystal structure of (dichloroiodo)benzene, J. Chem. Res. (S) 358 (1996); CSD refcode BENICL01, CCDC 1108655

| | |
| --- | --- |
| Identifier | J. Chem. Res. (S) 1996, 358; CSD BENICL01 (CCDC 1108655); the journal synopsis has no DOI |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `cif files/BENICLO1.cif` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** The held file is the CSD entry's CIF (173 K, P21/c, R 0.054), which carries a cell and fractional coordinates but no printed geometry; the values were COMPUTED here from them (the authors' list was not read, so the attribution to Carey, Chaloner, Hitchcock, Neugebauer and Seddon rests on the search lead that CSD BENICL01 is their 1996 low-temperature PhICl2 structure and on the compound and temperature agreeing): I-Cl 2.474 and 2.497, I-C 2.119 A, Cl-I-Cl 176.65, C-I-Cl 87.86 and 89.22 degrees, with an esd of about 0.01 A. It agrees with the 100 K determination of poynder2021 (I-Cl 2.5059 and 2.4832, I-C 2.0977 A, esds 0.0001 to 0.0004) within its esds, which is the better-determined and is the row's source. The CSD's terms forbid redistributing the file, so only these computed numbers are recorded.

### macho1986 — The chlorofluorophosphoranes PCl(n)F(5-n) (n = 1-4). Gas-phase structures and vibrational analyses

<a id="macho1986"></a>

> C. Macho, R. Minkwitz, J. Rohmann, B. Steger, V. Woelfel & H. Oberhammer, 'The chlorofluorophosphoranes PCl(n)F(5-n) (n = 1-4). Gas-phase structures and vibrational analyses', Inorg. Chem. 25, 2828-2835 (1986)

| | |
| --- | --- |
| Identifier | [10.1021/ic00236a034](https://doi.org/10.1021/ic00236a034) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `macho1986.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table VIII read (rg distances, ra angles; its columns come out scrambled in the text layer, so each value was assigned to its molecule by the row's order and the paper's own trend statements). PCl3F2: P-F axial 1.596 (2), P-Cl equatorial 2.005 (3) A, D3h, angles 90 and 120 degrees by symmetry. The same table gives PCl2F3 (P-F axial 1.593, P-Cl 2.002, P-F equatorial 1.538 A), which agrees with french1985. Quoted limits are 2 sigma with a possible scale error. Shipped as the PCl3F2 row, replacing an estimate that had transferred PCl2F3's lengths.

### ye2005 — Straightforward syntheses of hypervalent iodine(III) reagents mediated by Selectfluor

<a id="ye2005"></a>

> C. Ye, B. Twamley & J. M. Shreeve, 'Straightforward syntheses of hypervalent iodine(III) reagents mediated by Selectfluor', Org. Lett. 7, 3961-3964 (2005)

| | |
| --- | --- |
| Identifier | [10.1021/ol051446t](https://doi.org/10.1021/ol051446t) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `ye2005.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The two Supporting Information CIFs read (87 K, R 0.023 and 0.049; two aryl-IF2 crystals holding 2 and 4 independent molecules): I-F 1.990 to 2.026, I-C 2.090 to 2.096 A, F-I-F 171.0 to 174.4, C-I-F 85.0 to 88.2 degrees. With sarie2017, haefliger2019, bailly2000 and floerke2013 they give the ArIF2 core row (means of twelve molecules).

### sarie2017 — Deconstructing the catalytic, vicinal difluorination of alkenes: HF-free synthesis and structural study of p-TolIF2

<a id="sarie2017"></a>

> J. C. Sarie, C. Thiehoff, R. J. Mudd, C. G. Daniliuc, G. Kehr & R. Gilmour, 'Deconstructing the catalytic, vicinal difluorination of alkenes: HF-free synthesis and structural study of p-TolIF2', J. Org. Chem. 82, 11792-11798 (2017)

| | |
| --- | --- |
| Identifier | [10.1021/acs.joc.7b01671](https://doi.org/10.1021/acs.joc.7b01671) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `sarie2017.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The Supporting Information CIF (data block gil8757, p-TolIF2, 100 K, R 0.020, two independent molecules) read: I-F 1.993 and 2.036, 2.003 and 2.020, I-C 2.0835 and 2.0930 A, F-I-F 173.3 and 170.8 degrees. One of the three sources of the ArIF2 core row.

### haefliger2019 — Substituent-controlled, mild oxidative fluorination of iodoarenes: synthesis and structural study of aryl I(III)- and I(V)-fluorides

<a id="haefliger2019"></a>

> J. Haefliger, C. R. Pitts, D. Bornemann, R. Kaeser, N. Santschi, J. Charpentier, E. Otth, N. Trapp, R. Verel, H. P. Luethi & A. Togni, 'Substituent-controlled, mild oxidative fluorination of iodoarenes: synthesis and structural study of aryl I(III)- and I(V)-fluorides', Chem. Sci. 10, 7251-7259 (2019)

| | |
| --- | --- |
| Identifier | [10.1039/c9sc02162k](https://doi.org/10.1039/c9sc02162k) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `Haefliger2019.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The Supporting Information CIF (three data blocks, 100 K) read: a bromo-tetrahydronaphthyl-IF2 (I-F 1.9977 and 1.9979, I-C 2.0966 A, F-I-F 171.86 degrees: a third ArIF2 source), 4-fluorophenyl-IF4 (I-C 2.0778 apical, I-F 1.9152 to 1.9600 basal, C-I-F 83.9 to 86.7: one of the four ArIF4 molecules of the core row), and an ArIF3(OR)-type I(V) molecule (not used). The file name in the library keeps the accented author initial.

### frohn2009 — First isolation and structural characterization of N-base adducts of mono- and perfluoroaryliodine(III) compounds, ArfIX2 (X = F, CN)

<a id="frohn2009"></a>

> H.-J. Frohn, M. Hirschberg, A. Westphal, U. Floerke, R. Boese & D. Blaeser, 'First isolation and structural characterization of N-base adducts of mono- and perfluoroaryliodine(III) compounds, ArfIX2 (X = F, CN)', Z. Anorg. Allg. Chem. 635, 2249-2257 (2009)

| | |
| --- | --- |
| Identifier | [10.1002/zaac.200900169](https://doi.org/10.1002/zaac.200900169) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `frohn2009.pdf` (not checked) |
| Used by | `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** The three CIFs (CCDC 760658 to 760660, 120 K) were read: ArIF2 as N-base ADDUCTS, F-I-F only 158.6 to 161.8 degrees, I-F 2.000 to 2.014, I-C 2.104 to 2.115 A. The coordinated base distorts the T, so these are not free molecules and are not in the ArIF2 core row. Kept as the evidence for how far a donor moves F-I-F.

### hoyer2004 — Phenyliodine(V) fluorides

<a id="hoyer2004"></a>

> S. Hoyer & K. Seppelt, 'Phenyliodine(V) fluorides', J. Fluorine Chem. 125, 989-996 (2004)

| | |
| --- | --- |
| Identifier | [10.1016/j.jfluchem.2003.12.004](https://doi.org/10.1016/j.jfluchem.2003.12.004) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `hoyer2004.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Table 1 read and the deposited CIF (CCDC 216480, data block phif4, 293 K, R 0.019) computed. PhIF4: a square pyramid with the phenyl apical, a zigzag chain through basal F...I contacts. Printed Table 1: I-F 195.7, 194.8, 192.1, 193.6 (3) pm, I-C 207.7 (4) pm, C-I-F 84.2, 85.7, 85.5, 86.0, average 85.35; the CIF (a later refinement, esds about 0.002 A) gives I-F 1.9514, 1.9419, 1.9223, 1.9226, I-C 2.0817 A, C-I-F 84.42, 85.59, 85.52, 85.91 (mean 85.36). The CIF is used. The paper's comparison: IF5 average I-F 187, CF3IF4 192, C6F5IF4 191 pm.

### frohn1995 — Pentafluorphenyliod(V)-Verbindungen. 2. Pentafluorphenyliodtetrafluorid C6F5IF4

<a id="frohn1995"></a>

> H. J. Frohn, S. Goerg, G. Henkel & M. Laege, 'Pentafluorphenyliod(V)-Verbindungen. 2. Pentafluorphenyliodtetrafluorid C6F5IF4', Z. Anorg. Allg. Chem. 621, 1251-1256 (1995)

| | |
| --- | --- |
| Identifier | [10.1002/zaac.19956210725](https://doi.org/10.1002/zaac.19956210725) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `frohn1995.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

Fig. 3 (selected distances and angles) read in German. C6F5IF4, 150 K, two independent molecules, a square pyramid with C6F5 apical and the IF4 group staggered: molecule 1a I-C 2.081 (7), I-F 1.929 (4) and 1.911 (4), C-I-F 84.7 and 83.9; molecule 1b I-C 2.088 (5), I-F 1.927, 1.910, 1.916 and 1.904 (4), C-I-F 84.3, 83.1, 84.9, 84.9 degrees; the mean C-I-F is 84.3 and 84.5 in the text; C6F5I has I-C 2.077 (4). The same paper compares C6F5IF2 (I-F 1.946 and 2.029, I-C 2.071 A). The held folder frohn1995_SI contains a cerium compound's CIF (CCDC 2181609), NOT this structure, so the printed values are what is used.

### bailly2000 — Pentafluorphenylioddifluorid: alternative Darstellungsmethoden, Molekuelstruktur und Eigenschaften

<a id="bailly2000"></a>

> F. Bailly, P. Barthen, W. Breuer, H.-J. Frohn, M. Giesen, J. Helber, G. Henkel & A. Priwitzer, 'Pentafluorphenylioddifluorid: alternative Darstellungsmethoden, Molekuelstruktur und Eigenschaften', Z. Anorg. Allg. Chem. 626, 1406-1413 (2000)

| | |
| --- | --- |
| Identifier | [10.1002/(sici)1521-3749(200006)626:6<1406::aid-zaac1406>3.0.co;2-9](https://doi.org/10.1002/(sici)1521-3749(200006)626:6<1406::aid-zaac1406>3.0.co;2-9) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-14 |
| Local copy | `bailly2000.pdf` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The deposited CIF (CCDC 139385, data block C6F7I, 150 K, R 0.024) computed: C6F5IF2, two independent molecules, free T-shapes: I-F 1.9595 and 2.0250, I-C 2.0684, F-I-F 171.58, C-I-F 85.44 and 86.23; I-F 1.9499 and 2.0324, I-C 2.0677, F-I-F 170.46, C-I-F 87.39 and 83.29. Two of the twelve molecules of the ArIF2 core row (the electron-poor aryl, at the short end of I-C).

### floerke2013 — U. Floerke, o-fluorophenyl-iodine difluoride dichloromethane solvate, CSD private communication, CCDC 938893…

<a id="floerke2013"></a>

> U. Floerke, o-fluorophenyl-iodine difluoride dichloromethane solvate, CSD private communication, CCDC 938893 (refcode UDOSEN), 2013

| | |
| --- | --- |
| Identifier | CCDC 938893 (CSD UDOSEN), a private communication, no paper |
| Status | shipped |
| Verification | citation |
| Verified | 2026-11-14 |
| Local copy | `cif files/UDOSEN_938893.cif` (not checked) |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The deposited CIF (SHELXL-97, 153 K, R 0.048; o-fluorophenyl-IF2 with a quarter of a CH2Cl2 per molecule) computed: one free T-shaped molecule, I-F 2.0137 and 2.0160, I-C 2.0515 A, F-I-F 169.02, C-I-F 84.21 and 84.81 degrees. One of the twelve molecules of the ArIF2 core row, the shortest I-C (an ortho fluorine). No paper describes it; the CSD terms forbid redistributing the file, so only these computed numbers are recorded.

### malatesta1973 — Protonated nitroxide radicals

<a id="malatesta1973"></a>

> V. Malatesta & K. U. Ingold, 'Protonated nitroxide radicals', J. Am. Chem. Soc. 95, 6404-6407 (1973)

| | |
| --- | --- |
| Identifier | [10.1021/ja00800a041](https://doi.org/10.1021/ja00800a041) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `malatesta1973.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. EPR of dialkyl nitroxides in strong acid: TEMPO is protonated (on oxygen) at Hammett H0 more negative than -7.5 and unprotonated above -3.7; between the two no EPR signal is seen because of line broadening from rapid proton exchange. The pKa of dialkyl nitroxides is estimated at -5.5 +/- 1 (the paper's own words, 'the pK_a for dialkyl nitroxides is -5.5 +/- 1'). A measurement in concentrated sulfuric acid, NOT an aqueous pKa. Backs the design document's statement that a nitroxide is not an ordinary amine-like base.

### sen2008 — Kinetics and mechanism for acid-catalyzed disproportionation of 2,2,6,6-tetramethylpiperidine-1-oxyl

<a id="sen2008"></a>

> V. D. Sen & V. A. Golubev, 'Kinetics and mechanism for acid-catalyzed disproportionation of 2,2,6,6-tetramethylpiperidine-1-oxyl', J. Phys. Org. Chem. 22, 138-143 (2009; published online 17 September 2008)

| | |
| --- | --- |
| Identifier | [10.1002/poc.1439](https://doi.org/10.1002/poc.1439) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `sen2008.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. pK(1HR) of protonated TEMPO = -5.8 +/- 0.3 (the minus sign is lost in the PDF text layer; konopko2022 Table 2 prints it as -5.8 +/- 0.3), from the acid-catalysed disproportionation kinetics in sulfuric acid. The -6.2 for 4-hydroxy-TEMPO that konopko2022 credits to this paper is NOT in the main text (the supplementary document sen2008_SI.doc was not opened). Medium: H2SO4, not water.

### konopko2022 — Mutual Activation of Two Radical Trapping Agents: Unusual Win-Win Synergy of Resveratrol and TEMPO during Scavenging of dpph radical in Methanol

<a id="konopko2022"></a>

> A. Konopko & G. Litwinienko, 'Mutual Activation of Two Radical Trapping Agents: Unusual Win-Win Synergy of Resveratrol and TEMPO during Scavenging of dpph radical in Methanol', J. Org. Chem. 87, 15530-15538 (2022)

| | |
| --- | --- |
| Identifier | [10.1021/acs.joc.2c02080](https://doi.org/10.1021/acs.joc.2c02080) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `konopko2022.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. Table 2 lists the pKa of TEMPOH.+ as -5.5 +/- 1 (Malatesta and Ingold) and -5.8 +/- 0.3 (Sen and Golubev) and of 4-OH-TEMPOH.+ as -6.2, with the footnote 'Both values determined in H2SO4'. Also TEMPOH pKa 12.9 (for diethylhydroxylamine in water) and TEMPOH2+ 7.36, 7.9, 7.5, 6.90: different species, not the protonated radical. The open-access route to the three values.

### voinov2024 — Measuring local pH at interfaces from molecular tumbling: a concept for designing EPR-active pH-sensitive labels and probes

<a id="voinov2024"></a>

> M. A. Voinov, N. Nunn, R. Rana, A. Davidsson, A. I. Smirnov & T. I. Smirnova, 'Measuring local pH at interfaces from molecular tumbling: a concept for designing EPR-active pH-sensitive labels and probes', Org. Biomol. Chem. 22, 3652-3667 (2024)

| | |
| --- | --- |
| Identifier | [10.1039/d4ob00167b](https://doi.org/10.1039/d4ob00167b) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `Voinov2024.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read for one statement: nitroxides undergo reversible protonation at the oxygen atom of the N-O radical moiety in concentrated acids or non-aqueous media. Supports 'a nitroxide is protonated on oxygen, not on nitrogen'. The supplementary file Voinov2024_SI.pdf was not read.

### warren2010 — Thermochemistry of Proton-Coupled Electron Transfer Reagents and its Implications

<a id="warren2010"></a>

> J. J. Warren, T. A. Tronic & J. M. Mayer, 'Thermochemistry of Proton-Coupled Electron Transfer Reagents and its Implications', Chem. Rev. 110, 6961-7001 (2010)

| | |
| --- | --- |
| Identifier | [10.1021/cr100085k](https://doi.org/10.1021/cr100085k) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `Warren2010.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Cited for the thermochemistry of TEMPOH and its radical cation (a very weak base, about -4 in acetonitrile according to the second-hand summary this entry was made from). The table was not opened, so no number here has been checked against the paper.

### herzberg1966 — G. Herzberg, Molecular Spectra and Molecular Structure III: Electronic Spectra and Electronic Structure of…

<a id="herzberg1966"></a>

> G. Herzberg, Molecular Spectra and Molecular Structure III: Electronic Spectra and Electronic Structure of Polyatomic Molecules, Van Nostrand Reinhold, 1966

| | |
| --- | --- |
| Identifier | Herzberg (1966), Molecular Spectra and Molecular Structure III, Van Nostrand Reinhold |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `Molecular Spectra and Molecular Structure_ Electronic -- Gerhard Herzberg -- 1966-01-01 -- Van Nostrand Reinhold.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`, `src/openchem/chem/open_shell_geometry.py` |

**Why it is reference only.** Held, and its two geometries now confirmed through NIST CCCBDB pages saved by the owner (the folder with the book's name and the suffix _DATA, 'Listing of experimental geometry data for CH3' and 'for NH2'): CH3 point group D3h, r(CH) 1.079 A, HCH 120 degrees, both credited to this book (1966Herzberg), with rotational constants A = B = 9.57789, C = 4.74202 cm-1 credited to Yamada, Hirota and Kawaguchi 1981 (yamada1981); NH2 point group C2v, r(NH) 1.024 A, HNH 103.4 degrees, rotational constants 23.72, 12.94, 8.16 cm-1, all credited to this book. The CCCBDB page does not say which bond-length convention (r0, rs, re) the printed values are. The book's own pages were NOT opened: these are NIST's transcriptions of it.

### jensen1988 — The potential surface and stretching frequencies of X 3B1 methylene (CH2) determined from experiment using the Morse oscillator-rigid bender internal dynamics Hamiltonian

<a id="jensen1988"></a>

> P. Jensen & P. R. Bunker, 'The potential surface and stretching frequencies of X 3B1 methylene (CH2) determined from experiment using the Morse oscillator-rigid bender internal dynamics Hamiltonian', J. Chem. Phys. 89, 1327-1332 (1988)

| | |
| --- | --- |
| Identifier | [10.1063/1.455184](https://doi.org/10.1063/1.455184) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `jensen1988.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`, `src/openchem/chem/open_shell_geometry.py` |

**Why it is reference only.** Read. Triplet CH2 equilibrium: r(CH) = 1.07530 (11) A (Table II, 'fitted'; the text says 1.0753 A) and rho_e = 46.0692 (21) degrees, the supplement of the HCH angle, so alpha_e = 133.931 degrees (derived here, not printed as such). Singlet-triplet splitting T0 = 3147 +/- 5 cm-1 (8.998 kcal/mol) and Te = 3223 cm-1 (9.215 kcal/mol).

### petek1989 — Analysis of CH2 a 1A1 (1,0,0) and (0,0,1) Coriolis-coupled states, a 1A1-X 3B1 spin-orbit coupling, and the equilibrium structure of CH2 a 1A1 state

<a id="petek1989"></a>

> H. Petek, D. J. Nesbitt, D. C. Darwin, P. R. Ogilby, C. B. Moore & D. A. Ramsay, 'Analysis of CH2 a 1A1 (1,0,0) and (0,0,1) Coriolis-coupled states, a 1A1-X 3B1 spin-orbit coupling, and the equilibrium structure of CH2 a 1A1 state', J. Chem. Phys. 91, 6566-6578 (1989)

| | |
| --- | --- |
| Identifier | [10.1063/1.457375](https://doi.org/10.1063/1.457375) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `petek1989.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`, `src/openchem/chem/open_shell_geometry.py` |

**Why it is reference only.** Read (abstract). Singlet CH2 a 1A1 equilibrium structure from Ae, Be, Ce = 19.8054 (206), 11.2489 (45), 7.2386 (36) cm-1: r_e = 1.107 A, theta_e = 102.4 degrees. No uncertainty is printed with the two structure numbers in the abstract.

### leopold1984 — Laser photoelectron spectroscopy of vibrationally relaxed CH2-: a reinvestigation of the singlet-triplet splitting in methylene

<a id="leopold1984"></a>

> D. G. Leopold, K. K. Murray & W. C. Lineberger, 'Laser photoelectron spectroscopy of vibrationally relaxed CH2-: a reinvestigation of the singlet-triplet splitting in methylene', J. Chem. Phys. 81, 1048-1050 (1984)

| | |
| --- | --- |
| Identifier | [10.1063/1.447741](https://doi.org/10.1063/1.447741) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `leopold1984.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. Revises the earlier photoelectron singlet-triplet splitting of at least 19.5 kcal/mol (hot bands had been mistaken for the origin) to about 9 kcal/mol (the text's own '~9 kcal/mol'); the 9.05 +/- 0.06 kcal/mol figure in the same paper is the far-infrared laser magnetic resonance measurement of another group, cited, not Leopold's.

### jacox1998 — Vibrational and Electronic Energy Levels of Polyatomic Transient Molecules. Supplement A

<a id="jacox1998"></a>

> M. E. Jacox, 'Vibrational and Electronic Energy Levels of Polyatomic Transient Molecules. Supplement A', J. Phys. Chem. Ref. Data 27, 115-393 (1998)

| | |
| --- | --- |
| Identifier | [10.1063/1.556017](https://doi.org/10.1063/1.556017) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `jacox1998_SUP-A.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held. Spectroscopic energy levels of transient molecules: for assignments and cross-checks, not a table of equilibrium geometries. The 1994 Monograph 3 it supplements is online at https://webbook.nist.gov/chemistry/polyatom/ and is not held as a file.

### jacox2003 — Vibrational and Electronic Energy Levels of Polyatomic Transient Molecules. Supplement B

<a id="jacox2003"></a>

> M. E. Jacox, 'Vibrational and Electronic Energy Levels of Polyatomic Transient Molecules. Supplement B', J. Phys. Chem. Ref. Data 32, 1-441 (2003)

| | |
| --- | --- |
| Identifier | [10.1063/1.1497629](https://doi.org/10.1063/1.1497629) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `jacox2003_SUP-B.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held. As jacox1998, for the later literature.

### ramachandran2008 — K. I. Ramachandran, G. Deepa & K. Namboori, Computational Chemistry and Molecular Modeling: Principles and…

<a id="ramachandran2008"></a>

> K. I. Ramachandran, G. Deepa & K. Namboori, Computational Chemistry and Molecular Modeling: Principles and Applications, Springer, Berlin, 2008

| | |
| --- | --- |
| Identifier | [10.1007/978-3-540-77304-7](https://doi.org/10.1007/978-3-540-77304-7) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `computational-chemistry-and-molecular-modeling-2008.pdf` (not checked) |
| Used by | `tests/test_open_shell.py`, `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read. Table 4.10 (PDF page 97): the benzyl radical's seven Hueckel levels alpha + 2.101, 1.259, 1.000, 0, -1.000, -1.259, -2.101 beta and the total energy 7 alpha + 8.721 beta; Table 4.11 the nonbonding orbital. The test holds the application's Hueckel result for benzyl to 8.72 beta (and recomputes it independently); the allyl value 2 sqrt(2) beta is arithmetic and was not read from a table.

### streitwieser1961 — A. Streitwieser Jr., Molecular Orbital Theory for Organic Chemists, Wiley, New York, 1961

<a id="streitwieser1961"></a>

> A. Streitwieser Jr., Molecular Orbital Theory for Organic Chemists, Wiley, New York, 1961

| | |
| --- | --- |
| Identifier | Streitwieser (1961), Molecular Orbital Theory for Organic Chemists, Wiley |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `molecular orbital theory_ for organic chemists -- andrew streitwieser, jr_1961.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held (a scan). The classic Hueckel text. The benzyl and allyl totals were checked against ramachandran2008 and an independent diagonalisation, not against a page of this book.

### jensen1990 — A remarkable large effect of spin contamination on calculated vibrational frequencies

<a id="jensen1990"></a>

> F. Jensen, 'A remarkable large effect of spin contamination on calculated vibrational frequencies', Chem. Phys. Lett. 169, 519-528 (1990)

| | |
| --- | --- |
| Identifier | [10.1016/0009-2614(90)85641-O](https://doi.org/10.1016/0009-2614(90)85641-O) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `jensen1990.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read (abstract and first page): even a small amount of spin contamination in UHF wavefunctions can change calculated vibrational frequencies substantially; <S**2> values of 0.785 and 0.787 are called small in the text. Cited for why an <S**2> figure is reported with an unrestricted result.

### yu2023 — Density-Corrected Density Functional Theory for Open Shells: How to Deal with Spin Contamination

<a id="yu2023"></a>

> H. Yu, S. Song, S. Nam, K. Burke & E. Sim, 'Density-Corrected Density Functional Theory for Open Shells: How to Deal with Spin Contamination', J. Phys. Chem. Lett. 14, 9230-9237 (2023)

| | |
| --- | --- |
| Identifier | [10.1021/acs.jpclett.3c02017](https://doi.org/10.1021/acs.jpclett.3c02017) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-11-15 |
| Local copy | `Yu2023.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Held (with its supporting-information folder). A modern discussion of spin contamination in open-shell DFT; cited as context, no number from it is used.

### yamada1981 — Diode laser study of the nu2 band of the methyl radical

<a id="yamada1981"></a>

> C. Yamada, E. Hirota & K. Kawaguchi, 'Diode laser study of the nu2 band of the methyl radical', J. Chem. Phys. 75, 5256-5264 (1981)

| | |
| --- | --- |
| Identifier | [10.1063/1.441991](https://doi.org/10.1063/1.441991) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-11-15 |
| Local copy | `yamada1981.pdf` (not checked) |
| Used by | `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

**Why it is reference only.** Read in part. The nu2 (out-of-plane bending) band of CH3 by diode laser spectroscopy at 606.4531, 681.6369 and 731.0757 cm-1; the vibration-rotation analysis supports a planar (or nearly planar, with no potential hump at the planar configuration) ground state, which is the D3h geometry the CCCBDB page lists. Ground-state B = 9.57789 (16) cm-1 and C = 4.74202 [67] cm-1 (Table), the rotational constants CCCBDB credits to this paper. The paper does not itself give a C-H length in the parts read.

### zhou2020 — Fundamental properties of TEMPO-based catholytes for aqueous redox flow batteries: effects of substituent groups and electrolytes on electrochemical properties, solubilities and battery performance

<a id="zhou2020"></a>

> W. Zhou, W. Liu, M. Qin, Z. Chen, J. Xu, J. Cao & J. Li, 'Fundamental properties of TEMPO-based catholytes for aqueous redox flow batteries: effects of substituent groups and electrolytes on electrochemical properties, solubilities and battery performance', RSC Advances 10, 21839-21844 (2020)

| | |
| --- | --- |
| Identifier | [10.1039/d0ra03424j](https://doi.org/10.1039/d0ra03424j) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-27 |
| Local copy | `zhou2020.pdf` (not checked) |
| Used by | `src/openchem/chem/solubility.py`, `benchmarks/open_shell/solubility_rule.py`, `docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md` |

### wager2010 — Moving beyond Rules: The Development of a Central Nervous System Multiparameter Optimization (CNS MPO) Approach To Enable Alignment of Druglike Properties

<a id="wager2010"></a>

> T. T. Wager, X. Hou, P. R. Verhoest & A. Villalobos, 'Moving beyond Rules: The Development of a Central Nervous System Multiparameter Optimization (CNS MPO) Approach To Enable Alignment of Druglike Properties', ACS Chemical Neuroscience 2010, 1, 435-449.

| | |
| --- | --- |
| Identifier | [10.1021/cn100008c](https://doi.org/10.1021/cn100008c) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-12-25 |
| Used by | `src/openchem/chem/mpo_scores.py` |

Bibliographic details (title, journal, volume, pages, year, first four authors) read from Crossref's record for
this DOI on 2026-12-25. The paper itself was not opened here: the implementation's breakpoints were fixed by a
documented worked example (aspirin, 5.75), and that check is recorded in `chem/mpo_scores.py`.

### gupta2019 — The Blood-Brain Barrier (BBB) Score

<a id="gupta2019"></a>

> M. Gupta, H. J. Lee, C. J. Barden & D. F. Weaver, 'The Blood-Brain Barrier (BBB) Score', Journal of Medicinal Chemistry 2019, 62, 9824-9836.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jmedchem.9b01220](https://doi.org/10.1021/acs.jmedchem.9b01220) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-12-25 |
| Used by | `src/openchem/chem/bbb_stereo.py` |

Bibliographic details read from Crossref's record for this DOI on 2026-12-25. The paper itself was not opened
here: only its five inputs are implemented, and the composite score is not, because its weight functions were not
available to check against a published worked example.

### swanson2024 — ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries

<a id="swanson2024"></a>

> K. Swanson, P. Walther, J. Leitz et al., 'ADMET-AI: a machine learning ADMET platform for evaluation of large-scale chemical libraries', Bioinformatics 2024, 40(7), btae416.

| | |
| --- | --- |
| Identifier | [10.1093/bioinformatics/btae416](https://doi.org/10.1093/bioinformatics/btae416) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-12-25 |
| Used by | `src/openchem/chem/admet_providers.py` |

Title, journal, volume, issue, year and the first three authors read from Crossref's record for this DOI on
2026-12-25, and the citation names only the first three authors. The paper was not opened here.
The accuracy figures this project quotes for the model are labelled as the model authors' own held-out numbers
and were not re-derived (`chem/admet_providers.py`, `benchmarks/admet/`).

## Datasets

### bradley2014 — Compounds with known Abraham descriptors

<a id="bradley2014"></a>

> J-C. Bradley, W. E. Acree Jr & A. S. I. D. Lang, 'Compounds with known Abraham descriptors', figshare 2014.

| | |
| --- | --- |
| Identifier | [10.6084/m9.figshare.1176994](https://doi.org/10.6084/m9.figshare.1176994) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Licence | CC BY 4.0 |
| Used by | `src/openchem/chem/data/abraham_solutes.json`, `src/openchem/chem/abraham.py`, `tools/build_abraham_tables.py` |

2193 solute descriptor sets after two quality gates, and the second is a
trap: a `donotuse` column with a written reason (6 rows), and **-123 as a
missing-value sentinel** (513 rows), which `float()` reads as a perfectly
ordinary number. A single leak puts a wildly negative descriptor into a
prediction that still looks like a prediction.

432 InChIKeys appear more than once and only 51 of those groups agree
exactly; merged by median with the per-descriptor spread kept and
propagated into a stated uncertainty. Acetanilide settles the design --
three rows give S = 3.61, 1.54, 1.37 and the FIRST is the outlier, so 'take
the first row' would have shipped it.

### llinas2008 — Solubility Challenge: Can You Predict Solubilities of 32 Molecules Using a Database of 100 Reliable Measurements?

<a id="llinas2008"></a>

> A. Llinas, R. C. Glen & J. M. Goodman, 'Solubility Challenge: Can You Predict Solubilities of 32 Molecules Using a Database of 100 Reliable Measurements?', J. Chem. Inf. Model. 2008.

| | |
| --- | --- |
| Identifier | J. Chem. Inf. Model. 2008, 48, 1289-1303 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `benchmarks/solubility/fetch.py`, `benchmarks/solubility/score.py` |

The data is reached through AqSolDB's `dataset-I` ([source:aqsoldb]) rather
than from the paper, so no claim of ours is checked against it -- but the
CITATION is now verified, from reference (2) of [source:llinas2020], where
the same authors cite their own earlier paper as "J. Chem. Inf. Model.
2008, 48, 1289-1303". 94 rows of intrinsic solubility by one
consistent method on druglike compounds; it post-dates ESOL's 2004 fit,
which is what makes it usable as a test set at all.

Scoring it exposed a defect in this project's own scorer: three compounds
appear under one InChIKey as two solid forms (chlorprothixene form I and
form II, -6.75 and -5.87), and both were being scored -- counting them
twice AND charging the polymorph gap, up to 0.88 log, to the model as
prediction error. Refusing them moved every published figure.

### llinas2020 — Findings of the Second Challenge to Predict Aqueous Solubility

<a id="llinas2020"></a>

> A. Llinas, I. Oprisiu & A. Avdeef, 'Findings of the Second Challenge to Predict Aqueous Solubility', J. Chem. Inf. Model. 2020, Table 1.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.0c00701](https://doi.org/10.1021/acs.jcim.0c00701) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Local copy | `llinas2020.pdf` (not checked) |
| Used by | `benchmarks/solubility/extract_sc2.py`, `docs/VALIDATION.md` |

EXTRACTING TABLE 1 FROM THE PDF NEEDED AN ACCEPTANCE TEST, AND THE PAPER
SUPPLIES ONE. The table closes with a Min/Max/Mean row. The first
extraction produced a perfectly plausible 129 rows by running past the end
of Table 1 into Table 2 -- the 'contentious' set, interlab SD 0.62 --
silently mixing two data qualities. Recomputing the summary row caught it;
the count alone would not have, because 129 looks as reasonable as 100. Two
further defects fell out of the same check: a row split across a page break
(bromazepam), and a melting point carrying a footnote marker (`193b`).

It supplies this endpoint's noise floor, with a distinction worth keeping:
the interlaboratory SD of ~0.17 log is stated by this paper directly, while
the CheqSol-against-shake-flask RMSE = 0.34 carries a citation marker in
its own text and belongs to its reference (5), Avdeef, ADMET & DMPK 2019,
7, 210-219. Quoting 0.34 as this paper's measurement would be one
attribution too far. It also gives a baseline: on the
same 73 compounds the General Solubility Equation scores RMSE 1.18 against
ESOL's 1.26, and the GSE needs a MEASURED melting point this app does not
have. So 'the endpoint is hard' rather than 'our model is poor'.

Its interlaboratory mean for aspirin (-1.67 over 16 sources) OVERTURNED a
claim this project had shipped, which rested on an ESOL-era value of -2.19.

### kwon2023 — DELTA50: A Highly Accurate Database of Experimental 1H and 13C NMR Chemical Shifts Applied to DFT Benchmarking

<a id="kwon2023"></a>

> Y. Kwon et al., 'DELTA50: A Highly Accurate Database of Experimental 1H and 13C NMR Chemical Shifts Applied to DFT Benchmarking', Molecules 2023, 28, 2449.

| | |
| --- | --- |
| Identifier | [10.3390/molecules28062449](https://doi.org/10.3390/molecules28062449) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Licence | CC BY 4.0 |
| Used by | `benchmarks/nmr/delta50.py` |

50 small molecules, assigned 13C in CDCl3, read from
`DELTA50_benchmark.xlsx` in the paper's supplementary archive: 600 MHz,
<=10 mM, TMS internal reference, ambiguities resolved by
gCOSY/gHSQC/gHMBC.

CHOSEN BECAUSE IT IS NOT CIRCULAR. nmrshiftdb2 ([source:nmrshiftdb2]) IS
the lookup's index, so scoring the lookup against it would measure
memorisation.

### nubase2020 — The NUBASE2020 evaluation of nuclear physics properties

<a id="nubase2020"></a>

> F. G. Kondev, M. Wang, W. J. Huang, S. Naimi & G. Audi, 'The NUBASE2020 evaluation of nuclear physics properties', Chinese Physics C 45, 030001 (2021).

| | |
| --- | --- |
| Identifier | [10.1088/1674-1137/abddae](https://doi.org/10.1088/1674-1137/abddae) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-18 |
| Local copy | `Kondev_2021_Chinese_Phys._C_45_030001.pdf` (not checked) |
| Used by | `tools/build_nuclide_table.py`, `src/openchem/chem/data/nuclides.json`, `src/openchem/chem/data/nubase_4.mas20.txt`, `src/openchem/chem/nuclides.py`, `src/openchem/chem/decay.py` |

Every ground-state nuclear property this application knows: half-life,
decay modes with branchings, natural abundance, spin and parity, mass
excess. 5,684 nuclear states -- 3,557 ground states and 2,127 isomers --
from the 5,685 rows of the electronic table that carry an element.

**THE LICENCE IS THREE SEPARATE CLAIMS, because a paper's licence does not
automatically licence a separately distributed data file.** They are
distinct works, and inferring one from the other is the provenance mistake
this project has spent whole commits undoing -- see the electronegativity
correction under [source:crc_handbook].

  1. THE ARTICLE IS CC BY 3.0, verbatim from page 030001-1: "Content from
     this work may be used under the terms of the Creative Commons
     Attribution 3.0 licence. Any further distribution of this work must
     maintain attribution to the author(s) and the title of the work,
     journal citation and DOI."
  2. THE ARTICLE CONTAINS THIS TABLE. Table I, "The NUBASE2020 table",
     runs about 160 of the paper's 181 pages, and U-238 was cross-checked
     against the electronic parse: `4.463 Gy`, `IS=99.2742 10; A=100;
     SF=5.44e-5 7; 2B-=2.2e-10 3`, identical. **That establishes the
     correspondence, not that all 5,843 rows are byte-identical** -- one
     row cannot, and the claim is written no wider than the check.
  3. THE ELECTRONIC FILE CARRIES A CITATION REQUEST, not a licence grant.
     The AMDC page says "any work that will use the file should make
     reference to this paper and not to the electronic files."

So the shipped table reproduces values published under CC BY 3.0 and is
attributed accordingly -- authors, title, journal citation and DOI -- which
is also exactly what AMDC asks for, so the two obligations are one action.
**This entry does not assert that the data file itself is CC BY.**

`verification = "citation_and_claim"`: the citation is confirmed from the
PDF in Sci Downloads, and the claim is the generator's acceptance block --
U-238 at 4.463 Gy and 99.2742%, Po-209 at 124 y, C-14 at 5,700 y, Tc-99 at
2.11e5 y, and exactly 253 stable GROUND STATES -- 254 rows in the table
carry `stbl`, the extra being Ta-180m, the one naturally occurring isomer,
which is named in the acceptance rather than tolerated by a loosened
bound.

THE SOURCE SNAPSHOT IS COMMITTED, NOT FETCHED. `nubase_4.mas20.txt` sits
beside the generated JSON and `--check` never touches the network: an
upstream that can change under CI would turn runs red with nothing in this
repository having moved, and a hash alone says which bytes were expected
without giving a future reader the bytes to regenerate from. The manifest
records the sha256 (which bytes) and the revision (which scientific
release) -- the second being what answers "why does this disagree with
NUBASE2024".

EVERY STATE SHIPS, AND THE COUNTS ARE DERIVED. 5685 source rows split
3558 ground / 2127 isomer, one row excluded (the free neutron, which
NUBASE lists as Z=0 and which is not an element), 5684 shipped. The
generator counts all five and refuses to build if the arithmetic does not
close, because an earlier draft carried the figures as prose and left a
reader wondering which of 5684 and 5685 was the typo.

**THIS ENTRY PREVIOUSLY SAID GROUND STATES ONLY**, on the reasoning that a
molfile cannot express Tc-99m as distinct from Tc-99 so isomer rows would
be data nothing could reach. The first half is still true and is now a
REFUSAL in the write path rather than an absence in the data: the
half-life and decay modes of Tc-99m are exactly what the Isotopes tab
exists to show, and the decay chart draws its chain. The free-neutron
exclusion is unchanged and is still a build-time invariant.

TWO NOTATIONS THE GRAMMAR HAD NEVER SEEN CAME IN WITH THE ISOMERS, and
both were caught by the build refusing rather than by review. `IT`
(isomeric transition) appears on 1,471 rows and is now in the grammar. A
single row -- Pd-126p -- writes `B=72 8`, a beta decay with no sign, and
is REFUSED rather than inferred: the sign decides the daughter, and
NUBASE's format header documents no mode vocabulary to appeal to.

THE STATE SUFFIX IS READ FROM THE SOURCE'S OWN NAME FIELD, not derived
from the state index -- a table mapping 1 to `m` would be a second
implementation of somebody else's notation. Measured across all 2,127,
the two are one-to-one: 1 m, 2 n, 3 p, 4 q, 5 r, 6 x, 8 i, 9 j.

### aqsoldb — AqSolDB, a curated reference set of aqueous solubility and 2D descriptors for a diverse set of compounds

<a id="aqsoldb"></a>

> M. C. Sorkun, A. Khetan & S. Er, 'AqSolDB, a curated reference set of aqueous solubility and 2D descriptors for a diverse set of compounds', Scientific Data 2019, 6:143.

| | |
| --- | --- |
| Identifier | [10.1038/s41597-019-0151-1](https://doi.org/10.1038/s41597-019-0151-1) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `aqsoldb.pdf` (not checked) |
| Used by | `benchmarks/solubility/fetch.py`, `benchmarks/solubility/README.md` |

Verified from the paper: Scientific Data (2019) 6:143,
doi 10.1038/s41597-019-0151-1, by Sorkun, Khetan and Er. The title and
volume had been added here from memory, removed as unverifiable, and are
now restored from the source. **The removal was still right**: at the time
nothing distinguished that guess from the one that put a different paper's
title on [source:avdeef2020], and only reading the source can tell those
apart afterwards.

The data itself is still fetched from `https://github.com/mcsorkun/AqSolDB`.

DOWNLOADED PARTLY IN ORDER TO SUBTRACT IT. AqSolDB is a merge of nine
sources, and TWO of them make it dangerous as an evaluation set:

  dataset-G  is Delaney's own ESOL fitting set ([source:delaney2004]),
             so scoring ESOL on AqSolDB scores a model on its own fit
  the merge  is the ADMET sidecar's training set, so scoring that model
             on it measures memorisation

The first was the one nobody suspected -- refusing to score the sidecar on
its own training data was in the plan; the fact that the OTHER model's
training data was hiding inside the same file was not. 14 of 94 rows share
an InChIKey with `dataset-G` and are dropped. An evaluation set assembled
from other people's datasets inherits ALL of their provenance.

`dataset-I` is the Solubility Challenge ([source:llinas2008]).

### ons_solubility — Open Notebook Science Challenge Solubility Dataset

<a id="ons_solubility"></a>

> J-C. Bradley, R. Guha, B. Hooker, S. J. Koch, A. S. I. D. Lang, C. Neylon et al., 'Open Notebook Science Challenge Solubility Dataset', figshare.

| | |
| --- | --- |
| Identifier | [10.6084/m9.figshare.1514952](https://doi.org/10.6084/m9.figshare.1514952) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | CC BY 4.0 |
| Used by | `benchmarks/solubility/nonaqueous.py` |

The non-aqueous benchmark's data, and the only reason that benchmark can
defend itself at all: the set carries a CITATION column, so rows from
Abraham or Acree publications can be dropped -- 1998 of 9536, 21%.

That defence is PARTIAL and the leakage is structural. Abraham's solvent
coefficients ([source:bradley2015]) were fitted to measured solubilities,
so the endpoint being scored IS the endpoint they were fitted to. The
de-leaking is measured in both directions: `--keep-leaked` improves the
shift arm from 0.29 to 0.21 MAE, which is the coefficients looking 28%
better on data they were fitted to.

### nmrshiftdb2 — Facilitating quality control for spectra assignments of small organic molecules: nmrshiftdb2 - a free in-house NMR database with integrated LIMS for academic service laboratories

<a id="nmrshiftdb2"></a>

> S. Kuhn & N. E. Schlorer, 'Facilitating quality control for spectra assignments of small organic molecules: nmrshiftdb2 - a free in-house NMR database with integrated LIMS for academic service laboratories', Magn. Reson. Chem. 2015, 53, 582-589.

| | |
| --- | --- |
| Identifier | [10.1002/mrc.4263](https://doi.org/10.1002/mrc.4263) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `kuhn2015.pdf` (not checked) |
| Used by | `src/openchem/services/nmr_database_setup.py`, `src/openchem/chem/nmr_database.py`, `src/openchem/chem/hose_codes.py` |

Downloaded on demand (~152 MB), indexed, then the download is discarded.
IT IS THE HOSE-CODE LOOKUP'S OWN INDEX, so it is circular as ground truth
and nothing is scored against it -- see [source:kwon2023], which exists for
that reason.

**THE PROJECT'S OWN SITE IS THE ONE PLACE THIS IS NOT AVAILABLE**, which is
why three attempts at it failed: the SourceForge page states only that "the
data is published under an open content license" without naming which and
gives no citation, the web front end at nmr.uni-koeln.de serves a Jetspeed
login form rather than an about page, and its help path 404s. The citation
lives in the literature instead.

Two further references for the same database, both now held locally and
read:

    Kuhn, Kolshorn, Steinbeck & Schlorer, "Twenty years of nmrshiftdb2: A
    case study of an open database for analytical chemistry", Magn. Reson.
    Chem., doi 10.1002/mrc.5418. **FOUR AUTHORS, not the two a search
    result gave** -- Kolshorn and Steinbeck were dropped by the summary and
    restored from the paper. A secondary source is not more reliable than
    the document for something as mechanical as an author list.

    Steinbeck, Krause & Kuhn, "NMRShiftDB - Constructing a Free Chemical
    Information System with Open-Source Components", J. Chem. Inf. Comput.
    Sci., doi 10.1021/ci0341363 (`steinbeck2003.pdf`) -- the original
    database this one succeeded, from the Max-Planck-Institute of Chemical
    Ecology, Jena

THE LICENCE IS STILL ONLY "OPEN CONTENT" and is not pinned to a named
licence by anything read so far.

### tdc_admet — Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug Discovery and Development

<a id="tdc_admet"></a>

> Therapeutics Data Commons, 'Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug Discovery and Development', NeurIPS 2021. Author list not established -- see note.

| | |
| --- | --- |
| Identifier | <https://tdcommons.ai/> |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-17 |
| Used by | `benchmarks/admet/README.md`, `README.md` |

**Why it is reference only.** Named as the shipped ADMET sidecar's training set so its accuracy figures
can be read correctly -- they are the vendor's held-out numbers, not ours,
and the model trained on all of TDC. Nothing here is scored against it.

Title and venue read from tdcommons.ai, which names its primary publication
as "Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug
Discovery and Development", NeurIPS 2021, and a companion "Artificial
Intelligence Foundation for Therapeutic Science", Nature Chemical Biology
2022. **The author list is not on that page and is not recorded here** --
supplying one from memory is the mistake that put a different paper's title
on [source:avdeef2020].

The original plan's route to this data did not work and the failure was
misleading: TDC's Harvard Dataverse returned 403, and PyTDC then cached the
0-byte failure as a 'local copy', so every retry reported 'Found local
copy...' before failing -- which reads as a code bug rather than an outage.

### cod — Crystallography Open Database (COD).

<a id="cod"></a>

> Crystallography Open Database (COD).

| | |
| --- | --- |
| Identifier | <https://www.crystallography.net/cod/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | public domain, by COD's own statement, except where a deposition says otherwise |
| Used by | `tests/fixtures/cif/SOURCES.md`, `spikes/crystallography/halite.cif` |

Six real depositions are committed as CIF parser fixtures. They are worth
more than any fixture this project could author because each states its own
`_cell_volume` and `_exptl_crystal_density_diffrn`, computed by the
depositor's software -- so reproducing those two numbers exercises parsing,
symmetry expansion, wrapping, deduplication, composition and cell volume
AGAINST A VALUE THIS PROJECT DID NOT PRODUCE.

Five are public domain. 1569411 is NOT and requires attribution to
[source:bravetti2023].

### rcsb_pdb — RCSB Protein Data Bank.

<a id="rcsb_pdb"></a>

> RCSB Protein Data Bank.

| | |
| --- | --- |
| Identifier | <https://www.rcsb.org/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `src/openchem/services/receptor_library_service.py`, `src/openchem/chem/receptor_library.py`, `benchmarks/assembly/build.py` |

Source of the 49 curated docking receptors, downloaded on demand rather
than committed, and of the biological-assembly gate's reference structures.
RCSB's own pre-generated assemblies are the oracle the assembly builder is
scored against -- every buildable entry matches on every atom to the written
digit.

### llinas2019 — Solubility Challenge Revisited after Ten Years, with Multilab Shake-Flask Data, Using Tight (SD ~0.17 log) and Loose (SD ~0.62 log) Test Sets

<a id="llinas2019"></a>

> A. Llinas & A. Avdeef, 'Solubility Challenge Revisited after Ten Years, with Multilab Shake-Flask Data, Using Tight (SD ~0.17 log) and Loose (SD ~0.62 log) Test Sets', J. Chem. Inf. Model. 2019, 59, 3036.

| | |
| --- | --- |
| Identifier | [10.1021/acs.jcim.9b00345](https://doi.org/10.1021/acs.jcim.9b00345) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-16 |
| Local copy | `llinas2019.pdf` (not checked) |
| Used by | `benchmarks/solubility/README.md`, `CLAUDE.md` |

**Why it is reference only.** This project takes its Solubility Challenge 2 data from Table 1 of
[source:llinas2020], not from here, so nothing is scored against this
paper. It is registered because it is where the TIGHT and LOOSE sets come
from -- their names, their membership and the SD ~0.17 / ~0.62 figures that
characterise them are this paper's, and the 2020 paper reports findings ON
them.

FOUND BY VERIFICATION, NOT BY THE ORIGINAL SWEEP. `llinas2019.pdf` sat in
the archive and was assumed to be the 2008 challenge; it is a third,
distinct paper. Without it the tight/loose vocabulary that
`benchmarks/solubility/` and CLAUDE.md both use has no source at all, and
the SD 0.17 figure looks like it originates in the 2020 paper.

Title, authors and DOI read from the PDF, and corroborated by reference (1)
of [source:llinas2020], which supplies the volume and page.

### hopfinger2009 — Findings of the challenge to predict aqueous solubility

<a id="hopfinger2009"></a>

> A. J. Hopfinger, E. X. Esposito, A. Llinas, R. C. Glen & J. M. Goodman, 'Findings of the challenge to predict aqueous solubility', J. Chem. Inf. Model. 2009, 49, 1-5.

| | |
| --- | --- |
| Identifier | J. Chem. Inf. Model. 2009, 49, 1-5 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `benchmarks/solubility/extract_avdeef_sets.py`, `benchmarks/solubility/README.md`, `docs/VALIDATION.md` |

The underlying source of external test set A2, which this project reaches
through Avdeef's appendix ([source:avdeef2020]) rather than from the paper.
23 rows survive de-leaking and yield 7 bases -- under the minimum of 10 to
serve as a held-out side, which is why it could only join the fit pool and
why more data did not rescue the base-bias experiment.

Citation confirmed from reference (3) of [source:llinas2020]. Independent of
Delaney's fit as far as the source states.

### yalkowsky_banerjee1992 — Aqueous Solubility: Methods of Estimation for Organic Compounds

<a id="yalkowsky_banerjee1992"></a>

> S. H. Yalkowsky & S. Banerjee, 'Aqueous Solubility: Methods of Estimation for Organic Compounds', Marcel Dekker Inc., New York, 1992.

| | |
| --- | --- |
| Identifier | 978-0-8247-8615-1 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `mackay1993.pdf` (not checked) |
| Used by | `benchmarks/solubility/extract_avdeef_sets.py`, `benchmarks/solubility/README.md`, `docs/VALIDATION.md` |

**`local` IS A REVIEW OF THE BOOK, NOT THE BOOK**, and the distinction is
kept deliberately. `mackay1993.pdf` is journal back matter from January
1993 carrying D. Mackay's (Institute for Environmental Studies, University
of Toronto) review, which states the publisher, year, price and **ISBN
0-8247-8615-7** -- independently confirming the bibliographic record found
via search. It is not the contents, which is why this stays `citation` and
not `citation_and_claim`.

**AND THE REVIEW EXPLAINS A FINDING IN THIS PROJECT'S OWN BENCHMARK.** It
notes that "regrettably there is no treatment of dissociating or ionizing
solutes such as phenols or amines". External test set A1 is drawn from this
book and yields **zero bases** -- a fact `benchmarks/solubility/` records as
an obstacle without explaining it. The book excludes ionizing solutes by
design, so A1 could not have contained bases. That is the reason, from the
source, for a number this project had only observed.

The underlying source of external test set A1, reached through Avdeef's
appendix ([source:avdeef2020]). A classic compilation of industrial and
agrochemical solubility -- which is the chemistry ESOL was fitted on, and
duly **74% of it is inside ESOL's own training set** (14 of 19 rows share an
InChIKey with Delaney's fit). It yields zero bases.

IT IS A BOOK, WHICH IS WHY NO DOI SEARCH COULD EVER HAVE FOUND IT.
ISBN-10 0-8247-8615-7. Nothing beyond the author-year string was recorded
anywhere in this repository, and the guess that it was a book rather than
an article turned out right -- which is not the same as having been
entitled to record it as one.

**PAGE COUNT DELIBERATELY OMITTED.** Two independent reviews give different
figures -- 272 pp and vi + 263 pp -- which is ordinary (front matter
counted or not) and not worth asserting either way.

The A1 finding that rests on this book -- "74% inside ESOL's own training
set" -- remains a claim about its CONTENTS that nothing here has checked,
which is why `verification` stops at `citation`.

### chembl_schema — ChEMBL 37 schema documentation, table COMPOUND_PROPERTIES (EMBL-EBI).

<a id="chembl_schema"></a>

> ChEMBL 37 schema documentation, table COMPOUND_PROPERTIES (EMBL-EBI).

| | |
| --- | --- |
| Identifier | <https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/schema_documentation.txt> |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-19 |
| Used by | `src/openchem/chem/descriptor_providers.py`, `src/openchem/domain/calculator.py` |

WHICH PROPERTIES DESCRIBE THE PARENT: "all but FULL_MWT and FULL_MOLFORMULA
are calculated on the parent structure" (COMPOUND_PROPERTIES, read from the
chembl_37 schema_documentation.txt on 2026-09-19). The table lists ALogP,
HBA, HBD, PSA, RTB, the rule-of-three and rule-of-five, aromatic rings, heavy
atoms, QED and NP-likeness on the parent, and FULL_MWT and FULL_MOLFORMULA on
the full salt. That is the split `RDKitDescriptorProvider.compute` makes, and
the one rule every calculator's `CalculatorScope` follows.

### zenodo7797465 — USPTO-based ONNX models

<a id="zenodo7797465"></a>

> L. Saigiridharan, 'USPTO-based ONNX models', Zenodo 2023.

| | |
| --- | --- |
| Identifier | [10.5281/zenodo.7797465](https://doi.org/10.5281/zenodo.7797465) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Licence | CC BY 4.0 |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md`, `benchmarks/synthesis/PREREGISTRATION.md` |

**Why it is reference only.** THE ONNX POLICY AND FILTER MODELS aizynthfinder's download_public_data installs (uspto_model.onnx 91,518,243 bytes, uspto_filter_model.onnx 16,788,859, uspto_ringbreaker_model.onnx 15,036,094; sizes confirmed by the download). The record's licence field is CC-BY-4.0; its description is only 'the USPTO models converted as ONNX', so what they were trained on, and whether the PaRoutes reference reactions were excluded, is NOT stated.

### zenodo7341155 — PaRoutes 2.0 and USPTO-based models

<a id="zenodo7341155"></a>

> S. Genheden, 'PaRoutes 2.0 and USPTO-based models', Zenodo 2022.

| | |
| --- | --- |
| Identifier | [10.5281/zenodo.7341155](https://doi.org/10.5281/zenodo.7341155) |
| Status | reference only |
| Verification | citation + claim |
| Verified | 2026-10-19 |
| Licence | CC BY 4.0 |
| Used by | `docs/SYNTHESIS_HELPER_DESIGN.md`, `benchmarks/synthesis/PREREGISTRATION.md` |

**Why it is reference only.** THE PaRoutes ROUTE SETS, STOCKS, TEMPLATE LIBRARIES AND A KERAS MODEL: ref_routes_n1.json (64 MB), ref_routes_n5.json (82 MB), targets_n1.txt and targets_n5.txt, stock_n1.txt and stock_n5.txt, uspto_unique_templates.csv.gz (3.3 MB, confirmed by the download), uspto_keras_model.hdf5 (275 MB). Licence field CC-BY-4.0 as the record states; the licence of the underlying USPTO extraction is not restated on this record.

### atct1228 — Active Thermochemical Tables (ATcT), Thermochemical Network version 1.228: enthalpies of formation of 3,455…

<a id="atct1228"></a>

> Active Thermochemical Tables (ATcT), Thermochemical Network version 1.228: enthalpies of formation of 3,455 species at 0 K and 298.15 K, with uncertainties; Argonne National Laboratory (page generated 2026-10-22).

| | |
| --- | --- |
| Identifier | <https://atct.anl.gov/Thermochemical%20Data/version%201.228/index.php> |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-22 |
| Local copy | `ATcT Thermochemical Values ver. 1.228.htm` (not checked) |
| Used by | `src/openchem/chem/bond_dissociation.py`, `docs/explainers/thermochemistry.md`, `benchmarks/restart_v2/PREREGISTRATION.md`, `benchmarks/bde_heldout/extract_atct.py` |

**Why it is reference only.** THE REFERENCE VALUES OF THE HELD-OUT BOND-DISSOCIATION ARM: `benchmarks/bde_heldout/extract_atct.py` parses the saved page (3,455 species rows, kJ/mol at 298.15 K) and combines a parent's, a radical's and the hydrogen atom's enthalpies of formation into DH298 and its uncertainty. The arithmetic was checked against the 22 bonds Blanksby and Ellison also give: ATcT minus theirs is -0.11 kcal/mol on average, within 0.2 for every reference held to 0.1 or better, beyond three combined uncertainties for one bond (propene's allylic C-H, 87.50 against 88.8). Nothing is shipped from it yet; it backs a benchmark's reference column.

### salt_ion_catalog — OpenChem Studio v1 salt ion catalog: named common ions as canonical SMILES for composition, not a…

<a id="salt_ion_catalog"></a>

> OpenChem Studio v1 salt ion catalog: named common ions as canonical SMILES for composition, not a pharmaceutical list.

| | |
| --- | --- |
| Identifier | OpenChem Studio v1 salt ion catalog |
| Status | shipped |
| Verification | citation |
| Verified | 2026-11-11 |
| Used by | `src/openchem/chem/data/ionic_species.json` |

STRUCTURES ONLY. Each row is a named ion's graph and its parent, so Mode A
workflow 2 and the catalog agree on identity. No pKa numbers. Not safety or
acceptability. Hydrogen sulfate and sulfate are different rows.

### salt_hydrate_catalog — OpenChem Studio v1 salt hydrate catalog: listed water counts for two binary ion pairs (copper sulfate…

<a id="salt_hydrate_catalog"></a>

> OpenChem Studio v1 salt hydrate catalog: listed water counts for two binary ion pairs (copper sulfate pentahydrate n=5, calcium sulfate dihydrate n=2), keyed by fragment identity, not a crystal-phase list.

| | |
| --- | --- |
| Identifier | OpenChem Studio v1 salt hydrate catalog |
| Status | shipped |
| Verification | citation |
| Verified | 2026-12-26 |
| Used by | `src/openchem/chem/data/salt_hydrates.json` |

LISTED n ONLY. Each row is a cited hydrate water count for one cation
identity and one anion identity. The catalog never invents water, never
feeds charge balance, and a match is not a crystal formula unit.

### nist_cccbdb_geometries — NIST Computational Chemistry Comparison and Benchmark Database (CCCBDB), NIST Standard Reference Database…

<a id="nist_cccbdb_geometries"></a>

> NIST Computational Chemistry Comparison and Benchmark Database (CCCBDB), NIST Standard Reference Database 101, experimental geometry pages, read 2026-11-13.

| | |
| --- | --- |
| Identifier | <https://cccbdb.nist.gov/> |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-11-13 |
| Used by | `src/openchem/chem/vsepr_geometry.py`, `tests/test_vsepr_geometry.py`, `docs/HYPERVALENT_COVERAGE_DESIGN.md` |

The compilation behind the rows of `chem/vsepr_geometry.py` that are NOT from a held paper: PCl5 (Gurvich 1989; axial 2.124,
equatorial 2.020 A; added with the second pass) and, from the first pass, ClF3 (Muller 2001,
re), BrF3 (Magnuson 1957), XeF2 (Burger and Ma 1993, re), XeF4 (Burger, Ma, Breidung and Thiel 1996, r0), SF4 (Tolles
and Gwinn 1962), SF6 (Kuchitsu 1998) and PF5 (Gurvich, Veyts and Alcock 1989). Each number was read from the page of
that molecule's experimental geometry. The ORIGINAL papers are not held (only the 2001 ClF3 and the 1962 SF4 abstracts
were seen), so a number here is checked against the compilation and not against the paper that measured it.

Two CCCBDB entries are NOT usable as they stand and were not used: ClF5 (lists D3h, one length and 86.5 degrees; the
original, now held, shows one length is an assumption) and IF5/IF7 (no coordinate data). Its XeF6 and XeOF4 pages were
not served for the CAS numbers tried. CCCBDB's "axial"/"on axis" wording is not consistent between molecules, so the
classes in the module are the VSEPR ones, not CCCBDB's labels.

## Legal texts

### cwc_annex_on_chemicals — Convention on the Prohibition of the Development, Production, Stockpiling and Use of Chemical Weapons and on…

<a id="cwc_annex_on_chemicals"></a>

> Convention on the Prohibition of the Development, Production, Stockpiling and Use of Chemical Weapons and on their Destruction (CWC), Annex on Chemicals, Schedules 1, 2 and 3.

| | |
| --- | --- |
| Identifier | CWC Annex on Chemicals (entered into force 1997-04-29) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Used by | `src/openchem/chem/data/regulatory/sources/cwc_schedule_1.json`, `src/openchem/chem/data/regulatory/sources/cwc_schedule_2.json`, `src/openchem/chem/data/regulatory/sources/cwc_schedule_3.json` |

These rulesets carry their own per-rule provenance and are NOT given a
`source_key` -- `legal.quote` holds the regulation's actual words and
`legal.cited_identifiers` its printed CAS numbers, governed by
`src/openchem/chem/data/regulatory/sources/README.md` and its build. A
second provenance mechanism beside a working one is how two accounts drift
apart.

The rule that matters there: an identity is resolved from the statute's
CAS, never from its name. Over the 27 named chemicals of Schedules 2 and 3,
a name resolver disagreed with the CAS twice, and both look perfectly
successful if you only ask whether the name resolved -- 'sulphur
monochloride' and 'dimethyl phosphite' both resolve to the wrong molecular
formula, in two different ways.

### dea_listed_chemicals — US Drug Enforcement Administration, List I and List II chemicals (21 CFR 1310.02).

<a id="dea_listed_chemicals"></a>

> US Drug Enforcement Administration, List I and List II chemicals (21 CFR 1310.02).

| | |
| --- | --- |
| Identifier | 21 CFR 1310.02 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `src/openchem/chem/data/regulatory/sources/dea_listed_chemicals.json` |

The whole DEA list is UNDATED at both rule and ruleset level -- 47 of the
91 shipped rules. An undated rule is NOT date-filtered, and that wording is
load-bearing: treating an absent date as 'never applicable' would silently
empty a majority of the screen while looking exactly like a substance that
is not listed.

### osha_1910_1000 — United States Code of Federal Regulations, Title 29, Part 1910, Section 1910.1000, Table Z-1 (Limits for Air…

<a id="osha_1910_1000"></a>

> United States Code of Federal Regulations, Title 29, Part 1910, Section 1910.1000, Table Z-1 (Limits for Air Contaminants). Text as served by the Electronic Code of Federal Regulations.

| | |
| --- | --- |
| Identifier | 29 CFR 1910.1000 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-09 |
| Used by | `src/openchem/chem/data/regulatory/sources/osha_table_z1.json`, `tools/extract_osha_z1.py` |

A REGULATION, NOT A STATUTE -- a rule made under the OSH Act. This project's
'an identity comes from the CAS the statute prints' note was written about
the CWC Annex, an actual treaty text, and does not carry over: footnote (c)
of this table says the CAS 'is for information only. Enforcement is based on
the substance name.'

THE SNAPSHOT IS COMMITTED AND HASHED. `sources/osha_1910_1000.xml` is the
eCFR XML the numbers were read from, and its sha256 travels in the ruleset's
provenance -- so a later rebuild can say *same snapshot, different code*
rather than *different snapshot*, which a retrieval date alone cannot.

READ FROM THE REGULATION AND NOT THE ANNOTATED PAGE. OSHA publishes
annotated PEL tables carrying NIOSH, Cal/OSHA and ACGIH values beside the
statutory ones; a row taken from there would look identical in the artefact
and would not be law. None of those three names occurs anywhere in the
committed XML, which is asserted rather than assumed.

`citation_and_claim` because the reading was checked against the table's own
footnotes rather than only its title: footnote 1 makes an unmarked value an
8-hour TWA and a (C) value a ceiling, and footnote (b) makes a mg/m3 entry
exact alone and approximate beside a ppm entry -- the second is why
`LimitPrecision` has three values rather than a bool.

THE eCFR ENDPOINT REFUSES AN UNCOMPRESSED REQUEST. It answers HTTP 406
unless the client permits compression; its own error message says so, which
is the only reason that was cheap to find.

## Standards

### amcp706187 — Engineering Design Handbook: Military Pyrotechnics Series, Part Three: Properties of Materials Used in Pyrotechnic Compositions

<a id="amcp706187"></a>

> U.S. Army Materiel Command, 'Engineering Design Handbook: Military Pyrotechnics Series, Part Three: Properties of Materials Used in Pyrotechnic Compositions', AMCP 706-187, Washington, 1963. DTIC AD830394.

| | |
| --- | --- |
| Identifier | DTIC AD830394 (AMCP 706-187, 1963) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-10-24 |
| Local copy | `Engineering Design Handbook - Military Pyrotechnics Series, -- AD830394 -- AMCP 706-187, 3, 1963 -- U_S_ Army Materiel Command.pdf` (not checked) |
| Used by | `src/openchem/chem/energetics.py` |

A second, independent statement that molybdenum burns to MoO3 (its
molybdenum sheet: "oxidized to MoO3 at red heat"), beside the worked answer
in [source:conkling2019]. A US Government publication, so freely
redistributable.

It was read for copper, iron, bromine, iodine and phosphorus products and
gives none: the copper sheet says only that it "oxidized rapidly at 270 C",
and its "Oxygen Balance" lines are for organic explosives. Its tungsten
section carries a WO2 sheet beside tungsten, which settles nothing about
what tungsten burns to; WO3 rests on [source:conkling2019]'s Table 3.4.

### ich_m9 — Biopharmaceutics Classification System-Based Biowaivers M9

<a id="ich_m9"></a>

> ICH Harmonised Guideline, 'Biopharmaceutics Classification System-Based Biowaivers M9', final version adopted 20 November 2019 (Step 4).

| | |
| --- | --- |
| Identifier | ICH M9 (Step 4, 20 November 2019) |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-17 |
| Used by | `src/openchem/chem/solubility.py` |

Read from the guideline itself, which is freely published. Its solubility
criterion reads: "A drug substance is classified as highly soluble if the
highest single therapeutic dose is completely soluble in 250 ml or less of
aqueous media over the pH range of 1.2-6.8 at 37+-1 C."

All three numbers the code uses match that sentence exactly --
`BCS_PH_LOW = 1.2`, `BCS_PH_HIGH = 6.8`, `BCS_VOLUME_ML = 250.0` -- which
is what makes this `citation_and_claim` rather than `citation`.

**"AQUEOUS MEDIA" IS IN THE CRITERION ITSELF**, so the water-only scoping is
the guideline's, not an assumption of ours: the screen, the pH curve and the
Henderson-Hasselbalch adjustment are all aqueous, and a non-aqueous solvent
gets `NON_AQUEOUS_SOLVENT` rather than an authoritative-looking number.

### iupac2013 — IUPAC, Nomenclature of Organic Chemistry: Recommendations and Preferred Names 2013 (the Blue Book).

<a id="iupac2013"></a>

> IUPAC, Nomenclature of Organic Chemistry: Recommendations and Preferred Names 2013 (the Blue Book).

| | |
| --- | --- |
| Identifier | IUPAC Recommendations and Preferred Names 2013 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-17 |
| Local copy | `BlueBookV2.pdf` (not checked) |
| Used by | `benchmarks/naming/adjudication.toml`, `src/openchem/chem/data/hypervalent_rules.json`, `src/openchem/vendor/iupac_namer` |

P-14.1 is the lambda-convention that `hypervalent_rules.json` follows: a
hypervalent centre gains ligands in pairs, so the halogens step 1, 3, 5, 7
and never reach an even count. The vendored naming engine implements the
2013 recommendations more broadly ([source:iupac_namer]).

THE REVISION IN USE IS THE 2022-CORRECTED ONLINE TEXT, not the 2014 print:
IUPAC publishes it openly at https://iupac.qmul.ac.uk/BlueBook/, and the
copy the naming adjudication was decided against is BlueBookV2.pdf,
sha256 6b607a40430b95b4370c474d7b7afc5c9906b68c683192fb0c07f9aed3fb563f.
A P-number outlives the text it points into, so the hash is what says which
text a verdict was checked against.

Verification moved from citation to citation_and_claim in naming round 3,
because specific claims were checked against quoted text rather than the
work being cited as a whole: P-44.1.2 (the senior-atom order that puts
carbon last and "is applied ... to choose between rings and chains"),
P-29.2 (the mononuclear exception to citing locant 1), P-16.5.4 (the
enclosing-mark order, which cycles), P-82.2.1 (the isotope hyphen),
P-22.1.3 (toluene and xylene ARE preferred names; mesitylene is not),
P-61.3.4 (chloroform is general nomenclature only) and P-63.6 (the
"sulfoxide" class name is not a preferred form). Each quotation is in
benchmarks/naming/adjudication.toml beside the verdict it supports.

Checking also caught two citations that did not say what they were used
for: the vendored registry cited P-31.1.3 for retaining `caffeine`, and a
vendored test cited P-66.6.3 for retaining `camphor`. P-31.1.3 is about
indicated hydrogen and P-66.6.3 about chalcogen analogues of aldehydes.

### iupac_goldbook — IUPAC, Compendium of Chemical Terminology (the Gold Book), version 2.3.1, 2012-03-23.

<a id="iupac_goldbook"></a>

> IUPAC, Compendium of Chemical Terminology (the Gold Book), version 2.3.1, 2012-03-23.

| | |
| --- | --- |
| Identifier | IUPAC Compendium of Chemical Terminology, version 2.3.1 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-09-18 |
| Local copy | `goldbook.pdf` (not checked) |
| Used by | `src/openchem/chem/feature_vocabulary.py` |

THE NORMATIVE SOURCE FOR WHAT A STRUCTURAL FEATURE IS. Every `fg:` and `sf:`
feature in the v2 vocabulary cites a Gold Book entry by headword and page,
with the structural formula the entry writes, unless the Gold Book has none
(ureas, guanidines, halogen compounds), in which case it says so and cites
[source:iupac2013].

**THE PAGE NUMBER IS A HEADER, AND READING IT AS A FOOTER IS OFF BY ONE.**
Each pdf page's text starts with "N of 1622", the page's own number. A lookup
that took the first "N of 1622" AFTER a headword therefore reported the next
page; measured on acyl halides, lactams, amides and imines against the pdf's
page objects, and caught before any page was committed. Every cited page was
then checked against the Gold Book's own index (the front matter, "term, N"):
all 67 cited headwords agree.

The pdf carries no DOI and no term codes (codes such as A00266 are the
website's), so a citation is headword + page. The website is behind an
interactive bot check that a script cannot pass; Alex saved the pdf.

## Reference tables

### langes15 — J. A. Dean (ed.), Lange's Handbook of Chemistry, 15th ed.; McGraw-Hill: New York, 1999; p 4.35 (covalent…

<a id="langes15"></a>

> J. A. Dean (ed.), Lange's Handbook of Chemistry, 15th ed.; McGraw-Hill: New York, 1999; p 4.35 (covalent radii).

| | |
| --- | --- |
| Identifier | 978-0070163843 |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-20 |
| Licence | publisher |
| Local copy | `Langes Handbook of Chemistry/Section 04. Properties of Atoms, Radicals, and Bonds.pdf` (not checked) |
| Used by | `src/openchem/chem/data/tsei_radii.json`, `tools/build_tsei_radii.py`, `src/openchem/chem/tsei.py`, `tests/test_tsei.py` |

TABLE 4.7, "Covalent Radii for Atoms", p 4.35 -- the single-bond column,
whose footnote is what makes it the right one: "Single-bond radii are for
a tetrahedral (CN = 4) structure". 28 elements. Read from the book and
confirmed against a 400 dpi render of that page rather than trusted to
the text layer, per this project's transcription rule.

THIS ENTRY WAS `reference_only` FOR ONE COMMIT, and what it recorded then
is worth keeping: the book was not held, so every radius `chem/tsei.py`
needed was instead RECOVERED by inverting a TSEI value [source:cao2004]
prints. For a lone first-tier atom X, eq 8a collapses to
`8 rho^3 / (1 + rho)^3` with `rho = R_X / R_C`, which inverts to a
radius:

    F   0.7449  ->  0.63997     Cl  1.4190  ->  0.99001
    Br  1.6957  ->  1.14002     I   2.0265  ->  1.33000
    H   from Me  = 1.0362  ->  0.30001
    O   from MeO = 0.9505  ->  0.66000

**THE BOOK AGREES WITH ALL SEVEN TO THE LAST DIGIT** -- 64, 99, 114, 133,
30 and 66 pm, and carbon at **77.2** rather than a rounded 77, which is
the extra digit the paper itself writes and what identifies this as the
right table rather than a neighbouring one. Two routes sharing no step.

The inversion is kept as a LIVE cross-check in `tests/test_tsei.py`
rather than as history, so a mistyped radius for any of those seven fails
against a printed TSEI. The other 21 have the book alone, and the shipped
data says which is which.

WHAT THE BOOK CHANGED: nitrogen (70 pm), sulfur (104) and phosphorus
(110) are not among the substituents the paper tabulates, so the
inversion could never have reached them and the TSEI projection refused
every amine, thiol and phosphine. It does not now.

The alternative NOT taken is worth naming: typing the values from a
remembered Pauling table would be exactly the "fields nobody can check"
failure this registry's own verification pass recorded -- six citation
errors, every one in the field nothing could verify.

ONLY THE SINGLE-BOND COLUMN IS CARRIED. The double- and triple-bond
columns exist and are unused: [source:cao2004] takes one radius per
element -- its chlorine example uses 0.99 whatever the bond order -- and
eq 8a is stated per atom X with covalent radius R_X.

### allred1961 — Electronegativity values from thermochemical data

<a id="allred1961"></a>

> A. L. Allred, 'Electronegativity values from thermochemical data', J. Inorg. Nucl. Chem. 1961, Vol. 17, pp. 215-221.

| | |
| --- | --- |
| Identifier | J. Inorg. Nucl. Chem. 1961, 17, 215-221 |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Local copy | `allred1961.pdf` (not checked) |
| Used by | `src/openchem/chem/data/electronegativity.json` |

Verified from the paper's own header: "J. Inorg. Nucl. Chem., 1961, Vol.
17. pp. 215 to 221 ... ELECTRONEGATIVITY VALUES FROM THERMOCHEMICAL DATA,
A. L. ALLRED, Department of Chemistry, Northwestern University".

The title had been guessed here once and removed as unverifiable. The guess
happened to be right, which is not the same as having been right to record
it -- the identical guess on [source:avdeef2020] named a different paper.

Pauling's original values as revised by Allred -- the set reproduced in the
CRC Handbook ([source:crc_handbook]) and in IUPAC's tables. The NUMBERS are
a standard published table reproduced rather than derived; what this project
measured is the ALGORITHM consuming them, in `tests/test_oxidation_states.py`.

He, Ne and Ar have no accepted Pauling value and are ABSENT. An absent
element is a refusal, never a guess.

### crc_handbook — CRC Handbook of Chemistry and Physics, 97th edition.

<a id="crc_handbook"></a>

> CRC Handbook of Chemistry and Physics, 97th edition.

| | |
| --- | --- |
| Identifier | CRC Handbook of Chemistry and Physics, 97th edition |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-18 |
| Local copy | `CRC_Handbook_of_Chemistry_and_Physics_97.pdf` (not checked) |
| Used by | `src/openchem/chem/data/elements.json`, `src/openchem/chem/element_palettes.py`, `src/openchem/chem/data/electronegativity.json`, `src/openchem/chem/lattice_energy.py` |

"WHICH EDITION" TURNED OUT TO BE THE WRONG QUESTION. With the 97th edition
in hand the answer is that no number here came from any edition -- see
`reason` above -- so the entry is `reference_only` rather than a shipped
source.

**AND ONE CLAIM ABOUT IT IS MEASURABLY FALSE.**
`electronegativity.json` said the Allred set is "the set reproduced in the
CRC Handbook of Chemistry and Physics and in IUPAC's own tables". Compared
element by element against table 9-103 of the 97th edition: **72 of 85
match and 13 do not** -- As, Au, Bi, Hg, Lu, Np, Pb, Pt, Pu, Tc, Tl, U, W.
Some differ widely: Pb 2.33 against 1.8, W 2.36 against 1.7.

The cause is not an error on either side. CRC's table states outright that
it gives values "for the most common oxidation state", which is a different
quantity: Allred's own Table 4 is titled "Electronegativities of some
elements in different oxidation states" and lists Tl(I) 1.62 -- exactly the
shipped Tl -- and Pb(II) 1.87, where this project ships the Pb(IV) value.
Fe 1.83 and Tl 1.62 both appear in Allred's tables directly, so the
attribution to [source:allred1961] is sound and NO SHIPPED VALUE IS WRONG.
The word "reproduced" is what does not survive, and it has been corrected
in the data file.

The lattice-energy table in the 97th edition is at page 2097 and is by
"H. D. B. Jenkins and H. K. Roobottom" -- the same Jenkins as
[source:jenkins1999], which is why that paper's ref 40 points here.

**THE OXIDATION STATES WERE CHECKED AGAINST IT AND STILL DID NOT COME
FROM IT**, which is why this entry is still `reference_only` after a
review that expected to move it. `elements.json`'s
`common_oxidation_states` was compared against the periodic table on page
2639 (the poster is rotated 90 degrees in the PDF and its text layer
interleaves neighbouring cells, so this was read from a render at 10x,
not extracted).

The halogens were the reason for looking, and the expectation going in
was wrong. Reported internally as "bromine is missing +3 and +7, which
makes it inconsistent with chlorine in the same group". The CRC prints:

    F   -1
    Cl  +1 +5 +7 -1        <- no +3
    Br  +1 +5 -1           <- no +3, no +7
    I   +1 +5 +7 -1
    At  (none listed)

So **bromine matches the CRC exactly** and the group asymmetry is the
source's own. What differs is CHLORINE, where this project ships a +3 the
CRC does not -- and Cl(III) is real chemistry (ClF3, chlorites), so the
divergence is the CRC being conservative rather than this project being
wrong. The same holds for the noble gases: the CRC lists `0` for all six,
where this project lists Kr +2, Xe +2/+4/+6 and Rn +2, which are XeF6 and
its relatives.

**THE PHASE POINTS, BY CONTRAST, REALLY DO COME FROM THE BOOK.** 103 of
118 elements, from 4-116..4-118, extracted by binning words against the
table's own column positions -- the columns are right-aligned, so values
sit LEFT of their headers, and binning against the headers directly gave
2 rows out of 100 before the acceptance checks caught it. Three further
things it had to get right, each found the same way: the CRC spells them
"Aluminum" and "Cesium"; sulfur's rhombic row holds "95.2 trans monocl",
a TRANSITION rather than a melt, so the monoclinic row is the one with a
melting point; and allotropes are listed separately, so the reference
form is chosen explicitly (graphite, white P, gray Se, monoclinic S,
white Sn).

Sublimation is READ from the table's own "sp" marker -- arsenic and
carbon -- and never inferred from a missing boiling point, which would
put all fifteen superheavies in that class.

NO SHIPPED VALUE WAS CHANGED. The honest description of this column is
that it is a curated set, checked against the CRC, which is a MORE
CONSERVATIVE presentation of the same question -- not that it was taken
from it. A full element-by-element reconciliation of all 118 is not done;
the halogens and the noble gases are.

### abraham_predicted_solvents — The predicted (non-measured) solvent coefficients of Bradley, Abraham, Acree & Lang 2015 -- 202 solvents, of…

<a id="abraham_predicted_solvents"></a>

> The predicted (non-measured) solvent coefficients of Bradley, Abraham, Acree & Lang 2015 -- 202 solvents, of which the article tabulates 118.

| | |
| --- | --- |
| Identifier | [10.1186/s13065-015-0085-4](https://doi.org/10.1186/s13065-015-0085-4) |
| Status | **not shipped** |
| Verification | citation + claim |
| Verified | 2026-08-16 |
| Used by | `src/openchem/chem/abraham.py`, `docs/VALIDATION.md` |

**Why it is not shipped.** The paper says of these they should not be taken 'as gospel', and two
measurements agree.

They FAIL THE UNCERTAINTY BOUND THE MODULE ALREADY APPLIES. Propagating the
paper's own Table 4 out-of-bag RMSE through the same sum(|error| x
descriptor) used for measured-descriptor disagreement gives, against a
ceiling of 1.0: aspirin 1.57, caffeine 2.04, ibuprofen 1.34, paracetamol
1.76. Caffeine is a factor of 110. Only benzene passes, and a solvent that
works for benzene and no drug is not an option. Two coefficients are poor
at the source -- OOB R^2 0.308 for `e` and 0.474 for `b`.

And IT IS THE WRONG PARAMETERISATION: the predicted table carries only the
c = 0 refit (equation 3, for log P), while the solubility equation is
equation 2 and needs the intercept. Ethanol's measured `c` is +0.222 and
the predicted table has no column for it.

The NAMES ship so a refusal can be specific; no coefficient ever does.

Acetic acid was asked for BY NAME, which is why this is a refusal with a
reason rather than an oversight. The good message was at first unreachable
for the one case it exists for -- it lived in `solvent_shift` while
`resolve_solvent` refuses an unknown solvent several layers earlier -- so
`predicted_only_reason()` is one function called from both.

### miller_polarizability — The deferral of Miller polarizability -- OVERTURNED. See [source:miller1990].

<a id="miller_polarizability"></a>

> The deferral of Miller polarizability -- OVERTURNED. See [source:miller1990].

| | |
| --- | --- |
| Identifier | a superseded deferral record, not a source |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-25 |
| Used by | `docs/VALIDATION.md` |

**Why it is reference only.** KEPT AS THE RECORD OF A ROTTED REASON, NOT AS A LIVE DEFERRAL. This entry
read "THE PARAMETERS ARE UNPUBLISHED", which was a claim about the vendor's
documentation rather than about the literature: [source:miller1990]'s Table I
prints all twenty rows. Miller polarizability SHIPPED as the `polarizability`
calculator.

Both recorded failures have causes now. Benzene at +27% was the `CBR` row,
whose symbol reads as "carbon in a benzene ring" and means the opposite --
[source:miller1979] says benzene's pi system "is directed only along two
bonds", so benzene is `CTR`. CCl4 at -50% was using the wrong form:
alpha = (4/N)(sum tau)^2 squares a sum. With both right, benzene lands at
+0.6% and CCl4 at +0.2%.

A DEFERRAL'S REASONS ROT INDEPENDENTLY OF ITS VERDICT, and this is one of the
three entries that proved it in the same sweep -- see [source:hlb] and
[source:tsei]. Re-read the REASON, not the verdict, and ask what would have
to be true today.

### hlb — The deferral of HLB -- OVERTURNED. See [source:schott1989].

<a id="hlb"></a>

> The deferral of HLB -- OVERTURNED. See [source:schott1989].

| | |
| --- | --- |
| Identifier | a superseded deferral record, not a source |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-25 |
| Used by | `docs/VALIDATION.md` |

**Why it is reference only.** KEPT AS THE RECORD OF A ROTTED REASON, NOT AS A LIVE DEFERRAL. This entry
read "No formulas published, no worked example, and the reference
implementation's default is a proprietary consensus method. Nothing to check
a result against." Three of those four clauses fell to one paper:
[source:schott1989] prints Griffin's Eq. [1], its closed form Eq. [2] with
worked constants, and Davies' group numbers. Griffin HLB SHIPPED as the
`griffin_hlb` calculator.

THE FOURTH CLAUSE STANDS and is not chased -- the vendor's default is
proprietary, so agreeing with the reference editor is unreachable. That is why the
calculator ships under the specific name and never as a bare "HLB": the same
paper supplies the reason the name is ambiguous, saying the Davies scale
"differs substantially from the Griffin scale in the entire range of
practical applications".

ONE NAME, TWO QUANTITIES. Registered alongside [source:miller_polarizability]
and [source:tsei] as the three deferrals whose reasons expired without anyone
re-reading them.

### tsei — The deferral of a bare "steric index" -- PARTLY OVERTURNED. See [source:cao2004].

<a id="tsei"></a>

> The deferral of a bare "steric index" -- PARTLY OVERTURNED. See [source:cao2004].

| | |
| --- | --- |
| Identifier | a superseded deferral record, not a source |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-25 |
| Used by | `docs/VALIDATION.md` |

**Why it is reference only.** KEPT AS THE RECORD OF A ROTTED REASON, NOT AS A LIVE DEFERRAL. This entry
gave three grounds: several incompatible published definitions, no identity
to check against, and no reference value to gate on. [source:cao2004]
answers the last two, so the Cao-Liu TSEI SHIPPED as the `tsei_projection`
calculator.

THE FIRST GROUND STILL STANDS, and it is why the calculator ships as
*Cao-Liu TSEI* and never as a bare "steric index" -- that name also covers
Taft's Es, Hancock's Esc and Charton's nu, which are different quantities.
A famous name is not a unique mathematical contract.

"No reference value to gate against" was TRUE WHEN WRITTEN and false by
2004. The Szeged index, from the same batch, did ship at the time -- because
it could be validated against a theorem.

The radii the shipped projection needs came later still, from
[source:langes15] Table 4.7, with every one cross-checked by inverting a TSEI
value [source:cao2004] prints. Two routes sharing no step, agreeing seven
times for seven.

### sci_downloads_note — Alex's local paper archive, `D:\Xaero Stuff\Documents\Sci Downloads\`.

<a id="sci_downloads_note"></a>

> Alex's local paper archive, `D:\Xaero Stuff\Documents\Sci Downloads\`.

| | |
| --- | --- |
| Identifier | local archive, not in the repository |
| Status | reference only |
| Verification | citation |
| Verified | 2026-08-16 |
| Used by | `CLAUDE.md`, `docs/DREIDING_ASSESSMENT.md` |

**Why it is reference only.** Not a source in itself. Registered so the `local` field on other entries
has something to point at, and because this project spent months asserting
that papers it already had on disk were unobtainable.

The `local` field is NEVER checked by any guard -- the folder is not in the
repository and CI cannot see it. That is an admitted gap, not an oversight:
a check that cannot run is worse than a stated limit.

Read these with `pymupdf` (`uv pip install --system pymupdf`, then `fitz`);
there is no PDF text extractor in the project venv and `pdftoppm` is not
installed, so `Read` on a PDF fails.

### luo2007 — Comprehensive Handbook of Chemical Bond Energies

<a id="luo2007"></a>

> Y.-R. Luo, 'Comprehensive Handbook of Chemical Bond Energies', CRC Press (Taylor & Francis), Boca Raton, 1st ed., 2007.

| | |
| --- | --- |
| Identifier | Luo, Comprehensive Handbook of Chemical Bond Energies, CRC Press 2007, Table 7.1.1 (N-H bond dissociation energies in non-anilines) |
| Status | reference only |
| Verification | citation |
| Verified | 2026-10-22 |
| Local copy | `Comprehensive Handbook of Chemical Bond Energies -- Yu-Ran Luo -- 1 edition, March 9, 2007 -- CRC PRESS,TAYLOR & FRANCIS GROUP,LLC.pdf` (not checked) |
| Used by | `benchmarks/restart_v2/PREREGISTRATION.md`, `benchmarks/restart_v2/second_column.py`, `benchmarks/bde_heldout/extract_atct.py` |

**Why it is reference only.** THE EXPERIMENTAL SPREAD BEHIND TWO EXCLUDED BONDS: Table 7.1.1 lists five experimental H-NCO values (109.6 to 111.5 kcal/mol) and five H-N3 values (88.7 to 93.7), which is part of why those bonds are excluded from the deciding set and what a v2 scope would have to reconcile. It is also the second reference column of the held-out arm, read after the result by page and by boldface (`benchmarks/restart_v2/second_column.py`): the handbook gives one usable gas-phase number for 14 of the 27 deciding bonds, scatters about the ATcT values by 1.5 kcal/mol (mean +0.15), and is therefore a check on direction and not on size.

## Bundled and depended-on software

### chembl_structure_pipeline — ChEMBL Structure Pipeline, vendored in part under `src/openchem/vendor/chembl_structure_pipeline/` -- the…

<a id="chembl_structure_pipeline"></a>

> ChEMBL Structure Pipeline, vendored in part under `src/openchem/vendor/chembl_structure_pipeline/` -- the GetParent rule and its salt and solvent lists.

| | |
| --- | --- |
| Identifier | <https://github.com/chembl/ChEMBL_Structure_Pipeline> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-09-19 |
| Licence | MIT |
| Version | `d252cd22d67674da4fa607b761c5b5a144cfdf07` |
| Version source | `src/openchem/vendor/VENDORING.md` |
| Bundled at | `src/openchem/vendor/chembl_structure_pipeline` |
| Third-party files | `salts.smi`, `solvents.smi`, `getparent.py` |
| Licence files | `LICENSE.chembl-structure-pipeline` |
| Ours, in the same place | `__init__.py` |

Licence verified from the repository's own LICENSE at the pinned commit
("MIT License, Copyright (c) 2019 Greg Landrum"). `getparent.py` is three
functions extracted verbatim with three marked edits; VENDORING.md lists
them. Implements [source:bento2020].

### ketcher — Ketcher, EPAM Systems -- the 2D structure editor bundled as `resources/ketcher/dist`.

<a id="ketcher"></a>

> Ketcher, EPAM Systems -- the 2D structure editor bundled as `resources/ketcher/dist`.

| | |
| --- | --- |
| Identifier | <https://github.com/epam/ketcher> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | Apache-2.0 |
| Version | `3.17.0` |
| Package | `ketcher-react` |
| Version source | `tools/ketcher-host/package-lock.json` |
| Bundled at | `src/openchem/resources/ketcher` |
| Third-party files | `dist/**` |
| Licence files | `LICENSE`, `THIRD-PARTY-NOTICES.txt` |

IT SHIPPED WITH NO LICENCE FILE AT ALL until this registry was built, while
Mol*, 3Dmol and the vendored namer each carried one. It is redistributed in
every build.

The version is checked against the LOCKFILE, not `package.json`. The
declaration happens to be an exact pin here (`"3.17.0"`, no caret), but the
lockfile is what resolves with an integrity hash and so is what actually
proves the install.

THE CHECK PROVES THE LOCKFILE, NOT THE BUNDLE. The committed dist carries
no version string anywhere, so nothing can prove it was built FROM that
lockfile -- the same gap `tests/test_ketcher_bundle_is_current.py` already
lives with ("it catches a forgotten rebuild, not a broken one").

AND `dist/` IS A BUNDLE, NOT A LIBRARY -- NOW ATTRIBUTED. It contains
third-party code beyond Ketcher itself: EPAM's Miew 0.11.1 is proven by its
surviving banner, three.js by its constants.

Their notices are NOT recoverable from the artifact -- the build strips
comments even with minification off, so exactly two licence banners survive
in 35 MB. `THIRD-PARTY-NOTICES.txt` is therefore GENERATED by
`tools/build_ketcher_notices.py` from the lockfile plus the licence files in
`node_modules/`, and committed beside the dist for the same reason the dist
is: CI has no node, and a fresh clone must carry what it redistributes.

**318 of the 429 packages**, being every one the lockfile does not mark
`dev`. That is deliberately MORE than the bundle contains -- a build-time
tool can be a runtime dependency of a runtime package (the `@babel/*` set
arrives via `@emotion/babel-plugin`), and vite tree-shakes -- because
over-attribution is the safe direction and narrowing would mean deciding per
package whether any of its code survived a comment-stripped 35 MB artifact.
The file says so itself rather than implying a precision the method lacks.

Miew appears in it at **0.11.1, matching the banner in the dist exactly**,
which is what says the lockfile-derived list really describes the artifact.
Six packages ship no licence file and are listed with the identifier their
`package.json` declares; three of those are the Ketcher packages themselves,
covered by `LICENSE` beside it.

The licence guard still proves DECLARATION rather than compatibility.

The LICENCE TEXT is the canonical Apache-2.0 (byte-identical to the copy
two independent npm packages ship, sha256 d96eba1f...), with the copyright
line taken verbatim from ketcher-react's own README: "Copyright (c) 2021
EPAM Systems, Inc." The ketcher packages ship no LICENSE file themselves,
only a `license: Apache-2.0` field, so there was no upstream file to copy.

Note `ketcher-core` resolves to 3.17.1 while `ketcher-react` and
`ketcher-standalone` are 3.17.0 -- which is why `package_name` is declared
explicitly and never inferred from this entry's key.

### molstar — Mol* (molstar), the macromolecular structure viewer bundled as `resources/molstar/`.

<a id="molstar"></a>

> Mol* (molstar), the macromolecular structure viewer bundled as `resources/molstar/`.

| | |
| --- | --- |
| Identifier | <https://molstar.org/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | MIT |
| Bundled at | `src/openchem/resources/molstar` |
| Third-party files | `molstar.js`, `molstar.css`, `favicon.ico` |
| Licence files | `LICENSE` |
| Ours, in the same place | `viewer.html` |

Licence verified: the bundled `LICENSE` opens "The MIT License".

NO VERSION IS RECORDED, DELIBERATELY, and the obvious probe returns a
plausible wrong answer: grepping `molstar.js` for a version yields
`18.3.1`, which is REACT's version inside the bundle, not Mol*'s. Shipping
that number would look authoritative and come from the wrong library.

`viewer.html` here is ours, adapted from the upstream package's
`build/viewer/embedded.html`.

### threedmol — 3Dmol.js, the WebGL molecular viewer bundled as `resources/viewer3d/3Dmol-min.js`.

<a id="threedmol"></a>

> 3Dmol.js, the WebGL molecular viewer bundled as `resources/viewer3d/3Dmol-min.js`.

| | |
| --- | --- |
| Identifier | <https://3dmol.csb.pitt.edu/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | BSD-3-Clause |
| Bundled at | `src/openchem/resources/viewer3d` |
| Third-party files | `3Dmol-min.js` |
| Licence files | `3Dmol-LICENSE.txt` |
| Ours, in the same place | `viewer.html` |

Licence verified from the bundled text, which is also where a SECOND
bundling case turns up: it opens "3Dmol.js incorporates code from GLmol,
Three.js, and jQuery and is licensed under a BSD-3-Clause license." So the
same caveat as [source:ketcher] applies here -- the licence covers 3Dmol's
own code and names three further projects inside it. Unlike Ketcher's, this
one at least SAYS so in the file we ship.

A MIXED DIRECTORY, which is why the licence guard is file-level rather than
directory-level. `3Dmol-min.js` and `3Dmol-LICENSE.txt` are theirs;
`viewer.html` is entirely ours -- it carries this project's own gallery
overlay, `createViewerGrid` handling and `drawnGridShapes` diagnostics.

No version is recoverable: the minified header carries only a licence
pointer.

### iupac_namer — open-iupac-namer, vendored under `src/openchem/vendor/iupac_namer/` -- the offline deterministic…

<a id="iupac_namer"></a>

> open-iupac-namer, vendored under `src/openchem/vendor/iupac_namer/` -- the offline deterministic structure-to-name engine.

| | |
| --- | --- |
| Identifier | <https://github.com/leehiufung911/open-iupac-namer> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | MIT |
| Version | `c3eac17ffd110c7c5dd37aaad2955e06cf8c9303` |
| Version source | `src/openchem/vendor/VENDORING.md` |
| Bundled at | `src/openchem/vendor` |
| Third-party files | `iupac_namer/**`, `data/**`, `docs/**` |
| Licence files | `LICENSE.open-iupac-namer` |
| Ours, in the same place | `__init__.py`, `VENDORING.md`, `CHANGELOG.md`, `BENCHMARK_HISTORY.md`, `KNOWN_LIMITATIONS.md` |

THE IDENTIFIER POINTED AT THE WRONG REPOSITORY until it was checked --
this project's own URL rather than the upstream it was vendored from.
`VENDORING.md` names the real one and the exact commit, which is now the
`version`; upstream is abandoned (three commits, all 2026-05-24), so a
pinned commit is the only thing there is to cite. Licence verified from the
vendored file: "MIT License, Copyright (c) 2026 leehiufung911".

Implements [source:iupac2013]. Carries its own ~3,200-test suite under
`tests/vendor/`, excluded from the default run and expected at
`3209 passed` -- which needs JAVA_HOME set, not merely java on PATH.
Scored by the naming benchmark at 181/181.

### rdkit — RDKit: Open-source cheminformatics.

<a id="rdkit"></a>

> RDKit: Open-source cheminformatics.

| | |
| --- | --- |
| Identifier | <https://www.rdkit.org/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | BSD-3-Clause |
| Version | `>=2024.3.1` |
| Package | `rdkit` |
| Version source | `pyproject.toml` |

LICENCE VERIFIED from the installed distribution's own metadata
(`importlib.metadata`: BSD-3-Clause). The VERSION is still a constraint,
not a resolved version. `pyproject.toml` declares `>=`, and
`uv.lock` records only the reference environment's resolution -- a user
installing from PyPI gets whatever satisfies the constraint. Recording the
constraint is the honest thing available.

Two library behaviours this project has had to measure rather than read:
`DoubleCubicLatticeVolume` defaults to a 1.4 A probe radius and so returns
a SOLVENT-ACCESSIBLE volume unless told otherwise (wrong by 700% on
helium), and `Conformer.Is3D()` follows the molblock HEADER rather than the
coordinates.

### openbabel — Open Babel: An open chemical toolbox.

<a id="openbabel"></a>

> Open Babel: An open chemical toolbox.

| | |
| --- | --- |
| Identifier | <https://openbabel.org/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | GPL-2.0 |
| Version | `>=3.1.1.23` |
| Package | `openbabel-wheel` |
| Version source | `pyproject.toml` |

Optional (`--extra openbabel`), and THE REASON THIS PROJECT IS GPL.

Its mmCIF reader diverges from its PDB reader in three measured ways, two
fixed here and one open: it matches `_atom_site.type_symbol` CASE-SENSITIVELY
against its element table, so the uppercase `CL`/`ZN`/`SE` the PDB archive
writes come back as atomic number 0 and the atom is then DELETED rather
than mistyped; `_single_copy` picked a different ligand copy per format;
and it leaves every implicit hydrogen count at zero from mmCIF. The parity
sweep went 0 of 48 receptors to 38 of 48.

### pyside6 — Qt for Python (PySide6).

<a id="pyside6"></a>

> Qt for Python (PySide6).

| | |
| --- | --- |
| Identifier | <https://doc.qt.io/qtforpython/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0 |
| Version | `>=6.7` |
| Package | `pyside6` |
| Version source | `pyproject.toml` |

THE LICENCE IS A DISJUNCTION, NOT PLAIN LGPL, and this entry said "LGPL-3.0"
until the installed metadata was read: PySide6 declares
"LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0". Which arm applies is a choice
the distributor makes, so flattening it loses the fact that there is a
choice. The version is still a constraint -- see [source:rdkit].

### opsin — OPSIN: Open Parser for Systematic IUPAC Nomenclature, reached through the `py2opsin` wrapper, which bundles…

<a id="opsin"></a>

> OPSIN: Open Parser for Systematic IUPAC Nomenclature, reached through the `py2opsin` wrapper, which bundles OPSIN's jar.

| | |
| --- | --- |
| Identifier | <https://github.com/dan2097/opsin> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | MIT |
| Version | `>=1.2.0` |
| Package | `py2opsin` |
| Version source | `pyproject.toml` |

Name-to-structure, and the arbiter of the naming benchmark: 181 molecules
scored by OPSIN ROUND TRIP rather than string equality. It shells out to a
bare `java`, so the JRE is the real requirement ([source:adoptium_temurin])
and the import stays guarded regardless.

### adoptium_temurin — Eclipse Temurin JRE, fetched from the Adoptium API on demand.

<a id="adoptium_temurin"></a>

> Eclipse Temurin JRE, fetched from the Adoptium API on demand.

| | |
| --- | --- |
| Identifier | <https://api.adoptium.net/> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Licence | GPL-2.0 with Classpath Exception (OpenJDK runtime); Apache-2.0 for Adoptium build scripts |
| Version source | `src/openchem/services/java_setup.py` |

Downloaded by the app so OPSIN ([source:opsin]) can run without a system
Java. Licensing read from adoptium.net: the OpenJDK code carries GPL v2
with Classpath Exception (and Assembly Exception), while Adoptium's own
build scripts and infrastructure are Apache-2.0. **It is the runtime that
ships**, so the Classpath Exception is the operative term.

### autodock_vina — AutoDock Vina 1.2.0: New Docking Methods, Expanded Force Field, and Python Bindings

<a id="autodock_vina"></a>

> J. Eberhardt, D. Santos-Martins, A. F. Tillack & S. Forli, 'AutoDock Vina 1.2.0: New Docking Methods, Expanded Force Field, and Python Bindings', J. Chem. Inf. Model. 2021; with O. Trott & A. J. Olson, J. Comput. Chem. 2010, 31(2), 455-461 for the original.

| | |
| --- | --- |
| Identifier | <https://github.com/ccsb-scripps/AutoDock-Vina> |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-31 |
| Licence | Apache-2.0 |
| Version source | `src/openchem/services/tool_download_service.py` |
| Local copy | `eberhardt2021.pdf` (not checked) |

Licence and both citations read from the project's own repository, which
asks for the 1.2.0 paper (doi 10.1021/acs.jcim.1c00203) and the original
(doi 10.1002/jcc.21334) together.

Optional and separately installed.

**UPGRADED FROM `citation` ON 2026-08-31, because the 1.2.0 paper this entry
had been ASKING FOR was obtained and read.** Its first page confirms the
authors, title and DOI recorded above, and its abstract is what pins the
software line this project targets: "AutoDock Vina 1.2.0 supports the
AutoDock4.2 scoring function, simultaneous docking of multiple ligands, and
a batch mode... we implemented Python bindings". That matters here because
this project selects between the Python binding and the executable at run
time, and because a recorded seed does not identify a run across a change in
the implementation underneath it -- which is why `engine_version` travels on
every stored `DockingResultModel` beside the seed.

**THE `seed=None` WARNING THIS NOTE USED TO CARRY IS FIXED.** The provider
now CHOOSES a seed when the caller pins none, passes it explicitly, and
records it, so a run can be repeated afterwards rather than only in advance.
That reproduces a run under the same engine, version and settings; it is not
a claim of determinism across versions, backends or thread counts. The
warning is kept in this form because the measurement discipline it describes
is unchanged: an A/B still needs the same-seed repeatability and the
different-seed spread measured separately, and neither is a "noise floor" on
its own.

### orca — Software Update: The ORCA Program System - Version 6.0

<a id="orca"></a>

> F. Neese, 'Software Update: The ORCA Program System - Version 6.0', WIREs Computational Molecular Science 2025.

| | |
| --- | --- |
| Identifier | [10.1002/wcms.70019](https://doi.org/10.1002/wcms.70019) |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Licence | proprietary, free for academic use -- installed by the user, never redistributed |
| Version source | `src/openchem/services/tool_download_service.py` |
| Local copy | `WIREs Comput Mol Sci - 2025 - Neese - Software Update The ORCA Program System Version 6 0.pdf` (not checked) |

Confirmed from the paper: "Wiley Interdisciplinary Reviews: Computational
Molecular Science, 2025; 15:e70019", SOFTWARE FOCUS, **OPEN ACCESS** -- so
the citation for the program is freely readable even though the program is
not freely licensed for commercial use.

**VERSION 6 IS THE RIGHT PAPER**, because CLAUDE.md records this project's
measurements on ORCA 6.1.1. The Version 5.0 paper is WIREs Comput. Mol.
Sci. 2022, 12, e1606, doi 10.1002/wcms.1606, if both are ever wanted.

Licence terms are from faccts.de directly: "ORCA is free for academic use,
while commercial licenses are available through FACCTs". THE SITE NAMES NO
PUBLICATION and points at the manual instead, so the citation came from the
publisher rather than from the vendor -- the same shape as
[source:nmrshiftdb2], where the project's own pages were the one place the
reference could not be found.

Optional, user-installed, and never bundled. Two invocation traps measured
here: it ABORTS AT STARTUP if its own path uses forward slashes (it derives
its helper-binary directory from the path it was invoked with), and it must
not be installed under a path containing spaces. A working probe does not
clear the path -- a TD-DFT single point ran fine through a forward-slash
path minutes before `Opt` died on it.

### pkasolver — Improving Small Molecule pKa Prediction Using Transfer Learning with Graph Neural Networks

<a id="pkasolver"></a>

> pkasolver -- 'Improving Small Molecule pKa Prediction Using Transfer Learning with Graph Neural Networks', bioRxiv 2022. Author list not established -- see note.

| | |
| --- | --- |
| Identifier | <https://github.com/mayrf/pkasolver> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-17 |
| Licence | MIT |
| Version source | `src/openchem/services/pkasolver_setup.py` |

Licence (MIT) and the preprint it asks to be cited (doi
10.1101/2022.01.20.476787) read from the repository. **The author list is
not on that page and is not recorded here.**

Worth knowing from the same page: the repository states that Schrodinger's
Epik licensing prevents distribution of the transfer-learning-trained model
variant the paper describes -- so the shipped model is not the paper's best
one.

Optional sidecar. It predicts PER-SITE values, which are closer to
microscopic than to macroscopic constants -- the distinction that decides
which ionization formula is right, and that a tolerance would have buried.

### dimorphite_dl — Dimorphite-DL: An open-source program for enumerating the ionization states of drug-like small molecules

<a id="dimorphite_dl"></a>

> P. J. Ropp, J. C. Kaminsky, S. Yablonski & J. D. Durrant, 'Dimorphite-DL: An open-source program for enumerating the ionization states of drug-like small molecules', J. Cheminform. 2019, 11, 14.

| | |
| --- | --- |
| Identifier | <https://github.com/durrantlab/dimorphite_dl> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-16 |
| Licence | Apache-2.0 |
| Version | `>=2.0.2` |
| Package | `dimorphite-dl` |
| Version source | `pyproject.toml` |

Citation and licence read from the project repository
(doi 10.1186/s13321-019-0336-9).

Used for protonation states, NOT for pKa values. It was measured as a pKa
fallback and rejected: it puts propranolol at 5.65 against a real 9.42, off
by 3.8. That whole design existed only because a probe passed `None` for an
interpreter path and so reported pkasolver as 'not installed' on a machine
where it plainly was.

ITS TITLE SAYS 'ENUMERATING', AND THAT IS THE WHOLE TRAP. `protonate_smiles`
returns the microspecies it considers plausible; it does NOT rank them, and
the order comes from a set iteration. This project took `variants[0]` and so
inherited PYTHONHASHSEED -- one molecule gave net charge 0, +1 and +2 across
eight processes, and logD ranged 1.68 to 4.38. `precision=0.0` asks for the
dominant state instead of the enumeration, and the selection is sorted so it
can never depend on arrival order again.

AND ONE LIMITATION IS CORRECTED RATHER THAN INHERITED. Its
`Amines_primary_secondary_tertiary` site is `[C:1]-[NX3+0:2]` at pKa 8.16
with no exclusion for an adjacent carbonyl, while its `*Amide` rule requires
an N-H -- so a TERTIARY amide matches nothing amide-specific and is
protonated at pH 7.4. Measured over sixteen drug-like molecules with
literature charge states, five were wrong and every one was that class (DMF,
DEET, N,N-dimethylacetamide, N-methylpyrrolidone, fentanyl). Acetanilide and
lidocaine are right because they HAVE an N-H. `chem/pka_providers.py` removes
that one protonation and reports the atoms it touched; it never adds one.

### npscorer2015 — npscorer.py

<a id="npscorer2015"></a>

> P. Ertl, 'npscorer.py' -- the NP-likeness model re-fitted on openly available data, bundled with RDKit as Contrib/NP_Score.

| | |
| --- | --- |
| Identifier | <https://github.com/rdkit/rdkit/tree/master/Contrib/NP_Score> |
| Status | shipped |
| Verification | citation |
| Verified | 2026-08-25 |
| Licence | BSD-3-Clause |
| Package | `rdkit` |
| Version source | `pyproject.toml` |

**WHAT ACTUALLY RUNS when this project reports NP-likeness**, as distinct from
[source:ertl2008], which is the method. The module's own header, read from the
installed distribution:

    for the training of this model only openly available data have been used
    ~50,000 natural products collected from various open databases
    ~1 million drug-like molecules from ZINC as a "non-NP background"
    -- peter ertl, august 2015

The 2008 paper's model was Novartis's. **For a BAYESIAN score the corpus is
part of what the number means**, so this is a different fit of the same method
rather than an implementation detail -- the same reason
[source:vogel_drago1996] carries `_parameter_scale`, and the reason no printed
value from the paper may gate the shipped number.

**THE CONFIDENCE IS NOT DECORATION, AND THE MECHANISM WAS READ RATHER THAN
ASSUMED.** `scoreMolWConfidence` computes `confidence = bits_found /
len(bits)` -- the fraction of the molecule's Morgan environments present in
the model -- and the score sums `fscore[bit]` over FOUND bits only. An unfound
fragment therefore contributes ZERO, so a molecule at confidence 0 scores
**exactly 0.0 by construction**, arithmetically identical to one genuinely
judged neutral. Methane is that case. This project refuses the score at zero
confidence and reports the confidence beside it at every other value.

**THE API IS NOT `sascorer`'s.** There is no `calculateScore`; the surface is
`readNPModel()` / `scoreMol(mol, fscore)` / `scoreMolWConfidence(mol,
fscore)`, and the model is a second argument that must be loaded first.
`readNPModel` also prints to **stderr** -- `print(..., file=sys.stderr)` --
measured after a `redirect_stdout` written first captured nothing and the
lines still appeared.

**verification = citation, DELIBERATELY NOT `citation_and_claim`.** The
module's source was read and the mechanism above confirmed from it, but no
PRINTED value gates the score: this model has no published table to check
against, which is exactly what distinguishes it from the paper. Upgrading this
row would need an oracle that does not exist.

### rdkit_bertz — RDKit, `rdkit.Chem.GraphDescriptors.BertzCT` -- an implementation of Bertz's index that deliberately changes…

<a id="rdkit_bertz"></a>

> RDKit, `rdkit.Chem.GraphDescriptors.BertzCT` -- an implementation of Bertz's index that deliberately changes its aromatic bond handling.

| | |
| --- | --- |
| Identifier | <https://github.com/rdkit/rdkit/blob/master/rdkit/Chem/GraphDescriptors.py> |
| Status | shipped |
| Verification | citation + claim |
| Verified | 2026-08-25 |
| Licence | BSD-3-Clause |
| Package | `rdkit` |
| Version source | `pyproject.toml` |

**WHAT ACTUALLY RUNS when this project reports molecular complexity**, as
distinct from [source:bertz1981], which is the method. Its docstring states
the divergence in its own words:

    The original implementation ... treats aromatic rings as the
    corresponding Kekule structure ... Upon further thought, this is the WRONG
    thing to do. ... THIS MEANS THAT THIS IMPLEMENTATION IS NOT BACKWARDS
    COMPATIBLE. Any molecule containing aromatic rings will yield different
    values with this implementation.

The reasoning is sound -- a kekulisation-dependent index gives one molecule
two values -- so this is a CORRECTION rather than a deviation. It is still not
the paper's arithmetic, and a printed aromatic value must never be used as an
oracle for it.

**citation_and_claim, BECAUSE THE STATED CONTRACT IS CHECKED NUMERICALLY.**
The docstring names two kekule forms of one molecule that the old
implementation scored differently. Measured live against the installed RDKit:

    CC2=CN=C1C3=C(C(C)=C(C=N3)C)C=CC1=C2C     706.238143
    CC3=CN=C2C1=NC=C(C)C(C)=C1C=CC2=C3C       706.238143

Equal, and both parse to the same canonical SMILES. That is an oracle the
paper cannot supply and this implementation can, which is what a separate
entry buys: the claim under test is *this code's* stated improvement, not the
1981 numbers.

**A WARNING IN THE SAME DOCSTRING DOES NOT REPRODUCE.** It says BertzCT
"barfs if the molecule contains a second (or nth) fragment that is one atom".
Tried on `[Na+].[Cl-]` (2.0000), aspirin sodium (348.4201), ammonium nitrate
(27.8743) and a lone `[Na+]` (0.0000) -- no raise anywhere. Recorded as *not
reproduced on the salts tried* rather than as absent, since this application
ships salts as fixtures.
