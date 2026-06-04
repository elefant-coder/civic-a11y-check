from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

Severity = Literal["info", "warning", "error"]

SEVERITY_ORDER: dict[Severity, int] = {
    "info": 0,
    "warning": 1,
    "error": 2,
}


@dataclass(frozen=True)
class Issue:
    code: str
    severity: Severity
    message: str
    source: str
    line: int | None = None
    excerpt: str | None = None
    suggestion: str | None = None

    def to_dict(self) -> dict[str, object]:
        return {key: value for key, value in asdict(self).items() if value is not None}


@dataclass
class AuditResult:
    source: str
    issues: list[Issue] = field(default_factory=list)

    @property
    def issue_count(self) -> int:
        return len(self.issues)

    def has_at_least(self, severity: Severity) -> bool:
        threshold = SEVERITY_ORDER[severity]
        return any(SEVERITY_ORDER[issue.severity] >= threshold for issue in self.issues)

    def to_dict(self) -> dict[str, object]:
        return {
            "source": self.source,
            "issue_count": self.issue_count,
            "issues": [issue.to_dict() for issue in self.issues],
        }
