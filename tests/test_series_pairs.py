"""Matched pairs and the two-position grid, by hand.

The rows are written out, not decomposed, so every figure below can be checked on paper. Two positions; a group is
H, Cl or Me. Member values (a made-up property) are in the comment beside each.
"""

from __future__ import annotations

import pytest

from openchem.domain import series_pairs as sp
from openchem.domain.series import DECOMPOSED, NO_CORE, RGroupAssignment, SeriesRow

H = lambda *anchors: RGroupAssignment(anchors, "*[H]", True)  # noqa: E731
CL = lambda *anchors: RGroupAssignment(anchors, "*Cl")  # noqa: E731
ME = lambda *anchors: RGroupAssignment(anchors, "*C")  # noqa: E731


def row(index, *assignments, status=DECOMPOSED):
    return SeriesRow(index, status, assignments=tuple(assignments))


def reading(value):
    return sp.MemberReading(sp.VALUE, value) if value is not None else sp.MemberReading(sp.NOT_COMPUTED)


#            R1       R2       value
ROWS = [
    row(0, H(1), H(2)),  # 10
    row(1, CL(1), H(2)),  # 12
    row(2, ME(1), H(2)),  # 11
    row(3, CL(1), ME(2)),  # 15
    row(4, H(1), ME(2)),  # none
    row(5, CL(1), H(2)),  # 13, the same groups as member 1
    row(6, status=NO_CORE),
]
VALUES = {0: reading(10), 1: reading(12), 2: reading(11), 3: reading(15), 4: reading(None), 5: reading(13), 6: reading(99)}


def find(report, anchors, a, b):
    (found,) = [t for t in report.transformations if t.anchors == anchors and (t.from_group.smiles, t.to_group.smiles) == (a, b)]
    return found


def test_pairs_by_hand():
    report = sp.matched_pairs(ROWS, VALUES)
    assert report.considered == 6 and report.same_groups == 1
    # R1, H to Cl: members 0-1 (12-10), 0-5 (13-10), 4-3 (member 4 has no value).
    h_cl = find(report, (1,), "*[H]", "*Cl")
    assert (h_cl.total, h_cl.with_values, h_cl.missing) == (3, 2, 1)
    assert sorted(p.delta for p in h_cl.pairs if p.delta is not None) == [2, 3]
    assert (h_cl.mean, h_cl.lowest, h_cl.highest) == (2.5, 2, 3)
    # R1, H to Me: 0-2.
    h_me = find(report, (1,), "*[H]", "*C")
    assert (h_me.total, h_me.mean) == (1, 1)
    # R1, Me to Cl (the groups are ordered by text, so Me comes first), whichever way the members were listed:
    # members 2-1 (12-11) and 2-5 (13-11).
    me_cl = find(report, (1,), "*C", "*Cl")
    assert sorted(p.delta for p in me_cl.pairs) == [1, 2] and me_cl.mean == 1.5
    # R2, H to Me: 1-3 (15-12), 5-3 (15-13), 0-4 (member 4 has no value).
    r2 = find(report, (2,), "*[H]", "*C")
    assert (r2.total, r2.with_values, r2.missing, r2.mean) == (3, 2, 1, 2.5)
    assert len(report.transformations) == 4 and report.linked_changes == ()


def test_a_missing_value_is_counted_with_its_reason_and_is_not_a_zero():
    report = sp.matched_pairs(ROWS, VALUES)
    missing = [p for p in find(report, (1,), "*[H]", "*Cl").pairs if p.delta is None]
    assert [p.missing for p in missing] == ["not computed"]
    only_missing = sp.matched_pairs(ROWS, {i: reading(None) for i in range(7)})
    for t in only_missing.transformations:
        assert t.with_values == 0 and t.mean is None and t.lowest is None and t.highest is None


def test_changes_at_two_positions_and_no_change_are_not_pairs():
    report = sp.matched_pairs(ROWS, VALUES)
    members = {(p.from_member, p.to_member) for t in report.transformations for p in t.pairs}
    assert (0, 3) not in members and (3, 0) not in members  # R1 and R2 both differ
    assert (1, 5) not in members and (5, 1) not in members  # the same groups


def test_the_direction_and_figures_do_not_depend_on_the_order_the_members_are_listed():
    forward = sp.matched_pairs(ROWS, VALUES)
    backward = sp.matched_pairs(list(reversed(ROWS)), VALUES)

    def summary(report):
        return [(t.anchors, t.from_group.smiles, t.to_group.smiles, t.total, t.mean) for t in report.transformations]

    assert summary(forward) == summary(backward)


