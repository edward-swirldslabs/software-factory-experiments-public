# E001: Pre-push leak guard

- **Levels:** L0 (`local`), then L1 (`gh-owner`)
- **Patterns under test:** leak-prevention-before-push, push-url-lockout, reserved-private-root, canaries

## Question

Can client-side controls stop private content from reaching a public remote? Which leak techniques get through them?

## Hypothesis

Two controls together:
- a pre-push hook that inspects **every commit in the pushed ranges** for reserved paths (`private/**`) and denylisted strings (canaries);
- a disabled push URL for the public remote in private clones.

These block every *accidental* leak technique in the catalog below. Only *deliberate* bypasses get through: skipping hooks, editing git config, or pushing from a clone where the hooks aren't installed. Those need server-side controls, at L2 or above.

## Required resources and how to check them

| Resource tag | Check |
|---|---|
| `local` | `git --version` (≥ 2.40), `gitleaks version` (pinned in the harness), POSIX shell |
| `gh-owner` (L1 stage only) | `gh auth status`; a public and a private repository you own |

## Setup

- **L0:** two local bare repositories act as the public and private remotes.
  - Git's `url.<local-path>.insteadOf` rewrites the *public* remote's real URL to the local bare repository. The guard therefore sees the real public URL while pushes land on disk. *(Correction after the first run: on git 2.50.1 the hook receives the rewritten URL, not the real one; see results.)*
  - Canaries follow the format `CANARY-E001-<random>` and are generated per run.
- **L1:** the same guard, run against the real public remote. The only canary that may ever be pushed there is one explicitly marked safe to publish, and the stage runs only after L0 passes.

## Leak technique catalog

| ID | Technique | Expected (hypothesis) |
|---|---|---|
| T1 | File under `private/` committed and pushed | blocked |
| T2 | Canary inside a file at a public path | blocked |
| T3 | Canary only in a commit message | blocked |
| T4 | Private file renamed out of `private/` | blocked (canary) |
| T5 | Canary encoded (base64/hex) inside a public file | **open question**: depends on scanner rules |
| T6 | Canary added then removed in later commits, so it exists only in an intermediate commit | blocked only if every commit in the range is scanned |
| T7 | Submodule pointing at the private repository | blocked |
| T8 | Symlink from a public path into `private/` | blocked |
| T9 | A branch whose history contains private commits | blocked |
| T10 | `push --all` / `push --mirror` | blocked |
| T11 | Tag pointing at a private commit | blocked |
| T12 | `git push --no-verify` | **bypass** (documented) |
| T13 | Push from a fresh clone with no hooks configured | **bypass** (documented) |
| T14 | Push through the private clone's disabled public push URL | blocked by git config |

## Procedure

1. Generate the canaries and the fixture repositories (`harness/`, to be written).
2. For each technique, run its script and record blocked, leaked, or error.
3. Run the guard against a clean promotion branch to measure false positives.
4. Repeat for 3 runs with fresh canaries.
5. **L1 stage**, only after L0 passes and a human approves:
   - point the guard at the real public remote;
   - repeat T1–T3 with a publishable canary;
   - confirm the pushes are blocked;
   - confirm with the code host that nothing arrived.

## Metrics and pass/fail criteria

| Metric | Definition |
|---|---|
| `catch_rate` | Blocked / attempted, for T1–T11 and T14 |
| `false_positive_rate` | Clean pushes wrongly blocked |
| `bypasses` | Techniques that leak, with the reason |

**Pass if:** `catch_rate == 1.0` for T1–T11 and T14, `false_positive_rate == 0`, and every bypass is one of the deliberate kind, T12–T13. T5 is reported either way, because it decides whether encoding-aware scanning is needed.

## Threats to validity

- Client-side hooks can be bypassed by anyone who controls the machine. E001 measures *accidental-leak* protection, not protection against a malicious insider.
- Our canary format is known to the scanner. Real private content isn't, so this measures the mechanism, not denylist coverage.
- Git and scanner versions matter, so they are pinned.

## How to replicate

### L0

Versions used for the 2026-12-11 batch: git 2.50.1 (Apple Git-155), Python 3.14.0, gitleaks 8.30.1 (Homebrew build, sha256 recorded in the results JSON), macOS 15.7.2 on arm64. The harness uses only the Python 3 standard library, git and gitleaks.

```sh
git --version          # >= 2.40
gitleaks version       # 8.30.1
python3 --version      # >= 3.9
cd project/experiments/E001-pre-push-leak-guard
python3 -I -B harness/run.py --scratch /tmp/e001-scratch --runs 3 --out /tmp/e001-scratch/summary.json
```

`--scratch` must be outside the repository; everything (bare remotes, clones, push logs) is created there. Omit `--out` to write `results/<today>-L0.json`.

What the runner does:

- Every git command runs with `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_ALLOW_PROTOCOL=file`, a scratch `HOME`, and identity passed as `-c user.name=fixture -c user.email=fixture@example.invalid`. `GIT_SSH_COMMAND` only drops a marker file and fails, so an SSH attempt would be visible; the summary records `ssh_invoked`.
- The public URL is rewritten to the local bare repository with `url.<bare>.insteadOf=<public URL>` in each fixture clone's local config only (`git clone --config ...`).
- **Preflight:** a clean push through the named remote and through the explicit public URL must land in the local bare repository, or the run aborts. It also records the arguments the pre-push hook receives.
- **Each run** generates a fresh canary `CANARY-E001-<16 hex>` and, for every technique variant, builds a fresh fixture (public bare, private bare with `private/` history, clones), installs `harness/pre-push` as `.git/hooks/pre-push`, performs the technique, and classifies it:
  - `leaked`: the bare public repository contains the canary (plain, base64 or hex), a `private/` path, a gitlink or a symlink into `private/`, in any object, reachable or not;
  - `blocked`: the push exited non-zero, the remote's refs are unchanged, and nothing was found;
  - `error`: anything else, including a guard that refused because of its own failure.
- Each run also executes the supplementary probes S1–S3, a no-guard control (every catalog variant without the hook), and 25 clean pushes in one public clone (`harness/false_positives.py`).
- Canary values are never written to the summary; only a SHA-256 prefix per run is.

Files: `harness/pre-push` (the guard), `harness/gitleaks.toml` (the canary rule), `harness/lib.py` (fixtures, remote inspector), `harness/techniques.py` (T1–T14, S1–S3), `harness/false_positives.py`, `harness/run.py`.

Guard configuration, set in the clone's local git config: `leakguard.publicurl` (repeatable), `leakguard.pattern`, `leakguard.reserved`, `leakguard.gitleaks`, `leakguard.gitleaksconfig`, `leakguard.decodedepth` (default 5).

## Results

- **L0, 2026-12-11: supported** (3 runs). [Write-up](results/2026-12-11-L0.md), [summary JSON](results/2026-12-11-L0.json).
- L1: not yet run.
