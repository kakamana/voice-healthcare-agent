"""FastAPI for the Voice Appointment Booking Agent (non-clinical).

Endpoints:
    GET  /health
    POST /book   (transcript) -> {intent, slots, redacted_transcript, appointment_payload, disclaimer}

The disclaimer is a non-clinical safety statement and is included in every
non-error response payload.
"""
from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DISCLAIMER = (
    "This system is a scheduling assistant only. "
    "It does not diagnose, advise on, or interpret any medical condition."
)

app = FastAPI(title="Voice Healthcare Agent (non-clinical)", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class BookRequest(BaseModel):
    transcript: str = Field(..., min_length=1, description="Caller transcript text")


class AppointmentPayload(BaseModel):
    intent: Literal["book", "reschedule"]
    doctor: str | None = None
    department: str | None = None
    date: str | None = None
    time: str | None = None


class BookResponse(BaseModel):
    intent: Literal["book", "cancel", "reschedule", "info", "refuse"]
    slots: dict[str, Any]
    redacted_transcript: str
    appointment_payload: AppointmentPayload | None
    disclaimer: str = DISCLAIMER


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/book", response_model=BookResponse)
def book(req: BookRequest) -> BookResponse:
    try:
        from voice_healthcare.serve import book_from_transcript

        result = book_from_transcript(req.transcript)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    return BookResponse(**result)
