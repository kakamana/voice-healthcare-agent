# Feasibility Study — Voice Healthcare Agent

## 1. Data feasibility
- Synthetic dialogues at `src/voice_healthcare/data.py`:
  - **10,000+ turns** over `dialogue_id, turn_idx, speaker, transcript, intent, slots_json`
  - 4 intents `{book, cancel, reschedule, info}` with templated lexical variation
- **5,000 PHI-redaction examples** at `(text, entity_type, span_start, span_end, redacted_text)` — entity types `{NAME, MRN, DOB, PHONE}`.

## 2. Technical feasibility
- **Production stack:** Whisper transcription, an LLM planner that emits structured JSON for intent + slots, a Presidio-style PHI redactor, and Twilio for the call leg.
- **Notebook fallback (Dataiku-friendly):** TF-IDF + sklearn `LogisticRegression` for intent, a small slot-filling state machine, and a regex PHI redactor.
- **Compute:** CPU; the fallback model trains in seconds.

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1x small container | ~$8 |
| Twilio (per minute, prod only) | ~$0.013/min |
| **Notebook / dev** | **~$8 / mo** |

## 4. Operational feasibility
- **Retraining:** weekly on the rolling synthetic set; quarterly on real (de-identified) transcripts in production.
- **Monitoring:** intent confusion matrix + PHI-redaction recall on a labelled trickle.
- **Safety:** disclaimer in every response payload and UI screen.

## 5. Ethical / legal feasibility
- **Non-clinical scope** is enforced at the planner: any clinical-question intent returns a deflect-to-human response and the disclaimer.
- **PHI redaction** before logging satisfies the privacy constraint.
- **Auditability:** redacted transcripts and resolved slots are persisted; raw audio is not.

## 6. Recommendation
**Go.** The scope is narrow and self-contained, the safety property (non-clinical, PHI-redacted) is enforceable at the API boundary, and the fallback stack is CPU-runnable for the notebooks and Dataiku users.
