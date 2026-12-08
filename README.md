# Claude Code Communication Skills

**Objective, short, clear replies, with no topic drift.** One marketplace curates
existing communication recipes, reconciles their conflicting rules, and offers
one output style, Stack Focus. It preserves meaning, author voice, exact technical
payload, and engineering rigor.

[Português](README.pt-BR.md)

## What you get

The core of this project is one plugin, `communication-stack`, with two parts:

- **The Stack Focus output style**: every reply opens with the verdict, uses
  plain words, and ends with what you must do now.
- **Two context hooks**: the current time on every prompt, and the repo, branch
  and machine load at session start.
That is all you need. Every other plugin here is **optional**: each one changes
or improves how Claude Code communicates or writes for a specific task (a
brevity pass, plain-language explanations, editing a draft). Install only the
ones you want.

## Why this exists

A brevity recipe can drop grammar; a simplifier can lose caveats; an editor can
overwrite personal voice. Stacking them also adds competing instructions and
input cost. This stack combines reply layers with a fixed precedence, distinguishes chat from
publishable prose and machine text, and keeps out every hook that re-injects a
style. The only hooks are two small context hooks (the current time and the
working environment) and, in optional plugins, one check that parked work gets a
record, one reminder at the closing card, and one display filter.

The research and source evidence live in [DESIGN.md](docs/research/DESIGN.md)
and [ANALYSIS.md](docs/research/ANALYSIS.md). This repository uses the simpler
per-upstream plugin layout of the sibling frontend marketplace.

## Measured on real sessions

`python scripts/metrics.py` reads one user's local transcripts and prints totals
only. Measured on 2026-12-07 over 33,854 turns (Stack Focus vs other styles):

| What | Stack Focus | Other styles |
|---|---|---|
| Turns with progress text between tool calls | 30% | 49% |
| Share of reply words that is progress text | 11% | 22% |
| Turns with a closing card where the report is repeated around it | 2% | 2% |

Progress text is what the reader skips, so Stack Focus halves it. A report written both before and after
the app's closing card is rare (2%) but costly when it happens: the reader gets
the verdict and the question two or three times. Rerun the script to see the
change. These are proxies from one person's sessions: task mix differs between
groups, so read the direction, not the exact number.

## What's included, and why

- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman):
  only the base `caveman` skill, for a requested brevity pass. Readable grammar,
  real uncertainty, and task scope replace its persistent-mode defaults.
  Apache-2.0; `LICENSE`, `NOTICE`, `LICENSE-MIT`, and `LICENSING.md` are retained.
- [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd):
  action-first formatting, bounded steps, useful progress, and complete coverage.
  Only its canonical skill is copied; no always-on hook. MIT.
