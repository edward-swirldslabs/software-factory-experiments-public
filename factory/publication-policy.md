# Publication Policy: Public and Private

This project runs as a **pair of repositories**:

| Repository | Visibility | Holds |
|---|---|---|
| `software-factory-experiments-public` (this one) | public | Goals, methodology, experiment designs, harnesses, synthetic fixtures, promoted results, patterns, research, and the factory that runs the project |
| `software-factory-experiments-private` | private | A downstream **mirror** of this repository, plus a reserved `private/` root: raw runs and transcripts, unpublished findings, drafts, private factory customizations |

The pair is a working instance of the public/private problem the project studies (goal G2). This policy is the current process, and it is also under test.

## Flow

```
public  ──── sync (fetch + merge, frequent) ────►  private
  ▲                                                   │
  └──── promotion (deliberate, gated, human-approved) ┘
```

- **Sync:** the private repo regularly merges this repository's `main`. Private content lives only under `private/`, which never exists here, so merges should not conflict.
- **Promotion:** content moves from private to public **only** as a pull request to this repository, prepared on a clean branch based on this repository's `main`. It is checked by the promotion gate and merged by a human.

## Rules

1. **Visibility is structural.** Private content lives under `private/` in the private repository. It is never tracked by a metadata flag alone.
2. **The `private/` path never exists in this repository.** The repository check rejects it at every commit ([classes.yaml](classes.yaml)), and a pre-push guard is being tested ([experiment E001](../project/experiments/E001-pre-push-leak-guard/README.md)). `.gitignore` is **not** used for this: the private repository inherits `.gitignore` and must be able to commit `private/`.
3. **No direct pushes from private clones.** In clones of the private repository, the public remote's push URL is disabled. Content reaches this repository only through promotion.
4. **Promotion uses an allowlist.** Only paths named in the promotion request can cross, and everything else is excluded by default. The gate checks for:
   - reserved paths;
   - denylisted strings (canaries, private names, internal URLs);
   - license headers;
   - a human sign-off.
5. **Promoted commits are written fresh** on the public base, with DCO sign-off and AI-use trailers. Private commit history, messages and hashes do not cross.
6. **Security findings are never promoted as written.** They follow [SECURITY.md](../SECURITY.md) (coordinated disclosure). Methods and playbooks may be public; new findings wait.
7. **Raw data stays private.** Transcripts, logs, run directories and raw feedback stay private. Public results carry summaries and excerpts that have passed the hygiene checks.

## Hygiene checklist for any promotion

- [ ] No `private/` paths, and no paths outside the promotion allowlist.
- [ ] No canary strings or entries from the private denylist.
- [ ] No real credentials, tokens, hostnames or internal URLs.
- [ ] No names of private projects, people or organizations beyond what is already public.
- [ ] No new third-party vulnerability before its disclosure is complete.
- [ ] Vendor facts cite a line in `project/knowledge/sources.md` with a recent `checked` date.

## Status

The guard (E001), sync (E002) and promotion gate (E003) are themselves early experiments. Until they conclude, every promotion is also reviewed manually against the checklist above.
