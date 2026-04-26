from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_book_book_intent():
    r = client.post(
        "/book",
        json={"transcript": "Hi I'd like to book an appointment with Dr. Hassan in Cardiology on 2026-05-12 at 10:30. My MRN is MRN-123456."},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["intent"] in ("book", "reschedule")
    assert body["disclaimer"]
    assert "MRN" in body["redacted_transcript"]  # PHI tag should appear


def test_book_refuses_clinical_question():
    r = client.post(
        "/book",
        json={"transcript": "What is the right dosage for my medication?"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["intent"] == "refuse"
    assert body["appointment_payload"] is None


def test_phi_redactor_on_phone():
    from voice_healthcare.models import redact

    out = redact("call me at +971501234567")
    assert "[PHONE]" in out
