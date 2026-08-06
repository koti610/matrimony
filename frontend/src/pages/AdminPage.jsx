import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AdminAPI } from "../api/client.js";
import SignupsChart from "../components/SignupsChart.jsx";

const SECTIONS = ["Analytics", "Profiles", "Verifications", "Reports"];

function StatTile({ label, value }) {
  return (
    <div className="panel panel-body-sm" style={{ textAlign: "center" }}>
      <div style={{ fontFamily: "var(--font-display)", fontSize: "var(--text-xl)", color: "var(--maroon-900)" }}>{value}</div>
      <div className="field-hint">{label}</div>
    </div>
  );
}

function Analytics() {
  const [data, setData] = useState(null);

  useEffect(() => { AdminAPI.getAnalytics().then(setData); }, []);

  if (!data) return <div className="empty-state">Loading…</div>;

  return (
    <>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))", gap: "var(--space-5)", marginBottom: "var(--space-8)" }}>
        <StatTile label="Total members" value={data.total_users} />
        <StatTile label="Total profiles" value={data.total_profiles} />
        <StatTile label="Approved" value={data.profiles_by_status.approved || 0} />
        <StatTile label="Pending review" value={data.profiles_by_status.pending || 0} />
        <StatTile label="Verified" value={data.verified_count} />
        <StatTile label="Premium" value={data.premium_count} />
        <StatTile label="Male / Female" value={`${data.gender_breakdown.male || 0} / ${data.gender_breakdown.female || 0}`} />
        <StatTile label="Interests sent" value={data.total_interests} />
        <StatTile label="Messages sent" value={data.total_messages} />
        <StatTile label="Reports pending" value={data.pending_reports} />
      </div>

      <div className="panel panel-body">
        <div className="section-label">Signups - last 30 days</div>
        <SignupsChart data={data.signups_last_30_days} />
      </div>
    </>
  );
}

function ProfileModeration() {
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

  async function togglePremium(row) {
    await AdminAPI.setPremium(row.id, !row.is_premium);
    refresh();
  }

  return (
    <>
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
              <div className="row-sm" style={{ flexWrap: "wrap" }}>
                {p.status === "pending" && (
                  <>
                    <input
                      className="field-input" style={{ width: 220 }} placeholder="Rejection reason (optional)"
                      value={reasonDrafts[p.id] || ""} onChange={(e) => setReasonDrafts((d) => ({ ...d, [p.id]: e.target.value }))}
                    />
                    <button className="btn btn-sm btn-primary" onClick={() => approve(p.id)}>Approve</button>
                    <button className="btn btn-sm btn-danger" onClick={() => reject(p.id)}>Reject</button>
                  </>
                )}
                {p.status === "approved" && <span className="pill pill-success">Approved</span>}
                {p.status === "rejected" && <span className="pill pill-danger">Rejected</span>}
                <button className="btn btn-sm" onClick={() => togglePremium(p)}>
                  {p.is_premium ? "Revoke Premium" : "Grant Premium"}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

function Verifications() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  function refresh() {
    setLoading(true);
    AdminAPI.listVerifications().then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, []);

  async function decide(id, approve) {
    await AdminAPI.setVerification(id, approve);
    refresh();
  }

  return (
    <>
      <p style={{ color: "var(--ink-500)", marginBottom: "var(--space-7)" }}>Members who requested the "Verified" badge.</p>
      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">No pending verification requests.</div>}
      <div className="stack-sm">
        {rows.map((p) => (
          <div key={p.id} className="panel panel-body-sm row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
            <div className="row-sm">
              {p.verification_document_url ? (
                <a href={p.verification_document_url} target="_blank" rel="noreferrer">
                  <img src={p.verification_document_url} alt="Submitted evidence" style={{ width: 60, height: 60, objectFit: "cover", borderRadius: "var(--radius-sm)", border: "1px solid var(--border)" }} />
                </a>
              ) : (
                <span className="field-hint">No document submitted</span>
              )}
              <Link to={`/profile/${p.id}`} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
                {p.full_name}{p.age ? `, ${p.age}` : ""}
              </Link>
            </div>
            <div className="row-sm">
              <button className="btn btn-sm btn-primary" onClick={() => decide(p.id, true)}>Approve</button>
              <button className="btn btn-sm btn-danger" onClick={() => decide(p.id, false)}>Reject</button>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

function Reports() {
  const [statusFilter, setStatusFilter] = useState("pending");
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  function refresh() {
    setLoading(true);
    AdminAPI.listReports(statusFilter || undefined).then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, [statusFilter]);

  async function resolve(id, status) {
    await AdminAPI.resolveReport(id, status);
    refresh();
  }

  return (
    <>
      <div className="row-sm" style={{ marginBottom: "var(--space-7)" }}>
        {["pending", "reviewed", "actioned", ""].map((s) => (
          <button key={s || "all"} className={`btn btn-sm ${statusFilter === s ? "btn-primary" : ""}`} onClick={() => setStatusFilter(s)}>
            {s ? s[0].toUpperCase() + s.slice(1) : "All"}
          </button>
        ))}
      </div>
      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">No reports in this category.</div>}
      <div className="stack-sm">
        {rows.map((r) => (
          <div key={r.id} className="panel panel-body-sm">
            <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
              <div>
                <div>
                  <Link to={`/profile/${r.reported_profile_id}`} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
                    {r.reported?.full_name || "Unknown profile"}
                  </Link>
                  <span className="field-hint"> reported by {r.reporter?.full_name || "unknown"}</span>
                </div>
                <div className="profile-card-meta">Reason: {r.reason.replace(/_/g, " ")}</div>
                {r.details && <div className="profile-card-meta">{r.details}</div>}
              </div>
              {r.status === "pending" ? (
                <div className="row-sm">
                  <button className="btn btn-sm" onClick={() => resolve(r.id, "reviewed")}>Mark reviewed</button>
                  <button className="btn btn-sm btn-danger" onClick={() => resolve(r.id, "actioned")}>Mark actioned</button>
                </div>
              ) : (
                <span className={`pill ${r.status === "actioned" ? "pill-danger" : "pill-muted"}`}>{r.status}</span>
              )}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

export default function AdminPage() {
  const [section, setSection] = useState("Analytics");

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>Admin</h1>
      <div className="row-sm" style={{ marginBottom: "var(--space-7)" }}>
        {SECTIONS.map((s) => (
          <button key={s} className={`btn btn-sm ${section === s ? "btn-primary" : ""}`} onClick={() => setSection(s)}>{s}</button>
        ))}
      </div>
      {section === "Analytics" && <Analytics />}
      {section === "Profiles" && <ProfileModeration />}
      {section === "Verifications" && <Verifications />}
      {section === "Reports" && <Reports />}
    </div>
  );
}
