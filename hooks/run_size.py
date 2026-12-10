#!/usr/bin/env python3
"""Claude Code Stop hook: a reply that proposes or asks to start an LLM run must size it by the stages.

gemini-call-design section 0 lines 1-3 and section 3: a run is proposed with `Stage: <1.1-1.5>, <n> calls.`,
`Probe settles it: yes/no - <reason>.`, and, past 3 cases, a line on why a lower stage won't do. A probe
(1.1) is 1 run on 2-3 cases per wording. On 2026-12-10 a reply proposed 60 and then 108 Decisions calls for
one question's wording, because a reviewer said to probe "every speech"; the gate lines were never written.

On 2026-12-10 a reply also proposed a 20-speech commit replay labeled "Stage: 1.3" while a known miss was
still open (the lines were there, the stage was wrong), and a later reply asking to change "the run-size hook"
was sent back for a 190-call count it only mentioned as withdrawn.

Reads the hook JSON on stdin; prints {"decision": "block", "reason": ...} once. The next stop always passes.
"""
import json
import re
import sys

# "48 Decisions calls", "a 60-call test", "12 lite calls", "108 in all"
CALLS = re.compile(r"\b(\d{1,4})(?:[- ](?:more |new |extra )?(?:Decisions|lite|Flash(?:-Lite)?|Gemini|LLM|model|"
                   r"probe|span[- ]copy|uncached))?[- ]calls?\b", re.I)
TOTAL = re.compile(r"\b(\d{1,4}) (?:calls )?(?:in all|total)\b|\btotal(?: of)? (\d{1,4})\b", re.I)
# A reply that asks to start or proposes a run, not one reporting a finished run.
# The verb must stand alone ("run-size hook" is no run) and not be a noun after an article ("a test").
ASKS = re.compile(r"(?<![-\w])(?<!\ba )(?<!\bthe )(?:run|start|launch|bench|probe|test|replay|rerun|regrade)(?![-\w])"
                  r"[^?\n]{0,200}\?|\bshall I run\b|\bproceed\b[^?\n]{0,80}\?", re.I)
# "20 stored speeches", "15 Wed speeches", "a 20-speech replay", "4 students"
CASES = re.compile(r"\b(\d{1,3})(?:[- ](?:speech|student|case|transcript)s?\b|(?: [A-Za-z]+)? "
                   r"(?:speeches|students|cases|transcripts)\b)", re.I)
MISSES = re.compile(r"Open known misses:\s*(\d+)(.*)", re.I)
STAGE_CASES = {"1": 5, "2": 3}   # 1.1: 2-3 cases + 1-2 made-up controls; 1.2: 2-3 cases
WHOLE = 20              # a commit replay (grade_gate) or whole-set run
STAGE = re.compile(r"Stage:\s*1\.([1-5])\s*,\s*(?:about |roughly |~)?(\d{1,4})\s*calls", re.I)
SETTLES = re.compile(r"Probe settles it:\s*(?:yes|no)\b", re.I)
LOWER = re.compile(r"lower stage won'?t do", re.I)
# A Lite or Decisions run that stages nothing needs no ask (gate line 8). 2026-12-10: "Run the 20-speech commit
# check ... (about 80 calls, nothing staged)?" Max: "you should have done that as per your skill and hooks,
# without me asking."
NO_STAGE = re.compile(r"\b(?:stages nothing|nothing (?:is |gets )?staged|stages no\b|no staging|grades nothing)", re.I)
FLASH = re.compile(r"\bFlash\b(?!-Lite)", re.I)
RUN_QUESTION = re.compile(r"(?:^|\n)[^\n]*\b(?:run|start|launch|bench|replay|rerun)\b[^\n?]*\?\s*$", re.I)
PROBE_MAX = 12   # 1.1: up to 4 wordings x 3 cases, 1 run
SMALL = 6        # under this, no gate lines needed (one or two probe calls)

REASON = """Your reply proposes or asks to start an LLM run ({n} calls) without sizing it by gemini-call-design:
{faults}
Rewrite the proposal. Put the gate lines in the reply itself:
  Stage: <1.1-1.5>, <n> calls.
  Probe settles it: yes/no - <reason>.
  (more than 3 cases) <why a lower stage won't do>.
A probe (1.1) is 1 run on 2-3 cases that reach the changed text, per wording; widening (1.3) comes only after
a branch bench (1.2) read its outputs. A reviewer's or optimizer's "probe every case" sets what to test, not
how many: shrink it to the stage and say so. Stop sends back once; a question dialog is refused until it carries the lines."""


