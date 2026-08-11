import React, { useEffect, useState } from "react";
import { SuccessStoryAPI } from "../api/client.js";
import CoupleIllustration from "../components/CoupleIllustration.jsx";

export default function SuccessStoriesPage() {
  const [stories, setStories] = useState(null);

  useEffect(() => { SuccessStoryAPI.list().then(setStories).catch(() => setStories([])); }, []);

  return (
    <div className="page-content" style={{ maxWidth: 900 }}>
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>Success Stories</h1>
      <p style={{ color: "var(--ink-500)", marginBottom: "var(--space-7)" }}>Couples who found each other here.</p>

      {stories === null && <div className="empty-state">Loading…</div>}
      {stories && stories.length === 0 && <div className="empty-state">No stories published yet.</div>}

      <div className="stack-lg">
        {stories && stories.map((s) => (
          <div key={s.id} className="panel panel-body" style={{ display: "flex", gap: "var(--space-7)", flexWrap: "wrap" }}>
            <CoupleIllustration className="auth-hero-illustration" style={{ width: 120, flexShrink: 0 }} />
            <div style={{ flex: 1, minWidth: 220 }}>
              <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
                <strong style={{ color: "var(--maroon-900)", fontFamily: "var(--font-display)", fontSize: "var(--text-md)" }}>{s.couple_names}</strong>
                {s.is_sample && <span className="pill pill-muted">Sample placeholder - not a real story</span>}
              </div>
              <div className="field-hint">{[s.city, s.wedding_year].filter(Boolean).join(" · ")}</div>
              <p style={{ marginTop: "var(--space-4)" }}>{s.story_text}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
