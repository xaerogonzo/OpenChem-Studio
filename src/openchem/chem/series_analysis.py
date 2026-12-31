"""Suggesting a core and splitting a series of molecules into core and R-groups.

The decomposition is the toolkit's (`rdRGroupDecomposition`). What this module adds is the part a table needs and
the toolkit does not give:

- **One row per member, always.** The toolkit returns rows for the molecules it matched and, separately, the
  indices of the ones it did not; a molecule that cannot be read or represented never reaches it. Each member is
  prepared on its own and its outcome is a status, so one bad structure never stops the others and never shows as
  "no substituents".
- **Settings that are set, not left at their defaults.** A position the person marked on the core (`[*:2]`) that is
  empty in EVERY member is deleted by the toolkit's defaults, which would drop it from the table and from every
  comparison made from it. A position nobody marked and no member uses is not a position of the series at all.
- **A suggested core is a query, and a stored core is a structure.** The largest shared substructure comes back as a
  search pattern; the concrete structure offered to the person is read off the first member, and only what they
  accept is kept.
- **Symmetry is the toolkit's choice.** For a core with equivalent positions, which numbering a group gets is not
  unique, and the window says so.

This module and `chem/` are the only places the toolkit is imported; the window is handed these functions.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from rdkit import Chem, rdBase
from rdkit.Chem import rdFMCS
from rdkit.Chem import rdRGroupDecomposition as rgd

from openchem.chem.components import select
from openchem.chem.engine import ChemistryEngine
from openchem.domain.calculator import (
    Aggregation,
    CalculationRefusal,
    CalculatorScope,
    ComponentSelection,
)
from openchem.domain.molecule import MoleculeModel
from openchem.domain.series import (
    COMPONENT_UNRESOLVED,
    CORE_BEST_SO_FAR,
    CORE_COMPLETE,
    CORE_NO_RESULT,
    CORE_NONE_COMMON,
    CoreSuggestion,
    DECOMPOSED,
    NO_CORE,
    TIMED_OUT,
    UNPARSEABLE,
    UNREPRESENTABLE,
    RGroupAssignment,
    SeriesAnalysis,
    SeriesMember,
    SeriesRow,
)

#: Names the decomposition settings below. Change the settings and this together, so a series made with the
#: earlier ones says its table may group differently.
DECOMPOSITION_PROFILE_ID = "rgd-1"

#: Seconds the toolkit may spend on one decomposition before it gives up (the rows it has are not used).
DECOMPOSITION_TIMEOUT_SECONDS = 60.0

#: Seconds the shared-core search may run. The best core found so far is offered if it stops early, and said so.
MCS_TIMEOUT_SECONDS = 5

#: A shared core smaller than this is not a core: two atoms in common is what any two organic molecules have.
MIN_CORE_ATOMS = 3

#: The shared-core search settings. Rings match only rings and whole rings (a chain never stands in for a ring),
#: valences must agree, and atoms and bonds compare by element and bond order. Isotopes, charges and stereo do not
#: have to match: the core is a skeleton.
MCS_SETTINGS = {
    "ringMatchesRingOnly": True,
    "completeRingsOnly": True,
    "matchValences": True,
    "timeout": MCS_TIMEOUT_SECONDS,
}

#: The one component rule for the whole series: the person's choice, else the parent compound, else the largest
#: species. It is the rule the calculators use, so a series member is the same species a calculator would see.
_SCOPE = CalculatorScope(ComponentSelection.CHEMBL_PARENT, Aggregation.SCALAR)

#: An attachment point as the decomposition writes it in a group, `[*:2]`; the number is the position.
_ATTACHMENT = re.compile(r"\[\*:(\d+)\]")


def toolkit_version() -> str:
    return rdBase.rdkitVersion


def prepare_member(engine: ChemistryEngine, model: MoleculeModel) -> SeriesMember:
    """A member's snapshot, or the reason it cannot be one (the row still exists)."""
    base = {"molecule_uuid": model.uuid, "name": model.display_name}
    try:
        mol = engine.mol_from_model(model)
    except CalculationRefusal as exc:
        return SeriesMember(**base, problem_status=UNREPRESENTABLE, problem=_refusal_text(exc))
    except Exception as exc:  # noqa: BLE001 - any read failure is this member's status, never the series'
        return SeriesMember(**base, problem_status=UNPARSEABLE, problem=str(exc) or "The structure could not be read.")
    structure = Chem.MolToSmiles(mol)
    try:
        selection = select(mol, _SCOPE, "A series")
    except CalculationRefusal as exc:
        return SeriesMember(**base, structure_smiles=structure, problem_status=COMPONENT_UNRESOLVED, problem=_refusal_text(exc))
    species = Chem.MolToSmiles(selection.mol)
    pieces = len(Chem.GetMolFrags(mol))
    note = selection.note or (f"Used {species}, the parent compound of this {pieces}-component drawing." if pieces > 1 else "")
    return SeriesMember(**base, structure_smiles=structure, decomposition_smiles=species, component_note=note)


