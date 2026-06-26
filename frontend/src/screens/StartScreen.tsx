import { useState } from "react";

import { startSession } from "../api";

export default function StartScreen({ onStarted }: { onStarted: (sid: string) => void }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const begin = async () => {
    setBusy(true);
    setError("");
    try {
      const r = await startSession();
      onStarted(r.session_id);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="screen">
      <p>
        Extending CRM entry: <strong>Follow-up visit — Praxis Zentrum Bern</strong>
      </p>
      <p style={{ color: "var(--muted)" }}>
        Speak through a few short questions. The assistant transcribes, structures, and
        produces a CRM-ready XML you can download.
      </p>
      <button className="primary" disabled={busy} onClick={begin}>
        Document a visit
      </button>
      {error && <p className="error">{error}</p>}
    </div>
  );
}
