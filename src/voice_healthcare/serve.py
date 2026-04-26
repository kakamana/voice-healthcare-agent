"""Inference wrapper used by the FastAPI layer."""
from __future__ import annotations

from functools import lru_cache

from . import models


@lru_cache(maxsize=1)
def _load_intent():
    try:
        return models.load("intent_clf.pkl")
    except FileNotFoundError:
        return None


def book_from_transcript(transcript: str) -> dict:
    """End-to-end: clinical-question check -> intent -> slots -> PHI redaction -> payload."""
    if models.is_clinical_question(transcript):
        return {
            "intent": "refuse",
            "slots": {},
            "redacted_transcript": models.redact(transcript),
            "appointment_payload": None,
            "disclaimer": models.DISCLAIMER,
        }

    clf = _load_intent()
    if clf is None:
        # Tiny rule fallback so the API works pre-training
        low = transcript.lower()
        if "cancel" in low:
            intent = "cancel"
        elif "reschedule" in low or "move" in low or "shift" in low:
            intent = "reschedule"
        elif "book" in low or "appointment" in low:
            intent = "book"
        else:
            intent = "info"
    else:
        intent = models.predict_intent(clf, transcript)

    slots = models.extract_slots(transcript)
    redacted = models.redact(transcript)
    payload = None
    if intent in ("book", "reschedule"):
        payload = {
            "intent": intent,
            "doctor": slots.get("doctor"),
            "department": slots.get("department"),
            "date": slots.get("date"),
            "time": slots.get("time"),
        }
    return {
        "intent": intent,
        "slots": slots,
        "redacted_transcript": redacted,
        "appointment_payload": payload,
        "disclaimer": models.DISCLAIMER,
    }
