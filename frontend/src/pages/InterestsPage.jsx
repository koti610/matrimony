import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { InterestAPI } from "../api/client.js";

function statusPill(status) {
  if (status === "accepted") return <span className="pill pill-success">Accepted</span>;
  if (status === "declined") return <span className="pill pill-danger">Declined</span>;
  if (status === "withdrawn") return <span className="pill pill-muted">Withdrawn</span>;
  return <span className="pill pill-gold">Pending</span>;
}

const PAGE_SIZE = 10;

export default function InterestsPage() {
  const { t } = useTranslation();
  const [tab, setTab] = useState("received");
  const [page, setPage] = useState(1);
  const [result, setResult] = useState({ total: 0, results: [] });
  const [loading, setLoading] = useState(true);

  function refresh() {
    setLoading(true);
    const call = tab === "received" ? InterestAPI.received : InterestAPI.sent;
    call(undefined, page, PAGE_SIZE).then(setResult).finally(() => setLoading(false));
  }
  useEffect(refresh, [tab, page]);

  function switchTab(next) {
    setTab(next);
    setPage(1);
  }

  async function act(fn, id) {
    await fn(id);
    refresh();
  }

  const totalPages = Math.max(1, Math.ceil(result.total / PAGE_SIZE));
  const rows = result.results || [];

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-6)" }}>{t("pages.interests")}</h1>
      <div className="row-sm" style={{ marginBottom: "var(--space-7)" }}>
        <button className={`btn btn-sm ${tab === "received" ? "btn-primary" : ""}`} onClick={() => switchTab("received")}>Received</button>
        <button className={`btn btn-sm ${tab === "sent" ? "btn-primary" : ""}`} onClick={() => switchTab("sent")}>Sent</button>
      </div>

      {loading && <div className="empty-state">Loading…</div>}
      {!loading && rows.length === 0 && <div className="empty-state">No {tab} interests yet.</div>}

      <div className="stack-sm">
        {rows.map((r) => (
          <div key={r.id} className="panel panel-body-sm row-md" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
            <Link to={`/profile/${r.profile.id}`} className="row-sm" style={{ textDecoration: "none", color: "inherit" }}>
              <div className="profile-photo" style={{ width: 56, height: 56, borderRadius: "50%", aspectRatio: "1" }}>
                {r.profile.primary_photo ? <img src={r.profile.primary_photo} alt="" /> : <span className="profile-photo-initials" style={{ fontSize: 20 }}>{(r.profile.full_name || "?")[0]}</span>}
              </div>
              <div>
                <div style={{ fontWeight: 700, color: "var(--maroon-900)" }}>{r.profile.full_name}{r.profile.age ? `, ${r.profile.age}` : ""}</div>
                <div className="profile-card-meta">{[r.profile.city, r.profile.occupation].filter(Boolean).join(" · ")}</div>
              </div>
            </Link>
            <div className="row-sm">
              {statusPill(r.status)}
              {tab === "received" && r.status === "pending" && (
                <>
                  <button className="btn btn-sm btn-primary" onClick={() => act(InterestAPI.accept, r.id)}>Accept</button>
                  <button className="btn btn-sm btn-danger" onClick={() => act(InterestAPI.decline, r.id)}>Decline</button>
                </>
              )}
              {tab === "sent" && r.status === "pending" && (
                <button className="btn btn-sm" onClick={() => act(InterestAPI.withdraw, r.id)}>Withdraw</button>
              )}
              {r.status === "accepted" && <Link to={`/messages?with=${r.profile.id}`} className="btn btn-sm btn-gold">Message</Link>}
            </div>
          </div>
        ))}
      </div>

      {!loading && totalPages > 1 && (
        <div className="row-sm" style={{ justifyContent: "center", marginTop: "var(--space-8)" }}>
          <button className="btn btn-sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
          <span style={{ fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>Page {page} of {totalPages}</span>
          <button className="btn btn-sm" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>Next</button>
        </div>
      )}
    </div>
  );
}
