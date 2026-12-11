# Feedback

The intake for improving the factory. Raw observations are never committed: they are written mid-session and are working data. They live in `private/feedback/`, listed in `.git/info/exclude`. What reaches the repository is the triaged result: a factory change whose description lists the observations it resolves.

Each working session, human or agent, writes its observations to **its own file**, so parallel sessions never edit the same file.

## Files

- Location: `private/feedback/YYYY-MM-DD-HHMM-<topic>.md`, created by the session on its first observation.
- Content: one observation per line, no header.
- When every line in a file is resolved, the file moves to `private/feedback/archive/`. Open work is `grep -nE '\| (open|repeat)' private/feedback/*.md`.

## Line format

`YYYY-MM-DD | kind | what happened | proposed adoption | status`

- **kind:** `correction` (a human corrected an agent), `gap` (something needed wasn't there), `friction` (it worked but cost too much), `idea`.
- **what happened:** specific enough to act on: the file, command or instruction involved.
- **proposed adoption:** the cheapest fix that would hold, from the ladder in [../README.md](../README.md#adopting-a-practice): `design`, `check`, `verify`, `skill`, `rule`, `human`, followed by a short description. `?` if unsure.
- **status:** `open`, `repeat <file>:<line>`, `fixed in session`, `adopted <ref>`, `rejected <why>`.

Before adding a line, search open observations. If the same problem is there, still write the line in your own file, with status `repeat <file name without .md>:<line>`.

## How a cycle runs

1. A session fixes what it can on the spot and logs it as `fixed in session`.
2. When the check warns that a cycle is due (ten open observations, or the oldest a week old), a human asks an agent to run [`triage-feedback`](../skills/triage-feedback/SKILL.md).
3. The skill groups related observations and proposes one adoption per group, preferring checks over prose.
4. The human accepts, edits or rejects each proposal. Accepted ones land as one factory change; the lines are updated with the outcome.
