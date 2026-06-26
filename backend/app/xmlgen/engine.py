from __future__ import annotations

import re
from pathlib import Path

from lxml import etree

from app.models import VisitDocumentation

_HERE = Path(__file__).parent
_PLACEHOLDER = re.compile(r"^\s*\{\{.*\}\}\s*$")


class DiffGuardError(Exception):
    """Raised when rendering would alter a node that already held a real value."""


def load_existing_entry() -> str:
    return (_HERE / "existing_entry.xml").read_text(encoding="utf-8")


def is_empty_or_placeholder(text: str | None) -> bool:
    if text is None:
        return True
    if text.strip() == "":
        return True
    return bool(_PLACEHOLDER.match(text))


def _summary_paragraph(doc: VisitDocumentation) -> str:
    parts: list[str] = []
    if doc.discussion_summary.strip():
        parts.append(doc.discussion_summary.strip())
    if doc.follow_up_actions:
        acts = "; ".join(
            a.type.replace("_", " ") + (f" ({a.detail})" if a.detail else "")
            for a in doc.follow_up_actions
        )
        parts.append(f"Follow-up: {acts}.")
    if doc.assessment:
        parts.append(f"Assessment: {doc.assessment}.")
    return " ".join(parts)


def _set_if_empty(root: etree._Element, path: str, value: str | None) -> None:
    if not value:
        return
    el = root.find(path)
    if el is not None and is_empty_or_placeholder(el.text):
        el.text = value


def _build_visit_documentation(doc: VisitDocumentation, generated_at: str) -> etree._Element:
    vd = etree.Element("visit_documentation")

    att = etree.SubElement(vd, "attendee")
    etree.SubElement(att, "name").text = doc.attendee.name or ""
    etree.SubElement(att, "role").text = doc.attendee.role or ""
    etree.SubElement(att, "institution").text = doc.attendee.institution or ""

    etree.SubElement(vd, "discussion_summary").text = doc.discussion_summary

    topics = etree.SubElement(vd, "topics")
    for t in doc.topics:
        etree.SubElement(topics, "topic").text = t

    actions = etree.SubElement(vd, "follow_up_actions")
    for a in doc.follow_up_actions:
        ael = etree.SubElement(actions, "action", type=a.type)
        ael.text = a.detail or ""

    if doc.assessment:
        etree.SubElement(vd, "assessment").text = doc.assessment

    meta = etree.SubElement(vd, "metadata")
    etree.SubElement(meta, "generated_at").text = generated_at
    etree.SubElement(meta, "source").text = "voice_assistant"
    etree.SubElement(meta, "language").text = "en-US"
    return vd


def _snapshot_populated(root: etree._Element) -> dict[str, str]:
    """Map element-path -> text for every leaf that already had a real value."""
    snap: dict[str, str] = {}
    tree = etree.ElementTree(root)
    for el in root.iter():
        if len(el) == 0 and not is_empty_or_placeholder(el.text):
            snap[tree.getpath(el)] = el.text
    return snap


def render(existing_xml: str, doc: VisitDocumentation, generated_at: str) -> str:
    parser = etree.XMLParser(remove_blank_text=True)
    root = etree.fromstring(existing_xml.encode(), parser)

    before = _snapshot_populated(root)

    # Fill-if-empty existing fields the voice provides.
    _set_if_empty(root, "contact_person/name", doc.attendee.name)
    _set_if_empty(root, "notes", _summary_paragraph(doc))

    # Append exactly one new block.
    root.append(_build_visit_documentation(doc, generated_at))

    # Diff guard: every previously-populated leaf must be unchanged.
    for path, value in before.items():
        found = root.xpath(path)
        if not found or found[0].text != value:
            raise DiffGuardError(f"populated node changed: {path}")

    etree.indent(root, space="  ")
    return etree.tostring(root, pretty_print=True, encoding="unicode")
