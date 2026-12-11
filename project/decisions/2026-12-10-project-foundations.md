# Project foundations

- **Date:** 2026-12-10
- **Decider:** founding maintainer

## Context

We want an open, empirical knowledge base about AI software factories. The research is to be carried out by a factory that improves itself (dog-fooding), and capability is to grow only as a human decides.

## Decision

1. **Two repositories.** The public one holds documentation, designs, harnesses, fixtures and promoted results. The private one is the execution environment: a downstream mirror of public plus a reserved `private/` root.
2. **One license: Apache-2.0 for everything** (code, documentation, data), to avoid mixing licenses.
3. **Organize by capability level (L0–L5).** Each level documents what it can test, its results, and its tuned factory profile.
4. **Stable experiment IDs** (`E###`). An experiment re-run at a higher level keeps its ID and directory, and level READMEs index into experiments.
5. **The factory's brains live in the public repository** (`AGENTS.md`, `factory/`), so the factory itself is published and reproducible. Private customizations go under `private/` in the private repo.
6. **Start at L1 without extra token scopes.** No `workflow` scope, no repo deletion, no organization, no GitHub App, no API key. Experiments that need those are designed and primed but blocked.
7. **First increment:**
   - the repository skeleton;
   - the private repo set up as a downstream mirror;
   - a pre-push leak guard (E001), tested locally before it protects real pushes;
   - one end-to-end promotion from private to public (E002, E003).

   The human then picks the next experiment.

## Consequences

- No CI runs yet. All gates are local (hooks and scripts) plus human review.
- Results until L4 carry the single-maintainer limitation.
- `private/` can't be excluded with `.gitignore`, because the private repo inherits that file. Exclusion relies on the PR-class check and the pre-push guard.
- In private clones, the public remote's push URL is disabled.
