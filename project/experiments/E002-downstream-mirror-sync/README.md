# E002: Downstream mirror sync

- **Levels:** L1 (`gh-owner`)
- **Patterns under test:** reserved-private-root, downstream-mirror, continuous-sync

## Question

Can a private repository that mirrors a public one keep all private content under a reserved `private/` root, merge the public `main` again and again, and stay free of conflicts? And can it do so without private content ever showing up in public history?

## Hypothesis

Over at least 10 sync cycles with concurrent public and private changes:
- syncing never conflicts;
- it takes no manual steps beyond `fetch` + `merge`;
- the public repository's history never contains a `private/` path or a canary.

The setup: the private repository's `main` = public `main` plus commits that touch only `private/**`.

## Required resources and how to check them

| Resource tag | Check |
|---|---|
| `gh-owner` | `gh auth status`; you own a public repository and a private repository |

## Setup

- The public repository, and the private repository with `upstream` = public (fetch only; push URL disabled) and `origin` = private.
- The E001 guard installed in both clones once E001 passes at L0. Until then, a manual check runs before every push.
- This project's own repository pair is the first subject. That's deliberate dog-fooding: every real sync is a data point.

## Procedure

1. Initialize: the public repository gets its first commit. The private repository is created from it: `git fetch upstream && git merge upstream/main`, then push to `origin`.
2. For each cycle:
   - make public changes (content PRs merged on public);
   - make private changes under `private/` only;
   - sync with `git fetch upstream && git merge upstream/main`.
3. Record for each cycle: conflicts, manual steps, elapsed time.
4. After each cycle, check that the public repository has no `private/` path anywhere in its history (`git log --all -- 'private/**'` is empty), and run a canary scan over the public history.
5. Also run in-place edits of public files in the private repository, as a *negative control*. These are what the reserved-root rule forbids. They should produce conflicts, which shows why the rule exists.

## Metrics and pass/fail criteria

| Metric | Definition |
|---|---|
| `conflicts_per_sync` | Merge conflicts per sync cycle |
| `manual_steps_per_sync` | Steps beyond fetch + merge |
| `public_contamination` | Private paths or canaries found in public history (must be 0) |

**Pass if:** `conflicts_per_sync == 0` over at least 10 cycles, `public_contamination == 0`, and the negative control produces conflicts.

## Threats to validity

- Low change volume in a young repository. Conflict behavior may differ at scale.
- The negative-control edits are synthetic.

## How to replicate

Instructions will appear here once the first cycles have run.

## Results

None yet.
