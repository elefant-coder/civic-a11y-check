from __future__ import annotations

import json
import unittest

from civic_a11y_check.auditor import audit_text
from civic_a11y_check.cli import main


class AuditorTests(unittest.TestCase):
    def test_missing_image_alt_is_reported(self) -> None:
        result = audit_text("<img src='map.png'>", source="notice.html")

        self.assertIn("accessibility.image_alt", {issue.code for issue in result.issues})

    def test_decorative_image_is_not_reported(self) -> None:
        result = audit_text("<img src='divider.png' aria-hidden='true'>", source="notice.html")

        self.assertNotIn("accessibility.image_alt", {issue.code for issue in result.issues})

    def test_vague_link_text_is_reported(self) -> None:
        result = audit_text("<a href='/apply'>Click here</a>", source="notice.html")

        self.assertIn("accessibility.link_text", {issue.code for issue in result.issues})

    def test_civic_notice_without_contact_is_reported(self) -> None:
        result = audit_text(
            "Emergency shelter applications close on 2026-06-10.",
            source="notice.md",
        )

        self.assertIn("civic.contact_path", {issue.code for issue in result.issues})

    def test_civic_notice_with_contact_is_not_reported(self) -> None:
        result = audit_text(
            "Emergency shelter applications close on 2026-06-10. Call 03-1234-5678.",
            source="notice.md",
        )

        self.assertNotIn("civic.contact_path", {issue.code for issue in result.issues})

    def test_long_sentence_is_reported(self) -> None:
        result = audit_text("This is " + ("very " * 40) + "long.", source="notice.md")

        self.assertIn("plain_language.long_sentence", {issue.code for issue in result.issues})


class CliTests(unittest.TestCase):
    def test_cli_json_from_stdin(self) -> None:
        from io import StringIO
        from unittest.mock import patch

        stdout = StringIO()
        with patch("sys.stdin", StringIO("<img src='x.png'>")), patch("sys.stdout", stdout):
            exit_code = main(["--format", "json", "--fail-on", "none", "-"])

        self.assertEqual(exit_code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload[0]["issues"][0]["code"], "accessibility.image_alt")


if __name__ == "__main__":
    unittest.main()
