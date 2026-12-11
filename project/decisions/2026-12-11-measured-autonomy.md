# Measured improvement and the autonomy granted now

- **Date:** 2026-12-11
- **Decider:** founding maintainer

## Context

The program exists to dog-food the software factory pattern. Its questions: is this the right approach to software factories, is there a better one, and can it be improved? The answers must be empirical, and the learning conservative. A review of the plan (before any run) found that no live experiment could tell whether a factory change made the factory better, and that the goals did not state the aims of a replicable kernel, earned autonomy, or an objective measure of improvement.

## Decision

1. **Goals.** G3 now asks for earned autonomy instead of a human approving each change; G6 (objective measure of improvement), G7 (a kernel that replicates) and G8 (whether this is the right approach) are added. C1 now says a human grants every new capability, resource and budget; within that, agents act.
2. **Definition of improvement.** The measures and verdict rules in the methodology ("Measuring improvement", "Drawing conclusions"): a benchmark with holdouts as primary, field measures as supporting, guardrails that must not worsen, loop-health numbers as diagnostics only. Every experiment records a prior before its first run.
3. **Autonomy granted now.** The agent commits and pushes to both repositories after the checks pass, keeps the private repository in sync, runs experiments that need no new resource, analyzes results, proposes factory improvements and next experiments, and records what the program learns. Still for a human: new resources and budgets (including headless agent runs), changes to an experiment's criteria after it starts, anything that weakens a check, and changes to the judge.
4. **Kernel v0** is the first commit of the public repository. Later factory changes are separate commits, so every measurement names the factory commit it used.
5. **Order of work.** E002, E001, E003 with current resources; E028, a new factory benchmark (E035) and E021 once their resources are granted.

## Consequences

- The plan lists E035; E021 gains an answer-correctness measure, so usage alone cannot pass it.
- The repository check requires a prior in every experiment.
- Until headless runs are approved, the primary measure cannot be taken; until then, conclusions about improvement stay inconclusive.
