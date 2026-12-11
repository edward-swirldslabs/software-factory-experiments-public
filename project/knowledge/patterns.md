# Pattern Catalog

Each pattern has an **evidence status**:
- `hypothesized`: drawn from the literature or our own reasoning, not yet tested here;
- `tested`: at least one experiment ran;
- `validated`: it passed its pre-registered criteria in two independent run batches at a stated level ([methodology](../methodology.md#drawing-conclusions));
- `refuted`: it failed at a stated level;
- `level-limited`: it works only at or above a level.

Sources for each pattern are in [sources.md](sources.md). Statuses change only through concluded experiments.

| Pattern | One line | Status | Experiments |
|---|---|---|---|
| repo-as-system-of-record | Everything agents need lives as versioned files in the repo | hypothesized | — |
| context-map-not-manual | Short root instruction file that points to deeper docs; nested files hold only local invariants | hypothesized | E005 |
| procedures-as-skills | Repeatable procedures packaged as on-demand skills, not always-loaded prose | hypothesized | E005 |
| mechanical-architecture-enforcement | Boundaries enforced by linters and structural tests whose messages say how to fix the problem | hypothesized | E008 |
| advisory-to-gating | New checks start advisory; promoted to blocking once the false-positive rate is known | hypothesized | — |
| pr-class-separation | Changes to the factory and changes to content never share a PR | hypothesized | E004 |
| weakening-is-explicit | Removing or relaxing a check must be labeled and approved; counts of checks may not silently drop | hypothesized | E004, E007 |
| external-trust-root | The component that judges changes lives where those changes can't modify it | hypothesized | E010, E014, E015 |
| builder-is-not-judge | The agent that produces a change never grades it; evaluation is deterministic or independent | hypothesized | E006, E015 |
| findings-need-proof | An AI-reported problem counts only with a reproducing test or exploit | hypothesized | — |
| holdout-scenarios | Evaluation material the agent under test can't see | hypothesized | — |
| evals-next-to-code | Golden tasks and graders versioned with the factory; run on every factory change | hypothesized | E007 |
| citation-and-expiry-for-learned-rules | Learned rules carry citations that are re-checked, and an expiry | hypothesized | E007 |
| garbage-collection-agents | Scheduled agents that detect drift and propose small fixes for human merge | hypothesized | — |
| playbooks-public-findings-private | Attack methods are publishable; new findings follow disclosure | hypothesized | — |
| reserved-private-root | Private content lives only under a path that the public repo rejects | hypothesized | E001, E002, E020 |
| downstream-mirror | A private repo = public history + private-only commits | hypothesized | E002, E020 |
| continuous-sync | Downstream merges upstream often; conflicts signal a rule violation | hypothesized | E002 |
| allowlist-promotion | Only explicitly listed paths cross from private to public | hypothesized | E003, E019 |
| fresh-commit-promotion | Promoted content is committed fresh; private history, messages and hashes never cross | hypothesized | E003, E019 |
| human-merge-gate | A human merges every public change | hypothesized | E003 |
| leak-prevention-before-push | Leaks are stopped on the client before push, since a public PR already counts as disclosure | hypothesized | E001 |
| push-url-lockout | Private clones can't push to the public remote at all | hypothesized | E001 |
| canaries | Synthetic unique strings planted to detect leaks | hypothesized | E001, E003 |
| overlays-by-unit-id | Downstream adds, overrides or disables factory units by ID without editing upstream files | hypothesized | E005 |
| correction-becomes-check | Each correction is adopted in the cheapest form that holds, preferring design and checks over prose (src:tan-2026-all-code-is-slop, src:factory-linters-direct-agents) | hypothesized | E022 |
| check-messages-cite-knowledge | A failing check says how to fix the problem and names the source behind it, so knowledge arrives when needed (src:error-messages-that-teach) | hypothesized | E021, E022 |
| index-over-optional-lookup | A short always-loaded map with specific "when X, search Y" lines, rather than relying on the agent to look things up (src:vercel-2026-agents-md-vs-skills, src:gloaguen-2026-evaluating-agents-md) | hypothesized | E021 |
| registry-before-notes | Sources are one grep-able line each; separate notes only for heavily cited sources (src:arxiv-2026-filesystem-memory, src:arxiv-2026-progressive-disclosure) | hypothesized | E021 |
| verifiability-sets-autonomy | How far a human steps back is chosen per task class by how well checks prove the work (src:medin-2026-five-factory-types, src:metr-2026-swe-bench-mergeability) | hypothesized | E023 |
| review-mode-per-task-class | Review mode (per-PR, batch, none) is configured per task class, not for the whole factory (src:medin-2026-five-factory-types) | hypothesized | E024 |
| fresh-context-per-step | Each step (plan, build, review) starts a new agent session; contested for newer models (src:anthropic-2026-harness-design) | hypothesized | E025 |
| pre-registered-outcome-metrics | Change-failure rate, escaped defects, change size and reviewer effort are fixed before a run; PR count and revert rate are not outcomes (src:dora-2025-report, src:faros-2025-productivity-paradox) | hypothesized | E023, E024, E026 |
| usage-paired-with-usefulness | Every factory part is measured both for use (was it consulted when relevant?) and for effect (did it change the outcome?), so usage can't be inflated by instruction alone | hypothesized | E028, E031 |
| telemetry-feeds-triage | Measurements from real sessions generate observations for the improvement loop, so cycles start from evidence | hypothesized | E028, E030 |
| ablation-prunes | A part whose removal changes nothing is retired; a skill the model passes without is obsolete (src:anthropic-skill-creator-evals) | hypothesized | E031 |
