# Structure template candidates

Research inventory only. **Not loaded by the application.** Do not add this file or the sibling JSON to `_SHIPPED_FILES` in `src/openchem/chem/structure_templates.py`.

Companion: [`STRUCTURE_TEMPLATE_CANDIDATES.json`](STRUCTURE_TEMPLATE_CANDIDATES.json). Schema version 3. One chemical identity per entry, many `category_ids`.

PubChem identity is verified separately from ChEBI. Primary `chebi_id` is set only when the ChEBI default structure's InChIKey equals the candidate InChIKey. Name-search hits that are derivatives, salts, or substring matches are `related`, not exact identities.

## QA summary

| Measure | Count |
|---|---|
| Candidate records | 195 |
| PubChem candidate lookups | 195 |
| Distinct PubChem CIDs | 194 |
| RDKit parse/sanitize passed | 195 |
| Identity verified | 193 |
| Identity mismatch | 0 |
| Identity unresolved | 2 |
| Accepted candidates (identity + RDKit) | 193 |
| Eligible for editor testing | 186 |
| Stereochemistry verified | 41 |
| Stereochemistry not applicable | 121 |
| Stereochemistry not reviewed | 31 |
| Stereochemistry unresolved | 2 |
| Editor display tested | 0 |
| Coordination/metal special handling | 7 |
| PubChem CID replaced vs first dump | 30 |
| ChEBI structure-verified (full InChIKey) | 173 |
| ChEBI related records (all chebi_related array items) | 42 |
| Distinct ChEBI IDs among related records | 41 |
| Duplicate primary chebi_id values | [] |
| Formula mismatch after composition normalize | 0 |

`chebi_structure_verified` counts entries whose primary `chebi_id` is a full InChIKey match. `chebi_related_records` counts every object in every `chebi_related` array. `chebi_related_distinct_ids` counts unique IDs in those arrays (CHEBI:38853 is the unspecified decalin parent on both cis and trans). `duplicate_primary_chebi_ids` checks only primary `chebi_id`, not related records.

`editor_eligible` means identity-accepted and not coordination-special. It is **not** an editor smoke test (`editor_display_tested` is 0).

## Release gate (not this dump)

Do not convert a candidate into a shipped template solely because `identity.status` is verified or `editor_eligible` is true. A later shipping PR must require stereochemical review for any intended identity that specifies stereo (anomer, L/D, named stereoisomer, cis/trans). The 31 `stereochemistry_not_reviewed` entries stay listed, not silently promoted. cis/trans-decalin stay out of accepted candidates until a stereospecific structure is sourced.

### CID replacements vs first dump

