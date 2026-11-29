# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `1.1.x` | Supported |
| `< 1.1.0` | Unsupported |

## Reporting a Vulnerability

Please report suspected security vulnerabilities **privately**. Do **not** open a public GitHub issue for an unpatched vulnerability.

1. **GitHub Private Vulnerability Reporting (Preferred):** Submit a private advisory via [GitHub Security Advisories](https://github.com/moxno/ztds-python/security/advisories/new).
2. **Private Email:** Send details (reproduction steps, affected version, and impact assessment) to `ilya@ztds.ai` with subject prefix `[SECURITY ztds-python]`.

### Response & Remediation Timeline

- **Acknowledgment:** Within 72 hours of receipt.
- **Triage & Initial Assessment:** Within 14 days.
- **Remediation Target:** Within 60 days for medium, high, and critical vulnerabilities, followed by coordinated disclosure and advisory publication with reporter credit (unless anonymity is requested).

## Security Scope

`ztds-python` is the canonical zero-dependency Python reference implementation of Zero-Trust Data Sanitization (ZTDS RFC v1.0):
- Zero external network egress and zero third-party runtime dependencies.
- Ephemeral in-RAM session mapping with explicit zeroization (`zeroize()` and `SessionContext`).
- Static security verification (`ruff`, `bandit`, and CodeQL `security-extended`) and deterministic fuzzing in CI.
