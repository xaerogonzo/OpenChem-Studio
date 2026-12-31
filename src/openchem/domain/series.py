"""A series of related molecules around one core: what was chosen, never the analysis.

A saved series holds the inputs a person approved: the core they accepted and a
snapshot of each member. The table (which R-group sits where) is worked out again
on opening by `chem/series_analysis.py`, so a stored record cannot disagree with
the decomposition, and an edit to a molecule in the project cannot silently change
a series someone already looked at.
"""

from __future__ import annotations

import uuid as uuid_module
from dataclasses import dataclass, field, fields

#: Most members one series holds. A decomposition and its drawings are cheap at this size and the window stays readable.
MAX_MEMBERS = 200

#: The member was split into a core and groups.
DECOMPOSED = "decomposed"
#: The structure is valid but does not contain the accepted core.
NO_CORE = "does_not_contain_core"
#: The drawing has several components and none could be taken as the species meant.
COMPONENT_UNRESOLVED = "component_unresolved"
#: The structure could not be read at all.
UNPARSEABLE = "unparseable"
#: The structure reads, but the toolkit cannot represent it (a hypervalent centre, for instance).
UNREPRESENTABLE = "unrepresentable"
#: The decomposition ran out of time.
TIMED_OUT = "timed_out"

#: How each status reads in the table.
STATUS_LABELS = {
    DECOMPOSED: "Decomposed",
    NO_CORE: "Does not contain the core",
    COMPONENT_UNRESOLVED: "No single species to use",
    UNPARSEABLE: "Structure not readable",
    UNREPRESENTABLE: "Not representable",
    TIMED_OUT: "Timed out",
}


@dataclass(frozen=True)
class SeriesMember:
    """One molecule as it was when it was added.

    `structure_smiles` is the whole drawing (it is what a later edit is compared with). `decomposition_smiles` is
    the one species the table is made from, chosen by one rule for the whole series and recorded so that opening
    the file does not depend on a selection that is not in the file. A member that could not be prepared keeps the
    reason in `problem_status` and `problem`, and still has its row.
    """

    molecule_uuid: str
    name: str
    structure_smiles: str = ""
    decomposition_smiles: str = ""
    #: What was done to choose the species, when it was a choice ("the largest of 2 components"). Empty otherwise.
    component_note: str = ""
    problem_status: str = ""
    problem: str = ""

    def to_dict(self) -> dict:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    @classmethod
    def from_dict(cls, data: dict) -> "SeriesMember":
        known = {f.name for f in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})


@dataclass(frozen=True)
class SeriesModel:
    uuid: str = field(default_factory=lambda: str(uuid_module.uuid4()))
    display_name: str = "Untitled series"
    #: The accepted core, a concrete structure (never a search query).
    core_smiles: str = ""
    members: tuple[SeriesMember, ...] = ()
    notes: str = ""
    #: The toolkit version and decomposition settings the table was last made with. Provenance of how the stored
    #: inputs were read, not a stored result: a different build may group them differently, and the window says so.
    method_toolkit: str = ""
    method_profile: str = ""

    def to_dict(self) -> dict:
        data = {f.name: getattr(self, f.name) for f in fields(self) if f.name != "members"}
        data["members"] = [m.to_dict() for m in self.members]
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "SeriesModel":
        known = {f.name for f in fields(cls)}
        values = {key: value for key, value in data.items() if key in known and key != "members"}
        values["members"] = tuple(SeriesMember.from_dict(m) for m in data.get("members", []))
        return cls(**values)


@dataclass(frozen=True)
class RGroupAssignment:
    """What sits at one or more attachment positions of the core.

    A group that joins the core at two places (a ring fused across them) is ONE assignment with both anchors,
    never two independent values. An empty position is a real assignment: the core has a hydrogen there.
    """

    anchors: tuple[int, ...]
    #: The group with its attachment points drawn as `*` and no numbering, so equal groups compare equal.
    smiles: str
    empty: bool = False

    @property
    def linked(self) -> bool:
        return len(self.anchors) > 1

    @property
    def text(self) -> str:
        return "H" if self.empty else self.smiles


#: Core suggestion outcomes. A search that ran out of time is not the same as one that found nothing in common.
#: The search finished and this is the largest shared core.
CORE_COMPLETE = "complete"
#: The search ran out of time; this is the best it had and may be smaller than the largest.
CORE_BEST_SO_FAR = "best_so_far"
#: Nothing usable came back (too few readable molecules, or it ran out of time with nothing).
CORE_NO_RESULT = "no_result"
#: The search finished and the molecules share no core worth the name.
CORE_NONE_COMMON = "no_common_core"


@dataclass(frozen=True)
class CoreSuggestion:
    state: str
    #: The structure to offer the person, or "" when there is none.
    core_smiles: str = ""
    #: The search pattern the toolkit found, for the record only; it is never stored as the core.
    query: str = ""
    message: str = ""


@dataclass(frozen=True)
class SeriesRow:
    """One member's place in the table. Every saved member has exactly one."""

    member_index: int
    status: str
    #: Why, for a status other than decomposed.
    message: str = ""
    assignments: tuple[RGroupAssignment, ...] = ()
    #: Other members that sit at identical groups although their structures differ.
    same_groups_as: tuple[int, ...] = ()

    def at(self, position: int) -> RGroupAssignment | None:
        for assignment in self.assignments:
            if position in assignment.anchors:
                return assignment
        return None


@dataclass(frozen=True)
class SeriesAnalysis:
    core_smiles: str
    #: The attachment positions found, in order. Numbering is the toolkit's choice where the core is symmetric.
    positions: tuple[int, ...]
    rows: tuple[SeriesRow, ...]
    toolkit: str = ""
    profile: str = ""

    @property
    def decomposed(self) -> int:
        return sum(1 for row in self.rows if row.status == DECOMPOSED)