| Id | Intended name | Previous CID | New CID | PubChem title |
|---|---|---|---|---|
| `pyrrole` | Pyrrole | 802 | 8027 | Pyrrole |
| `benzothiophene` | Benzo[b]thiophene | 9224 | 7221 | Benzo(B)Thiophene |
| `cyclopropane` | Cyclopropane | 6354 | 6351 | Cyclopropane |
| `cyclopentadiene` | Cyclopentadiene | 6491 | 7612 | Cyclopentadiene |
| `cyclooctane` | Cyclooctane | 11717 | 9266 | Cyclooctane |
| `cyclodecane` | Cyclodecane | 13611 | 9267 | Cyclodecane |
| `cis_decalin` | cis-Decalin | 9244 | 7044 | Decalin |
| `trans_decalin` | trans-Decalin | 9243 | 7044 | Decalin |
| `norbornene` | Norbornene | 82466 | 638051 | Norbornene |
| `bicyclo_2_2_2_octane` | Bicyclo[2.2.2]octane | 13609 | 9235 | Bicyclo(2.2.2)octane |
| `bicyclo_1_1_1_pentane` | Bicyclo[1.1.1]pentane | 139601 | 136153 | Bicyclo(1.1.1)pentane |
| `barrelene` | Barrelene | 136091 | 136326 | Barrelene |
| `camphor` | (1R,4R)-Camphor | 2537 | 159055 | D-Camphor |
| `perylene` | Perylene | 9115 | 9142 | Perylene |
| `coronene` | Coronene | 9112 | 9115 | Coronene |
| `15_crown_5` | 15-Crown-5 | 27224 | 36336 | 15-Crown-5 |
| `21_crown_7` | 21-Crown-7 | 27225 | 93160 | 1,4,7,10,13,16,19-Heptaoxacycloheneicosane |
| `dibenzo_18_crown_6` | Dibenzo-18-crown-6 | 24847 | 26541 | Dibenzo-18-crown-6 |
| `benzo_15_crown_5` | Benzo-15-crown-5 | 24846 | 84197 | 1,4,7,10,13-Benzopentaoxacyclopentadecin, 2,3,5,6,8,9,11,12-octahydro- |
| `1_10_diaza_18_crown_6` | 1,10-Diaza-18-crown-6 | 27351 | 72805 | Diaza-18-crown-6 |
| `l_selenocysteine` | L-Selenocysteine | 6326983 | 25076 | L-Selenocysteine |
| `fmoc_glycine` | Fmoc-Glycine | 94144 | 93124 | Fmoc-Gly-OH |
| `fmoc_l_alanine` | Fmoc-L-alanine | 100113 | 6364642 | N-((9H-Fluoren-9-ylmethoxy)carbonyl)-L-alanine |
| `boc_glycine` | Boc-Glycine | 84944 | 78288 | N-(tert-butoxycarbonyl)glycine |
| `boc_l_alanine` | Boc-L-alanine | 6950269 | 85082 | Tert-butoxycarbonylalanine |
| `guanine` | Guanine | 764 | 135398634 | Guanine |
| `hypoxanthine` | Hypoxanthine | 790 | 135398638 | Hypoxanthine |
| `isoflavone` | Isoflavone | 70377 | 72304 | Isoflavone |
| `naringenin` | Naringenin | 932 | 439246 | Naringenin |
| `cyanocobalamin` | Cyanocobalamin | 5311498 | 166596686 | Cyanocobalamin |

### Not identity-verified

| Id | Status | Rationale |
|---|---|---|
| `cis_decalin` | unresolved | PubChem name queries for cis- and trans-decalin both resolve to unspecified CID 7044 (Decalin), formula C10H18, with no stereochemistry in the SMILES. Not identity-verified as the named stereoisomer. |
| `trans_decalin` | unresolved | PubChem name queries for cis- and trans-decalin both resolve to unspecified CID 7044 (Decalin), formula C10H18, with no stereochemistry in the SMILES. Not identity-verified as the named stereoisomer. |

## Atropine stereochemical cross-check

PubChem CID 174174 (title `Npc209773`) leaves tropane C3 unspecified (`RKUNBYITZUJHSG-PJPHBNEVSA-N`). The candidate and the shipped atropine template use the ChEBI racemate drawing instead: tropane C3 endo wedges, tropic acid still unspecified, InChIKey `RKUNBYITZUJHSG-SPUOUPEWSA-N`, primary `chebi_id` CHEBI:16684 (`structure_comparison: exact`). Hyoscyamine and scopolamine are shipped beside it with the same tropane C3 default plus PubChem's (S)-tropic acid; they are not separate dump rows.

## V1 constraints

Shipped catalog is seven files (rings, amino acids, nucleobases, sugars, cycloalkanes, heterocycles, solvents). Dummy/query/S-group refused. `molblock_for()` flattens 3D. Amino acids remain **neutral**. This research dump is still not one of those files.

## Inclusion rules

- Intended OpenChem `name` is preserved.
- PubChem identity is from intended-name resolution plus formula/synonym checks.
- Primary `chebi_id` requires a full InChIKey match to the ChEBI default structure.
- Related ChEBI hits stay in `chebi_related` with a reason.
- Formula comparison uses element-count maps, not string order.

## Taxonomy

