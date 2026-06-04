"""Civic accessibility and plain-language checks."""

from .auditor import audit_text
from .models import AuditResult, Issue

__all__ = ["AuditResult", "Issue", "audit_text"]

__version__ = "0.1.0"
