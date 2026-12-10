import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("run_size", Path(__file__).parent.parent / "hooks" / "run_size.py")
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)

# The two proposals of 2026-12-10 that started this hook.
BIG = ("Cost: 24 lite calls (12 Wed + 12 Thu span copies), then 84 Decisions calls (3 wordings x 28 cases), "
       "108 in all.\n\nRun the 108-call return-to-opening test on the 15 Wed speeches?")
MID = ("That costs 12 lite calls and 48 Decisions calls.\n\nRun the 60-call return-to-opening test on all 15 Wed "
       "speeches?")
GOOD = ("Stage: 1.1, 9 calls.\nProbe settles it: yes - one question's wording alone.\n"
        "3 cases x 3 wordings.\n\nRun the 9-call probe on Feruz, Chaewon and Dayeong?")


def _block(text, active=False):
    return rs.decide({"last_assistant_message": text, "stop_hook_active": active})


def test_big_proposal_without_gate_lines_goes_back():
    out = _block(BIG)
    assert out["decision"] == "block"
    assert "108 calls" in out["reason"] and "Stage:" in out["reason"] and "lower stage" in out["reason"]


def test_mid_proposal_goes_back():
    assert _block(MID)["decision"] == "block"


def test_sized_probe_passes():
    assert _block(GOOD) is None


def test_probe_stage_over_its_size_goes_back():
    text = ("Stage: 1.1, 48 calls.\nProbe settles it: yes - wording.\nA lower stage won't do: none.\n"
            "Run the 48-call probe?")
    out = _block(text)
    assert "stage 1.1 at 48 calls" in out["reason"]


def test_widen_stage_with_reason_passes():
    text = ("Stage: 1.3, 30 calls.\nProbe settles it: no - code path after the branch bench.\n"
            "A lower stage won't do: 1.2 ran on Karen and Gaon; these are the remaining known misses.\n"
            "Run the 30-call widen bench?")
    assert _block(text) is None


def test_report_of_a_finished_run_passes():
    assert _block("The probe used 20 Decisions calls. Karen moved to breaks_view 0.83.") is None


def test_tiny_run_needs_no_gate_lines():
    assert _block("Run the 2-call probe on Karen?") is None


def test_second_stop_always_passes():
    assert _block(BIG, active=True) is None


def _ask(question, description=""):
    return rs.decide({"hook_event_name": "PreToolUse", "tool_name": "AskUserQuestion",
                      "tool_input": {"questions": [{"question": question, "options": [
                          {"label": "Yes", "description": description}, {"label": "No", "description": "Stop"}]}]}})


def test_run_asked_in_a_dialog_is_denied():
    out = _ask("Run the 108-call test on all speeches?", "84 Decisions calls + 24 lite calls")
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_sized_dialog_passes():
    assert _ask("Run the 9-call probe on Feruz, Chaewon and Dayeong?",
                "Stage: 1.1, 9 calls. Probe settles it: yes - wording alone.") is None


def test_other_tools_pass():
    assert rs.decide({"hook_event_name": "PreToolUse", "tool_name": "Bash",
                      "tool_input": {"command": "echo run the 108-call test?"}}) is None


# 2026-12-10: the gate lines were present, but a 20-speech commit replay was labeled 1.3 with a known miss open.
REPLAY_AS_WIDEN = ("Stage: 1.3, about 190 calls (about 40 Lite and 150 Decisions).\n"
                   "Probe settles it: no - the commit check needs a whole-grader replay of at least 20 stored speeches.\n"
                   "More than 3 cases: a 2-3 student run won't do, so a lower stage won't do.\n\n"
                   "Run the 20-speech replay (about 190 calls), then commit the grader?")


def test_whole_set_replay_labeled_widen_goes_back():
    out = _block(REPLAY_AS_WIDEN)
    assert "20 cases labeled stage 1.3" in out["reason"]
    assert "Open known misses" in out["reason"]


def test_commit_replay_with_an_open_known_miss_goes_back():
    text = REPLAY_AS_WIDEN.replace("Stage: 1.3", "Stage: 1.5").replace(
        "\n\nRun", "\nOpen known misses: 1 (Abigel's credits).\n\nRun")
    out = _block(text)
    assert "1 open known misses" in out["reason"]
    assert "labeled stage" not in out["reason"]


def test_commit_replay_with_no_open_misses_passes():
    text = REPLAY_AS_WIDEN.replace("Stage: 1.3", "Stage: 1.5").replace(
        "\n\nRun", "\nOpen known misses: 0.\n\nRun")
    assert _block(text) is None


def test_commit_replay_with_an_approved_miss_passes():
    text = REPLAY_AS_WIDEN.replace("Stage: 1.3", "Stage: 1.5").replace(
        "\n\nRun", "\nOpen known misses: 1, shipping approved by Max 2026-12-10 (\"ship it\").\n\nRun")
    assert _block(text) is None


def test_branch_bench_over_three_cases_goes_back():
    text = ("Stage: 1.2, 38 calls.\nProbe settles it: no - code path.\nA lower stage won't do: interaction.\n"
            "Run the branch bench on 6 Wed students?")
    assert "stage 1.2 on 6 cases" in _block(text)["reason"]


def test_probe_with_controls_passes():
    text = ("Stage: 1.1, 6 calls.\nProbe settles it: yes - wording.\n"
            "Run the probe on 4 cases (2 students, 2 made-up controls)?")
    assert _block(text) is None


# 2026-12-10: a reply asking to change "the run-size hook", with a withdrawn 190-call replay mentioned above it.
def test_question_about_the_run_size_hook_is_no_run():
    text = ("No run is proposed. The run-size hook fired because the message mentioned the 190-call replay I've "
            "already withdrawn.\n\nMake the two changes to the run-size hook and the skill, plus a test for the "
            "false trigger?")
    assert _block(text) is None


def test_replay_verb_counts_as_a_run():
    assert _block("That is 40 Lite and 150 Decisions calls.\n\nReplay the 20 stored speeches?")["decision"] == "block"


def test_no_stage_decisions_run_asked_as_a_question_is_sent_back():
    ask = ("Stage: 1.5, about 80 calls.\nProbe settles it: no - the commit check needs the whole grader.\n"
           "More than 3 cases: the commit check needs 20; a lower stage won't do.\nOpen known misses: 0.\n\n"
           "Run the 20-speech commit check now (about 80 calls, nothing staged)?")
    n, found = rs.faults(ask)
    assert any("start it without asking" in f for f in found)
    started = ask.replace("Run the 20-speech commit check now (about 80 calls, nothing staged)?",
                          "Starting the 20-speech replay now (nothing staged). Shall I run more?")
    assert not any("start it without asking" in f for f in rs.faults(started.replace("Shall I run more?", ""))[1])


def test_flash_run_may_still_be_asked():
    ask = ("Stage: 1.3, 30 calls.\nProbe settles it: no - placeholder fill.\n"
           "Run the 30 Flash calls on 3 cases (nothing staged)?")
    assert not any("start it without asking" in f for f in rs.faults(ask)[1])
