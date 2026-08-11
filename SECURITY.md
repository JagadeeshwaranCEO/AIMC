# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

**Do not open public GitHub issues for security vulnerabilities.**

Email: jagadeeshwaran@gojan.ac.in with subject `ACR Security Report`.

Include:

- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We aim to acknowledge reports within **72 hours** and provide a remediation
timeline within **14 days** for confirmed issues.

## Scope

In scope:

- `runtime/` package (core API, HAL, training bridge)
- `hardware/` serial backend and firmware protocol
- CI/CD configuration and dependency supply chain

Out of scope:

- Third-party dependencies (report upstream; we will bump pinned versions)
- Research experiment scripts under `experiments/` (non-production)

## Secure Development

- CI runs `pip-audit` on every pull request
- Dependencies are pinned with minimum versions in `pyproject.toml`
- No secrets or credentials should be committed; use environment variables
  (`ACR_*` prefix) for runtime configuration
