# User Guide

A working tour of the application. For installation see
[QUICKSTART.md](QUICKSTART.md); for what each number means scientifically see
[SCIENTIFIC_LIMITATIONS.md](SCIENTIFIC_LIMITATIONS.md).

---

<!-- help:projects -->
## Projects and molecules

Everything lives in a **project**, saved as a `.ocsproj` file. A project
holds molecules; each molecule is identified by a UUID that stays stable
across renames and edits, which is what lets computed results, conformers
and provenance stay attached to the right structure.

The **Project Explorer** panel lists them. Right-click to delete or rename;
both go through the undo stack, so Ctrl+Z works on them like any structural
edit. A molecule that holds an ORCA-optimized geometry is marked
`[ORCA-optimized]` in the list (hover for the level of theory), and the
Properties header says the same under its name; neither is part of the name.

A project file never stores a raw RDKit molecule. It stores the molblock
plus canonical SMILES/InChI/InChIKey and metadata, and the structure is
rebuilt on load — so a project opened in a later version gets that version's
chemistry perception rather than a frozen snapshot of an older one.

**Calculation results are saved in the project too.** Everything computed
for a molecule — the properties worked out when you select it, and every
calculator you ran — is kept for the whole session and written into the
`.ocsproj` when you save. Moving back to a molecule shows its results at
once instead of recalculating them, and so does reopening the project.

- A result belongs to the exact structure it was computed on. Edit the
  molecule and the properties are recalculated; undo the edit and the
  earlier results come back without recalculating.
- A calculator that needs 3D is tied to the conformer it used. Generate new
  conformers and that result is not shown for the new ones.
- The automatic properties are recalculated once after you update the
  application, so a new version's perception is what you see. Results you
  ran yourself are kept, and each records the version that produced it.
- If part of a saved set cannot be read (a file from a newer version, or a
  damaged entry), only that part is recalculated; the rest is shown.

**Saving**: **Save Project** (`Ctrl+S`) writes to the project's own file and asks for a location only the
first time; **Save Project As...** (`Ctrl+Shift+S`) always asks.

**"File not found" when saving into Documents.** If Windows Defender's *Controlled Folder Access* is on, it
can block this program (unsigned for now) from writing to Documents and other protected folders. Windows
then shows a misleading "File not found. Check the file name and try again" in the Save dialog, with no
Defender notification. Open Windows Security > Virus & threat protection > Ransomware protection >
Allow an app through Controlled folder access and add `OpenChemStudio.exe`; excluding the install folder
in Defender also worked. Or save to a folder Windows does not protect.

**Unsaved work is kept in a recovery copy.** While a project has unsaved
changes, a copy — results included — is written to the `recovery` folder
under your data directory every few seconds. Saving or choosing *Discard*
removes it. If the application closes without either, the next launch asks
whether to recover it.

**Every panel follows the selected molecule.** Selecting one in the Project
Explorer moves the 2D editor, the 3D viewer, the Properties panel, the
Quantum Chemistry panel's Molecule field and the Docking panel's Ligand
field together. If a panel could sit on a different molecule from the one
on screen, an operation could silently run on something you were not
looking at — which is exactly the bug this behaviour exists to prevent.

---

<!-- help:structure-clipboard -->
## Getting structures in and out

The **Edit** menu carries the whole-structure clipboard. Everything here is
also on the Project Explorer's right-click menu, deliberately: the context
menu is faster once you know it exists, and the menu bar is how you find
out that it does.

| Action | Notes |
|---|---|
| **Copy Structure As ▸ SMILES / InChI / InChIKey / Molfile** | SMILES is canonical and isomeric, so stereochemistry survives the round trip |
| **Paste Structure** (`Ctrl+Shift+V`) | accepts a molfile, an InChI or a SMILES without being told which |
| **Duplicate Molecule** | copies the structure into a new molecule in the same project |
| **Rename Molecule…** | also available by double-clicking the name in the Project Explorer |

**Paste detects the format by parsing it**, not by looking at it — each
reader is tried in turn and the first that yields a real molecule wins. A
`.smi` line with a name after the SMILES (`CCO ethanol`) pastes fine; a
paragraph of prose is refused rather than becoming a one-atom molecule.

It is `Ctrl+Shift+V`, not `Ctrl+V`, because Ketcher owns `Ctrl+V` inside
the drawing canvas for pasting fragments. Pasting replaces the selected
molecule's structure and goes on the undo stack, so `Ctrl+Z` brings back
what was there — **one** `Ctrl+Z`, not several.

**Inside the canvas, `Ctrl+C` and `Ctrl+V` copy and paste a selection**
rather than the whole molecule: select part of a structure, copy it, and
`Ctrl+V` gives you a floating copy that drops where you next click. It
works between two molecules as well as within one. The clipboard carries a
molfile, so a fragment copied here also pastes into any other program that
reads one.

**Duplicate is the "now make the other one" path** — draw aziridine,
duplicate it, change one bond, and you have azirine beside it without
redrawing. The copy does **not** inherit conformers, because those describe
the geometry you are about to change.

**InChIKey is the one to paste into a search engine.** It is fixed-length,
survives a URL or a spreadsheet cell unmangled, and is what most databases
index on. Most structures have no verified IUPAC name, so an identifier is
often the only unambiguous way to refer to a molecule at all.

### Identifying a structure online

**Tools > Identify Structure Online…** asks PubChem what this exact
structure is, and reports the CID, IUPAC name, formula, molecular weight
and common synonyms.

**Opening the dialog sends nothing.** It shows you exactly what would be
sent and waits for the button, because a possibly-unpublished structure
must not leave the machine as a side effect of opening a window.

It is an **exact structure match**, so a no-match means "PubChem has no
record of this precise connectivity and stereochemistry" — not "this
compound is unknown". A different tautomer, a missing stereocentre or a
salt form is a different query. The dialog says so rather than leaving you
to guess.

There is also an **Open in ChemSpider** button. That one is a browser
link rather than a built-in lookup: ChemSpider's web service needs a
per-user registered API key, so there is nothing the application can ship
that queries it on your behalf.

---

### Export a whole project

**File ▸ Export Project as SDF...** writes every molecule in the project to one SD file, in project order, each under its own name and with its computed 3D structure where it has one. It then asks whether to add the computed properties as extra fields. Only single values already worked out for the molecule's current structure go in; nothing is calculated at export, so a molecule you have not looked at may have none, and reports, tables and per-atom values are left out. A molecule that cannot be written is named and the others are still exported. Reaction tables, saved solutions and crystals are not molecules and do not go in.

Importing an SD file names each molecule from its record, or from the file when the record has none. The extra fields are not read back.

<!-- help:centre-tabs -->
## The three centre tabs

**2D Editor** — the embedded Ketcher editor. Draw, paste SMILES, import a
file. The app's own Edit and View menus proxy Ketcher's real actions
(Aromatize, Layout, Clean Up, Check Structure, Add/Remove explicit
hydrogens), so they are reachable from the menu bar rather than only from
the canvas.

**Ketcher's own toolbar answers with this application, not with Ketcher.**
The editor ships a periodic table, file open/save, About, Help and a 3D
viewer, all of which this application already has — so pressing one of
them opens *ours*. There is one of each rather than two that look alike
and know different things. Its own periodic table used to open a plainer
one, which is how this was first noticed; its About showed Ketcher's
version number, and its save dialog defaulted to `.ket`, a format this
application cannot read back into a project.

Deliberately left alone, because replacing them would remove something
rather than de-duplicate it: **query atoms** (any / list / not-list),
Ketcher's **template library**, **clear canvas**, its **Settings** (render
options this app only partly mirrors under View ▸ 2D Structure Display),
and **polymer mode** — Ketcher can *draw* RNA/DNA/peptides, where the
Macromolecule Viewer only shows one.

<!-- help:template-library -->
### Template Library

**Structure ▸ Template Library…** (`Ctrl+Shift+T`) is this application's own
catalog of complete molecules, not Ketcher's T-button library. It ships rings,
cycloalkanes, heterocycles, solvents, alkaloids (including protoalkaloids,
morphine, and the tropanes atropine, hyoscyamine, and scopolamine),
flavonoids, vitamins, cofactors, terpenoids and steroids, functional-group examples, polycycles, cisplatin, transplatin, carboplatin, oxaliplatin, and cis-[PtCl2(en)] as connected square-planar drawings, ferrocene, ruthenocene, cobaltocene, and nickelocene as connected sandwiches, plus ferrocenecarboxylic acid (Insert keeps the M–C drawing), two propane polymer drawings (an SRU repeating unit and an Et abbreviation) under Laboratory ▸ Polymers, about 2000 named complete molecules in all, molecular
allotropes, reactive oxygen and nitrogen species, the 20 proteinogenic L-amino
acids plus glycine as **ordinary expanded free amino acids** (neutral carboxylic
acid + amine, not zwitterions, not abbreviated residues, and not a peptide
builder), Fmoc/Boc building blocks, nucleic acids (free bases and named
nucleosides), and named sugar anomers.
The left list is nested under headings (Scaffolds, Building blocks, Laboratory,
Natural products, Elements, Mine). Complete-molecule Insert places the selected
molecule to the right of the drawing as one undo step, with up/down (wedge/hash)
bonds for specified stereochemistry. **Functional group fragments** (Building
blocks) are one-dummy substituents: Insert attaches them at a live single-atom
selection, or arms click-to-attach on a nonempty canvas (Escape cancels). An
empty canvas cannot receive a fragment. That catalog does not replace the
complete-molecule Functional groups examples. **Pin category** on a shipped
catalog (not a heading and not My Templates) puts that catalog on a toolbar
above the 2D editor; the toolbar is hidden on the 3D tabs and when nothing is
pinned. **My Templates** stores the live canvas. Extra categories come from
importing `.mol` / `.sdf` files, which are copied into the application data
folder rather than kept as live paths. A one-dummy (`*`) fragment from Mine ▸
Fragments attaches at the selected atom the same way; Ketcher's own
`addFragment` does not consume the dummy.

<!-- help:peptide-sequence -->
### Peptide Sequence

**Structure ▸ Peptide Sequence…** builds one connected atomistic peptide from
the 20 standard L-amino acids and inserts it to the right of the drawing as
one undo step. Type uppercase one-letter codes (`AEG`) or hyphenated
three-letter names (`Ala-Glu-Gly`, case-insensitive). At least two residues.
The drawing is a **neutral** free amine and carboxylic acid (including Asp/Glu
side chains and a free cysteine thiol), not a zwitterion and not the
physiological protonation state. Proline at the N-terminus is a secondary
amine.

It is not the Template Library's free amino acids, not Fmoc/Boc building
blocks, and not Ketcher's polymer/macromolecule mode. D-amino acids,
selenocysteine, pyrrolysine, ambiguous codes (B, J, X, Z), cyclic peptides,
capped termini, and HELM are refused.

**Right-clicking an atom** opens this application's own menu (off an atom,
Ketcher's opens instead). It changes the atom without leaving the canvas:
**Change *X* to** a common element (C, N, O, S, P, F, Cl, Br, I, H),
**Add positive charge** and **Add negative charge**, and **Delete this
*atom***. Each is one undo step, recalculates like any deliberate edit, and
recomputes the hydrogens the new atom needs — an oxygen turned nitrogen gains
the hydrogen nitrogen wants. A change that would not be a molecule (a
four-bonded neutral nitrogen, say) is refused with the reason in the status bar
instead of being drawn. **Edit… (the editor's own)** opens Ketcher's Atom
Properties dialog for anything else — any element, isotope, alias, query
properties — and applies it as one edit.

**Pointing at a bond and pressing 1, 2 or 3** makes it single, double or
triple — Ketcher itself does nothing with those keys over a bond. It is one
undo step and recalculates like any deliberate edit. A bond that is
aromatic, a query bond, a wedge or hash bond, or one whose change would break
a valence (a carbon left with five bonds) is left as it was, and the status bar
says why; a bond that already has that order is left alone without an undo
step. Pointing at an *atom* is unaffected — those keys still start a bond from
it. **Edit ▸ Settings… ▸ Drawing** turns this off.

### Seeing stereochemistry on the 2D canvas

Three separate things, and they are **not** one "show stereo labels"
switch — measured against the editor rather than assumed.

**R/S and E/Z come from a calculation.** *Structure ▸ Show CIP Stereo
Descriptors (R/S, E/Z)*, also offered under *View ▸ 2D Structure Display*
(the same menu item, in two places). It labels stereocentres `(R)`/`(S)`
and double bonds `(E)`/`(Z)` on the canvas. An atom whose configuration
the drawing leaves open gets **no label** — nothing invents an
assignment.

**It is a toggle, and it follows the structure.** Every edit recomputes
it, so a descriptor can never outlive the centre it describes: erase the
substituent that made an atom a stereocentre and its `(S)` goes with it,
while a double bond untouched by that edit keeps its `(E)`. Switching it
off clears the labels.

*This used to be a one-shot* **Calculate** *action whose result went stale
the moment you drew anything, and only a second click would correct it.
While the display is on, the descriptors are the application's to write:
turning it off removes them.*

The other two controls are about **enhanced stereo groups** — the ABS /
AND / OR machinery for saying "this is the drawn enantiomer" versus "a
mixture" — and neither of them shows R/S:

- **Show Stereo Flags (ABS / AND / Mixed)** — the molecule-level caption.
  A drawing imported from most file formats reads **AND Enantiomer**,
  because the file's chiral flag is 0; a structure this app derives from
  a 3D conformer reads **ABS**, because it sets that flag deliberately.
- **Stereo Group Labels (abs, &1, or1)** — the per-centre tag, with four
  settings: *IUPAC style* (the default — shown only where it adds
  something the molecule-level flag does not), *Classic* (hidden when the
  molecule has a single group), *On* (always), *Off* (never).

### Lone pairs on the canvas

**View ▸ 2D Structure Display ▸ Electron Display ▸ Lone pairs** draws
non-bonding pairs as dots. Ketcher itself cannot draw them and never
could, so these are OpenChem's: an overlay that follows the structure
through pan, zoom, rotation and editing — including an edit you make on
the canvas, which for a while it did not — and which never becomes part
of the molecule. They are not in the molfile, not selectable, not
exported, and a click passes straight through them to the atom
underneath. A screenshot is the only way they leave the app.

**Nothing is drawn is not one answer, it is three**, so the status bar
says which:

| what you see | what it means |
| --- | --- |
| dots | that many non-bonding pairs |
| nothing, no message | this molecule has none — an ammonium nitrogen |
| "No lone pairs on the atoms this can speak for; N it cannot." | a mixture, usually a metal beside ordinary atoms |
| "Lone-pair analysis unavailable: …" | it declined, and says why |

The count follows the formal charge — an amine nitrogen has 1, an
ammonium nitrogen 0, an alkoxide oxygen 3 — and the same numbers are in
the **Atom Inspector** per atom, with the full reason when it declines.

**Where a pair is drawn is a convention, not a measurement.** The
placement keeps dots off the bonds and out of the atom's label and is
deterministic, so they do not jump about when you edit or turn the
molecule. It says nothing about orbital direction.

**Formal charges are not drawn by this**, because Ketcher already puts
them in the atom label.

### Full Lewis Structure

**View ▸ 2D Structure Display ▸ Full Lewis Structure…** opens a separate
window holding the textbook picture: every bonding pair as two dots,
every lone pair as two dots, explicit hydrogens, and no bond lines.

It is **not** a third setting of the overlay above, and that is why it
sits outside that group. The canvas cannot draw this at all — Ketcher has
no way to hide its bond lines, and a Lewis structure replaces each line
with dots — so this is a different picture of the same molecule, drawn by
OpenChem from the ground up.

**A delocalised bond keeps its localised part and gives up the rest.**
Benzene is not drawn as alternating singles and doubles, because the
molecule does not assert a Kekulé structure. Each ring bond gets the one
pair it has in *every* resonance contributor, and the six electrons left
over are drawn as a circle labelled with its count:

| you see | it means |
| --- | --- |
| two dots between atoms | a localised bonding pair |
| a dashed circle, labelled `6 e−` | a ring-delocalised system, and how many electrons are in it |
| a dashed outline through the atoms, labelled `2 e−` | the same for an open system — a carboxylate, a nitro group |
| a very faint line under the dots | a **bond guide** — drawn only to show what is joined to what |
| a darker, heavier line with **no dots on it** | a connection this analysis declined to represent as electrons |
| `? e−` | the system is real and its electron count was not determined |

**Shape and line style carry the meaning, never colour** — dots, dashes
and two weights of line — so the diagram survives greyscale, printing and
a screenshot.

**Bond guides** are on by default, and the **Bond guides** button turns
them off for the pure dots-only convention. A Lewis structure replaces
bond lines with dots, which is correct and, past about twenty atoms,
unreadable: a 40-atom structure comes out as a cloud with no skeleton in
it. The guides give the connectivity back and change nothing any dot
claims. They are drawn underneath, so no electron is ever hidden by one,
and an abstained bond never gets one — it is the only line in the picture
with nothing on it, which is how the two are told apart.

**The diagram zooms and scrolls.** `−` and `+` step it, **100%** is the
drawing's own size, and **Fit** is the largest size at which the whole of
it fits the window — which for a small molecule is *bigger* than 100%,
not smaller. The window used to squeeze the whole structure into whatever
space was left, which is why a large one was hard to read.

**Analysis details** names which of RDKit's two 2D layout engines drew
it, and the score that chose. Neither engine wins in general: one lays
cholesterol out sixteen times more clearly, the other wins on morphine,
so both are tried and the better is kept.

A carboxylate therefore shows two *equivalent* C–O bonds rather than one
single and one double, and pyrrole shows its ring without claiming a
count it cannot derive.

**Four outcomes, never merged into two.** A refusal ("this structure
carries unpaired electrons") and a drawing failure are different problems
with different fixes, and a molecule that is simply large gets its
diagram plus *"may be hard to read at this size"* — never "analysis
unsupported". Anything the analysis declined to represent is listed by
name under **Analysis details**, together with the full electron budget
and every delocalised region.

**It is a snapshot and a view.** The window shows the molecule as it was
when you opened it and does not follow later edits — the header names
which molecule, and Analysis details carries the structure revision.
Nothing you do in it can change the molecule, the canvas or the undo
stack. **Copy SVG** and **Save SVG…** export the drawing as vector
artwork.

### Rotate 3D — turning a structure inside the 2D editor

**Rotate 3D** turns the structure in three dimensions and draws the
result on the 2D canvas — a molecule in a
literal 3D shape, in a 2D editor. Rulers appear down the left and across
the top, and the live X/Y angles are shown both on the bar and at the
right of the blue banner.

Any chart or structure drawing in **Results** can be taken away:
right-click it for **Copy picture**, **Save picture…**, and — for a
structure drawing, which is vector — **Copy as SVG**. The same actions
appear whether Results is docked, popped out, or opened as a copy in its
own window. A picture that has not been drawn (a stale result refuses to
draw one) says so rather than copying a blank.

Four ways in, all the same mode: the **Rotate 3D** button at the top of
the 2D Editor tab, **Structure ▸ Rotate 3D**, **right-click on an atom**,
and **F7** — the key the reference editor uses for it. All four tick together, because
they are one control shown in four places.

While the mode is on, **dragging turns the molecule instead of drawing**,
which is why the banner is there and why it is a mode you switch on
rather than a modifier you hold.

**And there are four ways out, which matters more than the ways in.** Any
of the four controls above turns it off again, **Escape** leaves it from
anywhere in the window, and the banner over the canvas carries its own
**Done (Esc)** and **Cancel**. The banner is the one to reach for while
the mode is on: it covers the canvas, so it is what you are looking at.

The two exits mean different things. **Done, Escape and turning the mode
off all KEEP the turn** — letting go of a drag commits it as one undo
step, so Ctrl+Z reverses a whole turn rather than a frame of one.
**Cancel discards it**, putting the structure back as it was when you
entered; anything you turned while the mode was on is taken back for you,
and Redo brings it back if you change your mind.

**A flat drawing has nothing to turn**, so pressing the button on one
does something different depending on what the molecule has:

| the molecule has | pressing Rotate 3D |
| --- | --- |
| a conformer selected in the 3D viewer | draws that one, then rotates |
| conformers, none selected | draws the lowest-energy one, then rotates |
| no conformers at all | offers to generate, and stops there |

The last row is deliberate. Turning an existing geometry is
visualisation; creating one is a chemical operation that can *define*
stereochemistry your drawing left open — see **What adopting a conformer
decides for you** below — so it asks first and does nothing if the answer
is no.

Rotation itself changes coordinates and nothing else: same atoms, bonds,
charges and stereocentres. If it ever appears to change one, the app
refuses the whole rotation and says so rather than committing it.

### Getting a flat drawing back — **Structure ▸ Redraw in 2D**

**Use in 2D Editor** brings a conformer across as a *projection* of the
real geometry, deliberately: the drawing keeps its third dimension and the
canvas draws it as you had it turned. For a compact or caged molecule that
projection can be genuinely hard to read, with atoms drawn on top of each
other — the app says so when it happens.

**Redraw in 2D** lays it out flat again. It is also on the canvas
right-click menu, and Ctrl+Z puts the 3D drawing back, so trying it costs
nothing.

It reads the *structure* rather than the picture, which is why it is a
separate entry from the two beside it:

| | what it does |
| --- | --- |
| **Redraw in 2D** | a clean flat layout from the structure; keeps your generated conformers |
| **Clean Up** | tidies the drawing you have, keeping its arrangement — it will flatten a projection without making it readable |
| **Layout** | Ketcher's own; recomputes coordinates by re-reading the drawing |

Prefer **Redraw in 2D** after Use in 2D Editor. Layout re-reads the
picture, and on a projection whose atoms overlap that has been measured
changing the compound.

**3D Viewer** — 3Dmol, showing conformers. Style selector
(stick / ball-and-stick / spacefill / line), conformer navigation, a
distance/angle measurement readout, and molecular surfaces (vdW, SAS, MS)
with an opacity control. Conformers come back sorted by energy, so
conformer 1 is the lowest.

**Generation no longer requires this tab.** *Structure ▸ Generate
Conformers* runs the same dialog and the same service from anywhere, and
so does the command palette (Ctrl+Shift+P, "conformers"). The 3D viewer
is where you *look* at them.

**You will often get fewer conformers than you asked for, and that is the
answer rather than a failure.** Embedding is random, so asking for ten
conformers of a molecule that has one shape produces ten copies of it.
Duplicates are pruned, and the status line says what happened —
"1 distinct conformer from 10 embedded". Aziridine and benzene have one
conformer; butane has two. Requesting more does not create more.

**Some results draw themselves on a 3D model.** A calculator whose answer
is a *shape* — the dipole moment's vector, a ligand's steric cone, the
principal axes behind the molecular dimensions — opens its **Details…**
onto the stored conformer with that shape drawn on it, the way the reference editor's
dipole plugin shows its arrow. The arrow's direction is the physics
(it points from the negative end toward the positive, the raw Σq·r
vector); its drawn *length* is scaled to the molecule for legibility, and
the label carries the true magnitude. Per-atom results (charges, LogP
contributions, SASA…) have always had their own 3D view in the Calculator
Inspector; this extends the same idea to results that are one geometric
object rather than one number per atom. Everything else — a formula, an
index, a pKa — deliberately gets no picture: a number with no geometry
would only be dressed up by one. The model is drawn on the *stored*
conformer, and the dialog says so: if you regenerate conformers after
calculating, rerun the calculator before trusting the picture.

**Show shapes** draws them on the conformer you are looking at. Tick it
in the 3D viewer's toolbar and any shape-valued result you have already
calculated — the dipole vector, a ligand cone, the principal axes — is
drawn on the structure on screen, turning as you turn it and following
you as you step conformers. It recalculates those ordinary calculators
(Gasteiger Dipole Moment among them). A Quantum run's stored dipole
vector is opened from that job in Results history, not from Show shapes.

**In the gallery it draws in every cell**, and each one is its own
answer: the shape in a cell is recalculated for the conformer *that cell*
is showing, not copied from the selected one. Six cells of a flexible
molecule will show six different dipole arrows pointing six different
ways, each captioned with its own value beside the arrow rather than in
the status line — one line cannot honestly carry six numbers, and the
line goes on describing the page ("Conformers 1-6 of 8"). Paging
recalculates for the new page.

**Its number can differ from the Properties panel's, and both are
right.** They answer different questions:

- the **Properties panel** reports what the calculator found when it ran,
  for the conformer it ran on;
- the **3D overlay** is freshly calculated for the conformer *currently
  displayed*.

A flexible molecule genuinely has a different dipole in each conformer —
measured on ethylmorphine, 5.53 D on the lowest-energy one and 4.71 D
three conformers along — so the overlay labels its value with the
conformer it belongs to. If the two disagree, that difference is
information, not an inconsistency.

Only results you have already calculated appear; the overlay never runs
anything you did not ask for, and a molecule with no shape-valued results
leaves the control greyed out. While a conformer's shapes are being
computed nothing is drawn, rather than the previous conformer's geometry
being left on screen.

**Details…** in the 3D viewer's toolbar shows where a run's candidates
went: how many embeddings were attempted, how many embedded, how many
converged, how many distinct shapes they came to, and how many were
returned. It computes nothing — every count was recorded when the run
happened.

The row worth reading is **Distinct** against **Returned**. A flexible
molecule can find more distinct conformers than the "distinct conformers
to keep" limit, and the rest are simply not returned. They are real: they
converged, and they differ under the same criterion as the ones you kept.
The dialog says so explicitly when that is what happened, and generating
again with a higher limit returns them.

The defaults were raised (keep 10 → 20, embeddings 50 → 100) precisely
because this used to be the ordinary case: at the old settings a
drug-like molecule routinely found 12–13 distinct and silently kept 10.
At the new defaults truncation is the exception — but the limit still
exists, and the dialog still names it when it bites.

Two embeddings count as the same conformer when their heavy atoms and
their polar hydrogens are within 0.5 Å RMSD, compared symmetry-aware so
that the two ends of butane are not called different for having been
numbered the other way round. Hydrogens on carbon are ignored — a rotated
methyl is not a conformer — but hydrogens on N, O and S are kept, because
an O–H orientation changes hydrogen bonding and changes the energy of any
QM job you run afterwards.

**How the search works, and when it stops.** Generation is not a fixed
number of attempts. It embeds in batches and keeps going while new shapes
are still turning up, stopping when two batches in a row find none. That
is reported afterwards as one of three things, and they mean different
things:

| | |
| --- | --- |
| **Search plateau** | no new conformers in the last couple of batches |
| **Budget reached** | it was still finding shapes when it ran out of embeddings — a higher maximum may find more |
| **Time limit reached** | it stopped on the clock |

**A plateau is not a guarantee that you have them all.** It says the
search stopped finding new ones, which is a statement about the sampling
rather than about the molecule. Nothing here enumerates a conformational
space.

The search is also **seeded**, so the same molecule with the same settings
gives the same conformers every time. That is deliberate: a molecule's
conformer set should not depend on when you asked for it.

**Getting fewer than you asked for is normal**, and the Details dialog
after a run says which of the two reasons applies — the generator found
fewer distinct shapes than the limit you set, or it found more and kept
the lowest-energy ones. A rigid structure genuinely has fewer shapes; the
generator does not manufacture extras to fill a request.

**Finish now**, beside Generate Conformers, ends a running search and keeps what it has found. It is not Cancel,
which discards the run: the shapes so far are de-duplicated and ranked like any result, and Details says the run was
finished early. While a search runs, the readout between the arrows says how many shapes it has found so far and
whether the lowest ones (as many as you asked to keep) are still changing or have not changed for a number of
embeddings. That is a sign that waiting is buying less, not a promise: on a flexible molecule the lowest shapes can
still turn up late, and a search stopped early may miss some that a full one would find. The same button is in the Jobs
panel, for a search started from the Structure menu while another view is showing.

**Settings > Conformers > Stop early when the lowest conformers stop changing** is experimental and off. On a flexible
molecule the search rarely stops early by itself, because higher-energy shapes keep turning up that the run will never
show you. With this on it stops when no new shape would rank among the conformers you keep. Measured on three
flexible drug-like molecules it used about a quarter fewer embeddings and found about 18 of the 20 lowest shapes
against about 19; the single lowest was the same every time. Details says when a run ended this way. It is a small
sample, so it stays opt-in.

**Settings > Conformers > Keep ORCA-optimized conformers when generating
conformers again** is on by default. Generating again replaces the force-field
conformers with new ones and carries the ORCA-optimized geometries over
unchanged, after the new ones, because an optimization is the slow thing in the
list and every later calculation prefers it. Untick it to have Generate replace
everything. The kept geometries follow the new conformers, so their numbers
change when you regenerate (the "7 of 20 stays 7 of 20" promise is about an
optimization landing, not about a regeneration). Undo restores the previous set
either way, and editing the structure clears every conformer, ORCA ones
included, because a geometry no longer fits an edited molecule.

**Also ORCA-optimize the lowest-energy conformer** is a checkbox in the Generate Conformers window, unticked
unless **Settings > Conformers > Start the Generate Conformers window with "Also ORCA-optimize the lowest-energy
conformer" ticked** says otherwise. Ticked, it does one thing more once the new conformers are in: it presses the
Quantum Chemistry panel's Run for you on the conformer of this set with the lowest force-field energy, as a geometry
optimization with the method, basis, charge and multiplicity the panel shows at that moment. The window names them
beside the box, and greys the box with the reason when ORCA is not set up. The optimized geometry takes that
conformer's place, as it does for any optimization, and Undo puts the force-field one back. It is an ordinary job: it is
in the Jobs panel, which can cancel it, and the status bar says which conformer it is optimizing. Two things to know.
*Lowest* means among the conformers just generated, because an ORCA geometry kept from an earlier run has no
force-field energy to compare. And nothing asks again before ORCA starts, so look at the panel's method first if you
have left it on something slow. If it cannot start (the panel is already running something, or ORCA was unset after the
window opened) the conformers are still installed and the status bar says why.

**Generate Conformers** asks for the counts, and hides the search
settings behind **Advanced** — on **Automatic** it spends a documented
budget, which is what you want unless you have a reason not to. Under
Advanced: maximum embeddings (a ceiling, not a count), embeddings per
batch, how many quiet batches end the search, and a time limit. Changing
the batch size does not change what gets sampled, only how often the
search checks whether it is still finding things.

The remaining controls are modelled on the vendor's conformer-generation calculator,
and are emulations of those controls rather than of the algorithms behind
them:

- **Diversity threshold (RMSD)** — how far apart two embeddings must be to
  count as different shapes. This is a sampling and de-duplication
  parameter, *not* a definition of what makes two conformers different;
  no single value is right for every molecule. 0.5 Å was fitted to butane,
  whose pairwise RMSDs really are bimodal, while a drug-like molecule's
  are a flat continuum with no gap for a threshold to sit in.
- **Optimisation** — Loose, Normal, Strict or Very strict, setting how many
  iterations and how tight a gradient each embedding is minimised to.
  These are OpenChem's levels, not numerical equivalents of the reference editor's.
  Measured over 30 embeddings each of seven molecules, every level
  converged 30 of 30 and the retained count differed on only one
  molecule — ethylmorphine, where Loose found 8 against 9 elsewhere. A
  geometry that does not converge is discarded at every level.
- **Time limit** — stops *starting* new embeddings once the time is up.
  Not a hard ceiling: neither RDKit's embedder nor its minimiser can be
  interrupted part-way, so a run can overshoot by one embedding.
- **Enhanced refinement** — a second, stricter minimisation over the
  survivors. **This is not the reference editor's "hyperfine"**, which runs short
  molecular dynamics before its strict optimisation; there is no MD engine
  here, and a minimiser cannot leave the basin it is already in. Measured,
  it changes nothing at Normal or above, and its one visible effect was
  recovering what a Loose run had lost, at about 25% more time. It is not
  a way to find more conformers.

**Comparing conformers.** Every conformer is superimposed on the
lowest-energy one for display, and stepping between them with `<` and `>`
keeps the camera exactly where you put it. So arranging a view and then
flipping through the set shows you the difference in shape and nothing
else. The coordinates that get saved and exported are untouched — the
superposition is a viewing aid, recomputed each time.

The energy shown is relative to the lowest (`+0.55 kcal/mol`), because the
raw force-field number is not a quantity anybody compares to anything. The
absolute value is in the tooltip.

**ORCA optimize** sets up an ORCA geometry optimization of THE CONFORMER ON SCREEN
(in the gallery, the cell you last clicked) and opens the Quantum Chemistry
panel with that conformer chosen. It starts nothing: check the method and basis
there and press Run. **Tools ▸ ORCA Geometry Optimization…** is the same door
from the menu (it uses the conformer the viewer shows, or the one every
calculation uses when the viewer shows another molecule), and the panel's own
**Conformer** box is where the choice is held, so you can also pick a conformer
there directly.

**An ORCA-optimized conformer is marked wherever you step to it.** The status
line reads `Conformer 7/20 - ORCA optimized (HF STO-3G)`, and in the gallery
the cell's label reads `7 - ORCA`. It shows no energy relative to the others,
because an ORCA energy and a force-field energy are not on one scale. When an
optimization finishes, the optimized geometry **takes the place of the
conformer it was run on**, so 7 of 20 stays 7 of 20, and the viewer jumps to
it; Undo puts the original back. **Details** says which level of theory made
it, the ORCA version, and which conformer it was optimized from, by the number
that conformer had when you pressed Run (older projects, saved before that was
recorded, say *not recorded*). That number does not follow the geometry around:
if you generate conformers again while a job runs and the source moves, the
result still replaces it wherever it now is, and still says it started from
number 7.

**The gallery** shows several conformers at once, each in its own cell and
each rotatable on its own — tick *Gallery* in the 3D Viewer's toolbar. Six
cells by default (2 x 3), with 2 x 2, 3 x 3 and 3 x 4 available; `<` and `>`
page through the set rather than stepping one conformer at a time. Clicking
a cell's label selects that conformer, which is what "Use in 2D Editor"
then acts on.

Three controls make it a comparison rather than a contact sheet:

- **Lock views** ties the cells together, so turning one turns all of them.
  With the conformers already superimposed, that leaves the difference in
  shape as the only thing changing between cells.
- **Match all to selected** points every cell where the selected one is
  pointing and then lets go, so you can line them up and still inspect one
  on its own afterwards.
- **Superimpose ticked** draws the ticked conformers in one frame, each a
  different colour. Ticking is separate from clicking: one marks a
  conformer for superimposition, the other chooses which conformer the rest
  of the toolbar acts on.

**Show shapes** works here too, per cell — see *Shapes you can look at*
above. It is what turns the gallery from "these are different shapes"
into "and here is what that does to the dipole".

The gallery needs a second 3D drawing surface from your display. Where one
is not available — some remote sessions and software renderers — it says so
and goes back to showing one conformer at a time.

Conformer generation is on the **Structure** menu (and in the command
palette) as well as in the 3D Viewer, so you never have to open a viewer
to get one.

**Use in 2D Editor** takes the conformer on screen — the one you navigated
to, not the first — and hands the 2D editor **the 3D structure as you have
it rotated**. The molblock keeps its z, the editor draws its x and y, so
what you get is a projection of the geometry you were just looking at,
the way the reference editor draws buckminsterfullerene in perspective. Crossing
bonds are not a fault: that is what a projection of a real 3D shape looks
like. It is a single undoable step, and Ketcher holds those coordinates
through subsequent edits.

Two things it deliberately does *not* do:

- **It does not put the conformer's hydrogens in your drawing.** A
  conformer is embedded with explicit hydrogens (aspirin's is 21 atoms
  against the 13 you drew), and a drawing carrying them is a different
  structure to everything that compares one — eight of the registered
  calculators report different numbers for it. The drawing keeps its
  implicit hydrogens.
- **It does not throw away your conformers.** The structure has not
  changed, so they are all still valid and the 3D viewer keeps showing
  them.

It changes the drawing, and only the drawing. What a calculation computes
with is unaffected: anything needing 3D already uses the lowest-energy
conformer automatically, and still does. Stereochemistry survives the
round trip — turning the camera can never change an R centre into an S
one, and the drawing still declares itself a single enantiomer rather
than a relative arrangement.

**Bringing a geometry in can define stereochemistry your drawing left
open, and it says so.** A bicyclo[2.2.2] cage's bridgeheads are
unspecified in a flat drawing and assignable once the atoms have real
positions, so adopting adds `-- and defined 2 stereocentres your drawing
left open` to the status line. The molecule really has become more
specific than you drew it, and that is worth knowing rather than
discovering later.

**If a geometry would CHANGE stereochemistry you had specified, it is
refused.** An R centre that came back S is a different compound; nothing
is committed and the drawing is left as it was.

**Some angles put atoms on top of each other, and it will say so.** Look
down the bridgehead axis of a bicyclo[2.2.2] cage — quinuclidine, DABCO, a
benzobicyclo[2.2.2]octane — and its two bridges superimpose exactly. You
still get the view you asked for, with the status bar telling you to turn
the view a little and try again, rather than being given some other
orientation you did not choose.

If the viewer cannot report a camera at all, the drawing falls back to a
flat depiction laid out to follow the conformer, and says so.

**Macromolecule Viewer** — Mol\*, for proteins and nucleic acids. Cartoon
representations, chain colouring, and the receptor-residue highlighting that
docking interaction analysis feeds.

It shows the **deposited coordinates** — every chain the file contains,
exactly as deposited — rather than the biological assembly the depositor
annotated. That is deliberate and it is what docking runs against: building
the assembly is an opt-in in the receptor's **Contents...** dialog,
defaulted off. A deposit carrying several copies of the same protein
therefore shows all of them, and the search box sits on the one copy the
docking is against.

Residue highlighting names the **chain** as well as the residue, so on a
structure with several copies only the copy the pose was computed against
lights up.

---

<!-- help:navigation -->
## Finding your way around

The right-hand side has a **navigation rail**: three labelled groups, each with
a one-line description, and under them the names of that group's panels.
Click the group already showing to fold the rail down to its icons.

| Group | Panels |
|---|---|
| Analyze | Properties, Results, then Atom Inspector, Project table (Batch), Interactions, Structure Check |
| Compute | 3D Alignment, Docking, Jobs, Quantum Chemistry |
| Compare and Extend | Compare, and every panel a plugin adds (A to Z) |

One panel is shown at a time and it gets the whole column. **Shift+click**
a name, or right-click **Open beside**, shows that panel without hiding
the one already on screen (see **Show alongside** below). Right-click
**Pin to top** to keep a name above the groups, so a panel you use
constantly does not need you to remember which group it is filed under.
Pins survive a restart.

**To keep two panels on screen, put one where you want it.** Drag a panel by
its title bar and drop it:

- beside, above or below another panel in the column — to split it;
- onto another panel — to make them tabs;
- on another side of the window — the top, the left or the bottom;
- or anywhere outside the window, to float it.

A panel you have placed like that **stays on screen** when you pick a
different panel from the rail; the rail only swaps the panels it is still
managing. Keeping Properties and Results together is the common case: drop
Results below Properties and start calculations while you read them.
Placements are saved with the window layout. **View ▸ Reset Panel Layout**
puts every panel back where it started and hands them all back to the rail.

### The **…** menu on every panel

Dragging works, but nothing on screen says so. Every panel's title bar has a
**…** button that does the same things from a menu:

- **Move to** Left, Right, Top or Bottom. Where you put a panel is remembered,
  and the rail stops hiding it when you pick another panel, exactly as for a
  drag. The side it is already on is greyed.
- **Expand panel** grows the panel along the side it sits on as far as the
  window allows. The editor keeps its minimum size and the other panels shrink
  to theirs, so on a small window there may be little room (the status bar says
  so, and nothing changes); on a wide screen the gain is large. **Restore size**
  puts every panel back, not only this one. The panel stays expanded when you
  resize the window. Moving, floating or hiding any panel, picking another one
  in the rail, or closing the program ends it first, so an expanded arrangement
  is never saved as your layout. It is not a full-window mode: nothing is hidden.
- **Show alongside** lists the other panels and opens the one you pick without
  hiding this one. **Shift+click** a name in the rail does the same. If you
  already have a tab group you made (several panels sharing one tab bar), the
  new panel joins that group; otherwise it is shown as a split, and no tab bar
  is created. The default layout still has no tab bar.
- **Lock open** / **Unlock** is the rail's own lock (the same one its right-click
  menu has). A locked panel stays on screen when you pick another. **Unlock** of
  a panel that is in a tab group takes **that panel** out of the group and
  returns it to the rail-managed column; the other tabs stay together. Unlock
  does not pull a floating window back, and it does not reset a split or a
  panel you moved to another side. **Lock open** on a hidden panel shows it
  first, then keeps it.
- **Float panel** / **Dock panel back** detaches the panel into a window of its
  own, or puts it back. A floating panel can always be docked again. (The
  Results panel's own **↗** button is different: it moves the reader into a
  window, and leaves the panel where it is.)
- **Return to default side** puts the panel back on the side it started on.
  That is all it restores: not its size, and not its place among other
  panels. Panels next to it are left alone.

Some panels add buttons of their own beside the menu. **Results** has
**Report**, which copies the report on screen or exports it to a file in the
format the reader's format box names (greyed when no report is showing, and on
the project table). **Structure Check** has **Check again**, which used to sit
at the bottom of the panel. **Jobs** has **Cancel all**: it asks every running
job that can be cancelled to cancel, and says it *requested* that, because a
job stops when its service stops it and the list shows each one leaving.
Cancelling discards the work in progress; a job that can keep what it has so
far has its own **Finish now** button, which this does not use. It asks first
when more than one job is running, and is greyed when none can be cancelled.

