import { xmlDownloadUrl } from "../api";

export default function DoneScreen({
  sessionId,
  onRestart,
}: {
  sessionId: string;
  onRestart: () => void;
}) {
  return (
    <div className="screen">
      <h2>Documented ✓</h2>
      <p style={{ color: "var(--muted)" }}>
        The contact-planning entry has been extended with your visit documentation.
      </p>
      <a className="primary" href={xmlDownloadUrl(sessionId)} download="contact_planning_entry.xml">
        Download .xml
      </a>
      <button className="secondary" onClick={onRestart}>
        Document another visit
      </button>
    </div>
  );
}
