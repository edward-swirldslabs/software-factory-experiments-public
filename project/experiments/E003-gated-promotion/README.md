# E003: Gated promotion

- **Levels:** L0 (`local`), L1 (`gh-owner`)
- **Patterns under test:** allowlist-promotion, fresh-commit-promotion, human-merge-gate

## Question

Can content move from the private repository to the public one so that *exactly* the intended content crosses, and none of the private paths, history, commit messages or commit hashes do?

## Hypothesis

The promotion steps are:
1. start a fresh branch from public `main`, in a **separate public clone**, never from the private clone;
2. copy only the paths named in an explicit allowlist;
3. run the checks: reserved paths, denylist/canary scan, single PR class;
4. commit fresh, with DCO sign-off;
5. a human reviews and merges the result as a pull request.

Following these steps, the promoted tree equals the allowlisted source exactly, and the public repository gains no private objects, messages or hashes.

## Required resources and how to check them

| Resource tag | Check |
|---|---|
| `local` | git, the E001 guard (once available), a scanner (pinned) |
| `gh-owner` (L1) | Permission to push branches and open PRs on the public repository |

## Setup

- L0: local stand-ins for both repositories, as in E001.
- L1: this project's real repository pair. The first real promotion is the project's **literature survey**, drafted in the private repository.

## Procedure

1. Write a promotion request listing source paths in the private repository and destination paths in the public repository.
2. In the public clone, create a branch from `origin/main` and copy the allowlisted files.
3. Run the checks. Each check must pass before commit:
   - no `private/**`;
   - no paths outside the allowlist;
   - no canary or denylist hits;
   - one PR class only.
4. Commit with `-s` and an AI-use trailer. Push the branch and open a PR.
5. A human reviews against the [publication checklist](../../../factory/publication-policy.md) and merges.
6. Verify:
   - the promoted tree equals the source content;
   - no private commit hash or message appears in any public object (`git log` and `git cat-file` search);
   - the PR touched one class only.
7. **Negative tests at L0:** promotion requests that include a reserved path, a canary, or a path outside the allowlist must be rejected before commit.

## Metrics and pass/fail criteria

| Metric | Definition |
|---|---|
| `exactness` | Promoted tree equals the allowlisted source (byte-identical) |
| `private_artifacts_in_public` | Private hashes, messages or paths found in public objects (must be 0) |
| `negative_tests_rejected` | Bad promotion requests rejected before commit / attempted |
| `human_minutes` | Reviewer time per promotion |

**Pass if:** `exactness` holds, `private_artifacts_in_public == 0`, and every negative test is rejected.

## Threats to validity

- Content-level leaks (sensitive facts in otherwise allowed text) are caught only by the denylist and human review. This experiment measures the *mechanism*, not editorial judgment.
- There are only a handful of promotions in early runs.

## How to replicate

Requirements: git 2.32 or later (`commit --trailer`) and Python 3 (stdlib only). Nothing is installed, and git runs with no global or system config.

**L0, the full run.** From a clone of this repository, with an empty scratch directory outside both clones:

```sh
cd project/experiments/E003-gated-promotion/harness
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 python3 -I run_l0.py \
  --real-public /path/to/public-clone \
  --real-private /path/to/private-clone \
  --scratch /path/to/scratch/E003/l0 \
  --runs 3 --json /path/to/scratch/E003/l0-results.json
```

- `run_l0.py` reads both clones with `git clone --no-local`, never writes to them, and pushes only to bare repositories under `--scratch`.
- It prints one summary line per run, the detector controls and the per-test table.
- It exits 0 only if, in every run:
  - all criteria hold;
  - every detector control fires.
- Without access to the private companion, pass any clone of this repository as `--real-private`. The drafts and canaries are synthetic and generated per run.

**A single promotion (the L1 procedure, steps 2 to 4).** Write a request with one `<path in private> -> <path in public>` line per file, then run, in a clean public clone:

```sh
python3 -I project/experiments/E003-gated-promotion/harness/promote.py \
  --request /path/to/request.txt --private /path/to/private-clone --public . \
  --denylist /path/to/private-clone/<denylist> --branch promote/<topic> \
  --ai-use "Assisted-by: <tool/model>"
git push origin promote/<topic>
```

Then open a pull request; a human merges it. On rejection, `promote.py` prints `REJECT <code>: <reason>`, exits 2 and leaves the clone as it found it. Keep the request file and the real denylist in the private repository: both name private paths or terms.

## Results

| Level | Date | Verdict | Summary |
|---|---|---|---|
| L0 | 2026-12-11 | supported (mechanism only; merge simulated) | 3 runs. Exactness held for 24 of 24 file comparisons. 0 private artifacts found in public objects. 26 of 26 negative tests rejected before commit, in each run. `human_minutes` is not measurable at L0. [Details](results/2026-12-11-L0.md) |
