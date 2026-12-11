# Knowledge

What this project knows about AI software factories: what others have found, the words we use, the practices we are testing, and the capability levels we test them at. This is the project's research output. It is read, never executed; procedures live in [factory/skills/](../../factory/skills/).

| File | Holds | How to use it |
|---|---|---|
| [sources.md](sources.md) | One line per external source, with a slug id cited as `src:<id>` | `grep -i "<term>" project/knowledge/sources.md` |
| [glossary.md](glossary.md) | Terms with fixed meanings | look up a word before using it in a pattern or experiment |
| [patterns.md](patterns.md) | Factory practices and their evidence status | find what is being tested and by which experiment |
| [levels.md](levels.md) | Capability levels L0–L5, how to check them, the recommended profile for each | find what can be tested with the resources you have |

## How knowledge grows

1. **A research spike adds source lines.** Before adding one, grep for related IDs; cite them in the takeaway, or drop the line if it duplicates one. Write the takeaway as a complete claim.
2. **The next layer is a pattern or concept, not a per-source note.** When several sources support one idea, it becomes a row in `patterns.md` or a term in `glossary.md` that cites their IDs. This mirrors the Zettelkasten split between short notes on one source and concept notes that link many sources (src:ahrens-2017-smart-notes).
3. **Deepen only on real need.** A source gets its own note (`notes/<id>.md`, expected for about one in twenty sources) only when someone used its line for a real task and found it insufficient; record that need. Summary layers are added when revisiting, not in advance (src:forte-2017-progressive-summarization).
4. **Topic pages only at a squeeze point.** Add one when many lines share a term and navigating them becomes hard. Each topic page cites at most about 25 IDs and repeats none of their content. The root map names at most a few entry points per topic (src:milo-maps-of-content, src:schmidt-2018-luhmann-card-index).
5. **Edit by line, never by rewrite.** Agents add, change or retire single lines. Whole-file rewrites of knowledge are not allowed, because they silently lose content (src:arxiv-2025-ace-context-engineering).
6. **Retire, don't delete.** Superseded lines move to `sources-archive.md` with their IDs, so they stop appearing as plausible but wrong grep hits. IDs are never reused.
7. **Stale knowledge is re-checked, not trusted.** The `checked` date says when someone last confirmed the takeaway. The repository check enforces line format, unique IDs, expiry warnings, relation targets, citations (archived lines included), and that no line is dropped without being archived ([factory/checks/](../../factory/checks/)).

**Why one file and no graph.** A grep returns complete entries for a few dozen tokens each, and the file count stays small. Organizing notes into many files halved lookup cost but did not improve answers (src:arxiv-2026-filesystem-memory). Across memory systems, plain grep over raw text was among the strongest; graph or indexed memory only won when many questions needed several entries combined (src:aacl-2026-agent-memory-generality). Our typical question, "what do we know about X?", usually needs one entry. A backlink and orphan report generated from ID citations gives the useful part of a graph. Experiment E027 measures how often our real questions need several entries, which decides whether a graph is ever worth it.
