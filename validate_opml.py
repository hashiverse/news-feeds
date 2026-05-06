"""Validate news-feeds OPML against the canonical tag taxonomy.

Pure-stdlib structural validator. Run on every PR via GitHub Actions.

CI does not perform external network checks: liveness of each feed is detected
out-of-band by the bot framework that consumes feeds.opml at runtime, and dead
sources are removed by maintainers via normal PRs.

Usage:
    python validate_opml.py feeds.opml
    python validate_opml.py feeds.opml --taxonomy tag-taxonomy.md
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree


REQUIRED_OUTLINE_ATTRIBUTES: tuple[str, ...] = ("text", "xmlUrl", "htmlUrl", "category")
COVERAGE_PREFIXES: tuple[str, ...] = ("/country/", "/topic/")

BULLET_PATTERN = re.compile(r"^-\s+`(/[a-z-]+(?:/<[a-z][a-z0-9]*>)?)`")
ENUMERATION_PATTERN = re.compile(r"Initial allowed[^:]*:\s*(.*)$")
ENUMERATED_LEAF_PATTERN = re.compile(r"`([a-z][a-z0-9-]*)`")
LEAF_FORMAT_PATTERN = re.compile(r"[a-z0-9-]+")


def parse_taxonomy(taxonomy_path: Path) -> tuple[set[str], set[str], set[str]]:
    """Extract allowed tag rules from the taxonomy markdown.

    Returns (open_prefixes, enumerated_tags, exact_tags) where:
      - open_prefixes are like "/country/" — any kebab-case leaf is accepted.
      - enumerated_tags are fully-qualified like "/topic/news" — exact match required.
      - exact_tags are leafless like "/public-broadcaster" — exact match required.
    """
    text = taxonomy_path.read_text(encoding="utf-8")

    open_prefixes: set[str] = set()
    enumerated_tags: set[str] = set()
    exact_tags: set[str] = set()

    for line in text.splitlines():
        bullet_match = BULLET_PATTERN.match(line)
        if not bullet_match:
            continue
        bullet_tag = bullet_match.group(1)
        if "<" in bullet_tag:
            prefix = bullet_tag.split("/<")[0] + "/"
            enumeration_match = ENUMERATION_PATTERN.search(line)
            if enumeration_match:
                for leaf_value in ENUMERATED_LEAF_PATTERN.findall(enumeration_match.group(1)):
                    enumerated_tags.add(prefix + leaf_value)
            else:
                open_prefixes.add(prefix)
        else:
            exact_tags.add(bullet_tag)

    return open_prefixes, enumerated_tags, exact_tags


def is_tag_allowed(
    tag: str,
    open_prefixes: set[str],
    enumerated_tags: set[str],
    exact_tags: set[str],
) -> bool:
    if tag in exact_tags or tag in enumerated_tags:
        return True
    for prefix in open_prefixes:
        if tag.startswith(prefix):
            leaf_value = tag[len(prefix):]
            if leaf_value and LEAF_FORMAT_PATTERN.fullmatch(leaf_value):
                return True
    return False


def normalize_xml_url(xml_url: str) -> str:
    """Lowercase the host portion only; preserve case and exact form of path/query."""
    parts = urlsplit(xml_url)
    host = (parts.hostname or "").lower()
    port_suffix = f":{parts.port}" if parts.port is not None else ""
    return f"{parts.scheme.lower()}://{host}{port_suffix}{parts.path}?{parts.query}#{parts.fragment}"


def outline_label(outline: ElementTree.Element) -> str:
    text_attribute = outline.attrib.get("text", "").strip()
    if text_attribute:
        return f"\"{text_attribute}\""
    xml_url_attribute = outline.attrib.get("xmlUrl", "").strip()
    if xml_url_attribute:
        return f"<no text, xmlUrl={xml_url_attribute}>"
    return "<no text, no xmlUrl>"


def validate(opml_path: Path, taxonomy_path: Path) -> tuple[int, list[str]]:
    """Returns (number_of_outlines, list_of_failure_messages)."""
    failures: list[str] = []

    if not taxonomy_path.is_file():
        failures.append(f"Taxonomy file not found: {taxonomy_path}")
        return 0, failures

    open_prefixes, enumerated_tags, exact_tags = parse_taxonomy(taxonomy_path)
    if not (open_prefixes or enumerated_tags or exact_tags):
        failures.append(
            f"Taxonomy file {taxonomy_path} yielded zero allowed prefixes/tags. "
            "Check the markdown structure (bullets must start with `- ` and a backtick-quoted tag)."
        )
        return 0, failures

    if not opml_path.is_file():
        failures.append(f"OPML file not found: {opml_path}")
        return 0, failures

    try:
        tree = ElementTree.parse(opml_path)
    except ElementTree.ParseError as parse_error:
        failures.append(f"XML parse error in {opml_path}: {parse_error}")
        return 0, failures

    root = tree.getroot()
    if root.tag != "opml":
        failures.append(f"Root element is <{root.tag}>, expected <opml>.")
        return 0, failures
    if root.attrib.get("version") != "2.0":
        failures.append(
            f"Root <opml> version is {root.attrib.get('version')!r}, expected \"2.0\"."
        )
        return 0, failures

    body = root.find("body")
    if body is None:
        failures.append("Missing <body> element under <opml>.")
        return 0, failures

    outlines = body.findall(".//outline")
    normalized_url_counter: Counter[str] = Counter()

    for outline in outlines:
        label = outline_label(outline)

        for required_attribute in REQUIRED_OUTLINE_ATTRIBUTES:
            attribute_value = outline.attrib.get(required_attribute, "").strip()
            if not attribute_value:
                failures.append(
                    f"Outline {label}: missing or empty required attribute `{required_attribute}`."
                )

        outline_type = outline.attrib.get("type", "").strip()
        if outline_type != "rss":
            failures.append(
                f"Outline {label}: type is {outline_type!r}, expected \"rss\"."
            )

        category_attribute = outline.attrib.get("category", "").strip()
        if category_attribute:
            tags = [tag.strip() for tag in category_attribute.split(",") if tag.strip()]
            for tag in tags:
                if not is_tag_allowed(tag, open_prefixes, enumerated_tags, exact_tags):
                    failures.append(
                        f"Outline {label}: tag `{tag}` is not allowed by tag-taxonomy.md."
                    )
            if not any(tag.startswith(prefix) for tag in tags for prefix in COVERAGE_PREFIXES):
                failures.append(
                    f"Outline {label}: must carry at least one `/country/*` OR `/topic/*` tag."
                )

        xml_url_attribute = outline.attrib.get("xmlUrl", "").strip()
        if xml_url_attribute:
            normalized_url_counter[normalize_xml_url(xml_url_attribute)] += 1

    for normalized_url, occurrence_count in normalized_url_counter.items():
        if occurrence_count > 1:
            failures.append(f"Duplicate xmlUrl ({occurrence_count} occurrences): {normalized_url}")

    return len(outlines), failures


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate news-feeds OPML against the canonical tag taxonomy."
    )
    parser.add_argument("opml_path", type=Path, help="Path to feeds.opml")
    parser.add_argument(
        "--taxonomy",
        type=Path,
        default=None,
        help="Path to tag-taxonomy.md (defaults to next to the OPML file)",
    )
    parsed_arguments = parser.parse_args()

    taxonomy_path = (
        parsed_arguments.taxonomy
        if parsed_arguments.taxonomy is not None
        else parsed_arguments.opml_path.parent / "tag-taxonomy.md"
    )

    number_of_outlines, failures = validate(parsed_arguments.opml_path, taxonomy_path)

    for failure_message in failures:
        print(f"FAIL: {failure_message}", file=sys.stderr)
    print(f"Validated {number_of_outlines} outlines, {len(failures)} hard-failures.")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
