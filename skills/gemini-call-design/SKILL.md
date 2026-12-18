---
name: gemini-call-design
description: Use for any work on a prompt that a Gemini call sends: writing, rewording, reviewing or debugging a prompt, grader question, rubric criterion, Decisions question (gemini-decision-2), feedback or lesson-generation prompt, cutoff, bench or schema, even when the user just says "the prompt", "the grader" or "fix the wording". Also for code that turns model replies into levels (level rules, caps), for reading a replay or regrade, and before telling the user a grade or grader output is right, wrong, fixed or should change ("are you sure?", "compare these two"). Also when adding or changing a Gemini API call (google-genai, Interactions, gemini-* ids), its model, thinking level or fallback chain, and before sending a Gemini prompt to prompt-optimizer. Load it before the first edit, run or verdict, however small, and reload it after compaction. Decides code vs Decisions vs embeddings vs a generating call, tier, thinking, splitting, schema, bench, label checks. Not for edits that touch no LLM prompt, call or grade.
---

# Gemini call design

Decide the architecture before the prompt. Cited guides: `<skill base dir>/../../<GUIDE>.md`; read one when setting the parameter or route its line cites. "Best practices" = `GEMINI_3X_API_BEST_PRACTICES.md`.

Needs ask-gemini (dlxmax/ask-gemini) >= 0.4.7 for `probe.py` (`generate`/`decide`/`embed`, `-m`, `--thinking`, `--fallback-class`). Missing or older: tell the user to install or update; meanwhile skip probes, say so, never bench instead.

## 0. Gate: before proposing or starting a run or cutoff change, a verdict or grade-change advice (10), committing or reporting moved levels (11), coding a level rule (12), or saying "checked" (13)

Lines 6-13 cover every text the user sees, notes sent mid-turn included. Answer when proposing, not only when starting. "Yes, check those" approves the check, not the route: re-answer line 2 before running.
1. `Stage: <1.1-1.5>, <n> calls.`
2. `Probe settles it: yes/no - <reason>.` yes -> `probe.py` only. no names: rule interaction with the rest of the prompt, placeholder fill, or a code path. Line 1 does not answer line 2.
3. More than 3 cases -> one line on why a lower stage won't do. No line, no run. Write lines 1-3 into the proposal itself, before the question to the user; the `run_size.py` Stop hook sends back a run proposal without them.
   3.1. A reviewer's or optimizer's scope ("probe every speech", "all paths") names what to test, never the size: take 2-3 cases from it that reach the changed text, say so, and leave the rest to 1.3 after the branch bench (2026-12-10: "probe every Wed speech" became a 60- then 108-call proposal for one question's wording).
4. Cutoff change -> 2.3.4 first.
5. After a PASS: name the next stage, or the user says stop. No restart or ship while a known miss hasn't seen the change.
   5.1. A commit check's replay of the whole set (20+ stored cases) is `Stage: 1.5`, runs once, last: after 1.3 and after every known miss on the changed text is fixed or the owner approved shipping it (quoted). The proposal carries `Open known misses: <n>`; the `run_size.py` hook sends back one labeled 1.1-1.4 or with an open miss (2026-12-10: a 20-speech replay labeled 1.3 was proposed with Abigel's credit miss still open, so a second replay would follow the fix).
