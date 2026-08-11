import React, { useEffect, useState } from "react";
import { SearchAPI, errorMessage } from "../api/client.js";
import ProfileCard from "../components/ProfileCard.jsx";

export default function TodaysMatchesPage() {
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    SearchAPI.recommendations(12).then(setRows).catch((err) => setError(errorMessage(err, "Could not load recommendations.")));
  }, []);

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>Today's Matches</h1>
      <p style={{ color: "var(--ink-500)", marginBottom: "var(--space-7)" }}>
        Ranked by how well each profile fits the partner preferences on your profile - update them anytime from My Profile.
      </p>

      {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}
      {!rows && !error && <div className="empty-state">Loading…</div>}
      {rows && rows.length === 0 && <div className="empty-state">No matches yet - try widening your partner preferences.</div>}

      <div className="profile-grid">
        {rows && rows.map((p) => <ProfileCard key={p.id} profile={p} />)}
      </div>
    </div>
  );
}
