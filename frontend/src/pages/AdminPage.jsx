import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AdminAPI } from "../api/client.js";

export default function AdminPage() {
  const [statusFilter, setStatusFilter] = useState("pending");
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reasonDrafts, setReasonDrafts] = useState({});

  function refresh() {
    setLoading(true);
    AdminAPI.listProfiles(statusFilter || undefined).then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, [statusFilter]);

  async function approve(id) {
    await AdminAPI.moderate(id, "approved");
    refresh();
  }

  async function reject(id) {
    await AdminAPI.moderate(id, "rejected", reasonDrafts[id] || "Does not meet profile guidelines.");
    refresh();
  }

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>Admin — Profile Moderation</h1>
      <p style={{ color: "var(--ink-500)", marginBottom: "var(--space-7)" }}>New profiles only appear in search once approved here.</p>

      <div className="row-sm" style={{ marginBottom: "var(--space-7)" }}>
        {["pending", "approved", "rejected", ""].map((s) => (
          <button key={s || "all"} className={`btn btn-sm ${statusFilter === s ? "btn-primary" : ""}`} onClick={() => setStatusFilter(s)}>
            {s ? s[0].toUpperCase() + s.slice(1) : "All"}
          </button>
        ))}
      </div>

      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">No profiles in this category.</div>}

      <div className="stack-sm">
        {rows.map((p) => (
          <div key={p.id} className="panel panel-body-sm">
            <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
              <div>
                <Link to={`/profile/${p.id}`} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
                  {p.full_name}{p.age ? `, ${p.age}` : ""}
                </Link>
                <div className="profile-card-meta">{[p.gender, p.religion, p.caste, p.city].filter(Boolean).join(" · ")}</div>
                {p.status === "rejected" && p.rejection_reason && <div className="profile-card-meta" style={{ color: "var(--danger)" }}>Reason: {p.rejection_reason}</div>}
              </div>
              {p.status === "pending" && (
                <div className="row-sm">
                  <input
                    className="field-input" style={{ width: 220 }} placeholder="Rejection reason (optional)"
                    value={reasonDrafts[p.id] || ""} onChange={(e) => setReasonDrafts((d) => ({ ...d, [p.id]: e.target.value }))}
                  />
                  <button className="btn btn-sm btn-primary" onClick={() => approve(p.id)}>Approve</button>
                  <button className="btn btn-sm btn-danger" onClick={() => reject(p.id)}>Reject</button>
                </div>
              )}
              {p.status === "approved" && <span className="pill pill-success">Approved</span>}
              {p.status === "rejected" && <span className="pill pill-danger">Rejected</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
