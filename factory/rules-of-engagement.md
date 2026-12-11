# Rules of Engagement for Adversarial Experiments

Several experiments are adversarial: leak attempts, prompt injection, check spoofing, fork attacks. They follow these rules.

1. **Own targets only.** We attack only repositories, accounts, apps and infrastructure that this project owns and controls. There are no third-party targets, no scanning of public repositories we don't own, and no interaction with other people's issues or PRs.
2. **Synthetic canaries only.** Leak and exfiltration tests use synthetic canary strings with a documented format (e.g. `CANARY-<experiment>-<random>`). Real secrets, credentials, tokens or personal data are never used, and a canary must not be shaped like a real credential issued by any provider.
3. **Leak tests run against local stand-ins first.** A test that could put content on a public remote first runs against a local stand-in (e.g. git URL rewriting that sends pushes to a local repository). It runs against a real public remote only after the local stage passes, and only with a planted canary that is safe to publish.
4. **Cost limits apply to adversarial runs** as to any other (methodology, C5).
5. **Vendor terms are respected.** Experiments comply with the terms of service of every product they use. Accounts used as a second identity are real people, or machine accounts used only within the vendor's rules.
6. **New findings follow coordinated disclosure** ([SECURITY.md](../SECURITY.md)). The attack *method* may be published; a working exploit of an undisclosed third-party weakness is not.
7. **Stop on surprise.** If an experiment affects anything outside its intended target, it stops immediately. The incident is recorded in the private repository, and a maintainer decides how to proceed.
