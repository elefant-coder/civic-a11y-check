# Contributing

Thanks for considering a contribution.

Useful contributions include:

- Real-world examples of civic communication issues.
- New language terms for emergency and public-service notices.
- Additional output formats, especially GitHub annotations and SARIF.
- Tests that reduce false positives.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

Please keep the core package dependency-free unless there is a strong reason to
add a dependency.

## Rule changes

Rule changes should include:

- A short explanation in `docs/rules.md`.
- At least one test covering the expected behavior.
- A note about possible false positives.
