"""Synthetic dialogue + PHI-redaction dataset generator.

Outputs:
    data/processed/dialogues.parquet     (>= 10,000 turns)
    data/processed/phi_examples.parquet  (5,000 rows)

Usage:
    python -m voice_healthcare.data
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

INTENTS = ["book", "cancel", "reschedule", "info"]
INTENT_P = [0.35, 0.20, 0.25, 0.20]

DEPARTMENTS = ["Cardiology", "Dermatology", "Pediatrics", "Orthopedics", "Family Medicine"]
DOCTORS = [
    "Dr. Hassan", "Dr. Khan", "Dr. Ibrahim", "Dr. Saleh", "Dr. Rahman",
    "Dr. Nasser", "Dr. Mansoor", "Dr. Sharif", "Dr. Aziz", "Dr. Said",
]
FIRST_NAMES = [
    "Asad", "Layla", "Omar", "Aisha", "Khalid", "Maryam", "Yusuf", "Fatima",
    "Ahmed", "Noor", "Sara", "Ali", "Hana", "Zainab", "Bilal", "Mariam",
]
LAST_NAMES = [
    "Kamran", "Hassan", "Ali", "Khan", "Ibrahim", "Saleh", "Younes", "Fahad",
    "Rahman", "Malik", "Said", "Aziz", "Nasser", "Mansoor", "Sharif", "Murad",
]


# --------------- Templates per intent ---------------

BOOK_TEMPLATES = [
    "Hi I'd like to book an appointment with {doctor} in {department} on {date} at {time}. My MRN is {mrn}.",
    "Hello, this is {name}. Can I get a slot in {department} on {date}? My number is {phone}.",
    "I need to see {doctor} for a follow-up. Could you book me on {date} {time}?",
    "Booking request: {name}, {department}, {date}, {time}, MRN {mrn}.",
]

CANCEL_TEMPLATES = [
    "I want to cancel my appointment on {date} at {time}.",
    "Please cancel the booking for {name}, MRN {mrn}.",
    "Cancel my visit with {doctor} scheduled {date}.",
    "I won't be able to make it on {date}, please cancel.",
]

RESCHEDULE_TEMPLATES = [
    "I'd like to reschedule my appointment from {date} to next week.",
    "Please move my booking with {doctor} on {date} {time} to a later date.",
    "Reschedule for {name}, MRN {mrn}, currently {date}, prefer next {weekday}.",
    "Can we shift my visit to {department} from {date} to {date2}?",
]

INFO_TEMPLATES = [
    "What time does {department} open on {weekday}?",
    "Is {doctor} available next {weekday}?",
    "Where is the {department} clinic located?",
    "Do I need a referral to see {doctor}?",
]

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _date_str(rng):
    base = pd.Timestamp("2026-05-01") + pd.to_timedelta(int(rng.integers(0, 90)), unit="D")
    return base.strftime("%Y-%m-%d")


def _time_str(rng):
    h = int(rng.integers(8, 18))
    m = int(rng.choice([0, 15, 30, 45]))
    return f"{h:02d}:{m:02d}"


def _mrn(rng):
    return f"MRN-{int(rng.integers(100000, 999999))}"


def _phone(rng):
    return f"+9715{int(rng.integers(0, 9))}{int(rng.integers(1000000, 9999999))}"


def _name(rng):
    return f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"


def _fill_one(template: str, rng) -> tuple[str, dict]:
    name = _name(rng)
    doctor = str(rng.choice(DOCTORS))
    department = str(rng.choice(DEPARTMENTS))
    date = _date_str(rng)
    date2 = _date_str(rng)
    time = _time_str(rng)
    mrn = _mrn(rng)
    phone = _phone(rng)
    weekday = str(rng.choice(WEEKDAYS))
    text = template.format(
        name=name, doctor=doctor, department=department,
        date=date, date2=date2, time=time, mrn=mrn, phone=phone, weekday=weekday,
    )
    slots = {
        "patient_name": name if "{name}" in template else None,
        "doctor": doctor if "{doctor}" in template else None,
        "department": department if "{department}" in template else None,
        "date": date if "{date}" in template else None,
        "time": time if "{time}" in template else None,
        "mrn": mrn if "{mrn}" in template else None,
        "phone": phone if "{phone}" in template else None,
    }
    return text, {k: v for k, v in slots.items() if v}


def make_dialogues(n_dialogues: int = 4000, seed: int = 42) -> pd.DataFrame:
    """Each dialogue has 2-4 turns; total turns target >= 10,000."""
    rng = np.random.default_rng(seed)
    rows = []
    dialogue_id = 0
    while len(rows) < 10_000:
        intent = str(rng.choice(INTENTS, p=INTENT_P))
        n_turns = int(rng.integers(2, 5))
        if intent == "book":
            templates = BOOK_TEMPLATES
        elif intent == "cancel":
            templates = CANCEL_TEMPLATES
        elif intent == "reschedule":
            templates = RESCHEDULE_TEMPLATES
        else:
            templates = INFO_TEMPLATES
        for t in range(n_turns):
            speaker = "agent" if t % 2 == 1 else "patient"
            tmpl = str(rng.choice(templates))
            text, slots = _fill_one(tmpl, rng)
            if speaker == "agent":
                text = "Sure, let me confirm that for you."
                slots = {}
            rows.append(
                dict(
                    dialogue_id=dialogue_id,
                    turn_idx=t,
                    speaker=speaker,
                    transcript=text,
                    intent=intent,
                    slots_json=json.dumps(slots),
                )
            )
        dialogue_id += 1

    df = pd.DataFrame(rows)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED / "dialogues.parquet", index=False)
    return df


# --------------- PHI examples ---------------

PHI_TEMPLATES = {
    "NAME": "Hi this is {name} calling about my appointment.",
    "MRN": "My medical record number is {mrn}.",
    "DOB": "My date of birth is {dob}.",
    "PHONE": "You can reach me at {phone}.",
}


def _dob(rng):
    y = int(rng.integers(1950, 2010))
    m = int(rng.integers(1, 13))
    d = int(rng.integers(1, 28))
    return f"{d:02d}/{m:02d}/{y}"


def make_phi_examples(n: int = 5000, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    entity_types = list(PHI_TEMPLATES.keys())
    for _ in range(n):
        et = str(rng.choice(entity_types))
        if et == "NAME":
            value = _name(rng)
        elif et == "MRN":
            value = _mrn(rng)
        elif et == "DOB":
            value = _dob(rng)
        else:
            value = _phone(rng)
        text = PHI_TEMPLATES[et].format(
            name=value if et == "NAME" else "",
            mrn=value if et == "MRN" else "",
            dob=value if et == "DOB" else "",
            phone=value if et == "PHONE" else "",
        )
        start = text.index(value)
        end = start + len(value)
        redacted = text[:start] + f"[{et}]" + text[end:]
        rows.append(
            dict(
                text=text,
                entity_type=et,
                span_start=start,
                span_end=end,
                redacted_text=redacted,
            )
        )
    df = pd.DataFrame(rows)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED / "phi_examples.parquet", index=False)
    return df


if __name__ == "__main__":
    d = make_dialogues()
    p = make_phi_examples()
    print(f"wrote {len(d):,} dialogue turns and {len(p):,} PHI examples")
