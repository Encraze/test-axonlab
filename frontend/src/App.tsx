import { useState } from "react";

import DialogScreen from "./screens/DialogScreen";
import DoneScreen from "./screens/DoneScreen";
import ReviewScreen from "./screens/ReviewScreen";
import StartScreen from "./screens/StartScreen";
import type { FinalizeResponse } from "./types";

type Phase = "start" | "dialog" | "review" | "done";

export default function App() {
  const [phase, setPhase] = useState<Phase>("start");
  const [sessionId, setSessionId] = useState("");
  const [result, setResult] = useState<FinalizeResponse | null>(null);

  return (
    <div className="app">
      <h1>Visit Documentation</h1>

      {phase === "start" && (
        <StartScreen
          onStarted={(sid) => {
            setSessionId(sid);
            setPhase("dialog");
          }}
        />
      )}

      {phase === "dialog" && (
        <DialogScreen
          sessionId={sessionId}
          onDone={(r) => {
            setResult(r);
            setPhase("review");
          }}
        />
      )}

      {phase === "review" && result && (
        <ReviewScreen result={result} onConfirm={() => setPhase("done")} />
      )}

      {phase === "done" && (
        <DoneScreen
          sessionId={sessionId}
          onRestart={() => {
            setResult(null);
            setSessionId("");
            setPhase("start");
          }}
        />
      )}
    </div>
  );
}
