import React, { useEffect, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { MessageAPI, ProfileAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function MessagesPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeId = searchParams.get("with");

  const [threads, setThreads] = useState([]);
  const [activeProfile, setActiveProfile] = useState(null);
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  function refreshThreads() {
    MessageAPI.threads().then(setThreads).finally(() => setLoading(false));
  }
  useEffect(refreshThreads, []);

  useEffect(() => {
    if (!activeId) { setMessages([]); setActiveProfile(null); return; }
    setError("");
    ProfileAPI.get(activeId).then(setActiveProfile).catch(() => setActiveProfile(null));
    MessageAPI.thread(activeId).then(setMessages).catch((err) => setError(errorMessage(err, "Could not load this conversation.")));
  }, [activeId]);

  async function send() {
    if (!draft.trim() || !activeId) return;
    try {
      await MessageAPI.send(activeId, draft.trim());
      setDraft("");
      const updated = await MessageAPI.thread(activeId);
      setMessages(updated);
      refreshThreads();
    } catch (err) {
      setError(errorMessage(err, "Could not send message."));
    }
  }

  return (
    <div className="page-content" style={{ maxWidth: 1000 }}>
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-7)" }}>Messages</h1>
      <div className="panel" style={{ display: "flex", minHeight: 480, overflow: "hidden" }}>
        <div style={{ width: 280, flexShrink: 0, borderRight: "1px solid var(--border)", overflowY: "auto" }}>
          {loading && <div className="empty-state">Loading…</div>}
          {!loading && threads.length === 0 && <div className="empty-state">No conversations yet - message someone once they've accepted your interest.</div>}
          {threads.map((t) => (
            <div
              key={t.profile.id}
              onClick={() => setSearchParams({ with: t.profile.id })}
              style={{
                padding: "var(--space-5) var(--space-6)", cursor: "pointer",
                background: activeId === t.profile.id ? "var(--maroon-100)" : "transparent",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <div className="row-sm" style={{ justifyContent: "space-between" }}>
                <span style={{ fontWeight: 700, color: "var(--maroon-900)" }}>{t.profile.full_name}</span>
                {t.unread_count > 0 && <span className="nav-badge">{t.unread_count}</span>}
              </div>
              <div className="profile-card-meta" style={{ marginTop: 2, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{t.last_message}</div>
            </div>
          ))}
        </div>

        <div style={{ flex: 1, display: "flex", flexDirection: "column" }}>
          {!activeId && <div className="empty-state" style={{ margin: "auto" }}>Select a conversation.</div>}
          {activeId && (
            <>
              <div style={{ padding: "var(--space-5) var(--space-6)", borderBottom: "1px solid var(--border)" }}>
                <Link to={`/profile/${activeId}`} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
                  {activeProfile?.full_name || "Profile"}
                </Link>
              </div>
              <div style={{ flex: 1, overflowY: "auto", padding: "var(--space-6)", display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
                {messages.map((m) => {
                  const mine = m.from_profile_id !== activeId;
                  return (
                    <div key={m.id} style={{ alignSelf: mine ? "flex-end" : "flex-start", maxWidth: "70%" }}>
                      <div style={{
                        background: mine ? "var(--maroon-700)" : "var(--cream-100)", color: mine ? "#fff" : "var(--ink-900)",
                        padding: "var(--space-3) var(--space-5)", borderRadius: "var(--radius)", fontSize: "var(--text-sm)",
                      }}>
                        {m.body}
                      </div>
                    </div>
                  );
                })}
                {messages.length === 0 && <div className="empty-state">Say hello!</div>}
              </div>
              {error && <div className="diagnostic-callout" style={{ margin: "0 var(--space-6) var(--space-4)" }}>{error}</div>}
              <div className="row-sm" style={{ padding: "var(--space-5) var(--space-6)", borderTop: "1px solid var(--border)" }}>
                <input
                  className="field-input" style={{ flex: 1 }} placeholder="Type a message…" value={draft}
                  onChange={(e) => setDraft(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter") send(); }}
                />
                <button className="btn btn-primary btn-sm" onClick={send} disabled={!draft.trim()}>Send</button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
