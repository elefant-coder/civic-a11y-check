from __future__ import annotations

import re

from .html_extract import CivicHTMLParser
from .models import AuditResult, Issue

DEFAULT_LONG_SENTENCE_LIMIT = 150

CIVIC_TERMS_RE = re.compile(
    r"\b("
    r"alert|apply|application|benefit|deadline|disaster|emergency|evacuation|"
    r"grant|hotline|notice|relief|shelter|support|warning"
    r")\b",
    re.IGNORECASE,
)

CONTACT_RE = re.compile(
    r"("
    r"\bcontact\b|\bemail\b|\bphone\b|\bhotline\b|\bcall\b|"
    r"@[A-Za-z0-9_.+-]+\.[A-Za-z]{2,}|"
    r"(?<![\d-])(?:\+\d|0\d)[\d .()/-]{6,}\d|"
    r"問い合わせ|連絡|電話|メール"
    r")",
    re.IGNORECASE,
)

TIME_SENSITIVE_RE = re.compile(
    r"\b(deadline|due|expires?|closes?|until|by)\b|"
    r"\b\d{1,2}:\d{2}\b|"
    r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b|"
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s+\d{1,2}\b",
    re.IGNORECASE,
)

TIMEZONE_RE = re.compile(
    r"\b(UTC|GMT|JST|EST|EDT|CST|CDT|MST|MDT|PST|PDT|timezone|time zone)\b",
    re.IGNORECASE,
)

SENTENCE_RE = re.compile(r"[^.!?\n。！？]+[.!?。！？]?")


def audit_text(
    text: str,
    source: str = "<stdin>",
    *,
    long_sentence_limit: int = DEFAULT_LONG_SENTENCE_LIMIT,
) -> AuditResult:
    """Audit text or HTML content and return a structured result."""

    normalized_source = source or "<stdin>"
    result = AuditResult(source=normalized_source)

    visible_text = text
    if _looks_like_html(text, source):
        parser = CivicHTMLParser(normalized_source)
        parser.feed(text)
        result.issues.extend(parser.issues)
        visible_text = parser.text

    result.issues.extend(
        _long_sentence_issues(visible_text, normalized_source, long_sentence_limit)
    )

    if _looks_civic_or_emergency(visible_text) and not CONTACT_RE.search(visible_text):
        result.issues.append(
            Issue(
                code="civic.contact_path",
                severity="warning",
                message="Civic or emergency notice has no clear contact path.",
                source=normalized_source,
                suggestion="Add a phone number, email, hotline, or clear support channel.",
            )
        )

    if TIME_SENSITIVE_RE.search(visible_text) and not TIMEZONE_RE.search(visible_text):
        result.issues.append(
            Issue(
                code="civic.timezone",
                severity="info",
                message="Time-sensitive content does not mention a timezone.",
                source=normalized_source,
                suggestion="State the timezone for deadlines, meetings, and emergency updates.",
            )
        )

    return result


def _looks_like_html(text: str, source: str) -> bool:
    if source.lower().endswith((".html", ".htm")):
        return True
    sample = text[:500].lower()
    return "<html" in sample or "<body" in sample or "<img" in sample or "<a " in sample


def _looks_civic_or_emergency(text: str) -> bool:
    return bool(CIVIC_TERMS_RE.search(text))


def _long_sentence_issues(
    text: str,
    source: str,
    limit: int,
) -> list[Issue]:
    issues: list[Issue] = []
    for match in SENTENCE_RE.finditer(text):
        sentence = " ".join(match.group(0).split())
        if len(sentence) <= limit:
            continue
        issues.append(
            Issue(
                code="plain_language.long_sentence",
                severity="info",
                message=f"Sentence is longer than {limit} characters.",
                source=source,
                line=_line_for_index(text, match.start()),
                excerpt=_truncate(sentence, 180),
                suggestion="Split the sentence or move details into a list.",
            )
        )
    return issues


def _line_for_index(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _truncate(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[: limit - 1].rstrip() + "..."
