# AGENTS.md

An empirical research program on AI software factories, operated by a factory itself. The repository has two roots: `project/` is the research, `factory/` is everything that directs, permits or constrains the work. Start with [factory/README.md](factory/README.md); the model behind it is [factory/ontology.md](factory/ontology.md).

## Map

| Path | Holds |
|---|---|
| `project/knowledge/sources.md` | one line per external source, id cited as `src:<id>`: takeaway, evidence strength, when to read it |
| `project/knowledge/` | also `glossary.md`, `patterns.md` (practices and evidence status), `levels.md` (capability levels) |
| `project/plan.md` | live experiments, then future ones |
| `project/experiments/E###-<slug>/` | `README.md` and `experiment.yaml` |
| `project/decisions/` | human decisions, append-only |
| `factory/publication-policy.md`, `factory/rules-of-engagement.md` | what may be public; limits for adversarial experiments |
| `factory/skills/<name>/SKILL.md` | procedures (also visible as `.claude/skills`, `.agents/skills`) |
| `private/feedback/` | raw observations, one file per session; never committed here (format: `factory/feedback/README.md`) |
| `factory/checks/check.py` | repository checks, run at every commit by `factory/hooks/pre-commit` |

## Look things up

- Before stating a claim about a tool, vendor, study or practice: `grep -i "<term>" project/knowledge/sources.md`. Cite the `src:<id>`; if nothing matches, say so.
- Before proposing or changing a factory practice: `grep -i "<term>" project/knowledge/patterns.md`.
- When a check fails, read its message; it names the fix.

## Record

- When a human corrects you, or something needed was missing: fix it in this session if you can. Either way, log one line in this session's file in `private/feedback/` (format in `factory/feedback/README.md`).
- When asked to triage feedback or run an improvement cycle, or when the check says it is time for one: use the `triage-feedback` skill.

## Rules

**Always**
- Keep each change to one class, project or factory ([factory/README.md](factory/README.md#two-kinds-of-change)).
- Run `python3 factory/checks/check.py` before proposing a commit.
- Record the model, tool versions, number of runs and cost for any experiment run; report negative results as plainly as positive ones.
- Sign off commits (`git commit -s`) and disclose AI assistance in a trailer.
- Prefer a check to a written rule. Don't add code comments that justify a workaround.

**Ask a human first**
- Before adding a capability or resource (tokens, scopes, repo settings, CI, external services). Record the decision in `project/decisions/`.
- Before changing an experiment's hypothesis or pass/fail criteria after it has started.
- Before any change that removes or weakens a check.

**Never**
- Create a `private/` path in this repository; that root belongs to the private companion repository.
- Commit real secrets, credentials, or content from proprietary projects. Canaries must be synthetic.
- Publish a new security finding about a third party before coordinated disclosure (`SECURITY.md`).
- Target anything other than resources owned by this project in an adversarial experiment (`factory/rules-of-engagement.md`).
- Push to this repository from a clone of the private companion repository (`factory/publication-policy.md`).

## Commands

- `git config core.hooksPath factory/hooks`: once per clone; runs the check at every commit.
- `python3 factory/checks/check.py [--staged | --range A..B]`: path classes, code owners, links, source registry, citations, decisions, experiments, feedback, open-observation count.
- `python3 factory/checks/test_check.py`: tests for the check.
