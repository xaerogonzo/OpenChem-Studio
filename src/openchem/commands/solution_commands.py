"""Undoable edits to a project's saved solutions.

`formulation_commands.py`'s shape, for its reasons: the model is frozen, so an
edit is *replace the entry with this uuid*, and every lookup is by uuid because
two records of the same numbers compare equal.
"""

from __future__ import annotations

from openchem.commands.base import OpenChemCommand
from openchem.domain.project import ProjectModel
from openchem.domain.solution import SolutionModel
from openchem.events.base import EventBus
from openchem.events.events import SolutionChanged


def _index_of(project: ProjectModel, solution_uuid: str) -> int | None:
    for index, existing in enumerate(project.solutions):
        if existing.uuid == solution_uuid:
            return index
    return None


class SaveSolutionCommand(OpenChemCommand):
    """Add a saved solution, or replace the one carrying the same uuid."""

    def __init__(self, project: ProjectModel, solution: SolutionModel, event_bus: EventBus) -> None:
        verb = "Edit" if project.find_solution(solution.uuid) is not None else "Add"
        super().__init__(f"{verb} solution '{solution.display_name}'")
        self._project = project
        self._solution = solution
        self._event_bus = event_bus
        self._index: int | None = None
        self._replaced: SolutionModel | None = None

    def redo(self) -> None:
        self._index = _index_of(self._project, self._solution.uuid)
        if self._index is None:
            self._replaced = None
            self._index = len(self._project.solutions)
            self._project.solutions.append(self._solution)
        else:
            self._replaced = self._project.solutions[self._index]
            self._project.solutions[self._index] = self._solution
        self._event_bus.publish(SolutionChanged(solution_uuid=self._solution.uuid))

    def undo(self) -> None:
        if self._index is None:
            return
        if self._replaced is None:
            self._project.solutions.pop(self._index)
        else:
            self._project.solutions[self._index] = self._replaced
        self._event_bus.publish(SolutionChanged(solution_uuid=self._solution.uuid))


class DeleteSolutionCommand(OpenChemCommand):
    """Delete a saved solution, and put it back where it was on undo."""

    def __init__(self, project: ProjectModel, solution: SolutionModel, event_bus: EventBus) -> None:
        super().__init__(f"Delete solution '{solution.display_name}'")
        self._project = project
        self._solution = solution
        self._event_bus = event_bus
        self._index: int | None = None

    def redo(self) -> None:
        self._index = _index_of(self._project, self._solution.uuid)
        if self._index is None:
            return
        self._project.solutions.pop(self._index)
        self._event_bus.publish(SolutionChanged(solution_uuid=self._solution.uuid))

    def undo(self) -> None:
        if self._index is None:
            return
        self._project.solutions.insert(self._index, self._solution)
        self._event_bus.publish(SolutionChanged(solution_uuid=self._solution.uuid))
