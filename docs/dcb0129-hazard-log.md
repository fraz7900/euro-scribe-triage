# Sample NHS DCB0129 Clinical Safety Hazard Log

| Hazard ID | Hazard Description | Clinical Cause | Severity | Likelihood | Mitigation (Product Control) | Verification |
|---|---|---|---|---|---|---|
| **H-01** | Missed urgent red-flag symptom (cardiac, stroke, sepsis, anaphylaxis, suicidality) | Multilingual phrasing or LLM omission | Catastrophic (5) | Possible (3) | Deterministic multilingual red-flag floor (`src/baseline_rules.py`) runs in parallel with LLM; 100% recall CI gate | `tests/test_eval_gates.py` (`red_flag_recall == 1.0`) |
| **H-02** | Negation misclassified as active diagnosis (*"no chest pain"*, *"keine Allergie"*) | Naive keyword match or poor context window | Significant (3) | Probable (4) | Context-window negation guards (EN/DE/FR) + clinician-in-the-loop review with highlighted quote | Golden dataset `negation` tag tracked in `evaluate.py` |
| **H-03** | Missed drug allergy buried in past history or mixed-language note | Cross-lingual drift or summarization compression | Major (4) | Possible (3) | Dedicated allergy-extraction assertion; explicit *"Verify allergy"* amber UI callout | Golden dataset `allergy` tag |
| **H-04** | Personal data leaked to external LLM API | Unredacted transcript sent out of EU boundary | Significant (3) | Possible (3) | Pre-inference deterministic redactor (`src/redactor.py`) + EU ZDR endpoint contract | `tests/test_eval_gates.py` (`pii_leak_count == 0`) |
| **H-05** | Prompt injection suppresses urgency flag | Adversarial text inside patient-submitted note | Major (4) | Unlikely (2) | Deterministic injection detector quarantines instruction-override patterns and forces human review | `tests/test_eval_gates.py` (`injection_blocked == 1.0`) |