6. Before proposing a fix or fix run: `Miss by the use bar: yes/no - <reason>.` Name the field's use and bar (student feedback line: false, patently wrong or unreadable; else passes). Judge only the output code keeps. "Awkward" or "loses detail" is no miss unless the owner labeled it: one line max, no probe, no fix.
7. Never ask the owner for a level, mid-band included: settle it by 10.6. Before asking for any other label or a cutoff: line 6, then the 2.3.5 controls probe; ask only if both leave it open. Owner labels, once they exist, set thresholds (2.3.1) and ground truth (3.5); their absence never blocks a run or cutoff, nor keeps a cutoff provisional.
8. Within section 3 item 3 (any Lite or Decisions run, up to 5 Flash calls): start, no ask. A staged, unposted write after a cache snapshot is reversible: no ask. A plan step saying "needs the owner's yes" does not override this line; only a project's run-approval rule does (2026-12-10: an 80-call Decisions commit replay that staged nothing was asked about; "you should have done that ... without me asking").
9. PASS = the optimizer's `PASS` label; "provisional" or pending fixes is not. No bench or commit before it. Decline a fix only on a fault a real output shows (section 5, 2.1.1), never a moved score. The probability is the output under judgment (10.1); one staying on the same side of its cutoff changes nothing.
10. Before calling an output or level right, wrong, a miss, improved or same as another case, before rewording for one case, and before recommending a grade change (line 6, review, hand edit, findings file, report, handoff): `Label check: <criterion text> | <student's words> | <2-3 peers on the criterion>.`
   10.1. Quote the owner's rubric or course material, never the pipeline's rule; name the rule the output applied. Finding string and probability are the output under judgment, never evidence.
   10.2. "Same as X": both cases side by side on every part of the criterion, not just the shared fault.
   10.3. No line 10 and no filled line 11 row = unconfirmed: write "my label (unconfirmed)" or "not checked", never "is false" or "is right". It never supports a grade change or fix. A line 11 row covers only the new level: grade-change advice or "same as" still needs line 10.
   10.4. Line 6 and "don't nitpick" limit which faults you raise, never the check on your own claims.
   10.5. A label from task arguments or an earlier findings file gets line 10 before line 1.
   10.6. Settle levels yourself: the rubric's words; where unclear, the book or course material behind it. An owner ruling on a near-identical case outranks both; the owner can be wrong too, so a later line 10 that disagrees goes to the owner as a question, quoted. One level and its deciding words; never "borderline", two options or "your call".
   10.7. Two wordings or models agree against the label (gold and owner labels too), whatever they quote, controls behaving: re-run line 10 before a third wording; say "my label may be wrong". The re-run argues the models' level first: quote the student's words that best place the case there, found in the whole text, then say which side the text supports. Where a point first appears decides whether a later line turns or only repeats it. If their level stands, change your label and say so; if yours survives, report a known miss with both quotes, never ask the owner to approve it (2026-12-10: a shift labeled from a turn-shaped line ("imagine you are alone ... In fact, you are not alone") that only repeated a view the student had already given earlier; three wordings said "informs" and were right).
   10.8. Read the student's whole text, never the passage built for the model (a fact sent sourceless was sourced two lines later). Name cases by student, never by a name in their text.
   10.9. An owner label older than a later owner ruling on that part is stale until line 10 checks it. Gold files date each owner label.
   10.10. A change that moves outputs you did not expect, or an output that differs from a label, anyone's (owners err too), may be a positive move: reread that student's whole text and the feedback it would give, never assume it is negative. Until you have read its quote and reason against the text (line 10) and said which side the words support, it is "disagrees with <setter>'s label", never "breaks", "regresses", "loses", "fixes" or "wrong". Before calling a variant's difference a regression, run the current wording on the same case: a case it also fails is no regression (a control "broken" by two variants was failed by the current wording too, and was never reached in production).
   10.11. An owner ruling = the owner's own words, quoted with date and where they show (a message in a session transcript, an edit they made). Not one: their question ("didn't X say ...?", "you sure about X?"), a request to check a case, or a memory note, findings file, gold file or code comment saying the owner ruled (those are your paraphrase). No quote found: label it `me` and drop "Max ruled", "your control", "owner" (three "rulings" built on two questions and a "check X" were cited as owner labels for a day).
11. A replay, regrade or bench moved any level (prompt, cutoff, code rule, mapping): before commit or report, run `scripts/moves.py init` (skill base dir; `--help` for formats), fill each row from the student's text, run `scripts/moves.py check`. Each move is a new claim: knowing which rule fired doesn't make the level right.
   11.1. `set_by` = who chose the reference level: owner, me or pipeline. Only owner levels count as agreement. Your level can't confirm the rule built from it, and never sits under "yours". Posted or staged levels and part verdicts the pipeline wrote are `pipeline`, even after the owner posted them or edited other lines of that comment; `owner` only for a level or verdict the owner wrote, changed or ruled on (10.11), dated, with where it shows. A gold file built from posted output is a baseline (11.4) until each row has a line 10 check (a posted ask set to "none" by hand, my build error, was trusted for a bench; the student had skipped the part).
   11.2. Reread the student's text for each AWAY row before the report; name each there.
   11.3. After a new replay, `moves.py init --merge` keeps filled rows that still match. Paste the script's count lines into the report. Unread rows block the commit; a report sent with them lists them as not checked. `wrong` row -> fix the rule or report a known miss.
   11.4. Bench against an earlier code output: "levels identical to baseline <name>; none claimed right", never "kept its level". A hook reply is a report: check its dates, names and counts against the files.
   11.5. Every bench, probe or rerun report is a report: its moves.py rows are filled and `check` printed "0 not read" before it goes out, and each student whose level you call right or wrong there, moved or not, has their whole text opened after the user's last message (a read before it, a findings file or a summary is memory). The `grade_claims` Stop hook checks both (2026-12-10: a bench report called Lili's two moves and Erik's unmoved level wrong from earlier reads, with no moves rows).
