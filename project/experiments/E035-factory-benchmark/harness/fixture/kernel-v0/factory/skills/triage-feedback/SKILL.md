---
name: triage-feedback
description: Turn open observations in private/feedback/ into proposed factory changes for human review. Use when asked to triage feedback, run an improvement cycle, or review observations.
---

# Triage feedback

## Steps

1. List open observations with their files: `grep -nE '\| (open|repeat)' private/feedback/*.md`.
2. Group observations that share a cause; a line and its `repeat` lines form one group, and groups with repeats rank first. One group becomes one proposal.
3. For each group, choose the cheapest adoption that would hold, from the ladder in `factory/README.md` ("Adopting a practice"). A check goes into `factory/checks/check.py`, and its failure message says how to fix the problem and cites the relevant `src:<id>`.
4. Before proposing a rule, read `AGENTS.md` for a line it would duplicate or contradict, and name the line it replaces, if any.
5. Look for evidence: `grep -i "<term>" knowledge/sources.md`. Cite `src:<id>` in the proposal.
6. Present a table: group, observations (file:line), proposed adoption, the exact change, evidence. Don't edit files yet.
7. Apply only the accepted proposals, as one factory change. Its description lists the observations it resolves, without session quotes. Update each line's status, including its `repeat` lines: `adopted <ref>` or `rejected <why>`.
8. Move feedback files whose lines are all resolved to `private/feedback/archive/`.
9. Run `python3 factory/checks/check.py`.

## Rules

- Never weaken or remove a check without saying so explicitly and getting approval.
- Don't propose code comments as a fix; comments aren't enforced.
- If triage itself was slow or confusing, log a `friction` observation in this session's feedback file.
