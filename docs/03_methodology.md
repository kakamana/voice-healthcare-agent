# Methodology — Voice Healthcare Agent (Non-Clinical)

> **Stack note (Dataiku compatibility):** production runs Whisper + an LLM planner + Twilio + a Presidio-style PHI redactor. The notebooks demonstrated here use a Dataiku-compatible stand-in: TF-IDF + scikit-learn `LogisticRegression` for intent, a small Python slot-filling state machine, and a regex PHI redactor. Same interface, no GPU.

---

## 1. Pipeline

```
audio (prod)        transcript            intent + slots          redacted transcript
   |                   |                       |                          |
   v                   v                       v                          v
 Whisper          slot extractor         intent classifier        PHI redactor
                                                                 |
                                                                 v
                                                          appointment payload
                                                          + disclaimer
```

Notebook flow starts at the transcript (skip Whisper).

## 2. Intent classifier

We model the four-class intent distribution with a multinomial logistic regression on TF-IDF features.

For class $c$ and bag-of-words vector $x$, the predicted probability is

$$ P(c \mid x) = \frac{\exp(w_c^\top x + b_c)}{\sum_{c'} \exp(w_{c'}^\top x + b_{c'})}. $$

Loss is the cross-entropy with L2 regularisation:

$$ \mathcal{L}(W, b) = -\frac{1}{N}\sum_{i=1}^N \log P(y_i \mid x_i) + \frac{\lambda}{2}\sum_c \|w_c\|_2^2. $$

Inputs: TF-IDF over 1-2 grams, max features 20,000, sublinear TF.

## 3. Slot extractor (state machine)

Slots: `{patient_name, doctor, department, date, time, mrn, phone}`. Each slot is filled either by:
1. A regex (date, time, MRN, phone), or
2. A lookup against a closed list (department, doctor), or
3. A "speaker introduces themselves" heuristic (`patient_name`).

The state machine moves a dialogue from `START -> COLLECT -> CONFIRM -> DONE`, escalating to a human if confidence on any slot drops below threshold.

## 4. PHI redaction

Entity types: `NAME, MRN, DOB, PHONE`. Each entity has a regex (and a closed-list NAME dictionary for the demo). For each entity span $(s, e)$ in transcript $t$, we emit

$$ t' = t_{0:s} + \texttt{[}E\texttt{]} + t_{e:|t|} $$

where $E$ is the entity tag. Recall is measured against the labelled span set in the synthetic 5k examples:

$$ \text{Recall}_E = \frac{|\hat S_E \cap S^*_E|}{|S^*_E|}. $$

## 5. Safety policy (non-clinical)

The planner refuses any clinical question. Trigger phrases include `should I take`, `is it normal`, `dosage`, `symptoms`. On a refusal, the API returns:

```json
{
  "intent": "refuse",
  "slots": {},
  "redacted_transcript": "...",
  "appointment_payload": null,
  "disclaimer": "This system is a scheduling assistant only. ..."
}
```

## 6. Evaluation
- Intent: macro-F1, per-class precision / recall, confusion matrix.
- Slot fill: exact-match per slot and joint exact-match.
- PHI redaction: per-entity precision and recall (target recall ≥ 0.95).
- Latency: p95 end-to-end on a synthetic transcript (target ≤ 1s on CPU for the notebook fallback).

## 7. References
- Devlin et al., *BERT*, 2019 (production replacement for the TF-IDF baseline).
- Microsoft Presidio (https://github.com/microsoft/presidio) — production PHI redactor reference.
- Radford et al., *Whisper*, 2022 (production transcriber).
