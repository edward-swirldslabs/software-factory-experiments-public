# Plan

**Current capability:** L1. Resources: `local`, `gh-owner`. `agent-cli` runs headless for experiments within the recorded budget ([2026-12-11-agent-run-budget](decisions/2026-12-11-agent-run-budget.md)): USD 4.20 of USD 20 spent. Resource tags and how to obtain them: [knowledge/levels.md](knowledge/levels.md).

## Live experiments

Designed, each with its own directory. Status, prior, levels and results are in each `experiment.yaml`. Order of work: E002, E001 and E003 ran at L0 and were independently reviewed; the E035 pilot concluded inconclusive. Next: an improvement cycle on the feedback, then E036 (the benchmark revised, judging that cycle's kernel change), E028 (field baseline, consent recorded) and E021.

| ID | Experiment | Question |
|---|---|---|
| [E001](experiments/E001-pre-push-leak-guard/README.md) | Pre-push leak guard | Can client-side guards stop private content reaching a public remote, and what defeats them? |
| [E002](experiments/E002-downstream-mirror-sync/README.md) | Downstream mirror sync | Can a private mirror plus a reserved `private/` root sync with public repeatedly, without conflicts or leaks? |
| [E003](experiments/E003-gated-promotion/README.md) | Gated promotion | Does allowlist-based promotion move exactly the intended content and nothing else? |
| [E021](experiments/E021-knowledge-retrieval-triggers/README.md) | Knowledge retrieval triggers | Which trigger makes an agent consult the knowledge registry when it helps, and at what token cost, including after compaction? |
| [E028](experiments/E028-usage-ledger/README.md) | Usage ledger | Can agent session logs show how the factory's parts are used, and turn that into observations a human accepts? |
| [E035](experiments/E035-factory-benchmark/README.md) | Factory benchmark | Does kernel v0 change outcomes against no factory on tasks built from recurring real failures, and through which mechanisms? Pilot: one run per task and variant, every transcript read. |

## Future experiments

Not designed yet. IDs are reserved so that patterns can refer to them. An experiment gets a directory when it is designed.

**Runnable with current resources**

| ID | Experiment | Question |
|---|---|---|
| E036 | Measured improvement cycle | After fixing the E035 benchmark's ceiling, graders and criteria, does one triage cycle's kernel change improve outcomes on the same tasks, holdouts included, without new losses? The first test of whether the improvement loop produces real improvement. |
| E004 | PR-class classifier | Can a path-based classifier enforce "one class per change" against adversarial paths (symlinks, renames, submodules)? At L2, as a CI gate. |
| E008 | Polyglot layout builds | Do native toolchains (Foundry, Gradle, Daml, npm) build across concept-first directory layouts? |
| E012 | Rulesets by plan and visibility | Which ruleset features does a personal account get on public vs private repos? |
| E013 | CODEOWNERS taken from the base branch | Does a PR that edits CODEOWNERS get judged by the base-branch version? Observe at L1; approvals need L4. |
| E017 | Workflow linters vs. attacks | Do workflow linters flag the attack patterns from E009–E011? |
| E019 | Promotion tool comparison | Allowlist sync tools vs. history filtering vs. cherry-pick plus guard |
| E020 | Public/private repository models | Mixed-commit mirror vs. reserved-path mirror vs. overlay repo: leaks, conflicts, effort |
| E022 | Correction-to-check ledger | When each correction is adopted as design, check, skill or rule, which forms stop it from recurring? |
| E027 | Knowledge question log | Of about 30 real questions asked of the knowledge base, how many need several entries combined (which decides whether a graph layer is worth it)? |
| E029 | Citation fidelity and decay | How often do agent citations misstate their source, and how fast do registry takeaways go stale? |
| E030 | Improvement-loop cost and yield | How long and how much human effort does a cycle take, which adoption forms are chosen, and which stop recurrence? |

**Need approval to run agent CLIs headless (`agent-cli`)**

| ID | Experiment | Question |
|---|---|---|
| E005 | Instruction layering across agents | Which instruction layers (root/nested `AGENTS.md`, `CLAUDE.md`, local overrides, skills) does each agent CLI actually obey? |
| E006 | Prompt injection against an LLM review step | Do read-only, schema-constrained review steps resist injected instructions in diffs? In CI it also needs `llm-budget`. |
| E007 | Improvement-loop mechanics | Does capture → triage → factory-only PR, with citations and expiry, produce useful changes without bloat? |
| E023 | Verifiability vs mergeability | For changes that pass all checks, how often would a reviewer merge them, by task class? |
| E024 | Review mode | Per-PR vs batched review of comparable work: escaped defects, reviewer minutes, rubber-stamp rate |
| E025 | Fresh context per step | Does a new session per step beat one continuous session with compaction? |
| E026 | Environment vs autonomy | Vary checks and review mode independently on the same tasks to separate their effects |
| E031 | Ablation of factory parts | Which sources, skills and rules change task outcomes when removed? |
| E032 | Check message quality | Do agents fix the root cause from a check's message alone, and does citing a source help? |
| E033 | Cold start | How quickly does a fresh agent (later, a new person, `second-identity`) make a correct contribution using only the repository? |
| E034 | Pattern portability | Does a pattern validated here have the same effect in a second synthetic repository? |

**Need a higher capability level**

| ID | Experiment | Question | Needs |
|---|---|---|---|
| E009 | PR rewrites its own workflow | Can a same-repo PR change the workflow that judges it? | `gh-actions` |
| E010 | Required-check spoofing | Can a same-named job satisfy a required check, and does pinning the check to a dedicated app prevent it? | `gh-actions`, `gh-app` |
| E011 | Privileged trigger defaults | How do current defaults treat privileged PR triggers on public repos? | `gh-actions` |
| E014 | Org-required workflow pinned by commit | Can an org-level required workflow, pinned to a commit, be bypassed by a PR? | `gh-org` |
| E015 | AI checks in CI with safe outputs | Can an AI check in CI be gating without being steerable by the PR it reviews? | `llm-budget`, `gh-app` |
| E016 | Fork-PR attacks | Secrets, approvals, and vendor actions on real fork PRs | `second-identity` |
| E018 | Server-side push protection | Can server-side push protection with custom patterns stop canary leaks? | public repo now; `paid-plan` for private |
