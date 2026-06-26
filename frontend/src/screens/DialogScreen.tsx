import { useEffect, useRef, useState } from "react";

import { finalize, sendTurn } from "../api";
import { cancelListening, listenOnce, speak } from "../speech";
import type { FinalizeResponse } from "../types";

type DialogPhase = "speaking" | "listening" | "thinking";

export default function DialogScreen({
  sessionId,
  onDone,
}: {
  sessionId: string;
  onDone: (r: FinalizeResponse) => void;
}) {
  const [slot, setSlot] = useState("attendee");
  const [question, setQuestion] = useState(
    "Who did you meet with? Please say their name, their role, and the practice or institution."
  );
  const [partial, setPartial] = useState("");
  const [phase, setPhase] = useState<DialogPhase>("speaking");
  const [error, setError] = useState("");
  const started = useRef(false);

  const runSlot = async (curSlot: string, curQuestion: string) => {
    try {
      setSlot(curSlot);
      setQuestion(curQuestion);
      setPhase("speaking");
      setPartial("");
      try {
        await speak(curQuestion);
      } catch {
        // TTS is best-effort; continue to listening even if it fails.
      }

      setPhase("listening");
      const transcript = await listenOnce({ onPartial: setPartial });

      setPhase("thinking");
      const resp = await sendTurn(sessionId, curSlot, transcript);
      if (resp.done) {
        const fr = await finalize(sessionId);
        onDone(fr);
      } else {
        runSlot(resp.slot!, resp.next_question!);
      }
    } catch (e) {
      setError(String(e));
    }
  };

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    runSlot(slot, question);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="screen">
      <div className="slot-indicator">{slot.replace("_", " ")}</div>
      <p className="question">{question}</p>
      <div className="transcript">
        {partial || (phase === "listening" ? "Listening…" : "")}
      </div>
      <div className="status">{phase}</div>
      {phase === "listening" && (
        <button className="secondary" onClick={cancelListening}>
          Done / Next
        </button>
      )}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
