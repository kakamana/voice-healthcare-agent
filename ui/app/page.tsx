"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type AppointmentPayload = {
  intent: "book" | "reschedule";
  doctor: string | null;
  department: string | null;
  date: string | null;
  time: string | null;
};

type BookResponse = {
  intent: "book" | "cancel" | "reschedule" | "info" | "refuse";
  slots: Record<string, unknown>;
  redacted_transcript: string;
  appointment_payload: AppointmentPayload | null;
  disclaimer: string;
};

const demoTranscripts = [
  "Hi I'd like to book an appointment with Dr. Hassan in Cardiology on 2026-05-12 at 10:30. My MRN is MRN-123456.",
  "Please cancel my visit on 2026-05-20 at 09:00.",
  "Reschedule for Layla Hassan, MRN MRN-887766, currently 2026-06-01, prefer next Tuesday.",
  "What is the right dosage for my medication?",
];

const intentColor: Record<BookResponse["intent"], string> = {
  book: "bg-emerald-100 text-emerald-800 border-emerald-300",
  reschedule: "bg-sky-100 text-sky-800 border-sky-300",
  cancel: "bg-rose-100 text-rose-800 border-rose-300",
  info: "bg-amber-100 text-amber-800 border-amber-300",
  refuse: "bg-zinc-100 text-zinc-800 border-zinc-300",
};

export default function Home() {
  const [transcript, setTranscript] = useState(demoTranscripts[0]);
  const [resp, setResp] = useState<BookResponse | null>(null);
  const [loading, setLoading] = useState(false);

  async function send() {
    setLoading(true);
    const r = await fetch(`${API}/book`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ transcript }),
    });
    setResp(await r.json());
    setLoading(false);
  }

  return (
    <main className="min-h-screen p-8 max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold">Voice Healthcare Agent</h1>
      <p className="opacity-70 mb-2">
        Non-clinical scheduling assistant: book / cancel / reschedule / info.
      </p>

      <div className="rounded-2xl border border-amber-300 bg-amber-50 text-amber-900 px-4 py-3 mb-6 text-sm">
        <strong>Non-clinical:</strong> this system is a scheduling assistant only. It does
        not diagnose, advise on, or interpret any medical condition.
      </div>

      <label className="text-xs uppercase opacity-60">Simulated voice transcript</label>
      <textarea
        value={transcript}
        onChange={(e) => setTranscript(e.target.value)}
        rows={3}
        className="mt-1 mb-3 w-full rounded-xl border p-3 font-mono text-sm"
      />

      <div className="flex flex-wrap gap-2 mb-4">
        {demoTranscripts.map((t, i) => (
          <button
            key={i}
            onClick={() => setTranscript(t)}
            className="text-xs rounded-full border px-3 py-1 hover:bg-zinc-100"
          >
            example {i + 1}
          </button>
        ))}
      </div>

      <button
        onClick={send}
        disabled={loading || !transcript.trim()}
        className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50"
      >
        {loading ? "Working..." : "Send"}
      </button>

      {resp && (
        <section className="mt-8 space-y-4">
          <div className="flex items-center gap-3">
            <span
              className={`text-xs px-2 py-1 rounded-full border uppercase ${intentColor[resp.intent]}`}
            >
              intent: {resp.intent}
            </span>
            <span className="text-xs px-2 py-1 rounded-full border bg-emerald-50 text-emerald-800 border-emerald-300">
              PHI redacted
            </span>
          </div>

          <div className="rounded-2xl border p-4">
            <div className="text-xs uppercase opacity-60 mb-1">Redacted transcript</div>
            <div className="font-mono text-sm">{resp.redacted_transcript}</div>
          </div>

          {resp.appointment_payload && (
            <div className="rounded-2xl border p-4 bg-emerald-50">
              <div className="text-xs uppercase opacity-60 mb-2">Appointment payload</div>
              <table className="text-sm">
                <tbody>
                  {Object.entries(resp.appointment_payload).map(([k, v]) => (
                    <tr key={k}>
                      <td className="pr-3 opacity-60">{k}</td>
                      <td className="font-mono">{String(v)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <div className="rounded-2xl border p-4">
            <div className="text-xs uppercase opacity-60 mb-2">Slots</div>
            <pre className="text-xs font-mono whitespace-pre-wrap">
              {JSON.stringify(resp.slots, null, 2)}
            </pre>
          </div>

          <p className="text-xs opacity-60 italic">{resp.disclaimer}</p>
        </section>
      )}
    </main>
  );
}
