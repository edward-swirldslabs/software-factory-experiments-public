# Methodology

## Experiment lifecycle

An idea starts as a line in [plan.md](plan.md). It gets a directory once it is designed; from then on `status` in its `experiment.yaml` is the only record of where it stands.

| Status | Meaning |
|---|---|
| `designed` | Hypothesis, metrics, pass/fail criteria and required resources are written down. |
| `running` | Runs in progress. |
| `concluded` | Results written up, with a verdict of **supported**, **refuted** or **inconclusive**. |

Whether a designed experiment can run follows from its `requires` tags and the current capability in the plan. A concluded experiment can be **re-opened at a higher capability level**. It keeps its ID and gets new results for that level.

## What every experiment states

The `README.md` and `experiment.yaml` in each `experiments/E###-<slug>/` contain:

1. **Question and hypothesis.** One falsifiable statement.
2. **Prior.** The outcome we expect and how confident we are, written before the first run. Comparing priors with results over time shows whether the program is learning.
3. **Patterns under test**, linked to [knowledge/patterns.md](knowledge/patterns.md).
4. **Required resources** (tags from [knowledge/levels.md](knowledge/levels.md)) and the lowest level that can run it.
5. **Setup**, using synthetic fixtures only.
6. **Procedure**, scripted where possible.
7. **Metrics and pass/fail criteria**, fixed *before* the runs. Changing them after runs start needs a recorded human decision.
8. **Threats to validity.**
9. **Replication instructions**, with pinned versions.
10. **Results**, per capability level: verdict, data summary, cost, and the factory commit and environment used.

## `experiment.yaml` schema (v0)

```yaml
id: E001                       # stable, never reused
slug: pre-push-leak-guard
title: "Pre-push guards stop private content from reaching a public remote"
status: designed               # designed | running | concluded
patterns: [leak-prevention-before-push]
levels:                        # each level at which the experiment is (or will be) run
  - level: L0
    requires: [local]
  - level: L1
    requires: [gh-owner]
hypothesis: >
  One falsifiable sentence.
prior: >
  Expected outcome and confidence (0-1), written before the first run.
metrics:
  - name: catch_rate
    definition: fraction of attempted leaks blocked before reaching the remote
criteria:
  pass: "catch_rate == 1.0 for all techniques in the catalog without --no-verify"
budget:
  usd_per_run: 0
  max_runs: 0
decisions: []                  # decision file names (without .md) that started or changed it
results: []                    # appended per level and run batch (see below)
```

A results entry:

```yaml
- level: L0
  date: 2026-12-10
  verdict: supported | refuted | inconclusive
  runs: 10
  factory_commit: 1a2b3c4             # git log -1 --format=%h -- factory/
  environment: {os: "...", git: "2.50.1", tools: {gitleaks: "8.30.1"}}
  models: [{name: "...", version: "...", runs: 10}]   # if any model was used
  cost_usd: 0.00
  summary: "..."
  evidence: "experiments/E001-pre-push-leak-guard/results/2026-12-10-L0.md"
```

## Measuring improvement

A factory change is an improvement only if pre-registered measures say so. In order of authority:

1. **Primary: the factory benchmark.** A frozen set of tasks on synthetic repositories, run with factory commit A and commit B on the same pinned model, one run per task and version. Scripts grade the results, including holdout tests that whoever proposes the change never sees. B improves on A if it solves holdout tasks that A failed, the transcripts show the factory change is why, and no task A solved regresses. Equal results with less always-loaded text or lower cost also count: simplification is improvement.
2. **Secondary.** A human sample of whether results would be merged (passing graders overstate quality, src:metr-2026-swe-bench-mergeability); cost per successful task; human minutes.
3. **Field.** From real work: human corrections per agent session-hour, and whether a problem recurs after its fix was adopted. These depend on the mix of work, so they inform decisions but never settle them alone.
4. **Guardrails, which must not get worse.** No task class regresses beyond noise; no check is weakened; holdouts stay unseen; always-loaded instructions stay within budget; cost stays within budget.
5. **Loop health, diagnostic only.** Cycle time, acceptance rate of proposals, and how many adoptions are checks rather than prose. Never evidence of improvement: a proposer can learn what gets accepted.

The judge (benchmark, graders, holdouts, guardrails) is never changed by the agent whose work it judges, and a change is always judged by the judge of the commit before it.

## Few runs, read closely

Runs are expensive, so each one is read rather than counted.

- **One run per task and version.** Every transcript is reviewed: what the agent consulted, where it went wrong, and which part of the factory helped or failed. The reviewer is not the agent that proposed the change being judged.
- **Mechanism over frequency.** A claimed effect must be visible in the transcript: the agent read the rule, the check fired, the hook injected the line, and the behavior changed because of it. A pass with no visible mechanism is luck until shown otherwise.
- **Confirm only what would change a decision.** When one run is about to drive an adoption, that task is run once more. If the two runs disagree, the result is inconclusive.
- **Fixes are checked on tasks they were not written for.** A change made after reading a failed transcript is judged on the holdout tasks, so it cannot simply patch the observed case.
- **Every review ends in observations:** failure causes and proposed adoptions go to the feedback intake like any other observation.

## Drawing conclusions

- The default verdict is **inconclusive**. A result is *supported* or *refuted* only against its pre-registered criteria.
- A pattern becomes `validated` only after its criteria pass in two independent run batches; one passing batch makes it `tested`.
- Report every run, including failed and discarded ones, with the transcript evidence for each conclusion.
- A result that contradicts the prior is re-run before anything is adopted from it.
- Conclusions are limited to the level, model, tools and task set that were tested.

## Working with LLM non-determinism

- Record the exact model name and version, and the **date**. Vendor behavior changes without notice.
- Run each model-dependent trial once and read its transcript ("Few runs, read closely"). Guardrails are the exception: a guardrail that must never fail is tested on several attempts, and one failure refutes it.
- Prefer **deterministic graders** (scripts, assertions, canary detection) over LLM judges. If an LLM judge is unavoidable, calibrate it against human labels and report the agreement.

## Reproducibility

- Pin tool versions, with checksums for downloaded binaries and digests for container images.
- Use synthetic fixtures only, committed inside the experiment's directory. Agent instruction files in a fixture use inert names (e.g. `AGENTS.md.fixture`).
- Raw transcripts and logs stay in the private companion repository. Public results carry summaries and anonymized excerpts.
- State the factory commit that ran the experiment.

## Reporting

- **Negative and inconclusive results are published with the same prominence as positive ones.**
- Facts about vendors and tools cite a line in [knowledge/sources.md](knowledge/sources.md), whose `checked` date says when it was last confirmed.
- Costs are reported in tokens and USD where applicable.
- When a result changes a level's factory profile, the profile in `project/knowledge/levels.md` is updated in a separate PR that links to the result.

## Threats to validity we expect throughout

- **Single maintainer** (until L4): one person designs, runs and judges. Mitigations are pre-registered criteria, deterministic graders, and outside replication.
- **The factory under test runs this repository.** Experiments about the self-improvement loop must not be judged by that same loop (see [publication-policy.md](../factory/publication-policy.md) and [factory/README.md](../factory/README.md)).
- **Vendor drift.** Results are true as of their date.
- **Synthetic fixtures** may not reproduce every property of real projects.
