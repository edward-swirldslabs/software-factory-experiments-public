# Decision Log

This project grows by **human decisions** (constraint C1). Each decision records:
- what was chosen and what the alternatives were;
- why;
- what it unblocks or rules out.

Format: `YYYY-MM-DD-<topic>.md`, with a header for **Date**, **Decider** and, if it replaces earlier decisions, **Supersedes** (their file names), followed by sections *Context*, *Decision*, *Consequences*. `ls` lists them in order.

Decisions are append-only: a committed decision is never edited or deleted. To change one, add a new decision that supersedes it. The repository check enforces both rules. Decision files may accompany a project change or a factory change.
