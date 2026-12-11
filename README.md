# Software Factory Experiments

An open, empirical research program on **AI software factories**. In such a repository, the instructions, guardrails, checks and workflows that direct AI coding agents live *in the repository itself*, and the factory improves itself over time under human control.

We test the patterns one step at a time, starting with almost no capability and adding resources only when a human decides to. At each **capability level** we record:

- what can be tested;
- what we learned;
- which factory configuration works best under those constraints.

This repository is also run by a factory, and a private companion repository carries out the experiments. The public/private split we study is the split we use ourselves.

> **Status:** bootstrap, 2026-12-10. We are at capability level **L1 (single GitHub owner, no CI)**. No experiment has concluded yet. See the [plan](project/plan.md) for live and future experiments.

---

## Why

AI coding agents are increasingly directed by files committed to the repository they work on:
- instruction files (`AGENTS.md`, `CLAUDE.md`, …);
- skills;
- hooks;
- CI checks that an AI runs.

Teams are building "software factories" from these parts, but most published advice is anecdotal and assumes a lot of capability, such as org-wide policy, paid features and dedicated infrastructure. Questions we want evidence for:

- Which patterns actually work, and which only look good on paper?
- What can a factory guarantee with **only** a local machine? With one GitHub account? With CI? With a second human?
- How do you keep **private** content (prototypes, security findings, private factory customizations) private while continuously syncing with a public upstream?
- How can a factory **improve itself** without weakening the checks that judge it?

## Goals and constraints

The full statement is in [project/goals-and-constraints.md](project/goals-and-constraints.md). In short:

| Goals | Constraints |
|---|---|
| Learn which factory patterns work at which capability level | Grow incrementally: **a human chooses every next step** |
| Make public/private repository pairs safe by construction | Test only what the current capability level allows |
| Make recursive self-improvement safe | Private content stays private until it is deliberately promoted |
| Produce knowledge others can replicate | Attack experiments target only resources we own; no real secrets |
| Stay generic and not tied to any vendor or project | Record costs and stay within an explicit budget |

## How this repository is organized

```
README.md                     you are here
AGENTS.md  CLAUDE.md          entry points for AI agents
project/                      the research
  knowledge/                  what we know: read, never executed
    sources.md                one line per external source, with evidence strength
    patterns.md               factory practices and the evidence status of each
    levels.md                 capability levels L0–L5 and the profile recommended for each
    glossary.md               vocabulary
  plan.md                     current capability, live experiments, future experiments
  experiments/                one directory per designed experiment (E001, E002, …)
  decisions/                  log of human decisions: what was added next, and why
  goals-and-constraints.md    what we are trying to learn, and the rules we work under
  methodology.md              how experiments are designed, run, replicated and reported
factory/                      what directs, permits or constrains the work, and checks it (the dog-food)
  README.md                   the operating manual: kinds of change, loops, adoption ladder
  ontology.md                 what the repository tracks and how one thing becomes another
  classes.yaml                which paths are factory and which are project
  publication-policy.md       what is public vs private, and how content gets promoted
  rules-of-engagement.md      limits for adversarial experiments
  skills/                     procedures agents carry out on request
  feedback/                   how observations are recorded (the raw files stay private)
  checks/  hooks/             deterministic repository checks, run at every commit
```

**How to navigate:**
- **To learn the concepts:** start with [project/knowledge/](project/knowledge/README.md); search [sources.md](project/knowledge/sources.md) for anything you want to read further.
- **By capability:** [project/knowledge/levels.md](project/knowledge/levels.md) says what you can test with the resources you have, and which configuration we recommend.
- **By question:** start at the [plan](project/plan.md) or [project/knowledge/patterns.md](project/knowledge/patterns.md).
- **To see how the work is done:** read [factory/README.md](factory/README.md).

## Replicating an experiment

Every experiment directory has a README with:
- the hypothesis and pass/fail criteria;
- the **capability level and resources it requires**, and how to check you have them;
- step-by-step instructions to replicate it, with tool versions pinned;
- results, cost and threats to validity.

Replications are welcome, including ones that disagree with ours; see [CONTRIBUTING.md](CONTRIBUTING.md). Please report your capability level, tool and model versions, and cost.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Ways to help:
- replicate an experiment;
- propose a new one;
- report a result;
- extend the literature survey;
- improve the documentation.

All commits need a DCO sign-off, and AI assistance must be disclosed. Security-relevant findings follow [SECURITY.md](SECURITY.md); please do not open public issues for them.

## License

Everything in this repository (code, documentation and data) is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE). Excerpts quoted from cited third-party sources remain the property of their owners; we link to them rather than copying them.
