# Data Sources — Voice Healthcare Agent

## Primary

| # | Source | Use | License |
|---|--------|-----|---------|
| 1 | Synthetic dialogue generator at `src/voice_healthcare/data.py::make_dialogues` | Intent + slot training | MIT |
| 2 | Synthetic PHI generator at `src/voice_healthcare/data.py::make_phi_examples` | PHI redaction training + eval | MIT |

## Reference (used to design realistic dialogues / templates)
- HL7 FHIR Appointment resource — slot vocabulary
- Microsoft Presidio entity types (https://github.com/microsoft/presidio) — entity taxonomy
- WHO Patient Engagement Glossary — intent taxonomy

## How to generate
```bash
python -m voice_healthcare.data
# writes data/processed/dialogues.parquet (10,000+ turns) and data/processed/phi_examples.parquet (5,000 rows)
```
