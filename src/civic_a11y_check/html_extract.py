from __future__ import annotations

from html.parser import HTMLParser

from .models import Issue

VAGUE_LINK_TEXT = {
    "click here",
    "here",
    "learn more",
    "more",
    "read more",
    "details",
    "this page",
    "link",
    "go",
    "こちら",
    "ここ",
    "詳細",
}


class CivicHTMLParser(HTMLParser):
    def __init__(self, source: str) -> None:
        super().__init__(convert_charrefs=True)
        self.source = source
        self.text_parts: list[str] = []
        self.issues: list[Issue] = []
        self._link_stack: list[dict[str, object]] = []

    @property
    def text(self) -> str:
        return " ".join(part.strip() for part in self.text_parts if part.strip())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {name.lower(): value for name, value in attrs}
        line, _ = self.getpos()

        if tag.lower() == "img":
            alt = (attr_map.get("alt") or "").strip()
            role = (attr_map.get("role") or "").strip().lower()
            aria_hidden = (attr_map.get("aria-hidden") or "").strip().lower()
            if not alt and role != "presentation" and aria_hidden != "true":
                self.issues.append(
                    Issue(
                        code="accessibility.image_alt",
                        severity="warning",
                        message="Image is missing useful alt text.",
                        source=self.source,
                        line=line,
                        suggestion="Add concise alt text, or mark decorative images as aria-hidden.",
                    )
                )

        if tag.lower() == "a":
            self._link_stack.append({"line": line, "text": []})

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or not self._link_stack:
            return

        link = self._link_stack.pop()
        text = " ".join(link_text.strip() for link_text in link["text"] if link_text.strip())
        normalized = " ".join(text.lower().split())
        if normalized in VAGUE_LINK_TEXT:
            self.issues.append(
                Issue(
                    code="accessibility.link_text",
                    severity="warning",
                    message="Link text is vague out of context.",
                    source=self.source,
                    line=int(link["line"]),
                    excerpt=text,
                    suggestion="Use link text that names the destination or action.",
                )
            )

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.text_parts.append(data)
            for link in self._link_stack:
                link["text"].append(data)
