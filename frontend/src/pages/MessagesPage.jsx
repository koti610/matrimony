import React, { useEffect, useRef, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { MessageAPI, ProfileAPI, errorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

const POLL_MS = 6000;

function mergeMessages(existing, incoming) {
  const byId = new Map(existing.map((m) => [m.id, m]));
  for (const m of incoming) byId.set(m.id, m);
  return [...byId.values()].sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
}

export default function MessagesPage() {
  const { t } = useTranslation();
  const { user, refreshUser } = useAuth();
  const canSend = !!user?.is_premium && user.message_credits > 0;
  const [searchParams, setSearchParams] = useSearchParams();
  const activeId = searchParams.get("with");

  const [threads, setThreads] = useState([]);
  const [activeProfile, setActiveProfile] = useState(null);
  const [messages, setMessages] = useState([]);
  const [hasMore, setHasMore] = useState(false);
  const [loadingEarlier, setLoadingEarlier] = useState(false);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [isMobile, setIsMobile] = useState(window.innerWidth < 720);

  const activeIdRef = useRef(activeId);
  activeIdRef.current = activeId;

  useEffect(() => {
    function onResize() { setIsMobile(window.innerWidth < 720); }
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  function refreshThreads() {
    MessageAPI.threads().then((r) => setThreads(r.results || [])).finally(() => setLoading(false));
  }

  function loadLatest(id) {
    setError("");
    ProfileAPI.get(id).then(setActiveProfile).catch(() => setActiveProfile(null));
    MessageAPI.thread(id).then((r) => {
      setMessages(r.results);
      setHasMore(r.has_more);
    }).catch((err) => setError(errorMessage(err, "Could not load this conversation.")));
  }

  useEffect(() => {
    refreshThreads();
    if (!activeId) { setMessages([]); setActiveProfile(null); return; }
    loadLatest(activeId);
  }, [activeId]);

  // Live-ish updates: poll the thread list always, and the open
  // conversation's latest messages - simpler and far less to build/operate
  // than a websocket channel, while still surfacing new messages without
  // a manual page reload.
  useEffect(() => {
    const interval = setInterval(() => {
      refreshThreads();
      if (activeIdRef.current) {
        MessageAPI.thread(activeIdRef.current).then((r) => {
          setMessages((prev) => mergeMessages(prev, r.results));
        }).catch(() => {});
      }
    }, POLL_MS);
    return () => clearInterval(interval);
  }, []);

  async function loadEarlier() {
    if (!messages.length) return;
    setLoadingEarlier(true);
    try {
      const oldest = messages[0].created_at;
      const r = await MessageAPI.thread(activeId, oldest);
      setMessages((prev) => mergeMessages(prev, r.results));
      setHasMore(r.has_more);
    } finally {
      setLoadingEarlier(false);
    }
  }

  async function send() {
    if (!draft.trim() || !activeId) return;
    try {
      await MessageAPI.send(activeId, draft.trim());
      setDraft("");
      loadLatest(activeId);
      refreshThreads();
      refreshUser();
    } catch (err) {
      setError(errorMessage(err, "Could not send message."));
    }
  }

  const showThreadList = !isMobile || !activeId;
  const showConversation = !isMobile || !!activeId;

  return (
    <div className="page-content" style={{ maxWidth: 1000 }}>
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-7)" }}>{t("pages.messages")}</h1>
      <div className="panel" style={{ display: "flex", minHeight: 480, overflow: "hidden" }}>
        {showThreadList && (
          <div style={{ width: isMobile ? "100%" : 280, flexShrink: 0, borderRight: isMobile ? "none" : "1px solid var(--border)", overflowY: "auto" }}>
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
        )}

        {showConversation && (
          <div style={{ flex: 1, display: "flex", flexDirection: "column" }}>
            {!activeId && <div className="empty-state" style={{ margin: "auto" }}>Select a conversation.</div>}
            {activeId && (
              <>
                <div style={{ padding: "var(--space-5) var(--space-6)", borderBottom: "1px solid var(--border)" }} className="row-sm">
                  {isMobile && (
                    <button className="btn btn-sm" onClick={() => setSearchParams({})}>← Back</button>
                  )}
                  <Link to={`/profile/${activeId}`} style={{ fontWeight: 700, color: "var(--maroon-900)", textDecoration: "none" }}>
                    {activeProfile?.full_name || "Profile"}
                  </Link>
                </div>
                <div style={{ flex: 1, overflowY: "auto", padding: "var(--space-6)", display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
                  {hasMore && (
                    <button className="btn btn-sm" style={{ alignSelf: "center" }} disabled={loadingEarlier} onClick={loadEarlier}>
                      {loadingEarlier ? "Loading…" : "Load earlier messages"}
                    </button>
                  )}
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
                {canSend ? (
                  <div className="row-sm" style={{ padding: "var(--space-5) var(--space-6)", borderTop: "1px solid var(--border)" }}>
                    <input
                      className="field-input" style={{ flex: 1 }} placeholder="Type a message…" value={draft}
                      onChange={(e) => setDraft(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter") send(); }}
                    />
                    <button className="btn btn-primary btn-sm" onClick={send} disabled={!draft.trim()}>Send</button>
                  </div>
                ) : (
                  <div className="field-hint" style={{ padding: "var(--space-5) var(--space-6)", borderTop: "1px solid var(--border)" }}>
                    🔒 {!user?.is_premium ? <>Messaging is a paid membership feature - <Link to="/premium">upgrade</Link> to start chatting.</> : <>You've used all your message credits - <Link to="/premium">upgrade or renew</Link> for more.</>}
                  </div>
                )}
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
