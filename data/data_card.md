# Data Card — Voice Healthcare Agent

## Datasets

| Layer | Generator | Rows | Schema |
|---|---|---|---|
| Dialogues | `src/voice_healthcare/data.py::make_dialogues` | 10,000+ | `dialogue_id, turn_idx, speaker, transcript, intent, slots_json` |
| PHI redaction | `src/voice_healthcare/data.py::make_phi_examples` | 5,000 | `text, entity_type, span_start, span_end, redacted_text` |

## Intents
`{book, cancel, reschedule, info}` — uniform mix of `book` 35%, `reschedule` 25%, `cancel` 20%, `info` 20%.

## Slots
`patient_name, doctor, department, date, time, mrn, phone`

## PHI entity types
`NAME, MRN, DOB, PHONE` — counts roughly equal across the 5k examples.

## PII / Privacy
All dialogues are synthetic (no real patient text). Names, MRNs, DOBs and phones are sampled from closed dictionaries / templates and contain **no real-world identifiers**.

## Splits
- 80 / 20 stratified per intent and per entity type.

## Reproducing
```bash
python -m voice_healthcare.data
```
Default seed is 42.

## Licensing
Synthetic only. MIT.
