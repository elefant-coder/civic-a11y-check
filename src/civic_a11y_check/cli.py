from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .auditor import audit_text
from .models import AuditResult, SEVERITY_ORDER, Severity

DEFAULT_MAX_BYTES = 2_000_000


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    results: list[AuditResult] = []
    load_errors: list[str] = []

    targets = args.targets or ["-"]
    for target in targets:
        try:
            content = _read_target(target, max_bytes=args.max_bytes)
        except OSError as exc:
            load_errors.append(f"{target}: {exc}")
            continue
        results.append(audit_text(content, source=target))

    if args.format == "json":
        print(json.dumps([result.to_dict() for result in results], indent=2, ensure_ascii=False))
    else:
        print(_format_markdown(results))

    for error in load_errors:
        print(error, file=sys.stderr)

    if load_errors:
        return 2

    if args.fail_on != "none" and any(
        _result_has_at_least(result, args.fail_on) for result in results
    ):
        return 1

    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="civic-a11y-check",
        description="Audit civic pages for accessibility and plain-language readiness.",
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="Files, URLs, or '-' for stdin. Defaults to stdin.",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format.",
    )
    parser.add_argument(
        "--fail-on",
        choices=["none", "info", "warning", "error"],
        default="error",
        help="Exit with status 1 if any issue at this severity or higher is found.",
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=DEFAULT_MAX_BYTES,
        help="Maximum bytes to read from each input.",
    )
    return parser


def _read_target(target: str, *, max_bytes: int) -> str:
    if target == "-":
        return sys.stdin.read(max_bytes)
    if target.startswith(("http://", "https://")):
        return _read_url(target, max_bytes=max_bytes)
    return Path(target).read_text(encoding="utf-8")


def _read_url(url: str, *, max_bytes: int) -> str:
    request = Request(url, headers={"User-Agent": "civic-a11y-check/0.1"})
    try:
        with urlopen(request, timeout=15) as response:
            raw = response.read(max_bytes)
            content_type = response.headers.get_content_charset() or "utf-8"
            return raw.decode(content_type, errors="replace")
    except HTTPError as exc:
        raise OSError(f"HTTP {exc.code}") from exc
    except URLError as exc:
        raise OSError(str(exc.reason)) from exc


def _format_markdown(results: list[AuditResult]) -> str:
    lines: list[str] = []
    for result in results:
        lines.append(result.source)
        if not result.issues:
            lines.append("  ok       no issues found")
            continue
        for issue in result.issues:
            location = f":{issue.line}" if issue.line else ""
            lines.append(
                f"  {issue.severity:<7} {issue.code:<30} {issue.message}{location}"
            )
            if issue.suggestion:
                lines.append(f"          suggestion: {issue.suggestion}")
            if issue.excerpt:
                lines.append(f"          excerpt: {issue.excerpt}")
    return "\n".join(lines)


def _result_has_at_least(result: AuditResult, severity: str) -> bool:
    threshold = SEVERITY_ORDER[severity]  # type: ignore[index]
    return any(SEVERITY_ORDER[issue.severity] >= threshold for issue in result.issues)


if __name__ == "__main__":
    raise SystemExit(main())
