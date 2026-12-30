"""Undoable edits to a project's reaction tables.

`formulation_commands.py`'s shape, for its reasons: the model is frozen, so an
edit is *replace the entry with this uuid*, and every lookup is by uuid because
two tables with the same rows compare equal.
"""

from __future__ import annotations

from openchem.commands.base import OpenChemCommand
from openchem.domain.project import ProjectModel
from openchem.domain.reaction import ReactionModel
from openchem.events.base import EventBus
from openchem.events.events import ReactionChanged


def _index_of(project: ProjectModel, reaction_uuid: str) -> int | None:
    for index, existing in enumerate(project.reactions):
        if existing.uuid == reaction_uuid:
            return index
    return None


class SaveReactionCommand(OpenChemCommand):
    """Add a reaction table, or replace the one carrying the same uuid."""

    def __init__(self, project: ProjectModel, reaction: ReactionModel, event_bus: EventBus) -> None:
        verb = "Edit" if project.find_reaction(reaction.uuid) is not None else "Add"
        super().__init__(f"{verb} reaction '{reaction.display_name}'")
        self._project = project
        self._reaction = reaction
        self._event_bus = event_bus
        self._index: int | None = None
        self._replaced: ReactionModel | None = None

    def redo(self) -> None:
        self._index = _index_of(self._project, self._reaction.uuid)
        if self._index is None:
            self._replaced = None
            self._index = len(self._project.reactions)
            self._project.reactions.append(self._reaction)
        else:
            self._replaced = self._project.reactions[self._index]
            self._project.reactions[self._index] = self._reaction
        self._event_bus.publish(ReactionChanged(reaction_uuid=self._reaction.uuid))

    def undo(self) -> None:
        if self._index is None:
            return
        if self._replaced is None:
            self._project.reactions.pop(self._index)
        else:
            self._project.reactions[self._index] = self._replaced
        self._event_bus.publish(ReactionChanged(reaction_uuid=self._reaction.uuid))


class DeleteReactionCommand(OpenChemCommand):
    """Delete a reaction table, and put it back where it was on undo."""

    def __init__(self, project: ProjectModel, reaction: ReactionModel, event_bus: EventBus) -> None:
        super().__init__(f"Delete reaction '{reaction.display_name}'")
        self._project = project
        self._reaction = reaction
        self._event_bus = event_bus
        self._index: int | None = None

    def redo(self) -> None:
        self._index = _index_of(self._project, self._reaction.uuid)
        if self._index is None:
            return
        self._project.reactions.pop(self._index)
        self._event_bus.publish(ReactionChanged(reaction_uuid=self._reaction.uuid))

    def undo(self) -> None:
        if self._index is None:
            return
        self._project.reactions.insert(self._index, self._reaction)
        self._event_bus.publish(ReactionChanged(reaction_uuid=self._reaction.uuid))
