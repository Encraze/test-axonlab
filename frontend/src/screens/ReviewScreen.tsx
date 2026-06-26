import type { FinalizeResponse } from "../types";

export default function ReviewScreen({
  result,
  onConfirm,
}: {
  result: FinalizeResponse;
  onConfirm: () => void;
}) {
  const d = result.documentation;
  return (
    <div className="screen">
      <h2>Review</h2>
      <ul>
        <li>
          <strong>Attendee:</strong> {d.attendee.name ?? "—"} · {d.attendee.role ?? "—"} ·{" "}
          {d.attendee.institution ?? "—"}
        </li>
        <li>
          <strong>Summary:</strong> {d.discussion_summary || "—"}
        </li>
        <li>
          <strong>Topics:</strong> {d.topics.join(", ") || "—"}
        </li>
        <li>
          <strong>Follow-ups:</strong>{" "}
          {d.follow_up_actions.map((a) => a.type.replace("_", " ")).join(", ") || "none"}
        </li>
        <li>
          <strong>Assessment:</strong> {d.assessment ?? "—"}
        </li>
      </ul>

      <h3>CRM-ready XML</h3>
      <pre className="xml">{result.xml}</pre>

      <button className="primary" onClick={onConfirm}>
        Confirm
      </button>
    </div>
  );
}