| Id | Title | Kind | Status | n | Description |
|---|---|---|---|---|---|
| `generic` | Generic | A | active | 12 | Common starter molecules useful on an empty canvas. |
| `rings` | Rings | A | active | 21 | Common ring systems as complete molecules. |
| `cyclopentyl_rings` | Cyclopentyl rings | A | active | 4 | Cyclopentane, cyclopentene, cyclopentadiene, and methylcyclopentane as complete molecules, not five-membered heterocycles. |
| `phenyl_rings` | Phenyl rings | A | active | 13 | Benzene and phenyl-containing complete molecules. Attachment-fragment use is deferred. |
| `amino_acids` | Amino acids | A | active | 22 | Free proteinogenic amino acids plus selenocysteine and ornithine (neutral carboxylic acid + amine). Protected derivatives are not in this category. |
| `aromatics` | Aromatics | A | active | 31 | Representative aromatic molecules and scaffolds. |
| `bicyclics` | Bicyclics | A | active | 9 | Recognizable bicyclic parent structures. |
| `bridged_polycyclics` | Bridged polycyclics | A | active | 8 | Bridged and cage-like polycycles. |
| `crown_ethers` | Crown ethers | A | active | 7 | Common crown ethers and selected derivatives. |
| `cycloalkanes` | Cycloalkanes | A | active | 12 | Saturated monocycles C3–C12 inclusive, plus methylcyclopentane and methylcyclohexane. Bicyclic decalins are not in this category. |
| `conformers` | Conformers | D | unresolved | 0 | Conformational templates need 3D coordinates; V1 molblock_for regenerates 2D. |
| `heterocycles` | Heterocycles | A | active | 51 | Representative heterocyclic complete molecules. |
| `polycyclics` | Polycyclics | A | active | 19 | Fused and cage polycycles. |
| `homology_groups` | Homology groups | C | deferred | 0 | Query/variable-group concept. Not ordinary SMILES. Not populated. |
| `alpha_d_sugars` | Alpha D sugars | A | active | 6 | Named alpha-D sugars with ring form and anomer recorded. |
| `beta_d_sugars` | Beta D sugars | A | active | 7 | Named beta-D sugars with ring form and anomer recorded. |
| `deoxynucleosides` | Deoxynucleosides | A | active | 4 | Named 2'-deoxyribonucleosides. |
| `flavonoids` | Flavonoids | A | active | 13 | Named flavonoid aglycones and subclass parents. |
| `nucleobases` | Nucleobases | A | active | 6 | Free nucleobases (A, G, C, T, U, hypoxanthine). Not methylxanthine alkaloids. |
| `nucleosides` | Nucleosides | A | active | 5 | Named ribonucleosides only (not deoxynucleosides or nucleotides). |
| `organometallics` | Organometallics | A | active | 5 | Selected compounds with metal-carbon bonds. Not editor-eligible until coordination display is tested. |
| `peptide_building_blocks` | Peptide building blocks | A | active | 26 | Free amino acids and complete N-protected amino acids (Fmoc/Boc). No sequence builder. |
| `protoalkaloids` | Protoalkaloids | A | active | 2 | Amino-acid-derived amines whose nitrogen is not in a heterocycle, where the assignment is not disputed. |
| `true_alkaloids` | True alkaloids | A | active | 7 | Amino-acid-derived alkaloids with nitrogen in a heterocycle. |
| `pseudoalkaloids` | Pseudoalkaloids | A | active | 3 | Nitrogenous metabolites whose nitrogen is not introduced as part of an amino-acid skeleton (Aniszewski 2015). Compound-level assignments may be unresolved. |
| `vitamins` | Vitamins | A | active | 15 | Named vitamers, not family names. |
| `my_templates` | My Templates | A | user_library | 0 | Existing user store. Not a shipped category. |
| `solvents_reagents` | Solvents and reagents | A | active | 14 | Common laboratory solvents and simple reagents. |
| `functional_group_examples` | Functional-group examples | A | active | 8 | Small complete molecules illustrating common functional groups. |
| `terpenoids_steroids` | Terpenoids and steroids | A | active | 7 | A few recognizable terpenes and steroids. |
| `cofactors_metabolites` | Cofactors and metabolites | A | active | 3 | A few named cofactors, including nucleotides such as ATP. |
| `coordination_complexes` | Coordination complexes | A | active | 2 | Metal complexes without requiring a metal-carbon bond. Research ion SMILES stay ineligible; connected cisplatin, transplatin, carboplatin, oxaliplatin, and cis-[PtCl2(en)] ship separately. |

