"""The sandbox driver's host-side logic: protocol, log reading, process verdicts, report, menu inventory.

None of this starts a sandbox. What is held is that the driver fails closed: a stale, foreign or altered
answer is refused, a kill by the harness is not called a crash, a PASS without its postcondition is not a
PASS, and a real logged ERROR is never lost to log rotation.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HOST = ROOT / "tools" / "sandbox_driver" / "host"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HOST / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


protocol = _load("sbx_protocol")
health = _load("sbx_health")
report = _load("sbx_report")


# --- protocol -------------------------------------------------------------------------------------


def _result(body, **over):
    base = {"run": "r1", "seq": 3, "sha256": protocol.body_hash(body), "status": "ok", "output": "x"}
    base.update(over)
    return json.dumps(base)


def test_a_script_round_trips_and_its_body_hash_is_checked():
    text = protocol.make_script("r1", 3, "Click 1 2\r\nShot a", timeout=30, desc="d")
    script = protocol.parse_script(text)
    assert (script.run, script.seq, script.timeout) == ("r1", 3, 30)
    with pytest.raises(ValueError, match="hash"):
        protocol.parse_script(text + "; Remove-Item C:\\")


@pytest.mark.parametrize("text", ["Click 1 2", "# SBX not json\nx", '# SBX {"run":"r"}\nx'])
def test_a_script_without_a_usable_header_is_refused(text):
    with pytest.raises(ValueError):
        protocol.parse_script(text)


def test_only_the_answer_to_this_run_step_and_script_is_accepted():
    body = "Shot a"
    assert protocol.accept_result("r1", 3, body, _result(body))[0]["output"] == "x"
    for raw, reason in (
        (_result(body, run="old"), "run"),
        (_result(body, seq=2), "step"),
        (_result("Shot b"), "different script"),
        (_result(body, status="weird"), "status"),
        ("{not json", "malformed"),
        ("[1]", "not an object"),
    ):
        result, why = protocol.accept_result("r1", 3, body, raw)
        assert result is None and reason in why


def test_a_timeout_is_worded_by_what_the_guest_had_written():
    assert protocol.is_started(set(), 4) == "never-started"
    assert protocol.is_started({"4.start"}, 4) == "started-and-hung"
    assert protocol.is_started({"4.start", "4.done"}, 4) == "finished"


# --- log reading ----------------------------------------------------------------------------------

LINE = "2027-01-01 10:00:0{n} {level:<8} openchem.ui [MainThread] {msg}\n"


def _line(n, level, msg):
    return LINE.format(n=n, level=level, msg=msg)


def test_a_traceback_belongs_to_its_record_and_classification_is_by_level_and_cause():
    text = _line(1, "ERROR", "boom\nTraceback (most recent call last):\n  File x\nValueError: no") + _line(2, "WARNING", "careful")
    text = text.replace("boom\nTrace", "boom\nTrace")  # one record, continuation lines follow
    recs = health.parse_records(text)
    assert [r.level for r in recs] == ["ERROR", "WARNING"]
    assert "ValueError" in recs[0].message
    assert health.classify_record(recs[0]) == "error"
    assert health.classify_record(recs[1]) == "warning"
    offline = health.parse_records(_line(3, "ERROR", "ConnectionError: Max retries exceeded"))[0]
    assert health.classify_record(offline) == "expected_offline"
    tool = health.parse_records(_line(4, "ERROR", "ORCA is not installed"))[0]
    assert health.classify_record(tool) == "missing_tool"
    # the raw text is kept whatever the class
    assert "Max retries" in offline.raw


def test_the_cursor_never_repeats_a_record_and_follows_a_rotation(tmp_path):
    log = tmp_path / "openchem.log"
    log.write_text(_line(1, "INFO", "start") + _line(2, "ERROR", "first"), encoding="utf-8")
    cursor = health.LogCursor(tmp_path)
    assert [r.message for r in cursor.poll()] == ["start", "first"]
    assert cursor.poll() == []

    with log.open("a", encoding="utf-8") as handle:
        handle.write(_line(3, "ERROR", "second"))
    assert [r.message for r in cursor.poll()] == ["second"]

    # rotation: the content moves to .1 and a new file begins; the old records are not re-read,
    # and the records written to the new file are not lost
    log.rename(tmp_path / "openchem.log.1")
    log.write_text(_line(4, "ERROR", "after rotation"), encoding="utf-8")
    assert [r.message for r in cursor.poll()] == ["after rotation"]


def test_a_truncated_log_is_read_again_from_its_start(tmp_path):
    log = tmp_path / "openchem.log"
    log.write_text(_line(1, "INFO", "a" * 400), encoding="utf-8")
    cursor = health.LogCursor(tmp_path)
    cursor.poll()
    log.write_text(_line(2, "ERROR", "short"), encoding="utf-8")
    assert [r.message for r in cursor.poll()] == ["short"]


def test_a_line_still_being_written_waits_for_its_newline(tmp_path):
    log = tmp_path / "openchem.log"
    log.write_text(_line(1, "ERROR", "whole") + "2027-01-01 10:00:02 ERROR    x [t] par", encoding="utf-8")
    cursor = health.LogCursor(tmp_path)
    assert [r.message for r in cursor.poll()] == ["whole"]
    with log.open("a", encoding="utf-8") as handle:
        handle.write("tial\n")
    assert [r.message for r in cursor.poll()] == ["partial"]


def test_an_error_turned_into_info_stops_being_an_error():
    """The mutation check: the detector must depend on the level, not on the word 'error'."""
    as_error = health.parse_records(_line(1, "ERROR", "real failure"))[0]
    as_info = health.parse_records(_line(1, "INFO", "real failure"))[0]
    assert health.classify_record(as_error) == "error"
    assert health.classify_record(as_info) == "none"


# --- process verdicts -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("kwargs", "verdict"),
    [
        (dict(alive=True, responsive=True, exit_code=None, harness_killed=False, crash_artifacts=[]), "ok"),
        (dict(alive=True, responsive=False, exit_code=None, harness_killed=False, crash_artifacts=[]), "hang"),
        (dict(alive=True, responsive=None, exit_code=None, harness_killed=False, crash_artifacts=[]), "unknown"),
        (dict(alive=False, responsive=None, exit_code=1, harness_killed=True, crash_artifacts=["x.dmp"]), "harness_killed"),
        (dict(alive=False, responsive=None, exit_code=0, harness_killed=False, crash_artifacts=[]), "process_exit"),
        (dict(alive=False, responsive=None, exit_code=0xC0000005, harness_killed=False, crash_artifacts=[]), "crash"),
        (dict(alive=False, responsive=None, exit_code=1, harness_killed=False, crash_artifacts=["a.dmp"]), "crash"),
    ],
)
def test_process_verdicts_never_call_a_harness_kill_a_crash(kwargs, verdict):
    assert health.classify_process(**kwargs) == verdict


# --- report ---------------------------------------------------------------------------------------


def test_a_pass_needs_its_postcondition():
    assert report.final_status({"status": "PASS", "postcondition_met": True}) == "PASS"
    assert report.final_status({"status": "PASS"}) == "UNJUDGED"
    assert report.final_status({"status": "PASS", "postcondition_met": "yes"}) == "UNJUDGED"
    assert report.final_status({"status": "nonsense"}) == "UNJUDGED"
    assert report.final_status({}) == "UNJUDGED"


def test_the_report_keeps_bugs_notes_driver_problems_and_expectations_apart():
    err = {"class": "error", "raw": "2027-01-01 10:00:01 ERROR x [t] boom"}
    off = {"class": "expected_offline", "raw": "2027-01-01 10:00:02 ERROR x [t] ConnectionError"}
    events = [
        {"step": "1", "command_id": "a", "status": "FAIL", "observed": "dialog did not open", "screenshot": "s1.png"},
        {"step": "2", "command_id": "b", "status": "PASS", "postcondition_met": True, "log_records": [err]},
        {"step": "3", "command_id": "c", "status": "DRIVER_ERROR", "observed": "target was disabled; action was not performed"},
        {"step": "4", "command_id": "d", "status": "EXPECTED_OFFLINE", "log_records": [off]},
        {"step": "5", "command_id": "e", "status": "PASS"},
        {"step": "6", "command_id": "f", "status": "PASS", "postcondition_met": True},
        {"step": "7", "command_id": "g", "status": "UNJUDGED", "kind": "usability", "observed": "no reason shown for disabled entry"},
    ]
    text = report.render(events, {"run": "r1", "commit": "abc"})
    bugs = text.split("## Bugs")[1].split("## Usability")[0]
    assert "#### 1:" in bugs and "#### 2:" in bugs  # a PASS whose log gained a real error is a bug
    assert "#### 3:" not in bugs
    assert "#### 7:" in text.split("## Usability notes")[1].split("## Driver")[0]
    assert "#### 3:" in text.split("## Driver problems")[1].split("## Blocked")[0]
    assert "#### 5:" in text.split("## Unjudged")[1].split("## Expected")[0]  # a PASS with no evidence
    assert "#### 4:" in text.split("## Expected")[1]
    assert "abc" in text and "not recorded" in text  # identity shown, missing fields said to be missing


def test_a_report_with_no_events_reports_nothing_passed():
    text = report.render([], {})
    assert "total | 0" in text and "Passed (0)" in text


def test_unreadable_event_lines_become_unjudged_not_dropped(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text('{"step": "1", "status": "FAIL"}\nnot json\n', encoding="utf-8")
    events = report.read_events(path)
    assert [report.final_status(e) for e in events] == ["FAIL", "UNJUDGED"]


#: Commands registered for a shortcut that no menu offers. Shortcut-only commands: they need the keyboard crawl, not the menu crawl.
NOT_IN_THE_MENU_BAR = {"command_palette", "panel_rail_visibility", "search_facts"}

# --- menu inventory (a real window, offscreen) -----------------------------------------------------


def test_the_inventory_matches_the_command_snapshot_and_gives_every_command_a_path(qapp, tmp_path):
    from openchem.app.main_window import MainWindow
    from openchem.app.session import SessionManager
    from openchem.app.settings import Settings
    from openchem.bootstrap import build_service_container

    inventory = _load("menu_inventory")
    services = build_service_container()
    settings = Settings(services.event_bus)
    settings.set("plugins/project_directory", str(tmp_path / "none"))
    settings.set("plugins/user_directory", str(tmp_path / "none2"))
    window = MainWindow(services, settings, SessionManager())
    try:
        rows = inventory.inventory(window)
    finally:
        window.close()
    snapshot = {r["id"]: r for r in json.loads((ROOT / "tests" / "fixtures" / "menu_commands.json").read_text(encoding="utf-8"))}
    # identity (id, default shortcut) is held to the snapshot; path and enabled are observations
    known = [r for r in rows if r["id"] is not None]
    for row in known:
        assert row["id"] in snapshot, row
        assert row["default_shortcut"] == snapshot[row["id"]]["default"], row
    assert all(r["path"] for r in rows)
    assert len({(r["path"], r["label"]) for r in rows}) == len(rows)
    ids = [r["id"] for r in known]
    assert len(ids) == len(set(ids)), "a command is listed twice"
    # every snapshot command must be reachable from the menu bar, or be named here as deliberately not
    assert set(snapshot) - set(ids) == NOT_IN_THE_MENU_BAR, sorted(set(snapshot) - set(ids) - NOT_IN_THE_MENU_BAR)


# --- judge ------------------------------------------------------------------------------------------

judge = _load("sbx_judge")
ALIVE = {"alive": True, "responsive": True, "exit_code": None, "crash_artifacts": []}


def _facts(**over):
    base = {"nav": "ready", "enabled": True, "activated": True, "policy": "activate", "new_windows": [], "health": ALIVE, "has_reason": False}
    base.update(over)
    return base


def test_a_window_that_opened_is_a_pass_and_nothing_else_is():
    assert judge.judge(_facts(new_windows=["About"]))["status"] == "PASS"
    assert judge.judge(_facts(new_windows=["About"]))["postcondition_met"] is True
    none = judge.judge(_facts())
    assert none["status"] == "UNJUDGED" and "postcondition_met" not in none
    assert judge.judge(_facts(activated=False))["status"] == "UNJUDGED"


def test_a_dialog_that_ignores_escape_is_a_usability_note_on_a_pass():
    out = judge.judge(_facts(new_windows=["Settings"], stuck_windows=["Settings"]))
    assert (out["status"], out["kind"]) == ("PASS", "usability") and "Escape" in out["observed"]


def test_disabled_entries_are_expected_but_a_missing_reason_is_noted():
    with_reason = judge.judge(_facts(nav="disabled", has_reason=True))
    assert with_reason["status"] == "EXPECTED_DISABLED" and "kind" not in with_reason
    silent = judge.judge(_facts(nav="disabled"))
    assert silent["status"] == "EXPECTED_DISABLED" and silent["kind"] == "usability"


@pytest.mark.parametrize("nav", ["not_found", "ambiguous", "not_foreground", "nav_failed"])
def test_an_entry_the_driver_could_not_reach_is_a_driver_error_never_an_app_bug(nav):
    assert judge.judge(_facts(nav=nav, activated=False))["status"] == "DRIVER_ERROR"


def test_process_states_outrank_everything_and_exit_is_expected_only_for_exit():
    gone = {"alive": False, "responsive": None, "exit_code": 0, "crash_artifacts": []}
    assert judge.judge(_facts(health=gone))["status"] == "PROCESS_EXIT"
    assert judge.judge(_facts(health=gone, policy="exit"))["status"] == "PASS"
    crashed = dict(gone, exit_code=0xC0000005)
    assert judge.judge(_facts(health=crashed, policy="exit"))["status"] == "CRASH"
    assert judge.judge(_facts(health=dict(ALIVE, responsive=False), new_windows=["x"]))["status"] == "HANG"
    assert judge.judge(_facts(health=gone, harness_killed=True))["status"] == "BLOCKED"


def test_events_written_by_windows_powershell_with_a_bom_are_read(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_bytes(b'\xef\xbb\xbf{"step": "1", "status": "FAIL"}\n{"step": "2", "status": "FAIL"}\n')
    assert [e["step"] for e in report.read_events(path)] == ["1", "2"]


def test_a_step_during_which_an_unexpected_error_was_logged_is_a_bug_whatever_its_own_status():
    err = {"class": "error", "raw": "2027-01-01 10:00:01 ERROR x [t] boom"}
    off = {"class": "expected_offline", "raw": "x"}
    text = report.render([
        {"step": "1", "status": "UNJUDGED", "log_records": [err]},
        {"step": "2", "status": "EXPECTED_DISABLED", "log_records": [err]},
        {"step": "3", "status": "UNJUDGED", "log_records": [off]},
    ], {})
    bugs = text.split("## Bugs")[1].split("## Usability")[0]
    assert "#### 1:" in bugs and "#### 2:" in bugs and "#### 3:" not in bugs


def test_launching_an_external_program_window_is_a_pass_with_that_said():
    out = judge.judge(_facts(foreign_window=True))
    assert out["status"] == "PASS" and "external" in out["observed"]


def test_log_records_belong_to_the_step_that_had_begun_when_they_were_written():
    build = _load("build_report")
    events = [{"time": "2027-01-01 10:00:00"}, {"time": "2027-01-01 10:00:05"}, {"time": "2027-01-01 10:00:09"}]
    recs = health.parse_records(
        "2027-01-01 09:59:59 ERROR    a [t] at startup\n"
        "2027-01-01 10:00:07 ERROR    a [t] during step two\n"
        "2027-01-01 10:00:09 WARNING  a [t] on the boundary second\n")
    build.attach_logs(events, recs)
    assert [len(e["log_records"]) for e in events] == [1, 1, 1]
    assert "startup" in events[0]["log_records"][0]["raw"] and "step two" in events[1]["log_records"][0]["raw"]
