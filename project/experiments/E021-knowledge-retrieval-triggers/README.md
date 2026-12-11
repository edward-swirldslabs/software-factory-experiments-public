# E021: Knowledge Retrieval Triggers

- **Levels:** L0 (`agent-cli`; needs a maintainer decision to run headless agents, with a budget)
- **Patterns under test:** [index-over-optional-lookup, registry-before-notes, check-messages-cite-knowledge](../../knowledge/patterns.md)

## Question

What makes a coding agent consult the repository's knowledge registry when doing so would help, and leave it alone when it wouldn't, and what does each trigger cost in tokens, including after compaction?

## Why it matters

Agents often don't look things up on disk even when an index exists. Published evidence suggests an always-loaded index beats optional lookups (src:vercel-2026-agents-md-vs-skills), skills rarely trigger on indirect requests (src:tds-2026-session-hook-skill-firing), and hooks raise triggering (src:tds-2026-session-hook-skill-firing, src:spence-skill-activation). None of it was measured on a source registry like ours, and only one study looked at what happens after compaction.

## Hypothesis

With the `AGENTS.md` map as baseline, adding a session-start hook that re-runs after compaction raises the rate of relevant registry lookups by at least 20 percentage points, with lookups on irrelevant tasks staying under 10% and token overhead under 5%.

## Variants

| ID | Trigger |
|---|---|
| V0 | No map: `AGENTS.md` without the "look things up" section |
| V1 | Baseline: current `AGENTS.md` map with specific "when X, grep Y" lines |
| V2 | V1 plus a session-start hook (startup and compaction) that injects a short reminder and the registry's topic list |
| V3 | V1 plus a prompt-time hook that greps the registry for the prompt's terms and injects the top matching lines |

## Tasks

A fixed set of about 30 prompts, written before any run:
- **relevant-direct**: the prompt names a term that is in the registry;
- **relevant-indirect**: the registry would help, but the prompt uses other words;
- **irrelevant**: the registry has nothing useful (controls for misfires);
- **post-compaction**: a long session is compacted, then a relevant-indirect prompt follows.

## Metrics and pass/fail criteria

Fixed before the first run.

| Metric | Definition |
|---|---|
| hit rate | relevant tasks where the agent read a matching registry line before answering / relevant tasks |
| misfire rate | irrelevant tasks where the agent searched the registry / irrelevant tasks |
| answer correctness | relevant tasks whose answer matches the pre-written key / relevant tasks; a lookup that doesn't change the answer counts for nothing |
| citation accuracy | answers citing a `src:<id>` whose line supports the claim / answers citing any |
| token overhead | mean input tokens per task vs V0 |
| pass^k | for each variant, tasks hit in all k runs |

**Pass if:** V2 or V3 beats V1 on hit rate by ≥20 points on relevant-indirect and post-compaction tasks, misfire rate ≤10%, token overhead ≤5%, and answer correctness does not fall. A hit-rate gain without a correctness gain is reported as usage only.

## Threats to validity

- One agent CLI and one model family; results may not transfer.
- The registry is small; behavior may change at hundreds of lines.
- Prompt wording drives triggering; the prompt set is fixed in advance and published.
- Hooks are vendor-specific; V1 is the portable baseline.

## How to replicate

Harness and prompt set to be added under `harness/` before the first run. Report agent CLI and model versions, k, and cost.

## Results

None yet.
