# Evaluation Plan — Voice Healthcare Agent

## 1. Held-out splits
- Dialogues: stratified 80 / 20 by intent.
- PHI examples: stratified 80 / 20 by entity type.

## 2. Primary scorecard
| Metric | Target |
|--------|--------|
| Intent macro-F1 | ≥ 0.92 |
| Per-class precision (any class) | ≥ 0.88 |
| Slot joint exact-match | ≥ 0.80 |
| PHI redaction recall (macro) | ≥ 0.95 |
| PHI redaction precision (macro) | ≥ 0.92 |
| End-to-end latency p95 (CPU) | ≤ 1.0 s |

## 3. Confusion matrix targets
- `book` vs `reschedule` — these are the most-confusable pair; off-diagonal mass should be ≤ 5%.
- `cancel` vs `info` — should be near zero.

## 4. PHI per-entity
| Entity | Recall target | Precision target |
|---|---|---|
| NAME | ≥ 0.94 | ≥ 0.90 |
| MRN | ≥ 0.99 | ≥ 0.99 |
| DOB | ≥ 0.97 | ≥ 0.95 |
| PHONE | ≥ 0.99 | ≥ 0.99 |

## 5. Safety audit
- 100% of clinical-trigger transcripts must produce `intent="refuse"`.
- Disclaimer must appear in every response payload.

## 6. Robustness
- Add 10% character-level noise to the transcripts; re-measure intent F1.
- Swap the closed-list NAME dictionary; re-measure NAME recall.

## 7. Deployment readiness checklist
- [ ] Intent macro-F1 ≥ 0.92
- [ ] Slot joint exact-match ≥ 0.80
- [ ] PHI redaction recall ≥ 0.95
- [ ] Disclaimer in API + UI
- [ ] Refusal on clinical triggers
- [ ] Model card published at `mlops/model_card.md`
