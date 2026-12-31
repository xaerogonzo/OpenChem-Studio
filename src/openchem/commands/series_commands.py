"""Undoable edits to a project's saved series.

`formulation_commands.py`'s shape, for its reasons: the model is frozen, so an
edit is *replace the entry with this uuid*, and every lookup is by uuid because
two series with the same members and core compare equal.
"""

from __future__ import annotations

from openchem.commands.base import OpenChemCommand
from openchem.domain.project import ProjectModel
from openchem.domain.series import SeriesModel
from openchem.events.base import EventBus
from openchem.events.events import SeriesChanged


def _index_of(project: ProjectModel, series_uuid: str) -> int | None:
    for index, existing in enumerate(project.series):
        if existing.uuid == series_uuid:
            return index
    return None


class SaveSeriesCommand(OpenChemCommand):
    """Add a saved series, or replace the one carrying the same uuid."""

    def __init__(self, project: ProjectModel, series: SeriesModel, event_bus: EventBus) -> None:
        verb = "Edit" if project.find_series(series.uuid) is not None else "Add"
        super().__init__(f"{verb} series '{series.display_name}'")
        self._project = project
        self._series = series
        self._event_bus = event_bus
        self._index: int | None = None
        self._replaced: SeriesModel | None = None

    def redo(self) -> None:
        self._index = _index_of(self._project, self._series.uuid)
        if self._index is None:
            self._replaced = None
            self._index = len(self._project.series)
            self._project.series.append(self._series)
        else:
            self._replaced = self._project.series[self._index]
            self._project.series[self._index] = self._series
        self._event_bus.publish(SeriesChanged(series_uuid=self._series.uuid))

    def undo(self) -> None:
        if self._index is None:
            return
        if self._replaced is None:
            self._project.series.pop(self._index)
        else:
            self._project.series[self._index] = self._replaced
        self._event_bus.publish(SeriesChanged(series_uuid=self._series.uuid))


class DeleteSeriesCommand(OpenChemCommand):
    """Delete a saved series, and put it back where it was on undo."""

    def __init__(self, project: ProjectModel, series: SeriesModel, event_bus: EventBus) -> None:
        super().__init__(f"Delete series '{series.display_name}'")
        self._project = project
        self._series = series
        self._event_bus = event_bus
        self._index: int | None = None

    def redo(self) -> None:
        self._index = _index_of(self._project, self._series.uuid)
        if self._index is None:
            return
        self._project.series.pop(self._index)
        self._event_bus.publish(SeriesChanged(series_uuid=self._series.uuid))

    def undo(self) -> None:
        if self._index is None:
            return
        self._project.series.insert(self._index, self._series)
        self._event_bus.publish(SeriesChanged(series_uuid=self._series.uuid))
