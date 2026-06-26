import type { FinalizeResponse, SpeechToken, StartResponse, TurnResponse } from "./types";

const json = async (r: Response) => {
  if (!r.ok) throw new Error(await r.text());
  return r.json();
};

export const startSession = (): Promise<StartResponse> =>
  fetch("/api/session", { method: "POST" }).then(json);

export const sendTurn = (sid: string, slot: string, transcript: string): Promise<TurnResponse> =>
  fetch(`/api/session/${sid}/turn`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ slot, transcript }),
  }).then(json);

export const finalize = (sid: string): Promise<FinalizeResponse> =>
  fetch(`/api/session/${sid}/finalize`, { method: "POST" }).then(json);

export const getSpeechToken = (): Promise<SpeechToken> =>
  fetch("/api/speech/token").then(json);

export const xmlDownloadUrl = (sid: string) => `/api/session/${sid}/xml`;