def _refusal_text(exc: Exception) -> str:
    return str(getattr(exc, "detail", "") or getattr(exc, "summary", "") or exc)


def suggest_core(smiles: Sequence[str], *, timeout: int = MCS_TIMEOUT_SECONDS) -> CoreSuggestion:
    """The largest structure the molecules share, as something to start from.

    A search that ran out of time offers the best it had and says it may be smaller than the best; that is not the
    same as there being nothing in common.
    """
    mols = [m for m in (Chem.MolFromSmiles(s) for s in smiles) if m is not None]
    if len(mols) < 2:
        return CoreSuggestion(CORE_NO_RESULT, message="Choose at least two readable molecules.")
    result = rdFMCS.FindMCS(mols, **{**MCS_SETTINGS, "timeout": timeout})
    if result.numAtoms < MIN_CORE_ATOMS:
        if result.canceled:
            return CoreSuggestion(CORE_NO_RESULT, message="The search ran out of time before it found a shared core.")
        return CoreSuggestion(CORE_NONE_COMMON, message="These molecules share no core of three or more atoms.")
    query = Chem.MolFromSmarts(result.smartsString)
    concrete = ""
    for mol in mols:
        match = mol.GetSubstructMatch(query)
        if match:
            concrete = Chem.MolFragmentToSmiles(mol, atomsToUse=list(match))
            break
    if not concrete or Chem.MolFromSmiles(concrete) is None:
        return CoreSuggestion(CORE_NO_RESULT, query=result.smartsString, message="A shared core was found but could not be written as a structure; type one.")
    if result.canceled:
        return CoreSuggestion(
            CORE_BEST_SO_FAR, concrete, result.smartsString,
            "The search ran out of time, so this may be smaller than the largest shared core.",
        )
    return CoreSuggestion(CORE_COMPLETE, concrete, result.smartsString)


def _parameters() -> "rgd.RGroupDecompositionParameters":
    """Every setting the table depends on, set here and nowhere else (see `DECOMPOSITION_PROFILE_ID`)."""
    params = rgd.RGroupDecompositionParameters()
    # A marked position that is all hydrogen is still a position: dropping it hides a column and every pair made from it.
    params.removeAllHydrogenRGroups = False
    params.removeAllHydrogenRGroupsAndLabels = False
    params.removeHydrogensPostMatch = True
    params.allowNonTerminalRGroups = True
    params.onlyMatchAtRGroups = False
    params.doTautomers = False
    params.doEnumeration = False
    params.timeout = DECOMPOSITION_TIMEOUT_SECONDS
    return params


def _assignments(row: dict[str, str]) -> tuple[RGroupAssignment, ...]:
    """The groups of one decomposition row; a group touching several positions appears once."""
    found: dict[tuple[int, ...], RGroupAssignment] = {}
    for label, text in row.items():
        if label == "Core":
            continue
        anchors = tuple(sorted({int(n) for n in _ATTACHMENT.findall(text)})) or (int(label[1:]),)
        if anchors in found:
            continue
        with rdBase.BlockLogs():  # the toolkit warns about the bare hydrogen it was asked to keep
            mol = Chem.MolFromSmiles(text)
        if mol is None:
            continue
        empty = not any(a.GetAtomicNum() > 1 for a in mol.GetAtoms())
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(0)
        found[anchors] = RGroupAssignment(anchors, Chem.MolToSmiles(mol), empty)
    return tuple(found[key] for key in sorted(found))


