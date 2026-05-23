<p align="center">
  <img src="docs/assets/forkguard-rulegen-banner.svg" alt="ForkGuard Rulegen" width="640">
</p>

<p align="center"><strong>Validated Semgrep rule generation for ForkGuard.</strong></p>

<p align="center">
  <a href="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/security.yml"><img alt="Security" src="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/security.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/codeql.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/dependency-determinism.yml"><img alt="Dependency determinism" src="https://github.com/Ozark-Security-Labs/forkguard-rulegen/actions/workflows/dependency-determinism.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-blue.svg"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB.svg">
  <a href="https://github.com/Ozark-Security-Labs/forkguard-rulegen/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/Ozark-Security-Labs/forkguard-rulegen?sort=semver&display_name=tag"></a>
</p>

---

ForkGuard Rulegen is part of the ForkGuard multi-repository project from Ozark Security Labs. It exists to make vulnerability analysis for forked open-source dependencies evidence-based, reproducible, and auditable.

Python toolkit for diff analysis, tree-sitter extraction, Semgrep rule generation, validation, registry publication, signing, and local IPC with the Go CLI.

## Quickstart

This repository is currently bootstrapped with planning, governance, and issue tracking. The implementation milestones are tracked in GitHub Issues.

```bash
uv run forkguard-rulegen --help
```

## Sample output

Expected command shape once the implementation milestones land:

```bash
forkguard-rulegen process --advisory-id CVE-2024-12345 --upstream github.com/Ozark-Security-Labs/example --upstream-path /tmp/upstream --output-dir /tmp/registry --output-format json
```

## What you get

- A public, Apache-2.0 project with a documented milestone plan.
- Deterministic dependency and workflow policy from day one.
- GitHub Issues sized for autonomous and community contributors.
- Cross-repository coordination contracts for the CLI, rulegen toolkit, and benchmark harness.

## Output formats

| Format | Use it for |
| ------ | ---------- |
| Markdown | Human review, documentation, and PR summaries |
| JSON | Automation, IPC, and downstream tooling |
| SARIF | GitHub code scanning and security dashboards |

## CI integration

Repository workflows use fixed runner labels and full-SHA-pinned GitHub Actions. Dependency determinism runs in enforce mode at low severity.

```yaml
- uses: actions/checkout@34e114876b0b11c390a56381ad16ebd13914f8d5
- uses: Ozark-Security-Labs/deterministic-deps@838ba7893ec59d17e7883fbc1629a222dacb431b
  with:
    mode: enforce
    severity-threshold: low
```

See [docs/dependency-policy.md](docs/dependency-policy.md) and [docs/SUPPLY_CHAIN.md](docs/SUPPLY_CHAIN.md).

## Project status

Planning and bootstrap. Toolkit work is tracked in milestones P1–P8.

## Documentation

| Document | Contents |
| -------- | -------- |
| [docs/rulegen-pipeline.md](docs/rulegen-pipeline.md) | Primary design and implementation plan |
| [docs/cross-repo-dependencies.md](docs/cross-repo-dependencies.md) | Coordination points across the ForkGuard repos |
| [docs/dependency-policy.md](docs/dependency-policy.md) | Deterministic dependency and workflow pinning policy |
| [docs/SUPPLY_CHAIN.md](docs/SUPPLY_CHAIN.md) | Supply-chain review and CI security expectations |
| [docs/RELEASES.md](docs/RELEASES.md) | Versioning and release process |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution workflow and DCO sign-off |

## Security

This project is intended for authorized, defensive security analysis. Report vulnerabilities privately via GitHub Security Advisories or the process in [SECURITY.md](SECURITY.md).

Supply-chain posture:

- GitHub Actions are pinned to full commit SHAs.
- Package manager lockfiles are committed and reviewed once implementation dependencies are introduced.
- `deterministic-deps` runs in enforce mode with `severity-threshold: low`.
- CI permissions are least-privilege and SARIF upload scopes are isolated.

## Contributing

Contributions are welcome. Start with issues labeled `good-first-issue` or `help-wanted`.

- [CONTRIBUTING.md](CONTRIBUTING.md) — contribution flow and DCO sign-off
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — community standards
- [GOVERNANCE.md](GOVERNANCE.md) — maintainership and decision-making
- [SUPPORT.md](SUPPORT.md) — getting help

## Non-goals

This repository will not provide exploit automation, live attack workflows, credential collection, or claims unsupported by verifiable evidence.

## License

ForkGuard Rulegen is licensed under the Apache License 2.0.
