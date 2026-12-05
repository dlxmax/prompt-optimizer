---
name: gemini-call-design
description: Use for any work on a prompt that a Gemini call sends: writing, rewording, reviewing or debugging a prompt, grader question, rubric criterion, Decisions question (gemini-decision-1), feedback or lesson-generation prompt, cutoff, bench or schema, even when the user just says "the prompt", "the grader" or "fix the wording". Also for code that turns model replies into levels (level rules, caps), for reading a replay or regrade, and before telling the user a grade or grader output is right, wrong, fixed or should change ("are you sure?", "compare these two"). Also when adding or changing a Gemini API call (google-genai, Interactions, gemini-* ids), its model, thinking level or fallback chain, and before sending a Gemini prompt to prompt-optimizer. Load it before the first edit, run or verdict, however small, and reload it after compaction. Decides code vs Decisions vs embeddings vs a generating call, tier, thinking, splitting, schema, bench, label checks. Not for edits that touch no LLM prompt, call or grade.
---

# Gemini call design

Decide the architecture before writing the prompt. Cited guides sit in the plugin root: join this skill's base directory (shown when the skill loads) with `../../<GUIDE>.md` and Read that absolute path. Read a cited guide when you set the parameter or route that line names. "Best practices" below means `GEMINI_3X_API_BEST_PRACTICES.md`.

Requires the ask-gemini plugin (dlxmax/ask-gemini) >= 0.4.7 for `probe.py` (`generate`/`decide`/`embed`, `-m`, `--thinking`, `--fallback-class`). Missing or older: tell the user to install or update it; until then skip the probe, say it was skipped, and never substitute a bench.

## 0. Gate: answer before you offer, propose or start any run or cutoff change, state a verdict on an output or recommend a grade change (line 10), commit or report moved levels (line 11), code a level rule (line 12), or say a case was checked (line 13)

Answer these when you propose the run, not only before starting it. The user's "yes, check those" approves the check, not the route you named; re-answer line 2 before running.
1. `Stage: <1.1-1.5>, <n> calls.`
2. `Probe settles it: yes/no - <reason>.` yes -> `probe.py` only. no needs a named reason: rule interaction with the rest of the prompt, placeholder fill, or a code path. Writing line 1 does not answer line 2.
3. More than 3 cases -> one line on why the lower stage is not enough. No line, no run.
4. Changing a cutoff -> check 2.3.4 first.
5. After a PASS: name the next stage, or the user says stop. Never propose a restart or ship while a known miss has not seen the change.
6. Before proposing a fix or fix run: `Miss by the use bar: yes/no - <reason>.` State what the field is used for and the bar it must clear (a student feedback line: false, patently wrong or unreadable; else it passes). Judge only the output code will use (the kept version), not every candidate. "Awkward" or "loses detail" is not a miss unless the owner labeled it one: one line at most, no probe, no fix.
7. Never ask the owner for a level, mid-band included: settle it by 10.6. Before asking for any other label or a cutoff: apply line 6, then run the 2.3.5 controls probe; ask only if both leave it open. Owner labels, once they exist, set thresholds (2.3.1) and ground truth (3.5); their absence never blocks a run or a cutoff, and never keeps a cutoff provisional (2.3.1).
8. Runs within the limits of section 3, item 3 (any Lite or Decisions run, up to 5 Flash calls) need no ask: start them. A staged, unposted write after a cache snapshot is reversible: no ask.
9. PASS = the optimizer's own `PASS` label; "provisional" or fixes pending is not one. No bench or commit before it. A declined fix goes back to the optimizer with the reason: a fault a real output shows (section 5, 2.1.1), never a score that moved. The probability is the output under judgment (10.1); one that stays on the same side of its cutoff changes nothing.
10. Before calling any output or level right, wrong, a miss, improved, or the same as another case, and before recommending a grade change (line 6, a review, a hand edit, a findings file, a report, a task handed to another step): `Label check: <criterion text> | <the student's words> | <2-3 peers on the same criterion>.`
   10.1. Quote the owner's rubric or course material, never the pipeline's own rule, and say which rule the output applied. The finding string and the probability are the output under judgment, never its evidence.
   10.2. "Same as X" needs both cases side by side on every part of the criterion, not only the shared fault.
   10.3. A label with neither a line 10 nor a filled line 11 row is unconfirmed: write it as "my label (unconfirmed)" or "not checked", never "is false" or "is right", so later steps do not inherit it as fact. It never supports a grade change or a fix. A line 11 row covers only that case's new level: a grade-change recommendation or a "same as" claim still needs line 10.
   10.4. Line 6 and "don't nitpick" limit which faults you raise, never the check on a claim you make.
   10.5. A label arriving in task arguments or an earlier findings file gets line 10 before line 1.
   10.6. Settle the level yourself: the rubric's words; where they are unclear, the book or course material the rubric is built on. An owner ruling on a near-identical case outranks your reading of either. Give one level and the words that decide it, never "borderline", two options or "your call".
   10.7. A model that keeps the opposite answer across two wordings while controls behave: re-run line 10 before a third wording, and say "my label may be wrong".
   10.8. Read the student's whole text, never the passage built for the model: a fact sent without its source was sourced two lines later. Name each case by its student, never by a name inside their text.