("Compute" rather than "Quantum" because the group holds docking and
alignment too, and neither is quantum chemistry.)

Panels used to share one row of tabs, which could not fit their names —
you saw `Qu...`, `J...`, `B...`. If you are upgrading, your saved panel
layout is reset once so the old arrangement does not come back; your
window size and position are kept.

### Ctrl+Shift+P — type what you want

Press **Ctrl+Shift+P** and start typing. It searches every panel, every
calculator, every computed property and every menu command at once — 142 of
them — so you never have to remember which group a panel is filed under or
which menu holds a command.

It also searches words that are *not* on screen: file formats find the
importer that reads them (`cif`, `sdf`, `xyz`, `mmcif`, `pdb`), and a
calculator's own tags find it by subject, so `toxicity` reaches ADMET and
`screening` reaches Virtual Screening. A **computed property** cannot be
run — the whole batch is computed when you select a molecule — so choosing
one opens Results and narrows it to that value instead, which is the useful
answer to "where is ESOL?".

Type initials: `qc` finds Quantum Chemistry, `sck` finds Structure Check.
Arrow keys move the selection without leaving the box, and Enter runs it.

Each row says where it came from, because a name alone is ambiguous —
"Geometry" is a panel, a calculator and a menu item.

**Ctrl+Shift+F** is the companion: it opens the Atom Inspector with the
cursor already in its filter box.

### Giving a picture more room

Some panels show a picture rather than a number — the 3D Alignment
overlay, the IR and NMR spectra, the ESP surfaces, the correlation maps.
A right-hand panel is a column, and once a settings box and a results
table are stacked above one of those pictures there is very little height
left for it.

Any of them carries a small **↗** button in its own header row (Results
keeps it in its title bar instead, so it costs no height). Press it
and the picture moves into its own resizable window, which you can
maximise or drag onto a second monitor. **Return to panel** puts it back;
so does closing the window.

Three things worth knowing:

- **The view moves; it is not copied.** Whatever you had set up — the
  angle you rotated a structure to, the style you chose, what is loaded —
  comes with it, and comes back unchanged. There is only ever one of it.
- **The panel's own controls stay in the panel.** The 3D Alignment
  panel's *Style* box, for instance, stays in the dock and goes on
  driving the picture in its window. That is deliberate: one control for
  one setting, rather than two that can disagree.
- **It stays open while you work elsewhere.** Switching to another panel,
  another tab, or hiding the dock entirely leaves the window where it is.
  Only starting a new calculation brings it home, because at that point
  what it is showing is out of date.

This is not the same as the panel's own **float** button in its title
bar, which detaches the *whole* panel — settings, tables and all. Use
float when you want two panels side by side; use ↗ when the picture is
the thing that needs the room.

<!-- help:properties -->
## Properties

The Properties panel is where a calculation is **started**, and the
[Results](#results) panel is where one is **read**. It has **22 collapsible
categories** covering **63 registered calculators**; Identity is open by
default. **Expand all** and **Collapse all** under the Find box open or fold
every category and every workflow section that currently lives in Properties.
They change only which headings are open: they do not run anything, and they
do not change ticks or Find.

Each calculator gets a row: a tick box that adds it to a batch run, a
**button** labelled with its name and a trailing `…`, and a **status chip**
saying where it stands — `Not run`, `Running…`, `✓ Ready`, `! Stale`,
`✕ Failed`, `○ Not applicable`, `△ Needs input` or `△ Needs setup`. **Not
applicable** means the method does not cover this molecule (permanent, not a
fault); **Needs input** means it does, and wants a value only you can supply —
the result names which, with units (Detonation wants a loading density and a
condensed-phase enthalpy of formation); **Needs setup** means it wants
something configured on this machine, such as a sidecar under Tools > External
Tools. Pressing the chip opens that result in Results — except for those two
states, which say what you have to *do* and so take you there: **Needs input**
opens the calculator's settings with the missing values named above the form
and the cursor on the first (nothing runs until you press OK), and **Needs
setup** opens Settings > External Tools on the tab that sets that calculator up.
Hover the chip to see what it needs before you press it.

**Before you run anything**, a row can already tell you whether the structure on
screen is one that calculator takes, and it stays right as you edit: the chip
reads `Can run` (the structure is inside what the method covers), `△ With
limits` (it will run, and the tooltip names the limit) or `○ Not applicable`
(it will refuse, and the tooltip says why). A calculator that has no way to
know yet still reads `Not run`; `Can run` is about the drawn structure only and
does not say a tool is set up or that the answer will be accurate. The check
is the calculator's own refusal test, takes a few milliseconds once each time
the drawing settles, and can be switched off in Settings > Recalculation.

Calculators that are run from **another panel** — the ORCA jobs (single point,
optimisation, frequencies, NMR, coupling, Delta-SCF, LED), Hardness/Softness
and Vina docking — have a row in Properties too, under **Quantum Chemistry**,
**Lewis Acid/Base** and **Docking**. It is a button, not a launcher: it has no
tick box and no status chip, it is labelled with the panel it opens ("Single
Point Energy > Quantum Chemistry panel", with a `✓`, `△` or `○` before the name
when it can already say whether the drawn structure is in scope), and pressing it shows that panel with
the calculation already chosen. Nothing runs until you press Run there, because
those jobs take a charge, a multiplicity and a method, and "Run selected" never
includes them.

Scalar descriptors still compute eagerly — the whole batch finishes in well
under a millisecond, so there is no waiting and no lazy-loading complexity —
and they are read in Results as a single **Molecular Properties** entry
where each keeps its own units, provenance and state. The command palette
can put one in front of you: choosing a computed property opens Results and
narrows it to that value.

That ellipsis is a promise and it is kept: every one of them opens a
**settings dialog built from the calculator's own parameter list** (pH, decimal places, a SMARTS string, whatever that
calculator declares), and then a **Calculator Inspector** showing:

- the overall molecular value, where summing one is meaningful
- a 2D depiction coloured by the per-atom values, with numbers on the atoms
- the same colouring on the 3D structure, optionally painted onto a surface
- a **table of every value**, one row per atom, that sorts and filters; click a
  row and that atom is highlighted in both pictures

The colour scale is computed once and drives both panes, so the 2D and 3D
views always agree. In 2D, numbers are printed on heavy atoms and on hydrogens
bonded to N, O or S; in 3D, on heavy atoms only, with the molecule turned to
face you. Every other value is in the table, and appears when you **hover**
over an atom in the 3D view. The panes and the table can be resized by
dragging the dividers between them, and the Inspector can be maximised.

**Inspectors do not block anything, and you can have several open.** Run the
same calculator with two methods and each result opens its own Inspector, titled
with the calculator and the method, so the two can stand side by side. Asking
again for a result whose Inspector is already open brings that window forward
rather than opening a copy; running it again makes a new result, and so a new
window. Each Inspector holds a web view, so the number open at once is capped,
and past the cap you are told to close one first.

**Comparing two methods.** Run a second method on the same structure (Partial
Charge (3D) with a different model, say) and open either result's Inspector:
**Compare with…** lists the other results it can honestly be set beside, and
opens one table with a row per atom, a column per method, a **Spread** (largest
minus smallest, shaded so the atoms the methods disagree about stand out) and,
for each later method, its **difference from the first**, which is the reference.
Click a heading to sort; **Copy** puts the table on the clipboard as text.

Only results that describe the *same atoms* are offered: the same molecule,
the same drawing (edit the structure and the earlier runs drop out — run the
methods again), the same input (a drawing and a 3D conformer have different
atoms), the same protonation state and the same units. Anything else is not
listed, and if you ask for one anyway the window says which of those it is.
The application keeps one result per calculator per structure in its store, so
the comparison is drawn from a short list the Properties panel keeps of what
each method produced since you selected the molecule; it is not saved with the
project.

When a result was computed on a structure other than the one you drew, the
Inspector shows that structure. Partial Charge (3D) with **pH-dependent**
ticked is the case: both pictures show the dominant ionization state at that
pH, so a protonated amine is drawn as N⁺ with its extra hydrogen.

### Reading a result: what the colours mean

Every result in the panel is one of four things, and the colour and the
symbol always agree — so the meaning survives colour-blindness, a
screenshot, and a copy-paste into plain text.

| | Meaning |
|---|---|
| plain grey | **Information.** A value. Molecular weight, an elemental composition, a Szeged index, a Lewis role. Most results are this. |
| ✓ green | **Checked, nothing flagged.** Only an alert catalog says this — PAINS, BRENK, mutagenicity, hERG. A report with nothing to say does not clear your molecule of anything, and says "Nothing to report." instead. |
| △ amber | **It worked, and you should look.** A catalog matched, or a regulatory screen found something. |
| ✕ red | **It failed, or the structure is invalid** — and the message says why, e.g. a 3D-only calculation on a structure with no conformer. |

Right-click anywhere in the panel for **Copy all properties**, or select
any single value with the mouse. The copied text keeps the headings and
drops the symbols.

Most calculators now report a **list of named values** rather than one run-on
line — each with its own units, and its caveats attached to the number they
qualify rather than three rows below it. Press **Details…** beside any of them
for the full report: every value, its source and basis, the evidence behind it,
and Copy/Export in Markdown, plain text, JSON or CSV.

**Details… opens one window per molecule, not one per calculator.** It holds
everything computed for that structure, opened on the calculator whose button
you pressed; run a second calculator and its values arrive in the window that
is already open. The **Showing:** box narrows to one producer or back to all of
them, and the search box matches a producing calculator as well as a value, so
"lewis" finds everything Lewis Sites said. It is not modal — you can leave it
open and keep working, which is the whole point of a window that accumulates.

**Every kind of result reaches that window now, not just the ones that are a
list of values.** Half the calculators here answer with something else — a
per-atom table, a curve, a spectrum, a set of structures, a trajectory — and
those used to be reachable only from the row that produced them. They appear
as reader entries with the few numbers worth seeing beside the name: how many
values, the range they span, the molecular total *if the calculator declared
one*, and which atoms it is keyed to. Each says **"This is a summary of the
result, not the result"** and opens the proper viewer for the whole thing.

A summary never adds up a column to invent a total. If a calculator does not
declare one, no total is shown — a per-atom LogP contribution has a molecular
LogP and a per-atom eccentricity has no molecular anything, and only the
calculator knows which it is.

**A summary opens the real thing.** Any result that arrives as a summary
carries a button naming the viewer that owns it — *Open in Calculator
Inspector*, *Open in NMR view*, *Open in IR view* — which shows every value
rather than the few beside the name. A result that already IS the whole
thing, and the *All
results* view, offer no such button: there is nothing more to open, and no one
viewer owns several producers at once. If the result is no longer held —
you changed molecule, or its results were cleared — the status bar says so
instead of the button quietly doing nothing.

**And there is a second search box, above the list.** With everything run,
that list is 60 results across 20 sections, so the box at the top narrows
*which* result you are reading and the box below the list narrows the *values*
inside the one you chose. Two different questions, so two different boxes.

The top one matches a result's name **and the section it sits under**, so
typing "solubility" finds everything filed there whatever each one is called,
and "regulatory" finds the hERG and PAINS entries that are named after
neither. Sections left with nothing in them disappear rather than sitting
there empty. It hides rows only — nothing is computed, discarded or re-run —
and **the result you are currently reading always stays in the list**, even
when it does not match what you typed, so filtering can never swap out what is
on screen. Both boxes are remembered per molecule, separately.

**A "Visualizations" list says what each result can show you.** A result may
carry a chart, a 2D structure with sites marked on it, or something drawn on a
3D model — a dipole vector, a steric cone, the principal axes — and the list
names each one with its type. A chart or a depiction is drawn a few rows below
and says so; a 3D overlay opens in its own window, because a 3D view does not
belong inside a scrolling list of values.

That window is no longer modal and no longer a detour. **Geometry and Dipole
Moment used to bypass this reader entirely** — pressing *Details…* on either
opened a separate window that blocked the rest of the application until you
closed it, so you could not run another calculator while looking at it. Both
now arrive in the reader like every other result, with their picture offered
from the list.

A result computed for an older version of the structure keeps its values and
**refuses its picture**, saying which version it was computed for and why
drawing it now would point at the wrong atoms.

That box is **grouped into the same sections as the panel behind it, in the same
order**, with **Molecular Properties** — the descriptors computed for every
molecule, whether you asked or not — above them. A section appears only once
something in it has been computed, so the list is as short as your session is.
It used to follow whichever calculation finished first, which meant the same six
results could come back in a different order every time and a seventh landing
while you read moved everything below it.

A result computed for an earlier version of the structure is **marked stale and
kept** — in that box, in the heading and in a line above the values. Re-run the
calculator to refresh it. A stale answer and a missing one are different things,
and silently serving one looks exactly like silently discarding it.

**The window remembers where you were reading, per molecule.** Close it and
reopen it and you get back the report you had chosen and the filter you had
typed — including when that report has since gone stale, because a stale result
is a record of what was computed and jumping away from it would discard it in
the one place you were looking. It falls back to *All results* only when the
report genuinely is not there any more, and it keeps your filter when it does.

A *shape*-valued result is the exception and still opens on its own 3D model,
as described under **Some results draw themselves on a 3D model** above.

The **Regulatory Screen** now says what it did *not* check. A molecule with no
matches lists every domain for which no ruleset is loaded, because "no matches"
without its scope is the silence that reads as reassurance.

### Working on a generated structure — **Send to 2D Editor**

**Stereoisomers**, **Tautomers**, **Resonance Forms** and **Markush
Enumeration** return a *set* of structures rather than a number. In the
Results panel those read **Send to 2D Editor...** rather than the usual
"Open in Calculator Inspector" — the ellipsis because it asks which one.
Pressing it gives a grid of depictions; click a cell to pick it, then
**Send to 2D Editor**.

The row cannot offer it without the ellipsis, and that is deliberate: the
summary is a count, not a list, so there is no structure picked yet. A
hundred-member library rendered as rows is the wall the reader exists to
avoid.

**It adds, it does not replace.** A tautomer or an isomer is a different
compound, not a different arrangement of the one you have — so the new
structure joins the project under the generator's own label ("Isomer 2",
"Tautomer 3"), your original stays exactly as it is, and you can compare
them. Ctrl+Z removes it again.

That is the opposite of **Use in 2D Editor** in the 3D viewer, which
replaces your drawing's coordinates with a conformer's: same molecule,
different geometry.

### Running several calculators at once

Tick the box beside any calculator you want and press **Run selected**. The selection spans categories, so you can tick something from
Charge and something from Topology and run both together — they were
already running on a thread pool, so this is genuinely concurrent rather
than a queue.

Batch runs use each calculator's **declared defaults and open no dialogs**,
because answering six settings dialogs to avoid six clicks is not a saving.
No inspector windows open either. Press the calculator's own button when
you need non-default settings.

A calculator that has **no usable default** — Detonation, which needs a loading
density and an enthalpy of formation only you can give, or an alignment that
needs a reference structure — is **skipped, and the status line says so**,
naming what it wants, rather than being run to produce a refusal you did not
ask for. Open it from its own button (or its Needs input chip) to enter the
values.

Each result appears in its own category as a one-line summary
("22 atoms, −0.41 to 0.33 e"); press the calculator's button for the full
per-atom detail. The status line beside the buttons says what is running
and reads **Finished.** when the last one lands.

**A calculator that is working says so on its own row**, whether you
started it from its button or from Run selected: the row reads
*Running…* until the result lands. Some of them take real time — the
ADMET model is about six seconds — and before this the panel showed
nothing at all for that whole stretch, then the result and its window
arrived together. It reads as a slow dialog and is not one.

### Running every method of one calculator

Partial Charge (3D) is the calculator that offers a **family of methods**
(six charge models). **Run selected** and **Fill table** still run only the
method currently chosen in that calculator’s settings — they never expand
the family, and Quantum jobs stay off those buttons.

To run the complete family, open **Partial Charge (3D)** from its own
button and press **Run all methods**. The dialog lists the six labels, in
the order the calculator declares them (the two Ionescu parameterisations
are separate), and warns that some models may refuse this structure. There
is no way to cancel the rest of the queue after it starts. Confirming
closes the dialog and runs each method in sequence on the molecule that was
selected at confirm, using one captured geometry and the other settings
from that dialog. Switching molecule hides the progress for the new
selection; it does not stop or redirect the queue. Each method is kept as
its own history row under that calculator.

### Choosing some of the always-on properties

With **Run on** set to more than one molecule, **Include always-on properties** and
**Include structural alerts** each have a **Choose...** button. Without one, the box means
all of them. With it you can pick just logP and TPSA, or just PAINS: the list is grouped,
has a filter box, and **All shown** / **None shown** act on what the filter is showing. The
box then says how many are included ("2 of 41"). Presets saved while a choice is made keep
it.

**Tick all shown** (in Presets) ticks every calculator Find is showing, and right-clicking
a calculator offers **Tick / Untick every calculator in this section**.

**Details...** in the Results project table opens one molecule's results. If it is a
molecule the table left out, or one whose structure changed since, it first computes the
table's calculators for that molecule, with the same settings, and the project table keeps
its rows.

### The hydrogen-bond sites

**Hydrogen-Bond Sites** (Topology) lists every atom that can donate or accept a hydrogen bond, by
the same definitions the **H-Bond Donors** and **H-Bond Acceptors** properties count, so the two
agree. An NH2 is one donor atom; it says which atoms CAN take part, not how strongly. Tick **Take
major microspecies** and give a pH to see the table for the dominant ionised form, with each atom
whose role changes marked: a carboxylic acid's hydroxyl donates as drawn and not at pH 7.4, where its
carboxylate oxygen accepts.

### The torsion table and the ionisable sites

**Torsion Table** (Geometry) lists every rotatable bond of the conformer on screen with the
dihedral about it, so "flexible" can be read bond by bond rather than as a count. The bonds are
the ones the **Rotatable Bonds** property counts. Each row names its four atoms by the numbers on
the canvas and says it is one conformer, not a scan: another conformer has other angles. It needs
a 3D conformer.

