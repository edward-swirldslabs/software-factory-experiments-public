# Factory: How Work Gets Done Here

This directory is the factory: everything that directs, permits or constrains how agents and humans work in this repository, and everything that checks the work. The project is the library, its tests and its documentation.

| Path | What it is |
|---|---|
| [ontology.md](ontology.md) | What the repository tracks and how one thing becomes another |
| [classes.yaml](classes.yaml) | Which paths are factory and which are project |
| [publication-policy.md](publication-policy.md) | What is committed and what stays local |
| [skills/](skills/) | Procedures agents carry out on request (linked as `.claude/skills` and `.agents/skills`) |
| [feedback/](feedback/README.md) | How observations are recorded; the raw files stay local |
| [checks/](checks/) | Deterministic checks |
| [hooks/](hooks/) | Git hooks; install once per clone with `git config core.hooksPath factory/hooks` |

## Two kinds of change

| | Project change | Factory change |
|---|---|---|
| **What** | Library code, tests, specification, usage docs, changelog, knowledge | Anything that directs, permits or constrains agents or contributors: instruction files at any depth, contribution conventions, skills, checks, hooks, policies |
| **Where** | The `project` class in [classes.yaml](classes.yaml) | The `factory` class in [classes.yaml](classes.yaml) |
| **Comes from** | Requests and bug reports | Triaged feedback |
| **Reviewed for** | Correctness against the specification | Whether it keeps or strengthens the checks |

A commit changes one kind or the other. The pre-commit hook enforces this, judging each change by `classes.yaml` as of the previous commit and counting both sides of a rename; `check.py --range` does the same for a pull request.

## The improvement loop

1. **Fix in the session if you can.** Most durable fixes are made by the agent that hit the problem, with the human present. Log the observation with its outcome anyway.
2. Otherwise log it in the session's file in `private/feedback/` (see [feedback/README.md](feedback/README.md)).
3. **Start a cycle** when the check warns that one is due (ten open observations, or the oldest a week old) by asking an agent to run the `triage-feedback` skill.
4. Accept, edit or reject each proposal. Accepted ones land as one factory change whose description lists the observations it resolves.

## Adopting a practice

A practice is adopted in the cheapest form that holds, in this order:

1. **design**: change the structure so the mistake can't happen;
2. **check**: a script, lint or test whose failure message says how to fix the problem and cites the source behind it;
3. **verify**: runtime or formal verification;
4. **skill**: a procedure, preferably with scripts;
5. **rule**: a line in `AGENTS.md`, only when nothing above fits, because prose accumulates and dilutes;
6. **human**: left to review, with the reason stated.

## Changing the factory safely

- A change that removes or relaxes a check says so in its title and needs maintainer approval.
- The factory doesn't grade itself.
