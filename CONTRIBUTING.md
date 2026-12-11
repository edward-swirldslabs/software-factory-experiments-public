# Contributing

Thanks for your interest. This is a research repository, so the most valuable contributions are **evidence**: replications, new experiments, and results that confirm or contradict ours.

## Ways to contribute

| Contribution | How |
|---|---|
| **Replicate an experiment** | Follow the experiment's README, then open a PR that adds your run under `project/experiments/E###-<slug>/replications/`. Include capability level, tool and model versions, number of runs, cost, and the raw summary. Disagreeing results are especially welcome. |
| **Propose an experiment** | Open an issue with a hypothesis, required capability level and pass/fail criteria (see [project/experiments/_template/](project/experiments/_template/README.md)). A maintainer adds accepted ones to [project/plan.md](project/plan.md) with an ID. |
| **Add a source** | Add one line to [project/knowledge/sources.md](project/knowledge/sources.md) in the documented format: link, takeaway from the primary source, evidence strength, when to read it, and the date you checked it. |
| **Improve documentation** | PRs welcome. |
| **Report a security issue** | Follow [SECURITY.md](SECURITY.md). Do **not** open a public issue. |

## Pull request rules

1. **One class per PR**, project or factory, as defined in [factory/README.md](factory/README.md#two-kinds-of-change). Run `git config core.hooksPath factory/hooks` once so the check runs at every commit.
2. **DCO sign-off.** Every commit must be signed off (`git commit -s`) by a human, certifying the [Developer Certificate of Origin](https://developercertificate.org/).
3. **Disclose AI assistance.** If an AI agent wrote or substantially edited a commit, say so with a trailer such as `Assisted-by: <tool/model>` or `Co-Authored-By: <model> <noreply@…>`. The human who signs off remains responsible for the content.
4. **Sources.** Vendor- or tool-specific claims cite a line in [project/knowledge/sources.md](project/knowledge/sources.md), which carries the link and the date it was last checked.
5. **No private or proprietary content.** Use synthetic fixtures and fake canaries. Never commit real secrets.
6. **Changes that weaken a check** (removing a check, relaxing a criterion, deleting a test or eval) must say so explicitly in the PR title. A maintainer must approve them.

## Review

Maintainers are listed in [MAINTAINERS.md](MAINTAINERS.md). Factory PRs need code-owner or maintainer approval; project PRs need one review. Results PRs are judged on methodology, not on whether the result is positive.

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