**Ionisable Sites** (pKa) lists each ionisable centre the pKa predictor finds, says whether it is
an acid or a base, and gives how much of it is charged at the pH you choose (7.4 by default), with
the range the model's own spread allows. Each site is judged alone, so a molecule with several
sites is not described exactly by the percentages; **Major Microspecies** gives the whole
molecule's dominant form. It needs the pKa predictor configured, like pKa itself.

### Running by goal

If you know the question and not the section, use **Tools > Run Calculators by Goal...**
(or **Run by goal...** in Properties). Pick what you want to know (its charge, its
solubility, its shape, whether it is drug-like) and the wizard names the ordinary
calculators that answer it. What you press next is four different actions, not one
**Run**:

| Action | What happens |
|---|---|
| **Run recommended** | Runs the goal's recommended registry calculators now, on this molecule, the whole project, or the molecules you choose, as the **Run on** box says. Ordinary calculators only; it does not request Quantum. |
| **Customise…** then **Run** | Runs the ordinary calculators you left ticked. A Quantum action you also picked is staged on the Quantum Chemistry panel for the wizard's one molecule, then started there (prepare and cost as if you had pressed **Run** on the panel). Charge, solvent, and conformer stay the panel's settings for that molecule. Quantum-only (no ticks) still starts. |
| **Customise…** then **Apply to Properties** | Copies those ticks and their settings into Properties and closes the wizard. **Nothing runs.** A Quantum radio is staged only. Press **Run selected** or **Fill table** when you are ready, or **Run** on the Quantum Chemistry panel. |
| A **Quantum** radio | Names the calculation and engine on the Quantum Chemistry panel. **Apply** stages it without starting. Customise **Run** stages then starts on this molecule through that panel's prepare and cost path. |

**Apply to Properties** is not another Run button. Use it when you want the
goal's checklist in Properties so you can inspect or change it first.

A Quantum radio applies to the wizard **Run on** box **This molecule** when
one molecule is selected. Properties **Run on** is ignored, so the panel can
sit on all molecules while the wizard still targets this one. Charge, solvent,
and conformer remain Quantum Chemistry panel settings of that molecule; the
wizard does not add those controls. A project-wide or chosen-molecule wizard
scope is refused: Quantum is not a batch.

Each group heading in Properties has its own **Run recommended** button for
the same ordinary set. **Run recommended** and **Customise… → Run** do not
change your Properties ticks or presets. **Apply to Properties** does change
the ticks: that is the point. A molecule with no structure yet is left out
and the status line says so. Ordinary results for several molecules appear
in the **Project table** dock (Analyze), the same place **Run selected**
fills when **Run on** is more than this molecule.

### Categories worth knowing about

| Category | What's in it |
|---|---|
| Physicochemical | MW, logP, TPSA, HBD/HBA, rotatable bonds |
| Energetic Materials | oxygen balance on both published conventions — burning carbon to CO₂ and to CO, which are different quantities for the same substance and can disagree in sign — and Kamlet–Jacobs detonation pressure and velocity, which require a measured loading density and enthalpy of formation and refuse without them. Kamlet–Jacobs is C/H/N/O only; oxygen balance also takes sulfur, the halogens chlorine, fluorine and iodine, boron, silicon, phosphorus and twenty-one metals (iron and copper at the oxide of their drawn charge) on the CO₂ basis, naming the product it assumed for each |
| Aromaticity | HOMA per ring, from Krygowski's reference bond lengths: 1 is a ring whose bonds all sit at the optimal length, 0 is the reference Kekulé structure, and there is no lower bound — a saturated or bond-alternating ring goes negative. Also Bird's index, which converts each bond length to a Gordy bond order and measures how UNIFORM those orders are rather than how close the lengths are to one ideal — reported as I5 or I6 because the paper says values for different ring sizes are not comparable. Both need a 3D conformer and refuse a drawing, because a 2D layout gives every bond about the same length whatever its order |
| Thermophysical | Joback group contributions: normal boiling and freezing points, the three critical constants, enthalpy and Gibbs energy of formation, ideal-gas heat capacity, enthalpies of vaporization and fusion, and liquid viscosity — refused with the atom named when a structure carries a group the method has no contribution for. A separate Stein–Brown calculator estimates the normal boiling point only, on 85 groups that include a ring tertiary amine and sulfoxide; it is not Joback and does not fill Joback’s other properties |
| Solubility | ESOL solubility, the Low/Moderate/High category, solubility at a chosen pH, the pH–solubility curve, a BCS high-solubility screening estimate, solubility in 91 non-aqueous solvents, and Gutmann donor and acceptor numbers for the chosen solvent where they were measured. Also the three Hansen partial solubility parameters and their Hildebrand total by Stefanis-Panayiotou group contribution, which says which of the paper's two parameter sets produced each value |
| Identity | formula, exact mass, nominal mass, elemental composition, InChI/InChIKey, and the molecular ion's isotope pattern drawn beside the percentages. A separate **Mass Spectrum** calculator carries the ionisation modes — eight ions from `[M]+•` to `[M+Cl]⁻`, unit or exact resolution, and a minimum intensity |
| Naming | IUPAC name with its source and exactness label |
| Charge | Gasteiger partial charges, charges at a chosen pH by Gasteiger or MMFF94, and **3D charges by EEM** (Bultinck 2002, H, C, N, O and F) **or QEq** (Rappé–Goddard 1991, λ = ½, its 16 Table I elements) **or Ionescu's EEM** (2013, Mulliken at 6-31G\* or 6-31G\*\*, for H, C, N, O, S and Ca; validated on protein fragments only, so every result says it is an extrapolation, and a sulfur bonded to oxygen is refused) on the stored conformer: they change with the geometry and need a conformer whose hydrogens are atoms. QEq refuses a molecule whose iteration does not settle or whose solution reaches a charge bound, and a silicon result notes that it disagrees with the 1991 paper's SiH₄ value. The conformer's net charge is spread over the molecule, so no atom keeps its drawn formal charge, and no protonation is applied |
| Lipophilicity | logP per-atom contributions, and pH-dependent logD with its curve |
| Topology | Wiener, Randić, Balaban, Platt, Szeged, Harary, per-atom eccentricity, and the Cao–Liu TSEI projection — how much of each atom's approach the rest of the molecule screens |
| Geometry (3D) | radius of gyration, molecular radii, projection area, MMFF94/UFF/Dreiding energies, 3D alignment, molecular dynamics and intramolecular contacts |
| Surface Area | SASA (total and per-atom), vdW surface, molecular volume, and Griffin's HLB for polyoxyethylene nonionic surfactants |
| Structure Generators | stereoisomers, tautomers, resonance forms, conformers |
| Quantum (Hückel) | orbital energies, π densities, HOMO/LUMO and the gap |
| Electronic Properties | polarizability by three methods — an additive atomic scheme and Miller's ahc and ahp — plus per-atom polarizability, orbital electronegativity in either the sigma or the pi component, and molar refractivity |
| Lewis acid/base | donor and acceptor sites with the role and strength of each, and whether a chosen pair forms an adduct — with every applicable line of evidence side by side rather than one score |
| Stereochemistry | CIP descriptors and the stereocentres they label |
| Medicinal Chemistry | Lipinski, Veber, Ghose, Egan, Pfizer 3/75, GSK 4/400, Rule of Three, QED, PAINS |
| ADMET / Regulatory | BRENK alerts, BBB, bioavailability, hERG risk factors, ML predictions if the sidecar is installed, and the regulatory ruleset screen |
| pKa | ionizable groups, and numeric pKa if the sidecar is installed |
| Substructure Search | match your own SMARTS, or browse the built-in validated patterns |
| NMR | the instant empirical shift estimate — *not* the ORCA calculation |

Predictions are labelled `empirical` or `ab_initio` where there is a basis
to state one — worth reading, because the NMR row in this panel is the
instant estimate, and real ab initio NMR lives in the Quantum Chemistry
panel.

**Two protonation models, and the results say where they part.** Charges at
a chosen pH are computed on the dominant form Dimorphite-DL picks; logD uses
pkasolver's numeric pKa values. With the pkasolver sidecar installed, both
results carry an *ionization-model cross-check*: any atom where the two
models give a different protonation state at that pH is named, with the pKa
and how far the pH is from it, as a Finding on the charges and as a note on
logD. It is a comparison between two models, not a correction — no number
changes, and neither model is treated as right. The first time a structure
asks pkasolver takes a few seconds; after that, for the rest of the session,
its answer is reused by every calculator that needs it.

### Structural annotation

Four calculators answer "how is this molecule organised?" rather than
"what number does it have", and all four render as per-atom colouring in
the Calculator Inspector:

| Calculator | What it colours |
|---|---|
| `ring_systems` | each ring system as one colour, with fused, bridged and spiro atoms distinguished |
| `stereocenters` | R and S in fixed distinct colours, with unassigned centres in grey |
| `functional_groups` | each detected group by type, labelled at its anchor atom |
| `locants` | the IUPAC locant on each atom, coloured by where the number came from |

These are **categorical, not continuous**, and the Inspector knows the
difference: it does not print a total for them, because summing category
ids produces a number that looks like a measurement and is not one.

### What the number at the top of the Inspector means

The headline is the **molecule's** value for the property, and the
calculator that produced it is what says so. It is never worked out by
adding up the atoms on screen, and for several calculators those two are
genuinely different numbers.

LogP is the clearest case. Crippen's method gives every atom an
increment, **hydrogens included** — but a structure drawn in the editor
keeps its hydrogens implicit, so they have no atom to carry theirs. Add
up the twenty-one labels on an aspirin-sized molecule and you get 0.86;
its LogP is 3.62. Both are right, and the Inspector says so directly:

> **LogP (Crippen): 3.624**
> 21 heavy-atom contributions sum to 0.86 - the balance (+2.77) is on
> implicit hydrogens.

The **Hydrogens** option on LogP Contribution and Molar Refractivity
Contribution decides where those increments go:

| Setting | What you see |
|---|---|
| **Heavy atoms only** (default) | the contribution of each atom as drawn; the labels will not sum to the total |
| **Increment of Hs** | each heavy atom also carries its implicit hydrogens', so the same atoms now sum to the total |
| **Explicit hydrogens** | every hydrogen is drawn with its own contribution |

They are three views of one calculation — the LogP itself is identical in
all three. "Increment of Hs" is the same option, under the same name, that
Partial Charge has always offered.

A calculator whose per-atom values have **no** meaningful molecular total
shows no headline at all. Eccentricity is one: it is the distance from an
atom to the furthest other atom, and adding thirteen of those together is
arithmetic rather than chemistry. The graph-level answers — radius and
diameter — are in Topology Analysis instead.

`locants` is the one with a real coverage caveat, and it states it rather
than rendering blank. Roughly half of all molecules name to a form that
carries no atom indices at all, and for those the locants come from ring
templates instead of from the name — so an empty or partial result is a
property of the naming path, not a failure.

---

<!-- help:results -->
## Results

Everything computed for the selected molecule, in one place, kept as
results arrive. Properties is where you *start* an ordinary calculation;
Results is where you *read* one. Nothing you do in Results starts a job.

It **follows the selection**. Choose another molecule and Results shows
that molecule's results; come back and it returns to whatever you were
reading, including the search text you had typed. Nothing is recomputed by
looking.

### Where calculations start and where their results go

Four surfaces, two ways to run:

| Surface | Role |
|---|---|
| **Properties** | Ordinary registry calculators: ticks, settings, presets, **Run selected**, and goals. |
| **Project table** | The project-wide results matrix (molecules as rows, computed outputs as columns). **Fill table** asks Properties to run its current plan; the table then shows the output. It does not have its own calculator ticks. |
| **Quantum Chemistry** | Engine, charge, multiplicity, geometry. A goal radio *stages* this panel; **Run** here is what starts the job. |
| **Results** | Reader for the *selected* molecule. Its **Project table** control opens the Project table dock; Results does not contain a second table. |

Ordinary calculators run from Properties (or from Fill table using that same
plan). Quantum jobs run from the Quantum Chemistry panel after you inspect
the staged request.

### What this reader keeps

Results shows three kinds of record for the selected molecule:

- the **fresh retained answer** for each result type and calculation
  input (a drawing versus a 3D geometry) — what Properties will replay
  for the current structure;
- a **property-execution history**: each ordinary Run click is kept with
  its method/model and settings, including a second click of the same
  method, a failed run, and runs whose structure no longer
  matches (those rows are labelled *historical*). Always-on molecular
  properties and alerts stay current-value rows only — they are not
  listed as executions;
- **Quantum Chemistry jobs** by `run_id`: engine, method/basis, charge,
  multiplicity, and status, listed here as well as on the Quantum panel.

A result that exists only in the retained cache (a project opened from
before execution history, or an always-on descriptor) has no history id
and no **Delete from history…**. It is the current value until you run
that calculator again.

A small number of calculators also keep an earlier *algorithm version*
as a separately labelled result (Geometry Analysis, surface area, steric
analysis, interaction analysis, fragment counts). That is not the same
thing as the method/model history (EEM versus QEq).

Settings can cap how many *historical* property runs are kept per molecule
(runs whose drawing or geometry no longer matches). 0, the default, is no
limit. Runs that still match this structure, and Quantum jobs, are not
limited there. The in-memory cache of recent versions is a separate
setting.

When you save the project, the fresh cache omits ordinary results that
no longer match the current drawing or geometry. Property executions and
finished Quantum jobs are written anyway. **Delete from history…** on a
Results report removes that execution or Quantum run after a
confirmation. It does not rerun anything, does not edit automatic
calculation bundles, and does not empty the Quantum engine's reusable
cache. Deleting a Quantum run does withdraw the Results cache numbers
that job projected. Optimized geometries already on the molecule stay.

**Compare with…** on a history row lists other ordinary runs and Quantum
jobs together, labelled Property or Quantum. Pairs that are not the
same quantity, input type, or (for per-atom work) the same molecule and
structure are refused. Two ordinary runs that are compatible still open
as a two-column table with a Δ from the first (reference) run. Two
Quantum jobs of the same calculation type may be compared across
programs when they share a family quantity. SCF energies in Hartree may
be compared across different conformer geometries when the molecular
structure, method, basis, charge, multiplicity, and solvent match; that
Δ is an electronic-energy difference, not a free-energy difference.
HOMO/LUMO in eV may be compared on the same molecule and electronic
state, including from optimizations and frequency jobs. QC dipoles in Debye may be compared across different conformer geometries
when molecular identity, method, basis, charge, multiplicity, and
solvent match. Neutral rows use the stored engine magnitude. Charged
jobs of the same submitted charge are tabulated as **Dipole (COM)**
using a centre-of-mass referenced magnitude; the stored Quantum result
is still the engine's unmodified number. A charged Cartesian-origin
vector that cannot be referenced is omitted from Compare. Enthalpy and Gibbs free energy in Hartree from frequency
jobs still require the same geometry as well as that model. ORCA's
entropy term and xtb's zero-point energy are engine-specific frequency
rows and also need matching model and geometry.

Columns name the program and method; ORCA and Psi4 are not treated as one
method. NMR still uses the per-atom shift table. An ordinary Gasteiger
Dipole Moment magnitude versus this-run QC Debye magnitude is the one
approved mixed pair. That Δ is arithmetic, not a charge-model error at
identical geometry: the ordinary number is that execution's geometry,
a single-point QC number is the submitted geometry, and an
optimization or frequency job uses the optimized geometry. EEM, QEq,
and charged species are not compared. Other ordinary-versus-Quantum
pairs still have no approved shared quantity. Cross-molecule compare
is allowed for that mixed dipole scalar, and for other scalars only
when the allowlist says so.

### Showing

The **Showing** list holds every result this molecule has, grouped under
the same section headings the Properties panel uses, so a calculator's
answer is filed where its button is. Section headings are shown in bold
and cannot be selected — they name a group rather than being an entry in
it. When more than one method has been run for a quantity (or a
historical execution is listed), those methods sit in a collapsible
group under the section. Historical-only groups start collapsed. **All
results** shows every producer's facts at once and is what the panel
opens on.

With everything run, that list is around sixty entries across twenty
sections, which is why there are two search boxes and not one:

- the box **above** the list narrows *which result* you are looking at, by
  name or by section — so `solubility` finds everything filed there
  whatever each entry is called;
- the box **below** it narrows *the values inside* the result you have
  chosen.

They answer different questions, so neither one can stand in for the
other. Filtering the list never changes what you are currently reading:
the entry in view stays in the list whether or not it matches.

### Hovering a value

Each row answers two different questions, and they are on two different
halves of it:

- hover the **name** and you get what the quantity IS — a definition plus
  the qualifier that matters most, such as the unit, the range, or the
  thing it is easy to read it as and should not be. The forty-one
  always-on **Molecular Properties** all carry one.
- hover the **value** and you get where it came FROM — the producer, the
  basis (deterministic or heuristic), and any evidence or limitations the
  calculator declared.

A value with nothing written about its meaning shows its provenance on both
halves rather than nothing on one. For a calculator's own facts that is
usually the whole answer anyway.

### Summaries, and opening the whole thing

Not every calculator produces a list of facts. A per-atom dataset, a curve,
a spectrum, a set of structures and a trajectory each arrive here as a
**summary** — a count, a range, and whatever total the calculator itself
declared. Nothing is summed on your behalf: a total appears only where the
producer stated one, because adding up per-atom values is meaningful for
some properties and meaningless for others.

Where the whole result lives in a viewer of its own, a button beside the
Showing list opens it there and says which viewer it is. It computes
nothing and re-runs nothing.

### Visualizations

A result may declare pictures as well as values, and they are listed
together with what each one *is*:

- **Chart** — a plot of numbers, drawn in the report above its facts.
- **2D depiction** — the structure as drawn, with atoms marked on it, also
  drawn above the facts.
- **3D overlay** — a vector, a cone or a set of axes drawn on a conformer.
  This opens in its own window rather than inline, because it needs a 3D
  view and a fact list is the wrong shape for one. A Quantum history dipole
  overlay uses that job's submitted or optimized geometry, not the
  molecule's current stored conformer.

The first two say *shown below* rather than offering a button, because
they are already on screen a few rows down, below this list.

### Stale results

A result computed for an earlier version of the structure is **marked, not
discarded** — its entry reads *(stale)* and a line above the facts says so.
The values stay readable, because a record of what was computed is still a
record. What refuses is any picture tied to atom numbering: a depiction or
an overlay describes the structure as it was, so drawing it on the current
one would point at the wrong atoms. It says that instead of drawing.

Re-run the calculator to refresh it.

### Seeing it beside Properties