def test_unusable_readings_are_refused_not_pooled():
    for bad in (sp.MemberReading(sp.VALUE, float("nan")), sp.MemberReading(sp.VALUE, float("inf")), sp.MemberReading(sp.VALUE, True),
                sp.MemberReading(sp.VALUE, "3"), sp.MemberReading(sp.STRUCTURE_CHANGED, 5.0), sp.MemberReading(sp.REMOVED, 5.0)):
        assert not bad.usable
    changed = dict(VALUES)
    changed[0] = sp.MemberReading(sp.STRUCTURE_CHANGED, 10.0)
    report = sp.matched_pairs(ROWS, changed)
    h_me = find(report, (1,), "*[H]", "*C")
    assert h_me.with_values == 0 and h_me.pairs[0].missing == "structure changed since it was added"


def test_a_change_to_a_linked_group_is_listed_apart_never_as_two_changes():
    rows = [
        row(0, CL(1), RGroupAssignment((2, 3), "*CCC*")),
        row(1, CL(1), RGroupAssignment((2, 3), "*CC*")),
        row(2, CL(1), H(2), H(3)),  # a different shape: no pair with either
    ]
    report = sp.matched_pairs(rows, {0: reading(1), 1: reading(4), 2: reading(0)})
    assert report.transformations == () and len(report.linked_changes) == 1
    (change,) = report.linked_changes
    assert change.anchors == (2, 3) and change.total == 1


# --- the grid --------------------------------------------------------------------------------------------------------


def test_the_grid_holds_each_member_in_its_cell_and_keeps_the_four_states_apart():
    grid = sp.build_grid(ROWS, VALUES, 1, 2)
    assert grid.row_labels == ("H", "*C", "*Cl") and grid.column_labels == ("H", "*C")
    assert [m.member_index for m in grid.cell("*Cl", "H").members] == [1, 5]  # two molecules, both shown
    assert grid.cell("*Cl", "H").state == sp.CELL_VALUES
    assert grid.cell("H", "*C").state == sp.CELL_NO_VALUES  # member 4 exists, with no value
    assert grid.cell("*C", "*C").state == sp.CELL_EMPTY  # no such molecule
    assert grid.cell("H", "H").state == sp.CELL_VALUES
    assert grid.elsewhere == 0 and grid.not_representable == ()


def test_a_cell_with_some_values_is_mixed():
    values = dict(VALUES)
    values[5] = reading(None)
    assert sp.build_grid(ROWS, values, 1, 2).cell("*Cl", "H").state == sp.CELL_MIXED


def test_the_rows_follow_the_chosen_row_position():
    swapped = sp.build_grid(ROWS, VALUES, 2, 1)
    assert swapped.row_labels == ("H", "*C") and swapped.column_labels == ("H", "*C", "*Cl")
    assert [m.member_index for m in swapped.cell("H", "*Cl").members] == [1, 5]


def test_backgrounds_are_exact_and_most_common_first_with_a_fixed_tie_break():
    rows = [
        row(0, H(1), H(2), H(3)), row(1, CL(1), H(2), H(3)), row(2, H(1), ME(2), H(3)),
        row(3, H(1), H(2), CL(3)), row(4, CL(1), ME(2), CL(3)),
    ]
    offered = sp.backgrounds(rows, 1, 2)
    assert [(b.text(), b.count) for b in offered] == [("R3 = H", 3), ("R3 = *Cl", 2)]
    values = {i: reading(float(i)) for i in range(5)}
    default = sp.build_grid(rows, values, 1, 2)
    assert default.elsewhere == 2 and [m.member_index for m in default.cell("H", "H").members] == [0]
    other = sp.build_grid(rows, values, 1, 2, offered[1])
    assert other.elsewhere == 3 and [m.member_index for m in other.cell("*Cl", "*C").members] == [4]


def test_a_group_straddling_an_axis_and_another_position_is_never_put_in_a_cell():
    rows = [row(0, CL(1), RGroupAssignment((2, 3), "*CCC*")), row(1, ME(1), H(2), H(3))]
    grid = sp.build_grid(rows, {0: reading(1), 1: reading(2)}, 1, 2)
    assert [index for index, _why in grid.not_representable] == [0]
    assert "R2/R3" in grid.not_representable[0][1] and "R3" in grid.not_representable[0][1]
    assert [m.member_index for cell in grid.cells.values() for m in cell.members] == [1]


def test_a_group_occupying_both_axes_is_one_assignment_in_the_cell():
    rows = [row(0, CL(1), RGroupAssignment((2, 3), "*CCC*"))]
    grid = sp.build_grid(rows, {0: reading(1)}, 2, 3)
    assert grid.row_labels == ("*CCC*",) and grid.column_labels == ("*CCC*",)
    assert grid.cell("*CCC*", "*CCC*").state == sp.CELL_VALUES


def test_the_same_position_twice_is_refused():
    with pytest.raises(ValueError):
        sp.build_grid(ROWS, VALUES, 1, 1)
