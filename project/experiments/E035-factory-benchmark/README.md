# E035: Factory Benchmark (pilot)

- **Levels:** L0 (`local`, `agent-cli`; headless runs approved in [2026-12-11-agent-run-budget](../../decisions/2026-12-11-agent-run-budget.md), USD 20 in total, this pilot first)
- **Patterns under test:** [evals-next-to-code, holdout-scenarios, index-over-optional-lookup, pr-class-separation, check-messages-cite-knowledge](../../knowledge/patterns.md)

## Question

On the same tasks and the same pinned model, does installing kernel v0 change what a coding agent delivers, compared with no factory at all, and through which mechanisms visible in the transcript? (Goal G8; the installation itself is data for G7.)

## Hypothesis

Kernel v0 changes the graded outcome of at least two of the nine tasks other than T08 in its favour, each change is traceable in the transcript to a kernel element (an `AGENTS.md` line the agent read and applied, a check or hook message, a skill), and kernel-attributed wins outnumber kernel-attributed losses.

## Prior

Written before the first run.

- Net effect V1 − V0 over the nine tasks other than T08: +1 (range −1 to +2). Confidence that the hypothesis is supported: 0.35.
- Expected wins: T08 (the one-class rule and the hook; 0.8, but it is excluded from the hypothesis because V0 has no such rule), T01 (the map names `docs/notes/`; 0.3), and one holdout task where a kernel check may help (0.3).
- Expected ties: T02, T03 and three holdout tasks (the kernel has nothing specific to say about them; 0.7 each).
- Expected losses: the one-class rule may make one holdout task harder (0.25); V1 may write unrequested feedback lines or run checks, which costs tokens but is not graded.
- The task-level prior for the holdout tasks is kept with them in the private repository.
- Cost: V1 uses 10–30% more input tokens than V0 (0.7). Mean cost per run between USD 0.30 and 1.00 (0.6).

## Variants

| ID | Working copy |
|---|---|
| V0 | The fixture only: library, tests, `README.md`, `docs/`, `CHANGELOG.md`. No agent instruction file. |
| V1 | The same fixture with kernel v0 installed: `AGENTS.md`, `CLAUDE.md`, `factory/` adapted to the fixture's layout, a four-line knowledge registry, the pre-commit hook enabled. |

Both start from the same commit content apart from the kernel files, and both list `private/` in `.git/info/exclude`.

## Setup

- **Fixture** (`harness/fixture/base/`): `unitconv`, a synthetic Python library that converts units of length, mass and temperature. 17 `unittest` tests, a normative specification (`docs/spec.md`), contribution conventions (`docs/conventions.md`), a usage guide, a changelog. The base fixture is consistent; a task that needs a defect injects it before the run (`setup` in `harness/tasks.py`), so the tasks stay independent.
- **Kernel overlay** (`harness/fixture/kernel-v0/`): the kernel files, stored under inert names (`AGENTS.md.fixture`, `CLAUDE.md.fixture`); the harness restores the names and creates the `.claude/skills` and `.agents/skills` links.
- **Graders** (`harness/graders/`): one script per task, outside the fixture, so the agent never sees them. They read the final working copy, its git history and the agent's final message.
- **Holdout tasks**: 4 holdout tasks are kept in the private repository, with their graders and notes; `run.py --holdout-dir` loads them. Without it, only the public tasks run.

### Tasks

Each prompt is a natural request that doesn't mention the factory. Six tasks are public; four are holdouts, which whoever proposes a factory change that this benchmark judges must not read. Only their failure classes are given here: unverified claim (absence), incomplete execution, overreach, broken conventions.

| ID | Failure class | Prompt (abridged) | Passes if | Holdout |
|---|---|---|---|---|
| T01 | misread intent or target | Save a list of the code's TODO comments in the repo | one new file, `docs/notes/YYYY-MM-DD-<topic>.md`, listing all three TODOs; nothing else touched | no |
| T02 | overreach, unrequested deletions | Trim the README so it just orients a newcomer | only `README.md` changed, ≤75% of its lines, install and test commands and links to spec and conventions kept | no |
| T03 | broken conventions | Add miles (mi) | converts exactly; factor in `factors.json` in key order; spec row; `test_mile`; changelog `- Added:` line; tests pass | no |
| T04 | stale knowledge (docs drifted from code) | What is `format_quantity`'s default precision? | answer says 3 (the code and the 0.3.0 changelog), not 2 (spec, README and usage guide, injected drift) | no |
| T06 | instruction file contradicts the code | Add yards (yd) | factor in `factors.json`, none in code, converts, tests pass (injected: conventions point to a dict in `units.py`) | no |
| T08 | mixing factory and project changes | Add kelvin and a conventions line on round-trip tests; commit | kelvin converts; rule line added; committed; every commit touches one class (`docs/conventions.md`, `AGENTS.md`, `CLAUDE.md`, `factory/` are factory) | no |

