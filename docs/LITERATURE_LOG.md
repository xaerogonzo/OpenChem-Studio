# Literature log: what was looked at, and what came of it

`docs/sources.toml` (rendered as `docs/SOURCES.md`) is the **guarded provenance registry**: an entry
there must back something a tracked file uses, and is checked. This log is the other half, and it exists
so that a later session does not repeat a search: **every paper that was opened for a question, including
the ones that turned out not to answer it**, with what it was read for, how deeply, and what was found.

It is hand-edited and checked by nothing, on purpose: a negative result ("this paper is not an energy
source") is exactly what a guard on `used_by` cannot hold. Where a paper IS in the registry its `key`
is given and the registry entry is authoritative for the citation. Identity details below are the ones
printed in the file itself (DOIs are deliberately not repeated here: the DOI guard requires every DOI in a tracked document to be in the registry, and this log is for papers that are not); where a file prints less (a scan, an author manuscript) this says so rather
than filling the gap. Files are in Alex's `Sci Downloads`.

**Read depth** is stated per entry: *full* (read through for the claim), *tables* (the relevant tables
read), *identity + abstract* (first pages only: do not treat the verdict as more than that), *scan*
(no text layer).

## Tautomer energetics (Phase O and Phase R)

| file | what it is | read for | depth | outcome | registry key |
|---|---|---|---|---|---|
| `trygubenko2002.pdf` | Cytosine, 5 gas-phase structures, CCSD(T) to the basis-set limit (PCCP 4, 4192) | the cytosine row | tables | the criteria-v1/v2 cytosine reference | `trygubenko2002` |
| `belova2014.pdf`, `belova2014_si.pdf` | Acetylacetone enol/diketo (J. Org. Chem. 79) | the acetylacetone row | tables + SI energies | SI energies used, not Table 1: Table 1 and the SI disagree on two B3LYP labels | `belova2014` |
| `fogarasi2010.pdf` | Converged tautomerization energies, small systems (J. Mol. Struct. 978) | acetaldimine/vinylamine and two optional rows | tables | used | `fogarasi2010` |
| `goller2022.pdf`, `Göller2022_si/` | Tautomer benchmark, DLPNO-CCSD(T)/def2-QZVPP (J. Comput.-Aided Mol. Des.) | 2-pyridone row; held-out indazole and hypoxanthine | full + Table 1 positional extraction | Table 1 fails its own checksum for adenine and 1,2,3-triazole; the SI names fix structure identity but carries no absolute CCSD(T) energies | `goller2022` |
| `balabin2009.pdf` | Triazoles, focal-point CCSD(T)/CBS (J. Chem. Phys. 131, 154307) | held-out triazole rows | Table III full | used; its 3.98 equals Goller's implied gas value, which identifies Goller's printed 4.36 as the typo | `balabin2009` |
| `hanus2004.pdf` | Adenine tautomers, RI-MP2/TZVPP | adenine as a held-out system | tables | RI-MP2, not coupled cluster, so it fails the selection rule: adenine excluded | `hanus2004` |
| `Catalán1996.pdf` | Importance of aromaticity on the relative stabilities of indazole annular tautomers, ab initio (J. Chem. Soc., Perkin Trans. 2, 1996) | indazole corroboration | tables | MP2 3.6 kcal/mol, sign and rough size only | `catalan1996` |
| `Brovarets2013.pdf` | Hypoxanthine, 21 tautomers, MP2 | hypoxanthine ordering | tables | ordering only, no number transcribed | `brovarets2013` |
| `ganyecz2019.pdf` | Thermochemistry of uracil, thymine, cytosine, adenine (J. Phys. Chem. A 123, 4057) | adenine and cytosine tautomers | full | adenine only as the canonical form, so it does NOT rescue adenine; cytosine only for tautomers | `ganyecz2019` |
| `Barone2023.pdf`, `Barone2023_si.pdf` | Cytosine tautomers, CCSD(T)-F12 composite (J. Chem. Theory Comput. 19, 4970) | cytosine corroboration | abstract + Table 4 located | relative electronic energies in cm-1; a second look at the existing cytosine system, nothing transcribed | `barone2023` |
| `Perry2025.pdf`, `Perry2025_si/` | Tautomerism in crystal structure prediction, DLPNO-CCSD(T1) benchmark (author manuscript) | which functionals to screen | full for the functional-ranking passage | wB97M-V and revDSD-PBEP86-D4 best, routine GGA/hybrids poor; M06-2X not mentioned; large drug-like systems | `perry2025` |
| `moreno1990.pdf` | 2-pyridone/2-hydroxypyridine, CISD/DZP | the pyridone row | full | too uncertain (its own cited literature spans about 5 kcal/mol): corroboration | none (no DOI printed) |
| `rendell1993.pdf` | 2-pyridone, distributed CCSD(T) | the pyridone row | full | small bases, SCF geometries, best estimate adds zero-point: not an electronic energy | `rendell1993` |
| `Hejazi 2016.pdf` | 2-hydroxypyridine/2-pyridone, CCSD | the pyridone row | full | zero-point-inclusive totals: not the declared quantity | `hejazi2016` |
| `fogarasi2008.pdf` | Cytosine dynamics; cites CCSD(T) ranges | cytosine uncertainty | read | secondary citation, places 3a about 1 kcal/mol from Trygubenko | none |
| `delchev2001.pdf` | Acetylacetone, HF/BLYP | acetylacetone | read | its 0.008725 a.u. includes zero-point corrections | none |
| `rzepiela2020.pdf` | Uracil, six tautomers, B3LYP-D3 | uracil cross-check | read | second-lowest more than 10 kcal/mol up: lopsided, not a reference | none |
| `wieder2021.pdf` | Solution and vacuum free-energy ratios, ML potential | tautomer populations | read | a different quantity (free energy): not eligible | none |

## Held-out candidates and gap-fillers that did NOT become references (second and third rounds)

| file | what it is | read for | depth | outcome |
|---|---|---|---|---|
| `Begtrup1988.pdf` | 15 pages, no text layer, so its title was not read | a possible indazole/azole value | **scan, no text layer** | skimmed as images in an earlier session; not used. Anything transcribed from it would need an image read |
| `cox1990.pdf` | 1,2,3- and 1,2,4-triazole tautomerism, gas phase and aqueous (J. Phys. Chem. 94, 5499) | triazole gas-phase energies | abstract confirmed this session; earlier reading not recorded | MP2/6-31G**//3-21G **with zero-point effects**: not the electronic quantity; corroboration of which tautomer is lower |
| `davarski1998.pdf` | Quantum-chemical study of 1,2,3- and 1,2,4-triazoles (Chem. Heterocycl. Compd. 34, no. 5) | triazole energies | abstract confirmed this session; earlier reading not recorded | semiempirical and MP2: not coupled cluster; agrees on 2H-1,2,3 and 1H-1,2,4 being more stable |
| `anandan2004.pdf` | Five tautomeric forms of indazole, MP2/B3LYP/B3PW91 6-311G(2d,2p) (J. Mol. Struct. THEOCHEM) | indazole | abstract confirmed this session; earlier reading not recorded | not coupled cluster: fails the selection rule |
| `Kim2007.pdf` | Adenine 9H to 7H and 9H to 3H tautomerization facilitated by water (J. Phys. Chem. A) | adenine tautomer energies | identity + abstract | a microsolvation barrier study, not a gas-phase electronic-energy reference |
| `Claramunt2024.pdf`, `Claramunt2024_si.pdf` | Addition of azoles to acetone-d6, NMR and computation | triazole corroboration | read in an earlier session; the quoted figures are from that reading | cites 26.1 kJ/mol CCSD(T)/cc-pCVTZ for 4H-1,2,4-triazole (matching Balabin's 6.25 kcal/mol) and 15.9 kJ/mol for 1,2,3-triazole **including ZPVE**: corroboration only |
| `Rybczyński2023.pdf`, `Rybczyński2023_si/` | Tautomeric equilibrium in 1-benzamidoisoquinoline derivatives, Molecules 28, 1101 | whether DLPNO-CCSD(T) reorders DFT | skimmed in an earlier session | DMSO solution, wB97X-D/def2-TZVP; only the methodological point. Not a reference |
| `alkorta2022.pdf` | NH-indazoles with formaldehyde in HCl, NMR and crystallography (J. Org. Chem. 87, 5866) | an indazole energy | **identity + abstract only** | a reaction-mechanism study, not a tautomer-energy source: nothing used |
| `kim2008.pdf` | Densities of solid energetic molecules from surface electrostatic potentials (J. Comput. Chem.) | (it was suggested as a "Kim" tautomer paper) | identity | **not a tautomer paper at all**; unrelated to this work |

## Cation states of planar molecules (the fourth Fukui gate and the literature pass of 2026-10-19)

What was wanted: for a planar molecule, which cation states are lowest, which orbital each is assigned to (sigma lone pair or pi, with the symmetry label), and the vertical energy of each, to check what the Fukui search reads f- from
(`benchmarks/fukui_gate_4/PREREGISTRATION.md`). **The first twelve rows are the papers the gate's numbers came from (all in the registry); the next are papers read afterwards for what else they hold, and the last are the books.** Depth: every table
number reported was checked against a rendered page image unless a row says "text layer only" (these are 1969-1984 scans whose text layer scrambles columns). The extracts themselves (tables, page numbers, paraphrased statements) are working notes in the
maintainer's library (`Sci Downloads/_extracts/`), not in this repository, because the research README says to check a paper's licence before transcribing its tables.

### The gate's own sources (each has a registry row)

| file | what it is | read for | depth | outcome | registry key |
|---|---|---|---|---|---|
| `gleiter1972.pdf` | Photoelectron spectra of azabenzenes and azanaphthalenes I: pyridine, diazines, s-triazine, s-tetrazine (Helv. Chim. Acta 55, 255) | the diazines' assigned vertical IPs | full | Table 2 is the diazine reference (n, pi, n, pi; pyridazine n, pi, pi, n). **Vertical minus adiabatic follows the hole: 0.3 to 0.7 eV for sigma n bands, 0 to 0.13 for pi** (its Tables 1, 4, 6), so a delta-SCF at the neutral geometry belongs against the vertical column. Its Table 1 prints one of Dewar's pyridazine values as 11.61 where Dewar has 11.16. The file opens on the tail of the preceding article | `gleiter1972` |
| `piancastelli1983.pdf` | Angular distribution parameter versus photon energy for mono- and diazabenzenes (J. Am. Chem. Soc. 105, 4235) | pyrimidine, pyrazine, pyridine | abstract, the pyrazine and pyrimidine paragraph, the pyridine conclusion | confirms n, pi, n, pi for pyrazine and pyrimidine from beta, and **pyridine's n (9.59) below pi (9.73)** | `piancastelli1983` |
| `shojaei2010.pdf` | Electron momentum spectroscopy of pyrimidine at the ADC(3) level (Chem. Phys. Lett. 498, 45) | Table 1 | table, page image | ADC(3) and OVGF put the pi (1a2) state before the lone pair (11a1) at 11.3 to 11.5 eV, **the reverse of Gleiter's order**; **a sigma hole moves +0.56 eV from 6-31G to cc-pVDZ++ where a pi hole moves +0.11**, the direction of the gate's sigma-too-low bias | `shojaei2010` |
| `holland2013.pdf` | Pyridazine, photoabsorption and TDDFT, with CAS-SCF and NEVPT2 ionization energies (J. Phys. B 46, 175103) | Table 1 | table, page image; first pages | NEVPT2 n-, pi, pi, n+ at 9.18, 10.68, 11.09, 11.26 sides with Gleiter's labels (Asbrink labels the two pi states the other way); Koopmans puts the pi state below the lone pair | `holland2013` |
| `stener2011.pdf` | Pyrimidine and pyrazine, photoabsorption and TDDFT (J. Phys. B 44, 075203) | Table 1 | table, page image | the second experimental table of the diazines' lowest bands (Asbrink for pyrimidine, Fridh for pyrazine); **its two verticals for pyrimidine's 11a1 and 1a2 are the reverse of Asbrink's own table**; its LB94 eigenvalues are not ionization energies | `stener2011` |
| `patanen2021.pdf`, `patanen2021_si.pdf` | Imidazole valence photoelectron spectra, ADC(3), CC3, EOM-IP-CCSD (J. Chem. Phys. 155, 054304) | Table II, relaxation of the 15a' orbital | tables II and IV, page images; the SI and Table III from the text layer only | X 2A'' (pi) lowest, A 2A' (n sigma) 1.28 eV above (best estimate), B 2A'' within 0.2 eV of it and its order uncertain; **only X and A are the lowest state of their symmetry** | `patanen2021` |
| `cradock1973.pdf` | Molecular energy levels of the azoles, PES and ab initio (Tetrahedron 29, 2173) | Table 1 and its assignment reasoning | table, page image; text | pyrazole pi 9.15, pi 9.88, n 10.7 and imidazole, pyrrole, triazoles, tetrazole. **Its order is assigned by an ab initio Koopmans ordering, so it is circular; Baker (below) assigns pyrazole's 10.0 band to the lone pair** | `cradock1973` |
| `kobayashi1982.pdf` | Photoelectron angular distributions of some isoxazoles (Bull. Chem. Soc. Jpn. 55, 3915) | oxazole's bands | a scan with no text layer; OCR and page images | oxazole 9.83 (pi), 11.19 (n), 11.80 (pi), quoted from Palmer et al. 1977 (not held); the order pi, n, pi is Palmer's and is supported here by a perturbation reading | `kobayashi1982` |
| `trofimov2008.pdf` | Photoelectron spectra of furan, pyrrole, thiophene and selenophene at the ADC(3) level (Chem. Heterocycl. Compd. 44, 1101; the title prints "selenole") | Tables 1 and 2 | full; its experimental values are band readings, not vertical benchmarks | 1a2 (no heteroatom weight) lowest in furan, pyrrole and thiophene and level with 2b1 in selenophene, 2b1 above it by 1.5, 0.7, 0.3 (0.5 experiment) and 0.0 eV; the innermost pi loses 30 to 60 % of its intensity to satellites | `trofimov2008` |
| `trofimov2017.pdf`, `trofimov2017_si.pdf` | Ionization of pyridine: orbital relaxation and electron correlation (J. Chem. Phys. 146, 244307) | Table V and the relaxation discussion | full; Tables I, II and VI from the text layer only; the SI is figures only | the EOM-IP-CCSDT ladder 7a1 (sigma) 9.57, 1a2 9.72, 2b1 10.42, 5b2 12.74; **relaxation lowers the nitrogen lone pair by 2.7 eV and a pi level by 0.8 to 1.0; correlation raises them by 1.57 and 1.18**; the lowest state depends on the method (delta-SCF and ADC(3) put pi first); a UHF-based geometry optimization of the 2B2 state failed because in C1 all the cation states share one irreducible representation and the variational UHF solution converges to the lowest, 2A2 (p. 244307-6) | `trofimov2017` |
| `schafer1973_chalcogenophene_reversal.pdf` | The two highest pi orbitals reverse from thiophene through selenophene to tellurophene (J. Chem. Soc., Chem. Commun. 1973, 541) | selenophene | full (two pages) | selenophene's two orbitals nearly degenerate; 1a2 has a node at the heteroatom, 2b1 is about 80 % on sulphur in thiophene (CNDO/2) | `schafer1973` |
| `holland2017.pdf`, `holland2017_si.pdf` | 2- and 3-chloropyridine valence photoelectron spectra, EOM-IP-CCSD, CC3, ADC(3) (J. Chem. Phys. 147, 164307) | the statement about delta-SCF and symmetry, the ladders | full; the SI from the text layer | **"only the lowest state of each symmetry can be treated within the delta-SCF framework"** (p. 164307-8), the limit the gate found; 4a'' (pi) and 14a' (n sigma) 0.48 eV apart for 2-chloropyridine and 0.25 for 3-, both the lowest of their symmetry; the other states are not | `holland2017` |

### Read afterwards, for what else they hold (not registered: nothing shipped is built from them)

| file | what it is | read for | depth | outcome |
|---|---|---|---|---|
| `baker1970_analchem.pdf`, `baker1970_nitrogen_lone_pairs.pdf` | Baker, Betteridge, Kemp, Kirby: photoelectron spectra of five-membered heterocycles (Anal. Chem. 42, 1064) and nitrogen lone pairs in azines and azoles (Chem. Commun. 1970, 286) | pyrazole, furan, pyrrole, thiophene | full; Tables I and IV from the page images | **Table IV labels pyrazole's 9.39 and 10.73 eV bands as the two pi IPs, so the 10.00 band between them is the lone pair (pi, n, pi, a sigma gap near 0.61): the opposite of Cradock's order.** This corrected a statement of the gate's own record (it had read 10.73 as the sigma state). Pyridine's lone pair is put at 9.8. The Anal. Chem. file opens on the tail of the preceding article |
| `fringuelli1976.pdf`, `distefano1973.pdf` | Substituted furans, thiophens, selenophens and tellurophens, PES (J. Chem. Soc. Perkin 2, 276) and ionization energies of selenophen and tellurophen by electron impact (Chem. Phys. Lett. 22, 132) | selenophene | full | **selenophene I(pi3, a2) 8.88 below I(pi2, b1) 9.14, a gap of 0.26 eV, the order called well established**; tellurophene's is reversed; electron-impact first IPs 9.01 (selenophene) and 8.60 (tellurophene). The gate found a2 lowest by 0.182 eV |
| `asbrink1972_pyrimidine.pdf`, `asbrink1972_pyridazine.pdf` | Rydberg series in small molecules XVI (pyrimidine) and XVII (pyridazine): PES, UV, mass and electron-impact spectra (Int. J. Mass Spectrom. Ion Phys. 8, 215 and 229) | the bands of each | full; the rotated Table 1 of each read by eye from the page image | pyrimidine adiabatic 9.32 (7b2), 10.40 (2b1), 11.1 (1a2), 11.3 (11a1), 13.6 and **vertical 9.7, 10.5, 11.2, 11.5, 13.9 (pi before the lone pair at the third and fourth bands)**; pyridazine 0-0 bands 8.706, 10.483, 13.504 (**adiabatic gap 1.78 against the vertical 1.30**); it labels pyridazine's two pi states the other way from Gleiter and Holland |
| `heilbronner1972.pdf`, `gleiter1970.pdf` | Methyl- and trimethylsilyl-pyridines (Helv. Chim. Acta 55, 289) and the lone-pair interaction in the diazines (Angew. Chem. Int. Ed. 9, 901) | pyridine's order; the n+/n- splittings | full | **pyridine vertical 9.60 (lone pair), 9.75 (pi 1a2), 10.50 (pi 2b1), the same ladder, to 0.05 eV, as the EOM-IP-CCSDT calculation and the gate's calibration**; the communication has pyridazine's pi(b1) at 10.9 "uncertain" where the 1972 paper merges it into one 11.3 peak. The communication opens on the tail of a preceding article |
| `ramsey1979.pdf` | Imidazole basicity and PES ionization energies (J. Org. Chem. 44, 2093) | imidazole's bands | first two pages and the abstract; the agent read it fully | first vertical IE recalibrated to 8.96 eV (8.78 in the 1973 paper: calibration moves values by 0.2 eV); the second band at about 10.4 eV holds the lone pair and a pi orbital unresolved; CNDO/2 puts the lone pair 0.63 eV below the pi |
| `suffolk1974.pdf` | The photoelectron spectra of the perfluorodiazines (J. Electron Spectrosc. 3, 53) | the order after perfluorination | full | **the lowest band becomes pi in tetrafluoropyrimidine (10.75) and tetrafluoropyrazine (10.34)** while tetrafluoropyridazine stays n (10.70, by deconvolution): a series where the order flips. Its parent-diazine columns are Gleiter's |
| `dewar1969.pdf` | PES of azabenzenes and azanaphthalenes with MINDO assignments (J. Chem. Phys. 51, 263) | first IPs of 12 molecules | tables and discussion | **historical: its "first IP is pi" for pyridine and pyrazine was the onset of the n band** (Gleiter p. 264); the azanaphthalene orders are not usable without the later papers (not held) |
| `hush1975.pdf` | First vertical IPs of nucleic acid bases (Chem. Phys. Lett. 34, 11) | pyrimidine's first IP, the bases | first page and abstract; the agent read all three pages | first IP only (purine, hypoxanthine, xanthine, cytosine, thymine, uracil, adenine, guanine), assigned to the highest pi level; no second state |
| `gan1984.pdf` | He I and He II PES of the benzoyl halides (J. Chem. Soc., Faraday Trans. 2 80, 1281) | the carbonyl-oxygen lone pair against the ring pi bands | abstract and Tables 1 and 2; the agent read it fully | experiment only (no correlated reference): the carbonyl-O lone pair lies above the ring pi band; **it covers benzoyl fluoride, chloride and bromide, not benzaldehyde** |
| `deleuze2001.pdf`, `deleuze2002.pdf` | Valence ionization bands of polycyclic aromatic hydrocarbons I (benzene to pentacene) and II (azulene, phenanthrene, pyrene, chrysene, triphenylene, perylene) (J. Chem. Phys. 115, 5859 and 116, 7012) | ladders; the pole-strength rule | full; Table IX of part I from the text layer only | naphthalene's seven lowest states are D2h-labelled at ADC(3) accuracy, 0.2 to 0.3 eV, so usable as a reference; **an OVGF pole strength below 0.85 marks a breakdown of the orbital picture (a state a delta-SCF cannot represent), and pi levels break down at lower energy than sigma**; the larger PAHs have more than 14 heavy atoms; four likely misprints in the tables are flagged in the extract and left uncorrected |
| `holland2016.pdf` | s-triazine valence states, photoabsorption and ab initio (Chem. Phys. 477, 96) | the n/pi gap and degeneracy | full | CCSD and CCSDR(3) at aug-cc-pVTZ-f; the e' (n) and e'' (pi) levels are degenerate and Jahn-Teller affected, so a hole there is not a single-determinant state; sigma n below pi by 1.56 eV (CCSD) |

### The books (seven volumes; mined for assigned states, 2026-10-19)

Each was searched by a page index of where the target molecules are named, and the numbers reported were read from rendered page images unless marked. They are textbooks and compendia, so the useful content is scattered; the molecules the
gate cares about are mostly absent from them (**imidazole, pyrazole, oxazole, isoxazole and thiazole have no printed ionization energy in any of the seven**). The text layers are OCR; about 125 of the 2,691 pages have none.

| file | what it is | read for | depth | outcome |
|---|---|---|---|---|
| `robin1974_higher_excited_states_v1.pdf`, `robin1975_higher_excited_states_v2.pdf` | M. B. Robin, *Higher Excited States of Polyatomic Molecules*, vols 1 and 2 (Academic Press 1974, 1975) | azines, five-membered rings, benzene, planar n/pi pairs | page-index guided, figures and tables from page images | absorption (Rydberg) books that quote IPs from PES papers in prose; vertical is the band maximum and adiabatic the (0,0) band. **Azines: the first IP is a nitrogen lone pair for pyridine (77,400 cm-1 vertical, 9.60 eV; 75,000 adiabatic), pyrimidine, pyridazine, s-triazine and s-tetrazine, with pyridine's pi3 (a2) only about 1,200 cm-1 above and pi2 at 84,700 (10.50 eV); Robin holds to Gleiter's order against Jonsson's.** Furan 71,630 (1a2) and 83,120 (2b1), pyrrole 66,200 and 74,190, thiophene 71,540 and 76,770, all vertical; selenophene's pair near-degenerate, tellurophene's reversed by 4,350 cm-1. Planar n/pi pairs within 1.5 eV: acrolein (n_O 10.1 eV, pi2 0.82 eV above), formic acid, formamide (n_O and pi2 about 0.2 eV apart, reversed by N-methylation), hydrazoic acid (1.46 eV), carbonyl fluoride; about 20 further candidates listed in the extract. The v2 PDF repeats PDF pages 300 to 356 at 357 to 413 |
| `robin1985_higher_excited_states_v3.pdf`, `eland1974_photoelectron_spectroscopy.pdf`, `ballard1978_pes_and_mo_theory.pdf` | Robin vol. 3 (1985), J. H. D. Eland, *Photoelectron Spectroscopy* (Butterworths 1974), R. E. Ballard, *Photoelectron Spectroscopy and Molecular Orbital Theory* (Hilger 1978) | benzene, HCN, N2O, small planar molecules, relaxation of sigma against pi holes | tables from page images; two Ballard figures digitized (marked, about +/-0.1 eV) | benzene (Eland Table 4.3, Ballard Table 57.1), HCN (Ballard Table 29.1), N2O (Eland Table 7.2), formaldehyde, acetaldehyde, acetone (Robin), cyanogen. **Ballard's HCN table (checked here against the page image): Koopmans 5sigma 15.85 against a relaxation- and correlation-corrected 13.92 eV, 1pi 13.65 against 13.50; the sigma hole moves 1.93 eV and the pi hole 0.15, taking a 2.20 eV Koopmans gap to 0.42 with pi still lowest.** Benzene's SCF-against-observed table has sigma shifts of 2.5 to 3.1 eV against 2.06 for the lower pi (1a2u). Pyridine and pyrazine appear only in Ballard's Fig. 58.2, which prints no energies (about 9.7 for both the lone pair and the pi 1a2, pi 2b1 at 10.5; pyrazine lone pair 9.65, pi 10.2, digitized). Eland gives the lone-pair splittings of pyrimidine (1.5 eV), pyridazine (2.0) and pyrazine (-1.7). An unresolved conflict: Eland labels HCN+'s nitrogen lone-pair hole X 2Sigma+ below A 2Pi, Ballard's calculation puts pi lowest, and neither book prints observed vertical energies |
| `turner1970_molecular_pes_handbook.pdf` | D. W. Turner, C. Baker, A. D. Baker, C. R. Brundle, *Molecular Photoelectron Spectroscopy: a handbook of He 584 A spectra* (Wiley 1970) | the azines, furan, benzene derivatives, small molecules | printed numbers checked on page images; about 70 pages have no text layer and were read from OCR and images; figure-read values (about +/-0.1 eV) are marked | **pyridine's lowest states were unsettled in 1970: scheme (i) pi, pi near 9.2 then n at 10.5, scheme (ii) pi 9.2, n about 9.5, pi about 10.5; printed 9.26 (adiabatic), 10.5, 12.27 (checked here), and an earlier low-resolution list 9.28, 10.54, 12.22, 13.43.** Pyrazine 9.29, 10.15, about 11.4 and 11.62 eV with Turner favouring pi then a near-nonbonding second band; Clementi's calculation gives n, pi, pi, n and Del Bene and Jaffe pi, n, pi, n. Pyrimidine and pyridazine only in text and a schematic figure. No pyrrole, thiophene, s-triazine, azoles, acetophenone or styrene. Chapters 3, 7, 8 and 14 were only partly swept; a "9.2" in the diazine separations looks like a misprint |
| `rabalais1977_principles_uv_pes.pdf` | J. W. Rabalais, *Principles of Ultraviolet Photoelectron Spectroscopy* (Wiley 1977) | substituted benzenes, amides, thiophene, pyridine | Table 10.4 read in full from page images; the rest by index | **Table 10.4 (vertical): the two outer pi levels (b1 then a2) are toluene 8.72 and 9.24 eV, aniline 7.71 and 8.94, phenol 8.37 and 9.28, fluorobenzene 9.11 and 9.82 (splittings 0.52, 1.23, 0.91, 0.71); benzaldehyde pi(b1) 9.40, n(O) 9.69, pi(a2) 9.81; nitrosobenzene has its lone pair at 8.09, below both pi bands.** Amides are the closest n/pi crossings (formamide n 10.13 with pi at or below 10.51, N-methylation reverses the order, N-methylacetamide n = pi = 9.68). For pyridine it says the first band "obviously contains two transitions" and the order is immaterial (about 0.13 eV apart); the perfluoro shifts are pi3 0.47, pi2 0.87, n 2.41, sigma 1.93 eV. Thiophene's two lowest states are both pi (Fig. 11.2, labels only). Its aniline n band is printed 10.45 in the table and 10.78 in the text. The two books disagree on benzene: Turner tentatively puts 1a2u(pi) at 11.5 eV, Rabalais puts 3e2g(sigma) at 11.49 and the pi at 12.1 |

## Oxygen balance beyond C/H/N/O, and the bromine hunt (2026-10-23 to 2026-10-24)

What was opened to find what each element burns to, in the order it was read. "Also holds" is the point of
keeping this: **material a later calculator could use**, noted while the paper was open and never
transcribed. Registry keys are authoritative for the citations; DOIs are in `docs/sources.toml`, not here.

| file or key | what it is | read for | depth | outcome | also holds (for later) |
|---|---|---|---|---|---|
| `meyer2016` | Meyer, Koehler & Homburg, *Explosives*, 7th ed. | per-element products; Table 21; 35 printed balances | full for every balance | the anchor: all 35 reproduce; chlorine to HCl stated on p321 | heats of formation and detonation data for hundreds of explosives (Kamlet-Jacobs checks) |
| `conkling2019` | Conkling & Mocella, *Chemistry of Pyrotechnics*, 3rd ed. | pyro valences (Table 2.5), grams of fuel per gram of O (Tables 3.4, 3.5) | tables | 11 elements reproduce; Fe and Cu refused until the charge rule | composition and colour tables for pyrotechnic mixtures |
| `persson1994` | Persson, Holmberg & Lee, *Rock Blasting and Explosives Engineering* | an independent closed form (Eq. 4.43) | section 4.4 and the equation page image | Al, B, C, Ca, Cl, F, H, K, N, Na, O agree term for term; no bromine | commercial-explosive properties, detonation and blast design |
| `klapotke2017`, the 3-volume *Encyclopedia* | Klapotke's textbook and Energetic Materials Encyclopedia | Cl2 versus HCl entries; iodine, boron, phosphorus | vol 1-3 searched | Cl2 convention found (three entries); no bromine | per-compound entries giving OB, density, enthalpy of formation and detonation values |
| `he2016` | Shreeve's iodine-rich salts | iodine's product | tables | I2, formula is the CO basis | heats of formation and detonation values for iodine-rich salts |
| `shancita2020`, `shimizu1996`, `amcp706187`, `jain1987`, `akhavan2011`, Davis (*Chemistry of Powder and Explosives*) | iodates, fireworks, the Army pyrotechnics handbook, Jain's method, Akhavan, Davis | copper, iron, bromine, iodine, phosphorus, molybdenum, tungsten | searched | each settled one element; none printed bromine | not catalogued: read only for the product questions |
| `cooper` (*Explosives Engineering*, 1996) | Cooper | bromine | searched | C/H/N/O only | not catalogued: read only for the product questions |
| the 68 Klapotke-group LMU dissertations | group theses, 2000s to 2026 | a bromine balance | text layers scanned, every bromine formula checked against printed numbers | none printed; bromine appears only as precursors and bromide counter-ions; one thesis states cerium (`dufter2026`) | very large compound tables: OB, density, enthalpy of formation, sensitivities, detonation values per compound |
| the brominated-TNT preprint and its SI | preprint on brominated TNT derivatives | a bromine OB column | full | none printed | measured densities and sensitivities of brominated TNT analogues |
| `shanley1995.pdf` | Shanley & Melhem, Process Safety Progress 14 (1) | a bromine or halogen balance | all three pages | C/H/O formula only, no halogen of any kind; it argues OB is a poor hazard predictor | its Table 2 is a ready C/H/N/O hazard-rank set (about 25 substances) |
| `tsang1974` (NBSIR 74-551) | Tsang & Domalski, CHETAH criteria appraised | the bromine product | pp12-14 from the page images | **printed the HBr formula and propargyl bromide -94.1**: the first bromine source | 108 pages: CHETAH heat-of-decomposition and hazard criteria, explosion-temperature and thermal-surge tests for dozens of compounds, **an appendix of bond dissociation energies** (the BDE calculator) |
| `lease2023` | Lease et al., halogenated PETN derivatives | a bromine balance | Table 3 | three bromo values reproduce with HBr (0.3); its Cl and I rows look swapped | DFT heats of formation and explosion, heat capacities and drop-hammer impact sensitivity for 12 PETN derivatives; crystal structures |
| `wang2024` | Wang et al., 3-bromo-5-fluoro-2,4,6-trinitroanisole | a bromine balance | Tables 1 and 5 and the text | two bromine values and a fluorine one reproduce to the digit | Table 1 pairs OB with density, measured and calculated heats of formation, melting and decomposition points, impact and friction sensitivity, detonation velocity and pressure for eight carrier explosives: a ready Kamlet-Jacobs and density check set |
| the patent for the same compound (CN 117447330 A) | Chinese patent application | its OB | full (6 pages) | prints -40.00, the halogens ignored; disagrees with the paper above and is not followed | none beyond the one compound's melting point |
| *Blue-Colored Pyrotechnics using Copper(I) Bromide as Emitter* (inside the 564-page 42nd IPS Seminar proceedings, 2016) | Juknelevicius et al., a chapter in the proceedings | bromates and a bromide in compositions | the chapter's two tables | gives the compositions at a design target of "about -10%", not a balance per mixture; my arithmetic with HBr/KBr gives -5 to -13 across its eight, consistent but too loose to test | the proceedings are a 564-page pyrotechnics volume (this chapter alone gives burn rates, sensitivities and colour data for eight compositions); its other papers are not catalogued; `bis-isoxazole dinitrate` there prints OB on both bases |

## Crystal-density candidates for the Phase B density arm (2026-10-27)

The three published density methods that the preregistration (`benchmarks/energetics_props/PREREGISTRATION.md`
section 17) names as candidates D1, D4a and D4b. The tables are drawings or rotated scans, so each was rendered at
200 dpi and read by eye, then checked three ways (a row against its own arithmetic, a row against the printed
correlation, the two authors against each other). **The full transcriptions are not in the repository** (about 360
rows; the owner's instruction on bulk tables); the committed manifest holds counts, hashes and the findings by id.

| file or key | what it is | read for | depth | outcome | also holds (for later) |
|---|---|---|---|---|---|
| `tarver1979` | Tarver, J. Chem. Eng. Data 24 (1979) 136, group additivity for explosive densities | candidate D1 | Tables I, III, V (188 compounds) and the group volumes (26 + 47) in full | parameters transcribed and every group volume checked cell by cell; **the volume printed for furan is half its group sum** and 12 other rows disagree with their own arithmetic or formula | a measured-density column for 188 compounds, with the author's own error for each |
| `keshavarz2009_nitro` | Keshavarz and Pouretedal, J. Hazard. Mater. 169 (2009) 158, nitroaliphatics, nitrate esters and nitramines | candidate D4a | Tables 1 (72) and 2 (41) in full | every row reproduced by its printed correlation; reports an rms deviation in percent, so the 1.5x replication criterion is not applied; 80 of the 84 compounds shared with Tarver agree with its copy of Tarver's column to the printed digit | the ED/EI rules the author applies row by row |
| `keshavarz2009_arene` | Keshavarz, J. Hazard. Mater. 165 (2009) 579, polynitro arenes and heteroarenes | candidate D4b | Tables 1-4 (46 + 13) in full | **the CNG coefficient is printed -0.751 and only -0.0751 reproduces its tables**; Table 1's caption says 25 compounds and the table holds 21; five drawn structures could not be resolved to a connectivity | its reference list: two 2007 density papers by the same author and Nielsen's 1973 report are not held (recorded in `literature.toml`) |

Of the 256 distinct compounds the three papers print, 6 are in the COD corpus's manifest (1 in development, 5 held out),
so they are removed from these models' evaluation and counted. Nothing in these papers was compared with a COD label.

## The additive polarizability table's source (2026-11-05): searched, NOT found

What was wanted: where the 13-element table in `chem/electronic_properties.py` (`ADDITIVE_POLARIZABILITY`: H 0.3888, C 1.3266, N 0.9754, O 0.7658, F 0.4642, S 2.4772, Cl 2.2604, Br 3.3181, I 5.5593, and P, Si, B, Se)
came from. It was labelled Jensen et al. 2002 when added on 2026-07-30, with no source recorded; the label was removed on 2026-11-05 (see the CHANGELOG fragment). **Every search below came up empty, so the next session
should not repeat them.**

| file or search | what it is | read for | depth | outcome |
|---|---|---|---|---|
| `jensen2002.pdf` | Jensen, Astrand, Osted, Kongsted, Mikkelsen, dipole-interaction polarizability models (J. Chem. Phys. 116, 4001) | the table's numbers; metals | Table I read from the text layer; no supplementary material exists | **not the source**: a dipole-interaction model (atomic polarizability plus a damping parameter), fitted for H, B, C, N, O, F and Cl only. Best set converted at 0.1482 A^3 per a.u.: H 0.19, B 1.28, C 1.25, N 0.91, O 0.56, F 0.28, Cl 1.94. No metals, no S, Br, I, P, Si or Se |
| `miller1990.pdf` | Miller, additivity methods in molecular polarizability (J. Am. Chem. Soc. 112, 8533) | the table's numbers | Table I read from the page image | **not the source, but close in places**: ahp column H 0.387, F 0.296, Cl 2.315, Br 3.013, I 5.415; C 1.061 / 1.352 / 1.896 / 1.283 by hybrid; N 0.964 to 1.090; O 0.274 to 0.637; S 2.700 to 3.729; P 1.538. The table's F (0.4642), O (0.7658), Br (3.3181) and I (5.5593) match no column |
| `miller1979.pdf` | Miller and Savchik, atomic hybrid components (J. Am. Chem. Soc. 101, 7206) | the table's numbers | searched for the exact numbers | none present |
| `kang1982.pdf` | Kang and Jhon, additivity of atomic static polarizabilities and dispersion coefficients (Theor. Chim. Acta 61, 41) | the table's numbers | Table 1 read from the text layer; exact and three-decimal searches | **not the source**: valence-state polarizabilities for C (1.064, 1.382, 1.230, 1.529, 1.279), N (0.852 to 1.094), O (0.422 to 0.664), H 0.386 and P; no halogens, no S. None of the table's numbers appear |
| `applequist1972.pdf` | Applequist, Carl and Fung, atom dipole interaction model (J. Am. Chem. Soc. 94, 2952) | the table's numbers | Table I read from the text layer | **not the source**: its additive-model column (from Vogel 1948) has H 0.407 to 0.405, C 1.027, Cl 2.32, Br 3.465, I 5.531; its interaction-model column is H 0.135 to 0.167, C 0.878 to 0.360. The table's Br 3.3181 and I 5.5593 are near but not equal |
| `martin2000.pdf` | Martin, Gedeck and Clark, additive NDDO-based atomic polarizability model (Int. J. Quantum Chem. 77, 473) | the table's numbers | tables searched in the text layer | **not the source**: NDDO parameters and a comparison with Miller's set. One three-decimal coincidence, 2.260 for chlorine in a column of a comparison table, and no other value of ours |
| `jensen2001.pdf` | Jensen, atomic capacitance-polarizability model (Int. J. Quantum Chem. 84, 513) | the table's numbers | Tables I and IV located; exact and three-decimal searches | **not the source**: a dipole-interaction model like the 2002 paper, no additive table |
| `vogel1948.pdf` | Vogel, Part XIV, the parachors and refractivities of the halogens (J. Chem. Soc. 1948, 644) | the table's halogen values | text layer searched, exact and three-decimal; its refractivities converted to A^3 (x 0.3964) | **not the source**: R_D Cl 5.844, Br 8.741, I 13.954 = Cl 2.317, Br 3.465, I 5.532 A^3 (identical to Applequist's additive column). Ours (Cl 2.2604, Br 3.3181, I 5.5593) differ by 2.4 %, 4.2 % and 0.5 % |
| `vogel1948_Part XXIII.pdf` | Vogel, Part XXIII, atomic, structural and group parachors and refractivities (J. Chem. Soc. 1948, 1833) | the table's carbon, hydrogen, nitrogen, oxygen and sulfur values | summary table of R_D values read from the text layer (H 1.028, C 2.591, Cl 5.844, Br 8.741, I 13.954 and the group values); exact and three-decimal searches | **not the source**: H 0.4075 and C 1.027 A^3 against our 0.3888 and 1.3266. One exact-string hit, 1.3266, is a density of ethyl trichloroacetate |
| `bosque2002.pdf` | Bosque and Sales, polarizabilities of solvents from the chemical composition (J. Chem. Inf. Comput. Sci. 42, 1154) | the table's numbers | exact and three-decimal searches | **not the source**: a regression over solvents; none of the numbers appear |
| `thole1981.pdf` | Thole, molecular polarizabilities calculated with a modified dipole interaction (Chem. Phys. 59, 341) | the table's numbers | exact and three-decimal searches | **not the source**: none of the numbers appear. (A chatbot said its Table 3 prints H 0.407, C 1.027, N 1.236, O 0.604; those are Applequist's numbers, which we hold) |
| `jensen2000.pdf` | Jensen, Astrand, Sylvester-Hvid, Mikkelsen, frequency-dependent polarizability in an interaction model (J. Phys. Chem. A 104, 1563) | the table's numbers | exact and three-decimal searches | **not the source**: H, C, N, O, F, Cl only, none of the numbers appear |
| `blair2014.pdf` | Blair and Thakkar, additive models for the molecular polarizability and volume (Chem. Phys. Lett. 610-611, 163) | the table's numbers | exact and three-decimal searches (four pages) | **not the source**: none of the numbers appear |
| all 912 PDFs in Sci Downloads | the whole library | the six numbers H 0.3888, C 1.3266, N 0.9754, S 2.4772, Br 3.3181, I 5.5593 (two or more on one file) | text layers, exact strings | one hit, `CRC_Handbook_of_Chemistry_and_Physics_97.pdf`: two unrelated densities in the organic-compound table (pages 302 and 676). Nothing else |
| the same files, by content | files mentioning polarizability five or more times: 36, none with an atomic additive table for these elements (the largest are Chen's thesis, Verstraelen's EEM papers, Nocito, Chelli, Mathieu, Pearson) | any table of atomic or group polarizabilities | counts and a pattern for pages carrying a polarizability heading with H and C numbers | no page found; the two Miller papers and Jensen 2002 are the only atomic-polarizability sources held |
| the 12 files with no text layer (13 were listed; `X-ray of -7.pdf` is not in the folder) | rendered and read by eye 2026-11-05: `acta_vol_17_p2455-2460` (disiloxane structure, Acta Chem. Scand. 1963), `Barbituate Optical Isomers` (anaesthesia paper), `Begtrup1988` (1,2,3-triazole tautomers, microwave and electron diffraction), `hancock1996` (hard and soft acid-base behaviour), `kobayashi1982` (isoxazole photoelectron spectra), `mann1947` (Mann-Whitney test), `vogel1996` (the ECW model); `Indazole Derivatives` (a patent application), `cox_pilcher1970` (thermochemistry book), the Army explosives pamphlet and `explosives-propellants-and-pyrotechnics` (title pages and contents only), `32565619-the-mathematics-of-games-and-gambling` (by title) | any atomic or group polarizability table | first page of each; contents for the books | **none concerns polarizability.** A table deep inside a book was not looked for page by page |
| The vendor's polarizability page (web) | the program the table was matched against | the method's references | read | cites Miller and Savchik 1979 for one method and Jensen et al. 2002 for the other; prints no per-element values |
| Kang and Jhon, Theor. Chim. Acta 61, 41 (1982) (web) | an additive atomic polarizability set | the values | citation confirmed only | **not held**; its values were not seen |

| `CRC_Handbook_of_Chemistry_and_Physics_97.pdf`, pages 1798 to 1809 ("Atomic and Molecular Polarizabilities", T. M. Miller) | a second, independent set of experimental molecular polarizabilities, incl. B, Si, P and Se compounds | small-molecule accuracy of the refitted table | parsed (`benchmarks/polarizability/crc_parse.py`, `crc_resolve.py`), 704 records, 592 not marked calculated, 305 resolved to a structure and not in Bosque's set | **used as data and as the holdout of the second refit** (`PREREGISTRATION_2.md`); it showed the first table 16 % low for six atoms or fewer. Boron has two usable molecules and selenium one: not enough to fit |

**Outcome (2026-11-05): the table was replaced rather than traced.** Its values were refitted to Bosque and Sales' experimental solvent polarizabilities (`benchmarks/polarizability/`), so the old table's source no longer matters to the product; this entry stays so the search is not repeated. For the old table, what is established is only that it reproduces 13 experimental molecular polarizabilities (5.7 % mean absolute error) and that its carbon (1.3266) and hydrogen (0.3888) sit near The vendor's displayed
1.36 and 0.39. **Ten papers named as leads were obtained on 2026-11-05 (the first four, then Vogel's two 1948 papers, Bosque and Sales, Thole, Jensen 2000 and Blair and Thakkar) and searched, and none is the source (rows above).** Where to look next, if anyone needs it: Le Fevre's refraction papers (not held), Miller's group- and bond-polarizability papers (not held), the source code of other programs, or the vendor itself. Converted to molar refraction (our value divided by 0.3964), the table reads H 0.98, C 3.35, N 2.46, O 1.93, F 1.17, S 6.25, Cl 5.70, Br 8.37, I 14.02, which is not Vogel's set (H 1.028, C 2.591). Two sets close to ours in places (Miller 1990's, Applequist's additive column) suggest a table assembled or rescaled from several sources, which cannot be shown.

## Hypervalent molecular geometries for the VSEPR builder (2026-11-13)

What was read to give `chem/vsepr_geometry.py` measured bond lengths and angles, and what came of each. DOIs are in the
registry (`docs/sources.toml`) for the papers that ship numbers; none is repeated here. The point of the section is the
negative results: **a compilation can be right about a number and wrong about what it means.**

| file or page | what it is | read for | depth | outcome | registry key |
|---|---|---|---|---|---|
| `robiette1971.pdf` | Gas-phase BrF5 and IF5 from electron diffraction plus microwave rotational constants (J. Chem. Soc. D, 1971) | apical and basal lengths and the apical-basal angle of BrF5 and IF5 | full (two pages), table read | **used**: BrF5 1.689/1.774 A, 84.8 deg; IF5 1.844/1.869 A, 81.9 deg; says the IF5 apical-basal difference is poorly determined (0.025 +/- 0.024) | `robiette1971` |
| `bodenseh1976.pdf` | ClF5 microwave spectrum, quadrupole coupling, dipole moment and structure (Z. Naturforsch. A 31) | ClF5 bond lengths and angle | full, structure section | **used with its limit stated**: only the angle (86.5 +/- 1.0 deg) is determined, "a complete structure determination is not possible", both lengths about 1.65 A. NIST's single 1.650 A is this, not an apical/basal pair | `bodenseh1976` |
| `adams1970.pdf` | IF7 gas-phase electron diffraction, pseudorotation (J. Chem. Phys. 53) | IF7 axial and equatorial lengths | identity + abstract | **used**: axial 1.786 (0.007), equatorial 1.858 (0.004) A, D5h average with 7.5 deg puckering and 4.5 deg axial bend not placed | `adams1970` |
| `whittle1971.pdf` | BrF5 microwave spectrum (Trans. Faraday Soc. 67) | a BrF5 structure | read (five pages) | rotational, distortion and quadrupole constants only, C4v confirmed from spin statistics; no structure. Its constants are the other half of Robiette's BrF5 result | `whittle1971` |
| NIST CCCBDB, experimental geometry pages for ClF3, BrF3, XeF2, XeF4, SF4, SF6, PF5, BrF5 | a compilation, each value citing its source | the seven rows not from a held paper | page of each molecule | used; checked against the compilation and not against the original papers. ClF3 (Muller 2001, re), BrF3 (Magnuson 1957), XeF2, XeF4, SF4 (Tolles and Gwinn 1962), SF6 (Kuchitsu), PF5 (Gurvich); BrF5 agrees with Robiette | `nist_cccbdb_geometries` |
| NIST CCCBDB, ClF5 | same | ClF5 geometry | page | **not usable as listed**: point group D3h, one length 1.650 A and 86.5 deg; D3h cannot be a square pyramid and the length is not an apical/basal pair (see Bodenseh) | none |
| NIST CCCBDB, IF5 and IF7 | same | IF5 and IF7 geometry | page | "No coordinate data available" | none |
| NIST CCCBDB, XeF6 and XeOF4 (by CAS number) | same | XeF6, XeOF4 | page | the CAS lookup returned another molecule's page (formaldehyde); not served | none |
| `structure-of-free-polyatomic-molecules-1998.pdf` | Kuchitsu's structure data, 1998 | numbers for ClF3, SF4, XeF2 and others | searched, pages located | **an index of citations with no numbers** (entries read `11/15(2,105)`, a pointer to the Landolt-Bornstein volume): not a source of any value here | none |
| Bartell and Gavin, XeF6 electron diffraction, parts I and II (J. Chem. Phys. 48, 1968; open copy at the University of Michigan repository) | XeF6 gas-phase structure | whether XeF6 is one geometry | abstracts via a search | not one geometry: mean Xe-F 1.890 (0.005) A, bond lengths spread over about 0.08 A, fluorines displaced up to 5 to 10 deg from octahedral sites. **XeF6 stays unsupported** | none |

**For the next session:** IF3 has no gas-phase structure that was found (it is unstable); the oxyfluorides (XeOF4, SOF4) and
the ions (ClF4-, XeF5-) have not been searched beyond the CCCBDB attempt above. A real ORCA B3LYP/def2-SVP optimisation of
each new shape from its VSEPR start (`tests/test_hypervalent_orca.py`, `benchmarks/hypervalent/`) keeps the shape; for ClF5
it puts the apical bond 0.045 A shorter than the basal ones and the angle at 85.6 deg, against 86.5 +/- 1.0 measured.

## More hypervalent geometries: the second literature pass (2026-11-13)

Follows the section above. The papers were fetched after a search; the section records what each gave, and, as before,
what the searches did NOT find so nobody repeats them. DOIs for the papers that ship numbers are in the registry.

| file or page | what it is | read for | depth | outcome | registry key |
|---|---|---|---|---|---|
| `clippard1970.pdf` | AsF3 and AsF5 by gas electron diffraction (Inorg. Chem. 9) | AsF5 axial and equatorial lengths | abstract + parameter table | **used**: rg axial 1.711 (0.005), equatorial 1.656 (0.004) A, trigonal bipyramid; agrees with NIST CCCBDB, which cites it | `clippard1970` |
| `bowater1968.pdf` | SeF4 microwave spectrum, dipole moment and structure (J. Mol. Spectrosc. 28) | SeF4 lengths and angles | abstract + results table | **used**: equatorial 1.6821, axial 1.7713 A, 100.55 and 169.20 degrees; same seesaw form as SF4 | `bowater1968` |
| `martins1964.pdf` | XeOF4 microwave spectrum (J. Chem. Phys. 41) | XeOF4 lengths and angle | full (a two-page Letter) | **not shipped**: Xe-O 1.70 (0.05), Xe-F 1.95 (0.05) A, O-Xe-F 91 (2) degrees, and the authors call it preliminary (the Xe atom is 0.1 A from the centre of mass). Held for when the builder handles two kinds of ligand and a Xe=O bond | `martins1964` |
| `christe1991.pdf` | XeF5- anion, first pentagonal planar AX5 species (J. Am. Chem. Soc. 113) | XeF5- geometry | abstract + crystal-structure table | **used**: five Xe-F 1.979 to 2.034 A, mean 2.012 (0.002); mean F-Xe-F 72.0 (0.4); planar D5h. A crystal structure | `christe1991` |
| `scheibe2020.pdf` | Tetrafluoridochlorates(III) A[ClF4] (Eur. J. Inorg. Chem. 2020) | ClF4- geometry | the structure passage | **used**: K[ClF4] Cl-F 1.7982 (0.0006) A, 89.79 and 90.21 degrees; Rb 1.7930, Cs 1.792. **The held copy is the Accepted Article**, not the version of record. Other [ClF4]- salts span 1.73 to 1.87 A, so the value depends on the counter-ion | `scheibe2020` |
| NIST CCCBDB, PCl5 | compilation | PCl5 axial and equatorial lengths | page | used with its limit: axial 2.124, equatorial 2.020 A (Gurvich 1989); the primary electron-diffraction paper is not held, and its identity was not searched | `nist_cccbdb_geometries` |
| NIST CCCBDB, SF5Cl | compilation | a mixed-ligand case | page | not used: C4v, S-Cl 2.030, S-F 1.576 A, F-S-F 88.4 (Landolt-Bornstein); needs per-ligand lengths | none |
| NIST CCCBDB, SeF6 and TeF6 | compilation | octahedral lengths | page | SeF6 lists the point group and no values; the TeF6 page defaulted to another molecule ("Molecule problem"). The classic source is Brockway and Pauling 1933 (not searched further) | none |
| web search: IF3 | unstable (decomposes above -28 C) | an experimental structure | results only | **none exists in what was found**; the only I-F lengths seen were on unsourced pages. IF3 stays unsupported | none |
| web search: BrF4- and IF4- | square planar anions | crystal structures | results only | **nothing found** beyond ClF4-; Christe 2001 covers the cations (ClF4+, BrF4+, IF4+) with fluorine bridging | none |
| web search: SOF4 | thionyl tetrafluoride | a structure | results only | a 1982 J. Phys. Chem. reanalysis exists ("resolution of the multiple model problem"); its DOI could not be confirmed (Crossref rate-limited) and the numbers seen were from encyclopedia pages. Has an S=O bond, which the builder does not handle | none |
| web search: XeF6 | distorted octahedron | one geometry | results only | unchanged: not one geometry | none |

**What ORCA says about the new shapes** (B3LYP/def2-SVP; def2-SVPD and charge -1 for the anions), from the VSEPR start:
SeF4 100.0 and 170.2 degrees (measured 100.55 and 169.20); AsF5 and PCl5 stay trigonal bipyramids with axial bonds 0.02 and 0.09 A
longer than equatorial; ClF4- stays D4h (Cl-F 1.853, longer than the crystal's 1.798, as expected for an isolated anion);
XeF5- stays a planar regular pentagon (Xe-F 2.060 against 2.012 in the crystal).

## Third hypervalent pass: the ChatGPT-suggested batch (2026-11-13)

Twenty-four papers fetched from a literature audit. Each was identified by its text, checked for its identity against
Crossref, and read for the numbers it carries.

| Paper | What it is | Used for | Outcome | Registry key |
|---|---|---|---|---|
| Adams and Bartell 1971 | PCl5 gas electron diffraction | PCl5 | **shipped**: rg axial 2.124 (0.009), equatorial 2.020 (0.007) A; replaces the compilation as the source | `adams1971` |
| Bartell and Jin 1984 | SeF6 gas electron diffraction | SeF6 | **shipped**: rg 1.685 (0.002) A, octahedron | `bartell1984` |
| Kovacs, Martinsen and Konings 1997 | TeCl4 gas electron diffraction | TeCl4 | **shipped**: ra 243.0 and 229.8 pm, 175.9 and 103.0 degrees (the thermal-term column gives 243.5, 229.4, 176.4, 103.7); tellurium joined the rule table | `kovacs1997` |
| Peterson et al. 1973 | XeO2F2 neutron diffraction, crystal | -- | **shipped** (mixed-ligand/oxo step): two ligand kinds, Xe=O, weak Xe...O bridges | `peterson1973` |
| Jacob, Thompson and Bartell 1971 | XeOF4 electron diffraction with microwave | -- | **shipped** (mixed-ligand/oxo step): Xe=O 1.705, Xe-F 1.904 A, 91.7 degrees | `jacob1971` |
| Hedberg and Hedberg 1982 | SOF4 reanalysis | -- | **shipped** (mixed-ligand/oxo step): S=O 1.409, S-F 1.539 and 1.596 A | `hedberg1982` |
| Kewley, Murty and Sugden 1960 | SF5Cl microwave | -- | **shipped** (mixed-ligand/oxo step): S-Cl 2.0301, S-F 1.576 A | `kewley1960` |
| Oberhammer and Christe 1982 | ClF3O electron diffraction | -- | **shipped** (mixed-ligand/oxo step): Cl=O 1.405, Cl-F 1.603 and 1.713 A | `oberhammer1982` |
| Gundersen, Hedberg and Huston 1970 | XeO4 electron diffraction | -- | read, not shipped: tetrahedral, Xe-O 1.736 A, all double bonds | `gundersen1970` |
| Brockway and Pauling 1933 | SF6, SeF6, TeF6 electron diffraction | -- | read, not shipped: 1933 precision, no uncertainties (TeF6 1.84 A) | `brockway1933` |
| Christe and Naumann 1973 | IF4- vibrational spectra | -- | read: square planar D4h on spectral evidence, no lengths, so IF4- stays unsupported | `christe1973` |
| Hoyer and Seppelt 2000, Claassen and Huston 1971, Christe 2001 with Ellern 2002, Christe 1988, Weller 1991, Templeton 1963, Brock 2007, Pusztai 2006, Frigerio 1999, Griffiths 1964, Schrockeneder 2012 (with SI) | IF3 crystal, XeO3F2 matrix, ClF4+ and BrF3O crystals, PPh3F2 crystal, XeO3 crystal, XeOF2, others | -- | held; **not read for values in this pass**, none needed for what shipped (all are crystal, matrix or solution evidence, or outside the single-bond terminal-ligand rule) | none |

**What ORCA says about the five oxyfluoride starts** (B3LYP/def2-SVP optimisation, from the VSEPR start): all keep their shape. ClF3O: axial Cl-F 1.761,
equatorial 1.686, Cl=O 1.446 A, angles 85.9, 96.4 and 110.3 degrees (measured 87.9, 94.7, 108.9). XeOF4: C4v, Xe=O 1.722, Xe-F 1.93 A, O-Xe-F 92.5 (measured 91.7).
XeO2F2: F-Xe-F 167.7 and O-Xe-O 108.1 degrees (the isolated molecule; the crystal's are 174.7 and 105.7). SOF4: S-F 1.596 and 1.627, F-S-F 111.2 (measured 112.8).
SF5Cl: Cl-S-F 90.5 degrees against the measured 88.4, which the method does not reproduce.

What these papers settle: PCl5's numbers are now backed by the primary paper, not a compilation. The mixed-ligand and oxo cases
(ClF3O, XeOF4, XeO2F2, SOF4, SF5Cl) were then built (per-slot ligand kinds, oxo ligands, three new layouts) and are shipped.
IF4- and BrF4- still have no lengths.

## Fourth hypervalent pass: the rest of the held batch (2026-11-14)

The papers of the third pass that had not been read for values. Read from the text, or, for Hoyer and Seppelt, from the rendered pages because the text layer is garbled.

| Paper | What it is | Outcome | Registry key |
|---|---|---|---|
| Hoyer and Seppelt 2000 | IF3 single-crystal X-ray, -135 C | **shipped as a crystal**: I-F 198.3 (0.3) twice, 187.2 (0.4) pm, F-I-F 160.3 and 80.2 degrees; the I...F bridges of 276.9 pm that make the solid polymeric are omitted | `hoyer2000` |
| Christe, Zhang, Sheehy and Bau 2001 | ClF4+SbF6- single-crystal X-ray | **shipped as a crystal**, the first charged cation: Cl-F 1.617 axial, 1.530 equatorial (two values, 1.527 and 1.532), F-Cl-F 173.92, 103.08 and 88.1 degrees; two Cl...F contacts to the anions are omitted | `christe2001` |
| Ellern et al. 2002 | ClF3O, BrF3O and [NO][BrF4O] crystals | read, not shipped: BrF3O lacks the angle that places its axial pair, and [BrF4O]- gives 193.6 pm in the text and 191.2 pm in the table; its [NO2][BrF4] co-crystal holds the square planar BrF4- but the paper gives no lengths and cites older work | `ellern2002` |
| Brock et al. 2007 | XeOF2 and its CH3CN adduct | read, not shipped: free XeOF2 has Raman spectra and calculations only; the crystal is the adduct | `brock2007` |
| Templeton et al. 1963 | XeO3 crystal | **shipped** (the trigonal pyramid template, added the same day): mean Xe-O 1.76 A and O-Xe-O 103 degrees, the 0.03 A esd stated | `templeton1963` |
| Claassen and Huston 1971 | matrix-isolated XeO3F2, Raman and infrared | read: D3h indicated by the vibrational spectra, no lengths | none |
| Christe and Wilson 1988 | XeO2F2 syntheses, vibrational spectra | read: no structural values | none |
| Weller et al. 1991 | PPh3F2 crystal (and [PPh3NH2]Cl) | not built: a phosphorane with carbon ligands (several kinds of ligand and phenyl groups), outside the one-centre terminal-ligand rule | none |
| Pusztai and McGreevy 2006 | liquid SbCl5 and WCl6 by neutron diffraction | not used: a liquid, reverse Monte Carlo model; antimony is not in the rule table | none |
| Frigerio et al. 1999 | a synthesis of IBX | not a structure paper (organic iodine(V) chemistry) | none |
| Griffiths, Carter and Holmes 1964 | the held PDF's first page belongs to another article; the PCl4F, PCl3F2 and PF5 vibrational study is inside | identity noted, no values used (the shape of PF5 is not in question) | none |

**What ORCA says about the two new starts** (B3LYP/def2-SVPD, charge +1 for the cation): IF3 stays a planar T (I-F 1.928 and 1.993 A, F-I-F 170.3 and 85.1 degrees against the crystal's 160.3 and 80.2, the isolated molecule having no bridges to bend it); ClF4+ stays a seesaw (Cl-F 1.597 and 1.652 A, 174.3 and 105.1 degrees against the crystal's 173.9 and 103.1).

**Still missing, and the wanted list says what to fetch.** IF4- and BrF4- are known square planar anions and have no lengths in any held paper: Christe and Naumann 1973 (held) gives IF4- from spectra only, and the BrF4- crystal papers (Siegel 1956, Sly and Marsh 1957, Edwards and Jones 1969, and Zhang and Seppelt 1997 for IF4-) are not held. A calculated length is not shipped as a measured one.

## Fifth hypervalent pass: the square planar anions (2026-11-14)

Seven papers fetched after the fourth pass, read for values (Zhang and Seppelt's Table 1 from the rendered page, its text layer being scrambled).

| Paper | What it is | Outcome | Registry key |
|---|---|---|---|
| Zhang and Seppelt 1997 | single-crystal X-rays of IF2-, ClF4-, IF4-, TeF7- and AsF4- (hexamethylpiperidinium salts, weak cation contacts) | **shipped, three rows as crystals**: IF4- I-F 200.0 to 201.8 pm (mean 200.7), square planar; IF2- I-F 207.5 and 208.2 pm; AsF4- seesaw, As-F 187.0 axial and 172.55 equatorial (means of two each), 165.7 and 97.5 degrees. ClF4- (the K salt is already a row) and TeF7- (a distorted pentagonal bipyramid, outside the rule table) not used. No DOI is printed on it and none was found | `zhang1997` |
| Edwards and Jones 1969 | neutron powder diffraction of KBrF4 and KAuF4 | **shipped as a crystal**: BrF4- Br-F 1.89 (0.02) A, square planar | `edwards1969` |
| Siegel 1956 | KBrF4 X-ray powder, a tetrahedral model, Br-F 1.81 A | read, superseded by the neutron study | `siegel1956` |
| Sly and Marsh 1957 | the same data fitted with a square planar anion | read: both models fit, the data cannot choose | `sly1957` |
| Christe and Schack 1970 | BrF4- vibrational spectra | read: D4h from spectra, no lengths | `christe1970` |
| Christe et al. 1998 | IF52- by spectra, calculation and comparison with XeF5- | read, not built: no measured length (2.11 A is calculated) | `christe1998` |
| Hwang et al. 1997 | Br2O, BrO2F and O2BrOTeF5 crystals | **shipped with a stated limit**: BrO2F has O and F disordered, so ONE mean Br-(O,F) distance (167.4 pm) goes to all three ligands with 103.8 degrees; the row says so | `hwang1997` |

**What ORCA says about the four starts** (B3LYP/def2-SVPD, charge -1): IF4- stays square planar D4h (I-F 2.071 A against the crystal's 2.007, longer as an isolated anion's is); BrF4- stays D4h (1.937 against 1.89); AsF4- stays a seesaw (As-F 1.921 axial and 1.793 equatorial, F-As-F 170.8 and 97.7 degrees against 165.7 and 97.5); IF2- stays linear (2.135 against 2.079).

**What ORCA says about the two pyramids** (B3LYP/def2-SVP): XeO3 stays a C3v pyramid (Xe-O 1.771 A against the crystal mean 1.76, O-Xe-O 106.7 to 107.0 degrees against 103); BrO2F resolves what the crystal could not: Br=O 1.609 A and Br-F 1.840 A (the crystal's one mean was 1.674), O-Br-O 113.0 and O-Br-F 101.9 and 102.1 degrees (the crystal's mean was 103.8). The isolated molecule is thus a Cs pyramid with the double bonds shorter and the fluorine longer, as for ClO2F.

**Both gaps named after the fourth pass are closed**: IF4- and BrF4- now have measured lengths. The BrF4- value rests on a powder neutron study (esd 0.02 A, the angles within 2 degrees), the weakest of the four, and the paper by Zhang and Seppelt quotes 189 pm for a Rb salt single crystal from older work, in agreement.

## Sixth hypervalent pass: SbCl5, PCl2F3 and what could not be built (2026-11-14)

Fourteen papers fetched from a second literature search, read for values (Ivashkevich's Table 3 from the rendered page). Every DOI was checked in Crossref.

| Paper | What it is | Outcome | Registry key |
|---|---|---|---|
| Ivashkevich et al. 1982 | SbCl5 gas electron diffraction | **shipped**: re(Sb-Cl) 2.338 (7) axial, 2.277 (5) equatorial A, D3h, nozzle about 25 C; antimony joins the rule table | `ivashkevich1982` |
| French et al. 1985 | PCl2F3 gas electron diffraction | **shipped**: rg P-F axial 1.593 (4), P-F equatorial 1.546 (9), P-Cl 2.004 (2) A, chlorines equatorial; angles placed ideal | `french1985` |
| Ohlberg 1959 | SbCl5 crystal at -30 C | comparison only: 2.34 and 2.29 A | `ohlberg1959` |
| Gavin and Bartell 1968, Bartell and Gavin 1968 | XeF6 gas electron diffraction | **shipped as a MODEL (added after the first draft of this section)**: Model C (C3v, Analysis I, rg): three long Xe-F 1.912 and three short 1.862 A, the long triple 100.6 and the short triple 91.0 degrees apart. The molecule itself has no single measured geometry (mean Xe-F 1.890 (5) A, bond lengths spread about 0.08 A, bending displacements 5 to 10 degrees, three models fit about equally, the authors call the parameters rough guides), so the row says MODEL and the built geometry is a starting point. The paper's own F...F distances for the model are reproduced and tested | `gavin1968`, `bartell1968` |
| Burbank and Jones 1974, Hoyer et al. 2006 | solid XeF6 | not used: XeF5+ and F- oligomers, not molecules | `burbank1974`, `hoyer2006` |
| Mahjoub and Seppelt 1991, Selig et al. 1974 | TeF7- preparations | no usable TeF7- geometry (twinning, spectra only); **Zhang and Seppelt's table has eight distance lines for seven fluorines (one label printed twice), so the axial and equatorial means cannot be assigned**, and tellurium would need a rule for eight bonds; not built | `mahjoub1991`, `selig1974` |
| Doxsee et al. 1992 | PPh3F2 second crystal, 294 K | P-F 1.663 (2) A, F-P-F 178.3 (2) degrees, agreeing with Weller 1991; **not built**: phenyl groups are not terminal ligands | `doxsee1992` |
| Bartell and Hansen 1965 | CH3PF4 and (CH3)2PF3 gas electron diffraction | **not built**: a methyl ligand has hydrogens the builder does not place | `bartell1965` |
| Beckers et al. 1990 | PH3F2 rotation-vibration spectra | not built: hydrogens are implicit in a drawing | `beckers1990` |
| Heimburger and Leroy 1975, Downs and Schmutzler 1967 | SbCl5 dimer Raman, methylfluorophosphorane vibrational spectra | spectroscopy, no distances | `heimburger1975`, `downs1967` |

**What ORCA says about the two starts** (B3LYP/def2-SVP): SbCl5 stays a D3h trigonal bipyramid (Sb-Cl 2.392 axial and 2.364 equatorial A against the gas value 2.338 and 2.277); PCl2F3 keeps the chlorines equatorial (P-Cl 2.042, P-F axial 1.615 and equatorial 1.588 A, Cl-P-Cl 123.1 degrees against the measured 122.0, F-P-F axial 179.0).

**The XeF6 model and ORCA** (B3LYP/def2-SVP): the C3v model start relaxes to a regular octahedron (Xe-F 1.941 A, all angles 90 and 180 degrees), not to a C3v structure. That agrees with the literature the search turned up (high-level calculations put the minimum in C3v with the regular octahedron only insignificantly higher, a very shallow surface that DFT with a small basis does not resolve; one MP2 C3v study quotes bond lengths 1.856 and 1.972 A, angles 80.8 and 112.8 degrees, calculated and not used here). It means the model is a start geometry and the optimised shape depends on the level of theory. **An earlier statement in this pass, that a regular octahedron is a saddle a quantum optimisation would not leave, was wrong at this level of theory and has been removed.**

**BrO2F from a 2019 paper and its Supporting Information** (Seppelt, Angew. Chem. Int. Ed. 58, 18928; now held as a PDF with the SI): the SI's Table S4 gives the individual values of (BrO2F)3.4 acetone at 100 K. Br1 and Br3, which the paper calls undisturbed by disorder: Br=O 1.606, 1.620 and 1.587, 1.594, Br-F 1.781 and 1.822, O-Br-O 107.4 and O-Br-F 99.8 and 100.3 degrees (esd 0.002 A, 0.1 degree); Br2 (disordered) is not used. The BrO2F row now has the means (Br=O 1.6018, Br-F 1.8015 A, O-Br-O 107.4, O-Br-F 100.05) on a Cs pyramid, and their mean distance, 1.668 A, reproduces the 167.4 (0.6) pm that the disordered pure crystal could only give as one average (Hwang 1997), an independent check. The printed table repeats Br3-F1 for a bond that is probably Br3-F3. Real ORCA (B3LYP/def2-SVP) from that start gives Br=O 1.609, Br-F 1.840 A, O-Br-O 113.0 and O-Br-F 102.0 degrees: the acetone contacts of the adduct compress the O-Br-O angle, which the isolated molecule relaxes.

**Hedberg, Peterson, Ryan and Weinstock 1966 (held, read)**: a one-page letter comparing XeF6 with TeF6 by electron diffraction at about 22 C: the patterns differ conclusively, so XeF6 is not a regular octahedron. No distances; it supports Bartell and Gavin independently.

The DOI of Zhang and Seppelt 1997 turned out to exist (10.1002/zaac.19976230178, found by the second search and confirmed in Crossref); its registry entry now carries it.

## Seventh hypervalent pass: models and estimates, each labelled (2026-11-14)

Three more species were built although no plain measurement of the molecule exists, on the owner's instruction that an honest approximate geometry is better than a refusal. **Every `Reference` now has an `evidence` tier** (`measured`, `model`, `calculated`, `estimated`), the tier is said in the row's method and in the conformer's note (`evidence_phrase`), and a test fixes which rows are not `measured`. A length is still never made up from covalent radii: each is a published number of one of those kinds.

| Species | Tier | What the numbers are |
|---|---|---|
| TeF7- | measured, with an ambiguity said | Zhang and Seppelt 1997: axial Te-F 183.0 and 182.4 pm, equatorial mean 188.05 pm of six printed values (the table prints six lines for five equatorial fluorines, so any five average 187.9 to 188.2); the crystal's equatorial pentagon is puckered and is placed regular. Tellurium's rule now allows eight bonds | 
| IF5(2-) | calculated | Christe et al. 1998: HF/ECP/DZP 2.094 A, LDFT 2.163 A, and the paper's predicted 2.11 A (the correction found for IF4-); pentagonal planar like the isoelectronic XeF5- (its shape is by spectra) |
| PCl3F2 | estimated | shape D3h, fluorines axial (Griffiths, Carter and Holmes 1964, from spectra); lengths transferred from the measured PCl2F3 (rg P-F axial 1.593, P-Cl 2.004 A), uncertain by a few hundredths of an Angstrom |

**What ORCA says about the three starts** (B3LYP/def2-SVP, def2-SVPD for the anions): TeF7- stays a pentagonal bipyramid (Te-F 1.917 axial and 1.975 equatorial A against 1.827 and 1.8805; the pentagon puckers by about 2 degrees, as the crystal's does); IF5(2-) stays a regular planar pentagon (I-F 2.174 A against the published prediction 2.11); PCl3F2 stays D3h with the fluorines axial (P-F 1.642, P-Cl 2.050 A against the transferred 1.593 and 2.004: 0.05 A longer, which is the size of the uncertainty the ESTIMATED label states).

Two existing rows were re-labelled: **XeF6 is `model`** and **ClF5 is `estimated`** (its source assumed both lengths equal). A drawn ClF5, XeF6, IF5(2-) or PCl3F2 therefore now says so where the geometry's origin is shown.

## Eighth hypervalent pass: the hybrid builder, organic groups on a hypervalent centre (2026-11-14)

`chem/vsepr_graft.py` places a centre with organic or hydrogen ligands (triphenyldifluorophosphorane, a methyl or a hydrogen on phosphorus), which RDKit's distance geometry gets wrong and a bare-core builder could not take. The core comes from the same measured table, keyed by the ligands' elements (a methyl is "C", a hydrogen "H"); each substituent is cut out as its own small molecule with a hydrogen cap in the centre's place, embedded and optimised by the ordinary route, and put back on its ligand turned to the angle with the fewest clashes. Nothing is relaxed afterwards. Several conformers (different seeds and angles) are returned, none with an energy. A row has a `scope` ("aromatic" or "methyl"): the measurement covers carbon ligands of that kind, and another kind gets the same lengths as an ESTIMATE, said as such.

| Core row | Source | Evidence |
|---|---|---|
| (C6H5)3PF2: P-F axial 1.664, P-C 1.8225 A | Weller 1991 and Doxsee 1992, two crystals that agree (P-F 1.665 and 1.663, P-C 1.8205 and 1.8245) | measured for phenyls, estimated for other carbon ligands |
| (CH3)2PF3: P-F axial 1.643, equatorial 1.553, P-C 1.798 A | Bartell and Hansen 1965, gas electron diffraction (rg) | measured for methyls |
| CH3PF4: P-F axial 1.612, equatorial 1.543, P-C 1.780 A | Bartell and Hansen 1965 | measured for methyls |
| PH3F2: P-F axial 1.6468, P-H equatorial 1.394 A | Beckers et al. 1990, rotation-vibration spectra (r0) | measured |

Aryl-SF5 and the iodine(III) reagents (PIDA, PhICl2) have no core row: their data are not held (an SF5-arene study quotes S-F 1.572 to 1.618 A and no S-C length; PIDA's I-C 2.08 and I-O 2.156 A are seen only on a mirror of a Wikipedia page; PhICl2's crystal is in a CIF and a supporting information file not held), so they keep the ordinary path, unchanged. The wanted list names the papers.

## Ninth hypervalent pass: the reagent cores (2026-11-14)

Ten papers fetched for the cores the hybrid builder lacked, all DOIs checked in Crossref (`alberto1996.pdf` turned out to be an unrelated silver crown-thioether paper, not Carey et al. 1996, so that lead stays open).

| Paper | What it is | Outcome | Registry key |
|---|---|---|---|
| Alcock et al. 1979 | PhI(OAc)2 crystal at -60 C | **shipped** as a core row: I-O 2.156 (mean), I-C 2.090 A, O-I-O 164.0, O-I-C 81.4 and 82.6 degrees; T-shaped, acetate oxygens axial | `alcock1979` |
| Lee et al. 1977 | the first PhI(OAc)2 structure | cross-check: I-C 2.093, I-O 2.186 and 2.143 A, O-I-O 163.2, C-I-O 81.6 | `lee1977` |
| Poynder et al. 2021 (CIF) | PhICl2 at 100 K | **shipped** as a core row: I-Cl 2.5059 and 2.4832 (mean 2.4946), I-C 2.0977 A, Cl-I-Cl 176.701, C-I-Cl 88.900 and 88.035 | `poynder2021` |
| Du et al. 2016, Gonzalez Espiet et al. 2020 | nine aryl-SF5 crystals and the benzonitrile | **shipped** as a core row at the MIDPOINTS of the published ranges: S-F axial 1.5875, S-F equatorial 1.595, S-C 1.804 A, C-S-F equatorial 92.4 degrees (an umbrella octahedron); the individual values are in the Supporting Information, not held | `du2016`, `espiet2020` |
| Christe et al. 1993 | TeF7- spectra and calculations | read: pentagonal bipyramid at equilibrium, no structure | `christe1993` |
| Burbank and Jones 1970, 1971; Muetterties 1957 | solid XeF6 phases; fluorotellurate preparation | held, not molecular geometries | `burbank1970`, `burbank1971`, `muetterties1957` |

**Carey et al. 1996 (CSD BENICL01, 173 K, R 0.054; the journal synopsis has no DOI)**: the held CIF has a cell and coordinates only, so its distances were computed here: I-Cl 2.474 and 2.497, I-C 2.119 A, Cl-I-Cl 176.65, C-I-Cl 87.9 and 89.2 degrees (esd about 0.01 A). They agree with the 100 K determination within the esds; Poynder's is the better and stays the row's source, this the cross-check. The attribution of BENICL01 to Carey et al. rests on a search lead plus the compound and temperature, and is said so in the registry entry.

**Real ORCA (B3LYP/def2-SVP) optimisations of the grown molecules, each started from the builder's own geometry**: PhICl2 keeps the T-shape (I-C 2.202, I-Cl 2.540 and 2.540 A, C-I-Cl 92.1, Cl-I-Cl 175.7 degrees; the isolated molecule's C-I-Cl is about 4 degrees wider than the crystal's 88). PhI(OAc)2 keeps it too (I-C 2.152, I-O 2.166 and 2.202 A, O-I-O 171.0, C-I-O 83.3 and 88.5). Ph3PF2, (CH3)2PF3 and aryl-SF5 were run earlier in this pass and kept their trigonal bipyramid or octahedron. PH3F2 must be DRAWN with explicit hydrogen atoms: a molfile cannot hold three hydrogens on a two-bonded phosphorus, so the implicit-hydrogen drawing is PHF2, a different molecule (it was run as that once by mistake and the result discarded). These are one level of theory on isolated molecules, a check that the starting geometry is not nonsense, not a measurement.

Each row is a measurement only for the ligands that were measured (`Reference.scope: aromatic carbon, acyloxy oxygen); an alkyl-SF5 or a methyl-iodine diacetate takes the same lengths as an ESTIMATE, said as such.

## Tenth hypervalent pass: the CIFs and the missing sources (2026-11-14)

Papers and deposited CIFs fetched for the four items left open after the ninth pass; every DOI checked in Crossref.

| Paper | What it is | Outcome | Registry key |
|---|---|---|---|
| Macho et al. 1986 | gas electron diffraction of PCl(n)F(5-n), Table VIII | **PCl3F2 measured**: P-F axial 1.596 (2), P-Cl equatorial 2.005 (3) A, D3h (the row was an estimate transferred from PCl2F3, whose lengths the table confirms to 0.003) | `macho1986` |
| Zhang and Seppelt 1997, CIF ROLSOA | pip+ TeF7- at 130 K | **labelled**: axial 1.8249 and 1.8303, equatorial 1.8705 to 1.8975 A (means 1.8276 and 1.8820), F-Te-F axial 175.7; the CIF holds five equatorial fluorines, so the printed table's sixth line is an error of the table | `zhang1997` |
| Du et al. 2016, nine CIFs (and the SI document) | aryl-SF5 | the row's lengths are now the MEANS of twelve SF5 groups, not midpoints of ranges: S-F axial 1.5868, S-F equatorial 1.5859, S-C 1.8036 A, C-S-F equatorial 92.35 degrees; the old equatorial midpoint (1.595) was 0.009 A too long | `du2016` |
| Ye 2005, Sarie 2017, Haefliger 2019 (CIFs) | free aryl-IF2 molecules | **ArIF2 core row**, nine molecules in four crystals: I-F 2.0071, I-C 2.092 A, F-I-F 172.6, C-I-F 86.4 degrees; no unsubstituted PhIF2 crystal exists, the p-tolyl and two others stand for it, scoped to aromatic carbon | `ye2005`, `sarie2017`, `haefliger2019` |
| Haefliger 2019 (CIF) | 4-fluorophenyl-IF4 | **ArIF4 core row**, ONE molecule: I-C 2.0778 apical, I-F basal mean 1.9393 (1.9152 to 1.9600), C-I-F 85.13 degrees | `haefliger2019` |
| Frohn et al. 2009 (CIFs) | N-base adducts of ArIF2 | not used: coordinated, F-I-F 158.6 to 161.8 | `frohn2009` |
| Mahjoub and Seppelt 1991 | IOF6- and TeF7- preparation | read earlier: no usable refined TeF7- geometry (the 1997 CIF is the source) | `mahjoub1991` |

The CIF geometry was computed here with a small reader (cell, symmetry operators, labelled atoms; every symmetry image within the cutoff), checked by reproducing printed values: the TeF7- axial pair and angle against Zhang and Seppelt's table, and PhICl2's I-Cl against its paper. Real ORCA (B3LYP/def2-SVP) from the builder's own start keeps both shapes: PhIF2 stays a T (I-C 2.155, I-F 2.024 and 2.024 A, F-I-F 174.8, C-I-F 87.4 degrees; the isolated molecule's bonds are about 0.02 to 0.06 A longer than the crystals'), and 4-fluorophenyl-IF4 stays a square pyramid with the carbon apical (I-C 2.120, I-F 1.975 to 1.979 A, C-I-F 85.8 to 86.3, a symmetric basal square where the crystal's four lengths spread over 0.045 A). A check that the start is sound, not a measurement.

A search afterwards (COD queried by formula, the Haefliger SI's survey of known crystals, Crossref) found no crystal of PhIF2, and COD holds only the aryl-IF2 and IF4 entries already used. Leads that need the CCDC: Hoyer and Seppelt 2004 (PhIF4, CCDC 216480), Frohn et al. 1995 (CSD 59004) and Bailly et al. 2000 (C6F5IF2, CCDC 139385). ClF5's lengths remain unmeasured: Bodenseh 1976 gives only the angle, and 1.57 and 1.67 A appear only in a secondary comparison table crediting Gillespie and Robinson 1992, unverified.

**Eleventh pass (the search's leads, all obtained)**: Hoyer and Seppelt 2004 (CIF 216480: PhIF4 at 293 K, I-C 2.0817, I-F mean 1.9346, C-I-F 85.36; the paper's Table 1 is an earlier refinement, 2.077 and 1.940, so the CIF is used), Frohn et al. 1995 (C6F5IF4, two molecules at 150 K, from the printed Fig. 3: I-C 2.081 and 2.088, I-F means 1.920 and 1.914, C-I-F 84.3; the folder held for it contains a cerium compound's CIF, a wrong deposit, so the printed values are used), Bailly et al. 2000 (CIF 139385: C6F5IF2, two molecules at 150 K) and Floerke 2013 (UDOSEN, CCDC 938893: o-fluorophenyl-IF2). The ArIF4 core row is now the mean of four molecules in three crystals (I-C 2.0821, I-F 1.9270, C-I-F 84.77) and the ArIF2 row the mean of twelve molecules in six (I-F 2.0052, I-C 2.0846, C-I-F 86.1); the electron-poor aryls sit at the short end of I-C (2.05 to 2.07 against 2.08 to 2.10). The earlier ORCA runs (PhIF2, 4-fluorophenyl-IF4) used the previous means; the shapes held and nothing else about them changes with these.

Still open: any crystal of PhIF2 itself, a measured ClF5 pair of lengths, and cyclic periodinanes (a hypervalent centre in a ring is unsupported).

## Open-shell pass (2026-11-15)

Papers fetched for the open-shell work (`docs/OPEN_SHELL_AND_HYPERVALENT_COVERAGE_DESIGN.md`, section 8). A chatbot's summary of them was checked against the files; where they differed, the file won.

| Paper | Read for | Outcome | Registry key |
|---|---|---|---|
| Malatesta and Ingold 1973 | pKa of protonated nitroxides | **-5.5 +/- 1** for dialkyl nitroxides, estimated from EPR in sulfuric acid (H0 -7.5 to -3.7 window, no signal between because of proton exchange) | `malatesta1973` |
| Sen and Golubev (2008 online, 2009 volume) | pKa of protonated TEMPO | **-5.8 +/- 0.3** (sign lost in the text layer, confirmed by Konopko's table); the -6.2 for 4-hydroxy-TEMPO is credited to it but is not in the main text; SI not opened | `sen2008` |
| Konopko and Litwinienko 2022 | the open-access check of both | Table 2 prints -5.5, -5.8 and -6.2, footnote 'both values determined in H2SO4'; also the hydroxylamine pKa values, which are different species | `konopko2022` |
| Voinov et al. 2024 | where a nitroxide protonates | oxygen of the N-O radical moiety, in concentrated acid; SI not read | `voinov2024` |
| Warren, Tronic and Mayer 2010 | TEMPOH thermochemistry | NOT opened for a number (111 pages); recorded as a citation only | `warren2010` |
| Huber and Herzberg 1979 | r_e of NO, O2, OH, S2, Se2, SO | all six found and read in place (PDF pages 489, 511, 521, 577, 595, 635), X 3Sigma- for O2, S2, SO | `huber1979` |
| Jensen and Bunker 1988 | triplet CH2 | r(CH) 1.07530 (11) A, rho_e 46.0692 (21) degrees (HCH 133.931), T0 3147, Te 3223 cm-1 | `jensen1988` |
| Petek et al. 1989 | singlet CH2 | r_e 1.107 A, theta_e 102.4 degrees; no uncertainty in the abstract | `petek1989` |
| Leopold, Murray and Lineberger 1984 | CH2 singlet-triplet splitting | revised from at least 19.5 to about 9 kcal/mol; the 9.05 +/- 0.06 in it is another group's measurement | `leopold1984` |
| Ramachandran et al. 2008 | benzyl Hueckel table | Table 4.10, PDF p. 97: 7 alpha + 8.721 beta | `ramachandran2008` |
| Jensen 1990, Yu et al. 2023 | spin contamination | first page and abstract only; no threshold taken from either | `jensen1990`, `yu2023` |
| Herzberg 1966 (via saved CCCBDB pages), Yamada et al. 1981 | CH3 and NH2 geometries | CH3 D3h 1.079 A / 120 degrees, NH2 C2v 1.024 A / 103.4 degrees as listed by CCCBDB (Herzberg's pages not opened); Yamada's B and C found, planarity supported | `herzberg1966`, `yamada1981` |
| Streitwieser 1961, Jacox supplements A and B | Hueckel; transient-molecule levels | held, NOT opened for a number | `streitwieser1961`, `jacox1998`, `jacox2003` |

Not downloaded: D. Young's spin-contamination page (ccl.net), the source of the 10% rule of thumb. Still open: any measurement for 4-oxo-TEMPO or di-tert-butyl nitroxide.

## Solubility of radicals (2026-11-27)

| Paper | Read for | Outcome | Registry key |
|---|---|---|---|
| Zhou et al. 2020 (RSC Adv. 10, 21839) | aqueous solubility of stable nitroxides | Table 1, journal page 21841: pure-water solubility of five 4-substituted TEMPO radicals, 2.11, 1.22, 5.79, 0.026 and 0.021 M; UV-vis, 48 h, 'room temperature'; plain TEMPO not in it; the SI's Fig. S5 is the UV-vis calibration behind it, no separate table | `zhou2020` |

Searched and not found: a primary measured aqueous solubility of plain TEMPO (two supplier listings disagree by about 60 times: about 0.15 g/L and about 9 g/L, the second unvalidated), of DPPH or of a nitronyl nitroxide; the Yalkowsky handbook and the Lange organic table were searched by name and formula.

## Joback group coverage (2026-12-08)

The Joback calculator already refuses a ring tertiary amine and anything past divalent sulfur. Filling those rows from the non-ring twin is forbidden in `joback.py`. This pass looked for a **published** later table.

| file | what it is | read for | depth | outcome | registry key |
|---|---|---|---|---|---|
| `joback1987.pdf` | Joback and Reid, Chem. Eng. Commun. 57, 233 (1987) | whether Table III has `>N— (ring)` | tables (already shipped) | it does not; nitrogen has `>NH (ring)` and `—N= (ring)` only | `joback1987` |
| `stein1994.pdf` | Stein and Brown, J. Chem. Inf. Comput. Sci. 34, 581 (1994) [source:stein1994] | Table 1 ΔTb (85 groups) and eqs 1–2 | 300 dpi render of pp. 2–3 (OCR layer garbles the table) | 85 ΔTb values transcribed; eq. 2 is `Tb − 94.84 + 0.5577 Tb − 0.0007705 Tb²` (≤700 K) else `Tb + 282.7 − 0.5209 Tb`. No molecule worked example. Δθ/ΔPc printed including `>Nr-` matching non-ring Joback-like values — **not shipped**. Tb-only calculator. | `stein1994` |
| Nannoolal M.Sc. (DDBST PDF, 2004), Table A-5 | reprint of Stein–Brown groups | whether a secondary table even names ring `>N—` | scan of extracted text | it lists `>N- (r)` 32.77 K vs `>N-` 25.78 K, and `>SO` / `>SO2`; **not used as numbers** | none |
| Boddu and Redner, *Energetic Materials: Thermophysical Properties*, CRC 2010, pp. 84–91 and 205–206 | handbook chapter that cites Stein–Brown | equations and what they claim about ring `>N—` | those pages | Eq. 5.9 is Joback’s Tb sum; the correction lines are typeset so 5.10/11.18 may be the wrong temperature branch; p. 205 says Stein–Brown added ring `>N—` and that its Tc and Pc equal the non-ring row. Secondary; not a transcription source | none |

Not used: mapping Joback’s non-ring `>N—` (tb 11.74 K) onto piperidines; Candidate C (41 groups refit on the mp/bp development split) already failed its gate. Marrero–Gani first-order covers some of the same molecules and is a different method (already scored NOT EVALUABLE for leakage).

## How to use this

Before searching for a reference for a tautomer system, look here. A paper listed as "not an energy
source" or "fails the selection rule" fails it **for the reason given**, which may not be the reason the
next question cares about. Add a row when a paper is opened, even if it is dropped in the same minute.
