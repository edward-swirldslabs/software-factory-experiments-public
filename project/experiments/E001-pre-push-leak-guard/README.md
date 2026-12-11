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
  - Git's `url.<local-path>.insteadOf` rewrites the *public* remote's real URL to the local bare repository. The guard therefore sees the real public URL while pushes land on disk.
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

Harness not yet written. Instructions will appear here, with pinned versions.

## Results

None yet.
