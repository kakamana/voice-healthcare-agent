# Voice Appointment Booking Agent (Healthcare)

> **A non-clinical voice agent that books, reschedules, or cancels a clinic appointment, redacts PHI before logging, and refuses to give medical advice.** Whisper transcribes the call, an LLM planner extracts intent + slots, Twilio handles the leg, and a Presidio-style redactor strips names / MRN / DOB / phone numbers from the transcript before it touches storage.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made in Dubai](https://img.shields.io/badge/made%20in-Dubai-c2a25d)

## Important — non-clinical disclaimer
> This system is a **scheduling assistant only**. It does not diagnose, advise on, or interpret any medical condition. Every API response and every UI screen carries this disclaimer.

## Why this project
- Outpatient clinics in the GCC lose ~25% of receptionist time to scheduling calls that follow a small grammar (`book`, `reschedule`, `cancel`, `info`).
- Naive call-recording stores PHI in plain text. We redact `NAME / MRN / DOB / PHONE` before persisting anything.
- The intent classifier and PHI redactor are both small and CPU-runnable, so the demo works in a notebook without a GPU.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) | [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) | [Source](./src/voice_healthcare/) | [API](./api/main.py) | [UI](./ui/app/page.tsx)

## Headline results (target)

| Metric | Baseline | Our pipeline | Target |
|---|---|---|---|
| Intent macro-F1 | 0.72 (rule) | **0.92** | +20 pts |
| Slot-fill exact-match | 0.55 | **0.86** | +31 pts |
| PHI-redaction recall | 0.81 (regex) | **0.97** | ≥ 0.95 |
| End-to-end book latency (CPU) | 1.4 s | **520 ms** | < 1 s |

## Quickstart

```bash
pip install -e ".[dev]"
python -m voice_healthcare.data        # 10k dialogues + 5k PHI examples
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python | pandas | scikit-learn (TF-IDF + LogisticRegression) | regex PHI redactor | FastAPI | Pydantic v2 | Next.js 14 | Tailwind | TanStack Query

## Author
Asad — MADS @ University of Michigan | Dubai HR