def _calls(text):
    totals = [int(a or b) for a, b in TOTAL.findall(text)]
    if totals:
        return max(totals)
    found = [int(n) for n in CALLS.findall(text)]
    return max(found) if found else 0


def _cases(text):
    found = [int(n) for n in CASES.findall(text)]
    return max(found) if found else 0


def _case_faults(text, stage):
    """Stage label against the case count; a whole-set replay names its open known misses."""
    cases, out = _cases(text), []
    cap = STAGE_CASES.get(stage.group(1)) if stage else None
    if cap and cases > cap:
        name = "a probe is 2-3 cases plus 1-2 controls" if stage.group(1) == "1" else "a branch bench is 2-3 cases"
        out.append(f"- stage 1.{stage.group(1)} on {cases} cases: {name}")
    if cases >= WHOLE:
        if stage and stage.group(1) in "1234":
            out.append(f"- {cases} cases labeled stage 1.{stage.group(1)}: 1.3 is the remaining known misses plus one "
                       "already-right case; a whole-set replay (the commit check's, or the owner's ask) is "
                       "`Stage: 1.5` and runs once, last")
        misses = MISSES.search(text)
        if not misses:
            out.append("- a whole-set replay with no `Open known misses: <n>` line (known misses on the changed "
                       "text, fixed or not)")
        elif int(misses.group(1)) and "approved" not in misses.group(2).lower():
            out.append(f"- {misses.group(1)} open known misses: reread each student's whole text first (10.7: "
                       "the models' level may be right; change your label if so), then fix the rest or get the "
                       "owner's OK to ship them, quoted, before the commit replay, so it runs once. Never ask "
                       "the owner to pick a level")
    return out


def faults(text):
    """Faults in a run proposal; [] when the text proposes no run or sizes it by the stages."""
    if not ASKS.search(text):
        return 0, []
    n = _calls(text)
    if n < SMALL:
        return n, []
    out = []
    stage = STAGE.search(text)
    if not stage:
        out.append("- no `Stage: <1.1-1.5>, <n> calls.` line")
    if not SETTLES.search(text):
        out.append("- no `Probe settles it: yes/no - <reason>.` line")
    if stage and stage.group(1) == "1" and int(stage.group(2)) > PROBE_MAX:
        out.append(f"- stage 1.1 at {stage.group(2)} calls: a probe is at most {PROBE_MAX} "
                   "(2-3 cases x 2-4 wordings, 1 run)")
    if n > 20 and not LOWER.search(text):
        out.append(f"- {n} calls with no line on why a lower stage won't do")
    out += _case_faults(text, stage)
    if NO_STAGE.search(text) and not FLASH.search(text) and RUN_QUESTION.search(text):
        out.append("- asks the user to start a Lite or Decisions run that stages nothing: gate line 8 says "
                   "start it without asking. Keep the gate lines, drop the question, and run it")
    return n, out


def _question_text(tool_input):
    """AskUserQuestion: the questions and their options, as one proposal."""
    parts = []
    for q in (tool_input or {}).get("questions") or []:
        parts.append(f"{q.get('question', '')}")
        parts += [f"{o.get('label', '')}: {o.get('description', '')}" for o in q.get("options") or []]
    return "\n".join(parts)


def decide(event):
    """Stop: block the reply once. PreToolUse on AskUserQuestion: deny the dialog (a run asked there skips Stop)."""
    if event.get("hook_event_name") == "PreToolUse":
        if event.get("tool_name") != "AskUserQuestion":
            return None
        n, found = faults(_question_text(event.get("tool_input")))
        if not found:
            return None
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": REASON.format(n=n, faults="\n".join(found))}}
    if event.get("stop_hook_active"):
        return None
    n, found = faults(event.get("last_assistant_message") or "")
    if not found:
        return None
    return {"decision": "block", "reason": REASON.format(n=n, faults="\n".join(found))}


if __name__ == "__main__":
    try:
        out = decide(json.load(sys.stdin))
    except ValueError as e:
        print(f"run_size: bad hook input: {e}", file=sys.stderr)
        sys.exit(1)  # shown to the user, does not block
    if out:
        print(json.dumps(out, ensure_ascii=False))
