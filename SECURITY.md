# Security Policy

`civic-a11y-check` reads local files and optional public URLs. It does not send
audited content to third-party services.

## Reporting a vulnerability

Please report security issues privately through the maintainer contact method
listed on the maintainer's GitHub profile. Do not open a public issue for
vulnerabilities that could expose users or systems.

## Scope

In scope:

- Vulnerabilities in URL fetching or file handling.
- Unsafe behavior in CI examples.
- Supply-chain risks introduced by packaging changes.

Out of scope:

- False positives or false negatives in accessibility heuristics.
- Vulnerabilities in third-party websites audited by this tool.
