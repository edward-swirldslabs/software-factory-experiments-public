# Headless agent runs: pilot budget; consent to read session records

- **Date:** 2026-12-11
- **Decider:** founding maintainer

## Context

The primary measure of improvement (the factory benchmark, E035) and E021 need headless agent CLI runs. E028 needs the operator's consent before their own working records are read.

## Decision

1. **Headless agent runs are approved** with a total budget of **USD 20**, spent first on a pilot: a reduced benchmark on kernel v0, one run per task, every transcript reviewed. It measures the real cost per run and gives a first, qualitative baseline. Further budget is requested from measured numbers.
2. Every run records its cost as reported by the agent CLI. The harness stops before a run that would exceed the remaining budget.
3. **Runs are few and read closely** (methodology, "Few runs, read closely"): the program does not buy statistical power with repetition; it reads transcripts for mechanisms and confirms only results that would change a decision.
4. **Consent for E028:** the operator's session notes and agent CLI transcripts may be read to improve the improvement loop and human–agent collaboration. Only generic lessons leave the machine; raw extracts from this program's own sessions may go to the private repository; nothing from other projects' sessions is copied there.

## Consequences

- The pilot result, not an estimate, decides the budget for E035 and E021.
- E028 can start, from both notes and transcripts.