Picked from the rail, Results takes the column in place of Properties. To
read results while you start more calculations, either drag Results beside,
above or below Properties — a panel you place like that stays on screen,
see [Finding your way around](#finding-your-way-around) — or use the **↗** button in the Results title bar, beside
**?**, float and close, to move Results into its own window. The panel and the window are the same view, so
your position, filter and scroll travel with it. Closing that window, or
pressing its **Return to panel** button, puts it back.

**In a narrow or short panel the facts come first.** The list of result
names above the report and the explanatory note below it fold to three
lines with **More** / **Less** beside them, and shrink to one line when the
panel is short, so the rows you are reading are the last thing to be
squeezed. In a narrow panel the fact filter moves onto its own row instead
of shrinking to nothing; in a wide one the result filter shares the
**Showing** row. In a short panel — Results docked across the top, say — the
spacing around the rows tightens too, so even a very short panel keeps a few
fact rows. Nothing is cut from **Copy report**.

### Units

A result that states its values in more than one unit shows a **Units** box
beside the fact filter — Solubility offers log mol/L, mg/mL and mol/L. Every
unit was computed when the calculator ran, so switching runs nothing: the
chart, the rows, **Copy report** and a saved picture all change together,
and the panel remembers the unit you chose for each result.

The box appears only when the result's units hold together. A result saved
before units could be switched has none and stays in the unit it was
computed in; one whose units disagree with each other (a chart sampled at
different pH values in one unit than another, say) is shown in its default
unit, and the line under the facts says why the box is missing.

### Reading a curve

Hover a curve to read it: a line marks the sampled point nearest the
pointer and the values there are shown in the corner, with their units. A
reading is always a point the calculation actually produced — between two
samples you get the nearer one (the lower, if exactly halfway), and past
either end you get the end sample. **Click** to keep the reading while you
move away; click it again to let it go.

**LogD** is the case this was built for: its curve includes the pH you
asked for as one of its samples, so the reading kept there is the same
number as the *LogD at pH* row.

---

<!-- help:atom-inspector -->
## Atom Inspector

Everything the app knows about **one atom**, gathered in one place. Sixteen
per-atom properties already existed across eight different panels and
dialogs; this is the view that answers "tell me everything about atom 7"
without visiting each of them.

**It never calculates.** Opening it starts nothing and costs nothing — it
shows what has already been computed, gathered as results arrive. An
inspector that launched ORCA when you clicked an atom would be a
calculator launcher, and you would stop trusting it.

**A per-atom value computed for an earlier drawing is not shown.** After an
edit, atom 3 may be a different atom from the one a charge was computed
for, so the inspector holds such values back and names them in the line
above the facts — *computed for an earlier structure; run it again to
inspect atoms*. Undo back to that drawing and they return without anything
being recomputed. Results still lists the old result, marked stale, if you
want to read it.

**NMR shifts from an ORCA run follow the same rule, against the conformer.**
A shift belongs to the 3D conformer it was computed on — or, for a Boltzmann
average, to the whole set of conformers — so generating new conformers
withholds it even though the drawing never changed, and the line says
*computed for an earlier conformer* (or *conformer set*). Run the
calculation again on the new conformers to inspect atoms.

The atom table on the left is the primary navigation and works with no 3D
structure at all, which is the normal state right after drawing something.
Selecting an atom in the 3D viewer, or in the 2D editor, selects its row.

Facts are grouped by **what kind of fact they are** — Identity, Electronic,
Topology, Spectroscopy and so on — not by which calculator produced them,
because four consecutive "Lewis" headings is not how anyone thinks about an
atom. Identity and Electronic are open by default and the rest are
collapsed; there can be well over a hundred facts on a well-studied atom.

Each fact carries its basis and, where one exists, a link to the tool that
owns it — with the parameters filled in, so "open NMR" means "open NMR,
select this nucleus, highlight its peak". The search box filters by text
("ring", "aromatic", "Lewis") once scrolling becomes the bottleneck.

**Copy report** exports the whole thing as Markdown, plain text, JSON or
CSV.

### Bonds and molecules

The **Show** selector switches the same view between three subjects.

**Bond** lists every bond as `C3=O4` and reports its order, aromaticity and
conjugation, which rings it belongs to and whether it is where two are
fused, its measured length, and whether BRICS would cut there — that last
one meaning a known reaction class could *form* the bond, which is a
synthesis statement and not a claim that it is weak. Each end links
straight to that atom's own report.

**You can pick a bond in either viewer.** In the 2D editor, click it — the
selection comes straight through. In the 3D viewer, click its two atoms in
turn: 3Dmol can only report atoms, so two bonded ones is how a bond gets
named there. Clicking an atom that is not bonded to the first simply
starts the pick over.

**A bond length appears only when the coordinates are genuinely 3D.** A 2D
depiction has coordinates too and they are drawing units — every bond in a
layout comes out about the same length whatever its order — so a flat
structure shows no length rather than a fabricated one.

**Molecule** is everything at once: formula, mass and identifiers, the
counts, whatever descriptors have been computed, structural alerts, a
one-line structure-check summary, Lewis character, and which spectra exist.
It needs no selection, so the row list is hidden for it.

Plugins can contribute to all three: a `FactProvider` implements whichever
of the atom, bond and molecule hooks it has something to say through, and
appears alongside the built-in facts without either side knowing about the
other.

---

<!-- help:interactions -->
## Interactions

Two questions about how a structure interacts, one panel.

**Between two molecules** — pick a Lewis acid and a base and get three
independent lines of evidence: a Drago–Wayland enthalpy estimate where both
partners are in the parameter table, whether the HSAB hard/soft pairing is
favourable, and the frontier-orbital gap where a quantum calculation has
run.

**There is deliberately no combined score.** The three answer different
questions and which one is informative depends on the pair — and on the
case the feature was built for they *disagree*: borane and BF₃ against
carbon monoxide come out opposite ways on the orbital gap and the hardness
proxy. Averaging them would have split the difference on a case where one
line is simply right.

**Within one molecule** — the Intramolecular tab finds internal hydrogen
bonds, π-stacking and metal contacts, listing each with what kind it is,
which atoms are involved and how far apart they are.

Finding nothing is a result and says so. If there is no 3D conformer the
panel names *that* as what is missing, rather than reporting no contacts —
a molecule with no geometry has not been checked, which is a different
statement from a molecule with no contacts.

---

<!-- help:docking -->
## Docking

In the **Docking** panel:

1. **Choose a receptor** — from a file, or from the curated library of 49
   targets, which come with binding-site boxes already validated by
   redocking their own crystallographic ligands.
2. **Inspect the structure's contents.** The Contents dialog lists every
   chain with its residue count and type, and lets you untick chains to
   exclude them. This matters more than it looks: a deposit often contains
   a crystallisation chaperone, a second copy of the receptor, or a fusion
   partner, and leaving them in changes the result.
3. **Check the search box.** Choosing a receptor from the library places
   the box on that structure's own annotated site automatically, and the
   panel says which ligand defined it — *"Binding site: 7LD: 24 atoms,
   centre (6.7, 2.2, 54.6), box 16×17×16 Å"*. For a receptor you imported,
   or to box a different site, **Derive from ligand...** lists what is
   bound in the structure and boxes the one you pick. The six coordinates
   stay editable throughout, and a box you type yourself is always the box
   that runs.

   Before each run the panel reports where the box sits relative to the
   annotated site. Docking a long way from it is allowed — blind and
   allosteric docking are real uses — but it is never silent, because
   **a score from a misplaced box looks exactly like a score from a good
   one**. A box containing no receptor atoms at all is refused outright.
4. **Run**, and read the poses: ranked by score, each with a per-pose
   interaction analysis — hydrogen bonds, clashes and the specific receptor
   residues involved, which paint onto the macromolecule viewer.

   The columns carry their definitions as tooltips, because two of them
   are routinely misread:

   - **Vina score (kcal/mol)** — Vina's empirical score. Always negative;
     more negative is a better fit to Vina's scoring function. It is a
     *pose score, not a binding affinity*: not a measured binding free
     energy and not a Kd. Use it to order the poses of one ligand in one
     receptor, or to compare a series of similar ligands docked the same
     way; scores are generally not comparable across different receptors,
     targets or docking protocols. For scale, Trott &
     Olson (2010) report a standard error of 2.85 kcal/mol against
     experimental binding free energies on their own 190-complex set
     ([source:trott_olson2010]), so a gap smaller than that is not a
     meaningful difference — which is worth remembering when several
     ligands come back within a few tenths of each other.
   - **RMSD l.b. / u.b.** — deviation in Å from **pose 1 of the same run**,
     not from any experimental structure, which is why pose 1 always reads
     0.000. The upper bound matches each atom to itself; the lower bound
     allows symmetry-equivalent atoms, so l.b. ≤ u.b. always. A large value
     means a geometrically different pose from pose 1 — it says nothing
     about whether either is correct.

   Under the table the panel also states the result of four **physical
   checks** on every pose, with each row's detail in its tooltip: a ligand
   atom closer to a receptor atom than 0.75 of their van der Waals sum, the
   ligand folded through itself (atoms five or more bonds apart that close),
   an atom outside the search box (1 Å of slack), and a pose that touches no
   receptor atom within 4.5 Å. They catch *impossible* poses, not *wrong*
   ones: a pose that passes all four can still be in the wrong place. Bond
   lengths, angles and ring planarity are not checked, because Vina keeps
   every bond rigid and moves only torsions, and the pose reaches the
   application through a PDBQT file that does not carry them faithfully. This
   is the application's own implementation of the idea in PoseBusters, not
   that package. If the search-box check fails on a pose, the box was too
   small or misplaced.
5. **Optionally, rescore.** *Rescore with* scores every pose a second time
   with a different function after the search, and is **off by default**.
   Vina is documented as strong at finding the right pose and weaker at
   ranking one ligand against another ([source:su2019]), so this replaces
   the number and keeps the geometry.

   **The two columns are on different scales and must never be compared,
   subtracted or averaged.** On one fentanyl pose Vina reports −8.79 and
   Vinardo −5.41 — for the same atoms in the same place, because the
   functions weight their terms differently rather than because one binds
   better. The panel prints that warning under the table rather than
   leaving it in a tooltip.

   Two things that surprise people: choosing **Vina** here does *not*
   reproduce the score column for any pose but the first, because a
   docking run uses one shared unbound reference for all its poses while a
   rescore uses each pose's own; and **nothing re-ranks on the second
   column**. The poses stay ordered by the Vina score, because whether
   Vinardo ranks better on your receptor is not something this application
   has measured. Driven on 5C1M the two disagreed outright — Vina's best
   pose was the worst of the first three by Vinardo.

Prep options (alternate-location filtering, symmetry-copy removal, hydrogen
addition) are shared between the receptor Vina receives and the receptor the
analysis reads back. That is deliberate and load-bearing; see
[ARCHITECTURE.md](ARCHITECTURE.md).

Read [SCIENTIFIC_LIMITATIONS.md](SCIENTIFIC_LIMITATIONS.md#docking) before
drawing conclusions from a score.

---

<!-- help:quantum-chemistry -->
## Quantum chemistry

The **Quantum Chemistry** panel is where an ab initio job is inspected and
started. Properties ticks never include these jobs; **Run selected** and
**Fill table** never start them.

**Staging from a goal.** A Quantum radio in **Run Calculators by Goal…**
selects the calculation type and engine on this panel and stops. Nothing
runs until you press **Run** here. The panel still prepares the input,
refuses what it cannot do, and asks for cost confirmation when that
applies. Staging follows the wizard **Run on** box, not Properties: it
needs **This molecule** and one selected molecule. A project-wide wizard
scope does not become a Quantum batch.

**Engines and what each will run.** ORCA covers the panel's full list,
including NMR and optimisation plus frequencies. Psi4 runs **single points
and geometry optimizations** only. xtb runs single point, optimization, and
optimization plus frequencies. The spectra goal can stage an xtb frequency
job; that is frequencies, not an IR spectrum — the current xtb parser does
not report the intensities in `vibspectrum`. Two engines' numbers are
never mixed under one label. When the output prints one, each engine stores
**this run's** dipole magnitude in Debye (`orca.dipole_moment`,
`psi4.dipole_moment`, `xtb.dipole_moment`). That is not the Properties
**Dipole Moment** from Gasteiger, EEM, or QEq. Neutral QC dipoles can be
compared as a Quantum family row. Charged jobs of the same submitted
charge can be compared as **Dipole (COM)** after the vector is
referenced to that run's centre of mass; Compare does not overwrite
the stored engine Debye. Gasteiger magnitude versus this-run QC
magnitude is the mixed ordinary-versus-Quantum quantity; EEM/QEq and
charged species stay refused there. Whether the dipole is origin-independent
follows the charge the job was submitted with, not the drawing's formal
charge. A charged species remains origin-dependent for the stored engine
number (without rewriting it); Compare's COM row is the recentered one.
When that run also stored a usable vector, Quantum history can open **this
run's** dipole as a 3D overlay on **this run's** submitted or optimized
geometry. That is not the Properties **Dipole Moment** arrow, and it is
not **Show shapes** (those redraw Gasteiger on the displayed conformer).
A charged overlay is drawn only after the vector is referenced to that
geometry's centre of mass, and the arrow's label is that COM magnitude.

**NMR is one job.** Ab initio ¹H and ¹³C are views of that output, not two
calculations. The experimental ¹H lookup in Properties is a different
calculator.

The rest of this page is the panel itself. Pick a calculation type —
single point, geometry optimisation, optimisation + frequencies, NMR, or NMR
with spin-spin coupling — plus charge, multiplicity and a method/basis
string (the presets are editable; anything you type, including dispersion or
solvation keywords, is passed through and is part of the calibration cache
key).

**A second engine, Psi4.** If Psi4 is set up (**Tools ▸ External Tools ▸ Psi4**: Set Up Automatically on Windows, or Locate Installed or Browse, then Test), an **Engine** box
appears above the Calculation list. Psi4 runs **single points and geometry optimizations** only, at B3LYP, PBE0, M062X and HF with a basis such as def2-SVP, def2-TZVP or 6-31G(d); the
calculations it does not run are greyed out, and the solvent box, the conformer average, the TMS and scaling calibrations, the tautomer buttons and Proton affinity (all ORCA's, and each would start an ORCA job) are disabled with a tooltip saying so, and **Configure** opens the Psi4 tab. A Psi4 geometry is labelled **Psi4 optimized** wherever a conformer is
named. Two engines' numbers are never mixed under one label: the name "B3LYP" is a different functional in the two programs (they differ by 37 mEh on water), which the Psi4 engine translates, and a
result records the engine, level and settings that made it. Psi4 is large (about 2.1 GB installed). On Windows, **Set Up Automatically** on the Psi4 tab downloads the project's pinned 1.11 installer. Psi4's **memory per job** (2 GB unless changed) and **threads** (Automatic follows ORCA's core count) are set under **Edit ▸ Settings… ▸ Quantum chemistry ▸ Psi4** and apply to the next Psi4 job.

**Which conformer a single calculation runs on** is the **Conformer** box.
**Automatic** is the one every calculation uses (the newest ORCA-optimized
geometry if there is one, otherwise the lowest force-field energy) and says which
number that is; a numbered conformer runs on that one. The 3D viewer's **ORCA
optimize** button and **Tools ▸ ORCA Geometry Optimization…** fill it in for you
and set the calculation to Geometry Optimization, then stop: nothing runs until
you press **Run**. The box is greyed while **Average over all conformers** is
ticked, since that runs on every conformer. After an optimization lands, the
conformer you chose is gone (the result replaced it), so the box goes back to
Automatic, which is now the optimized geometry.

**A calculation other than an optimization, run on a conformer that is not the one
every calculation uses, is kept under that conformer** and the panel says so when it
finishes. Properties shows the results for the conformer every calculation uses (a
stored result is replayed only while its input is still that conformer), so such a
result is shown here and kept in the run history, and does not come back in
Properties when you select the molecule again.

**Where an optimized geometry goes.** A geometry optimization (or optimization
plus frequencies) takes the place of the conformer it was run on, which is the
one every calculation uses, and the 3D Viewer shows it, marked as ORCA
optimized. If you **edit the structure while the job runs**, the job still
finishes and its run stays in the history, but its geometry and numbers are not
applied to the edited molecule, and the status bar says why: they describe the
structure you had when you pressed Run, not the one on screen. The same goes
for **Use in 2D Editor** while a job runs, when it gives the drawing a
stereocentre it did not have: the structure is more specific than the one the job
was run on. A multi-conformer (Boltzmann) run is not cut short by an edit either;
it finishes on the inputs it was started with and applies nothing.

**Started from Generate Conformers.** With *Also ORCA-optimize the lowest-energy conformer* ticked in that window,
the panel is set up and Run is pressed for you on the lowest-energy conformer of the new set, with whatever method and
basis the panel shows. Everything above applies to it: the result takes that conformer's place, and an edit while it
runs applies nothing.

**Calibrate Reference (TMS)** runs the reference calculation once per
method/basis and caches it, so subsequent NMR jobs return real ppm shifts
rather than raw shielding constants. Until you do, results are labelled as
raw shielding — not silently presented as shifts.

**Fukui functions (Hirshfeld)** say, atom by atom, where an added or a removed electron goes: f+ (attack by a nucleophile),
f- (attack by an electrophile), f0 (a radical) and the dual descriptor f+ - f-. One job runs three single points, the neutral
molecule, its cation and its anion (a species that is itself an **anion** is run the same way, its third state being a **dianion**, which no basis
set binds: an anion's f+, f0 and dual descriptor are therefore the least trustworthy numbers here, the result says so with the energy by which the
dianion lies above the anion, and f- does not depend on them. The dianion is run last, so if it does not converge, or its Hirshfeld table does not sum to
its charge, you get f- alone and the result says why; **Settings ▸ Quantum chemistry** leaves the dianion out altogether), all at the geometry as supplied (so the numbers are vertical; optimise first if the drawn geometry is
not good enough), and the per-atom results (four, or f- alone) appear in the Atom Inspector and in Properties like any other. The
results line names the atom where each is largest, numbered from 1 as the Atom Inspector numbers them. It takes a closed-shell
molecule (an open-shell one is refused before a job starts, since its ions have more than one spin state) and one conformer
(**Average over all conformers** is refused for it), and Hirshfeld charges are the only scheme offered.

**This calculation is not validated, and every result says so.** It failed two preregistered checks against published
Hirshfeld values: an earlier version by 0.0014 on one quantity (52 of 54 numbers and all 13 documented reactive sites were reproduced), and the
current one with 33 of 47 numbers of 15 molecules within 0.02 and 9 of 11 reactive sites reproduced (eight molecules in every number: phenol, aniline,
fluorobenzene, styrene, nitrobenzene, acrolein, nitrous oxide and the nitrite ion; not hydrogen cyanide, the sulfur of thiocyanate, anilinium, benzaldehyde,
pyrrole, furan or thiophene). For anilinium, benzaldehyde and thiophene the published values match a cation state a little above the lowest one this calculation
finds: where a molecule's cation has two states that close, one cation job reaches whichever ORCA's SCF falls into (for benzaldehyde 6 of 14 runs one state and 8 the other), so
the calculation now **looks for other states of the cation** (three more jobs; **Settings ▸ Quantum chemistry** turns it off), reads f- from the lowest it finds, and says when
another lies within 0.5 eV and how far its f- is. That makes f- a function of the structure (in a pilot on benzaldehyde, the worst difference over rotations and displacements fell from 0.13 to 0.002);
it does not make the numbers match the published ones, which describe a higher state, and **a note about a competing state appears only when some start ended in it, so no note is not evidence that there is none**.
A third preregistered check of the search failed on one run of 114 (f- of 12 molecules reproducible to 0.0057 under rotations and displacements; anilinium re-embedded in another NH3+ rotamer differed by 0.0133 against a limit of 0.01, which is a different geometry and not a different state), and it also found that for acetophenone the single cation job
had been a draw as it was for benzaldehyde. **The search takes about 2.5 times as long as a run without it** (three more unrestricted cation jobs). So it is marked experimental and kept out of the Properties launcher's default list (Settings > "Offer calculators that are hidden by default"
brings it back; the Quantum Chemistry panel offers it either way). Read f- before f+: the anion of a neutral molecule is usually not
bound at an ordinary basis set (the result gives the energy by which it lies above the neutral). **Do not add diffuse functions to improve f+**: with
them the anion has more than one SCF solution and f+ was not reproducible in the cases measured (it changed by up to 0.31 between solutions, and
one molecule embedded two ways gave two different anions), and a state whose Hirshfeld charges do not sum to its charge is refused, which happened to
half the jobs at 6-311+G** (ORCA's default integration grid missing part of a diffuse electron). The calculation now uses a finer integration grid,
which removed that refusal in the cases measured, and at a basis set with diffuse functions it starts an anionic state from three initial guesses and
reads the lowest solution, saying when another start was lower (acetone at HF/6-311+G**: 1.01 eV lower); f+ there is still not validated. Without
diffuse functions, at 6-31G**, every job reproduced across three starting geometries to 0.0004. An ion whose spin contamination is high (S squared more than 10% above 0.75) is named in
the result. Do not take the largest value as where a reaction goes; the calculator's help has the measurements.

NMR results arrive with several views: a **1D signals** tab (grouped
equivalent protons, integration, multiplicity, a clickable peak spectrum,
and shifts drawn on the 2D structure), plus **HSQC / HMBC / COSY** tabs with
both a cross-peak table and a scatter plot. Clicking a peak highlights the
atoms; clicking an atom selects the peak.

<!-- help:nmr-referencing -->
### Raw shielding, TMS-referenced, and empirically scaled shifts

An NMR job always produces **raw shielding** first — ORCA's own isotropic
shielding constant σ, in ppm, for each nucleus. σ is not a chemical shift:
it runs in the *opposite* direction (a more shielded, more upfield nucleus
has a *higher* σ) and its absolute value depends on the method and basis
set with no external reference point. Every view is labelled "raw
shielding" rather than "ppm shift" until one of the two steps below has
run, and the 1D spectrum is drawn on the corresponding axis convention
(ascending σ, not descending δ) so a raw result cannot be misread as a
real shift.

**Calibrate Reference (TMS)** runs the same method/basis once on
tetramethylsilane and subtracts: δ = σ(TMS) − σ(nucleus). That removes the
offset and gives a real chemical shift, but not the SLOPE error a method
carries across the shift range — a calculation can systematically
compress or stretch the shift scale relative to experiment even after
referencing.

**Calibrate Scaling (11 standards)** fits both a slope and an intercept
against eleven real experimental compounds at that method/basis, which
corrects the error TMS referencing alone cannot. Once it has run for a
method/basis, its factors take priority over plain TMS referencing for
that method/basis — but the fit is only as good as the eleven standards:
it does not know whether *your* molecule's environment resembles anything
in that set.

Spin-spin coupling, when requested, is a separate parse of the same ORCA
output and can fail (a genuinely different ORCA output layout) without
losing the shifts themselves — a run like that shows "Spin-spin coupling
data unavailable" rather than a bare dash that would read as "no coupling
for this pair." The 1D spectrum itself states which of three cases is on
screen, right below the header: a genuine parser failure, "no J was ever
calculated for this run" (predicted multiplicity still shown, but with no
real spacing to draw it at), or real coupling data, naming the frequency
it was drawn at.

A signal coupling to more than one distinct partner group — a real,
common case, not an edge case — draws its full first-order splitting
pattern (a methine coupling to a methyl triplet and two different
methylene protons, for instance), cascaded from every real coupling group
the signal has, never from an invented one. This is a first-order
approximation, not a full spin-Hamiltonian simulation. When ORCA reported
a value for only some of an equivalent group's members, the shown J is a
symmetry-completed average rather than a partial one presented as
complete — the coupling note says so explicitly in that case.

**Navigating the 1D spectrum:** scroll to zoom in and out around the
cursor (horizontal only — peak height already auto-scales to the tallest
signal, which stays true at every zoom level); drag to pan; double-click
to reset to the full spectrum. Clicking a peak, a table row, or an atom
in the structure views also re-centres and zooms the plot on that
signal's full multiplet — not just its nominal shift, since a resolved
triplet or quartet reaches visibly away from its centre. Turn this off
with the "Zoom to selection" checkbox if it gets in the way; it does not
affect what is selected or highlighted, only the view. Hovering the plot
shows the δ (or Hz) value under the cursor. The **Unit** dropdown switches
the axis, ticks, peak labels and table column between ppm and a Hz
frequency offset from the reference — disabled on a raw shielding result,
since σ has no reference frequency to convert through. The **Labels**
dropdown chooses what each peak is labelled with: chemical shifts (the
default), the atom numbers it belongs to, or nothing at all, useful when
two signals sit close enough to crowd each other's label. The toolbar's
**Reset Zoom** button does the same thing as double-clicking the plot;
**Copy Spectrum Image** copies the spectrum plot itself (not the
structure panes or the table) to the clipboard as an image. The
**Decoupled** checkbox is a display-only switch: it collapses every
multiplet to its nominal shift in both sticks and smooth mode, computing
nothing new and leaving the underlying coupling data untouched — toggle
it off to see the real pattern again. Hovering a signal also shows a
"First-order pattern: ..." tooltip (e.g. "qddd") derived from its real
coupling groups — informational only; the Multiplicity column is
unchanged. The **Legend** checkbox draws a small key for the marks on the
plot (predicted signal, selected signal, and the integral and solvent line
only while they are shown); it sits in whichever top corner hides less
signal. **Reset Settings** returns every control on the toolbar to its
default but keeps where the plot is zoomed, just as Reset Zoom keeps the
settings. The **Open IR** and **Open NMR** links in a Molecule Report now
also select the matching tab of the Quantum Chemistry panel.

**Overlapping signals:** where several multiplets sit under the cursor,
the first click selects the nearest, and clicking the same spot again steps
to the next, wrapping around; the cycle starts over once you click
elsewhere, zoom or pan, or load a new spectrum. **Explicit H** draws the
2D structure's implicit hydrogens as atoms (view only; the molecule is not
changed). The table is now three tabs over the same signals: **Signals**,
**Atoms** (one row per atom, numbered as everywhere else in the app) and
**Couplings** (one row per calculated coupling group, saying when a value was
symmetry-completed); selecting in any of them selects the same signal in all.
**Colours** offers three fixed palettes (default, colour-blind safe, high
contrast) that recolour the plot and the structure highlight together; a
palette is presentation only and never says anything about the chemistry.

**Tables and charts you can take away.** Right-click any results table in the Quantum Chemistry, Docking, Interactions or Alignment panel for **Copy table as CSV** or **Export CSV...** (what the table shows). Line, scatter, histogram and stick charts zoom with **Ctrl+scroll** (all but the scatter pan with **Shift+scroll**; double-click resets) and a plain scroll still scrolls the page. The IR view's **Export JCAMP-DX...** writes the predicted bands as a peak table, labelled predicted, and a tautomer distribution result has **Export table (CSV)...** with every candidate's energies and status.

**The IR spectrum navigates the same way.** Scroll over the plot to zoom around the cursor, drag to pan, and double-click or press **Reset Zoom** to see the whole span again; the wavenumber under the cursor is shown in the corner. Zooming never rescales a band, so a band's height keeps meaning the same intensity. Right-click any spectrum or chart for **Copy picture** and **Save picture...**; **Copy Spectrum Image** does the same from the toolbar.

**Drawing a measured spectrum beside the prediction.** **Import Reference...**
reads a JCAMP-DX file of a processed 1D NMR spectrum (an `XYDATA` table with
the x axis in ppm or in Hz plus the spectrometer frequency; an FID, a peak
table or a multi-block NTUPLES file is refused with the reason) and draws it
as a thin line behind the prediction. It is labelled an imported measurement,
carries the file's nucleus, frequency and solvent, and is only drawn when its
nucleus is the one being shown. **Reference scale** and **Reference peaks**
change how it is drawn only; the file's own numbers are never rewritten, and
importing, scaling or clearing a reference never changes a prediction.
**Reset Settings** keeps the reference (it is data, not a setting);
**Clear Reference** removes it.

**Export** writes the *predicted* spectrum from its data: a JCAMP-DX
spectrum (the same broadened trace the smooth mode draws, which this
application can read back), an SD file with the molecule and each atom's
predicted shift, or a one-page PDF report. Each says it is predicted, not
measured, and the JCAMP-DX notes it is a first-order model, not a
spin-Hamiltonian simulation.

**Every numeric column header is sortable** — click one to sort by it
(shift, integration, coupling); click again to reverse. Sorting never
changes which signal is highlighted or selected, and a new run resets
the table to its natural order.

<!-- help:tautomer-distribution -->
### Tautomer distribution

The **Tautomers...** button runs a real ORCA geometry optimization on
every distinct tautomer RDKit can enumerate for the current structure —
no pre-existing 3D conformer is required, since each candidate gets its
own fresh 3D embedding from the 2D structure. Above a handful of
candidates it asks for confirmation first, naming the real number of ORCA
jobs it is about to queue.

The result is a **gas-phase electronic-energy Boltzmann population
estimate**, not a full equilibrium probability: it has no vibrational,
thermal, entropic, or solvent correction, and each tautomer is represented by
the lowest of a SAMPLED conformer search (see below), not an exhaustive one.
A population percentage is only shown once this has been checked against
published reference data for its exact method, basis, and weighting —
until then, each candidate's real relative energy is still shown, just
not a population built from it, so you always see the real numbers
measured even when they are not yet validated as probabilities.

**What is validated, and what is not.** A preregistered check (eight small
tautomer systems, four of them held out, none larger than a purine, all
two-state) was passed by exactly one setup: **`M062X def2-TZVP` with the default
conformer search** (the three lowest of 50 sampled conformers per
stereoisomer). Only a complete result from that setup shows percentages. Any
other method or basis, or **Full ORCA conformers**, is a different model with
no validation and shows energies only. A pass on a small benchmark does not make
the number a prediction for a large, flexible, charged or many-tautomer
molecule, or for solution; see `docs/VALIDATION.md`.

If any candidate's geometry optimization fails to converge, **no
percentages are shown for any candidate** — a distribution computed over
only the survivors would be a different, weaker claim than "the
distribution," so the honest alternative is not a percentage at all. The
energies that did come back are still shown, labelled as relative to the
best of the survivors rather than the true minimum, since the failed
candidate could have been lower still.

**Stereochemistry you did not draw is enumerated.** Where a structure leaves
a centre (or a C=C) unspecified, every unique stereoisomer of each tautomer
is its own ORCA job, so the energies compare tautomers and not an accidental
mix of diastereomers. A tautomer is then represented by its **lowest
successful stereoisomer**; the others stay in the list for audit but add no
separate weight, and an enantiomer pair is calculated once and counted once
(stereochemical degeneracy is deliberately not included in the estimate). The
confirmation names both numbers: how many optimizations, for how many
tautomers.

Each tautomer is searched up to a cap of 8 unique stereoisomers. A tautomer
over the cap uses one fallback configuration, and the result is then marked
**incomplete**: its optimization may succeed, but its lowest stereoisomer is
not known, so no population percentages are shown and the energies are
labelled "lowest successful stereoisomer found" rather than "lowest-energy
stereoisomer". The same wording applies if one stereoisomer's job fails.
You are asked before anything runs if a tautomer will be truncated.

**Conformers are searched, and the search is a model choice.** A tautomer's
energy is only as good as the geometries tried: optimizing one embedded start
geometry put acetylacetone's enol 14.7 kcal/mol too high, because that start
had the O-H pointing away from the carbonyl and the optimizer stayed there. So
each stereoisomer now gets 50 embedded conformers, scored with a force field
(MMFF94, UFF where MMFF has no parameters) and reduced to the distinct ones,
and the **three lowest** are optimized with ORCA. Tick **Full ORCA
conformers** to optimize every distinct conformer of that sampled pool (up to
10 per stereoisomer) instead. Neither is an exhaustive conformational search,
so the result says "lowest calculated conformer", never "lowest-energy
conformer". The two settings are **different scientific models**: each has its
own model version and would need its own validation before showing a
percentage. A tautomer is complete when every conformer the setting selected
succeeded; choosing three of ten is the model, not a truncation, but a pool
cut at the cap in full mode makes the tautomer incomplete. The confirmation
names the job count, which is now tautomers x stereoisomers x conformers.

**RDKit's own ordering, and how it compares.** The RDKit **Tautomers** list
(no ORCA needed) is ordered by RDKit's heuristic preference score, shown as
"heuristic rank N of M". It is a rule-of-thumb score, not an energy and not a
probability, and tautomers with equal scores are marked as tied rather than
ranked against each other. After an ORCA run, the Results panel's "RDKit
heuristic" line says whether the heuristic's top choice agrees with ORCA's
lowest energy, differs, is tied, or could not be compared because the ORCA
result is incomplete.

The result opens in the same structure-grid view every other generated
structure set (tautomers, stereoisomers, resonance forms) already uses —
one entry per candidate, succeeded or failed, each captioned with its
energy and, once validated, its population.

**Tautomer peaks on the NMR spectrum.** With a tautomer-distribution run
selected, **Tautomer NMR...** runs NMR on each tautomer, starting from the
geometry that run optimized (its lowest calculated conformer), at the Method/basis
chosen in the panel. It needs the same cached reference an ordinary NMR calculation
uses; if none is cached it stops at the first result and says so. A result
computed before geometries were kept has nothing to start from, so the button stays
disabled. **Average NMR over conformers** (off by default) runs NMR on every
optimized conformer of the tautomer's representative stereoisomer and averages
within the tautomer: about three times the jobs, and one failed conformer leaves
that tautomer with no spectrum rather than an average over the survivors.

**View Tautomer NMR...** draws each tautomer's predicted peaks over the 1D
spectrum (or on their own when the molecule has no referenced spectrum), one
colour per tautomer, each with a checkbox. A stick's height is the number of
hydrogens it stands for, on the same scale as the molecule's own signals; a
hydrogen on N, O or S is dashed. A population appears beside a tautomer only when
the distribution is validated. When it is validated and complete, a **fast-exchange
average** is offered too: what an experiment sees if the tautomers interconvert
faster than the NMR timescale, built per heavy atom (13C always; 1H on a carbon only
when it carries the same number of hydrogens in every tautomer; N/O/S hydrogens
never). The panel under the checkboxes names everything left out of the average.
Hydrogens on one carbon are merged into one peak, so diastereotopic hydrogens are
not resolved. These are gas-phase predictions from one geometry per tautomer, not a
solution spectrum.

<!-- help:proton-affinity -->
### Proton affinity and gas basicity

The **Proton affinity...** button runs ORCA on the current structure, a neutral base, and on the conjugate acid
it makes at every place a proton can go, and reports two numbers in kJ/mol at 298.15 K and 1 atm: the
**proton affinity** (an enthalpy) and the **gas-phase basicity** (a Gibbs energy, which also carries the entropy
of the proton and of both species). It needs no 3D conformer: each structure is embedded fresh from the 2D
drawing. It asks for confirmation first, naming the number of ORCA jobs, and holds the molecule until it
finishes or you press Cancel.

**A proton affinity belongs to a site.** The candidate sites are every nitrogen, oxygen, sulfur or phosphorus
atom without a positive charge and every carbon of a C=C, C#C or aromatic bond (and the carbon of carbon
monoxide); equivalent sites count once. Every site is optimized, the result gives the best one and the atom it
is, and lists each site's own value, so you can see how far the runner-up is.

