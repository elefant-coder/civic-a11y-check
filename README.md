# civic-a11y-check

`civic-a11y-check` is a small, dependency-free CLI for auditing public-interest
HTML, Markdown, and text pages before they ship.

It focuses on civic and emergency communication: missing image alt text, vague
links, long sentences, unclear contact paths, and time-sensitive notices that
do not mention a timezone. The goal is to help local governments, nonprofits,
mutual-aid groups, and open-source maintainers catch avoidable accessibility
and clarity problems in CI.

## Why this exists

Public-service information often needs to be understood quickly by people under
stress, using phones, assistive technology, translation tools, or low-bandwidth
connections. This project gives teams a lightweight first pass that can run
locally or in GitHub Actions without sending content to a third party.

This is not a replacement for human accessibility review. It is a practical
checklist that turns common civic communication failures into repeatable tests.

## Install

From GitHub:

```bash
python -m pip install git+https://github.com/elefant-coder/civic-a11y-check.git
```

From a local checkout:

```bash
python -m pip install -e .
```

## Usage

Audit one or more local files:

```bash
civic-a11y-check README.md examples/disaster_notice.html
```

Audit a URL:

```bash
civic-a11y-check https://example.gov/alert.html
```

Emit JSON:

```bash
civic-a11y-check --format json examples/disaster_notice.html
```

Fail CI on warnings:

```bash
civic-a11y-check --fail-on warning public/*.html
```

Read from standard input:

```bash
cat notice.md | civic-a11y-check -
```

## Example output

```text
examples/disaster_notice.html
  warning  accessibility.image_alt  Image is missing useful alt text.
  warning  accessibility.link_text  Link text is vague out of context.
  warning  civic.contact_path       Civic or emergency notice has no clear contact path.
```

## Rules

Current rule groups:

- Accessibility: image alt text and vague link text.
- Plain language: very long sentences.
- Civic readiness: missing contact path for public-service notices.
- Time clarity: deadlines and time-sensitive notices without timezone context.

See [docs/rules.md](docs/rules.md) for details and known limitations.

## GitHub Actions

```yaml
name: Civic accessibility check

on:
  pull_request:

jobs:
  civic-a11y:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install git+https://github.com/elefant-coder/civic-a11y-check.git
      - run: civic-a11y-check --fail-on warning docs/**/*.md public/**/*.html
```

## Project status

This repository is intentionally small and early. The first public version
ships a stable CLI, tests, and documented rules. Contributions are welcome for:

- More language packs.
- Better civic/emergency content heuristics.
- Output formats for GitHub annotations and SARIF.
- Rule examples from local governments and nonprofit websites.

## License

MIT.
