# Two roots, knowledge kernel and ontology

- **Date:** 2026-12-10
- **Decider:** founding maintainer

## Context

[Project foundations](2026-12-10-project-foundations.md) planned to bring in the literature survey through the promotion experiment (E003). Before that, the repository needed a structure with three properties:
- project changes and factory changes stay distinct, as they would in a code repository run by a factory;
- knowledge and procedures are kept apart;
- the file count stays small, and parallel agent sessions don't collide.

Research on agent context found that:
- agents follow specific instructions but rarely look things up unprompted;
- a short always-loaded index beats optional lookups (src:vercel-2026-agents-md-vs-skills);
- one level of routing is enough (src:arxiv-2026-progressive-disclosure);
- organizing notes into many files cuts lookup cost but doesn't improve answers (src:arxiv-2026-filesystem-memory);
- plain grep is competitive with graph memory for single-entry lookups (src:aacl-2026-agent-memory-generality).

## Decision

1. **Two roots.**
   - `project/` holds the research: knowledge, experiments, decisions, project policies.
   - `factory/` holds how work is done and checked: operating manual, ontology, PR classes, skills, feedback, checks, changelog.
   - Only `AGENTS.md`, `CLAUDE.md`, the README and the governance files GitHub expects stay at the root.
   - A PR changes one root. Feedback files may accompany either. CODEOWNERS covers the factory.
2. **Ontology.** Adopt [factory/ontology.md](../../factory/ontology.md). Every practice is adopted by the same ladder, from design change down to written rule.
3. **Knowledge about the field is project output.** Sources, patterns, glossary and capability levels live in `project/knowledge/`, because producing them is what this project is for. A factory in another repository would import a subset into its own `factory/` as reference.
4. **Sources.**
   - Use one registry file, one line per source, with slug ids cited as `src:<id>`, which parallel sessions can create without coordination.
   - The next layer is a pattern or glossary entry that cites several sources. A per-source note is written only when a line proved insufficient for a real task.
   - Only two typed relations, `superseded-by` and `contradicts`.
   - No graph layer until experiment E027 shows a need.
5. **Feedback.** One file per session, one line per observation; repeats increment a counter.
   - Fixes made in the session are logged too.
   - A cycle starts at ten open observations or weekly.
   - This follows a review of an earlier loop: its fixes that held were all made in the session, and it stalled because no cycle was ever started.
6. **Removed.** `status/` was folded into the experiment catalog; `fixtures/` lives inside the experiment that needs it; per-level pages were merged into `levels.md`; `learn/` (tutorials) is deferred until a first tutorial exists.
7. **Seeding.** The literature collected so far is written directly into the registry rather than waiting for E003, which still tests promotion with later material.

## Consequences

- Project policies (publication policy, rules of engagement) are project-class files. Changes to them are reviewed as project changes.
- `factory/checks/check.py` enforces path classes, links, registry format, citation targets and feedback format locally. CI enforcement waits for L2.
- Experiment E021 tests whether the map and hooks make agents actually use the registry; the format may change with its results.
- A human still starts every improvement cycle; a session-start reminder is a planned variant in E021.
