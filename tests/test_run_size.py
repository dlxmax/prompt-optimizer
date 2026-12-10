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
