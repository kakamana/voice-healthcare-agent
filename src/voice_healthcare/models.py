"""Intent classifier, slot extractor, and PHI redactor."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from .features import build_text_pipeline

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

DEPARTMENTS = ["Cardiology", "Dermatology", "Pediatrics", "Orthopedics", "Family Medicine"]
DOCTORS = [
    "Dr. Hassan", "Dr. Khan", "Dr. Ibrahim", "Dr. Saleh", "Dr. Rahman",
    "Dr. Nasser", "Dr. Mansoor", "Dr. Sharif", "Dr. Aziz", "Dr. Said",
]

# Triggers that indicate a clinical question -> refuse + disclaimer
CLINICAL_TRIGGERS = [
    r"\bshould i take\b",
    r"\bdosage\b",
    r"\bsymptoms\b",
    r"\bis it normal\b",
    r"\bdiagnos(?:e|is)\b",
    r"\btreatment for\b",
]

DISCLAIMER = (
    "This system is a scheduling assistant only. "
    "It does not diagnose, advise on, or interpret any medical condition."
)

# ---------- Intent ----------


def train_intent_classifier(texts: pd.Series, labels: pd.Series, C: float = 2.0) -> Pipeline:
    pipe = Pipeline(
        steps=[
            ("text", build_text_pipeline()),
            ("clf", LogisticRegression(max_iter=2000, C=C, n_jobs=1)),
        ]
    )
    pipe.fit(texts.astype(str), labels)
    return pipe


def predict_intent(model: Pipeline, transcript: str) -> str:
    return str(model.predict([transcript])[0])


# ---------- PHI redaction ----------

PHI_PATTERNS = {
    "MRN": re.compile(r"MRN-\d{4,}", re.I),
    "PHONE": re.compile(r"\+?\d[\d\s\-]{6,}\d"),
    "DOB": re.compile(r"\b\d{2}/\d{2}/\d{4}\b"),
}

# Closed-list NAME dictionary (demo). Production swaps this for an NER model.
NAME_DICT = sorted(
    {
        f"{f} {l}"
        for f in [
            "Asad", "Layla", "Omar", "Aisha", "Khalid", "Maryam", "Yusuf", "Fatima",
            "Ahmed", "Noor", "Sara", "Ali", "Hana", "Zainab", "Bilal", "Mariam",
        ]
        for l in [
            "Kamran", "Hassan", "Ali", "Khan", "Ibrahim", "Saleh", "Younes", "Fahad",
            "Rahman", "Malik", "Said", "Aziz", "Nasser", "Mansoor", "Sharif", "Murad",
        ]
    },
    key=len,
    reverse=True,
)


@dataclass
class PHISpan:
    entity_type: str
    start: int
    end: int


def detect_phi(text: str) -> list[PHISpan]:
    spans: list[PHISpan] = []
    for et, pat in PHI_PATTERNS.items():
        for m in pat.finditer(text):
            spans.append(PHISpan(et, m.start(), m.end()))
    # Names: closed-list scan, longest first
    for n in NAME_DICT:
        idx = text.find(n)
        if idx != -1:
            spans.append(PHISpan("NAME", idx, idx + len(n)))
    # Resolve overlaps: keep the first span by start, drop later overlapping
    spans.sort(key=lambda s: (s.start, -(s.end - s.start)))
    out: list[PHISpan] = []
    last_end = -1
    for s in spans:
        if s.start >= last_end:
            out.append(s)
            last_end = s.end
    return out


def redact(text: str, spans: list[PHISpan] | None = None) -> str:
    spans = spans or detect_phi(text)
    if not spans:
        return text
    parts: list[str] = []
    cursor = 0
    for s in spans:
        parts.append(text[cursor:s.start])
        parts.append(f"[{s.entity_type}]")
        cursor = s.end
    parts.append(text[cursor:])
    return "".join(parts)


# ---------- Slot extraction ----------

SLOT_PATTERNS = {
    "date": re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    "time": re.compile(r"\b\d{1,2}:\d{2}\b"),
    "mrn": re.compile(r"MRN-\d{4,}", re.I),
    "phone": re.compile(r"\+?\d[\d\s\-]{6,}\d"),
}


def extract_slots(text: str) -> dict:
    slots: dict = {}
    for slot, pat in SLOT_PATTERNS.items():
        m = pat.search(text)
        if m:
            slots[slot] = m.group(0)
    for d in DOCTORS:
        if d in text:
            slots["doctor"] = d
            break
    for dept in DEPARTMENTS:
        if dept in text:
            slots["department"] = dept
            break
    # Patient name: pick the first NAME PHI hit
    for s in detect_phi(text):
        if s.entity_type == "NAME":
            slots["patient_name"] = text[s.start : s.end]
            break
    return slots


def is_clinical_question(text: str) -> bool:
    low = text.lower()
    return any(re.search(p, low) for p in CLINICAL_TRIGGERS)


# ---------- IO ----------


def save(obj, name: str) -> Path:
    path = MODEL_DIR / name
    joblib.dump(obj, path)
    return path


def load(name: str):
    return joblib.load(MODEL_DIR / name)
