"""Reaction tables as project documents: saved, reopened, undone, read from SMILES."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest

from openchem.chem.engine import ChemistryEngine
from openchem.chem.reaction_components import describe, evaluate_reaction
from openchem.commands.reaction_commands import DeleteReactionCommand, SaveReactionCommand
from openchem.domain.project import ProjectModel
from openchem.domain.reaction import PRODUCT, REACTANT, REAGENT, ReactionModel, ReactionRow
from openchem.events.base import EventBus
from openchem.events.events import ReactionChanged
from openchem.services.project_service import ProjectService

ASPIRIN_REACTION = ReactionModel(
    display_name="aspirin",
    rows=(
        ReactionRow(REACTANT, "OC(=O)c1ccccc1O", "salicylic acid", amount=2.0, is_basis=True),
        ReactionRow(REAGENT, "CC(=O)OC(C)=O", "acetic anhydride", amount=5.0, unit="mL", density=1.08),
        ReactionRow(PRODUCT, "CC(=O)Oc1ccccc1C(=O)O", "aspirin", desired=True),
        ReactionRow(PRODUCT, "CC(=O)O", "acetic acid"),
    ),
    notes="a note",
)


def test_structures_give_the_quantities_of_the_fixture():
    result = evaluate_reaction(ChemistryEngine(), ASPIRIN_REACTION)
    assert [row.formula for row in result.rows] == ["C7H6O3", "C4H6O3", "C9H8O4", "C2H4O2"]
    assert result.rows[0].molar_mass == pytest.approx(138.122, abs=1e-3)
    assert result.rows[2].theoretical_mass == pytest.approx(2.6087, abs=1e-4)
    assert result.balance.status == "balanced"
    assert result.atom_economy.value == pytest.approx(75.0, abs=1e-3)


def test_a_salt_is_weighed_as_drawn():
    found = describe(ChemistryEngine(), "[Na+].[OH-]")
    assert found.molar_mass == pytest.approx(39.997, abs=1e-3)
    assert found.elements == {"Na": 1, "O": 1, "H": 1}
    assert found.charge == 0


@pytest.mark.parametrize("smiles", ["not a molecule", "*CCO", "C(C)(C)(C)(C)C"])
def test_an_unusable_structure_says_why(smiles):
    found = describe(ChemistryEngine(), smiles)
    assert found.problem and found.molar_mass is None


def test_a_saved_table_comes_back(tmp_path):
    project = ProjectModel()
    project.reactions.append(ASPIRIN_REACTION)
    service = ProjectService(EventBus())
    path = tmp_path / "p.ocsproj"
    service.save(project, path)
    assert service.load(path).reactions == [ASPIRIN_REACTION]


def test_only_what_was_typed_is_stored():
    stored = json.dumps(ASPIRIN_REACTION.to_dict())
    assert "C7H6O3" not in stored and "138.1" not in stored


def test_a_project_without_reactions_is_the_file_it_was():
    data = ProjectModel().to_dict()
    assert "reactions" not in data
    assert ProjectModel.from_dict(data).reactions == []


def test_a_row_from_a_newer_build_opens_and_is_declined():
    data = ASPIRIN_REACTION.to_dict()
    data["rows"][1].update(role="scavenger", something_new=1)
    data["rows"][0]["actual_mass"] = "lots"
    model = ReactionModel.from_dict(data)
    result = evaluate_reaction(ChemistryEngine(), model)
    assert "unknown role" in result.rows[1].reasons["moles"]
    assert result.rows[0].moles is None


def test_save_edit_delete_and_undo_by_uuid():
    bus, project = EventBus(), ProjectModel()
    seen = []
    bus.subscribe(ReactionChanged, lambda event: seen.append(event.reaction_uuid))
    first = ASPIRIN_REACTION
    twin = replace(first, uuid="another")
    for model in (first, twin):
        SaveReactionCommand(project, model, bus).redo()

    edit = SaveReactionCommand(project, replace(twin, display_name="renamed"), bus)
    edit.redo()
    assert [r.display_name for r in project.reactions] == ["aspirin", "renamed"]
    edit.undo()
    assert project.reactions == [first, twin]

    delete = DeleteReactionCommand(project, first, bus)
    delete.redo()
    assert project.reactions == [twin]
    delete.undo()
    assert project.reactions == [first, twin]
    delete.redo()
    assert project.find_reaction("another") is twin
    assert len(seen) == 7
