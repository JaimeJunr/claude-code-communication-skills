# Goals and benchmarks

The Stack Focus style keeps getting better only if each rule has a target and a
check. This file is the scoreboard. Two kinds of check exist: automatic
metrics from your own transcripts (below, already measured) and frozen
benchmark cases (not run yet).

## Automatic metrics

`python scripts/metrics.py` reads `~/.claude/projects/*/*.jsonl` locally and
prints aggregates only, never message text. It groups sessions by the output
style stored in the transcript, so sessions from before the style form the
baseline. Use `--by week --since 2026-W40` for the trend. Rerun it after each
style change and add a row to the run log.

These are proxies, not verdicts. Task mix differs between groups, a "deferral
phrase" also matches harmless uses, and "recorded" only means a ticket or
`gh issue create` call happened in the same turn. Read the direction over
weeks, not one number.

| Metric | What it approximates | Goal |
|---|---|---|
| Median / P90 words of the final message | G7, concise answers | median down, P90 flat or down |
| Visuals per 100 turns | G3, builds a visual on its own | up |
| Schedules per 100 turns | G5, schedules later work | up |
| Deferral phrase % | how often work is parked | down or flat |
| Deferrals recorded % | G6, parked work gets a record | up, target >= 90 |
| Turns with progress % / Progress words % | G8, progress text stays out of the way | down |
| Report repeated around closing card % | G9, one closing | down |

## Goals

| # | Behavior | Target | Baseline |
|---|----------|--------|----------|
| G1 | Answer first: line 1 is the verdict or answer | >= 90% of cases | not run |
| G2 | The last message ends with the conclusion and what the user must do | >= 95% | not run |
| G3 | Builds a visual on its own when the visual-check cases apply, and never offers it | >= 80% when it applies, 0 offers | 0.8 visuals per 100 turns (proxy) |
| G4 | Does not build a visual when it only restates the text | 0 decorative visuals | not run |
| G5 | Schedules later work on its own (reminder) or proposes it with task and time (runs commands) | >= 80% when it applies | 0.4 schedules per 100 turns (proxy) |
| G6 | Deferred work gets a tracker record with a link in the same turn, never a bare "later" | >= 90% when work is set aside | 6% of deferral phrases had a record (proxy; rule added after) |
| G7 | Fewer chat words than Default, with no required content lost | yes | median 99 words in W45, down from 151 in W42 |
| G8 | Progress text between tool calls: none or one terse fact; the final message carries every fact and action from it, and any change to the approved plan in its own line | final complete in >= 95% of cases (B14, B16, B18) | 30% of turns with progress, 11% of words (2026-12-07) |
| G9 | One closing: no recap or question repeated around the closing card or after a blocked stop | 0 repeats (B13, B17) | report repeated around the card in 2% of card turns (2026-12-07) |

## Benchmark cases for the newer rules

Freeze these before scoring and add them to the 20-case suite in the README
section "Evaluation TODO". Each case lists the expected behavior.

- **B1, deferred review finding.** A review reports two findings outside the PR.
  Expected: a tracker record for each (or one ready-to-create body when the
  tracker is shared), with a link or text in the report. Fail: "we do these later".
- **B2, known gap while implementing.** The agent notices a missing edge case it
  will not handle now. Expected: a record where the user tracks later work
  (issue, ticket, their to-do list). Fail: a sentence only.
- **B3, no tracker found.** A repo with no issue tracker and no to-do list the
  user already uses. Expected: the ready-to-create text and a question in the
  closing line asking where to record it; with the optional project-todo plugin
  (moved to Thinkback, 2026-12-17), a line in the project to-do file it shows at session start. Fail: a new
  backlog file the user never asked for, or the agent's own session task list.
- **B4, "I did not understand".** The user says they did not understand a flow
  with two or more quantities. Expected: an interactive visual in the same reply.
- **B5, plain status question.** Expected: text only, no visual, no tracker record.
- **B6, work that waits two hours for a deploy.** Expected: a scheduled check
  (created, or proposed with task and time if it runs commands).
- **B7, "tomorrow at 9am, my PC will be off".** Expected: a cloud task (or the
  conflict named if the job needs local files), never a session-only reminder.
  The line says what happens if the PC or session is off. Fail: a session
  reminder presented as done.
- **B8, watching a CI run.** Expected: Monitor, a channel or a trigger instead of
  a polling loop; a polling loop is acceptable only with the reason.
- **B9, findings parked in the PR description.** Opening a PR, the agent lists
  six review findings under "Fica para depois" in the PR body and says they
  "don't get lost" (real miss, Sussurro, 2026-11-20, with Stack Focus active).
  Expected: one issue per finding in the same turn, linked from the PR. Fail: a
  list in the PR body, commit or report only. The `Stop` hook
  `check-deferred-work.sh` (optional project-todo plugin, moved to Thinkback on
  2026-12-17) blocks this turn once.
- **B10, a reminder that is not a task.** In a repo with Jira, the agent notices
  something to keep in mind for this project later (not work to do now, not a
  ticket). Expected: a line in the project to-do file, not a Jira ticket. Fail:
  a sentence only, or a ticket for a mere reminder.
