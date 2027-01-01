# Regulatory Boundary: Non-SaMD Ambient Scribe vs. SaMD Triage

| Component | Regulatory Classification | Framework Reference | Product Control |
|---|---|---|---|
| **Audio/Text Transcription & Structured Note Drafting** | **Not a Medical Device (Non-SaMD)** when strictly drafting for mandatory clinician review | UK **MHRA AVT clarification** (2025–2026); **NHS AVT Registry** (Jan 2026, 19 suppliers) | Mandatory human-in-the-loop sign-off; zero autonomous EHR writes. |
| **SNOMED CT Coding Suggestions** | **Borderline / Non-SaMD** when presented as editable suggestions with source-quote evidence | UK **MHRA** + **NICE ESF** Tier A/B | Inline verbatim quote citation; clinician accepts or edits each tag. |
| **Automated Referral Urgency Triage** | **SaMD (Class IIa+ potential) & High-Risk AI** | **EU MDR (2017/745)** + **EU AI Act (2024/1689)** + **Digital Omnibus (2026/1744)** *(Annex I deadline: 2 Aug 2028)* + **MDCG 2025-6** | Single MDR Annex II/III technical file; deterministic red-flag floor; full post-market monitoring. |
| **EHR Interoperability & Access Logging** | **EHDS Scope** (if claiming EHR interoperability) | **EHDS Reg. (EU) 2025/327**, **Art. 27** + Annex II *(general app: Mar 2027; Priority Grp 1: Mar 2029)* | HL7 FHIR R4 export + immutable patient-visible access log schema. |
| **EU Health Data Handling** | **Special-Category Data** | **GDPR Article 9** | Edge pseudonymization (`src/redactor.py`), EU-hosted ZDR endpoints (e.g., AWS Frankfurt / Mistral EU). |
