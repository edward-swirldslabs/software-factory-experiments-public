# Security Policy

This project studies the security of AI software factories. Some experiments probe how agents, CI systems and repository hosts behave under attack. This document covers two things:

1. vulnerabilities **in this repository's own tooling**;
2. vulnerabilities **in third-party products** that our experiments might uncover.

## Reporting a vulnerability in this repository

Use GitHub's **private vulnerability reporting** for this repository: *Security → Report a vulnerability*. Please do not open a public issue or PR.

We aim to acknowledge a report within 7 days.

## Third-party findings from our experiments

If an experiment reveals a new, previously undisclosed weakness in a third-party product (an AI agent, a CI system, a code host, a scanner):

1. The finding stays in the **private** companion repository. It is not published here.
2. We report it to the vendor through the vendor's security channel.
3. We follow coordinated disclosure. The default embargo is **90 days**, or until a fix is released if that comes sooner. The embargo can be extended by agreement with the vendor.
4. Once disclosure is complete, the experiment's public results may describe the finding, crediting the vendor's response where appropriate.

What we publish without waiting:
- Results that confirm **already documented** behavior, such as a vendor's documented limitation.
- **Methods**: attack playbooks written as rules and procedures.

New exploits are never published before disclosure.

## Rules for our own experiments

Adversarial experiments follow [factory/rules-of-engagement.md](factory/rules-of-engagement.md):
- only resources owned by this project are targeted;
- canaries are synthetic, and real secrets are never used.
