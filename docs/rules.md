# Rules

The checks are deliberately simple. They are intended to catch common civic
communication problems early, not to produce a full accessibility conformance
report.

## accessibility.image_alt

Flags `<img>` tags without useful `alt` text unless the image is explicitly
decorative through `aria-hidden="true"` or `role="presentation"`.

Why it matters: maps, shelter diagrams, application screenshots, and alert
banners often carry information that screen reader users cannot access unless
the image is described elsewhere.

## accessibility.link_text

Flags vague standalone link text such as "click here", "here", "read more",
or short equivalents. Link text should name the destination or action.

## plain_language.long_sentence

Flags sentences over 150 characters. Long sentences are harder to scan,
translate, and understand during stressful situations.

## civic.contact_path

When the content looks like a civic or emergency notice, flags the page if no
phone number, email address, hotline, or contact wording is found.

## civic.timezone

Flags time-sensitive content that does not mention a timezone. This is
especially important when aid, deadlines, evacuation updates, or meetings are
shared across regions.

## Known limitations

- These are heuristics and can produce false positives.
- The HTML parser is intentionally small and does not execute JavaScript.
- Language support is early. Contributions for additional civic terms and
  examples are welcome.