- [blader/humanizer](https://github.com/blader/humanizer):
  substantial cleanup of supplied prose, preserving supported claims and the
  writer's sample. Its full recipe loads only for the selected task. MIT.
- [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop):
  the default for minimum effective draft edits and detect-only pattern audits.
  Its required `eval.md` stays beside the skill. MIT.
- [rahulj51/eli5](https://github.com/rahulj51/eli5):
  task-specific executive/plain-language explanations and explicitly requested
  Simplified Technical English, packaged as `eli5-ste`. MIT.
- [hexiecs/talk-normal](https://github.com/hexiecs/talk-normal):
  the compact prompt is adapted into Stack Focus. Both original prompts and the
  MIT license are reference-only copies inside the owned plugin. No installer
  or talk-normal skill is registered.

The owned **communication-stack** plugin contains the output style, Stack Focus
(plus the upstream license texts it adapts) and two context hooks:
`inject-datetime.sh` adds the current local time to every prompt
(`Now: Thu 2026-11-12 13:04 -0300`); after a pause of 1 hour or more in the
same session it appends the gap (`| 12h since the previous message`), so the
model does not treat the next day's message as an immediate follow-up. And `inject-environment.sh` adds the repo,
branch, uncommitted file count, and machine load (CPU, RAM, swap, memory
pressure, temperature) at session start and at most every 5 minutes per
session. The machine part reads `/proc`, so it appears on Linux only. The model
cannot see the clock or the machine on its own; these hooks never touch the
style. The owned, optional **project-todo** plugin keeps a to-do file per
repo in `~/.local/share/claude-project-todo/<project>/todo.md` (or under
`$XDG_DATA_HOME`): personal, never inside a versioned folder (a project's
`memory/` is shared with the team in some setups), the same file for all the
repo's worktrees, and shown (path and open items, at most 10) at session start.
A `PreToolUse` hook lets Claude Code read and write that one file without a
permission prompt. A task set aside goes to the project's
tracker (GitHub issue, Jira ticket) and to this file only when there is none; a
reminder that is not a task always goes to the file. Its `Stop` hook,
`check-deferred-work.sh`, reads the current turn: if it sets work aside in any
language ("later", "out of scope", "fica para depois") and created no issue,
ticket or to-do item and links none, it blocks the stop once and asks for the
record. A list in a PR description or the session's own task list does not
count. Both hooks need `python3` and stay silent without it.

The owned, optional **plan-change-reminder** plugin has one hook that fires only
on the desktop app's closing card (`PreToolUse` on `mcp__ccd_turn__wrap_up`). It
asks Claude to say what differs from the plan you approved, once per change. The
same idea inside the output style had no effect in replays of a real turn; at the
card it did ([case B16](docs/GOALS.md)). Terminal sessions have no closing card,
so it never fires there.

The owned, optional **hide-narration** plugin has one `MessageDisplay` hook that
takes pure next-step announcements ("Now the tests.", "Vou ler o log.") off the
screen. Only the display changes: the transcript, verbose mode, and Claude keep
the original. It hides a sentence only when it announces reading, checking,
testing, or writing and carries nothing else: no number, file or proper name,
second action, caveat, question, or "you". Messages over 60 words or with lists,
tables, or code are left whole, and a message that was all announcement shows as
`…`. The hook cannot tell progress text from a final answer; in 2,000 real final
answers it changed 1. Patterns cover Portuguese and English. It is deliberately
timid: on 160 real progress messages labeled by hand it hid 13 of 116 narration
sentences and none of 300 fact sentences, about 1% of the progress words on
screen. It needs `python3` and shows everything without it.

The owned, optional **stt-repair** plugin
repairs speech-to-text (dictation) errors from a glossary and asks when a name
is ambiguous. The owned, optional
**communication-router** plugin holds the router, precedence rules, and conflict
rulings. Stack Focus is the user's
own hand-written style. It is distinct from Rahul's `eli5-ste:eli5` recipe.

<!-- SKILLS:START -->
| Plugin | Skills | Count |
|---|---|---|
| `communication-stack` |  | 0 |
| `communication-router` | `communication-stack` | 1 |
| `stt-repair` | `stt-repair` | 1 |
| `project-todo` |  | 0 |
| `plan-change-reminder` |  | 0 |
| `hide-narration` |  | 0 |
| `caveman` | `caveman` | 1 |
| `i-have-adhd` | `i-have-adhd` | 1 |
| `humanizer` | `humanizer` | 1 |
| `no-ai-slop` | `no-ai-slop` | 1 |
| `eli5-ste` | `eli5`, `ste` | 2 |
| **Total** | | **8** |
<!-- SKILLS:END -->

## Install

Once this repository is published, run in Claude Code:

```text
/plugin marketplace add JaimeJunr/claude-code-communication-skills
/plugin install communication-stack@communication-stack
```

That is the only required install: it provides the Stack Focus style, the
two context hooks. Every plugin below is optional; each one changes or improves
how Claude Code communicates or writes. Add only the ones you want:

```text
/plugin install communication-router@communication-stack
/plugin install stt-repair@communication-stack
/plugin install plan-change-reminder@communication-stack
/plugin install hide-narration@communication-stack
/plugin install project-todo@communication-stack
/plugin install caveman@communication-stack
/plugin install i-have-adhd@communication-stack
/plugin install humanizer@communication-stack
/plugin install no-ai-slop@communication-stack
/plugin install eli5-ste@communication-stack
```

Each plugin is independent. If the router needs a plugin you did not install,
it names it instead of silently switching editors.

If you already installed an original upstream plugin, remove the duplicate copy.
Check separately installed caveman/ADHD hooks, forced output styles, and old
talk-normal blocks in AGENTS.md once during migration. This marketplace does not
inspect or modify those other installations automatically.

### For a team project

Put this in `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "communication-stack": {
      "source": {
        "source": "github",
        "repo": "JaimeJunr/claude-code-communication-skills"
      }
    }
  },
  "enabledPlugins": {
    "communication-stack@communication-stack": true
  }
}
```

Enabled is not installed. Each machine needs its own installation. Optional skill
plugins are added the same way, one `claude plugin install <name>@communication-stack`
each:

```bash
claude plugin install communication-stack@communication-stack --scope project
claude plugin list
```

Start a new session after installation.

## Pick one output style

Plugin styles are namespaced by plugin name: select them as
`communication-stack:<name>`, never by the bare name. Run `/output-style` in the
CLI, or set it in `~/.claude/settings.json`:

```json
{ "outputStyle": "communication-stack:Stack Focus" }
```

The Claude desktop app's **Output style** picker also lists it as
`communication-stack:Stack Focus`, once the plugin is installed and the app has
restarted. The style is read when a session starts, so open a new session after
any update.

- **Stack Focus**: the only style shipped, built from ideas of Concise, ELI5,
  ADHD, Caveman Lite and Clear. What it does:
  - Answer first; plain words, with project-specific names explained once.
  - Never a bare PR, ticket or e-mail id: a clickable link with a human label.
  - A three-part work report (what I did / did it work / what to do now), one
    line per item. If the user must act, that comes right after the verdict.
  - Lists of at most 5 items; each pending item names who unblocks it.
  - A long answer closes with one line that repeats the verdict and the next
    action, so it can be read first. It is the only repeat allowed. The user reads
    top to bottom but looks at the end of the conversation first, so the last
    message of every turn carries the conclusion and what the user must do or
    decide.
  - Every relevant option with a pick, all decisions in the same shape.
  - Visuals on its own, never offered: an interactive widget when explaining
    how something works with two or more quantities that change a result, one
    button per option for decisions, flows and A/B layouts. Never a visual that
    only repeats the text. It checks for a visual before every long answer, also
    for timelines, deploy windows, 3+ option comparisons and dependency maps.
  - Scheduling on its own: when work leaves something for later (after a time,
    a deploy window, CI or a reply), it creates a notify-only reminder itself,
    and proposes any task that calls a tool, even a read-only check, with what,
    when and its limits. A follow-up reports in the same chat; an independent
    job gets its own chat, in the cloud by default.

Stack Focus keeps `keep-coding-instructions: true` and `force-for-plugin: false`.
Enabling the plugin respects the existing selection. Styles use the default
`output-styles/` scan, so the manifest omits `outputStyles`, which would replace
that scan. See the [output-style docs](https://code.claude.com/docs/en/output-styles)
and [plugin manifest reference](https://code.claude.com/docs/en/plugins-reference).

## How to use the recipes

The router's main job is fitting each reply to the reader. It works in three
**reply layers**, one skill each, which combine:

| Layer | Skill | Changes |
|---|---|---|
| Words | `eli5-ste:eli5` | how plain the vocabulary is |
| Structure | `i-have-adhd:i-have-adhd` | order, steps, one next action |
| Length | `caveman:caveman` | cuts spare words |

When they disagree: correctness, then understanding, then order, then
shortness. Saying how you are picks the layers:

| You say | Layers |
|---|---|
| "I'm confused" | Words: re-explain the last answer |
| "I'm tired", "my head is full" | Words + Structure + Length |
| Confused and tired | Words + Structure |
| "It's another day, I lost the context" | four-line recap, plus any other state's layers |
| "Just tell me", "quick" | Length |
| "I'm stuck", "what now?" | Structure: one next action |
| "Again?", "it doesn't work" | Structure + Length: what went wrong, then the fix |
| "I'm on my phone" | Structure + Length, no tables |
| "Explain it properly" | turns Length off |
| "Back to normal" | turns all layers off |

An explicit statement acts at once; an implicit signal (the same question
twice) needs two in a row. A state lasts until you say otherwise. See the
router's Reader state table for the full list.

For a **draft** you will publish or send, editors are picked by destination.
Only one editor rewrites; when two are used, `no-ai-slop` only detects and
`humanizer` rewrites once:

| Destination | Editors |
|---|---|
| Site, landing page, product copy, docs | `no-ai-slop` edit mode, neutral tone, no humanizing |
| Email, Slack, message to a person | `no-ai-slop` detect, then `humanizer` |
| Your own draft where your voice matters | `no-ai-slop` edit mode, minimum edits |
| Heavily AI-sounding text | `humanizer` full rewrite |

You can also invoke a skill directly, such as `/no-ai-slop:no-ai-slop`. A named
skill wins over the defaults. If a plugin is missing, the router says so and
gives `/plugin install <name>@communication-stack`.

## Conflict rulings

The router holds three precedence ladders:

- **Chat:** current user request/language/output contract → active reply layers
  → selected output style → generic brevity.
- **Publishable prose:** brief/audience/output contract → writer sample and
  existing voice → editors for the destination → editor defaults.
- **Machine text:** schema/project syntax/verbatim contract → project conventions
  for new content. Style changes surrounding prose only.

The ten rulings require: answer first; readable grammar; substance over caps;
same-goal endings; changed-state progress; complete real lists; preserved author
voice and intentional asides; contextual pattern tests; final text once unless
notes are requested; and exact machine payload. Meaningful caveats and contrasts
survive. Detect mode returns findings without guessing authorship.

See [conflicts.md](plugins/communication-router/skills/communication-stack/references/conflicts.md)
for all ten, and [DESIGN.md section C](docs/research/DESIGN.md#complete-register-of-all-44-audited-conflicts)
for the full 44-conflict register.

## What's excluded, and why

- **hardikpandya/stop-slop:** duplicates the two editors; categorical adverb,
  actor, passive-voice, punctuation, and item-count bans need extensive repair.
- **obra/the-elements-of-style:** no repository license covering the modern
  wrapper. Historical Strunk text being public domain does not resolve that.
- **Kyaa-A/eli5:** simplicity-over-precision, withheld caveats, and a five-sentence
  ceiling conflict with complete, accurate answers.
- **fcakyon ADHD:** forced style selection and mandatory Insight blocks conflict
  with optional profiles, short replies, and bare artifacts.
- **smixs/awesome-claude-output-styles:** a derivative packaging reference;
  direct sources avoid a second upstream layer and overlapping presets.
- **Caveman's other 21 skills:** no `ultracave`, `megacave`, `caveman-compress`,
  `caveman-commit`, `caveman-review`, `cavecrew`, `caveman-discover`,
  `caveman-evidence-review`, `caveman-explore`, `caveman-help`, `caveman-learn`,
  `caveman-manage`, `caveman-optimize`, `caveman-setup`, `caveman-stats`,
  `investigate-first`, `lean-build`, `migration`, `safe-refactor`,
  `surgical-patch`, or `verify-and-stop`. They strip grammar, switch language,
  modify memory, or add artifact/coding/delegation/Cloud policy outside this scope.
- **Upstream hooks, installers, and runtime machinery:** no style re-injection,
  always-on flags, automatic rewriting, statusline offers, or AGENTS.md edits.
  The output style is already selected, so re-injecting it only duplicates it.
  The two context hooks above add facts the model cannot see, not style; the
  optional project-todo hooks only show the to-do file and enforce a Stack
  Focus rule; the optional plan-change reminder is one measured check at the
  closing card; the optional hide-narration filter changes only the screen.

## Keeping up with upstream

[stack.json](stack.json) allowlists every source at `ref: main`, copy path,
license file, and reviewed patch. [scripts/sync.py](scripts/sync.py) regenerates
the five upstream plugins, talk-normal references, marketplace, notices, lock,
and inventory tables. Other files in `communication-stack` and
`communication-router` are owned and survive sync, including the Stack Focus
style. Stack Focus is maintained by hand; its attributions to caveman,
i-have-adhd and talk-normal point at `focus.md` and are reviewed against those
sources after updates.

The small `reference_only` option copies talk-normal directly into the style plugin's
references. It preserves owned files and creates no extra marketplace entry.
Keeping source prompts with their adapter makes the installed plugin
self-contained and avoids an empty talk-normal plugin.

Cross-plugin `copy` entries also keep caveman and ADHD license/notice texts in
the owned plugin's references, so its styles retain those grants when installed
alone. These managed reference copies are the only additional sync destinations.

[UPSTREAM.lock](UPSTREAM.lock) records all six full HEAD commits, licenses, and
SHA-256 hashes of the copied source files before patches. Raw recipe versions
remain inspectable at those commits rather than in a duplicate vendor tree.
Each patch records its reviewed base commit, reason, and conflict IDs; context
or match-count changes fail sync. License/notice changes are flagged for review.

```bash
python scripts/sync.py
python scripts/sync.py --src .cache/upstream
python scripts/sync.py --check
```

`--src` uses clones named `<owner>_<repo>` at their existing HEAD without fetching.
A missing clone fails instead of falling back to the network. Repeating it with
the same six clean clones reproduces the generated bytes, including lock dates.

The weekly Action runs Mondays at 09:00 UTC and opens an upstream-sync PR.
`SYNC_TOKEN` should grant Contents and Pull requests write access. PRs opened
with the default `GITHUB_TOKEN` do not trigger the validation workflow; use
`SYNC_TOKEN` when requiring that check before merge.

## Evaluation TODO

The structural tests validate packaging; behavioral evaluation is **not run**.
Implement [DESIGN.md section E](docs/research/DESIGN.md#e-biggest-risk-and-cheap-evaluation):

- [ ] Freeze **20 cases**: 6 short chat, 4 fixed multi-turn conversations,
  4 explanations, 3 publishable prose, and 3 machine-text cases. Specify expected
  facts, protected spans, and required coverage before scoring. Include a later
  unrelated task after a recipe loads to test scope leakage.
- [ ] Compare Default, built-in Concise, and Stack Focus under the same
  model/settings/tools/turn budget: **60 case runs**, plus the prescribed extra
  conversation turns. Repeat ambiguous results only.
- [ ] Record chat/artifact median and longest word counts, answer-first,
  same-goal endings, completeness/accuracy, byte-exact protected spans,
  final-only contracts, selected recipe, and blind paired human voice/readability
  review. Record actual input/output tokens, later context, cache effects,
  latency, and routing/source-loading costs.
- [ ] Target at least 90% answer-first and 95% no drift; zero required-content,
  unsupported-fact, protected-payload, or artifact-contract failures. Fewer chat
  words than Default; compare Concise separately. Match Concise readability,
  preserve writer voice, and prevent recipe collisions or mode leakage.
- [ ] Run two small engineering smoke tasks using their existing project
  instructions and verification requirements before a release. Revise or drop
  a profile that loses meaning, exactness, or readability.

These are small-suite acceptance targets, not measured general success rates.
No token-savings claim follows from fewer output words alone.

Per-behavior goals, benchmark cases for the newer rules (visuals, scheduling,
deferred work recorded in a tracker) and the improvement loop live in
[docs/GOALS.md](docs/GOALS.md). `python scripts/metrics.py` measures word counts,
visuals, schedules, recorded deferrals, progress text and reports repeated
around the closing card from your own local transcripts.

## Contributing and licenses

See [CONTRIBUTING.md](CONTRIBUTING.md). Original router, owned Stack Focus style,
scripts, and docs are MIT, copyright Jaime Basso. Upstream recipes, reference
prompts, and adapted styles retain their own grants. Sources, preserved notices,
and every modification are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