11. A replay, regrade or bench moved any level (prompt, cutoff, code rule or mapping): before the commit or report, run `scripts/moves.py init`, fill each row from the student's text, then run `scripts/moves.py check` (this skill's base directory; `--help` gives the formats). Each moved case is a new claim, not a consequence of the rule: knowing which rule fired does not make the new level right.
   11.1. `set_by` is who chose the reference level: owner, me or pipeline. Only an owner's level counts as agreement. A level you set cannot confirm the rule built from it, and never sits under a heading like "yours".
   11.2. Reread the student's text for each row marked AWAY before the report, and name each one there on its own.
   11.3. After a new replay, `moves.py init --merge` keeps filled rows that still match. Paste the script's count lines into the report. A row the script marks not read blocks the commit; a report sent while rows are unread lists them as not checked. A row marked `wrong` -> fix the rule, or report the case as a known miss.
   11.4. A bench against an earlier code output reports "levels identical to baseline <name>; none claimed right", never "kept its level". A hook reply is a report: check its dates, names and counts against the files before sending.
12. A level rule drawn from one case: before coding it, name one contrast case that meets the rule's condition and should keep its level (made up if no real one exists). It moves too -> the condition is too wide.
13. Say a case or a move was "checked", "inspected", "verified", "explained" or any equivalent only if it has a line 10 or a filled line 11 row saved in a file. A compaction summary is not evidence: reopen that file before repeating its verdict. No file: write the row from the student's text first.

## 1. Route each job, first match wins

1. Countable, arithmetic, substring, date, set, regex, dedup, empty or junk input, band or total from check answers: **code**. A meaning question whose answer turns on how many of something the item has is a count (a Wonder Walk with one stop is a gap; the model kept calling one stop a "tour"): lite extracts the spans, code counts. (`GRADING_PIPELINE.md` G1.3, G1.4, G2)
   1.1. Skip the call on empty input.
   1.2. Code verifies each quote: normalise case and punctuation, then require a substring of the part's own source span, never the whole document. An unmatched quote is dropped, and a pass that rested on it does not stand.
   1.3. A copy field has three states: none, verified text, unverified; unverified never reads as none.
   1.4. Positions (earliest, first, share of words), counts, shortest or longest, and levels are code on verified spans: a model asked for "the shortest" weighs meaning over length.