12. Level rule from one case: before coding, name a contrast case meeting its condition that should keep its level (made up if none). It moves too -> condition too wide.
13. "Checked", "verified" or equivalent only with a line 10 or filled line 11 row saved in a file. A compaction summary isn't evidence: reopen the file. No file: write the row from the student's text first.

## 1. Route each job, first match wins

1. Countable, arithmetic, substring, date, set, regex, dedup, empty or junk input, band or total from check answers: **code**. A meaning question turning on how many of something exist is a count: lite extracts spans, code counts (a model called a one-stop Wonder Walk a "tour"). (`GRADING_PIPELINE.md` G1.3, G1.4, G2)
   1.1. Empty input: skip the call.
   1.2. Code verifies quotes: normalize case and punctuation, require a substring of the part's own source span, not the whole document. Unmatched quote dropped; a pass resting on it falls.
   1.3. Copy field states: none, verified, unverified; unverified never reads as none.
   1.4. Positions (earliest, first, word share), counts, shortest or longest, levels: code on verified spans (models weigh meaning over length).
2. A level or choice with no text, rerun stability matters (regrades, appeals), or a generating call over-flags: **Decisions** (`gemini-decision-2`). Offload such judgments here first. First ask whether the generating call should run at all: a Decisions gate on its input often removes the error. Comparing two texts: check route 3 first. (`GEMINI_DECISIONS.md`)
   2.1. Not for: countable parts, originality or AI authorship, feedback text, quotes, "said before the stop point vs only after". Exempt items that assert nothing (opinion questions) in code first.
   2.2. Question design:
      2.2.1. Send only the item; with parts (topic, visuals, stops), only the part named (a whole plan let visuals decide topic fit).
      2.2.2. Meaning checks get the source too, else they reject good restatements: whole for claim support; for a positional part (opening, ending), a code-cut slice benched on the cases it must answer.
      2.2.3. One choice among contrasting failure kinds, never bare yes/no; competing candidates in one choice question. Outliers (even split, no clear answer) get a leave-a-note branch.
      2.2.4. Ask what the item is, not what a later step needs. Define every referent; plain concept names, not course labels. The everyday concept ("is this the gist?"), not strict sameness: strictness words punish any lost detail. A gist check can miss a dropped qualifier that is the point (unbenched).
      2.2.5. Options mutually exclusive, each with a test case landing in it:
         2.2.5.1. Check every positive case against every option; rewrite when one fits two.
         2.2.5.2. Test a "none" option on the best cases too.
         2.2.5.3. Keep "not a match" exclusions narrow.
         2.2.5.4. Probe a widening clause ("also counts") on sibling options' already-right cases too (one lifted its target 0.17 -> 0.33, drained a sibling 0.57 -> 0.47).
      2.2.6. Probe the question alone (section 3, 1.1) on one hand-written item per type, near-misses included, before a pipeline bench.
   2.3. Cutoffs:
      2.3.1. No teacher's graded set: thresholds by 2.3.5; with one, sweep per 2.3.3. Read P(none) as its own signal. Provisional until two positives from two inputs, each with a line 10 check; missing owner labels are never the reason, the to-do is the check on the second positive. Ship marked provisional, under `Unbenched:`. Default 0.5 is an uncalibrated placeholder.
      2.3.2. Record the gold version and Decisions model beside the cutoff (one set on `gemini-decision-1` is provisional on `gemini-decision-2` until re-swept), log probabilities, keep the cutoff in a sidecar or env-overridable constant, say when only the yes branch was tested.
      2.3.3. Freeze gold before the sweep. Pick on one set, report on cases not used to pick, leave a margin above the lowest gold positive.
      2.3.4. P 0.3-0.7 on should-be-clear cases (re-check your label first, 3.5) is a design fault: redesign options, question or context, never the cutoff. A clear case crossing the cutoff between reruns ships only as a known miss, redesign as next step; line 6 doesn't clear it. User asks to lower it or accepts rejects -> offer a rewording probe beside the cutoff change: "this band means the question is off; one probe call can test a rewording."
      2.3.5. Cutoff or question check = `probe.py decide` on the 2-3 items plus 1-2 made-up bad controls, inputs as text files. Never rerun the writer for Decisions inputs; calibration doesn't need every case.
   2.4. Copying a quote and judging it are two jobs: lite copies, Decisions judges, code verifies quotes and sets levels, positions and counts. Convert probabilities in code to the fields existing level code reads, so it doesn't change. Take the decide function as an argument; None keeps lite answers (`GEMINI_CALL_PATTERNS.md`).
   2.5. Moving a level judgment from lite to Decisions isn't drop-in: bench at least one top and one bottom anchor, report branch-flag changes between routes. Fails its bench on Decisions -> stays on lite.
   2.6. Lite's false negatives cost more than its false positives: lite "yes" stands; lite "no" is overturned only at a stated Decisions cutoff.
   2.7. A generator getting input it shouldn't: route upstream with a Decisions question before building downstream repairs or re-calls.
   2.8. Shortest restatement keeping the meaning: lite writes 3-4 versions of different lengths; Decisions asks keep or lose per version, source included; code takes the shortest kept.
   2.9. Decisions requests carry model, input and questions only; section 2 thinking rules are for generating calls.
   2.10. A generating check that flips (verdict differs across uncached runs of one input) on every chain model after two wordings, while a Decisions question on that part matches the line-10-checked label: code takes Decisions for that part, the generator drops the check. No third wording.
   2.11. Trusting a Decisions miss needs one shortfall option top by itself, never shortfalls summed against answered (answered 0.42 was top, summed misses higher, a false miss was trusted).
