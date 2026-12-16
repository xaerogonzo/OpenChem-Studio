# Structure template library

OpenChem-owned catalog of about **2000 named complete molecules** for the 2D
editor. Not Ketcher's template button, not the reference editor, and not a
polymer builder. Peptide sequences are a separate Structure command, not
catalog entries. Two thousand is the plateau for a named-molecule
picker: common laboratory, teaching, and named natural-product structures a
person would insert by name. It is not a second PubChem. Further growth is a
named class on request (more sugars, more steroids), not another mixed wave.
Square-planar cisplatin, transplatin, carboplatin, oxaliplatin, and
cis-[PtCl2(en)] ship as connected molblocks. Ferrocene, ruthenocene, cobaltocene,
and nickelocene ship as connected haptic sandwich molblocks, plus ferrocenecarboxylic
acid (carboxyl on one ring; eight-carbon haptic threshold unchanged).

## What it is

A person opens **Structure > Template Library…**, picks a shipped or user
template, and Inserts it onto the current drawing. The fragment is placed to
the right of what is already there. The change is one undo step.

Ketcher's own template library and polymer mode stay as they are
(`docs/USER_GUIDE.md`). This library does not replace them.

## Representation

A `TemplateEntry` has **exactly one** of `smiles` or `molblock`. Both or
neither is refused.

- Shipped entries are SMILES, except square-planar coordination drawings,
  which keep a 2D molblock so cis/trans is in the coordinates, ferrocene,
  cobaltocene, and nickelocene, which keep the measured haptic sandwich
  molblocks, and the two polymer
  SRU/SUP propane fixtures, which keep their molfile S-groups.
- User drawings and imported molfiles keep a 2D molblock.

Optional: `description`, `tags` (search aliases), `source` (a key in
`docs/sources.toml` when there is one). `kind` is `complete_molecule` for
shipped catalogs and for `library.json`. User fragments are `fragment` and
live in a sidecar (`fragments.json`), not a library version bump.

A category has a stable `id` and a display `title`. `origin` is `shipped` or
`user` and is not a free string: user JSON cannot claim `shipped`. User
category ids start with `user:`. Duplicate titles are allowed; duplicate ids
are not. The dialog tree groups shipped catalogs under
`SHIPPED_CATEGORY_GROUPS` in `domain/structure_template.py` (Scaffolds,
Building blocks, Laboratory including coordination complexes, Natural products,
Elements). Selecting a heading
lists every child. User categories sit under Mine. Each molecule still has
one `category_id`.

## Catalog

Shipped JSON lives under `src/openchem/chem/data/structure_templates/`, loaded
the same way as the other `chem/data` tables (`Path(__file__).parent / "data"`).
PyInstaller already copies all of `chem/data/`. User data is never stored there.

Shipped categories, all **complete molecules** (no dummy `*` attachment points).
Each molecule appears in **one** category. The research inventory in
`docs/STRUCTURE_TEMPLATE_CANDIDATES.json` is not loaded.

| id | contents |
|---|---|
| `rings` | benzene, cyclohexane, cyclopentane, pyridine, pyrrole, furan, thiophene |
| `amino_acids` | 20 proteinogenic L-amino acids plus glycine, **neutral** (carboxylic acid + amine, not zwitterion), expanded free molecules, not residues |
| `nucleobases` | titled Nucleic acids: free bases plus named ribo and 2'-deoxy nucleosides |
| `sugars` | named anomers (gluco, galacto, manno, xylo, ribo, fructo, 2-deoxyribo) with recorded ring form |
| `cycloalkanes` | C3–C12 monocycles except cyclopentane and cyclohexane (those stay in Rings), plus methylcyclopentane and methylcyclohexane |
| `heterocycles` | common heterocycles not already in Rings or Nucleic acids, including 12-/15-/18-crown-6, 21-crown-7, and benzo/dibenzo/diaza crowns |
| `solvents_reagents` | water, common solvents, acids, bases, and reagents (DMF, hexane, TEA, TFA, …) |
| `coordination_complexes` | cisplatin, transplatin, carboplatin, oxaliplatin, and cis-[PtCl2(en)] as connected square-planar drawings (dative N/O→Pt), plus ferrocene, cobaltocene, and nickelocene as ten M–C bonds. Not PubChem ion SMILES. Ruthenocene and substituted sandwiches stay out |
| `alkaloids` | protoalkaloids, methylxanthines, (1R,2S)-ephedrine, morphine/codeine, tropanes (atropine as the racemate drawing with default tropane C3 wedges, plus hyoscyamine and scopolamine), and other named identities |
| `flavonoids` | named aglycones and subclass parents |
| `vitamins` | named vitamers |
| `functional_groups` | phenol, aniline, benzaldehyde, fatty acids, small named drugs, and similar complete examples |
| `polycycles` | fused aromatics (including fluoranthene, chrysene, perylene, coronene, acenaphthene) and cage/bridged hydrocarbons (bicyclo[2.2.2]octane, bicyclo[1.1.1]pentane, barrelene) |
| `peptide_building_blocks` | Fmoc/Boc amino acids; not a sequence builder |
| `allotropes` | molecular allotropes (two Lewis drawings of O2, ozone, S6, S8, P4, C60). Polymeric red P is not a template |
| `reactive_species` | superoxide, hydroxyl, hydrogen peroxide, NO, NO2, N2O |
| `cofactors` | ATP, ADP, AMP, NAD+, GMP, glutathione |
| `terpenoids_steroids` | cholesterol, (1R,4R)-camphor, (+)-camphene, beta-carotene, limonene, menthol, pinene, testosterone and related named sterols |

