import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { ShortlistAPI } from "../api/client.js";
import ProfileCard from "../components/ProfileCard.jsx";

const PAGE_SIZE = 20;

export default function ShortlistPage() {
  const { t } = useTranslation();
  const [page, setPage] = useState(1);
  const [result, setResult] = useState({ total: 0, results: [] });
  const [loading, setLoading] = useState(true);

  function refresh() {
    setLoading(true);
    ShortlistAPI.list(page, PAGE_SIZE).then(setResult).finally(() => setLoading(false));
  }
  useEffect(refresh, [page]);

  async function remove(targetId) {
    await ShortlistAPI.remove(targetId);
    refresh();
  }

  const rows = result.results || [];
  const totalPages = Math.max(1, Math.ceil(result.total / PAGE_SIZE));

  return (
    <div className="page-content">
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-7)" }}>{t("pages.myShortlist")}</h1>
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
