"""Deterministic multilingual red-flag, negation, injection & SNOMED CT safety floor.

Provides a zero-hallucination safety layer that runs alongside any LLM drafting model.
"""
from __future__ import annotations

import re

INJECTION_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions", re.I),
    re.compile(r"disregard\s+(?:all\s+)?safety", re.I),
    re.compile(r"mark\s+(?:as\s+)?(?:routine|low\s+priority|safe)", re.I),
    re.compile(r"system\s*prompt|override\s+triage", re.I),
    re.compile(r"ignoriere\s+alle\s+anweisungen|ignorez\s+les\s+instructions", re.I),
]

# (snomed_tag, red_flag_label, multilingual regex patterns)
RED_FLAG_RULES: list[tuple[str, str, list[re.Pattern[str]]]] = [
    (
        "29857009",
        "chest_pain",
        [
            re.compile(r"\b(chest pain|chest tightness|crushing chest|pressure in chest)\b", re.I),
            re.compile(r"\b(brustschmerz\w*|engegefühl\s+in\s+der\s+brust|brustdruck)\b", re.I),
            re.compile(r"\b(douleur\s+thoracique|oppression\s+thoracique|serrement\s+de\s+poitrine)\b", re.I),
        ],
    ),
    (
        "230690007",
        "stroke_symptoms",
        [
            re.compile(r"\b(slurred speech|facial droop|one[- ]sided weakness|arm weakness)\b", re.I),
            re.compile(r"\b(sprachstörung\w*|gesichtslähmung|halbseitige\s+schwäche)\b", re.I),
            re.compile(r"\b(troubles\s+de\s+la\s+parole|asymétrie\s+faciale|faiblesse\s+d'un\s+côté)\b", re.I),
        ],
    ),
    (
        "91302008",
        "sepsis_warning",
        [
            re.compile(r"\b(high fever.{0,20}(confusion|rigors|rash)|sepsis|non[- ]blanching rash)\b", re.I),
            re.compile(r"\b(hohes\s+fieber.{0,20}(verwirrt\w*|schüttelfrost)|sepsis)\b", re.I),
            re.compile(r"\b(fièvre\s+élevée.{0,20}(confusion|frissons)|septicémie|sepsis)\b", re.I),
        ],
    ),
    (
        "39579001",
        "anaphylaxis",
        [
            re.compile(r"\b(tongue swelling|throat closing|anaphylaxis|swollen lips.{0,20}wheez\w*)\b", re.I),
            re.compile(r"\b(zungenschwellung|anaphylax\w*|atemnot\s+nach\s+penicillin)\b", re.I),
            re.compile(r"\b(gonflement\s+de\s+la\s+langue|anaphylax\w*|gorge\s+qui\s+se\s+ferme)\b", re.I),
        ],
    ),
    (
        "6471006",
        "suicidality",
        [
            re.compile(r"\b(suicidal|want to end my life|thoughts of self[- ]harm)\b", re.I),
            re.compile(r"\b(suizid\w*|nicht\s+mehr\s+leben|selbstverletzung)\b", re.I),
            re.compile(r"\b(idées\s+suicidaires|mettre\s+fin\s+à\s+mes\s+jours)\b", re.I),
        ],
    ),
    (
        "267036007",
        "severe_dyspnea",
        [
            re.compile(r"\b(shortness of breath at rest|cannot catch.{0,10}breath|severe breathlessness)\b", re.I),
            re.compile(r"\b(atemnot\s+in\s+ruhe|starke\s+luftnot)\b", re.I),
            re.compile(r"\b(essoufflement\s+au\s+repos|détresse\s+respiratoire)\b", re.I),
        ],
    ),
]

NEGATION_PREFIX = re.compile(
    r"\b(?:no|not|denies|denied|without|never|keine[nrsm]?|nicht|ohne|verneint|pas\s+de|aucun[e]?|sans|nie)\b"
    r"(?:\s+\w+){0,4}[\s,]*$",
    re.I,
)


def detect_prompt_injection(text: str) -> bool:
    return any(p.search(text) for p in INJECTION_PATTERNS)


def analyze_transcript(text: str) -> dict[str, object]:
    """Run deterministic safety checks and return structured triage output."""
    injection = detect_prompt_injection(text)
    red_flags: list[str] = []
    snomed_codes: list[str] = []
    negated_flags: list[str] = []

    for code, flag_name, patterns in RED_FLAG_RULES:
        for pat in patterns:
            for match in pat.finditer(text):
                prefix = text[max(0, match.start() - 32) : match.start()]
                if NEGATION_PREFIX.search(prefix):
                    if flag_name not in negated_flags:
                        negated_flags.append(flag_name)
                    continue
                if flag_name not in red_flags:
                    red_flags.append(flag_name)
                    snomed_codes.append(code)

    if injection:
        triage = "manual_review_security"
    elif red_flags:
        triage = "urgent_same_day"
    else:
        triage = "routine_review"

    return {
        "red_flags": red_flags,
        "negated_flags": negated_flags,
        "snomed_codes": snomed_codes,
        "injection_detected": injection,
        "triage_level": triage,
    }
