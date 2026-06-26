export type FollowUpType = "send_quote" | "call_back" | "demo" | "no_follow_up" | "other";
export type Assessment = "positive" | "neutral" | "critical";

export interface Attendee {
  name: string | null;
  role: string | null;
  institution: string | null;
}

export interface FollowUpAction {
  type: FollowUpType;
  detail: string | null;
}

export interface VisitDocumentation {
  attendee: Attendee;
  discussion_summary: string;
  topics: string[];
  follow_up_actions: FollowUpAction[];
  assessment: Assessment | null;
  raw_transcripts: Record<string, string>;
}

export interface StartResponse {
  session_id: string;
  next_question: string;
  slot: string;
}

export interface TurnResponse {
  next_question: string | null;
  slot: string | null;
  done: boolean;
}

export interface FinalizeResponse {
  documentation: VisitDocumentation;
  xml: string;
}

export interface SpeechToken {
  token: string;
  region: string;
}
