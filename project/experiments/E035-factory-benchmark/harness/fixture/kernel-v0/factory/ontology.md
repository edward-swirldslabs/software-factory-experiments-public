# Ontology

This repository tracks a small set of things. Every path belongs to one class in [classes.yaml](classes.yaml); the check rejects paths that fit none.

## Entities

| Entity | What it is | Where it lives | ID |
|---|---|---|---|
| **Source** | An external reference we rely on: what it says, how strong it is, when to read it | `knowledge/sources.md`, one line each | slug, cited as `src:<id>` |
| **Observation** | A note from working here: a correction, a gap, friction, an idea | `private/feedback/`, one file per session, one line each; format in [feedback/](feedback/README.md) | file and line |
| **Check** | A deterministic rule enforced by a tool | [checks/](checks/) | function name |
| **Skill** | A procedure an agent carries out when asked | [skills/](skills/) | directory name |
| **Rule** | A written instruction or limit | `AGENTS.md`, `docs/conventions.md`, the policies in this directory | — |

**Knowledge** (sources) describes the world and is read. **Skills** describe how to do something and are executed by agents. **Checks** are executed by tools.

## Flows

```
improvement      Observation ──► triage ──► adoption
adoption         design > check > verify > skill > rule > human  (README.md, "Adopting a practice")
```

## Constraints that keep the ontology small

- **One canonical place per fact.** Other files point to it; they don't copy it.
- **Lines before files.** Sources and observations are one line each.
- **Every entry is self-contained.** Agents arrive at a line through grep with no surrounding context.
- **Checks point to knowledge.** A check's failure message cites the source behind it.
