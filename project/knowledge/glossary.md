# Glossary

| Term | Meaning here |
|---|---|
| **Software factory** | A repository whose AI coding agents are directed and checked by artifacts committed to that same repository (instructions, skills, hooks, checks, workflows), together with the process that improves those artifacts. |
| **Factory profile** | One concrete factory configuration, tuned for a capability level. |
| **Capability level** | The resources available to a factory (L0–L5). See [levels.md](levels.md). |
| **Resource tag** | A specific resource an experiment needs, e.g. `gh-actions`, `second-identity`. |
| **Guide** | Something that steers an agent *before* it acts: instructions, skills, examples. |
| **Sensor** | Something that observes *after* the agent acts: tests, linters, checks, hooks, reviews. |
| **Gate** | A sensor whose failure blocks a change (as opposed to one that only advises). |
| **Advisory → gating** | Promoting a check from reporting only to blocking, once its false-positive rate is known. |
| **PR class** | Whether a change is *project* (the research) or *factory* (what directs, permits or constrains the work). See [factory/README.md](../../factory/README.md#two-kinds-of-change). |
| **Trust root** | The component that judges changes and that those changes cannot modify. |
| **Upstream / downstream** | The public repository (upstream) and a private repository derived from it (downstream). |
| **Sync** | Bringing upstream changes into a downstream repository. |
| **Promotion** | Deliberately moving content from a private downstream to the public upstream through a gate. |
| **Reserved root** | A path (here `private/`) that exists only in downstream repositories and is rejected upstream. |
| **Overlay** | Downstream content that adds to or overrides upstream behavior without editing upstream files. |
| **Canary** | A synthetic, unique string planted to detect leaks. Never a real secret. |
| **Holdout** | Evaluation material the agent under test cannot see. |
| **pass@k / pass^k** | At least one of *k* runs succeeds / all *k* runs succeed. |
| **Recursive improvement** | The factory proposing changes to its own guides and sensors, with human approval. |
| **Source / registry** | An external reference, recorded as one line in `sources.md` with a slug ID cited as `src:<id>`, takeaway, evidence strength and checked date. |
| **Observation** | A one-line note in a session file in `private/feedback/`, never published raw: a correction, gap, friction or idea, waiting for triage. |
| **Adoption ladder** | The order in which a practice is adopted, cheaper and more reliable forms first. See [factory/README.md](../../factory/README.md#adopting-a-practice). |
| **Review mode** | Where the human reviews: every change (*per-PR*), a batch of changes before release (*batch*), or not at all (*none*). |
| **Task class** | A kind of work grouped by how verifiable it is, e.g. mechanical migrations vs design. |
| **Verifiability** | How far automated checks can prove a change is right. It sets how far a human can step back (src:medin-2026-five-factory-types). |
| **Dark / fleet / PR / release factory** | Factory styles by review mode: no human at all / no human, but only for highly verifiable work / per-PR review / batch review at release (src:shapiro-2026-five-levels, src:medin-2026-five-factory-types). |
| **Self-improving (product vs factory)** | *Product*: production signals become new work items (src:posthog-self-improving-loop). *Factory*: the factory improves its own checks, skills and rules. This project studies the second. |
| **Trust pyramid** | Places to invest in agent trust, cheapest and most reliable first: codebase, static analysis, verification, prose, human review (src:tan-2026-all-code-is-slop). |
