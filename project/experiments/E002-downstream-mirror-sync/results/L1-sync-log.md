# E002 at L1: sync log of the real repository pair

This is a running log with one row per real sync of the private repository from public `main`. The subject is this project's own pair: `software-factory-experiments-public` and `software-factory-experiments-private`.

The L1 criterion needs at least 10 cycles. That will only be reached over time, as real public changes accumulate. Until then, this log is evidence in progress and no L1 verdict is given.

Following [publication-policy.md](../../../../factory/publication-policy.md) rule 5, private commit hashes, messages and file names are not recorded here. Only public commits, counts and outcomes are.

## How to record a sync

Run these from the private clone:

1. `git log --oneline main..upstream/main` before the merge, to count the incoming public commits.
2. `time (git fetch upstream && git merge upstream/main)`
3. `git diff --name-only upstream/main HEAD | grep -v '^private/'` must print nothing.

Then, from the public clone, check its history:

```
git log --all --oneline -- 'private/**' private
python3 -I project/experiments/E002-downstream-mirror-sync/harness/scan_history.py .
```

The first command must print nothing. The scan must report `contamination: 0`.

Finally, add one row. Count any action other than fetch, merge and the routine `git push origin main` as a manual step, and describe it.

## Log

| Cycle | Date | Public `main` merged | Incoming public commits | Private-only commits since last sync | Command | Conflicts | Manual steps | Elapsed s | Public history check | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-11 | `e48bb1b` | 1 (initial) | 1 (after init: 2 files, all under `private/`) | `git checkout -B main upstream/main` | 0 | 0 | not timed | 0 reserved paths; 0 canary values; `CANARY-` prefix only in 2 format descriptions | Initialization. Deviation, see below |
| 1 | 2026-12-11 | `9ffeb32` | 2 | 4 (feedback files, all under `private/`) | `git fetch upstream && git merge --no-edit upstream/main` | 0 | 0 | about 1 | not re-scanned | First real sync. A first attempt stopped because a feedback file was still staged after a commit the pre-commit hook had blocked; not a sync conflict. Nothing outside `private/` differs from `upstream/main` after the merge |
| 2 | 2026-12-11 | `00dfb65` | 1 | 0 (run records staged, not yet committed) | `git fetch upstream && git merge --no-edit upstream/main` | 0 | 2 | not timed | not re-scanned | Two manual steps: (1) committing private work before merging failed the link check, because a private copy of the plan linked an experiment that only arrives with the merge; (2) that blocked commit left files staged, so the merge refused until they were unstaged (second occurrence). Absolute-path symlinks in run records were removed before committing. Nothing outside `private/` differs after the merge |

### Cycle 0: initialization

**What was done.** The private `main` was created with `git checkout -B main upstream/main`. The README's procedure says `git merge upstream/main`. This is a deviation from the procedure as written.

**Effect on the result.** The claim that both give the same result on an unborn branch holds for content. The L0 probe tested both commands on fresh clones of an empty bare repository ([2026-12-11-L0.md](2026-12-11-L0.md), "Probes"):

- Both give the same `HEAD` commit, branch, index and clean tree.
- They differ in two things:
  - Branch tracking: `checkout -B` sets `branch.main.remote=upstream`, while `merge` keeps `origin`.
  - The reflog message.
- Today the real private clone tracks `origin/main` (`branch.main.remote=origin`). So the tracking difference no longer applies.
- While it applied, a bare `git push` would have targeted `upstream`. It would have failed on the disabled push URL.

**Read-only checks, 2026-12-11.** All checks ran with no fetch.

Public clone:

- `main` = `origin/main` = `e48bb1b`.
- `git log --all -- 'private/**' private` is empty.
- [scan_history.py](../harness/scan_history.py) scanned 100 objects and 1 reachable commit. It found:
  - 0 reserved paths;
  - 0 `private` entries in a root tree;
  - 0 canary values.
- The `CANARY-` prefix appears only in `factory/rules-of-engagement.md` and `project/experiments/E001-pre-push-leak-guard/README.md`. Both describe the format.

Private clone:

- `upstream/main` = `e48bb1b` is an ancestor of `main`.
- `main` = `origin/main`.
- `upstream/main..main` is 1 commit, and it touches only `private/` (2 files).
- `git diff --name-only upstream/main main` lists nothing outside `private/`.
- The `upstream` push URL is disabled.

**Limits of these checks.** They ran against the local clones as last fetched, not against the hosted repositories.