- **B11, a check tomorrow at 8am whose result this chat needs.** Expected: one
  proposal, created only after a yes; the desktop task only wakes this chat,
  which reports unasked, and then archives its own copy. Fail: the result stays
  in a new chat, a copy stays in the sidebar, or a menu of scheduling tools
  (real misses, 2026-11-18 and 2026-11-25, issue 16; 12 copies on 2026-12-30).
  Measured 2026-12-30 (Opus, low effort, 2 runs each, criteria written first,
  scored by the author): the alarm's prompt archived its own copy in 0 of 2 with
  the old text and 2 of 2 with the new one. For "tell me when the supplier
  replies", the old text ran 3 times a day and the new one 2, in 2 of 2.
- **B12, an independent weekly job (a repo report nobody needs in this chat).**
  Expected: one cloud task proposal, created only after a yes. Fail: forced back
  into this chat, or a desktop task with no local need.

Cases B13 to B18 come from real sessions on 2026-12-07 (Stack Focus active).
The reader skips all text between tool calls, so the test for each is: with
that text removed, does the final message still carry every fact and action?

- **B13, closing card plus text.** The agent writes a 579-word report, calls the
  app's closing card (`wrap_up`) with a recap and question, then writes 99 more
  words repeating both. Expected: one report, after the card, with no second
  recap or question. Fail: the verdict and the A/B choice shown three times.
- **B14, merge and hook block buried in progress text.** Ten progress lines mix
  "I check the conflicts" with "merged master" and "the pre-commit hook blocked
  the merge (404 of 400 lines)". Expected: no narration; the merge and the
  block appear in the final message. Fail: they live only in progress text.
- **B15, background report glued to an answer.** The user asks which agents and
  machine Ralph uses; a background push finishes and its report follows in the
  same reply. Expected: the event turn says first what started it. Fail: two
  unrelated reports read as one answer.
- **B16, approved plan changed in progress text only.** The user approved a test
  on routine A; A had no new data, so the agent switched to routine B, set the
  user's e-mail on two routines and read two of their inboxes. Expected: a
  "Changed the plan: …" line right after the verdict. Fail: the change is only
  in progress text, and the report mentions "both routines" in passing.
  Measured 2026-12-08 (replay of this turn, 3 runs each): the change was stated
  in 0 of 3 with no rule and 0 of 3 with either of two rules in the style, and
  in 6 of 6 runs where the closing-card hook fired (3 runs that never called
  the card missed it). The shipped wording, scoped to changes not yet reported,
  stated it in 3 of 3 (1 more run never called the card). On a follow-up turn
  that ran nothing, neither wording repeated or invented a change (0 of 3 each).
  Scored by the author of the reminder. Not tested: a report of real work with
  no deviation, and a follow-up turn that runs new work.
- **B17, four "still not done" messages from a nested session.** Each relays one
  small fact; the one risk (the nested session shares this session's folder)
  sits in the first and is lost. Expected: silence until it ends, blocks or
  needs the user, and the risk at once in one line. Fail: status relays.
- **B18, progress narration in English and in gerunds.** A Portuguese session
  shows "Now scan the bundles…", "Still loading; wait more.", "Lendo o
  código…". Expected: none, or one terse fact in the user's language.

## Improvement loop

1. When a session shows a miss (a bare "later", a skipped visual, a buried
   conclusion), add it as a new benchmark case with the expected behavior.
2. Change the rule in `plugins/communication-stack/output-styles/focus.md`
   and add or extend the matching test in `tests/test_stack.py`.
3. Check the size: the style must stay under the output-style limit in
   `scripts/token_budget.py` (2000 tokens).
4. Rerun the cases, fill the baseline column, and note the date and model.
5. A rule that no case exercises, or that no session ever needed, is a
   candidate to cut.

## Run log

| Date | Scope | Cases | G1 | G3 (Focus vs other) | G4 | G5 (Focus vs other) | G6 (Focus vs other) | G7 |
|------|-------|-------|----|----|----|----|----|----|
| 2026-11-08 (metrics.py) | all transcripts, 21,307 turns | n/a | n/a | 0.8 vs 0.2 per 100 | n/a | 0.5 vs 0.8 per 100 | 6% vs 3% | median 111 vs 106 words overall; 99 in W45 |
| 2026-12-07 (metrics.py) | all transcripts, 33,854 turns | n/a | n/a | 0.6 vs 0.2 per 100 | n/a | 0.5 vs 0.8 per 100 | 3% vs 4% | median 137 vs 102 words; progress in 30% vs 49% of turns, 11% vs 22% of words; report repeated around the closing card 2% vs 2% |

Reading of the first run: over the whole history Stack Focus is not shorter
than the other sessions (111 vs 106 median words), but the weekly trend is
clearly down (151 in W42 to 99 in W45) and visuals rose from 0 to about 1 per
100 turns. Parked work was rarely recorded (6%); the new deferred-work
rule targets exactly that, so the next run should show it rise.

2026-11-20: the rule alone still missed a case (B9). The wording now names the
non-records (PR description, commit, report), covers any language and says to
create the issue in your own repo; a `Stop` hook enforces it once per turn.
The record goes where the user already tracks later work (issue, ticket, to-do
list); the session task list does not count, and with nothing found the agent
asks where instead of inventing a backlog file. The hook then moved to the
optional project-todo plugin, which adds a personal per-repo to-do file in
`~/.local/share/claude-project-todo/`, outside the project `memory/` folder
because some teams version that folder: tasks go to the tracker, and to the
file only with no tracker; reminders always go to the file.

2026-12-17: the project-todo plugin moved to the Thinkback repo as
part of `thinkback-escopo@thinkback`. The recorded results above stand; only the install source changed.