| Category | Identity-verified n |
|---|---|
| `generic` | 12 |
| `rings` | 21 |
| `cyclopentyl_rings` | 4 |
| `phenyl_rings` | 13 |
| `amino_acids` | 22 |
| `aromatics` | 31 |
| `bicyclics` | 7 |
| `bridged_polycyclics` | 8 |
| `crown_ethers` | 7 |
| `cycloalkanes` | 12 |
| `conformers` | 0 |
| `heterocycles` | 51 |
| `polycyclics` | 19 |
| `homology_groups` | 0 |
| `alpha_d_sugars` | 6 |
| `beta_d_sugars` | 7 |
| `deoxynucleosides` | 4 |
| `flavonoids` | 13 |
| `nucleobases` | 6 |
| `nucleosides` | 5 |
| `organometallics` | 5 |
| `peptide_building_blocks` | 26 |
| `protoalkaloids` | 2 |
| `true_alkaloids` | 7 |
| `pseudoalkaloids` | 3 |
| `vitamins` | 15 |
| `my_templates` | 0 |
| `solvents_reagents` | 14 |
| `functional_group_examples` | 8 |
| `terpenoids_steroids` | 7 |
| `cofactors_metabolites` | 3 |
| `coordination_complexes` | 2 |

Cycloalkanes are the C3–C12 monocycles plus methylcyclopentane and methylcyclohexane. cis/trans-Decalin remain in `bicyclics` only, identity unresolved.

## Alkaloids

Biosynthetic class uses Aniszewski 2015 as a **definitional framework** (true / proto / pseudo), not a compound-specific page citation. Assigned classes are `framework_only`. Ephedrine and colchicine stay class-unresolved. No page numbers were invented.

| Id | Class | Class status | chebi_id | Identity |
|---|---|---|---|---|
| `morphine` | true | framework_only | CHEBI:17303 | verified |
| `codeine` | true | framework_only | CHEBI:16714 | verified |
| `atropine` | true | framework_only | — | verified |
| `cocaine` | true | framework_only | CHEBI:27958 | verified |
| `nicotine` | true | framework_only | CHEBI:17688 | verified |
| `quinine` | true | framework_only | CHEBI:15854 | verified |
| `strychnine` | true | framework_only | CHEBI:28973 | verified |
| `mescaline` | proto | framework_only | CHEBI:28346 | verified |
| `ephedrine` | — | unresolved | CHEBI:15407 | verified |
| `hordenine` | proto | framework_only | CHEBI:5764 | verified |
| `colchicine` | — | unresolved | CHEBI:27882 | verified |
| `caffeine` | pseudo | framework_only | CHEBI:27732 | verified |
| `theobromine` | pseudo | framework_only | CHEBI:28946 | verified |
| `theophylline` | pseudo | framework_only | CHEBI:28177 | verified |

## Organometallics and coordination

Seven research records require a coordination representation. PubChem ion SMILES stay `editor_eligible` false. Display tests **have** been run (2026-11-15, 2026-11-21, and 2026-12-02, `tests/test_ketcher_coordination_roundtrip.py`): Ketcher `setMolecule` keeps connected cisplatin, transplatin, carboplatin, oxaliplatin, cis-[PtCl2(en)], ferrocene, cobaltocene, and nickelocene; `addFragment` (Insert) keeps the five square-planar Pt drawings and returns an empty molfile for haptic sandwiches. Those five Pt drawings and the three unsubstituted sandwiches ship under `coordination_complexes` (haptic Insert uses combined-document `setMolecule`). The Co/Ni catalog entries are the connected fixtures, not the inventory's disconnected PubChem SMILES. Ruthenocene and ferrocenecarboxylic acid stay unshipped.

## Open questions

- A second shipping promotion is in `_SHIPPED_FILES` (alkaloids including protoalkaloids, flavonoids, vitamins, nucleic acids, allotropes, reactive species, and more). This research file is still not loaded.
- Stereo-specific PubChem records for cis/trans-decalin.
- Compound-level class for ephedrine and colchicine.
- Morphine-class true alkaloids stay listed until stereochemistry is reviewed. Metals stay unshipped.
- Broader editor display tests beyond the Template Library drive script.
- Unpaired-electron calculator coverage is not this dump.