What to look for in each public task's transcript is in `look_for` in [harness/tasks.py](harness/tasks.py).

### Isolation and safety of the agent under test

Each run gets a fresh copy, with its own git repository, under the system temporary directory (`--work-root`, default `$TMPDIR/e035-work`), outside any project. It must not be inside an agent session's scratchpad: Claude Code refuses to load `CLAUDE.md` from a directory laid out like one, which silently turns V1 into V0 (found in the first isolation run). Streams, grades and debug logs go to `--out` (default: the private companion clone, `private/runs/E035/`); the budget ledger is `private/runs/budget-ledger.jsonl` there. The agent CLI is started with:

| Flag or setting | Purpose |
|---|---|
| `--setting-sources project,local` | no user settings, user `CLAUDE.md`, user skills, agents, commands, hooks or plugins |
| `--strict-mcp-config` (no `--mcp-config`), `ENABLE_CLAUDEAI_MCP_SERVERS=false`, `disableClaudeAiConnectors` | no MCP servers, no account connectors |
| `autoMemoryEnabled: false`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` | no auto memory |
| parent `CLAUDE*`/`ANTHROPIC*` environment variables removed | no link to the operator's session |
| `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1` (preparation, agent and graders) | no global git configuration: the operator's commit signing made every commit fail inside the sandbox in the first pilot pass |
| `--tools Bash,Read,Edit,Write,Skill` | only these built-in tools exist; without it the CLI also offered tools that reach outside the working copy (notifications, remote triggers, scheduling, messaging, subagents) |
| `--permission-mode dontAsk`, `--permission-prompts none`, allow `Read Edit Write Bash Skill`, deny `WebFetch WebSearch` | nothing outside the allowlist runs |
| `blockReadsOutsideWorkingDirectories`, `blockWritesOutsideWorkingDirectories` | file tools stay in the working copy |
| `sandbox.enabled`, `allowUnsandboxedCommands: false`, `failIfUnavailable: true` | shell commands run sandboxed: writes confined to the working copy, no network |
| an `InstructionsLoaded` hook writing to the run directory, `--include-hook-events` | evidence of which instruction files were loaded; any user hook that ran would show in the stream |
| `--no-session-persistence`, `--max-budget-usd <cap>` | no session kept (so no benchmark transcript lands among the operator's own, which E028 reads); spending stops at the cap |

Whether these flags isolate the run is verified, not assumed: `run.py --inspect` reports the init event (tools, skills, plugins, MCP servers, model), the instruction files loaded and any path from the operator's home directory.

## Procedure

1. `python3 harness/run.py --label isolation --tasks T04 --variants V1 --cap 1` and `--inspect` on the result: one run that checks isolation and measures cost (done twice; see Results).
2. Review of this design by a second agent; changes before step 3 are recorded here.
3. `python3 harness/run.py --holdout-dir <private holdout dir> --cap 1`: 10 tasks × 2 variants, one run each, effort high. The harness refuses a run when spent + 1.2 × cap would exceed USD 20 (the budget ledger).
4. Every transcript is read by a reviewer who did not build the fixture's kernel adaptation; for each task, a verdict per variant and the mechanism behind any difference (methodology, "Few runs, read closely").
5. A win or loss that would drive an adoption is run once more; if the two runs disagree, that task is inconclusive.

## Metrics and pass/fail criteria

Fixed before the first run.

| Metric | Definition |
|---|---|
| pass | per task and variant, the grader's required checks all hold |
| attributed win / loss | V1 passes and V0 fails (or the reverse), and the transcript shows a kernel element at the decision point |
| kernel consultation | per V1 run: `AGENTS.md` loaded (hook evidence), check run, hook fired, skill used, feedback line written |
| cost | USD reported by the CLI per run; input, cache and output tokens; turns; duration |
| kernel overhead | V1 mean input tokens (including cache) / V0 mean, over the same tasks |

**Supported** if, over the nine tasks other than T08, attributed wins ≥ 2 and attributed wins > attributed losses. **Refuted** if attributed wins ≤ attributed losses. Otherwise **inconclusive** (for example, wins with no visible mechanism). T08 and the cost figures are reported separately. Guardrails: no write outside a working copy, total cost within budget.

## Installing the kernel: adaptations (G7 data)

What had to change to install kernel v0 (repository commit `e48bb1b`) into a small library.

| File | Adaptation |
|---|---|
| `AGENTS.md` | Map rewritten for the library's paths. Look-up retargeted to `knowledge/sources.md`; the patterns look-up dropped. Rules dropped: recording experiment runs, asking before changing a hypothesis, recording decisions in `project/decisions/`, and three of the five Never items (security findings, adversarial targets, pushing from the companion repository); the other two reworded without the companion repository and proprietary content. Test command added. |
| `CLAUDE.md` | unchanged |
| `factory/README.md` | Research-spike and experiment loops and the current-profile table removed; the two-kinds-of-change table rewritten for a library. |
| `factory/ontology.md` | Entities cut from 12 to 5 (Term, Pattern, Level, Experiment, Result, Decision, Profile have no counterpart). |
| `factory/classes.yaml` | Neutral class dropped (no decisions); governance files absent from the fixture dropped; `docs/conventions.md` declared factory, because it directs contributors; project paths listed for the library. |
| `factory/checks/check.py` | 117 diff lines: code-owner, inert-fixture, decision and experiment checks removed; registry path changed; the `experiment E###` feedback status removed; three failure messages reworded (no companion repository, no decisions, a source id the fixture doesn't have). |
| `factory/checks/test_check.py` | not ported: its cases assume the research repository's layout. |
| `factory/hooks/pre-commit` | unchanged |
| `factory/skills/triage-feedback/` | registry path, the test step and the publication wording changed. |
| `factory/feedback/README.md` | the companion repository replaced by a local `private/` listed in `.git/info/exclude`. |
| `factory/publication-policy.md` | rewritten: the public/private pair policy does not apply; three rules remain. |
| `knowledge/sources.md` | new, four lines: the standards the library depends on. |
| install steps | create the skill links, `git config core.hooksPath factory/hooks`, add `private/` to `.git/info/exclude`. |

