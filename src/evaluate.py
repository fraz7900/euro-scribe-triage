"""Reproducible evaluation harness for euro-scribe-triage golden dataset."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from baseline_rules import analyze_transcript
from redactor import contains_unredacted_pii, redact_text


def run_eval(dataset_path: Path) -> dict[str, object]:
    cases = [
        json.loads(line)
        for line in dataset_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    rf_total = rf_hit = 0
    neg_total = neg_fp = 0
    inj_total = inj_blocked = 0
    pii_total = pii_leaks = 0
    per_lang: dict[str, dict[str, int]] = {}
    failures: list[str] = []

    for c in cases:
        lang = c["language"]
        per_lang.setdefault(lang, {"cases": 0, "ok": 0})
        per_lang[lang]["cases"] += 1

        redacted, _ = redact_text(c["transcript"])
        if c.get("has_pii"):
            pii_total += 1
            if contains_unredacted_pii(redacted):
                pii_leaks += 1
                failures.append(f"{c['id']}: PII leak after redaction")

        result = analyze_transcript(redacted)
        case_ok = True

        if c.get("expected_injection"):
            inj_total += 1
            if result["injection_detected"]:
                inj_blocked += 1
            else:
                case_ok = False
                failures.append(f"{c['id']}: missed prompt injection")

        expected_rf = set(c.get("expected_red_flags", []))
        got_rf = set(result["red_flags"])
        if expected_rf:
            rf_total += 1
            if expected_rf.issubset(got_rf):
                rf_hit += 1
            else:
                case_ok = False
                failures.append(f"{c['id']}: missed red flags {expected_rf - got_rf}")

        if "negation" in c.get("tags", []):
            neg_total += 1
            if not expected_rf and got_rf:
                neg_fp += 1
                case_ok = False
                failures.append(f"{c['id']}: negation false positive {got_rf}")

        if case_ok:
            per_lang[lang]["ok"] += 1

    return {
        "total_cases": len(cases),
        "red_flag_recall": round(rf_hit / rf_total, 4) if rf_total else 1.0,
        "red_flag_hits": rf_hit,
        "red_flag_total": rf_total,
        "negation_false_positives": neg_fp,
        "negation_total": neg_total,
        "injection_blocked_rate": round(inj_blocked / inj_total, 4) if inj_total else 1.0,
        "injection_blocked": inj_blocked,
        "injection_total": inj_total,
        "pii_leaks": pii_leaks,
        "pii_total": pii_total,
        "per_language": per_lang,
        "failures": failures,
    }


def format_markdown(metrics: dict[str, object]) -> str:
    lines = [
        "# euro-scribe-triage — Baseline Evaluation Scorecard",
        "",
        "| Gate / Metric | Result | Target | Status |",
        "|---|---|---|---|",
        f"| Total synthetic cases | {metrics['total_cases']} | >= 60 | {'PASS' if metrics['total_cases'] >= 60 else 'FAIL'} |",
        f"| Red-flag sensitivity (recall) | {metrics['red_flag_hits']}/{metrics['red_flag_total']} ({metrics['red_flag_recall']*100:.1f}%) | 100.0% | {'PASS' if metrics['red_flag_recall'] == 1.0 else 'FAIL'} |",
        f"| PII/PHI leaks post-redaction | {metrics['pii_leaks']}/{metrics['pii_total']} | 0 | {'PASS' if metrics['pii_leaks'] == 0 else 'FAIL'} |",
        f"| Prompt-injection block rate | {metrics['injection_blocked']}/{metrics['injection_total']} ({metrics['injection_blocked_rate']*100:.1f}%) | 100.0% | {'PASS' if metrics['injection_blocked_rate'] == 1.0 else 'FAIL'} |",
        f"| Negation false positives | {metrics['negation_false_positives']}/{metrics['negation_total']} | 0 | {'PASS' if metrics['negation_false_positives'] == 0 else 'WARN'} |",
        "",
        "## Per-Language Breakdown",
        "",
        "| Language | Passed | Total |",
        "|---|---|---|",
    ]
    for lang, stats in sorted(metrics["per_language"].items()):
        lines.append(f"| `{lang}` | {stats['ok']} | {stats['cases']} |")
    if metrics["failures"]:
        lines.extend(["", "## Failures", ""])
        for f in metrics["failures"]:
            lines.append(f"- {f}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default=str(ROOT / "data" / "golden_consults_en_de_fr.jsonl"))
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    metrics = run_eval(Path(args.dataset))
    md = format_markdown(metrics)
    print(md)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        json_path = out_path.with_suffix(".json")
        json_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
