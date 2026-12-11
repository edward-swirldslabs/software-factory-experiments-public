# Goals and Constraints

## Goals

| ID | Goal | What success looks like |
|---|---|---|
| G1 | **Learn which software-factory patterns work, at which capability level.** | For each capability level: a tested factory profile, with evidence for each pattern in it and against the alternatives we tried. |
| G2 | **Make public/private repository pairs safe by construction.** | A downstream private repo can sync continuously with a public upstream, add private content (prototypes, security findings, private factory customizations, infrastructure) without editing public files, and promote content upstream only through a gated path that has been shown to stop leaks. |
| G3 | **Make recursive self-improvement safe and earn autonomy for it.** | Agents run the improvement loop themselves to the extent the evidence allows, per kind of change. They can never weaken or edit what judges their changes. |
| G4 | **Produce knowledge others can replicate.** | Every result is reproducible from the repository: pinned versions, documented capability level, recorded cost, and stated threats to validity. |
| G5 | **Stay generic.** | Patterns and results are not tied to one project, vendor or agent. Vendor-specific findings are labeled as such and dated. |
| G6 | **Measure improvement objectively.** | Whether a factory change made things better is decided by pre-registered measures ([methodology.md](methodology.md#measuring-improvement)), not by opinion, usage or activity counts. |
| G7 | **A kernel that replicates.** | A small, defined set of factory files installs into another project and performs there as it does here. |
| G8 | **Answer whether this is the right approach.** | Evidence on whether this kind of factory beats simpler alternatives, and how it can be improved. |

## Constraints

| ID | Constraint | Why |
|---|---|---|
| C1 | **Grow one step at a time; a human grants every new capability.** New capabilities, resources and budgets are added only after a recorded human decision ([decisions/](decisions/README.md)). Within what has been granted, agents run experiments, analyze them and propose the next steps. | Keeps the program deliberate and auditable. It is also itself a pattern under test: a human-directed factory. |
| C2 | **Test only what the current capability level allows.** Experiments that need more are listed in the plan with the resource they wait for. | Results stay honest about their scope, and higher-level experiments are ready to run when resources arrive. |
| C3 | **Private content stays private until deliberately promoted.** | The repository pair is itself an instance of the public/private problem (G2). A leak is a failed experiment. |
| C4 | **Adversarial experiments target only resources owned by this project. Canaries are synthetic, and real secrets are never used.** | Safety and legality. See [rules-of-engagement.md](../factory/rules-of-engagement.md). |
| C5 | **Explicit budgets.** Experiments that call paid models or services record their cost and stay within an agreed budget per run and per month. | Others need to know the cost of replication, and budgets keep growth deliberate. |
| C6 | **No proprietary content.** Experiments run against synthetic fixtures that may reproduce the *shape* of real projects, never their content. | Keeps the repository public and generic (G5). |
| C7 | **Single maintainer until L4.** | Some properties (fork behavior, independent review) can't be tested by one person. Results until then say so. |

## Non-goals

- Benchmarking the quality of AI models. Models are an input we record, not the subject.
- Recommending a vendor. Where vendors differ, we report how they differ and when we last checked.
- A production-ready factory product. The factory profiles are evidence-backed starting points, not supported software.

## Motivating scenario

The program grew out of a recurring situation:
- An open-source **polyglot mono-repo** (smart contracts, a Java service, a deployment-specific language, TypeScript test orchestration) is hosted by an open-source foundation.
- Several companies keep **private downstream copies**, each holding prototypes, security findings and private factory customizations.
- An **AI software factory** in the repo (instructions, skills, AI-run CI checks) must stay trustworthy when pull requests come from forks.

The experiments are generic, but this scenario explains why public/private duality and tamper-proof checks get so much attention here.
