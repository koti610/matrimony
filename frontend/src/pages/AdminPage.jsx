import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { AdminAPI } from "../api/client.js";
import SignupsChart from "../components/SignupsChart.jsx";
import RevenueChart from "../components/RevenueChart.jsx";

const SECTIONS = ["Analytics", "Payments", "Profiles", "Verifications", "Reports", "Success Stories", "Users", "Support"];
const PLAN_FILTERS = ["", "gold", "diamond", "platinum"];
const GATEWAY_FILTERS = ["", "simulated", "razorpay"];

// Profile links from admin tabs carry the current tab in the query string
// (?from=admin&tab=Users) so ProfileDetailPage can render a "Back to Users"
// link that returns to the right tab - plain browser back can't, since
// AdminPage's tab is local state that resets to Analytics on remount.
function profileLink(id, section) {
  return `/profile/${id}?from=admin&tab=${encodeURIComponent(section)}`;
}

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

function formatINR(amount) {
  return `₹${(amount || 0).toLocaleString("en-IN")}`;
}

function Payments() {
  const [summary, setSummary] = useState(null);
  const [q, setQ] = useState("");
  const [planTier, setPlanTier] = useState("");
  const [gateway, setGateway] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState({ total: 0, rows: [] });
  const [loading, setLoading] = useState(true);
  const pageSize = 20;

  useEffect(() => { AdminAPI.getPaymentsSummary().then(setSummary); }, []);

  function refresh() {
    setLoading(true);
    AdminAPI.listPayments({
      q: q || undefined, plan_tier: planTier || undefined, gateway: gateway || undefined,
      date_from: dateFrom || undefined, date_to: dateTo || undefined,
      page, page_size: pageSize,
    }).then(setData).finally(() => setLoading(false));
  }
  useEffect(refresh, [page]); // eslint-disable-line react-hooks/exhaustive-deps

  function applyFilters(e) {
    e.preventDefault();
    if (page === 1) refresh(); else setPage(1);
  }

  const totalPages = Math.max(1, Math.ceil(data.total / pageSize));

  return (
    <>
      {!summary && <div className="empty-state">Loading…</div>}
      {summary && (
        <>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))", gap: "var(--space-5)", marginBottom: "var(--space-8)" }}>
            <StatTile label="Today" value={formatINR(summary.total_today)} />
            <StatTile label="This week" value={formatINR(summary.total_this_week)} />
            <StatTile label="This month" value={formatINR(summary.total_this_month)} />
            <StatTile label="This year" value={formatINR(summary.total_this_year)} />
            <StatTile label="All-time" value={formatINR(summary.total_all_time)} />
            <StatTile label="Transactions" value={summary.total_transactions} />
          </div>

          <div className="panel panel-body" style={{ marginBottom: "var(--space-8)" }}>
            <div className="section-label">Revenue - last 30 days</div>
            <RevenueChart data={summary.revenue_last_30_days} />
          </div>

          {Object.keys(summary.revenue_by_plan).length > 0 && (
            <div className="panel panel-body" style={{ marginBottom: "var(--space-8)" }}>
              <div className="section-label">Revenue by plan</div>
              <div className="row-sm" style={{ flexWrap: "wrap" }}>
                {Object.entries(summary.revenue_by_plan).map(([tier, v]) => (
                  <div key={tier} className="pill pill-muted" style={{ textTransform: "capitalize" }}>
                    {tier}: {formatINR(v.amount_inr)} ({v.count} txn{v.count === 1 ? "" : "s"})
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      <form className="row-sm" style={{ marginBottom: "var(--space-6)", flexWrap: "wrap" }} onSubmit={applyFilters}>
        <input className="field-input" style={{ maxWidth: 240 }} placeholder="Search by email or name" value={q} onChange={(e) => setQ(e.target.value)} />
        <select className="field-select" style={{ maxWidth: 160 }} value={planTier} onChange={(e) => setPlanTier(e.target.value)}>
          {PLAN_FILTERS.map((p) => <option key={p || "all"} value={p}>{p ? p[0].toUpperCase() + p.slice(1) : "All plans"}</option>)}
        </select>
        <select className="field-select" style={{ maxWidth: 160 }} value={gateway} onChange={(e) => setGateway(e.target.value)}>
          {GATEWAY_FILTERS.map((g) => <option key={g || "all"} value={g}>{g ? g[0].toUpperCase() + g.slice(1) : "All gateways"}</option>)}
        </select>
        <input type="date" className="field-input" style={{ maxWidth: 160 }} value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
        <input type="date" className="field-input" style={{ maxWidth: 160 }} value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
        <button className="btn btn-sm btn-primary" type="submit">Filter</button>
      </form>

      {loading && <div className="empty-state">Loading…</div>}
      {!loading && data.rows.length === 0 && <div className="empty-state">No payments found.</div>}
      {!loading && data.rows.length > 0 && (
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "var(--text-sm)" }}>
            <thead>
              <tr style={{ textAlign: "left", color: "var(--ink-500)" }}>
                <th style={{ padding: "6px 8px" }}>Date</th>
                <th style={{ padding: "6px 8px" }}>Member</th>
                <th style={{ padding: "6px 8px" }}>Plan</th>
                <th style={{ padding: "6px 8px" }}>Amount</th>
                <th style={{ padding: "6px 8px" }}>Status</th>
                <th style={{ padding: "6px 8px" }}>Gateway</th>
                <th style={{ padding: "6px 8px" }}>Reference</th>
              </tr>
            </thead>
            <tbody>
              {data.rows.map((r) => (
                <tr key={r.id} style={{ borderTop: "1px solid var(--border)" }}>
                  <td style={{ padding: "6px 8px", whiteSpace: "nowrap" }}>{new Date(r.created_at).toLocaleString()}</td>
                  <td style={{ padding: "6px 8px" }}>
                    {r.profile_id ? (
                      <Link to={profileLink(r.profile_id, "Payments")} style={{ color: "var(--maroon-900)", fontWeight: 600, textDecoration: "none" }}>
                        {r.profile_full_name || r.user_email}
                      </Link>
                    ) : (
                      r.user_email
                    )}
                    <div className="profile-card-meta">{r.user_email}</div>
                  </td>
                  <td style={{ padding: "6px 8px", textTransform: "capitalize" }}>{r.plan_tier}</td>
                  <td style={{ padding: "6px 8px", fontWeight: 600 }}>{formatINR(r.amount_inr)}</td>
                  <td style={{ padding: "6px 8px" }}>
                    <span className={`pill ${r.status.includes("success") || r.status === "paid" ? "pill-success" : "pill-danger"}`}>{r.status}</span>
                  </td>
                  <td style={{ padding: "6px 8px", textTransform: "capitalize" }}>{r.gateway}</td>
                  <td style={{ padding: "6px 8px", color: "var(--ink-500)" }}>{r.gateway_payment_id || r.gateway_order_id || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="row-sm" style={{ marginTop: "var(--space-5)", justifyContent: "space-between" }}>
            <span className="field-hint">Page {page} of {totalPages} · {data.total} total payment{data.total === 1 ? "" : "s"}</span>
            <div className="row-sm">
              <button className="btn btn-sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
              <button className="btn btn-sm" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>Next</button>
            </div>
          </div>
        </div>
      )}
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
                <Link to={profileLink(p.id, "Profiles")} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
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
                <button className="btn btn-sm" onClick={() => togglePremium(p)} title={p.is_premium ? "" : "Comps a Gold plan (credits + 30-day expiry) at no charge"}>
                  {p.is_premium ? "Revoke Premium" : "Grant Premium (Gold, free)"}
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
              <Link to={profileLink(p.id, "Verifications")} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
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
                  <Link to={profileLink(r.reported_profile_id, "Reports")} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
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

function SuccessStories() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({ couple_names: "", story_text: "", wedding_year: "", city: "" });

  function refresh() {
    setLoading(true);
    AdminAPI.listSuccessStories().then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, []);

  async function create(e) {
    e.preventDefault();
    await AdminAPI.createSuccessStory(form);
    setForm({ couple_names: "", story_text: "", wedding_year: "", city: "" });
    refresh();
  }

  async function remove(id) {
    await AdminAPI.deleteSuccessStory(id);
    refresh();
  }

  return (
    <>
      <form onSubmit={create} className="panel panel-body-sm" style={{ marginBottom: "var(--space-7)" }}>
        <div className="section-label">Add a real success story</div>
        <div className="form-grid">
          <div className="field-group">
            <label className="field-label">Couple names</label>
            <input className="field-input" required value={form.couple_names} onChange={(e) => setForm((f) => ({ ...f, couple_names: e.target.value }))} />
          </div>
          <div className="field-group">
            <label className="field-label">City</label>
            <input className="field-input" value={form.city} onChange={(e) => setForm((f) => ({ ...f, city: e.target.value }))} />
          </div>
          <div className="field-group">
            <label className="field-label">Wedding year</label>
            <input className="field-input" value={form.wedding_year} onChange={(e) => setForm((f) => ({ ...f, wedding_year: e.target.value }))} />
          </div>
        </div>
        <div className="field-group">
          <label className="field-label">Story</label>
          <textarea className="field-textarea" rows={3} required value={form.story_text} onChange={(e) => setForm((f) => ({ ...f, story_text: e.target.value }))} />
        </div>
        <button className="btn btn-sm btn-primary" type="submit">Publish</button>
      </form>

      {loading && <div className="empty-state">Loading…</div>}
      <div className="stack-sm">
        {rows.map((s) => (
          <div key={s.id} className="panel panel-body-sm row-sm" style={{ justifyContent: "space-between" }}>
            <div>
              <strong>{s.couple_names}</strong> {s.is_sample && <span className="pill pill-muted">sample</span>}
              <div className="profile-card-meta">{s.story_text}</div>
            </div>
            <button className="btn btn-sm btn-danger" onClick={() => remove(s.id)}>Delete</button>
          </div>
        ))}
      </div>
    </>
  );
}

function UserPaymentHistory({ userId }) {
  const [orders, setOrders] = useState(null);

  useEffect(() => {
    AdminAPI.listUserOrders(userId).then(setOrders).catch(() => setOrders([]));
  }, [userId]);

  if (orders === null) return <div className="field-hint">Loading payment history…</div>;
  if (orders.length === 0) return <div className="field-hint">No payments on record.</div>;

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "var(--text-sm)" }}>
        <thead>
          <tr style={{ textAlign: "left", color: "var(--ink-500)" }}>
            <th style={{ padding: "4px 8px" }}>Date</th>
            <th style={{ padding: "4px 8px" }}>Plan</th>
            <th style={{ padding: "4px 8px" }}>Amount</th>
            <th style={{ padding: "4px 8px" }}>Duration</th>
            <th style={{ padding: "4px 8px" }}>Status</th>
            <th style={{ padding: "4px 8px" }}>Gateway</th>
            <th style={{ padding: "4px 8px" }}>Reference</th>
          </tr>
        </thead>
        <tbody>
          {orders.map((o) => (
            <tr key={o.id} style={{ borderTop: "1px solid var(--border)" }}>
              <td style={{ padding: "4px 8px" }}>{new Date(o.created_at).toLocaleString()}</td>
              <td style={{ padding: "4px 8px", textTransform: "capitalize" }}>{o.plan_tier}</td>
              <td style={{ padding: "4px 8px", fontWeight: 600 }}>{formatINR(o.amount_inr)}</td>
              <td style={{ padding: "4px 8px" }}>{o.duration_days} days</td>
              <td style={{ padding: "4px 8px" }}>
                <span className={`pill ${o.status.includes("success") || o.status === "paid" ? "pill-success" : "pill-danger"}`}>{o.status}</span>
              </td>
              <td style={{ padding: "4px 8px", textTransform: "capitalize" }}>{o.gateway}</td>
              <td style={{ padding: "4px 8px", color: "var(--ink-500)" }}>{o.gateway_payment_id || o.gateway_order_id || "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Users() {
  const [q, setQ] = useState("");
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);

  function refresh() {
    setLoading(true);
    AdminAPI.listUsers(q).then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, []); // eslint-disable-line react-hooks/exhaustive-deps

  async function toggle(u) {
    await AdminAPI.suspendUser(u.id, !u.is_active);
    refresh();
  }

  return (
    <>
      <form className="row-sm" style={{ marginBottom: "var(--space-7)" }} onSubmit={(e) => { e.preventDefault(); refresh(); }}>
        <input className="field-input" style={{ maxWidth: 320 }} placeholder="Search by email or phone" value={q} onChange={(e) => setQ(e.target.value)} />
        <button className="btn btn-sm" type="submit">Search</button>
      </form>

      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">No users found.</div>}

      <div className="stack-sm">
        {rows.map((u) => {
          const isExpired = u.plan_expires_at && new Date(u.plan_expires_at) < new Date();
          return (
            <div key={u.id} className="panel panel-body-sm">
              <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
                <div>
                  {u.profile_id ? (
                    <Link to={profileLink(u.profile_id, "Users")} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
                      {u.profile_full_name || u.email}
                    </Link>
                  ) : (
                    <strong style={{ color: "var(--maroon-900)" }}>{u.email}</strong>
                  )}
                  <div className="profile-card-meta">
                    {u.email} {u.phone && `· ${u.phone}`} · joined {new Date(u.created_at).toLocaleDateString()}
                  </div>
                  <div className="row-sm" style={{ marginTop: 4, flexWrap: "wrap" }}>
                    {u.is_admin && <span className="pill pill-gold">Admin</span>}
                    {!u.is_active && <span className="pill pill-danger">Suspended</span>}
                    {u.email_verified && <span className="pill pill-success">Email verified</span>}
                    {u.phone_verified && <span className="pill pill-success">Phone verified</span>}
                    {u.plan_tier === "free" ? (
                      <span className="pill pill-muted">Free account</span>
                    ) : (
                      <span className={`pill ${isExpired ? "pill-danger" : "pill-gold"}`} style={{ textTransform: "capitalize" }}>
                        {u.plan_tier}{isExpired ? " (expired)" : ""}
                      </span>
                    )}
                    {u.profile_status && <span className="pill pill-muted">profile: {u.profile_status}</span>}
                  </div>
                  {u.plan_tier !== "free" && (
                    <div className="profile-card-meta" style={{ marginTop: 4 }}>
                      Valid till {u.plan_expires_at ? new Date(u.plan_expires_at).toLocaleDateString() : "—"}
                      {" · "}Total paid {formatINR(u.total_paid_inr)}
                      {u.last_payment_at && ` · last paid ${new Date(u.last_payment_at).toLocaleDateString()}`}
                    </div>
                  )}
                </div>
                <div className="row-sm" style={{ flexWrap: "wrap" }}>
                  {u.total_paid_inr > 0 && (
                    <button className="btn btn-sm" onClick={() => setExpanded(expanded === u.id ? null : u.id)}>
                      {expanded === u.id ? "Hide payments" : "View payments"}
                    </button>
                  )}
                  {!u.is_admin && (
                    <button className={`btn btn-sm ${u.is_active ? "btn-danger" : "btn-primary"}`} onClick={() => toggle(u)}>
                      {u.is_active ? "Suspend" : "Reactivate"}
                    </button>
                  )}
                </div>
              </div>
              {expanded === u.id && (
                <div style={{ marginTop: "var(--space-4)", borderTop: "1px solid var(--border)", paddingTop: "var(--space-4)" }}>
                  <UserPaymentHistory userId={u.id} />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </>
  );
}

function Support() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  function refresh() {
    setLoading(true);
    AdminAPI.listContactMessages().then(setRows).finally(() => setLoading(false));
  }
  useEffect(refresh, []);

  async function resolve(id) {
    await AdminAPI.resolveContactMessage(id);
    refresh();
  }

  return (
    <>
      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">No support messages.</div>}
      <div className="stack-sm">
        {rows.map((m) => (
          <div key={m.id} className="panel panel-body-sm">
            <div className="row-sm" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
              <div>
                <strong style={{ color: "var(--maroon-900)" }}>{m.subject}</strong>
                {m.is_resolved && <span className="pill pill-success" style={{ marginLeft: 8 }}>Resolved</span>}
                <div className="profile-card-meta">{m.name} · {m.email} · {new Date(m.created_at).toLocaleString()}</div>
                <div style={{ marginTop: "var(--space-2)", fontSize: "var(--text-sm)" }}>{m.message}</div>
              </div>
              {!m.is_resolved && <button className="btn btn-sm btn-primary" onClick={() => resolve(m.id)}>Mark resolved</button>}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

export default function AdminPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const section = SECTIONS.includes(searchParams.get("tab")) ? searchParams.get("tab") : "Analytics";
  const setSection = (s) => setSearchParams({ tab: s });

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-2)" }}>Admin</h1>
      <div className="row-sm" style={{ marginBottom: "var(--space-7)" }}>
        {SECTIONS.map((s) => (
          <button key={s} className={`btn btn-sm ${section === s ? "btn-primary" : ""}`} onClick={() => setSection(s)}>{s}</button>
        ))}
      </div>
      {section === "Analytics" && <Analytics />}
      {section === "Payments" && <Payments />}
      {section === "Profiles" && <ProfileModeration />}
      {section === "Verifications" && <Verifications />}
      {section === "Reports" && <Reports />}
      {section === "Success Stories" && <SuccessStories />}
      {section === "Users" && <Users />}
      {section === "Support" && <Support />}
    </div>
  );
}