2. Output is a level or a choice with no text, or the same answer on rerun matters (regrades, appeals), or a generating call over-flags: **Decisions API** (`gemini-decision-1`). Offload every such judgment here before a generating call. First ask whether a generating call should run at all: a Decisions gate on its input often removes the error. A job comparing two texts checks route 3 first. (`GEMINI_DECISIONS.md`)
   2.1. Not for: countable parts, originality or AI authorship, feedback text or quotes, "said before the stop point vs only after it". Exempt items that assert nothing (opinion questions) in code first.
   2.2. Question design:
      2.2.1. Send only the item under judgment; when it has parts (a plan's topic, visuals, stops), send only the part the question names, since a whole plan let the visuals decide a topic-fit question.
      2.2.2. A meaning check gets the source besides the item, else it rejects good restatements for missing context: whole for claim-support checks; for a part defined by position (opening, ending), a slice code cuts, benched on the cases it must answer.
      2.2.3. Ask one choice among contrasting failure kinds, never a bare yes/no; competing candidates go in one choice question. An outlier (even split, no clear answer) gets its own leave-a-note branch.
      2.2.4. Ask what the item is, never what a later step would need. Define every referent; use the plain concept name, not the course label. Ask for the everyday concept ("is this the gist?"), not a strict sameness test: a strictness word makes the model punish any lost detail. A gist check can miss a dropped qualifier that is the point of contention (unbenched).
      2.2.5. Options are mutually exclusive, each with a test case that lands in it:
         2.2.5.1. Check every positive case against every option; rewrite when one fits two.
         2.2.5.2. Test a "none" option on the best cases too.
         2.2.5.3. Keep "not a match" exclusions narrow.
         2.2.5.4. Probe a widening clause ("also counts") on one option against already-right cases of the sibling options too: one moved its target 0.17 -> 0.33 and drained a sibling 0.57 -> 0.47.
      2.2.6. Bench the question alone (probe, section 3, 1.1) on one hand-written item per type, near-misses included, before a pipeline bench.
   2.3. Cutoffs:
      2.3.1. Without a teacher's graded set, set thresholds by 2.3.5; with one, sweep it per 2.3.3. Read P(none) as its own signal. A cutoff stays provisional until it has two positives from two different inputs, each with a gate line 10 check; missing owner labels are never the reason, and the to-do is that check on the second positive. Ship it marked provisional and list it under `Unbenched:`. The default 0.5 is an uncalibrated placeholder.
      2.3.2. Record the gold-file version beside the cutoff, log the probabilities, keep the cutoff in a sidecar or env-overridable constant, and say when only the yes branch was tested.
      2.3.3. Freeze the gold version before the sweep. Pick the cutoff on one set, report it on cases not used to pick it, and leave a margin above the lowest gold positive.
      2.3.4. P 0.3-0.7 on cases that should be clear (re-check your own label first, 3.5) is a design fault: redesign the options, question or context, never the cutoff. A clear case crossing the cutoff between reruns ships only as a known miss in the report with the redesign as the next step; passing line 6 does not clear it. The user asks to lower it, or says rejected items are fine -> offer a rewording probe beside the cutoff change: "this band means the question is off; one probe call can test a rewording."
      2.3.5. A cutoff or question check = `probe.py decide` on the 2-3 items in question plus 1-2 made-up bad controls, inputs written as text files. Never rerun the writer to get Decisions inputs; calibrating a cutoff does not need every case.
   2.4. A call that copies a quote and also judges it is two jobs: lite copies spans, Decisions judges, code verifies quotes and sets levels, positions and counts. Convert probabilities in code to the fields the existing level code reads, so that code does not change. Take the decide function as an argument; None keeps the lite answers (patterns: `GEMINI_CALL_PATTERNS.md`).
   2.5. Moving a level judgment from lite to Decisions is not a drop-in. Bench at least one top-level and one bottom-level anchor, and report branch-flag changes between the two routes. A check that fails its bench on Decisions stays on lite.
   2.6. Over-flag in the other direction: when lite's false negatives cost more than its false positives, lite "yes" stands and lite "no" is overturned only when Decisions reaches a stated cutoff.
   2.7. A generator receiving input it should not: route upstream with a Decisions question before building downstream rules or re-calls to repair its output.
   2.8. Shortest restatement that keeps the meaning: lite writes 3-4 versions of different lengths; Decisions asks keep/lose per version, source included; code takes the shortest kept.
   2.9. A Decisions request carries model, input and questions only: the thinking rules in section 2 apply to generating calls.
   2.10. A generating check that flips (verdict changes across uncached runs of the same input) on every model in the chain after two wordings, while a Decisions question on the same part matches the label checked per gate line 10: code takes the Decisions answer for that part and drops the check from the generator. No third wording.
   2.11. A rule that trusts a Decisions miss needs one shortfall option to be the top option by itself, never the shortfall options summed against answered: answered at 0.42 was top, the misses summed higher, and a false miss was trusted.
3. Similarity across sources: copying and reuse, draft-to-final change, retrieving nearest examples or slides, duplicates across lessons, grouping by theme: **embeddings**. (`GEMINI_EMBEDDINGS.md`)
   3.1. Not for: quality level, AI detection, grounding, top-k evidence pruning, "same question?" inside one topic. Similarity finds the same topic, not whether a passage states the fact: claim support is Decisions on the whole source.
   3.2. Bench each model and task type separately; one that collapses (cosines near 0 for every pair) is a setup fault, not a cutoff. A flag listed in the plan ships wired into the run with its bench, or is listed under `Unbenched:` as not wired.
4. One narrow question, or lines written from already-checked findings: **Flash-Lite**, one job per call. Not when a miss means invented facts, dropped items or lookalike matching: that is Flash. (best practices 9.2)
5. Weighing the whole text, or prose weighing several findings: **Flash**. Name why.
   5.1. Hard tier, UNBENCHED: when lite and Decisions both fail an extremely hard judgment, one medium call to the hard-tier model bundling 2-3 related judgments, within its per-key limits. (best practices 9.9, 10.5)
6. Feedback text: a generating call that receives the fixed level and findings as inputs, never internal labels. (`FEEDBACK_GENERATION.md` F11, F12)
7. A call that receives answers it did not compute (code or earlier calls) and would branch on them: code picks the branch and passes only the problem to address to a dedicated call.
   7.1. Review that branch code with the prompts: every finding reaches the call that addresses it, whatever check failed first (a missing part hid every later gap).

## 2. Each generating call

1. Thinking: set explicitly per call, job named beside it. Copy or split word for word: minimal; on a model that rejects minimal (HTTP 400): low, and state there is no equal floor. Model decides where an item ends: low. Every other job, lines from already-checked findings included: medium; low only where a bench shows medium under-returns or truncates at the output cap. (`GEMINI_3X_API_BEST_PRACTICES.md` 8)
2. Misses persist at medium on a sound prompt:
   2.1. Flips, quote echo, or broken bans -> never raise the level; fix the wording, narrow the call, or move the check to code.
   2.2. Other misses -> one high try: 3 uncached runs of the failing case plus a control, kept only if it beats medium on all three (tie: keep the lower level). Skip it on a 3.1 Flash-Lite leg: there it fixed none of 3 misses in about 18 calls.
   2.3. Still failing, or high skipped -> split into two medium calls.
   2.4. A ban ("never name X") can cause the invention it forbids: probe with and without it (section 3, item 1.1).
3. Split (`GRADING_PIPELINE.md` G1.1, G1.2):
   3.1. Each first-pass judgment check gets its own call. A second look or rescue that can turn a miss into a pass is a judgment, not extraction: one question's parts may share a call, never parts from different questions (benched on 2 cases, gemini-3.1-flash-lite, medium).
   3.2. Presence extraction may share one call (about 10, unbenched).
   3.3. A call that also writes prose carries at most 3-4 asks until benched.
   3.4. Also split when a call joins 3+ conditions in one verdict, bundles feedback with checks, or one check flips.
   3.5. Past about 6 calls per item, question each.
   3.6. Already split once: fix wording or route to code/Decisions (route 2.10) before splitting again.
   3.7. A split that fixed a failure: report the grouping you benched and the cost in added calls; list any untried middle grouping (a smaller set of parts per call) under `Unbenched:`.
4. Flaky output: narrower checks, code, or Decisions. Never voting, majority runs, or temperature. Delete `temperature`, `top_p`, `top_k`. (`GRADING_PIPELINE.md` G8; best practices 9.4)
5. Schema: reasoning and quotes before the verdict; no model-computed counts or totals; an abstain path for thin input; an output cap on long output. (`GRADING_PIPELINE.md` schema essentials, G2, G9)
   5.1. Student or source text goes inside a labeled block, with the data-only instruction stated outside it; the prompt says to rely only on that text.
   5.2. Define the task from the rubric or source (what the genre or path should look like), never from the failing case. Fixed strings the student sees (stock lines, failure templates) follow the same rule and are checked against the source like generated prose.
   5.3. Feedback prose: let the call write freely and check it with Decisions and code, rather than demanding verbatim quotes in the prose.
   5.4. A clause widening what counts as the student's own words ("their own guess counts, however tentative") needs a code guard: drop a quote lying wholly inside quote marks or brackets, since one passed a quoted speech line; keep a sentence that only embeds a short quoted phrase.
6. Fallback chain:
   6.1. Never a Lite model after a Flash model; no retired models. (best practices 9.7)
   6.2. Thinking level valid on every leg; log which model answered, for every call class, Decisions included.
   6.3. Model ids and levels from the Gemini docs MCP, not memory.
   6.4. A failure only the older or weaker leg shows: rerun it on that leg with the call split first, since the stronger model can hide a bundled call's load, then reworded, then with more thinking. Pin the call to the stronger model or drop the leg only after benching every leg on the split call; write the reason beside the pin. A pin with no fallback fails calls while that model is overloaded, as gemini-*-flash models often are (gemini-3.5-flash-lite is not).
7. Failure policy: every added check states what a failed or unparseable reply does, including a bad value inside a parsed reply. A failed check keeps the line and reports it; a failed guard on a branch that unlocks content (praise, coaching) takes the closed branch. A slip code finds gets one uncached retry; keep and report the second, except on a content-unlocking branch, which takes the closed branch (an unverified praise line becomes simple praise, `FEEDBACK_GENERATION.md` F11). A level-producing call that still fails after its one retry routes to the pipeline's non-score outcome (human review), never a guessed level. Sibling checks share one policy. A Decisions sidecar that fails as a whole falls back to lite and says so in the review; one failed per-item check keeps the item and reports it.
8. Routing: route a job by an explicit setting, not a name substring. A job that cannot grade a path refuses; it never falls back to a generic prompt.
9. Length: name the task ("a shortened version", "the gist", "in a few words"), not a word count or "drop words": on Flash-Lite counts give fragments and caps drift in meaning. "Summary" runs longer than "shortened version".
10. Tests before the commit: every new branch, including fallback, refusal and failure paths, with a fake decide function. (`GEMINI_CALL_PATTERNS.md`)

## 3. Bench

1. Bench in stages, cheapest first, to find mistakes; run a stage only after reading the prior stage's outputs.
   1.1. Probe: send the narrow sub-job alone (a few-line prompt, not the full production prompt) with 2-3 case texts that reach it, as standalone uncached calls with the ask-gemini skill's `probe.py` (`generate`, `decide` or `embed` mode). Set `-m` and `--thinking` to the production model and level; if they differ, state the mismatch beside the result. Gemini overloaded: add `--fallback-class` (generate only); it reruns a failing case on a same-class model, so a case the summary marks as moved compares its variants on that model, not production's.
      1.1.0. Cheapest first: 1 run on 2 cases, report in a few lines, iterate. Probe before asking the user anything a probe can settle.
      1.1.1. Write 2-4 wording variants, run each 2-3 times with `-n`, compare the outputs side by side, and pick one.
      1.1.2. Instruction carries a ban or guard ("never name X") -> make one variant without it, because a ban meant to stop invention can cause invention.
      1.1.3. A probe picks wording, never a cutoff or a flip rate (a wording right on 3 of 3 probe runs was right on only 3 of 4 full runs), and cannot show how the rule interacts with the rest of the prompt: the winner still gets 1.2.
   1.2. Branch bench: put the chosen wording into the full prompt; 1 run on 2-3 known-problem cases that reach the changed text. Read every output for breakage first.
   1.3. Widen: 1 run on the rest of the known misses that reach the changed text, plus one already-right case. Widening a sub-job's wording = `probe.py` on those cases' inputs; the full prompt only when the question is the wording's interaction with the rest of the prompt or with code.
   1.3.1. Probe for wording, then one full-prompt run on one case for code and placeholder interactions (a bare reply filled into a template), after the probe, never instead of it.
   1.4. Flip check: 3 uncached runs, only on cases suspected of flipping: an output that differs from an earlier run of the same case, or a known flip.
   1.5. Final confirmation: the whole set x 3 runs, only after the teacher asks for it; never the first bench.
   1.6. Start runs one at a time, never in parallel: launched calls cannot be killed, so the user can no longer cut the bench down.
   1.7. Scope: stages 1.2-1.4 use only cases that read the changed text. An edit to a shared system instruction or an unbranched rule reaches every case, so pick from all cases. Add one case off the changed branch to catch leaks.
   1.8. Before any bench, state its stage (1.1-1.5) and call count.
   1.9. Inputs and answering model:
      1.9.1. Probe and bench inputs = the production fill function's output, never retyped.
      1.9.2. Every bench table has an answering-model column per row; compare levels only in tables that have it. Score each model's rows apart; a run testing the pinned model reruns its fallback rows on it (`ran on <model>`).
      1.9.3. A fallback leg can answer most production calls (the chain stayed on it after one 503: 25-32 of 35 cases per run): bench each leg and report per leg.
      1.9.4. Before rerunning a seasonal grader, check that the pinned model still exists (6.3).
2. Accept a prompt change only on uncached reruns: the failing cases fixed in 3 of 3 runs and one already-right control unchanged. Record a config hash (prompt, question files, chain) and the answering model per run; edits between runs are not noise. Decisions replies are cached by input and questions: bypass the cache before claiming rerun stability. Level comparisons report time per call.
3. Ask before more than 5 Flash calls (one ask covers a stated iteration set). Report models per 1.9.2.
4. Bench data and logs in a persistent folder (this user: `~/.tabot/benches/`), never /tmp, a scratchpad or the code repo. Check the log is non-empty.
5. Labels: an owner-confirmed label set is ground truth; until one exists, gate line 7 settles labels. Re-check your own label (gate line 10) before calling a model miss. Before reading a made-up control's score, state what it should get and why, from its text. With no owner key, a bench shows differences, not regressions. Adjudicator-model verdicts are input; the owner's ruling overrides; keep them in separate keys.
6. Bench input text equals production text, or cache keys and grades differ. A bench on real work writes the production cache on purpose; variance runs go to a throwaway cache.
7. A second look or rescue: count its right and wrong rescues per part across full runs against owner labels. Rescues made and none right -> reword its "not enough" side or let that part trust Decisions (one fired on one case across 9 runs, and both its rescues were wrong).
8. Folder layout, probes and accounting: `GEMINI_CALL_PATTERNS.md`.

## 4. Before writing code

1. New call, or a call whose route, tier or thinking changes: post one design block, then proceed unless vetoed.

```
<job>: <code | Decisions | embeddings | lite | flash>, thinking <level, generating calls only>, <reason>
Failure: <what a failed or unparseable reply does; log of the answering model>
Cutoffs: <value, graded set, gold version, provisional or not; omit when none>
Unbenched: <choices with no bench yet, and the minimal bench for each>
```

## 5. After writing the prompt

1. New or rewritten prompt: send it to `prompt-optimizer:prompt-optimizer` with the prompt inline first, then call-site facts (model and fallbacks, thinking level, schema, parser, prior size for a revision, calls sharing its system instruction), real outputs from the failing cases and which labels the owner confirmed, then the request last. Send the text, never a summary of edits. Before sending, fill every slot you were meant to fill; keep runtime template slots that code fills, and name what fills each.
2. Without asking the user, loop with the optimizer:
   2.1. Apply its fixes (or state why one is declined). Check each flagged problem against the real output first; decline with the reason any finding that does not show there.
      2.1.1. A code guard or rule is added only for a failure seen in a real output. A reviewer's hypothetical or a synthetic case is noted under `Unbenched:`, never built.
   2.2. Wording no model has run: probe it (section 3, 1.1), send the winning wording for one review round, apply the fixes, then run the branch bench (1.2) before any further round.
   2.3. Send each later revision, with its bench result, to the same agent per its `Next:` line, and repeat until it reports no failing items.
   2.4. Two FAIL rounds on the same item: stop and ask the user with the one sentence in dispute.
   2.5. Optimizer unavailable or empty report: stop and ask the user; never continue without it.
3. Prompt examples stay general and domain-neutral; never send a case's own line as the target. A wording change is tested on the other judgments that read the same field and on other inputs.
4. Run the tests (section 2, item 10) and the section 3 bench before the commit.
5. Only edits that touch no Gemini prompt, model, thinking, schema, fallback chain or code that sets a level skip this skill. A level rule in code skips the optimizer, never gate lines 10-13. A one-line wording fix the user dictates skips the optimizer.
