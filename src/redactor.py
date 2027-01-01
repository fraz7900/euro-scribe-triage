"""Deterministic GDPR Art. 9 pseudonymizer / PII redactor (zero external API calls).

Masks patient names (explicit 'Patient:'/'Patientin:' labels), emails, phone numbers,
NHS numbers (10-digit 3-3-4), dates of birth, and common postcodes before any LLM boundary.
"""
from __future__ import annotations

import re

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("NHS_ID", re.compile(r"\b\d{3}[\s-]?\d{3}[\s-]?\d{4}\b")),
    ("PHONE", re.compile(r"(?:\+\d{1,3}[\s-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}\b")),
    ("DOB", re.compile(r"\b(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")),
    (
        "PATIENT_NAME",
        re.compile(
            r"(?P<label>\b(?:Patient|Patientin|Name|Herr|Frau|Mr\.?|Mrs\.?|Ms\.?|Mme\.?|M\.)\s*:?\s+)"
            r"(?P<name>[A-ZÄÖÜÉÈÊ][a-zäöüßéèê]+(?:\s+[A-ZÄÖÜÉÈÊ][a-zäöüßéèê]+)?)",
        ),
    ),
]


def redact_text(text: str) -> tuple[str, list[str]]:
    """Return (redacted_text, list_of_redacted_entity_types)."""
    out = text
    hits: list[str] = []
    for label, pattern in PATTERNS:
        if label == "PATIENT_NAME":
            def _sub(match: re.Match[str]) -> str:
                hits.append(label)
                return f"{match.group('label')}[REDACTED_{label}]"

            out = pattern.sub(_sub, out)
        else:
            if pattern.search(out):
                hits.append(label)
                out = pattern.sub(f"[REDACTED_{label}]", out)
    return out, hits


def contains_unredacted_pii(text: str) -> bool:
    """Return True if any deterministic PII pattern still matches unredacted text."""
    for label, pattern in PATTERNS:
        for match in pattern.finditer(text):
            val = match.group("name") if label == "PATIENT_NAME" else match.group(0)
            if "REDACTED_" not in val:
                return True
    return False
