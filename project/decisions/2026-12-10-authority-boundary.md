# Authority boundary, enforced classes, plan

- **Date:** 2026-12-10
- **Decider:** founding maintainer
- **Supersedes:** 2026-12-10-knowledge-kernel (consequences on policy classes and enforcement only)

## Context

An independent review of the two-root layout found:
- the one-class rule was not enforced: range mode never ran, renames hid the source path, and a change could edit the classes that judged it;
- files that constrain agents (publication policy, rules of engagement, governance files) were project-class;
- requiring a decision for every factory change forced mixed pull requests, because decisions were project-class;
- version numbers, numbered decisions and hand-kept tables were collision points between parallel sessions;
- facts were copied across several files and the copies had already drifted.

## Decision

1. **The boundary is authority.** Anything that directs, permits or constrains agents or contributors is factory: instruction files at any depth, skills, checks, hooks, PR classes, the publication policy, the rules of engagement and the root governance files. The `governance` class is folded into `factory`. Knowledge about the field and the experiments stay in `project/`. Unclassified paths are still rejected; finer cases (for example, the methodology) will be settled from use.
2. **The factory is versioned by git commit.** No changelog or version numbers; results record the commit of `factory/` that produced them.
3. **Decisions are neutral and append-only**, named `YYYY-MM-DD-<topic>.md`. If the log fills with trivial decisions, that is handled when it happens.
4. **A project plan** (`project/plan.md`) lists the live experiments, then the future ones. Only designed experiments have directories.
5. **Enforcement by check, not prose.** A pre-commit hook runs the repository check on staged changes, with no rename detection and with classes read from the last commit. The check also covers decision immutability, registry lines deleted without archiving, CODEOWNERS coverage, instruction files inside experiments, experiment metadata, and the count of open feedback.

## Consequences

- Policy changes need code-owner review.
- A new top-level directory first needs a factory change to `factory/classes.yaml`.
- The private repository sets `git config factory.private true` so that its `private/` root passes the check; the public repository never does.
- Experiment E004 (PR-class classifier) can start from the hook and its tests.
