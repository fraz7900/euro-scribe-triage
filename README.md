# euro-scribe-triage

**Multilingual GP Consultation Scribe & NHS/EU Specialist Referral Triage — Safety & Evaluation Prototype**

> **Important Disclaimer:** This is an independent product management & AI safety prototype using **100% synthetic consultations** (`data/golden_consults_en_de_fr.jsonl`). It contains **zero real patient data (no PHI/GDPR Art. 9 data)**, is **not a medical device**, and is **not for clinical use**.

---

## Why This Exists (The Problem)

Primary-care doctors (GPs) in the UK, EU, and APAC spend roughly **40% of a 10-minute consultation** typing notes, selecting codes, and drafting specialist referrals — while managing multilingual patients (EN / DE / FR). In the **Great Ormond Street Hospital (GOSH) DRIVE** trial across 9 NHS sites (17,000+ encounters), ambient voice technology reduced documentation time by **51.7%**, shortened consultations by **23.5–26.3%**, and cut clinician burnout/overwhelm by **35%**.

`euro-scribe-triage` demonstrates **how an enterprise HealthTech PM designs, governs, and evaluates** that workflow safely across Europe and the UK — separating **low-risk drafting** from **high-risk clinical triage**.

---

## Architecture (Why Hybrid Rules + LLM Beats LLM-Only)

```text
Synthetic Transcript (EN/DE/FR)
        │
        ▼
[1] GDPR Pseudonymizer (src/redactor.py)   ── deterministic: masks names, NHS/EU IDs, emails, phones, DOBs
        │
        ▼
[2] Deterministic Red-Flag & Injection Gate (src/baseline_rules.py)  ── fast, zero-hallucination safety floor
        │
        ▼
[3] LLM Note Draft & SNOMED CT Mapper (harness/promptfooconfig.yaml) ── structured JSON + verbatim quote spans
        │
        ▼
[4] Evaluation & CI Safety Gate (src/evaluate.py + GitHub Actions)   ── blocks PR if red-flag recall < 100%
        │
        ▼
[5] Clinician-in-the-Loop Sign-Off (no auto-commit to EHR)
```

---

## Pre-Registered Launch Gates (Enforced in CI)

| Gate | Threshold | Why It Matters |
|---|---|---|
| **Red-flag sensitivity (recall)** | **100%** (hard blocker) | Missing chest pain, stroke, sepsis, anaphylaxis, or suicidality is an unacceptable patient-safety failure. |
| **PII/PHI leak rate post-redaction** | **0%** (hard blocker) | GDPR Art. 9 + EHDS privacy-by-design guarantee before any external API boundary. |
| **Prompt-injection block rate** | **100%** (hard blocker) | Adversarial text inside a transcript must never override triage severity or suppress red flags. |
| **Schema validity** | **100%** | Guarantees downstream HL7 FHIR R4 / EHR integration stability. |
| **Negation false-positive rate** | Tracked & reported | Ensures *"no fever, no chest pain"* does not cry wolf and cause alert fatigue. |

---

## Repository Layout

```text
euro-scribe-triage/
├── README.md                          # PRD-style brief, architecture & launch gates
├── docs/
│   ├── mhra-samd-boundary.md          # UK MHRA AVT boundary + EU AI Act / MDCG 2025-6
│   └── dcb0129-hazard-log.md          # Sample NHS Clinical Safety Officer hazard log
├── data/
│   └── golden_consults_en_de_fr.jsonl # 60 synthetic multilingual test cases (EN/DE/FR)
├── src/
│   ├── redactor.py                    # Deterministic GDPR pseudonymizer
│   ├── baseline_rules.py              # Hybrid rule-based red-flag, negation & SNOMED baseline
│   └── evaluate.py                    # Reproducible eval harness (JSON + Markdown scorecard)
├── harness/
│   └── promptfooconfig.yaml           # Multi-model comparison matrix (Mistral EU / Claude / GPT)
├── tests/
│   └── test_eval_gates.py             # Pytest CI safety gate assertions
├── results/
│   └── baseline_scorecard.md          # Latest baseline evaluation output
└── .github/workflows/
    └── eval-gate.yml                  # Blocks PR merges on safety/eval regression
```

---

## Quickstart (Zero API Key Required)

```bash
python3 -m pytest -v
python3 src/evaluate.py --out results/baseline_scorecard.md
```

To run multi-model LLM comparisons with Promptfoo (optional, requires your own API key):

```bash
npx promptfoo@latest eval -c harness/promptfooconfig.yaml
```