def _decompose(core: Chem.Mol, mols: list[Chem.Mol]) -> tuple[list[dict[str, str]], list[int]]:
    # The toolkit warns once per bare position that it keeps a hydrogen it was asked to keep.
    with rdBase.BlockLogs():
        rows, unmatched = rgd.RGroupDecompose([core], mols, asSmiles=True, options=_parameters())
    return list(rows), [int(i) for i in unmatched]


def analyse(members: Sequence[SeriesMember], core_smiles: str) -> SeriesAnalysis:
    """The table for these members around this core: one row for each, whatever happened to it."""
    core = Chem.MolFromSmiles(core_smiles) if core_smiles else None
    if core is None:
        raise ValueError("The core is not a structure that can be read.")
    outcomes: dict[int, SeriesRow] = {}
    usable: list[int] = []
    mols: list[Chem.Mol] = []
    for index, member in enumerate(members):
        if member.problem_status:
            outcomes[index] = SeriesRow(index, member.problem_status, member.problem)
            continue
        mol = Chem.MolFromSmiles(member.decomposition_smiles) if member.decomposition_smiles else None
        if mol is None:
            outcomes[index] = SeriesRow(index, UNPARSEABLE, "The saved structure could not be read.")
            continue
        usable.append(index)
        mols.append(mol)
    if mols:
        _fill(core, usable, mols, outcomes)
    rows = tuple(outcomes[i] for i in range(len(members)))
    rows = _flag_same_groups(rows)
    positions = tuple(sorted({p for row in rows for a in row.assignments for p in a.anchors}))
    return SeriesAnalysis(core_smiles, positions, rows, toolkit_version(), DECOMPOSITION_PROFILE_ID)


def _fill(core: Chem.Mol, usable: list[int], mols: list[Chem.Mol], outcomes: dict[int, SeriesRow]) -> None:
    try:
        rows, unmatched = _decompose(core, mols)
        matched = [i for i in range(len(mols)) if i not in set(unmatched)]
        if len(rows) != len(matched):
            raise RuntimeError("the toolkit returned a different number of rows than matched molecules")
    except Exception as exc:  # noqa: BLE001 - fall back to one at a time so one molecule cannot sink the rest
        for index, mol in zip(usable, mols):
            outcomes[index] = _alone(core, index, mol, exc)
        return
    for slot in unmatched:
        outcomes[usable[slot]] = SeriesRow(usable[slot], NO_CORE, "This structure does not contain the core.")
    for slot, row in zip(matched, rows):
        index = usable[slot]
        outcomes[index] = SeriesRow(index, DECOMPOSED, assignments=_assignments(row))


def _alone(core: Chem.Mol, index: int, mol: Chem.Mol, batch_error: Exception) -> SeriesRow:
    try:
        rows, unmatched = _decompose(core, [mol])
    except Exception as exc:  # noqa: BLE001
        text = str(exc) or str(batch_error)
        status = TIMED_OUT if "time" in text.lower() else UNREPRESENTABLE
        return SeriesRow(index, status, text or "The toolkit could not decompose this structure.")
    if unmatched or not rows:
        return SeriesRow(index, NO_CORE, "This structure does not contain the core.")
    return SeriesRow(index, DECOMPOSED, assignments=_assignments(rows[0]))


def _flag_same_groups(rows: tuple[SeriesRow, ...]) -> tuple[SeriesRow, ...]:
    """Members whose groups are identical although their structures are not (a stereo difference, say)."""
    by_key: dict[tuple, list[int]] = {}
    for row in rows:
        if row.status == DECOMPOSED:
            by_key.setdefault(tuple((a.anchors, a.smiles) for a in row.assignments), []).append(row.member_index)
    flagged = []
    for row in rows:
        twins = by_key.get(tuple((a.anchors, a.smiles) for a in row.assignments), []) if row.status == DECOMPOSED else []
        others = tuple(i for i in twins if i != row.member_index)
        flagged.append(SeriesRow(row.member_index, row.status, row.message, row.assignments, others) if others else row)
    return tuple(flagged)


def group_svg(smiles: str, width: int = 120, height: int = 80) -> str:
    """A group drawn for a table cell, its attachment point shown. Empty text when it cannot be drawn."""
    from rdkit.Chem.Draw import rdMolDraw2D

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return ""
    drawer = rdMolDraw2D.MolDraw2DSVG(width, height)
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    return drawer.GetDrawingText()
