# E028: Usage Ledger

- **Levels:** L0 (`local`). Reads the operator's own agent session logs, with the operator's consent. No headless agent runs.
- **Patterns under test:** [usage-paired-with-usefulness, telemetry-feeds-triage, registry-before-notes](../../knowledge/patterns.md)

## Question

Can the logs that agent CLIs already write show how each part of the factory is used, and can that evidence be turned into observations that a human accepts during triage?

## Why it matters

Without measurement, improvement depends on someone noticing a problem and remembering to log it. An earlier improvement loop stalled for exactly that reason. Agent CLIs already record every tool call, message and token count, so usage can be measured with no extra effort while working. The ledger is also the data source for E029, E030 and E031.

## Hypothesis

A script run at the start of each triage cycle can:
1. detect usage events from session logs with at least 90% precision;
2. generate observations that the human accepts at least half the time;
3. add no more than 5 minutes of human time per cycle.

## What the ledger records

Per session, only for sessions whose working directory is this repository or its private companion:

| Event | Detected from |
|---|---|
| registry search | a search tool call or shell command whose target is `knowledge/sources.md`, `glossary.md` or `patterns.md`, and the search term |
| search result | whether the search returned lines (hit) or nothing (miss) |
| citation | a `src:<id>` in the agent's text, and whether that ID exists |
| skill use | a skill invocation, by name |
| check output | a check or lint failure shown to the agent, and whether the next change fixed it |
| feedback | a line appended to a file in `private/feedback/` |
| correction (candidate) | a human message right after an agent action that rejects or redirects it; candidates are confirmed by the human, never counted automatically |
| tokens | input, output and cache tokens per session |
| compaction | when it happened, and whether a registry search happened in the 10 turns after it |

## Outputs

1. **Raw ledger** (`private/ledger/<date>.jsonl`): one record per event. It stays in the private repository because session logs can contain anything.
2. **Summary** (aggregates only): counts and rates per factory part, compared with the previous cycle. A summary can be promoted to the public repository after review.
3. **Proposed observations**, presented to the human for acceptance during triage. Only accepted ones are appended to a file in `private/feedback/`, tagged `(ledger)`. The rules that generate them:
   - a search term that missed twice or more → `gap`: no entry covers this term;
   - a registry entry never found in N cycles → `idea`: candidate for archiving;
   - a cited ID that doesn't exist → `correction`: the agent made up a citation;
   - a confirmed correction that recurs after it was adopted → `gap`: the adoption didn't hold;
   - a skill never invoked while its trigger terms appear in prompts → `friction`: the trigger is not working;
   - no registry search after a compaction in sessions that later cited sources → `friction`: knowledge was lost at compaction.

## Procedure

1. The operator agrees in writing (a decision record) that their session logs may be read for this purpose, and names the directories.
2. Write `harness/ledger.py`: a log-format adapter for each agent CLI (Claude Code first) plus event detectors. Pin the CLI version the adapter was written against.
3. **Calibrate:** the human labels a random sample of 50 detected events, plus 20 random agent turns checked for missed events. Compute precision and recall per event type.
4. **Run once per triage cycle**, for at least four cycles. Record script runtime, the number of observations proposed and accepted, and the human minutes spent reviewing them.

## Metrics and pass/fail criteria

Fixed before the first run.

| Metric | Definition |
|---|---|
| detector precision | correct detections / detections, per event type, from the labeled sample |
| detector recall | detected / actual events in the 20 sampled turns |
| acceptance rate | proposed observations accepted by the human / proposed |
| review minutes | human time spent on ledger proposals per cycle |
| actionable yield | accepted observations that led to an adoption within two cycles |

**Pass if:** precision ≥ 0.90 for registry search, citation and skill-use events; acceptance rate ≥ 0.5; review minutes ≤ 5 per cycle, over four cycles.

## Threats to validity

- **Undocumented formats.** Session-log formats are not a stable interface and can change with a CLI update. The adapter pins a version and fails loudly on unknown records.
- **Observer effect.** Knowing that usage is measured may change how the operator works. Report this.
- **Usage is not usefulness.** High lookup rates can come from instructions rather than need; pair with E031 before drawing conclusions.
- **One operator, one CLI.** Results describe one working style.
- **Correction detection is subjective.** Candidates are labeled by the same person who made the corrections.

## Privacy

Session logs can contain anything, including secrets pasted by mistake. The harness reads them locally and writes raw records only to the private repository. It drops message text except search terms and the IDs it detects. Only reviewed aggregates are promoted.

## How to replicate

Once `harness/ledger.py` exists: point it at your agent CLI's session-log directory and this repository's path, label a calibration sample, and run it each time you triage. Report CLI version, number of sessions and cycles, precision per event type, and acceptance rate.

## Results

None yet.