**What it was measured to do.** The protocol (M062X/def2-TZVPD optimizations and frequencies, the lowest
structure of each species, ORCA's symmetry number replaced by the true one) was run through a preregistered
benchmark of 28 bases against the NIST evaluation of Hunter and Lias. On the 21 whose proton affinity is above
propene's, the mean absolute error was **1.55 kcal/mol (6.5 kJ/mol) for proton affinity and 1.53 for gas
basicity**, with the proton bound **about 1.2 kcal/mol too weakly** on average, so read each value as a little
low. The reference values are themselves uncertain by about 8 kJ/mol. Every result repeats this beside the
number.

**What was measured, what is refused, and what can be missing.** The error above was measured for single neutral
closed-shell bases of at most ten heavy atoms made of H, C, N, O, P and S. A base outside that (larger, or with a
halogen, silicon or a metal) is still computed: the button says what was not measured and asks before it runs,
and the result says the measured error does not apply, so read it as an estimate. Only what the protocol cannot
compute is refused, with its reason: a charged or radical species (every job is written as a neutral base and a
+1 ion), a mixture, a base with no protonation site, or an element the basis set lacks. A structure whose optimization
keeps an imaginary vibration after one re-run is dropped, and a base or acid with none left has no value: the
result says which structures were dropped, and PA and GB can be missing separately (the benchmark lost water
this way). The lowest structure is used, with no averaging over conformers. The calculation is marked **limited**: driven
through the application on real ORCA it reproduces the benchmark's own numbers, and what limits it is the narrow
scope above.

<!-- help:bond-dissociation -->
### X-H bond dissociation enthalpy

The **Bond dissociation...** button asks which X-H bonds of the current structure, a neutral molecule, to break
(C-H, N-H, O-H or S-H; equivalent atoms count once), then runs ORCA on the molecule, on the radical each chosen
bond leaves and on the hydrogen atom, and reports the **homolytic bond dissociation enthalpy at 298.15 K** in
kJ/mol: the weakest bond computed in the headline, and every chosen bond's own value (also in kcal/mol) or the
reason it has none. It needs no 3D conformer. Each bond costs one radical optimization per conformer of the
molecule, so the window says that, a run takes at most six bonds, and a long run asks once more, naming the
number of ORCA jobs. It holds the molecule until it finishes or you press Cancel.

**What it was measured to do.** The protocol (M062X/def2-TZVPD optimizations and frequencies, a radical started
from the molecule's own conformers, the lowest structure of each species) was measured on 49 bonds: 22 against
experiment and 27 held out against the Active Thermochemical Tables. The mean absolute error was **1.48 kcal/mol
(6.2 kJ/mol)** and the values run **low by about 1.4 kcal/mol** in every class; an **O-H next to another oxygen or
a nitrogen** (a peroxide, a hydroxylamine, an oxime) ran low by **3.3 kcal/mol, up to 4.6**. The bias is not
corrected. Every result repeats this beside the number, for the classes of the bonds you chose.

**What was measured, what is refused, and what can be missing.** The error above was measured for single neutral
closed-shell molecules of at most nine heavy atoms made of H, C, N, O and S, and for C-H, N-H, O-H, S-H and Si-H
bonds. A molecule or bond outside that is still computed: the button says what was not measured and asks before it
runs, and the result says the measured error does not apply. Only what the protocol cannot compute is refused, with
its reason: a charged or radical species (the jobs are a neutral parent and a neutral doublet radical), a mixture,
a molecule with no X-H bond, or an element the basis set lacks. A radical whose optimization keeps an imaginary vibration after one re-run gives that bond no value, and
the result says which structure and why: thiyl radicals (an S-H bond) do this, so the window marks S-H bonds. If
the hydrogen atom's own job fails, nothing can be computed and the run stops. The calculation is marked **limited**:
driven through the application on real ORCA it reproduces the benchmark's own numbers (and the same S-H with no
value), and what limits it is the narrow scope above, the low bias, and the thiyl radicals.

<!-- help:2d-correlation -->
### HSQC, HMBC and COSY — connectivity, not a simulated spectrum

**HSQC** pairs a proton with the carbon it is directly bonded to
(one-bond H–C). **HMBC** pairs a proton with a carbon two or three bonds
away, which is why it is denser and noisier than HSQC on the same
molecule. **COSY** pairs protons that are themselves close in the bond
graph (vicinal or geminal H–H).

**Every cross peak here comes from the molecular graph**
(`chem/nmr_correlation.py`), using the bonds already drawn plus this
job's own shift values — not from a simulated two-dimensional pulse
experiment. A real HSQC/HMBC/COSY spectrum's peak intensity carries
information: coupling strength, relayed magnetisation pathways, how many
bonds a correlation survived. None of that is modelled here, which is why
every predicted peak is drawn at the same weight regardless of how many
bonds separate the two nuclei — position is real, and intensity is not
attempted rather than guessed at.

The **contour rendering** is the same convention: rings show position
only, at a fixed synthetic width and height, because there is no computed
peak volume to shade them by. The scatter view is genuinely the more
honest picture when peaks are few and far apart; contours are the more
readable one once a molecule has enough of them to look like a real
spectrum.

<!-- help:hybrid-shifts -->
### The Hybrid tab — merging the calculation with a shift database

The Hybrid tab merges **this calculation's own predicted shift** for each
carbon with an independent **experimental-shift database lookup**
(a HOSE-code environment match against measured spectra), atom by atom,
and reports whichever one a calibration check expects to be less wrong
for this method/basis.

**The two can disagree, and the disagreement is reported rather than
hidden.** They are two separate, imperfect estimates of the same physical
quantity: the calculation carries this method's own systematic and random
error, and the database lookup is only as reliable as how well this
atom's environment resembles something actually measured — a resemblance
that degrades for an unusual substituent pattern with no guarantee the
degradation is visible in the number alone. A large disagreement on one
atom is a real finding about that atom, not a bug in the merge.

**Carbon only.** The lookup's per-band accuracy was measured on carbons;
merging protons on a number nobody measured is exactly the fabricated
precision this project avoids elsewhere. **Requires empirical linear
scaling.** A raw-shielding or TMS-only spectrum is refused rather than
merged — splicing measured-ppm database values with a result that has not
had its own scale error corrected would introduce a step in the spectrum
that reads as chemistry and is really two different reference frames
stitched together.

<!-- help:led -->
### Breaking an interaction energy apart (LED)

**Interaction energy breakdown (LED)** answers "*why* do these two stick
together" rather than "how strongly". It splits the interaction into
electrostatics, exchange, dispersion, charge transfer, and the cost of
distorting each partner from its isolated shape — so an adduct held by
dispersion and one held by electrostatics look different even when the
total is the same.

**Draw the two partners as separate species.** They are the fragments: a
Lewis acid and its base, a hydrogen-bonded pair. A single connected
molecule is refused, because there are then no partners to decompose an
interaction between.

**Then put them where they actually sit.** Generating 3D coordinates for a
structure drawn as two separate species does *not* push them apart — there
is nothing connecting them for the embedder to work with, so they come out
stacked on top of each other. A run like that is refused rather than
computed: the numbers it would produce are arithmetically correct and
physically meaningless (measured: an interaction energy of +40 619
kcal/mol from partners 0.15 Å apart).

The job runs the complex *and* both partners on their own, in one go. That
is not optional thoroughness — a decomposition of the complex by itself is
not a binding energy, and ORCA's own "total interaction" line for BH₃·CO
reads −428 kcal/mol against a real bond enthalpy near −25.

Three things the result tells you that are easy to skip past:

- **The terms are shown with a residual.** They should add up to the
  interaction energy; the small leftover is reported rather than hidden, so
  you can see the decomposition is complete rather than take it on trust.
- **The partitioning is arbitrary and says so.** ORCA's own wording is
  carried on the result: only the total energy is an observable. Compare
  terms *between* similar systems rather than reading one in isolation.
- **No counterpoise correction**, and the fragments are held at their
  geometry in the complex. So this is a vertical interaction energy, and it
  is more negative than a bond dissociation energy would be.

**Check the cost estimate before starting.** DLPNO-CCSD(T) is steep:
measured, a water dimer took 15 seconds, a pentane dimer 21 minutes, and a
benzene dimer 44 minutes and **6 GB of scratch disk**. Anything drug-sized
is not a candidate, and the panel says so rather than letting you find out
hours in — refusing outright when the job would need more disk than a
machine is likely to have.

**Aromatic partners cost about three times what their size suggests.** The
estimate knows this, but it is worth knowing yourself: a π-stacked pair is
the expensive case, and it is usually the one you want.

<!-- help:salt-composition -->
### Salt composition

**Tools ▸ Salt Composition…** asks for a charge-balanced formula unit from one drawing or two molecules in the project. It is a companion to the pKa view in the sense that pKa is evidence beside a composition, never a reason to pick one.

**A charge-balanced composition is not an isolable salt, a crystal, or a 3D ion pair.** The window says that on every result.

**Analyze drawing** reads disconnected ions as they are drawn and never rewrites their counts. A theoretical ratio for exactly one cation identity and one anion identity is a diagnostic from `balance_two`. Three or more distinct ionic identities with both signs get a list of bounded primitive count vectors (every identity included, each count 1–8, at most eight identities and 50 displayed lines, lexicographic order, not ranked). That list is not a pairing, a crystal, or a rewrite of the drawing. An empty list means nothing was found in that bound, not that no composition exists. Two or more cations and two or more anions stay an ambiguous pairing; the count list does not choose NaCl+KBr versus NaBr+KCl. Disconnected ordinary water is counted as drawn water, not as a crystal hydrate formula. Other uncharged fragments stay unclassified extras. For a binary ion pair the window may list cited hydrate water counts from the shipped catalog and say whether the drawn count matches; a missing catalog row means the pair is not in that list, not that a hydrate is impossible.

**Two neutrals** has two workflows. Ordinary molecular acid/base is `B + HA → BH+ + A−` when each side has a unique N/O/P/S ionization, then those ions are balanced. One recognized metal hydroxide plus one molecular acid is neutralization: spectator metal cation, unique −1 conjugate of the acid, and water counted separately as a product (not a hydrate field). Either field can hold the hydroxide. Two hydroxides, or a hydroxide plus an already-drawn ion, are refused. The unique −1 acid state is not full deprotonation of a polyprotic acid.

**Two ions as drawn** uses the charges you supplied. **Enumerate pair** lists charge-balanced combinations of those sides' ionization states (at most 50, in a fixed order) and does not rank them by pKa.

<!-- help:lewis-pairing -->
### Pairing two molecules as Lewis acid and base

**Tools ▸ Lewis Acid-Base Pairing…** asks how well matched two molecules in the project are as a Lewis acid and
base, from the quantum-chemistry runs you have already made. Pick the **first** and **second** molecule, the
**method and basis** and the **solvent** the runs were made in, and the **role** of the first molecule.

**Three lines of evidence, side by side, never one score.** The Drago–Wayland enthalpy, the frontier-orbital gap and
the HSAB hardness match answer different questions, and the two orbital lines can disagree on purpose (they do for
borane and boron trifluoride with carbon monoxide). The window reports each with the run its numbers came from.

**It starts no calculation.** The numbers come from two kinds of stored run for each molecule: a **single point**
(the HOMO and LUMO energies) and a **delta-SCF job** (the hardness; never the Koopmans hardness, which gets
ammonia and phosphine backwards). Under **Jobs** each is either *Done* (a stored run supplied it, and the row
names it) or *To do* (nothing did). A job still to do says what is missing, what it would run with, and whether
this machine could run it now; its button opens the Quantum Chemistry panel on that molecule and that
calculation, and the window updates when the job finishes. Press Run there yourself.

**Why a run may not count.** Only a *current* run is used: of this molecule as it is drawn now, at the geometry a
run would be given now. A run at another method, solvent or charge is reported with the levels it does have (they
are different scales), a run of an edited structure is reported as such, and runs at an earlier geometry are
listed for you to **choose one by run id** (the choice is recorded) rather than used unasked. Several runs of the
same job use the newest and name the others.

**A partial answer says it is partial.** With one number missing you still get the lines the rest supports, headed
"Partial", and a gap is a row and a fact rather than a blank. When no line can be evaluated at all you get the list
of jobs and no report.

**Keep** files the answer with the project. It is saved with it, and looking at a pairing does not keep it.

**A kept answer is in Results**, listed under each of the two molecules (select either and it is there, named for
both and the level it was made at). It is a record of what was found, not a result that can be run again, so it is
not in the calculator list; evaluate the pairing again from this window to bring it up to date. It reads as
**stale** when a molecule in it is edited, when a molecule in it is removed from the project, or when a quantum-chemistry
run it used is deleted, and the line above its facts says which one, naming the molecule or the run. The numbers it
was computed from stay readable either way, as recorded. Adding a new geometry to a molecule is not an edit and does
not make it stale. An answer you kept while it was partial says so in Results too.

**How far it is checked.** For borane and boron trifluoride with carbon monoxide, at B3LYP/def2-SVP in the gas phase on ORCA 6.1.1, the numbers this window builds from stored runs reproduce
the documented frontier gaps and hardness differences to within 0.01 eV, and the two lines still disagree about which borane binds carbon monoxide better (the hardness line gets this pair
backwards, which is why they are never combined). That check does not cover other methods, solvents, molecules or ORCA versions.

<!-- help:derived-scores -->
### Derived scores: a formula over numbers the application computes

**What a score is for.** A score turns several numbers into one that says how well a molecule fits a preference you hold.
Suppose you have forty molecules and you want each to be polar enough but not too polar, with few aromatic rings. You can
read two columns and apply that rule in your head forty times, or write the rule once as a formula and get one column to
sort by. That is all a score is: a spreadsheet formula over numbers OpenChem has already computed, with its units
checked, saved with the project, and shown as a column of the project table and as an entry in Results. It is for
**triaging a table** (sort by it and read from the top), for **writing a rule of thumb down once** so that it is applied
the same way every time and travels with the project, and for **handing one number to someone else** in the CSV. It is not
a prediction (nothing checks a formula you wrote against measurements, which is why it is always labelled *user-defined,
unvalidated*), it does not run any calculation for you (it reads results that already exist, so run the calculators
first), and it does not replace a published score such as QED, which a calculator computes. It is how you write down your
own preference.

**A worked example, start to finish.** Put aspirin, ethanol and caffeine in a project. The numbers below were produced by
running exactly these steps in the real application, so yours should match.

1. **Tools ▸ Derived Scores…**, **New score**. Name it `Polar window`. Under what it **reads**, choose the topological polar
   surface area and call it `psa`. Formula: `ramp(psa, 140, 60)`. Unit: `1`. **Save**. `ramp(x, bad, good)` is 0 at `bad` or
   worse, 1 at `good` or better and a straight line between, so this reads: a polar surface area of 140 Å² or more scores 0
   and 60 Å² or less scores 1.
2. Make a second score, `Light on rings`, that reads the aromatic ring count (it comes from the BBB Score Descriptors
   calculator) as `rings`, with the formula `ramp(rings, 4, 0)`: no aromatic ring scores 1 and four or more score 0.
3. In **Properties**, set **Run on** to *all molecules*, open **Presets** and choose **Tick what my scores read**. It ticks
   the calculator the second score needs and makes sure the always-on properties are included, and the line beside **Run
   selected** says so. Press **Run selected** and let the table fill; it takes a little while.
4. In **Results**, the **Project table** page has your two scores as the first columns after the molecule's name. For this
   panel the polar window is 0.955 for aspirin, 1 for ethanol and 0.9773 for caffeine, and the other score is 0.75, 1 and
   0.5 (aspirin has one aromatic ring and caffeine two). Click a header to sort. Hover a cell to see the formula and each
   input with its unit. **Export CSV** carries the column.
5. Change the first formula to `ramp(psa, 100, 60)` in the same window and save: the table follows (aspirin 0.91, caffeine
   0.9545) without another run.
6. The **This molecule** page of Results shows each score against the structure as it is now. You can also ask the AI
   Assistant to propose a score; it shows a card, and nothing is saved until you press **Approve**.

The rest of this topic is the reference: what each field accepts and what each refusal means.

**Tools ▸ Derived Scores…** is where you write a score of your own: a formula over numbers the application already
computes, such as a weighted sum of desirabilities. Press **New score**, give it a name, choose what it **reads**,
write the **formula**, say what **unit** it works out to, and press **Save**. The window checks everything as you
type and says what is wrong in the field it belongs to; a syntax error points at the place in the formula.

**It is always labelled for what it is.** Every place a score appears it is shown as *name (user-defined,
unvalidated)*, and that part cannot be edited away. Nothing has checked a formula you wrote against measurements, so
a score is never called a prediction. Its name may not be close to the name of a calculator or of an output the
application provides: a number you defined must not read as one the application computes.

**What it can read.** Only outputs the application has approved for scores, each with its unit: typed numbers of the
drawing such as the molecular weight, the topological polar surface area, the Crippen logP, the hydrogen-bond counts,
the QED and synthetic-accessibility scores, and the oxygen balance, intrinsic solubility, polarizability and Topology Analysis calculators' numbers. You
choose them from a list; you never type an identifier. Two inputs that estimate the same quantity (the ESOL solubility
and the solubility calculator's, say) cannot be used together, because two estimates of one quantity combined are a
consensus predictor, which this project has measured and does not offer. The polarizability is offered for its default answer only (the additive atomic scheme, on the drawing): a calculator with several methods
keeps the others' numbers as text, so a score over the polarizability has no number after you run Miller's method or compute it on the major microspecies, and says so.
From Topology Analysis it offers the eight graph indices (Wiener, hyper-Wiener, Harary, Randić, Balaban J, Szeged, Platt and the Wiener polarity number), which are numbers of the structure drawn without its hydrogens: a score reads the
drawing's, never a conformer's, and the decimal places you ask the calculator for change what its lines show and never what a score is made from. Ten of its counts are offered too: the bond, ring-atom, ring-bond, chain-atom and chain-bond counts, the cyclomatic number, the carbocyclic, heterocyclic and fused ring counts and the asymmetric atom count. Its atom,
ring, rotatable-bond and chiral-centre counts are not (they are always-on properties already), nor are its ring sizes (0 when there is no ring) or its aromatic, aliphatic and heteroaromatic ring counts (the BBB Score
Descriptors calculator's RDKit aromatic ring count is the one offered). The cyclomatic number counts nearly what the ring count does, and the asymmetric atom count nearly what the stereocentre count does (they differ
on cages such as cubane), so a formula can read one of each pair and not both.
From the BBB Score Descriptors calculator it offers the aromatic ring count (RDKit's count: a score over it has no number after you compute the calculator on the major microspecies, and says so). That calculator's other numbers
are not offered: two are always-on properties already, and the rest have a unit a score cannot be written in or come from an optional tool.
From the always-on properties it also offers the ten shape descriptors: the radius of gyration, the plane of best fit, the asphericity, the spherocity index, the two normalised moment ratios (NPR1 and NPR2), the three principal moments of inertia
and the inertial shape factor. These are measured on a conformer, and a score reads them from the one every calculation uses: the newest ORCA-optimized geometry, otherwise the lowest force-field energy. The score's evidence names that conformer (and the level of theory of an ORCA one), and
the project table's hover names the one its run measured. A molecule with no conformer has no number for them, and the score says it needs one (generate conformers first). When that conformer changes, because you generated again or an ORCA
optimization landed, the old number is refused as "calculated for an earlier geometry of this molecule" until the shape descriptors have been measured again, which happens by itself, and the score then follows the new geometry. A principal moment
is in amu·Å² and the inertial shape factor in 1/(amu·Å²), so a formula cannot add a moment to a ratio, and nothing is converted. A project saved by an earlier version had those four without a unit: they are measured again when you open it.
From **Geometry Analysis** it offers eight sizes, measured on that same conformer after you run the calculator: the largest and the mean distance of an atom from the centroid, the smallest and the largest shadow the molecule casts over every
viewing direction, the radius of the circle round each of those two shadows, and the size of the molecule along each of those two views. A score reads only a number measured on the stored conformer as it is, so a Geometry Analysis run that
used another geometry (the lowest of several conformers it generated, or a copy it relaxed first) gives no number, and neither does a projection measured with van der Waals radii you scaled; the score names the setting and says to run the calculator
with its defaults again. A structure of **more than one fragment** (a salt, a hydrate) has no size either, because Geometry Analysis measures the whole structure and the fragments are placed side by side at an arbitrary offset: the score says to use the
parent structure. (The always-on shape descriptors need no such rule: they are computed on the parent compound already, and refused when there is none.)

From **Aromaticity (HOMA)** it offers two numbers: the highest and the lowest HOMA of any ring of the molecule. Each is one ring's own value, never a sum or a mean (they are equal for a molecule with one ring, and a molecule
with a ring HOMA has no parameters for has neither). HOMA reads bond lengths, so a score reads these two **only from a conformer ORCA optimised**, and its evidence names the level of theory (`ORCA-optimised at B3LYP def2-SVP`): a force-field
conformer's bond lengths are the force field's own (naphthalene's rings read 0.94 on one, and 0.66, 0.74 or 0.77 on an ORCA geometry depending on the level), so a score on one says to optimise the molecule in ORCA and run HOMA again. HOMA is not
recomputed by itself, so after an ORCA geometry lands, run the calculator again: until then the old number is refused as measured for an earlier geometry. Any ORCA level is accepted and named, and a minimal basis gives the lowest numbers.

From **Dipole Moment** it offers the magnitude, in debye, measured on that conformer. A score reads only the **Gasteiger** dipole (the three charge models differ by a factor of up to five on one molecule: aspirin is 0.89 D from Gasteiger, 4.76 D from EEM and
3.60 D from QEq, and the application's own benchmark error against experiment is 0.79, 1.79 and 1.69 D), and only for a **species with no net charge**: an ion's dipole depends on where the origin is put (acetate is 4.0 D about its centre of mass and 7.7 D about the centroid
of its atoms), so it is not a property of the molecule, and a zwitterion, whose net charge is nothing, is read. The three components are not offered (they are the dipole in the conformer's own frame), and a salt has no dipole for the reason it has no size. A dipole is of one
conformer, and a flexible molecule's differs between its conformers (1,2-dichloroethane is nothing anti and about 2 D gauche), so the evidence names which one. Running the calculator with EEM or QEq replaces the Gasteiger result, and the score then has no number until you run it again with Gasteiger.

From **Molecular Surface Area (3D)** it offers five numbers, also of that conformer: the solvent-accessible area, its polar part (N, O and F and the hydrogens bonded to them) and its hydrophobic part (the rest), the van der Waals surface area and the van der Waals volume. A score
reads the accessible areas only at the **default 1.4 Å probe** and on **the structure as it is**: a water-sized probe is the calculator's default, a smaller or larger probe changes the area (aspirin's is 7% lower at 1.2 Å and 24% higher at 2.0 Å) without changing the label of the polar and hydrophobic
parts, and the major microspecies is another structure (acetic acid's ASA+ falls 29%). A result made another way gives no number and names the probe or the pH. The van der Waals area and volume touch no probe, so they are read from a result made with any probe, but never of the
major microspecies. ASA+ and ASA- are not offered: they are the area of the atoms whose Gasteiger charge is above or below nothing, which in a hydrocarbon is simply the hydrogens' surface and is decided by tiny charges elsewhere.

**What a score does not read.** Geometry Analysis's smallest radius from the centroid (it is zero when the centroid is on an atom) and its three force-field energies (an absolute force-field energy has no meaning between molecules), Bird's
index, the per-ring HOMA values and the torsion table, the dipole's components and its other charge models, ASA+ and ASA-, quantum-chemistry results, an average over conformers, and a score that names one particular conformer. The decisions are recorded in `docs/DERIVED_SCORES_DESIGN.md`.

**The units are checked, never converted.** Adding an area to a mass is refused, and so is declaring a unit the formula
does not work out to. A bare number in the formula takes the unit of what it is added to or compared with, so
`ramp(psa, 140, 60)` works. A **named constant** has a value and a unit of its own and is checked strictly: `hi = 140
Å^2` is accepted, `hi = 140 nm^2` is refused, and `log10(mw / one)` with `one = 1 g/mol` is how to take the logarithm
of a quantity that has a unit. The functions are abs, min, max, clamp, ramp, sqrt, ln, log10 and exp, and nothing in a
formula is ever run as code.

**It reads current results and starts nothing.** A score is evaluated against the molecule's current results of the
drawing every time it is shown, never stored. If an input has not been calculated for the molecule, or was calculated
for an earlier structure, or the calculator refused it, the score says which input and why instead of a number: never
a zero, and never a term left out unless you have given that input a default (below). When the calculator finishes the
score has its number. The window's last line shows what the score gives for the selected molecule while you edit it.

**A default for an input nobody calculated.** For an optional input you may type a number in the box beside it. It is
used only when that input has not been calculated for the molecule. An input that was calculated and refused, failed,
belongs to an earlier structure or has another unit still refuses the score, and a score that would be worked out from
defaults alone is refused. A default is not a result, and every number that used one says so: Results shows "(default
used for ob)" and names the input in the evidence, the project table marks the cell with `*` and has a column beside the
score that lists the inputs a default stood in for (so the exported CSV carries it), and the AI Assistant is told the
score was computed with defaults and which inputs. It is your statement of what to assume, and nothing has checked it.

**Where it appears.** In Results, under **Derived scores**, for the selected molecule; hover its value to see the
formula and every input with its unit and the stored result it came from. The number a score reads is the drawing's,
which for a few descriptors (the synthetic-accessibility and complexity scores among them) is not the number shown for a
conformer. Scores are saved with the project. They are not calculators, so they are not in the calculator list and
the assistant's calculator search does not offer them. The AI Assistant can read your scores and propose a new one (see Plugins), but a score exists only after you approve its card. In the **Project table** (Results, after a project run) a score is a column of its own, the first after the molecule's name: it is worked out from that table's other columns, so
it needs the properties it reads to have been in the run, and a score whose inputs were not run is named under the table instead of shown as a column of dashes. It follows
the definition as you edit it, without another run, and it is in the CSV and the report. There is one **Project table** (the Batch dock); **Fill table** uses the same ticks and settings as **Run selected**. To include what your scores read in a project run, open **Presets** in Properties and choose
**Tick what my scores read**: it ticks the calculators they read and adds the always-on properties they read, on top of what you had ticked (it never unticks or narrows anything), and the line
beside **Run selected** says what it did, including any calculator the launcher is not offering. A table is a snapshot of a run, so its score is as current as the run; the
**This molecule** page is where a score is worked out against the structure as it is now.

<!-- help:ir-spectra -->
### IR spectra and normal modes

An **optimisation + frequencies** job fills the **IR** tab: a stick
spectrum, and a table of every mode with its wavenumber, IR intensity and
character (stretch / bend / torsion). Select a mode and press **Animate
mode** to watch it — the optimised geometry is displaced along that mode's
eigenvector and played through the 3D viewer.

**The modes describe motion about the OPTIMISED geometry, not the one you
submitted.** `opt_freq` optimises first and only then computes
frequencies, so every wavenumber, every mode's character, and every
thermochemistry number describes the structure the optimisation converged
to — which can differ from the drawn or embedded starting geometry,
sometimes by a great deal if the two land in different conformers or
protonation states. The animation and the 3D pane both show that
optimised structure for the same reason.

Two things the spectrum shows that are easy to miss elsewhere:

- **Grey sticks at the baseline are IR-silent modes.** They are real
  vibrations that symmetry forbids from absorbing (CO₂'s symmetric
  stretch, 20 of benzene's 30 modes). "No mode here" and "a mode that
  cannot absorb" are different facts.
- **A red banner means imaginary frequencies**, and it is the most
  important thing on the panel. A negative wavenumber means the geometry
  is a saddle point rather than a minimum — so **every thermochemistry
  number from that same job is invalid**, with nothing in the numbers
  themselves to say so. Re-optimise before trusting the enthalpy or free
  energy.

The y-axis is absorption intensity in km/mol, not transmittance.
Transmittance needs a path length and a concentration from a sample that
was never prepared; choosing them would put an invented calibration on the
axis. Frequencies are raw harmonic values, labelled as harmonic — see
`benchmarks/ir/`.

**An experimental spectrum can be overlaid.** Import a JCAMP-DX file and it
is drawn against the computed one on a shared axis. The reconciliation is
done rather than assumed: a transmittance spectrum is converted to
absorbance, percent and fractional scales are told apart, and the two
series are put on a common wavenumber axis before anything is drawn. Where
the computed peaks sit relative to the measured ones is then a real
comparison rather than two plots that happen to share a picture.

<!-- help:surfaces -->
### Surfaces — point charge beside ab initio

The **Surfaces** tab shows two electrostatic potential maps side by side,
each labelled with its method.

The **left** pane is the point-charge potential from Gasteiger charges. It
is instant and needs no ORCA at all. The **right** pane is the ab initio
one, plotted by `orca_plot` from the wavefunction the calculation left
behind; the same control also plots the electron density, the HOMO or LUMO
(named, not numbered — the index depends on the basis set), and the spin
density.

They are shown together rather than one replacing the other because they
fail differently, and `benchmarks/esp/` measured how. They agree on gross
polarity (r = +0.80 to +0.99 over surface points), but on bromobenzene the
ab initio potential changes **sign** around the bromine — positive along
the C–Br axis, negative around its belt — while the point-charge model
reports that atom as uniformly negative, because one charge on one atom
cannot change sign with angle. Water's lone pairs are the same story: the
ab initio potential deepens out of the molecular plane and the
point-charge one flattens.

A QM surface needs a calculation to have been run on that molecule first —
any type will do, including a plain single point. Asking for a spin
density on a closed-shell molecule is refused rather than answered: ORCA
would write a file containing a copy of the electron density under a
spin-density name.

**The wavefunction is kept after a job finishes**, in a content-addressed
store keyed by structure, method/basis and calculation type rather than by
the molecule's identity. So it survives the molecule being deleted, and the
same structure computed the same way in another project lands on the same
entry.

**That store is read back when the per-molecule copy misses.** Re-import a
compound, open another project containing it, or delete and re-add a
molecule, and the new molecule has no wavefunction of its own — but the
store may hold one for exactly that structure, and a surface plots from it
instead of costing another ORCA run.

The match is on the **exact structure**, never on the molecule. That is
what keeps it safe: edit a molecule from benzene to toluene and the
wavefunction retained under its own id is refused as stale, and a stored
one only serves if it was computed for toluene. A structure miss stays a
miss and you get a recalculation, which is the right answer.

NMR reference and scaling calibrations are cached separately per
method/basis, which is why `Calibrate Reference (TMS)` is a one-off rather
than a per-job cost.

---

<!-- help:molecular-dynamics -->
## Molecular dynamics

**Geometry (3D) ▸ Molecular Dynamics (vacuum)** runs a short MMFF94
trajectory and opens a **player**: the frame in 3D, a scrubber, play and
pause, and the energy trace underneath with a marker on the frame you are
looking at. Clicking the trace jumps to that frame, which is usually what
you want — the interesting moment is a spike, and hunting for it again on
the slider is busywork.

**It is a vacuum run at a force field level.** No solvent, no periodic
box, no thermostat beyond the initial temperature. It is for seeing how a
structure moves and where it is floppy, not for a free energy.

A 2D depiction would have been the cheap way to show this and a useless
one: dynamics moves atoms without changing what is bonded to what, so
every frame of a vacuum run draws the same picture. The motion only exists
in three dimensions.

---

<!-- help:alignment -->
## 3D alignment

The **3D Alignment** panel superimposes molecules onto a reference so their
shapes can be compared directly.

Pick a **reference** molecule, tick the **probes** to align onto it, choose
a method and an accuracy level, and run. The reference is a deliberate
choice and does *not* follow the Project Explorer selection — the probe
checkboxes are defined against it, so re-pointing it whenever you clicked
elsewhere would reshuffle your selection underneath you.

Higher accuracy levels allow the maximum-common-substructure search more time and,
whenever the probe is not rebuilt around the reference, try more starting conformers
(1, 5 or 20). In **Flexible** mode, the default, the probe is built once with the
atoms it shares with the reference pinned in place, so the accuracy level changes
nothing unless that build is impossible for the pair (measured: aspirin onto salicylic
acid tried one conformer at every level, ibuprofen onto naproxen tried 1, 5 and 20).
That is the trade where it applies: alignment quality against wall clock.

You can also work with it inside **Properties**: open **Workflows > Align several
molecules** and press **Move here**. It is the same panel, not a copy, so what you have
ticked and any result on screen come with it, and **Move to its own tab** puts it back.
Typing "align" or "overlay" in Properties' Find box opens its section. Its **Settings**
group can be closed to make room; while closed it still says what Align would do ("1
molecule onto Ibuprofen · Common scaffold (MCS) · Normal · Flexible"), and the Align
button stays in view. The group closes by itself when an alignment you started finishes,
so the table and the picture have the room; a failed run leaves it open.

The superimposed structures are the point of this panel, and a docked
column is a poor place to read them. Press **↗** beside *Style* to move
the overlay into its own window — see [Giving a picture more
room](#giving-a-picture-more-room). The angle you have turned it to comes
with it, and *Style* keeps working from the panel.

---

<!-- help:synthesis -->
## Synthesis

The **Synthesis** panel (the rail's Extensions group, or **Plugins ▸ Plan Synthesis**) asks a synthesis planner for routes to the selected molecule. It is a front end for **AiZynthFinder**. Set it up under **Edit ▸ Settings ▸ External tools ▸ AiZynthFinder**: **Set Up Automatically** builds a separate Python 3.12 environment and fetches the public models after asking first (about 1.7 GB), or Browse an environment you already have (the environment folder, not a GitHub source zip). The planner still runs as a program of its own, never inside OpenChem's Python. Until that is done the panel says what is missing and where to set it up, and **Plan synthesis** answers that the planner is not available.

**Before anything runs, the target is checked.** A molecule that matches the structural rules of the shipped `cwc-schedule-1` ruleset is refused, with the reason, and no planner starts; a molecule the check could not be applied to is refused the same way. A refusal is a result like any other and stays on the molecule until it is edited. The check covers the target only: a molecule in the middle of a route is flagged where a flag is meant to go, and is not a refusal.

**Choosing.** Three lists, filled from the planner's configuration file when the panel is shown (a few seconds the first time, off the interface, so nothing freezes): the **expansion policy** that proposes reactions (default `uspto`), the **stock** of molecules a route may end at (default `zinc`) and an optional **filter** that discards reactions it scores as unlikely (default none, which is what the project's benchmark ran). A choice applies to the next plan; one already running keeps the choice it started with.

**Planning.** A search takes about a minute and a half for a small target with the default stock (the planner's models load first) and needs 3 to 5 GB of memory; it runs in a program of its own, shows as a job in the Jobs panel, and **Cancel** stops it and ends that program. One molecule is planned at a time and one search runs at a time.

**Reading the result.** At most ten routes are listed, best-ranked first: fewer steps and more starting materials in stock rank first (the PaRoutes route score), then the planner's own score, and a plan that found more says how many it did not keep. Each shows its length, its starting materials and the planner's score; select one to list its steps in the order they would be run, and select a step to see it drawn (reactants, an arrow, the product) with everything the planner said about it beside it: its template, its policy and the policy's probability. Anything the planner did not supply is shown as **not provided**, not as a blank or a zero. The probability and the score are the planner's own numbers; neither is a yield or a chance that the step works. **No conditions, reagents or yields are given, because the planner does not give them**, and the standing limitations are printed beneath every result: a route is a hypothesis from a program trained on patent reactions, nobody has run these reactions, and "in stock" means a match to a catalogue snapshot, not that anyone sells it today.

**What was checked about a route, and what was flagged.** Beside each step the panel lists the route's own bookkeeping, separately and never as one verdict: whether every molecule parses, whether each step's reaction parses and is made of the molecules the step connects, whether the atom mapping is complete, whether atoms are conserved (judged only where the mapping is complete; otherwise it says it could not be assessed), and whether the starting materials are in the stock. This says the planner's books are consistent. It does not say the chemistry is right. Every molecule of every route (the target, each intermediate, each starting material) is also screened against the application's regulatory rulesets, the shipped ones and any of your own, and what matched is listed with the rule, the ruleset, what kind of listing it is (a controlled substance, a precursor list, a workplace exposure limit and so on) and how sure the rule is. An alert never removes or refuses a route and is not a legal determination; a molecule with no alert is not thereby free of obligations, because the lists are finite; and a molecule that could not be screened says why and is never counted as having no alert. Ordinary solvents and reagents often match an exposure-limit listing, so a route with an alert is common and the listing's kind is what to read. The route list shows how many molecules of each route carry an alert.

**A plan belongs to a structure.** If you edit the drawing after planning, the panel keeps the plan but labels it **EARLIER STRUCTURE** and says which structure it was made for; it is never shown as the plan for what is drawn now. **Plans are saved with the project.** A plan that found routes, or found none, is written into the project file when you save and comes back when you open it (a finished search also marks the project as having unsaved changes, because it can take minutes to get). A plan that was refused, failed, was cancelled or could not start is not saved: asking again is cheap and gives the answer of the day. A saved plan is not trusted blindly when it comes back: the regulatory check is run again on its target before it is shown, so a project file cannot be a way around it, each route's own bookkeeping is checked again, and the sentences beside it are this version's. **The regulatory alerts beside a saved plan are the ones from when it was made, shown with that date, and are not repeated when the file is opened** (screening a plan takes seconds); press **Re-screen** to screen the plan's molecules again today (the regulatory check on the target runs first, only the alerts change and never a route, nothing is planned again), or plan again. A project saved before this existed has no plans, and a version of the application that does not know about them drops them the next time it saves the project.

**Who may ask.** A person pressing **Plan synthesis**, or the AI Assistant asking for one: it puts a card on its panel and the search starts only if you press **Approve** (the same regulatory check runs first, and the assistant cannot press it). The `?` in this panel's title bar, and F1 with the focus in it, open this section.

**What it was measured to do.** Every plan carries a sentence with the planner's benchmark result. On 51 routes from journal papers published after the planner's models were trained, the paper's own route was among the first 10 routes shown for 13 of 51 (25.5%, 95% interval 15.5% to 38.9%): 5 of 15 where the paper's route has one step, 6 of 10 at two, 2 of 14 at three, 0 of 12 at four. That is lower than on patent routes, where the planner found the patent route among the first 10 for 41.7% of 300 targets (81% at two steps, 39% at three, 4% at four) and returned a route for 96.7%; **the patent figure is for reactions the planner's models probably trained on and is not a figure for a molecule they have not seen.** **A route that differs from the paper's is the normal outcome, not a fault, and a missing paper route is not evidence that a plan is wrong:** a route made from the paper's own starting materials was among the first 10 for 17 of the 51 targets. The papers' routes are four reactions or fewer of ordinary analogue-library chemistry, so nothing is said about long or hard routes, and whether a route can be carried out was not measured. Read the routes as internally consistent, repeatable proposals that often differ from known routes, not as known routes; the numbers and what they do not show are in the Scientific Limitations document (Synthesis route planning).

<!-- help:reactions -->
## Reaction table

**File ▸ Reaction Table...** works out quantities for a reaction you write. Add a row for each reactant, reagent, catalyst or additive, solvent and product, giving its structure as SMILES or picking a molecule from the project (the structure is copied, so editing the drawing later changes nothing). The window never predicts a product or balances the equation: it uses the coefficients you type, and warns if the two sides do not match.

Give the reactant you are working from a quantity and tick **Basis**. Other rows take a quantity (g, mg, mol, mmol, L, mL, uL) or **equiv**, a molar ratio to the basis. A liquid measured by volume needs its density; a solution needs its concentration, and its solution density if you want its mass. A solvent can be given as **mol/L final**, which says what final volume to make the mixture up to. A value that cannot be worked out is blank, with the reason beside it, and the limiting reagent is not named while any consumed row is unknown.

**Atom economy** is the mass of the products you tick as **Desired** over the mass of everything consumed, from the equation as written. The **E-factor** is an estimate from the listed inputs only: it counts everything else as waste and knows nothing of work-up materials or recovered solvent. It needs the actual mass you isolated.

**Save** puts the table in the project; double-click it in the project list to open it again. **Copy** and **Save CSV** export it. A version of OpenChem Studio older than this feature drops reaction tables if it saves the project again.

<!-- help:solution-calculator -->
## Solution calculator

**Tools ▸ Solution Calculator...** has two tabs. **Make a solution** relates mass, concentration, final volume and molar mass (mass = concentration × volume × molar mass). **Dilute a stock** relates C1 × V1 = C2 × V2. Choose the quantity to solve for and type the others; each has its own unit.

The molar mass comes from a structure (SMILES, or a molecule picked from the project) or, with no structure, from what you type. The whole structure is weighed, so write a hydrate's water or a salt's counter-ion into it. A final concentration above the stock's is refused, since adding solvent cannot make it. Purity is not applied here.

**Save** keeps what you typed on the shown tab in the project, under a name and with any notes (what dissolved, at what temperature). It then appears in the project list marked **[solution]**; double-click it to open it again, and the answer is worked out afresh. Save the project to write it to disk. A version of OpenChem Studio older than this drops saved solutions if it saves the project again.

<!-- help:series-analysis -->
## Series analysis

**Tools ▸ Series Analysis...** compares molecules that share a core. Tick the molecules, then press **Suggest** for the largest structure they have in common (or type a core as SMILES) and **Update table**. Each ticked molecule gets a row, with the group at each attachment point of the core drawn in its own column; **H** means the core has a hydrogen there. A position nobody uses is not a column; to always have one, mark it in the core, for example `Oc1ccccc1[*:1]`.

A row that cannot be split says why and is never shown as having no groups: it does not contain the core, a salt or mixture gave no single species to use, the structure could not be read, or the toolkit cannot represent it. For a salt the organic parent compound is used and the full drawing is kept. A group that joins the core at two points is drawn once, across both columns. Molecules whose groups are identical although their structures differ (a pair of enantiomers) are named in the Notes column.

Where the core has equivalent positions, which one is R1 and which R2 is the toolkit's choice, not the molecule's. The suggested core is only a starting point: if the search ran out of time it says so and may be smaller than the largest shared core. A series holds up to 200 molecules.

**Matched pairs** lists every change of one group at one position, such as H to Cl at R1, with how many pairs of molecules make it. A pair is two molecules that differ at that position and nowhere else; molecules with identical groups, or that differ at two positions, are not a pair, and a group that joins the core at several points is listed apart as one change. Choose a **property** to see the change in it (To minus From, the two groups put in a fixed order by their text): how many pairs have a number on both molecules, how many do not, and the mean, lowest and highest. A pair with a missing number is counted as missing and never as zero. Molecules appear in several pairs, so the figures describe the set; they are not a statistical test.

**Grid** puts one position down and another across, with a molecule in each cell as its name and number, or its name and why it has none. It shows only the molecules whose remaining positions are identical; **Others** picks which combination. A cell with two molecules lists both. A group that joins the core at a chosen position and another is not shown, and the window says so; choose all of its positions, or none.

The properties offered are the stored, finished numbers of the molecules as they were when added: a molecule edited or removed since shows that. **Calculate properties** works out the basic properties of the ticked molecules that have none, **Refresh values** reads them again. Nothing is calculated otherwise.

**Save** keeps the name, notes, the accepted core and a copy of each molecule; the table is made again when you open it from the project list (marked **[series]**), so editing or deleting a molecule afterwards changes nothing in a saved series, and the Notes column says it was edited. Untick and tick a molecule to take its current structure. A version of OpenChem Studio older than this drops saved series if it saves the project again. **Copy** and **Save CSV** export the table with numbers as numbers. **Save SDF** writes one record per molecule from the structure saved in the series, with the series name, core and status, a field `R_GROUP_R1`, `R_GROUP_R2` ... for each position (`H` where the core has a hydrogen) and, where a group joins the core at several points, one `SERIES_LINKED_GROUPS` field such as `R1+R2=...`. A molecule that was not split around the core keeps its record, with its status and no group fields. Stored property values are added as extra fields only where they still describe the saved structure; nothing is calculated.

<!-- help:jobs -->
## Jobs and the console

Anything that takes real time — ORCA calculations, docking runs, conformer
generation, batch runs, sidecar installs — is a **job**. Jobs appear in the
**Jobs** panel with their state and a progress message, and can be
cancelled from there.

Cancellation is honest about being best-effort. A job is stopped between
steps rather than mid-step, because the underlying tools are not
preemptible in the middle of a call; a cancelled job reports as failed with
"Cancelled by user" rather than as a short successful run.

The **Console** panel is the application's log as it happens. It is worth
looking at when something surprises you — the conformer pruner, for
instance, records exactly how many embeddings collapsed into how many
distinct shapes there.

---

<!-- help:in-app-help -->
## Getting help inside the application

Press **F1** for help on the panel you are working in, or click the **?**
in any panel's title bar. **Help > User Guide** opens the same window at
the top.

The help window is not a separate manual. **It renders these documents
directly** — this page is `docs/USER_GUIDE.md`, and the footer of every
help page names the file it came from. There is exactly one copy of this
text, which is the point: a documentation pass updates what the application
shows, with no second place to remember.

The search box searches the **body text**, not just the headings, and ranks
what it finds. Searching "Vina" returns four sections including the one
explaining why its score is not a binding free energy — a word that appears
in no heading anywhere in these documents. Matches are highlighted in the
page and the view scrolls to the first one. **Clearing the box (the x) removes
the highlighting and leaves you where you were reading**; it does not send you
back to the top.

The window can be **minimised and maximised**, and resized by its corner; a long
document reads better wide. Two buttons sit under the page. **Read the whole
document** shows the whole file the section belongs to, and is greyed out when the
section already is the whole file (a document's own title), because it would show
the same page again. **Open the file** hands that markdown file to the program your
system uses for `.md` files, for reading, searching or printing there; if your
system has none, the status line says so.

**Individual controls explain themselves.** Hover a button, a spin box or
a results-table column heading and it says what it means — not a restatement
of its own label, but what it controls and, where the answer could be
misread, the limit on reading it. A column headed *RMSD l.b.* says it is
measured against pose 1 of the same run rather than against any experimental
structure; the *Value (ppm)* column in an NMR result says whether it is
currently holding a raw shielding constant or a referenced chemical shift,
because those run in opposite directions.

F1 and the **?** answer slightly different questions, which is worth
knowing when they disagree. The **?** is bound to its own panel and is
always right about which panel it belongs to. F1 follows **keyboard
focus** — so if you click a panel's tab to bring it forward but then press
F1 without clicking inside it, you get help for whatever you last typed in.

**Each calculator has its own section.** Right-click a calculator's button
in Properties and choose **About this calculator**, or press **F1** while
its button or tick box has focus; the dialog every calculator opens has an
**About this calculator** button too. All of them land on that calculator's
own section of the [calculator reference](CALCULATOR_REFERENCE.md): what it
computes, what it needs, what it refuses and why, and — for a limited or
specialist calculator — its support level and what it covers.

**A small star shows how far a calculator can be trusted.** In Properties, at
the right end of a calculator's row, and in Results, beside **Showing** (and on
each fact of **All results**), a full star means the calculator is **Stable**, a
half star **Limited** (validated inside a scope that leaves out much of what
people draw) and an empty star **Experimental** (not yet validated for everyday
use). Hover it for what that means and the calculator's own reason. The stage
speaks about this application's implementation, never about the published
method. **No star means nobody has declared a stage for that calculator yet**,
which is not a claim either way.

---

<!-- help:compare -->
## Compare

Tick two or more molecules and see their values side by side — one row per
property, one column per molecule.

**Opening Compare never calculates anything.** The values are the ones other
panels have already computed, so a blank cell means *that calculator has not
run for that molecule* — not that it has no value. To fill the table in, press
**Calculate basic properties**: it works out the everyday properties (mass,
LogP, polar surface area, ring and bond counts) for the ticked molecules only,
reusing anything already held, and the columns fill in as results arrive. Run
anything else in Properties first.

**Double-click a value to read it in full.** Double-clicking a value (or
pressing Enter on it, or **Show in Results**) selects that molecule and opens
the value in the Results panel, narrowed to that one fact, with its evidence
and limits. Double-clicking the Property column opens the first molecule that
has a value. Your ticks in Compare do not change.

**Open side by side** reads the ticked molecules in the Results reader, one pane
each, in a window of their own: side by side for two molecules, as tabs for
more (a button switches). They are the same reader the Results panel uses, so a
value shows with its evidence and limits. The panes are **linked**: choosing a
report, or typing in the fact filter, in one does the same in all, so the
molecules stay on the same value. Double-clicking a value in Compare takes every
pane to it, linked or not. A molecule that has not had that result calculated
says so above its pane rather than silently showing something else. Nothing is
calculated, and the panes follow the ticks and refresh as results arrive.

**Plain English.** Selecting a row says what the property means, in everyday
words, under the table. The highest value in a row carries a small triangle
(▲): it only says which number is highest — a higher number is not better or
worse by itself. For ratio-style properties such as mass the tooltip also says
roughly how many times larger it is; for log-scale properties such as LogP it
does not, because a ratio of logarithms means nothing. With exactly two
molecules ticked, a short summary of the well-understood properties appears
above the table, always worded as *calculated* or *estimated*. If you do not
need any of this, turn off **Explain things in plain English** in
Settings → Appearance and Compare is just the table; Results, Help and anything
you copy are the same either way.

**Differences only** is the reason to open it. Two related structures agree
on most of a long table, so hiding the rows where they match leaves the
handful that answer the question. Aspirin against salicylic acid comes down
to a few rows rather than sixty.

A property one molecule has and another does not counts as a difference, and
stays visible — a missing value is usually the interesting thing.

If every property matches, the panel says so rather than looking empty: two
molecules agreeing on everything computed is a result, not a blank screen.

**Copy table** puts the whole thing on the clipboard as tab-separated text,
which pastes straight into a spreadsheet.

You can also reach this from any report: right-click it and choose
**Compare with…**.

---

<!-- help:charge-models -->
## Comparing partial charge models

Four calculators put a charge on each atom, and **they are different models,
so they give different numbers for the same atom**. This page says what each
needs and what each refuses. It does not rank them, because nothing in this
application has validated any of them against *your* molecule: a charge is a
model output, not a measurement, and only the **sum** of the charges equals
the net charge.

**What each one does, and what its number means, is explained in the
[calculator reference](CALCULATOR_REFERENCE.md)** -- the idea behind the model,
what it was fitted to, when to prefer it and when not: [Partial Charge
(3D)](CALCULATOR_REFERENCE.md#partial-charge-3d) for the six 3D models,
[Partial Charge (pH-dependent)](CALCULATOR_REFERENCE.md#partial-charge-ph-dependent)
for Gasteiger and MMFF94, and [Dipole Moment](CALCULATOR_REFERENCE.md#dipole-moment).
This page is the short comparison; that one is the reason behind it.

The same atom under each model, so "different numbers" is not an abstraction.
**Measured 2026-10-11 on one RDKit-embedded, MMFF94-relaxed conformer per
molecule (seed 7); an illustration, not a benchmark.** Charges in units of *e*:

| Atom | EEM | QEq | Ionescu 6-31G* | Gasteiger | MMFF94 |
|---|---|---|---|---|---|
| ethanol, O | -0.58 | -0.67 | -0.82 | -0.40 | -0.68 |
| nitromethane, N | +0.24 | +0.12 | -0.42 | +0.02 | +0.80 |
| dimethyl sulfone, S | refused (no S parameters) | -0.10 | refused (S bonded to O) | +0.14 | +1.09 |

Two things in it are worth reading closely: Ionescu's model, fitted for
proteins, puts a **negative** charge on the nitro nitrogen where the others put a
positive one, and QEq returns a slightly negative sulfur for a sulfone without
refusing. A number that comes back is not thereby shown to be reasonable.

**What actually differs between them.** The names in a calculator's *Method* list
(`eem_bultinck2002_part1`, `qeq_rg1991_lambda_half_h_experimental`,
the two Ionescu codes, `eem_neemp2016_ccd_gen_npa`,
`eem_jirouskova2009_b3lyp_mk`) are stored codes, and each is decoded in the
[calculator reference](CALCULATOR_REFERENCE.md#partial-charge-3d). The models differ
in what they were built from and in how two charges interact, and those two choices
are most of why the numbers differ:

| Model | Built from | How two charges interact | Needs 3D | Paper |
|---|---|---|---|---|
| Gasteiger (PEOE) | each atom type's ionization potential and electron affinity, as a quadratic in its charge; not fitted to quantum charges | no pairwise term: charge moves bond by bond, damped by half each round | no | Gasteiger & Marsili 1980, DOI 10.1016/0040-4020(80)80168-2 |
| MMFF94 | one fixed increment per bond type, fitted with the rest of the force field to Hartree-Fock dipoles and interaction energies | none: a lookup by atom types | no | Halgren 1996 (part II), J. Comput. Chem. 17, 520-552 |
| EEM (Bultinck 2002) | an effective electronegativity and hardness per element, fitted to B3LYP/6-31G* Mulliken charges of 138 small molecules | plain Coulomb, 1/R between every pair | yes | Bultinck et al. 2002, DOI 10.1021/jp0205463 |
| QEq (Rappé-Goddard 1991) | experimental ionization potentials, electron affinities and atomic radii; not fitted to quantum charges | Coulomb **shielded** by the atoms' size (Slater orbitals); hydrogen's parameters depend on its own charge | yes | Rappé & Goddard 1991, DOI 10.1021/j100161a070 |
| EEM (Ionescu 2013, 6-31G*) | an effective electronegativity and hardness per element, fitted to Hartree-Fock Mulliken charges of large protein fragments | Coulomb with an adjusting factor k | yes | Ionescu et al. 2013, DOI 10.1021/ci400448n |
| EEM (Ionescu 2013, 6-31G**) | the same Ionescu protein-fragment model with the 6-31G** Mulliken parameterisation | Coulomb with an adjusting factor k | yes | Ionescu et al. 2013, DOI 10.1021/ci400448n |
| EEM (NEEMP 2016) | element and highest-bond-order types fitted to NPA charges of PDB ligands | plain Coulomb, 1/R between every pair | yes | Geidl et al. 2015/2016 NEEMP Ccd2016 |
| EEM (Jiroušková 2009) | typed EEM fitted to B3LYP/6-31G* Merz-Kollman charges; offered here only where it was checked (Cl, Br, S) | plain Coulomb, 1/R between every pair | yes | Jiroušková et al. 2009 |

"Built from" is the paper's own description. Which one is right for *your*
molecule is a question none of them answers on its own, which is why this
application reports each as what it is and ranks none.

| Calculator and method | Runs on | Covers | Refuses |
|---|---|---|---|
| **Partial Charge (pH-dependent)** — Gasteiger (PEOE) | the 2D drawing, on its dominant protonation state at the pH you give | computed for every structure tried (see below) | nothing in the structures tried |
| **Partial Charge (pH-dependent)** — MMFF94 bond-charge increments | the 2D drawing, likewise | molecules MMFF94 has atom types for | a structure MMFF94 has no atom type for (boron trifluoride and xenon difluoride, tried) |
| **Partial Charge (3D)** — EEM (Bultinck 2002, part I) | a real 3D conformer with explicit hydrogens | H, C, N, O and F, with that paper's own parameters | an element outside those five |
| **Partial Charge (3D)** — QEq (Rappé and Goddard 1991) | a real 3D conformer with explicit hydrogens | the 16 elements of its Table I | a molecule where its iteration does not settle, or where a charge reaches its bound |
| **Partial Charge (3D)** — Ionescu EEM (2013), Mulliken 6-31G* | a real 3D conformer with explicit hydrogens | H, C, N, O, S and Ca; anything else is labelled an extrapolation | sulfur bonded to oxygen, and any charge beyond 2.051 e |
| **Partial Charge (3D)** — Ionescu EEM (2013), Mulliken 6-31G** | a real 3D conformer with explicit hydrogens | the same Ionescu element set as 6-31G* | sulfur bonded to oxygen, and any charge beyond 2.051 e |
| **Partial Charge (3D)** — NEEMP EEM (2016, NPA 6-311G) | a real 3D conformer with explicit hydrogens | H, C, N, O, F, S, Cl, Br and P, typed by element and highest bond order | boron, iodine, metals, trivalent phosphorus, several components, unpaired electrons |
| **Partial Charge (3D)** — Jiroušková EEM (2009, Merz-Kollman 6-31G*) | a real 3D conformer with explicit hydrogens | offered only for molecules that contain chlorine, bromine or sulfur | none of those elements, sulfur bonded to oxygen or doubly bonded, acetylenes and nitriles |

"Tried" means measured on 2026-09-24 over ethanol, tetramethylsilane, sodium
chloride, ferrocene, boron trifluoride, dimethyl sulfoxide and xenon
difluoride: Gasteiger returned a number for all seven. **That is not a claim
that the number means anything for a salt or a metal complex** — it is only that
the model does not refuse them.

Three things worth knowing before comparing:

- **The 2D and 3D calculators answer different questions.** The pH-dependent
  ones recompute on the protonation state at the pH you choose and need no
  conformer. The 3D ones use the conformer you have, with its hydrogens and its
  net charge as stored, unless you tick *pH-dependent* — then they compute on
  the dominant ionization state, moving only the hydrogens that were added.
- **A refusal is information.** A method refusing a molecule says the molecule
  is outside what it was built for; it is not a fault, and another model
  refusing the same molecule is not a disagreement.
- **The same atom under two models is two different quantities.** Run each
  calculator and read them side by side in [Results](#results), or in the
  Calculator Inspector, which colours the structure by the values.

Each calculator's own section in the [calculator reference](CALCULATOR_REFERENCE.md)
gives its options and its limits.

---

<!-- help:batch -->
## Project table

The **Project table** (Analyze; the dock's internal name is still Batch) is
the project-wide results matrix: one row per molecule, one column per
computed output. Properties owns the ticks, the calculator settings for a
project run, the presets, and the scope. This table displays what that plan
produced. It does not keep a second calculator checklist or its own
molecule-scope list.

**Fill table** asks Properties to run its current project plan, then shows
the output here. Under Properties, **Run on** chooses *this molecule* (the
default), *all molecules* or *chosen molecules*. With the second or third,
**Run selected** is the same plan: every ticked ordinary calculator on each
of those molecules, filling this table. If **Run on** is *chosen molecules*
and no rows are selected, the run is refused — select rows or switch to
All. Extra switches appear on the table: the always-on properties (on), the
structural-alert catalogs (off), and how a per-atom result becomes one
number. A calculator's own settings for a project run are in Properties
(right-click the calculator). A large run states how many calculations it
will start and waits for you to agree; a calculator that runs from its own
panel (Quantum Chemistry, docking), or needs an input with no default, is
left out and named. Ordinary Fill never starts a Quantum job.

**Presets** in Properties saves a set of ticks under a name. If you still
have ticks from the old Batch panel, they are copied once as *From the
Batch panel* — the calculator IDs only, not that panel's per-calculator
settings.

The table fills row by row as the run goes. Each cell keeps the
provenance and the empirical/ab-initio label the single-molecule views
carry — hover a cell to see what produced that number, with what
parameters.

A calculator that reports several numbers becomes several columns; Topology
Analysis alone contributes 27. A calculator that reports prose (an IUPAC
name, a stereo summary) becomes a text column and is not offered to the
analytics, because a count of prose lines is not a property of a molecule.

**Export** is a second, separate path from File > Export Molecule. CSV
carries the numbers at full precision for the next tool; the Markdown
report carries the table *plus* what produced every column, how it was
parameterised, and how many molecules it failed for and why.

**Analyse…** opens four views over the finished table:

- **Correlation** — any numeric column against any other, with Pearson,
  Spearman and n stated on the plot. "Correlate against everything" ranks
  every other column by how strongly it tracks the one you picked. This is
  the check that matters: a predicted property whose strongest correlate is
  molecular weight is measuring size. Molecular weight and Labute surface
  area come out at r = +0.98 across a real 181-molecule set, which is the
  scale of confound this exists to find.
- **Chemical space** — PCA over the numeric columns, standardised, so a
  column measured in hundreds cannot become the first component by units
  alone. The explained variance is stated, and so are the descriptors that
  dominate each axis, because "PC1" on its own means nothing. Deterministic:
  the same project always gives the same picture.
- **Clustering** — Butina over Morgan fingerprints at a Tanimoto threshold
  you choose. Higher is stricter. Cluster membership then colours the
  chemical-space plot.
- **Distributions** — a histogram and summary statistics for any column,
  with the median drawn rather than only reported.
- **Per-atom** — two molecules, one per-atom property, compared atom by
  atom. Appears when the run produced per-atom data for at least two
  molecules.

The Per-atom tab answers a different question from the rest of the dialog:
not "which columns move together across the project" but "which *atoms*
differ between these two structures". Aspirin against salicylic acid shows
`+0` down the shared benzene ring and the real difference at the one oxygen
that changes — the ester against the phenol.

**The atoms are matched by structure, not by index.** Aspirin's carbonyl
carbon is atom 8 and salicylic acid's is atom 2; lining up index against
index would subtract an oxygen from a carbon and report a confident number
for it. Matching is by maximum common substructure, and aromatic bonds only
match aromatic ones — so benzene will not map onto a sugar chain, and a
comparison between molecules with nothing in common comes back nearly
empty rather than nearly identical.

Atoms with no counterpart are **left out and counted**, not shown as zero:
the note under the table says how many matched and reminds you that the
rest are exactly where the two structures genuinely differ. Categorical
properties (ring system, functional group) are shown but never subtracted —
the difference between two category ids is a number that means nothing.

**Virtual screening** docks every molecule in the project into one receptor,
one at a time, and ranks them. Take a target from File > Receptor Library
and the binding site comes with it. The scores rank ligands against one
receptor; they are not binding free energies and do not convert to a Kd.

---

<!-- help:structure-check -->
## The structure checker

The **Structure Check** panel says what is wrong with a structure, why it
thinks so, and — where a repair exists — offers it as a button. The light in
the status bar tells you there is something to look at; clicking it opens the
panel. `Ctrl+Shift+K` and **Edit ▸ Check Structure…** do the same.

Checks run on every edit, so what you are reading always describes the
structure in front of you rather than the one you had five edits ago.

### Red, amber and blue mean different things

- **Error** is reserved for structures that cannot exist — an impossible
  valence, two atoms drawn at the same point.
- **Warning** is for things a chemist does on purpose *sometimes*: a carbene,
  a net charge, an undefined stereocentre, a bond that looks too short.
- **Note** is information — an isotope label, explicit hydrogens, an
  expanded octet we accepted and want to explain.

A checker that called every deliberate drawing an error would teach you to
ignore errors, which is why the line is drawn there.

### "Definite" and "judgement"

Every finding says which it is. **Definite** means it follows from the
structure itself: a valence count is right or the periodic table is wrong.
**Judgement** means a threshold somebody chose is involved — bond lengths,
crowding, bond angles — and a perfectly good drawing can trip it.

There is no percentage anywhere in this panel. A "70% confident" on a
bond-length heuristic would be a number nobody measured.

### Where it disagrees with the drawing canvas

The 2D editor is Ketcher, and the red circles it draws come from Indigo's
valence model, which we cannot change or even read. So the panel is a second
opinion, and it says so when it differs:

- **Iron oxides.** FeO, Fe₂O₃ and Fe₃O₄ are all flagged in the canvas and
  are all fine. A transition metal has no defined valence, so main-group
  octet arithmetic does not apply to it.
- **Hypervalent iodine.** IF₇ is a real compound that RDKit itself refuses;
  the panel accepts it and cites the rule. I(CH₃)₆ is refused, because
  ligands are added in pairs and iodine reaches 1, 3, 5 or 7 but never 6.
  I(CH₃)₇ is refused for a different reason: iodine only reaches 7 with
  fluorine, chlorine or oxygen around it.

When a structure is accepted here but RDKit will not sanitize it, you get a
second, separate warning — because descriptors, naming and 3D generation all
go through sanitization, and "this is fine" followed by a page of blank
properties would be misleading.

**Edit ▸ Check Structure in the Editor (Indigo)…** opens Ketcher's own
checker if you want to see the canvas's reasoning directly.

### Fixes

Each fix says what it costs before you press it:

| Safety | Meaning |
|---|---|
| **Safe** | the structure means the same thing afterwards |
| **Reversible** | it changes the drawing, not the chemistry |
| **Lossy** | atoms or bonds go away |

"Keep the largest fragment" is lossy — on a salt it removes the counter-ion,
changing the compound's identity, formula and mass. Every fix goes on the
undo stack, so `Ctrl+Z` brings back exactly what was there.

### Oxidation states

Tick **Show oxidation states** in the panel — or **View ▸ Structure Display ▸
Show Oxidation States** — and the depiction labels every heavy atom. Iron(III)
oxide reads `Fe +3` and `O −2`; iron(II) oxide reads `Fe +2`.

They are labelled on *our* depiction rather than in the drawing canvas,
because the canvas is Ketcher and cannot be annotated. **Oxidation States**
is also a calculator in the Properties panel, where it renders the same way
every other per-atom property does.

**An oxidation state is a bookkeeping formalism, not a measurement.** No
instrument reads +3 off an iron atom. The rule is IUPAC's: give each bond's
electrons to the more electronegative atom, split bonds between like atoms
evenly, add the formal charge. It describes the structure *as drawn*.

#### It refuses rather than guesses

That refusal is the feature, and magnetite is why. Fe₃O₄ is one Fe(II) and two
Fe(III); the rule reports **+3, +4, +3** — inventing an oxidation state iron
does not have here, missing the mixed valence, and putting the wrong number on
whichever iron the structure happened to be drawn around. So instead of a
number you get the reason there isn't one.

Four situations are declined, each found by measurement rather than assumed:

| Declined | Because |
|---|---|
| Mixed-valence frameworks (Fe₃O₄) | the rule cannot resolve them, and its answer depends on the drawing |
| Transition-metal organometallics (Cr(CO)₆, ferrocene) | back-bonding is invisible to it — it gives Cr(CO)₆ a chromium of +6, where the answer is 0 |
| Electron-deficient bridges (the boranes) | a bridging hydrogen is not sharing a pair with either neighbour |
| Metal clusters | the bonding is delocalised over the metal framework |

Equally deliberately, four things are *not* declined, because the rule gets
them right: **Hg₂Cl₂** at Hg(+1) each, **methyllithium** at Li(+1),
**Grignards** at Mg(+2), and **Fe₂O₃** at Fe(+3) each. Refusing every
metal–metal bond would have thrown away calomel; refusing every metal–carbon
bond would have thrown away methyllithium. The line falls where the
measurements put it.

Ferrocene shows the "as drawn" point plainly. Written as an ion pair — a bare
Fe²⁺ beside two cyclopentadienide anions — it is a classical ionic description
and iron is +2, correctly. Written with iron bonded into the rings it is η⁵
coordination, which this rule cannot describe, and it is declined.

One limitation is documented rather than ruled on: a charge drawn on one atom
of a delocalised ring makes that ring's per-atom states depend on where the
charge was typed. A rule refusing "a charge on an aromatic ring" would also
refuse pyridinium, where the charge really is on the nitrogen, and nothing
here separates the two cases.

### It offers a redraw only when a redraw would help

Every other drawing complaint says something looks wrong. **Layout
suggestion** generates the alternative and compares, so it can tell "this
drawing is bad" from "this drawing is bad *and I can do better*" — and it
reports both counts rather than a score:

> A fresh layout would draw this with 0 crossing bonds instead of 2.

Morphine is the case that shows why it matters. Its standard depiction has one
bond crossing — that is the price of drawing a fused polycyclic flat — and
regenerating it still has one. So the crossing is flagged, and no redraw is
offered, because accepting one would cost you your layout and fix nothing.

A structure with 3D coordinates is never offered a flat redraw. Its bonds
cross in projection from most angles, and replacing real geometry with a
drawing is data loss rather than a tidy-up.

### Ignoring a check

Right-click a finding to **Fix** it, **Copy message**, or **ignore that check
for this molecule**. Query atoms, reaction templates and teaching examples are
drawn wrong on purpose, and there has to be a way to say so.

Ignoring is recorded, not hidden: the check reappears under **Not checked**
with "suppressed for this molecule", so a later reader can tell a waived check
from a passed one. It applies to that molecule alone.

### Checks that did not run

A structure that will not sanitize makes every aromaticity and stereo
question downstream of it meaningless. Rather than answer them badly, the
panel lists those checkers under **Not checked** with the reason — usually
RDKit's own sentence, which is normally the most useful thing available
about a structure it refuses.

---

<!-- help:solubility -->
## Solubility

The **Solubility** category predicts how much of a compound dissolves —
an intrinsic (neutral-species) value, a value at a pH you choose, a
Low/Moderate/High category, a pH–solubility curve, and a BCS
high-solubility screening estimate.

Everything here is **predicted, not measured**. The baseline model is ESOL
(Delaney 2004), whose error on a druglike test set is around 1.3 log
units — a factor of twenty. Treat it as a comparison between molecules
rather than a number to put in a protocol.

### Reading the numbers

Every value is computed in three units — logS, mg/mL and mol/L — because
the same solubility in different units is the single easiest thing to
misread. In the Results panel, the **Units** box above the report picks
which one you read: the chart, the rows, **Copy report** and a saved
picture all switch together, and nothing is run again. The panel remembers
the unit you chose for each result. (A result saved before this change has
no Units box and stays in the unit it was computed in; run it again to get
the choice.)

**The category is computed from the intrinsic value, not the pH-adjusted
one**, which is how the vendor defines those thresholds: below 0.01 mg/mL
Low, up to 0.06 Moderate, above it High.

### If your molecule is a base, the panel says so

ESOL **under-predicts bases by roughly half a log unit** — measured bias
−0.59 on the Solubility Challenge (n=27) and −0.42 on a second,
independent set (n=17). Any base carries a note saying the value is likely
**low**.

**The number is not silently adjusted for it**, and that is a deliberate
decision rather than an oversight. An adjustment was fitted and put through
a held-out test whose criteria were fixed in advance; the improvement could
not be distinguished from sampling noise, so it was not applied. You are
told about the bias and left to allow for it, which is worth more than a
constant nothing has validated.

**"Not distinguishable from noise" is not "there is no bias."** The bias is
measured, it replicates on two independent sets, and the adjustment does
remove it on the compounds used to fit it. What is missing is enough
*held-out* druglike bases to show it generalises. Acids and neutral
molecules are unaffected and carry no such note.

### Choosing a solvent

The **Solvent** parameter offers **92 solvents** — water first, then the
rest alphabetically. Water is the default and is the only one the pH
machinery applies to.

Outside water the answer comes from Abraham's solvation equation, and
**both halves are looked up rather than predicted**: measured coefficients
for the solvent, measured descriptors for your compound. That makes it
accurate where it answers and narrow in what it answers for:

- **A compound nobody has measured is refused by name.** There is no
  fallback to an estimated descriptor. If you see that refusal, the model
  genuinely does not know, rather than knowing badly.
- **Two literature sources that disagree too much are also refused.**
  Aspirin in toluene is a real case: the published descriptors differ
  enough to leave more than a factor of ten in the answer, so it declines
  instead of reporting the midpoint.
- **The aqueous error carries through.** The shift is measured; what it
  moves is still an ESOL prediction, so a non-aqueous answer is never
  more reliable than the aqueous one behind it.

**Acetic acid is not available.** It appears only in the source's
*predicted* coefficient set, of which the authors say the values should
not be taken "as gospel", so it is refused rather than guessed.

### What is water-only, and why

pH, the pH–solubility curve, the Low/Moderate/High category and the BCS
screen are all **aqueous concepts**. Henderson–Hasselbalch, the pKa values
behind it, the vendor's thresholds and the ICH M9 window are every one of
them defined on water.

So a non-aqueous solvent gives you an intrinsic solubility and nothing
else — the category reads *"Not applicable outside water"* and the BCS
line says *ICH M9 is defined on aqueous media*. Those are deliberate
refusals, not missing features: a pH curve for a compound in hexane would
look authoritative and mean nothing.

### pKa, and supplying your own

The pH-dependent half needs pKa values. It uses the pkasolver sidecar when
it is installed, and you can **type your own** into the pKa field
(`3.49`, or `4.8, 9.4` for a diprotic) — a measured pKa always beats a
predicted one, and a manual entry overrides the predictor.

**An ampholyte gets a species-weighted pH curve when pKa values are available; a salt is refused.**
The independent-site Henderson–Hasselbalch product would treat the uncharged
tautomer as the undissolved form and put the minimum in the wrong place. The
profile instead uses each protonation state's own predicted solubility, weighted
by how much of that state is present at that pH, and names that this is an
extrapolation of ESOL/AqSolDB onto charged structures. Without pKa values you
still get the intrinsic estimate and a row saying why the curve is withheld. A
drawn salt is already the species the correction models forming, so it is
refused rather than given a plausible curve for a different compound.

### The BCS line is a screen, not a classification

ICH M9 requires solubility established **experimentally** over pH 1.2–6.8
at 37 °C, using the lowest measured value and the highest single
therapeutic dose. Everything here is predicted at no defined temperature.

It reports PASS or FAIL only when the answer holds across the whole range
the model can justify, and **UNDETERMINED with a reason** otherwise — no
dose given, no pKa available, or the bounds genuinely straddling the
criterion. Dose number addresses only the solubility half of BCS;
permeability is a separate measurement entirely.

---

<!-- help:regulatory -->
## Regulatory screening

The **Regulatory** category in the Properties panel screens a structure
against the regulatory rulesets that ship with the application, and reports
what matched, from which instrument, and how confident that reading is.

It answers **"what frameworks appear to apply to this structure?"** — not
"is this legal?". That distinction runs through the whole feature, and the
wording follows from it.

**The result never says "not controlled", and never says "compliant".** It
says *"No matches in the N rulesets consulted"*. Those are different
claims: the first is a legal conclusion the application is in no position
to reach, and the second would be read as one. What the engine actually
knows is which rulesets it loaded and what they did or did not match.

Each finding carries:

- the **authority and instrument**, with the section cited and a verbatim
  quote of the legal text
- the **match type** — `identity` (this exact substance), `structural_family`
  (the regulation defines a family and this is in it), `analogue` (close to
  a listed substance, explicitly *not* a determination), or `precursor`
- a **confidence** — `exact` where the regulation is itself a structural
  specification and the pattern transcribes it, `verified` for a named
  substance whose identity was checked against the primary text,
  `approximate` for a reading of prose that structure cannot fully carry,
  and `requires_review` for anything unresolved
- for a **precursor**, the legitimate uses it also has. Most listed
  precursors are ordinary reagents — thionyl chloride converts acids to
  acyl chlorides, triethanolamine is in a great deal of cosmetics — and a
  finding without that context reads as an accusation
- the **atoms that matched**, rendered through the same per-atom colouring
  the rest of the panel uses

**Near misses are reported as a predicate checklist**, and they are the most
useful part for a legitimate user, because regulatory boundaries are exactly
what a plain "no match" hides. Diisopropyl fluorophosphate screened against
the chemical-weapons ruleset returns no match *and* an explanation:

```
No matches in the 3 rulesets consulted
Near miss: Alkylphosphonofluoridates (Schedule 1, A.1) - has phosphoryl
  (P=O), P-F bond, O-alkyl ester, total carbons <= 10; lacks P-alkyl is
  methyl, ethyl, n-propyl or isopropyl
```

That is the real distinction — DFP genuinely is not Schedule 1, and the
missing P–C bond is why. Sarin, which has it, matches. Near misses are
capped at three, because past that the list stops explaining and becomes a
catalogue of everything the structure is not.

A near miss is only offered when at least one predicate actually matched
atoms in your structure. Without that rule, ethanol came back as a near
miss to a nerve-agent schedule on the strength of a numeric bound it
happened to satisfy, which is worse than saying nothing.

**Coverage is stated, not implied.** The count of rulesets consulted is in
the result, each ruleset's own limitations appear beside it, and every
registered domain with no ruleset loaded is listed as NOT checked. What
ships is only what could be verified and lawfully redistributed, so the
honest reading of a clean result is "these rulesets did not match", never
"nothing applies".

### Screening as of a past date

**Screen as of** (in the calculator's settings, blank by default) answers
*"was this listed when the sample was made"*. Give it a date as
`YYYY-MM-DD` and rules that took effect after it are withheld — including
from the near-miss list, so the screen never tells you a structure is one
feature away from an entry that did not yet exist.

Leave it blank and nothing changes: every loaded rule is screened, exactly
as before the field existed.

The result says which date it used, and each ruleset's coverage line says
what that date cost it — `4 of 14 rules withheld, effective after
2020-06-06; 10 applicable`. A screen that quietly dropped rules and still
reported "no matches in the 4 rulesets consulted" would be telling you far
less than it appeared to.

Three things to know before trusting a dated answer:

- **It reports when a rule *started* applying, and nothing else.** No
  ruleset here records repeal or expiry, so a substance since removed from a
  schedule still appears at any later date.
- **A ruleset with no dates is not constrained by yours.** The DEA list
  records none, so its 47 rules are reported whatever date you ask for. The
  coverage line says so; it is not confirmation that they applied then.
- **A date the application cannot read is refused**, not quietly ignored.
  The screen does not run and tells you why, because handing you today's
  answer to a question about 2019 would be worse than handing you nothing.

**What ships today is all three CWC schedules and the US DEA listed
chemicals** — two of the twelve registered domains. The other ten are
still empty and say so on every screen. Expect ordinary chemicals to appear: Schedule 3
lists phosgene, hydrogen cyanide, thionyl chloride and triethanolamine, all
of them large-scale industrial chemicals, because the schedules exist to
mark what gets declared and verified rather than what is forbidden. A
match is a listing, not an accusation, and the panel is worded that way.

---

<!-- help:naming -->
## Naming

Structure-to-name works offline. Known compounds resolve against PubChem
when you have network; everything else is named by the vendored
deterministic IUPAC engine, and every generated name is verified by parsing
it back with OPSIN before you see it.

A name that parses back to a **different tautomer** of the same compound
(metformin is the usual case) is still shown, with a note saying so. That
note is not about stereo wedges to hydrogen: the 2D editor writes those as
explicit H atoms, OPSIN does not, and the checker treats that as the same
drawing.

Names carry their **source** and whether they are `exact`, `derived` or
`parsed`. They are never merged into one unattributed answer — if two
sources disagree, you see that.

The reverse direction (paste an IUPAC name, get a structure) is available as
an import affordance, via OPSIN. Both directions need Java, installable from
External Tools.

---

<!-- help:menus -->
## Where things live in the menus

Following the reference editor, **Edit** is about the document and **Structure** is about
the structure:

| Menu | Holds |
|---|---|
| **Edit** | Undo/redo, Copy Structure As, Paste Structure, Duplicate, Rename, Settings |
| **Structure** | Aromatize/Dearomatize, Layout, Clean Up, explicit hydrogens, CIP stereo descriptors, Generate Conformers, Check Structure |
| **View** | Which panels are shown, and 2D Structure Display toggles |
| **Tools** | ORCA Geometry Optimization, Periodic Table, Identify Structure Online, Virtual Screening, External Tools |

The structure operations used to sit under Edit, between "Redo" and "Copy
Structure As", where neither group was easy to find.

**A few commands carry a small icon.** New, Open and Save Project, Undo, Redo,
Recalculate Now, Settings, Exit and Help for the Current Panel have one beside
their name; every other entry is text only on purpose. The icons are drawn in
the colour of the menu text, so they follow Light and Dark and grey out with a
disabled command. They are decoration: the name and the shortcut are what
identify a command, and nothing about them can be changed.

**Several things are deliberately reachable more than one way.** Check
Structure is on the Structure menu, on the Project Explorer's right-click menu,
and by clicking the status-bar indicator. Copy SMILES is on the Edit menu and
the right-click menu. The menu bar is how you find out something exists; the
right-click is how you use it afterwards. Copy SMILES was reported as missing
back when it lived in only one of the two.

---

<!-- help:periodic-table -->
## The periodic table

**Tools ▸ Periodic Table…** opens a reference table. It stays open while you
work, and selecting an element shows:

- its electron configuration, in the conventional shell order (iron reads
  `[Ar] 3d⁶ 4s²`, not the order the shells are filled in)
- group, period, block and category
- relative atomic mass, van der Waals and covalent radii
- Pauling electronegativity
- the oxidation states it is commonly found in
- **its naturally occurring isotopes, with abundances** — ⁵⁶Fe 91.75%, and so on
- **its melting and boiling points**, where anybody has measured them

The facts, the atom drawing, the isotopes and the decay chain are
**separate tabs** under the grid, so none of them squeezes the others —
the facts table used to lose its last rows off the bottom.

Above the grid, **Colour by** changes what the cell colours mean. Element
category is the default; there is also block (s/p/d/f), state at 25 °C
and 1 bar, **radioactivity** and the **longest-lived radioactive
isotope**, and heatmaps over electronegativity, both radii, atomic mass
and melting point. In a heatmap each cell prints its value as well, and
an element with no accepted value gets its own swatch rather than the
bottom of the scale — several elements genuinely have no Pauling
electronegativity, and fifteen have no measured melting point. The legend
under the grid always states the property, its range, the scale and the
units.

One row is worth reading carefully. **Valence states RDKit will fill** is
not a curated chemistry reference: it is the model the app uses to decide
implicit hydrogens, and read as chemistry it is inconsistent across a
group — chlorine and bromine list one state each where iodine lists
three. The chemistry claim is the **Common oxidation states** row below
it.

That last one is the part most periodic tables in drawing programs leave out.
It came free: RDKit's own tables carry the full abundance data, so none of it
is hand-entered.

**There used to be two of these, and now there is one.** The 2D editor's
toolbar has a periodic table button of its own; pressing it opens *this*
table. Before, it opened Ketcher's plainer one, and which table you got
depended on which button you happened to press — reported, reasonably, as
the periodic table having "reverted to vanilla".

So it draws as well as explains. **Insert into drawing** arms the 2D
editor with the selected element: press it, then click the canvas where
the atom goes. That is the same gesture the editor's own table used, so
there is one way an atom reaches the canvas rather than two. The dialog
stays open, because placing three heteroatoms should not mean reopening
it between each.

**Query atoms are the one thing it cannot do.** Any-atom, and list /
not-list forms, are drawing constructs a reference table has no way to
express; the editor's own tools still place those. The dialog says so
rather than leaving you to find out.

### Isotopes

The **Isotopes** tab lists every nuclear state of the selected element:
mass number, natural abundance, half-life, decay modes with their
branching ratios, and spin and parity. Uranium opens with U-238 at
99.2742% and 4.46 Gy; carbon leads with C-12, C-13 and C-14.

Setting an isotope used to mean the editor's Atom Properties dialog and
typing a mass number blind. Select an atom in the 2D editor, pick a row,
and **Apply to selected atom** writes it — or tick *all … atoms* to
label every atom of that element in the **same undo entry**.

**Metastable states are listed, and cannot be applied.** Technetium shows
Tc-99 and Tc-99m as separate rows, with the trailing letter written the
way NUBASE writes it — `m`, `n`, `p`, `q`. A molfile records a mass
number and has no place for a nuclear state, so writing Tc-99m would
produce Tc-99's bytes and everything downstream would treat it as the
ground state. **Apply is therefore disabled on an isomer row and says
why** — its half-life and decay modes stay on screen, because reading
them is what the tab is for.

Carbon's list ends with four rows suffixed `i`. Those are isobaric
analogue states; NUBASE lists them with no measured half-life, and they
are shown rather than filtered because deciding what you may see would be
this application editing its source.

**Your conformers survive it.** Labelling an atom C-13 moves nothing and
breaks nothing, so the geometries you generated are still geometries of
the labelled structure. Any other edit still clears them.

**A mass number cannot cross elements.** The table is something to browse,
so you can easily be reading carbon's isotopes with an oxygen selected —
the button is disabled and says which element is which, rather than
quietly offering you O-14.

Marks in the table are not decoration. `>` and `<` are bounds, `~` is
approximate, and *(estimated)* means the value comes from systematics
rather than from measurement. A branching marked *(unconfirmed)* is a
decay nobody has quantified — not one that never happens.

The data is NUBASE2020, shipped as a snapshot beside the generated table
so it can be regenerated exactly; see `docs/SOURCES.md`.

### Decay chains

The **Decay** tab draws where the selected element's longest-lived
radioactive isotope ends up, on the **chart of the nuclides** — neutrons
across, protons up, which is the layout every textbook uses. Alpha decay
is then two cells down and two left, beta-minus one up and one left, so
uranium-238 comes out as the staircase it is drawn as in books.

Line weight is the branching ratio. **Nothing is left out** — uranium's
double beta-minus to plutonium-238 runs at 2.2×10⁻¹⁰% and is still there
as a hairline. Without the weighting the picture was unreadable: cluster
emissions jump enormous distances on this chart, so a handful of
essentially-never decays drew lines across the whole width while the real
series was a faint zigzag underneath.

Colour is the kind of decay, and the legend under the chart shows each
family in its own colour.

Click any box to follow the chain from there. **Insert this nuclide into
drawing** arms the canvas with that element and its mass number
together, so placing it deposits the isotope you were reading about.

**A dashed line means the daughter's state was assumed.** NUBASE records
which decay a nuclide undergoes and not which state of the daughter it
populates, so drawing a chain at all means choosing one — this
application draws the ground state and marks every edge where it did. The
legend says so under the chart. The one exception is an isomeric
transition from a first metastable state: there is only the ground state
below it, so nothing is being assumed and the line is solid.

**Isomers stack inside their cell.** Technetium-99m sits directly below
technetium-99 in the same square, because the chart's position is fixed
by the neutron and proton numbers and both states share them. Their
transition is drawn in its own colour, since it goes nowhere on the chart.

**Insert this nuclide into drawing** places the *isotope*. Clicking it on
silver-108m adds Ag-108, and the button says so — a molfile records a mass
number and has no place for a nuclear state, which is the same limit the
Isotopes tab's disabled **Apply** explains.

Three honest limits. **One decay in the whole table is refused rather
than drawn**: palladium-126p records a beta decay without saying whether
it is beta-plus or beta-minus, and the sign is exactly what decides where
the daughter goes — inferring it would be this application supplying
physics the source declined to. A few nuclides are marked stable in
NUBASE while also carrying a decay nobody has ever observed — lead-206
among them — which is why the chart continues past lead into mercury, and
why the status line says which stable nuclides a chain *reaches* rather
than where it "ends". And spontaneous fission has no single daughter, so
those branches stop with the reason written on them.

### The atom, drawn

Above the facts table the selected element is **drawn**: shell rings around
a nucleus labelled with its protons and neutrons, and the same
configuration again as orbital boxes with spin arrows — `1s ↑↓ | 2s ↑↓ |
2p ↑ ↑ ↑`. The picture sits above the table rather than below it because
the configuration string in that table is the same information, and a
diagram explaining a line of text belongs beside it.

**The + and − buttons make ions**, and this is the part worth knowing
about. Removing an electron does *not* take one off the end of the written
configuration, because that is wrong for exactly the elements people try
first:

    Fe     [Ar] 3d⁶ 4s²
    Fe²⁺   [Ar] 3d⁶        ← 4s empties first, though it filled last
    Fe³⁺   [Ar] 3d⁵

**The diagram says where each configuration came from** — one quiet line,
so you can tell a curated value from a derived one without the interface
making a fuss about it. In practice every *ion* currently reads "general
ionisation rule": the rule was checked against 23 ions and got all of
them, so there was nothing left for a lookup table to correct and it
ships empty. Neutral atoms are the curated ones, anomalies included —
chromium is `[Ar] 3d⁵ 4s¹` and copper `[Ar] 3d¹⁰ 4s¹` because the shipped
element data says so, not because a rule derived it.

It also reports an **isoelectronic noble gas** where there is one: Na⁺, F⁻
and O²⁻ are all isoelectronic with neon. Fe²⁺ gets nothing, because
matching an electron count is not the same as being isoelectronic with
something noble — 24 electrons would make it "isoelectronic with
chromium", which is true and not what the control is offering.

**The neutron count belongs to an isotope, not an element**, so it is
labelled with the isotope it came from — silicon's nucleus is drawn with
14 neutrons and says "most abundant isotope, ²⁸Si".

An element with **no naturally occurring isotope** — technetium,
promethium, polonium, astatine and everything from radon upwards except
thorium and uranium, 34 of the 118 — still gets its protons drawn, and
the caption says why there is no neutron count beside them. It used to
draw no nucleus at all and report only the electron count.

Each ring is labelled with how many electrons are on it (uranium reads
2, 8, 18, 32, 21, 9, 2), which stays readable when a 32-electron shell
is too dense to count.

### It says when something is not known

Oganesson has been made a handful of atoms at a time. Its common oxidation
states are **not established**, it has **no accepted electronegativity value**,
and it has **no naturally occurring isotopes** — and the table says each of
those in words, because a blank row would read as a bug rather than as a fact.

Technetium is the more familiar case: element 43 has no stable isotope, which
is why there is a gap in the table where you would expect one.

Iron reads "no defined valence", which is normal for a metal and is the same
fact the structure checker acts on when it declines to do octet arithmetic on
iron oxides.

Colour marks category, but never on its own — the category is written out in
the detail pane and in every cell's tooltip.

---

<!-- help:settings -->
## Settings

**Edit ▸ Settings…** (Ctrl+,) holds every preference in one window, with a
list of sections down its left side, under two headings (**Window** and
**Calculations**; a heading is not a page, and the arrow keys step over it). Changes apply as you make them, so
there is no OK button. The exceptions are lowering the number of versions
kept, and setting a history cap that would drop rows, which ask first.

- **Interface size.** Beside the colour scheme: **Default** (your system's own text
  size), **Larger** or **Large**. It applies at once, to every panel, dialog and table;
  the 2D editor and the 3D viewers keep their own zoom, and printed or exported
  documents are not changed. It is separate from Windows' display scaling and adds to it.
  At Large the one-line status beside **Run selected** can be cut off; hover it for
  the whole text, or widen the Properties panel.
- **Appearance.** The colour scheme: **Follow the system** (the default), **Light**
  or **Dark**. Follow the system is light or dark as Windows is and changes when
  Windows does; Light and Dark keep that scheme whatever Windows is set to, the
  window's title bar included. The same choice is in **View ▸ Theme**, and the
  checked entry there is the choice you made, so Follow the system stays checked
  while the window happens to be dark. It applies at once. The 3D viewer follows;
  in the 2D editor the toolbars, the editor's own dialogs and the drawing area go
  dark, bonds and carbon labels turn white, and atom colours (nitrogen blue,
  oxygen red), selection and hover stay exactly as they were, as does a picture
  you export; the macromolecule viewer's canvas and its side panels go dark too,
  and the structure keeps its own colours.
- **Panels.** By default, choosing a panel from the rail hides the other
  right-hand panels in its area, so the one you chose gets the whole column.
  A panel you have dragged somewhere else, or floated, is never hidden. Turn
  this off and choosing a panel only shows it: the others stay open beside
  it, and each closes from its own title bar.
- **Recovery.** Shortly after each change (5 seconds by default, 1 to 600),
  a copy of an unsaved project and its results is written under the data
  folder. It is offered back at the next launch if the app closed without
  saving, and saving removes it. Turning copies off stops new ones being
  written; a copy already written is still offered.
- **Recalculation.** When results are recomputed after you draw. **After I
  pause** (the default) waits until no edit has arrived for a delay you set
  (800 ms by default, 0 to 5000; every edit restarts it, so a burst of edits is
  one recomputation). **While I draw** recomputes as soon as the application
  is free, at most once per moment. **Only when I ask** never recomputes by
  itself: results read *Stale* until you use **Tools ▸ Recalculate Now** (F5).
  In every mode the results are marked *Stale* the instant you edit, because a
  result for a structure that is gone is not current; this only decides when
  they are refreshed. Undo, redo and importing always recompute at once, and
  so does selecting another molecule. Recomputing fifty results for every bond
  drawn is what made drawing lag.
- **Results.** Two different retained things. How many versions of each
  molecule keep their results in memory, 8 by default (the cache). The
  drawing and its 3D conformers are counted separately, so a new conformer
  search never pushes out the results of the drawing you are still looking
  at. Undoing back to a version that is still kept shows its results
  without recomputing. Lowering the number removes the older results
  straight away, after telling you how many. Your molecules and undo are
  not affected. A saved project holds only each molecule's current cache
  results, whatever this is set to. Below that, how many historical
  property runs to keep per molecule — Results history whose structure no
  longer matches. 0 (No limit, the default) does not drop anything. Runs
  that still match this drawing or conformer are not counted, and Quantum
  jobs are not limited here. Changing to a number that would drop rows
  asks first, with how many runs and molecules would go.
- **Calculators.** Some calculators are not offered in the Properties panel
  by default, because they refuse most of what people draw or need inputs no
  structure can supply: **Thermophysical Properties (Joback)** has no group
  for a ring tertiary amine, so it refuses RDX, HMX and many drugs while
  running TNT and PETN; **Boiling Point (Stein–Brown)** is the 85-group
  boiling-point table that does cover those ring amines (Joback’s other ten
  properties stay refused); and **Detonation** is a specialist estimate that needs
  a loading density and a measured enthalpy of formation. Properties says how
  many are hidden ("N calculators hidden by default — Settings…", which opens
  this page). Here each is named with its support level, **why** it is not
  offered, what it covers, and a **Learn more** button that opens its own
  section of the [calculator reference](CALCULATOR_REFERENCE.md). One setting
  offers all of them; a tick beside a calculator offers or withdraws just that
  one, and always wins; **Reset to defaults** forgets both. This changes only
  what is offered — nothing is run or removed, the Help for a hidden
  calculator stays available, and results already computed stay readable.
- **Drawing.** Whether a number key over a hovered bond sets its order (on by
  default; see the drawing section above). Off hands the keys back to the
  editor, which does nothing with them over a bond.
- **Keyboard.** Every menu command with the shortcut it holds (Search facts and the
  Command Palette too), in one collapsible section per menu, in the order the menus
  show them (File, Edit, ..., then Tools > Calculators and so on). Click a heading to
  open or close it, or use **Expand all** and **Collapse all**; which groups you left open
  is remembered, and **Reset layout** goes back to only the first being open. Searching
  opens the sections that match and hides the rest, and is only a temporary view: clearing
  it puts the groups back as you had them. Click a box and press the combination you want; it applies
  at once and is remembered. The ✕ in the box clears a command's shortcut, **Reset**
  puts one back to the shortcut it shipped with, and **Reset all to defaults** puts
  every one back. A combination another command already uses is refused, and the page
  names that command so you can clear it first; a combination needs Ctrl, Alt or Meta
  (or is a function key), because the drawing canvas uses the bare letters and digits.
  These are the window's shortcuts only: the keys typed while drawing belong to the
  editor and are not changed here. The search box narrows the list by name or by
  shortcut.
- **Quantum chemistry.** Two choices, both about the Fukui functions (see the Fukui paragraph in the
  quantum chemistry section); each applies to the next Fukui run, and results already computed are not changed.
  **Include f+, f0 and the dual descriptor for an anion** (on by default): a species that is itself an
  **anion** gets them from a dianion that no basis set binds. They are the least trustworthy numbers the
  calculator gives, and the result says how far above the anion the dianion lies. f- does not depend on
  them, because the dianion is run last: if it does not converge you get f- and a sentence saying why.
  Untick it to run only the anion and its neutral radical; neutral molecules and cations always get all four.
  **Look for other states of the cation** (on by default): three more ORCA jobs start the cation from the
  neutral's orbitals with the electron taken from the HOMO-1, HOMO-2 and HOMO-3, f- is read from the lowest
  state found, and the result says when another state lies within 0.5 eV and how far its f- is. Untick it to
  run the one cation job as before, which reaches whichever state ORCA's SCF falls into; the result then
  says no search was run.
- **File dialogs.** Each kind of file dialog opens where it was last used:
  projects, molecules, and macromolecules with crystal structures. **Forget**
  sends one back to your Documents folder.
- **External tools.** The twelve pages described [below](#external-tools).

---

<!-- help:external-tools -->
## External tools

**Edit ▸ Settings… ▸ External tools** opens on a **Setup guide** and lists twelve
pages down the left, under headings so that all of them show at once: the guide;
**Programs** (AutoDock Vina, ORCA, Psi4, xtb, AiZynthFinder, Knowledge Vista);
**Python environments** (pkasolver, ADMET); **Downloads** (Java (Temurin), NMR
Database); and **Disk** (Storage). The arrow keys step over a heading.
**Tools ▸ External Tools…**, and the Configure buttons on the Docking and Quantum
Chemistry panels, open the same window at the right page.

**The Setup guide answers "which of these do I need?"** Each tool has a row that
says what it is, what stops working without it, whether it is Recommended,
Optional or Advanced, the one next thing to do, a link to get it, and its status
right now (read from that tool's own tab). **I want to** narrows the list to the
tools one task needs, such as docking or quantum chemistry. Nothing here is
required: the application works without any of them, and each adds a group of
features.

Each tab tells you what is currently detected, installs or configures the
tool, and has a **Test** button that runs the tool for real rather than
checking a file exists — ORCA's runs a two-atom calculation and reports the
version it got back, Vina's runs `--version`, pkasolver's predicts acetic
acid's pKa. A path that exists proves nothing; these prove the tool works.

**Locate Installed** searches the usual install locations for you. It *runs*
each candidate before accepting it, which matters more than it sounds: "ORCA"
is a common name, and on a real machine this search found an unrelated
`Orca.exe` in a Windows Installer cache before the right one.

**AiZynthFinder** is the synthesis planner. **Set Up Automatically** builds a separate Python 3.12
environment, installs the planner (with `pyarrow` pinned below 21, without which a fresh install
does not import), and runs its `download_public_data` command after showing the size and asking
first — about 1 GB for the environment and 750 MB for the public USPTO models and ZINC stock.
The tab has two paths, the **Python** of that environment and the **configuration** file
(config.yml), which setup fills in; Browse still accepts an environment you already have (the
environment folder, not a GitHub source zip). **Test** runs a real search of aspirin for a few
iterations (the start-up alone takes about 20 seconds) and stops at the first thing it can name: a
Python that is missing or has no AiZynthFinder, a configuration that will not read, or a policy
model, template file, filter or stock that is not where the configuration says (each checked on its
own, by file name). By default it uses the `uspto` policy, the `zinc` stock (or the first the file
lists) and no filter, the configuration the project's benchmark ran. A search needs 2.75 GB of
memory with a small stock and up to 5 GB with ZINC. A route it proposes is a hypothesis from a
program trained on patent reactions, with no conditions or yields.

**Knowledge Vista** is the one optional extra: a separate program (`kv`) that
keeps track of where a library of PDFs is, by what the files contain, so a paper
is still found after its file is renamed. Nothing in OpenChem Studio depends on
it. The tab records where `kv` is and its **Test** asks the program what it is
and which integration protocol it speaks; the app is not told anything about
your library and sends it no documents.

**Remove from Disk** appears only where this app installed the tool itself.
Vina it downloads, so it can remove it — and if you pointed the path at your
own Vina instead, it leaves that alone and says so. ORCA has no Remove button
at all: you installed it, so nothing here will delete it.

**ORCA is the one tool this app cannot fetch for you.** Its licence does not
permit automated or redirected downloads, so that tab offers a link to FACCTS'
customer portal rather than a Set Up button that could only apologise.

Storage lets you move the data directory and uninstall any sidecar.

None are required. The features they unlock degrade to a labelled "not
installed" state.

---

<!-- help:plugins -->
## Plugins

Four plugins ship: **AI Assistant**, **Database Search**, **Reaction
Prediction** and **Synthesis** (see its own section). Enable or disable them from the plugin manager. Each has a panel in the right-hand rail with its own **?**, which opens the section below.

Plugins are loaded as source from a `plugins/` directory beside the
application, so you can add or edit one without a Python install. They
extend the app through the same interfaces the core uses — descriptor
providers, calculators, panels, importers — rather than through a separate
lesser API.

See [PLUGIN_SDK.md](PLUGIN_SDK.md) to write one.

<!-- help:plugin-ai-assistant -->
### AI Assistant

The AI Assistant opens from **Plugins > Open AI Assistant** (its panel is in the
right-hand rail under *Compare and Extend*). Choose a provider and click
**Configure...** first; a provider that needs an API key says so until one is stored.
When the provider can use tools (an Anthropic or OpenAI-compatible one; the Claude
CLI cannot) the assistant reads the results stored for the selected molecule and can
run the quick calculators itself, recorded in your project like ones you ran. Anything
slow, any molecule above 41 heavy atoms and anything unclassified shows a preview with
**Approve** and **Cancel** first, and nothing starts until you press one. A calculator
that runs from its own panel and is not one ORCA job (Vina, bond dissociation, tautomers) is described, with what it needs and whether
this machine is ready, and you start it from that panel. A single ORCA job (single point, optimization, optimization with frequencies, NMR, NMR with coupling, hardness and softness from energy differences, interaction breakdown) or a tautomer distribution (the card says how many ORCA jobs the enumeration gives, uses the default conformer search, and leaves the Full ORCA conformers choice to the Tautomers button) or Fukui functions (an experimental calculation: the card says how many ORCA jobs it is and that it did not pass its own checks; closed-shell species only) or NMR on the tautomers of a tautomer distribution you have already run (the card names that run, the tautomers and the number of NMR jobs, takes the representative conformer of each tautomer, and needs a finished distribution and an ORCA program) or a proton affinity or a bond dissociation enthalpy (which have a fixed protocol, and whose cards say how many ORCA jobs they are and whether the molecule is one the benchmark measured; a bond dissociation card also lists the X-H bonds it would compute, six when there are more (an O-H, N-H or S-H before a C-H), and says which it leaves out, since choosing particular bonds is done with the Bond dissociation button) it can ASK for: a card appears with the molecule, the method and basis, the charge and multiplicity and what the job costs, and ORCA starts only if you press **Approve**. It then runs in the Quantum Chemistry panel by that panel's own rules, where you can follow and cancel it, or press **Stop job** on a card in the assistant's panel, which cancels it the same way; the assistant is told how it ended with your next message. It can also read the ORCA jobs you have already run for the selected molecule: which calculation, the method and basis, whether the job finished, failed or was cancelled, what it warned about, and, for a job it is asked about, the numbers it produced (an infrared analysis as its modes). It cannot approve or stop a job (the Stop job button is yours too), and it is never sent the structure that went to ORCA. What it asked for, and what
became of it, is listed under the conversation. It can also read the goal wizard's table (which calculators the
application pairs with a question such as "where is the charge"), as a suggestion rather than a protocol. It can also read the **derived scores** you
defined (their names, formulas and values for the selected molecule; never the owner or the note), and says so when one cannot be worked out. It cannot save or change one, but it can propose a new one: a card shows the formula, what each
input reads, the unit and what it gives for the selected molecule, and nothing is saved unless you press **Approve** (it is then saved with the assistant
as its owner, and you change it in **Tools > Derived Scores** like any other). It can ask to search for synthesis routes to the selected molecule: a card names the molecule, its structure and the policy, stock and filter the planner would use, and the planning program starts only if you press **Approve** (the application's regulatory check then runs first and can decline to plan; the assistant is told only that it was not planned, never why). When the search ends the assistant is told with your next message, and it can read the stored plan: each route's steps, the route's own consistency checks and the rule ids of any regulatory alerts (not the names of what they list; those are in the Synthesis panel). A route is a hypothesis from a program, and the assistant is told to give no conditions, reagents or yields, because the planner gives none. Those results, a score's name and formula, and any synthesis plan the assistant reads, are sent to the provider
as part of the conversation, and a note under the box says where. **Plugins > Explain
Stored Results** asks it to explain everything stored for the selected molecule.

<!-- help:plugin-database-search -->
### Database Search

Searches **PubChem** and **ChEMBL** for a compound and brings a result into the project as a new molecule. Open it from **Plugins > Search Chemical Databases** (the panel is in the rail's *Compare and Extend* group).

Type a name, a SMILES or an InChIKey, say which of the three it is in the second box, choose the source in the box after **in:**, and press **Search**. The table lists each hit with its source, its identifier there, its name, formula, molecular weight and SMILES. Select a row and press **Import as new molecule**: the structure is read from the SMILES into a new molecule of your project, named as the database names it (PubChem's IUPAC name or "CID" and its number; ChEMBL's preferred name or its identifier), and nothing in the project is replaced.

It needs the network, and what you typed is sent to that database. It is a lookup, not a calculation: the application does not check the database's answer, so a hit is the database's record (a name can match a salt, a mixture or a different stereoisomer than the one you meant), and a source that is busy or slow says so in the line under the box ("rate limit reached", "timed out") rather than returning nothing. A hit with no SMILES is left out.

<!-- help:plugin-reaction-prediction -->
### Reaction Prediction

Proposes products for one or two reactants. Open it from **Plugins > Predict Reaction Products**; with a molecule selected, its SMILES is filled into **Reactant 1**.

Enter the reactants as SMILES (the second is optional), choose a **Method** and press **Predict**. The table lists each proposed product's SMILES, where the proposal came from and a confidence, and **Add as new molecule** puts the selected product in the project, named "Predicted product".

Two methods are offered. **Templates** is always available and needs nothing set up: it applies a small library of named reaction patterns (two ship, Fischer esterification and amide coupling; a `reaction_templates.json` of your own in the application's data folder, and patterns another plugin registers, are added to them). It is deterministic and it gives no confidence, because a pattern match is not a scored prediction and a number would be invented; the Confidence column is blank. A reaction no pattern covers returns nothing, which says the library does not cover it and nothing about the chemistry. The **remote API** method sends the reactants to a prediction service you name under **Configure...** (a base URL and a key) and shows the confidence that service reports; the application does not validate it, and the reactants leave your machine.

Either way a product is a proposal, not a result: no conditions, yield or by-products are given, and nothing here checks that the reaction works. For routes to a molecule rather than products from one, see the **Synthesis** section.

---

<!-- help:surprises -->
## Things that surprise people

- **The Properties panel's NMR row is the instant empirical estimate.** Real
  ab initio NMR is in the Quantum Chemistry panel.
- **Shape and Geometry descriptors need a conformer.** They show a "needs a
  conformer" state with a button rather than silently reporting nothing.
- **"Min/max projection area" is searched over every viewing direction.**
  The area at each direction is exact (the union of the atoms' circles); which
  direction is the extreme is found by sampling the sphere and refining the
  best, and the fact says how many it looked at. Until 2026-10-10 it was
  measured on the three principal planes and read a little high (benzene's
  smallest shadow was 20.07 Å² there and is 18.75 Å² searched); a result saved
  before that is kept beside the new one, labelled as the previous method.
  The "radius" is the circle that encloses the shadow, and the "size" is the
  molecule's extent along that view, surface to surface — the vendor defines
  neither, so each fact states what it means here.
- **Geometry takes options, and every one works on a copy.** Energy unit
  (kcal/mol or kJ/mol — the same energy, converted); optimise before the MMFF94
  energy and/or before the projections, at a chosen limit; use the lowest-energy
  of several generated conformers (never the global minimum: the fact says how
  many were tried, and a repeat gives the same answer); and a multiplier on the
  van der Waals radii for the projections. The conformer on screen is never
  moved, so the axes are drawn only when the numbers were measured on it.
- **Molecular Surface Area (3D) takes a solvent radius and a pH.** The probe is
  1.4 Å (water) by default. Asking for the major microspecies at a pH moves
  protons on the stored conformer — every heavy atom stays where it was — and
  the report says whether that changed the structure. It also reports the van
  der Waals surface area. **Areas computed before 2026-10-10 were too small**
  (ethanol 97 Å² against 199): the program gave every atom a radius of zero.
  They are kept in a saved project, labelled withdrawn, and not shown as the
  current result.
- **Three force field energies are shown, and none of them is comparable
  to another.** MMFF94, UFF and Dreiding are three different scales. Use
  one of them to compare conformers of the same molecule; comparing
  across the three, or between two different molecules, says nothing.
- **The Dreiding energy is computed here, not by a library.** No Python
  chemistry package implements Dreiding, so it is implemented from the
  1990 paper and checked against all eight rotational barriers that
  paper publishes. It leaves out charges and hydrogen bonds — as the
  paper's own reported results do — so read it as conformational strain
  rather than as an interaction energy.
- **Nothing computes over the network or spends real CPU without you asking.**
  PubChem lookups, ORCA jobs, docking and conformer generation are all
  explicitly triggered. Opening the Identify Structure Online dialog sends
  nothing until you press the button.
- **Conformers are invalidated when you edit the structure**, because they
  no longer describe the molecule you have. Duplicating a molecule does not
  carry them across, for the same reason.
- **Asking for ten conformers can correctly give you one.** Duplicates are
  pruned; a rigid molecule has one shape however many times you embed it.
- **A regulatory result of "no matches" is about the rulesets consulted**,
  not about the law. The wording says which.
- **`Ctrl+V` in the drawing canvas is Ketcher's paste, not the
  application's.** Whole-structure paste is `Ctrl+Shift+V`.
- **`Ctrl+Z` is the application's undo everywhere, including inside the
  canvas.** Ketcher binds it too, and its undo used to *add* to the
  application's history rather than unwind it — measured, the stack grew
  from 3 to 4 on an undo — while undoing past the point where the
  structure was loaded emptied the canvas and the molecule with it. Both
  the shortcut and the toolbar button are answered by the application
  now, so there is one history.
- **A molecule with no verified IUPAC name is normal.** The naming engine
  stays silent rather than emitting a name that will not parse back, so an
  empty Naming row is a refusal and not a failure.
- **Generating 3D coordinates for two separate species does not push them
  apart.** There is nothing connecting them, so they come out stacked on
  top of each other rather than side by side. Anything that reasons about
  how two partners sit together — the LED breakdown most of all — needs you
  to place them yourself.

<!-- help:substance-perception -->
## Knowing what a structure IS

The Properties panel carries an identity header above the results, and it
changes shape with what you have drawn:

    Sodium chloride                    Ferrocene
    NaCl          Ionic salt           C10H10Fe      Organometallic
    Formula unit  Na+ - Cl-            Metal centre  Fe(II)
    Charge        0                    Ligands       2 x eta5-Cp
    Components    2                    Donor atoms   10

The header is always there — you do not have to run anything to get it.
The full **Substance & Bonding** result, with the evidence behind the
verdict, is in the Structure section of the panel like any other
calculator.

### It tells you what it cannot tell you

Draw `[Na+].[Cl-].[K+].[Br-]` and the header refuses:

    Ambiguous ionic components
    the structure does not encode which ions constitute the same formula
    unit

That is not a bug. It could be NaCl + KBr, or NaBr + KCl, or a mixture of
four ions, and nothing in a drawing decides between them. Two disconnected
neutral components (`CCO.c1ccccc1`) get a third answer again — a mixture,
which is a different statement from "ambiguous".

### Ionic associations are not bonds

`[Na+].[Cl-]` has no bond in it, and the app will not add one. The
relationship between the two ions is reported as an *association*, and it
never carries a length: a distance between ions needs a real 3D structure,
and even then it is a contact measurement rather than a bond length.

### Coordination without geometry

From a flat drawing the app reports a complex's metal, its ligands, their
hapticity, and two separate counts — how many ligands are bound, and how
many ligand atoms are bound. It does **not** report "octahedral", because
that is a claim about angles and a 2D drawing has none. Generate a 3D
structure if you need a geometry.

Ferrocene is the case that shows why the two counts are separate: two
ligands, ten donor atoms. A single "coordination number: 10" would invite
you to read it as ten ligands.

### Metal-ligand bonds drawn as plain bonds

If you draw a metal complex with ordinary single bonds to its donor atoms
— as you might for Amavadin's vanadium — the Structure Check panel offers
**"Draw metal bonds as coordinate bonds"**. It marks each metal-ligand
bond as dative, which is the usual convention and stops the metal's
valence being over-counted. Nothing is added or removed, both drawings are
in normal use, and the change lands on the undo stack like any other.

The app never applies it for you. Perception describes what you drew; a
quick fix is an offer.

### Bond polarity, and what it is not

Select a bond and the Bond Inspector reports the **electronegativity
difference** across it and which end carries the negative charge — for
C–Li that is the *carbon*, which is the whole reason organolithiums behave
as they do.

It does not report a "percentage ionic character". That number comes from a
rule of thumb, and printing it to two decimals would claim a precision
nobody measured. The formula is named in the fact's limitations if you want
to apply it yourself.

### Ions that do not add up

If you draw charged components whose charges do not cancel — two sodiums
against one chloride — Structure Check says so specifically:

    The charged components do not cancel: +2 from the cations against
    -1 from the anions, leaving +1.

A single charged species is different and gets the ordinary "net charge"
note instead; a deliberate ammonium ion is not an error.

### Lattice energy

For a salt of two simple monatomic ions the Substance & Bonding result
carries an estimated lattice energy, marked with a `~` because it is an
estimate. It is accurate to about 5% for alkali halides — consistently on
the low side — and to about 2% for oxides and sulfides.

You will not get one for sodium acetate or ammonium nitrate. Polyatomic
ions need a different kind of radius, and the app would rather say nothing
than give you a number that looks right.

<!-- help:crystals -->
## Opening a crystal structure

**File → Import Crystal Structure...** reads a CIF, adds it to the project beside your molecules, draws one unit cell in
the 3D Viewer, and opens a report of what can be said about it.

It is a separate action from *Import Molecule* on purpose. A crystal is
not a molecule: it has no bonds, no molecular weight and no logP, and
putting one into the project tree would invite every molecular calculator
to answer about it. The report says which calculators do not apply rather
than leaving you wondering why the Properties panel is empty.

The picture shows **one unit cell**, with the cell edges and the a/b/c
axes. Atoms are drawn as spheres and **no bonds are drawn**, because a
periodic solid does not have them — the Na–Cl contact in halite is an
ionic association, not a bond.

The report gives the cell, the space group, the atoms per unit cell
(fractional where a site is partly occupied), the X-ray density, a
coordination number per crystallographic site with the distances it was
derived from, a calculated powder pattern, and a partial charge on every
atom. The last two have sections of their own below.

The cell is fitted to the viewer when it is drawn. It sits a little above
centre in the panel; scroll to zoom and drag to rotate as with any
structure.

### A crystal is part of the project

An imported crystal appears in the Project Explorer marked `[crystal]`,
and is **saved with the project**. Close the app, reopen the file, click
the entry, and the cell is drawn again.

Two consequences worth knowing:

- **It is not in the molecule lists.** Compare, batch analysis and every
  calculator work from the project's molecules, and a crystal is not one
  — a molecular weight or a logP is a property of a discrete molecule
  and a periodic solid has none. The crystal report says how many
  calculators were skipped and why.
- **What is stored is the CIF text**, not a processed version of it. That
  means a project saved today reads *better* tomorrow if the CIF reader
  improves, and nothing the reader currently ignores is thrown away.

Rename a crystal by double-clicking its row, and delete it with the
Delete key or the context menu — both undoable, and undo puts a deleted
crystal back where it was rather than at the bottom. The `[crystal]`
marker is part of the display, not the name: editing the row hands the
whole string back and the marker is stripped before saving.

### Clicking an atom in the cell

**Click any sphere** and the status bar names that site's coordination
environment in one line:

    Na1 (Na): 6 neighbours (6 Cl), octahedral, nearest Na-Cl 2.820 A

A window opens alongside it with the full detail — every neighbour and
its distance, the mean, the coordination polyhedron and, under
*Everything*, all the neighbour–site–neighbour angles. Clicking a second
atom **replaces** what that window shows rather than opening another, so
you can walk around a structure comparing sites.

Two things worth knowing about the answer:

- **The neighbours are named, not just counted.** "6 (6 Cl)" and
  "3 (3 H)" are very different environments, and the composition is what
  tells you which you are looking at. If a geometry looks odd, the
  neighbour list usually explains it — see the coordination note in
  `SCIENTIFIC_LIMITATIONS.md`.
- **Several neighbours belong to next-door cells.** They are found as
  real periodic images, which is why halite's sodium has six chlorides
  even though the asymmetric unit holds one.

### The calculated powder pattern

The crystal report ends with a **powder X-ray diffraction pattern**: the
reflections the cell and its symmetry allow, each with an interplanar
spacing *d*, a Bragg angle 2θ and a multiplicity. Open *Structure* in the
report to see them, and choose *Everything* in the depth box for the full
line list — the summary row is always visible, the individual lines are
marked advanced so they do not bury the cell and the density.

Each line also carries a **relative intensity**, on a scale where the
strongest line *among those listed* is 100. There is no absolute scale,
because that needs the experiment's incident flux, sample volume and
detector response — none of which is a property of a structure.

**Two things the heights do not include, and both matter when comparing
against a measured diffractogram.** There is no **Debye–Waller factor**:
this reader does not parse atomic displacement parameters, so there is
nothing to apply, and a real pattern's high-angle peaks fall below these
— increasingly so with angle and with temperature. And because the list
is capped, the scale is set within the lines shown, so **two patterns cut
at different lengths are not on the same scale**. See
`SCIENTIFIC_LIMITATIONS.md`.

**The wavelength comes from the file.** A pattern needs one, and no
property of a structure supplies it, so the report uses the CIF's own
`_diffrn_radiation_wavelength` and says *"not calculated"* when the file
states none. Nothing defaults to a copper tube: the entire angle axis
scales with that number.

A few things worth knowing when reading the list:

- **The multiplicity counts symmetry-equivalent planes plus the Friedel
  pair**, because a powder superimposes (hkl) and (−h−k−l) into one line
  whatever the point group does.
- **Absent reflections are simply not listed.** They are worked out from
  the structure's own symmetry operations rather than from a lookup of
  extinction conditions, so for halite you get 111, 200, 220, 311 … and
  never 100 or 110.
- **The list is capped at twelve lines and says how many it dropped.** A
  large organic cell with molybdenum radiation genuinely has thousands.

### Partial charges on the atoms

The report also gives a **partial charge on every atom of the unit cell**,
grouped by element, with the range beside the mean so you can see whether the
equalisation did anything. It is the only calculation in the app that is about
the periodic solid itself rather than about a molecule.

The method is **EQeq** (Wilmer, Kim & Snurr 2012), and the report names it,
because the number means "the charge EQeq assigns to this atom" and not "the
charge of this atom". Two things worth reading off it:

- **These are not DFT charges.** The method's own paper puts them 0.11 to
  0.24 e per atom away from charges derived from a quantum electrostatic
  potential, and the report carries that figure with every result. Use them for
  what empirical charges are good for — a feel for where the charge sits, an
  input to an electrostatic model — not as a measured quantity.
- **The charge centres are an input, not a property of your structure.** For
  a metal, EQeq equalises about an assumed oxidation state, and the report
  lists the centre each element was given. An element the table does not cover
  gets 0, which for a metal is a different model, so the report says so rather
  than letting it pass.

**When it declines, and why.** This is worth knowing in advance, because the
most common real-world answer is a refusal rather than a number:

- **any site with partial occupancy** — the commonest case by far. Four of the
  six CIFs used as test structures here refuse for exactly this. Choosing
  between disorder alternatives is not something the file does, and the
  calculator will not pick one for you;
- **an element the source tables do not parameterise**, named in the refusal;
- **an element whose sources give no bound electron affinity** where the method
  would need one. It is never replaced with a zero;
- **a cell over 500 atoms**, which is a limit on this report rather than on the
  method: the report is rebuilt every time you select the crystal, and the
  calculation grows with the square of the atom count.

**If your file writes atoms outside the cell, the report says how many it read
back in.** That line is not cosmetic. The method sums over a finite block of
neighbouring cells, and that sum is not invariant to moving a single atom by
one cell edge — so charges computed from a file's own out-of-cell coordinates
can differ from these. Two of the twelve structures the method was published
with are exactly that case.

<!-- help:formulations -->
## Stating an energetic formulation

**File → Energetic Formulation...** describes a *mixture* — several
substances in stated proportions — and reports what it would do. ANFO,
Composition B, a dynamite: a recipe whose detonation behaviour belongs to
the blend and to nothing in it.

It is a separate action from anything on the molecule side for the same
reason *Import Crystal Structure* is. A recipe is not a molecule, and it
appears in the Project Explorer marked `[formulation]`, saved with the
project like a crystal.

### Why a mixture and not just the ingredients

This is the part worth knowing, because it is not a convenience over the
single-substance calculators — it reaches cases they structurally cannot
answer. The Kamlet–Jacobs method is stated only for a compound with
enough oxygen to burn its hydrogen to water, but no more than would also
burn its carbon to CO₂. The classic formulation ingredients each fall
outside that window on their own:

| component | on its own |
|---|---|
| TNT | answered |
| RDX | answered |
| ammonium nitrate | **refused** — over-oxidised |
| nitroglycerin | **refused** — over-oxidised |
| fuel oil | **refused** — too little oxygen to form water |

Their *mixture* lands inside it. ANFO at 94.5/5.5 composites to
`C0.3194 H4.5857 N1.9468 O2.9201`, which sits in the window, and the
report gives a detonation pressure, a velocity and a heat of detonation.

### What you have to supply, and why

Three of the fields cannot be derived, and the application refuses to
guess rather than filling them in:

- **Proportions are by MASS**, as a fraction of 1. They must sum to 1 and
  are **checked rather than rescaled** — 94.5 + 5.0 renormalises to a
  perfectly ordinary recipe that is not the one you meant, and the
  missing half a percent is exactly the typo a rescale hides forever.
  The running total under the table says where you stand as you type.
- **Each component's enthalpy of formation**, condensed phase, in
  kcal/mol. Never estimated: the published route from an ideal-gas value
  to the solid excludes every classic energetic material.
- **The loading density** — the *measured* bulk density of the charge.
  **Never an average of the components' crystal densities.** That
  substitution is arithmetically reasonable and wrong: a packed charge is
  nowhere near its ingredients' crystals, and pressure goes as the
  *square* of this number. Leave it at zero and the pressure and velocity
  are refused rather than guessed.

### Reading the report

The **composite formula is reported on the face of it**, not kept
internal, and that is deliberate. Mass fractions and mole fractions both
land inside the method's window and both give an ordinary-looking
pressure, so no check in the application can tell a correct
mole-weighting from the mass-as-mole error — the composite formula is the
one number you can check the arithmetic against.

Everything here is an empirical correlation fitted to reproduce a 1968
computer code. **It is not a measurement and not a safety assessment**,
and the report says so under every answer.

<!-- help:particles -->
## Quarks and hadrons

**Tools → Quarks and Hadrons...** composes a hadron from quarks and reports
what its quantum numbers add up to. Three quarks make a baryon, three
antiquarks an antibaryon, and one quark with one antiquark makes a meson;
anything else is refused.

It is **a self-contained editor**. Nothing composed here reaches a molecule,
a property or a report — the rest of the application is built on atoms as
its smallest unit, and this deliberately does not change that.

### What is derived, and what is looked up

Charge, baryon number, strangeness, charm, bottomness, topness and the third
component of isospin are **summed from the quark content**. They are on
screen whether or not the composition has a name, because the arithmetic is
the part that always works.

The mass, the mean life and the `I(Jᴾ)` numbers are **read from the Particle
Data Group's summary tables** and shown only when a single state matches.

### Three answers, not two

| verdict | meaning |
|---|---|
| not a valid combination | not a baryon or a meson |
| valid, not identified | the arithmetic works; no one named state matches |
| identified | exactly one PDG row has this quark content |

**The middle row is the interesting one**, and it is not a gap in the
software. Two cases reach it for real reasons:

- **`u d s` is the content of both Λ and Σ⁰.** They have the same charge,
  baryon number, strangeness *and* third isospin component, differing only
  in **total** isospin — which is not a sum over quark content the way the
  third component is. The derived numbers therefore cannot choose between
  them, so both are named and neither is picked.
- **A quark with its own antiquark is not a single particle.** The PDG
  prints π⁰ as `(uū − dd̄)/√2` and the I = 0 mesons as a mixture
  `c₁(uū + dd̄) + c₂(ss̄)`. No single pair names any of them.

So **matching quantum numbers is necessary and not sufficient for identity.**
A PDG row is the claim; the arithmetic only checks it.

### What it carries

The spin-½ baryon octet, Ω⁻, and four charged mesons — the states whose
quark content the summary tables print unambiguously beside the name. It is
**not a complete PDG mirror**, so "not identified" never means "no such
particle exists".
