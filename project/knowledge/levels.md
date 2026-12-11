# Capability Levels

A **capability level** is the set of resources available to a factory. It decides what can be tested, what a factory can enforce, and which factory configuration (profile) works best. This project climbs one level at a time, and a human decides when ([../goals-and-constraints.md](../goals-and-constraints.md), C1). **Current level: L1.**

Levels are ordered roughly by how hard they are to obtain, but they are not strictly linear. Experiments therefore declare the exact **resource tags** they need, not just a level.

| Level | Adds | What it makes testable | What it can't test | Resource tags |
|---|---|---|---|---|
| **L0 Local** | One machine: git, local tools, Docker, agent CLIs used locally | Git hooks and leak guards; promotion tooling against local remotes; PR-class classifiers; how agents layer and obey instruction files; prompt-injection resistance of a local LLM check; repository layouts; improvement-loop mechanics | Anything a code host or CI enforces | `local`, `agent-cli` |
| **L1 Single GitHub owner** | One account, repositories, same-repo PRs, issues, repo settings needing no extra token scopes; **no CI** | Live public↔private sync and promotion with real remotes; human-reviewed promotion PRs; rulesets and CODEOWNERS as far as one person can observe them | CI behavior, forks, independent review | `gh-owner` |
| **L2 CI** | The ability to add CI workflows (on GitHub, the `workflow` token scope) | A PR-class gate in CI; a PR rewriting its own workflow; required-check spoofing; trigger defaults; workflow linters against real attacks | Fork-only behavior; checks pinned to a dedicated app; org policy | `gh-actions` |
| **L3 Owner extras** | Any of: a GitHub App, a free organization, an LLM API key with a spending cap | Required checks pinned to a dedicated app; org-level required workflows pinned by commit; AI checks in CI with safe outputs; injection tests in CI | Anything needing a second person | `gh-app`, `gh-org`, `llm-budget` |
| **L4 Second identity** | A second, independent person | Real fork PRs (secrets withheld, first-time approvals); review and code-owner approval by someone other than the author; fork-skip behavior of vendor actions | Paid or enterprise features | `second-identity` |
| **L5 Paid / foundation** | Paid plans or a real foundation organization | Org-wide and enterprise controls, e.g. push protection with custom patterns, rulesets across many repositories; a real deployment under foundation governance | — | `paid-plan`, `external-org` |

## How to tell which resources you have

| Resource tag | Check |
|---|---|
| `local` | `git --version` and the tools pinned in each experiment's README |
| `agent-cli` | The agent CLI named by the experiment runs headless (e.g. `claude -p`, `codex exec`) |
| `gh-owner` | `gh auth status` shows an account with `repo` scope, and you can create branches and PRs in a repo you own |
| `gh-actions` | `gh auth status` lists the `workflow` scope, or you can commit to `.github/workflows/` through the web UI |
| `gh-app` | You own a GitHub App installed on the target repo; its private key is stored outside any repository |
| `gh-org` | You own an organization (`gh api user/orgs`) |
| `llm-budget` | An API key with a spending cap, stored as a CI secret, never in a repository |
| `second-identity` | A second, independent person or account who can fork and open PRs |
| `paid-plan`, `external-org` | Stated per experiment |

## Recommended factory profile per level

A profile lists the guides (instructions, skills) and sensors (checks, hooks, gates), and *where* each sensor runs. Profiles are hypotheses until experiments conclude. A pattern that only works at a higher level is listed as unavailable at the lower one, with the best substitute.

**L0 (hypothesis).** Guides: a short `AGENTS.md` map. Sensors: pre-commit/pre-push hooks for PR class, reserved paths and canaries; deterministic experiment graders. Gate: human review only. *Limitation:* every sensor runs on a machine the committer controls, so L0 can detect and deter but not enforce.

**L1 (hypothesis; this repository's current profile is in [factory/README.md](../../factory/README.md)).** L0, plus a disabled push URL for the public remote in private clones, and human review and merge of every public PR. *Limitation:* the server enforces nothing automatically; the only server-side control is that the owner merges.

**L2 (expected).** The PR-class gate and reserved-path check move into CI; workflow linting.

**L3 (expected).** An external **trust root**: a small gate whose definition PRs can't modify, loading check definitions from the default branch.

**L4, L5.** Not yet defined.

Results per level are recorded in the experiments that produced them; each `experiment.yaml` lists the levels it runs at, and the [plan](../plan.md) groups future experiments by the resource they need.
