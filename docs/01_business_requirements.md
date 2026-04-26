# Business Requirements — Voice Appointment Booking Agent (Healthcare)

## 1. Problem Statement
Outpatient clinic receptionists in Dubai handle a high call volume that follows a small grammar — `book`, `reschedule`, `cancel`, `info`. The conversations are simple but the calls are recorded and often stored in plain text, which puts PHI (names, MRN, DOB, phone) at unnecessary risk. We need a **non-clinical** voice agent that:
1. Transcribes the call.
2. Classifies the intent and fills the slots required to confirm the appointment.
3. **Redacts PHI** before any logging.
4. Returns an explicit **non-clinical disclaimer** with every response — the system **does not** offer medical advice.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Clinic operations | Receptionist time freed | ≥ 60% of routine bookings handled end-to-end |
| Patient | Fast, non-judgmental booking | < 1s end-to-end perceived latency |
| DPO / Compliance | No PHI in logs | PHI-redaction recall ≥ 95% on held-out |
| Clinical lead | No medical advice from a non-clinical system | Disclaimer in every API + UI response; `info` intent returns scheduling info only |
| Engineering lead | Predictable, replayable system | All transcripts, intents, and slots versioned |

## 3. Business Objectives
1. Intent macro-F1 ≥ **0.92** across the four intent classes.
2. Slot-fill exact-match ≥ **0.86** on the synthetic held-out split.
3. PHI-redaction recall ≥ **0.95** for `NAME`, `MRN`, `DOB`, `PHONE`.
4. Every response carries the non-clinical disclaimer; the planner refuses any clinical question.

## 4. KPIs
| KPI | Target | Baseline |
|-----|--------|----------|
| Intent macro-F1 | ≥ 0.92 | 0.72 |
| Slot exact-match | ≥ 0.86 | 0.55 |
| PHI redaction recall | ≥ 0.95 | 0.81 |
| End-to-end latency (CPU) | ≤ 1 s | 1.4 s |
| % calls handled without escalation | ≥ 60% | n/a |

## 5. Scope
**In:** scheduling intents `{book, cancel, reschedule, info}`; PHI redaction for `NAME / MRN / DOB / PHONE`; FastAPI endpoint `POST /book`; Next.js demo with simulated transcript input.
**Out:** clinical decisions, symptom triage, billing, insurance pre-auth, prescription queries.

## 6. Constraints & Assumptions
- **Non-clinical:** the agent **does not** answer "what should I do about X" - it deflects to a human and returns the disclaimer.
- **PHI:** redaction happens before any storage or logging.
- **Locale:** synthetic dataset is English-only; Arabic locale is a roadmap item.
- **Latency:** sub-second end-to-end on CPU (notebook fallback).

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| PHI leak via raw transcript | Medium | High | Redaction at the boundary; audit shows the redacted text only |
| Patient asks a clinical question | High | Medium | Refusal template + disclaimer; route to human |
| Intent misclassification (cancel vs reschedule) | Medium | Medium | Held-out scorecard + threshold on classifier confidence |
| Date / time ambiguity ("next Tuesday") | High | Low | Slot filler echoes the resolved date for caller confirmation |

## 8. Timeline
- Week 1 — synthetic dialogue + PHI generator; rule baselines
- Week 2 — TF-IDF + LogisticRegression intent classifier; regex PHI redactor; slot filler
- Week 3 — API + UI + disclaimer banner
- Week 4 — model card + content