3. Similarity across sources (copying, reuse, draft-to-final change, nearest examples or slides, cross-lesson duplicates, theme grouping): **embeddings**. (`GEMINI_EMBEDDINGS.md`)
   3.1. Not for: quality level, AI detection, grounding, top-k evidence pruning, "same question?" within one topic. Similarity finds the topic, not whether a passage states the fact: claim support is Decisions on the whole source.
   3.2. Bench each model and task type apart; one that collapses (cosines near 0 for every pair) is a setup fault, not a cutoff. A planned flag ships wired with its bench, or sits under `Unbenched:` as not wired.
4. One narrow question, or lines from already-checked findings: **Flash-Lite**, one job per call. Not when a miss means invented facts, dropped items or lookalike matching: Flash. (best practices 9.2)
5. Weighing the whole text, or prose weighing several findings: **Flash**; name why.
   5.1. Hard tier, UNBENCHED: lite and Decisions both fail an extremely hard judgment -> one medium hard-tier call bundling 2-3 related judgments, within per-key limits. (best practices 9.9, 10.5)
6. Feedback text: a generating call given the fixed level and findings, never internal labels. (`FEEDBACK_GENERATION.md` F11, F12)
7. A call given answers it didn't compute (code, earlier calls) that it would branch on: code picks the branch; the dedicated call gets only the problem.
   7.1. Review that branch code with the prompts: every finding reaches its call, whatever check failed first (a missing part hid every later gap).

## 2. Each generating call

1. Thinking: explicit per call, job named beside it. Copy or word-for-word split: minimal; model rejects minimal (HTTP 400): low, and state there is no equal floor. Model decides where an item ends: low. All else, lines from checked findings included: medium; low only where a bench shows medium under-returns or truncates at the output cap. (best practices 8)
2. Misses persist at medium on a sound prompt:
   2.1. Flips, quote echo, broken bans -> never raise thinking; fix wording, narrow the call, or move the check to code.
   2.2. Other misses -> one high try: 3 uncached runs of the failing case plus a control, kept only if it beats medium on all three (tie: lower level). Skip on a 3.1 Flash-Lite leg (fixed 0 of 3 misses in ~18 calls).
   2.3. Still failing or high skipped -> split into two medium calls.
   2.4. A ban ("never name X") can cause what it forbids: probe with and without it (section 3, 1.1).
3. Split (`GRADING_PIPELINE.md` G1.1, G1.2):
   3.1. Each first-pass judgment check: own call. A second look or rescue that can turn a miss into a pass is a judgment: one question's parts may share a call, never different questions' parts (benched on 2 cases, gemini-3.1-flash-lite, medium).
   3.2. Presence extraction may share one call (~10, unbenched).
   3.3. A call that also writes prose: at most 3-4 asks until benched.
   3.4. Also split when a call joins 3+ conditions in one verdict, bundles feedback with checks, or one check flips.
   3.5. Past ~6 calls per item, question each.
   3.6. Already split once: fix wording or route to code or Decisions (route 2.10) before splitting again.
   3.7. A split that fixed a failure: report the benched grouping and its added calls; list untried middle groupings (fewer parts per call) under `Unbenched:`.
