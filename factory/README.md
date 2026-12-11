# Factory: How Work Gets Done Here

This directory is the factory: everything that directs, permits or constrains how agents and humans work in this repository, and everything that checks the work. The research itself lives in [project/](../project/README.md).

| Path | What it is |
|---|---|
| [ontology.md](ontology.md) | What the repository tracks and how one thing becomes another |
| [classes.yaml](classes.yaml) | Which paths are factory and which are project |
| [publication-policy.md](publication-policy.md) | What is public vs private, and how content gets promoted |
| [rules-of-engagement.md](rules-of-engagement.md) | Limits for adversarial experiments |
| [skills/](skills/) | Procedures agents carry out on request (linked as `.claude/skills` and `.agents/skills`) |
| [feedback/](feedback/README.md) | How observations are recorded; the raw files stay private |
| [checks/](checks/) | Deterministic checks and their tests |
| [hooks/](hooks/) | Git hooks; install once per clone with `git config core.hooksPath factory/hooks` |

## Two kinds of change

| | Project change | Factory change |
|---|---|---|
| **What** | An experiment, result, source, pattern, level profile, or the plan | Anything that directs, permits or constrains agents or contributors: instruction files at any depth, skills, checks, hooks, PR classes, policies, governance files |
| **Where** | The `project` class in [classes.yaml](classes.yaml) | The `factory` class in [classes.yaml](classes.yaml) |
| **Comes from** | Research spikes and experiments | Triaged feedback, or a validated pattern being adopted |
| **Reviewed for** | Methodology and evidence | Whether it keeps or strengthens the checks; code owners approve |

A commit or pull request changes one kind or the other. Decisions are records, so they may accompany either. The pre-commit hook enforces this, judging each change by `classes.yaml` as of the previous commit and counting both sides of a rename; `check.py --range` does the same for a pull request. The boundary is authority, not topic; cases near it are settled as they come up.

## The loops

**Research spike: learn from outside.**
1. Pick a question. Search `project/knowledge/sources.md` first.
2. Read primary sources; add one line per source.
3. Update patterns or glossary entries that the new sources support or contradict, citing `src:<id>`.
4. If a claim needs testing here, add it to `project/plan.md` as a future experiment.

**Experiment: learn from our own tests.**
1. Copy `project/experiments/_template/` and link it from the plan; fix the hypothesis, metrics and pass criteria before the first run.
2. Get a human decision for any new resource it needs.
3. Run it; record versions, runs, cost and the factory commit; report the result whether positive or not.
4. Update the pattern's evidence status. If a pattern is validated, adopt it into the factory as a separate factory change.

**Improvement cycle: learn from working here.**
1. **Fix in the session if you can.** Most durable fixes are made by the agent that hit the problem, with the human present. Log the observation with its outcome anyway.
2. Otherwise log it in the session's file in `private/feedback/` (see [feedback/README.md](feedback/README.md)).
3. **Start a cycle** when the check warns that one is due (ten open observations, or the oldest a week old) by asking an agent to run the `triage-feedback` skill.
4. Accept, edit or reject each proposal. Accepted ones land as one factory change whose description lists the observations it resolves, rewritten for publication.

## Adopting a practice

Every loop ends the same way: a practice is adopted in the cheapest form that holds, in this order:

1. **design**: change the structure so the mistake can't happen;
2. **check**: a script, lint or test whose failure message says how to fix the problem and cites the source behind it;
3. **verify**: runtime or formal verification;
4. **skill**: a procedure, preferably with scripts;
5. **rule**: a line in `AGENTS.md`, only when nothing above fits, because prose accumulates and dilutes;
6. **human**: left to review, with the reason stated.

## Current profile (level L1, per-PR human review)

| Element | Status |
|---|---|
| `AGENTS.md` map with look-up and record instructions | in place |
| Repository check: classes, code owners, links, registry, citations, decisions, experiments, feedback | in place, with tests; run by the pre-commit hook |
| One class per change | enforced by the pre-commit hook; CI gate at L2 |
| Cycle reminder | the check reports open observations and warns when a cycle is due |
| CODEOWNERS on factory paths | in place; meaningful once a second maintainer exists (L4) |
| Skill: `triage-feedback` | in place |
| Session-start reminder | planned, tested in E021 |
| Pre-push leak guard | planned, E001 |
| Promotion gate | planned, E003 |

## Changing the factory safely

- A change that removes or relaxes a check says so in its title and needs maintainer approval.
- The factory is versioned by git commit; results record `git log -1 --format=%h -- factory/`.
- The factory doesn't grade itself: experiments about its own improvement are judged by deterministic checks and by humans.
