# Ontology

This repository tracks a small set of things, and a few flows turn one kind of thing into another. Every directory exists to hold one of them; [classes.yaml](classes.yaml) rejects paths that fit none.

The repository has two roots. **`project/`** holds the research: what we know and what we test. **`factory/`** holds what directs, permits or constrains the work, and what checks it ([README.md](README.md#two-kinds-of-change)).

## Entities

| Entity | What it is | Where it lives | ID |
|---|---|---|---|
| **Source** | An external reference we have read: what it claims, how strong the evidence is, when to read it | [project/knowledge/sources.md](../project/knowledge/sources.md), one line each | slug, cited as `src:<id>` |
| **Term** | A word with a fixed meaning here | [project/knowledge/glossary.md](../project/knowledge/glossary.md) | the term |
| **Pattern** | A reusable factory practice, with the strength of evidence for it | [project/knowledge/patterns.md](../project/knowledge/patterns.md) | slug |
| **Level** | A set of available resources, and the factory profile recommended for it | [project/knowledge/levels.md](../project/knowledge/levels.md) | `L0`–`L5` |
| **Experiment** | A test of one or more patterns at a capability level | listed in [project/plan.md](../project/plan.md); a directory in [project/experiments/](../project/experiments/README.md) once designed | `E###` |
| **Result** | What a run of an experiment found | inside the experiment's directory | `E###/<level>/<date>` |
| **Decision** | A recorded human choice, append-only | [project/decisions/](../project/decisions/README.md) | `YYYY-MM-DD-<topic>` |
| **Observation** | A note from working here: a correction, a gap, friction, an idea | `private/feedback/`, one file per session, one line each; format in [feedback/](feedback/README.md) | file and line |
| **Check** | A deterministic rule enforced by a tool | [checks/](checks/) | function name |
| **Skill** | A procedure an agent carries out when asked | [skills/](skills/) | directory name |
| **Rule** | A written instruction or limit | [AGENTS.md](../AGENTS.md), the policies in this directory | — |
| **Profile** | A factory configuration: capability level × task class × review mode | recommended per level in `levels.md`; this repository's own in [README.md](README.md) | — |

**Knowledge** (sources, terms, patterns, levels) describes the world and is read. **Skills** describe how to do something and are executed by agents. **Checks** are executed by tools.

## Flows

```
research spike   Source ──► Term / Pattern (hypothesized) ──► Experiment (proposed)

experiment       Experiment ──► Result ──► Pattern status changes ──► adoption

improvement      Observation ──► triage ──► adoption

adoption         design > check > verify > skill > rule > human  (README.md, "Adopting a practice")
```

The first two flows are project work; adoption is factory work. All three flows end in the same adoption step, so a practice from outside research, a validated experiment, or a correction during daily work reaches the factory by one path.

## Constraints that keep the ontology small

- **One canonical place per fact.** Other files point to it by ID; they don't copy it.
- **Lines before files.** Sources and observations are one line each. Deeper pages appear only on real need ([project/knowledge/README.md](../project/knowledge/README.md)).
- **Every entry is self-contained.** Agents arrive at a line through grep with no surrounding context.
- **IDs need no coordination.** Slugs and per-session files let parallel sessions work without colliding.
- **Checks point to knowledge.** A check's failure message cites the source or pattern behind it, so knowledge reaches the agent exactly when it is needed.