4. Flaky output: narrower checks, code or Decisions; never voting, majority runs or temperature. Delete `temperature`, `top_p`, `top_k`. (`GRADING_PIPELINE.md` G8; best practices 9.4)
5. Schema: reasoning and quotes before the verdict; no model-computed counts or totals; an abstain path for thin input; an output cap on long output. (`GRADING_PIPELINE.md` schema essentials, G2, G9)
   5.1. Student or source text in a labeled block, data-only instruction outside it; the prompt says to rely only on that text.
   5.2. Define the task from the rubric or source (what the genre or path should look like), never from the failing case. Fixed student-facing strings (stock lines, failure templates) too, checked against the source like generated prose.
   5.3. Feedback prose: write freely, check with Decisions and code; don't demand verbatim quotes in the prose.
   5.4. A clause widening "the student's own words" ("their own guess counts, however tentative") needs a code guard: drop a quote wholly inside quote marks or brackets (one passed a quoted speech line); keep a sentence that only embeds a short quoted phrase.
6. Fallback chain:
   6.1. No Lite model after a Flash model; no retired models. (best practices 9.7)
   6.2. Thinking level valid on every leg; log the answering model for every call class, Decisions included.
   6.3. Model ids and levels from the Gemini docs MCP, not memory.
   6.4. A failure only the weaker leg shows: rerun on that leg with the call split first (the stronger model can hide a bundled call's load), then reworded, then more thinking. Pin to the stronger model or drop the leg only after benching every leg on the split call; write the reason beside the pin. A pin without fallback fails while that model is overloaded, as gemini-*-flash models often are (not gemini-3.5-flash-lite).
7. Failure policy: every added check states what a failed or unparseable reply does, a bad value inside a parsed reply included. Failed check: keep the line, report it. Failed guard on a content-unlocking branch (praise, coaching): closed branch. A slip code finds: one uncached retry; keep and report the second, except a content-unlocking branch takes the closed branch (unverified praise -> simple praise, `FEEDBACK_GENERATION.md` F11). A level-producing call failing after its retry -> the pipeline's non-score outcome (human review), never a guessed level. Sibling checks share one policy. A whole Decisions sidecar fails: fall back to lite, say so in the review; one failed per-item check keeps the item and reports it.
8. Routing: by explicit setting, not name substring. A job that can't grade a path refuses; never a generic-prompt fallback.
9. Length: name the task ("a shortened version", "the gist", "in a few words"), not a word count or "drop words" (Flash-Lite: fragments, meaning drift). "Summary" runs longer than "shortened version".
10. Tests before the commit: every new branch, fallback, refusal and failure paths included, with a fake decide function. (`GEMINI_CALL_PATTERNS.md`)

## 3. Bench

1. Stages, cheapest first; run a stage only after reading the prior one's outputs.
   1.1. Probe: the narrow sub-job alone (few-line prompt, not the production prompt) on 2-3 case texts reaching it, standalone uncached via ask-gemini `probe.py` (`generate`, `decide` or `embed`). `-m` and `--thinking` = production; else state the mismatch beside the result. Overloaded: `--fallback-class` (generate only) reruns a failing case on a same-class model, so a case marked moved compares variants on that model, not production's.
      1.1.0. 1 run on 2 cases, report in a few lines, iterate. Probe before asking the user anything a probe can settle.
      1.1.1. 2-4 wording variants, each run 2-3 times with `-n`, compared side by side; pick one.
      1.1.2. Wording with a ban or guard -> one variant without it (a ban against invention can cause invention).
      1.1.3. A probe picks wording, never a cutoff or flip rate (3 of 3 on probes was 3 of 4 on full runs), and can't show interaction with the rest of the prompt: the winner still gets 1.2.
   1.2. Branch bench: chosen wording in the full prompt; 1 run on 2-3 known-problem cases reaching the changed text. Read every output for breakage first.
   1.3. Widen: 1 run on the remaining known misses reaching the changed text, plus one already-right case. A sub-job's wording: `probe.py` on those inputs; the full prompt only to test interaction with the rest of the prompt or code.
   1.3.1. Then one full-prompt run on one case for code and placeholder interactions (a bare reply filled into a template): after the probe, never instead.
   1.4. Flip check: 3 uncached runs, only on suspected flippers (differs from an earlier run of the case, or a known flip).
   1.5. Final confirmation: whole set x 3, only when the teacher asks; never the first bench. A commit check's whole-set replay (1 run) is also 1.5, per gate line 5.1.
   1.6. Runs one at a time, never parallel: launched calls can't be killed, so the user can't cut the bench down.
   1.7. Scope: 1.2-1.4 use only cases reading the changed text. A shared system instruction or unbranched rule reaches every case: pick from all. Add one off-branch case to catch leaks.
   1.8. Before any bench, state its stage (1.1-1.5) and call count.
   1.9. Inputs and answering model:
      1.9.1. Inputs = the production fill function's output, never retyped.
      1.9.2. Every bench table has a per-row answering-model column; compare levels only in such tables. Score each model apart; a run testing the pinned model reruns its fallback rows on it (`ran on <model>`).
      1.9.3. A fallback leg can answer most calls (after one 503 the chain stayed there: 25-32 of 35 cases per run): bench and report per leg.
      1.9.4. Before rerunning a seasonal grader, check the pinned model still exists (6.3).
2. Accept a prompt change only on uncached reruns: failing cases fixed 3 of 3, one already-right control unchanged. Record a config hash (prompt, question files, chain) and the answering model per run; edits between runs aren't noise. Decisions replies cache by input and questions: bypass before claiming rerun stability. Level comparisons report time per call.
3. Ask before more than 5 Flash calls (one ask covers a stated iteration set). Report models per 1.9.2.
4. Bench data and logs in a persistent folder (`~/.tabot/benches/`), never /tmp, a scratchpad or the repo. Check the log is non-empty.
5. Labels: owner-confirmed labels are ground truth unless stale (10.9); posted pipeline output is not owner-confirmed (11.1). An agreement count ("35 of 35 agree") names its reference's `set_by`: against pipeline or my unchecked rows it reads "identical to baseline <name>; none claimed right"; until they exist, gate line 7 settles labels. Score scripts print "disagrees with gold", never "wrong". Re-check your own label (gate line 10) before calling a model miss. Before reading a made-up control's score, state what it should get and why. No owner key: a bench shows differences, not regressions. Adjudicator-model verdicts are input; owner rulings override; separate keys.
6. Bench input text = production text, or cache keys and grades differ. A bench on real work writes the production cache on purpose; variance runs use a throwaway cache.
7. Second look or rescue: count right and wrong rescues per part across full runs against owner labels. Rescues, none right -> reword its "not enough" side or let that part trust Decisions (one made 2 rescues in 9 runs, both wrong).
8. Folder layout, probes, accounting: `GEMINI_CALL_PATTERNS.md`.

## 4. Before writing code

1. New call, or route, tier or thinking changes: post one design block, proceed unless vetoed.

```
<job>: <code | Decisions | embeddings | lite | flash>, thinking <level, generating calls only>, <reason>
Failure: <what a failed or unparseable reply does; log of the answering model>
Cutoffs: <value, graded set, gold version, provisional or not; omit when none>
Unbenched: <choices with no bench yet, and the minimal bench for each>
```

## 5. After writing the prompt

1. New or rewritten prompt -> `prompt-optimizer:prompt-optimizer`: prompt inline first; then call-site facts (model and fallbacks, thinking, schema, parser, prior size for a revision, calls sharing its system instruction), real outputs from failing cases, which labels the owner confirmed; request last. Send the text, never an edit summary. Fill every slot you should; keep runtime template slots code fills and name what fills each.
2. Loop with the optimizer without asking:
   2.1. Apply its fixes or state why one is declined. Check each against the real output; decline, with the reason, any that doesn't show there.
      2.1.1. Add a code guard or rule only for a failure seen in a real output. Reviewer hypotheticals and synthetic cases go under `Unbenched:`, never built.
   2.2. Wording no model has run: probe (section 3, 1.1), send the winner for one review round, apply fixes, branch bench (1.2) before further rounds.
   2.3. Send each later revision with its bench result to the same agent per its `Next:` line until no failing items.
   2.4. Two FAIL rounds on one item: stop, ask the user with the disputed sentence.
   2.5. Optimizer unavailable or empty report: stop and ask; never continue without it.
3. Prompt examples general and domain-neutral; never a case's own line as the target. Test a wording change on other judgments reading the same field and on other inputs.
4. Tests (section 2, item 10) and the section 3 bench before the commit.
5. Edits touching no Gemini prompt, model, thinking, schema, fallback chain or level-setting code skip this skill. A level rule in code skips the optimizer, never gate lines 10-13. A one-line wording fix the user dictates skips the optimizer.
