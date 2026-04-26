# Model Card — Voice Healthcare Agent (Non-Clinical)

## Intended use
A scheduling assistant for an outpatient clinic: transcribe a call, classify intent (`book` / `cancel` / `reschedule` / `info`), fill the slots needed to confirm the appointment, redact PHI before any logging, and return a non-clinical disclaimer with every response.

## Out of scope
- Diagnosis, dosage, symptom triage, or any clinical interpretation.
- Insurance pre-authorisation, billing, or prescriptions.

## Components
- TF-IDF + sklearn `LogisticRegression` intent classifier (`intent_clf.pkl`).
- Slot-filling state machine (regex + closed lists).
- Regex + closed-list PHI redactor (NAME / MRN / DOB / PHONE).
- Production replacements (Whisper, Presidio, an LLM planner, Twilio) live in `src/voice_healthcare/` extension points.

## Data
Synthetic only in this repo (`data/processed/dialogues.parquet`, `data/processed/phi_examples.parquet`). Schema in `data/data_card.md`.

## Metrics (held-out, to be filled)
| Metric | Target |
|---|---|
| Intent macro-F1 | ≥ 0.92 |
| Slot joint exact-match | ≥ 0.80 |
| PHI redaction recall (macro) | ≥ 0.95 |
| End-to-end latency p95 (CPU) | ≤ 1 s |

## Safety policy
- Every API response includes the non-clinical disclaimer.
- Clinical-question triggers (`should I take`, `dosage`, `symptoms`, ...) produce `intent="refuse"` and return no appointment payload.
- PHI redaction runs before any text is persisted.

## Limitations
- English-only synthetic dataset; Arabic locale is roadmap.
- Closed-list NAME dictionary; production must use an NER model.
- No discourse modeling; multi-turn context is left to the slot state machine.

## Ownership
- On-call DS: Asad
- Runbook: `mlops/runbook.md`
