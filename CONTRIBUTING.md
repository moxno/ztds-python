# Contributing to `ztds` (ZTDS Python)

Thank you for contributing to the canonical Python reference implementation of the Zero-Trust Data Sanitization (ZTDS RFC v1.0) protocol.

## Contribution Workflow

1. Fork `moxno/ztds-python` and create a feature branch from `main`.
2. Preserve Python `>= 3.8` compatibility and zero third-party runtime dependencies (`dependencies = []` in `pyproject.toml`).
3. Ensure all ZTDS RFC v1.0 invariants remain intact (zero network egress, local in-RAM session isolation, deterministic bijective tokenization, and explicit memory zeroization).
4. Open a pull request against `main` with a clear summary and passing verification output.

## Coding Standards & Static Checks

- **Style & Warnings Gate:** All source and test files must pass Ruff with zero errors or warnings (`ruff check src tests`, configured under `[tool.ruff]` in `pyproject.toml`).
- **Static Security Analysis:** Source code must pass `bandit -r src -ll` and GitHub Actions CodeQL (`security-extended`) with zero medium+ findings.

## Automated Testing Policy

Every major new feature, regex rule, integration adapter, or bug fix **must** include automated tests verifying expected behavior and regression protection:
- Add unit, CLI, conformance, or randomized fuzz tests under `tests/` (`tests/test_core.py`, `tests/test_conformance.py`, `tests/test_integrations.py`, `tests/test_cli_and_fuzz.py`).
- Document added tests in your pull request description and ensure `python -W error -m unittest discover -s tests -v` and `python -W error -m ztds conformance` pass across all CI Python versions before merge.