`nucleobases` is titled **Nucleic acids** and holds free bases plus named nucleosides. Each molecule still has one `category_id`.

Singlet oxygen is the closed-shell drawing `O=O` (PubChem CID 977). Triplet oxygen is the diradical `[O][O]`. They share an InChIKey. PubChem name-search "singlet oxygen" is atomic oxygen CID 159832 and is not used. Full Lewis structure and the lone-pair overlay already refuse unpaired electrons on a main-group atom; calculator coverage for radicals is not this slice (the hypervalent opt-in in `ChemistryEngine` is the pattern for a later session).

To grow the catalog, draft **isomeric SMILES** (ChatGPT prompt in
`docs/STRUCTURE_TEMPLATE_DRAFT_PROMPT.md`) and check them with
`tools/template_draft_check.py` (parse, stereo-in-name, InChIKey duplicate).
PubChem is a checksum **by InChIKey**, never a name search.

A candidate is promoted only when PubChem identity is verified, `editor_eligible`
is true, and stereochemistry is `verified` or `not_applicable`. Insert writes
wedge/hash bonds for specified stereo (`WedgeMolBonds`) so the 2D editor shows
up/down bonds by default. PubChem's atropine, hyoscyamine, and scopolamine
records leave tropane C3 unspecified; the shipped drawings add the usual endo
C3 wedges (atropine matches CHEBI:16684, tropic acid still unspecified;
hyoscyamine and scopolamine keep PubChem's (S)-tropic acid). `(+)-Camphene` is
shipped with bridgehead `@` (`C=C1C[C@@H]2CC[C@H]1C2(C)C`). Cisplatin and
transplatin ship as 2D molblocks (Insert keeps them). Ferrocene, cobaltocene,
nickelocene, ruthenocene, and ferrocenecarboxylic acid ship as measured sandwich
molblocks (Insert uses combined-document `setMolecule` because `addFragment`
still empties them).
The Co/Ni fixtures are the connected haptic drawings (InChIKeys matching
related ChEBI records), not the disconnected PubChem ion-pair SMILES.

A dummy atom (`*`) is a wildcard in a complete-molecule template. Ketcher
`addFragment` of `*C` onto a selected carbon leaves the dummy (measured).
`fuse_fragment` consumes exactly one dummy with one neighbour (single, double,
or triple; not aromatic) at the selected molfile atom (`attach_fragment_molblock`,
one undo step). Complete-molecule catalogs stay dummy-free. **Functional
group fragments** is a designated shipped fragment category (one dummy)
fused at a live single-atom selection or, on a nonempty canvas, after a
user-originated atom click. Uniqueness is the canonical dummy-containing SMILES. Hydrogen-capped
InChIKeys are identity checksums, not insertion molblocks. User fragments
stay in `data_root()/structure_templates/fragments.json`. User complete-molecule
My Templates / imports may store S-groups with an explicit permission;
shipped non-polymer catalogs still refuse them.

## Placement

Complete-molecule Insert is **immediate**, not click-to-place. One-dummy
fragments attach at a live selection or arm click-to-attach. Incoming coordinates matter:
Ketcher's `addFragment` uses the molblock's positions (`tests/test_ketcher_editor_backend.py`
already offsets a second benzene so it does not merge).

- Occupied canvas: translate the template to the right of the current 2D
  bounds with a gap of **2.0 Å**. Internal geometry and stereo are kept. The
  existing drawing is not rewritten.
- Empty canvas: insert the template's own 2D coordinates through `addFragment`
  so the first insert is still one undoable edit.

## Insertion and undo

`EditorBackend.add_fragment(molblock, callback)` talks to
`window.ketcher.addFragment`. Qt's `runJavaScript` does not await promises, so
completion comes back through QWebChannel (`fragmentReady`), the same pattern
as `getMolfile`.

If the editor is not ready, the call is **refused** (a sentence on the
callback). It is not queued.

Ordinary templates use `addFragment`. S-group molblocks and haptic
metal–carbon molblocks (one transition/f-block centre with at least eight
carbon neighbours) combine the occupied canvas in RDKit and load the
document with `setMolecule` as one undoable insert, so the existing drawing
is kept. That is a compatibility workaround for Ketcher `addFragment`
dropping `M  STY` and emptying haptic sandwiches, not a Ketcher haptic drawing mode.

One insert is one `EditStructureCommand`. Change events during the insert are
settled the same way a load is, then `edited` fires once.

Live canvas for **Add to My Templates** is `MoleculeEditorWidget.get_molblock`,
not `MoleculeModel.molblock`.

## User library

`data_root() / structure_templates / library.json`, version 1. Imports (JSON,
`.mol`, `.sdf`, a folder of those) are copied into that file. The original
path is provenance only.

Unsupported features (query atoms, S-groups, dummy atoms) are refused with a
named reason. A broken record does not empty the library. Writes are
temp-file then `os.replace`. Tests set `OPENCHEM_DATA_ROOT`.

## Peptide sequence (separate from this catalog)

**Structure ▸ Peptide Sequence…** expands `Ala-Glu-Gly` / `AEG` into one
connected atomistic L-peptide and inserts it through the same
`addFragment` path as a template. It is not a Template Library category.
Grammar: uppercase one-letter codes or hyphenated three-letter names; the
20 standard residues including glycine; at least two residues; neutral
free termini. D-residues, selenocysteine, cyclic and capped peptides stay
out. See `openchem.chem.peptide_sequence`.

## Pinned category toolbar

**Pin category** on a shipped category leaf stores that category's stable id
in `data_root() / structure_templates / pinned_categories.json` (not
`library.json`). Group headings and My Templates cannot be pinned. A Qt
toolbar (`Pinned_Template_Categories`) on the main window shows one menu per
pin, only while the 2D Editor tab is active; it is hidden when there are no
pins. Choosing an entry uses `insert_template_by_id` (complete molecules
place to the right; fragments attach at the selected atom). The toolbar is
not movable or floatable.

## Not in this slice

Click-to-place insertion, Ketcher “use as 2D clean template”, unpaired-electron
calculator coverage.

**S-group probe (2026-11-14; insert path 2026-11-30).** Ketcher `setMolecule`
then `getMolfile` keeps an SRU and a SUP on propane
(`tests/fixtures/ketcher/propane_sru.mol`, `propane_sup.mol`). Template insert
of ordinary molecules still uses `addFragment`; that path returns the carbons
and **drops** every `M  STY` line. Insert of an S-group molblock combines the
canvas with the placed fragment in RDKit (`combine_to_the_right`) and loads
the combined document with `setMolecule` as one undo step. Held by
`tests/test_ketcher_sgroup_roundtrip.py`. The two propane fixtures ship under
`polymers`. User imports still refuse S-groups. Ketcher's own polymer mode
stays.

**Coordination probe (2026-11-15; insert path 2026-12-01; Co/Ni 2026-12-02).** Connected
drawings, not PubChem ion SMILES: cis-PtCl2(NH3)2 with dative N→Pt, and
haptic sandwiches as M bound to both Cp rings (`tests/fixtures/ketcher/cisplatin_cis.mol`,
`ferrocene.mol`, `cobaltocene.mol`, `nickelocene.mol`). `molblock_for` accepts them. Ketcher `setMolecule` then
`getMolfile` keeps the Pt drawings and each sandwich (ten M–C bonds and two Cp rings). `addFragment` keeps cisplatin,
transplatin, carboplatin, oxaliplatin, and cis-[PtCl2(en)] and **returns an
empty molfile** for the haptic sandwiches, with no error. Insert of a haptic
molblock combines the canvas (`combine_to_the_right`) and loads it with
`setMolecule`; that keeps the sandwich on an occupied canvas. Held by
`tests/test_ketcher_coordination_roundtrip.py`. Those five Pt drawings and
the three unsubstituted sandwiches ship under `coordination_complexes`.
Ruthenocene and ferrocenecarboxylic acid stay out.
