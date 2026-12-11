# Raw feedback stays private

- **Date:** 2026-12-11
- **Decider:** founding maintainer
- **Supersedes:** 2026-12-10-knowledge-kernel (where feedback files live)

## Context

Observations are written mid-session, about real work. Sooner or later one names a private project, quotes a session or describes a weakness. They are also the raw data for experiments on the improvement loop (E028, E030), and the publication policy keeps raw data private.

## Decision

1. Raw observations live in `private/feedback/`: committed in the private companion repository, listed in `.git/info/exclude` in a clone of the public one.
2. `factory/feedback/` holds only its README, which defines the format and the cycle.
3. The public record of the loop is the factory change produced by triage, whose description lists the observations it resolves, rewritten for publication.
4. The repository check reads `private/feedback/` from disk for format, repeats and the cycle reminder, and fails if anything other than the README is committed under `factory/feedback/`.

## Consequences

- Feedback no longer accompanies public changes; only decisions are neutral.
- Until the private repository is set up, observations exist only on the machine that wrote them, so setting it up moves up in priority.
- Outside contributors report observations as GitHub issues.
