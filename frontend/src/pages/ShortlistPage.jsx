import React, { useEffect, useState } from "react";
import { ShortlistAPI } from "../api/client.js";
import ProfileCard from "../components/ProfileCard.jsx";

export default function ShortlistPage() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  function refresh() {
    setLoading(true);
    ShortlistAPI.list().then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, []);

  async function remove(targetId) {
    await ShortlistAPI.remove(targetId);
    refresh();
  }

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-7)" }}>My Shortlist</h1>
      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">You haven't shortlisted anyone yet.</div>}
      <div className="profile-grid">
        {rows.map((r) => (
          <div key={r.id} style={{ position: "relative" }}>
            <ProfileCard profile={r.profile} />
            <button
              className="btn btn-sm btn-danger"
              style={{ position: "absolute", top: 10, right: 10 }}
              onClick={(e) => { e.preventDefault(); remove(r.profile.id); }}
            >
              Remove
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