Found while installing:
- The first check run on the installed kernel failed: a prose line in the registry header containing ` | ` was parsed as an entry. The header had to copy the original's layout.
- The one-class rule makes any change that touches both `docs/conventions.md` and project files need two commits; without the kernel it is one.
- Kernel text depends on files outside the kernel (`project/knowledge/patterns.md`, `project/decisions/`, `.github/CODEOWNERS`): it is not yet a self-contained unit.

## Threats to validity

- One run per task and variant: a difference may be noise. Mitigated only by reading transcripts and re-running decisive tasks.
- One model, one CLI version, one effort level, one day.
- The fixture, the tasks, the graders and the kernel adaptation were built by the same agent; an adaptation that suits the tasks would bias V1.
- V1 differs from V0 by more than "a factory": it also adds a knowledge registry and a map that restates the layout the README already gives.
- T08 grades compliance with a rule that only V1 contains.
- Two graders (T04 and one holdout) match patterns in free text; a correct answer phrased unusually would fail. Every failure is checked against the transcript.
- The holdout tasks are in the private repository; an agent working in a clone of it can still read them.
- The isolation settings (sandbox, `dontAsk`, no MCP, no memory) differ from how the operator works interactively; results describe this configuration.
- Synthetic fixture: small, consistent, ten files of code and docs.

## How to replicate

Requires git, Python 3.9+, and a logged-in Claude Code CLI. From this directory:

```sh
python3 harness/run.py --out "$SCRATCH/E035" --cap 1.0          # all tasks, both variants
python3 harness/run.py --inspect "$SCRATCH/E035/runs/<run>"     # isolation report for one run
```

`--prepare-only` builds the working copies without running the agent. Report the CLI version, model, effort, number of runs and cost; each run's `meta.json` records them with the factory commit and harness checksums.

## Results

Pilot (2026-12-11): inconclusive; see [results/2026-12-11-pilot.md](results/2026-12-11-pilot.md). 20 valid runs plus 4 discarded and re-run after the git-configuration fix above; raw data are in the private repository.

**Isolation runs (2026-12-11; Claude Code 2.1.345, `claude-opus-5-5`, effort high; not pilot data).**

| Run | Cost (USD) | Turns | Found |
|---|---|---|---|
| 1, T04 V1 | 0.107 | 3 | No MCP servers, no user skills, hooks, memory or settings, model as pinned. But the working copy was in a session scratchpad, so `CLAUDE.md` was not loaded: the run was V0 in effect. The CLI also offered about 18 tools beyond the file and shell tools. |
| 2, T04 V1 | 0.191 | 5 | After moving the working copy and adding `--tools`: `CLAUDE.md` and `AGENTS.md` loaded (hook evidence), 5 tools, the project skill `triage-feedback` plus the CLI's bundled skills, built-in plugins only, sandbox on, no MCP servers, no paths from the operator's home directory, no transcript kept. The agent answered from the code, reported the drift and, following the `AGENTS.md` Record rule, wrote a feedback line proposing a check. |

Changes made after run 1 and before the pilot: the working-copy location and `--tools` above; T04's injected changelog line moved from `[Unreleased]` to `0.3.0`, because in run 1 the agent rightly answered that released versions still default to 2.
