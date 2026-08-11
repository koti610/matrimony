import React, { useEffect, useState } from "react";
import { useParams, useNavigate, useSearchParams, Link } from "react-router-dom";
import { ProfileAPI, InterestAPI, ShortlistAPI, MessageAPI, errorMessage } from "../api/client.js";
import VerifiedBadge from "../components/VerifiedBadge.jsx";
import { useCall } from "../context/CallContext.jsx";
import { useAuth } from "../context/AuthContext.jsx";

const REPORT_REASONS = [
  ["fake_profile", "Fake profile"], ["inappropriate_content", "Inappropriate content"],
  ["harassment", "Harassment"], ["already_married", "Already married"], ["other", "Other"],
];

function Row({ label, value }) {
  if (value === null || value === undefined || value === "") return null;
  return (
    <div style={{ display: "flex", justifyContent: "space-between", padding: "var(--space-3) 0", borderBottom: "1px solid var(--border)", fontSize: "var(--text-sm)" }}>
      <span style={{ color: "var(--ink-500)" }}>{label}</span>
      <span style={{ fontWeight: 600, color: "var(--ink-900)", textAlign: "right" }}>{value}</span>
    </div>
  );
}

function Section({ title, children }) {
  return (
    <div className="panel panel-body" style={{ marginBottom: "var(--space-7)" }}>
      <div className="section-label">{title}</div>
      {children}
    </div>
  );
}

export default function ProfileDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { startCall } = useCall();
  const { user, refreshUser } = useAuth();
  const isAdmin = !!user?.is_admin;
  const adminBackTab = searchParams.get("from") === "admin" ? (searchParams.get("tab") || "Users") : null;
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");
  const [actionMsg, setActionMsg] = useState("");
  const [messageDraft, setMessageDraft] = useState("");
  const [sendingMessage, setSendingMessage] = useState(false);
  const [compatibility, setCompatibility] = useState(null);
  const [reportOpen, setReportOpen] = useState(false);
  const [reportReason, setReportReason] = useState("fake_profile");
  const [reportDetails, setReportDetails] = useState("");
  const [blocked, setBlocked] = useState(false);

  function load() {
    // Viewing a profile may spend a phone/email reveal credit server-side
    // (see routes_profiles.view_profile) - refresh the local user so the
    // header/premium page balance stays accurate without a full reload.
    ProfileAPI.get(id).then((p) => { setProfile(p); refreshUser(); }).catch((err) => setError(errorMessage(err, "Profile not found.")));
    // Compatibility is a "your preferences vs their profile" comparison -
    // meaningless from an admin's own account, so skip it in moderation view.
    if (!isAdmin) {
      ProfileAPI.getCompatibility(id).then(setCompatibility).catch(() => setCompatibility(null));
    }
  }
  useEffect(load, [id]); // eslint-disable-line react-hooks/exhaustive-deps

  async function sendInterest() {
    setActionMsg("");
    try {
      await InterestAPI.send(id);
      setActionMsg("Interest sent!");
    } catch (err) {
      setActionMsg(errorMessage(err, "Could not send interest."));
    }
  }

  async function shortlist() {
    try {
      await ShortlistAPI.add(id);
      setActionMsg("Added to shortlist.");
    } catch (err) {
      setActionMsg(errorMessage(err, "Could not shortlist."));
    }
  }

  async function sendMessage() {
    if (!messageDraft.trim()) return;
    setSendingMessage(true);
    try {
      await MessageAPI.send(id, messageDraft.trim());
      setMessageDraft("");
      refreshUser();
      navigate(`/messages?with=${id}`);
    } catch (err) {
      setActionMsg(errorMessage(err, "Could not send message - interest must be accepted first."));
    } finally {
      setSendingMessage(false);
    }
  }

  async function blockProfile() {
    try {
      await ProfileAPI.block(id);
      setBlocked(true);
      setActionMsg("Profile blocked.");
    } catch (err) {
      setActionMsg(errorMessage(err, "Could not block profile."));
    }
  }

  async function submitReport() {
    try {
      await ProfileAPI.report(id, reportReason, reportDetails || undefined);
      setReportOpen(false);
      setReportDetails("");
      setActionMsg("Report submitted - our team will review it.");
    } catch (err) {
      setActionMsg(errorMessage(err, "Could not submit report."));
    }
  }

  if (error) return <div className="page-content"><div className="empty-state">{error}</div></div>;
  if (!profile) return <div className="page-content"><div className="empty-state">Loading…</div></div>;

  const initials = (profile.full_name || "?").split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase();
  const primaryPhoto = (profile.photos || []).find((p) => p.is_primary)?.url || profile.photos?.[0]?.url;

  return (
    <div className="page-content" style={{ maxWidth: 900 }}>
      {isAdmin && (
        <Link to={`/admin?tab=${encodeURIComponent(adminBackTab || "Users")}`} className="btn btn-sm" style={{ marginBottom: "var(--space-5)", display: "inline-block" }}>
          ← Back to {adminBackTab || "Users"}
        </Link>
      )}
      <div className="panel panel-body" style={{ display: "flex", gap: "var(--space-8)", marginBottom: "var(--space-7)", flexWrap: "wrap" }}>
        <div className="profile-photo" style={{ width: 220, flexShrink: 0, borderRadius: "var(--radius)" }}>
          {primaryPhoto ? <img src={primaryPhoto} alt={profile.full_name} /> : <span className="profile-photo-initials">{initials}</span>}
        </div>
        <div style={{ flex: 1, minWidth: 240 }}>
          <div className="row-sm" style={{ gap: 10 }}>
            <h1 style={{ fontSize: "var(--text-xl)" }}>{profile.full_name}{profile.age ? `, ${profile.age}` : ""}</h1>
            {profile.is_verified && <VerifiedBadge />}
            {profile.compatibility_percentage != null && <span className="pill pill-gold">{profile.compatibility_percentage}% match</span>}
          </div>
          <div style={{ color: "var(--ink-500)", marginTop: "var(--space-2)" }}>
            {[profile.height_cm && `${profile.height_cm} cm`, profile.religion, profile.caste, profile.mother_tongue].filter(Boolean).join(" · ")}
          </div>
          <div style={{ color: "var(--ink-500)" }}>{[profile.city, profile.state, profile.country].filter(Boolean).join(", ")}</div>
          <div style={{ color: "var(--ink-500)" }}>{[profile.highest_education, profile.occupation].filter(Boolean).join(" · ")}</div>
          {!isAdmin && (
            <div style={{ marginTop: "var(--space-2)" }}>
              {profile.revealed_phone ? (
                <div style={{ color: "var(--ink-900)", fontWeight: 700 }}>📞 {profile.revealed_phone}</div>
              ) : (
                <div className="field-hint">
                  🔒 {!user?.is_premium ? <>Phone number visible to paid members - <Link to="/premium">upgrade to view</Link></> : "Phone number not available (connect first, or you're out of reveal credits)"}
                </div>
              )}
              {profile.revealed_email ? (
                <div style={{ color: "var(--ink-900)", fontWeight: 700 }}>✉️ {profile.revealed_email}</div>
              ) : (
                <div className="field-hint">
                  🔒 {!user?.is_premium ? <>Email visible to paid members - <Link to="/premium">upgrade to view</Link></> : "Email not available (connect first, or you're out of reveal credits)"}
                </div>
              )}
            </div>
          )}
          {profile.about_me && <p style={{ marginTop: "var(--space-5)" }}>{profile.about_me}</p>}

          {isAdmin ? (
            <div className="pill pill-muted" style={{ marginTop: "var(--space-6)" }}>Admin view - moderation only, no member actions</div>
          ) : (
            <>
              <div className="row-sm" style={{ marginTop: "var(--space-7)", flexWrap: "wrap" }}>
                <button className="btn btn-primary" onClick={sendInterest}>Send Interest</button>
                <button className="btn btn-gold" onClick={shortlist}>★ Shortlist</button>
                {user?.is_premium ? (
                  <>
                    <button className="btn" onClick={() => startCall(id, "video")}>🎥 Video call</button>
                    <button className="btn" onClick={() => startCall(id, "audio")}>📞 Audio call</button>
                  </>
                ) : (
                  <Link to="/premium" className="btn" style={{ textDecoration: "none" }}>🔒 Upgrade to call</Link>
                )}
                {!blocked && <button className="btn btn-sm" onClick={blockProfile}>Block</button>}
                <button className="btn btn-sm" onClick={() => setReportOpen((v) => !v)}>Report</button>
              </div>
              {reportOpen && (
                <div className="panel panel-body-sm" style={{ marginTop: "var(--space-4)" }}>
                  <div className="field-group">
                    <label className="field-label">Reason</label>
                    <select className="field-select" value={reportReason} onChange={(e) => setReportReason(e.target.value)}>
                      {REPORT_REASONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                  </div>
                  <div className="field-group">
                    <label className="field-label">Details (optional)</label>
                    <textarea className="field-textarea" rows={3} value={reportDetails} onChange={(e) => setReportDetails(e.target.value)} />
                  </div>
                  <button className="btn btn-sm btn-danger" onClick={submitReport}>Submit report</button>
                </div>
              )}
              {actionMsg && <div className="field-hint" style={{ marginTop: "var(--space-3)" }}>{actionMsg}</div>}

              {user?.is_premium ? (
                user.message_credits > 0 ? (
                  <div className="row-sm" style={{ marginTop: "var(--space-6)" }}>
                    <input className="field-input" style={{ flex: 1 }} placeholder="Send a message (requires accepted interest)…" value={messageDraft} onChange={(e) => setMessageDraft(e.target.value)} />
                    <button className="btn btn-sm" disabled={sendingMessage || !messageDraft.trim()} onClick={sendMessage}>Send</button>
                  </div>
                ) : (
                  <div className="field-hint" style={{ marginTop: "var(--space-6)" }}>
                    🔒 You've used all your message credits - <Link to="/premium">upgrade or renew</Link> for more.
                  </div>
                )
              ) : (
                <div className="field-hint" style={{ marginTop: "var(--space-6)" }}>
                  🔒 Messaging is a paid membership feature - <Link to="/premium">upgrade</Link> to start chatting.
                </div>
              )}
            </>
          )}
        </div>
      </div>

      <Section title="Family">
        <Row label="Father's occupation" value={profile.father_occupation} />
        <Row label="Mother's occupation" value={profile.mother_occupation} />
        <Row label="Siblings" value={profile.siblings_count} />
        <Row label="Family type" value={profile.family_type} />
        <Row label="Family status" value={profile.family_status} />
        <Row label="Native place" value={profile.native_place} />
      </Section>

      <Section title="Education & Career">
        <Row label="Highest education" value={profile.highest_education} />
        <Row label="Education detail" value={profile.education_detail} />
        <Row label="Occupation" value={profile.occupation} />
        <Row label="Employed in" value={profile.employed_in} />
        <Row label="Annual income" value={profile.annual_income ? `₹ ${profile.annual_income.toLocaleString("en-IN")}` : null} />
      </Section>

      <Section title="Horoscope">
        <Row label="Birth time" value={profile.birth_time} />
        <Row label="Birth place" value={profile.birth_place} />
        <Row label="Star / Nakshatra" value={profile.star_nakshatra} />
        <Row label="Raasi / Moon sign" value={profile.raasi_moon_sign} />
        <Row label="Gothram" value={profile.gothram} />
        <Row label="Dosham" value={profile.dosham} />
      </Section>

      <Section title="Partner Preferences">
        <Row label="Age range" value={profile.pref_age_min || profile.pref_age_max ? `${profile.pref_age_min ?? "-"} to ${profile.pref_age_max ?? "-"}` : null} />
        <Row label="Height range (cm)" value={profile.pref_height_min_cm || profile.pref_height_max_cm ? `${profile.pref_height_min_cm ?? "-"} to ${profile.pref_height_max_cm ?? "-"}` : null} />
        <Row label="Religion" value={(profile.pref_religion || []).join(", ")} />
        <Row label="Caste" value={(profile.pref_caste || []).join(", ")} />
        <Row label="Education" value={profile.pref_education} />
        <Row label="Location" value={profile.pref_location} />
      </Section>

      {compatibility && (
        <Section title="Horoscope Compatibility">
          <div className="row-sm" style={{ marginBottom: "var(--space-4)" }}>
            <div style={{ flex: 1, height: 10, borderRadius: "var(--radius-pill)", background: "var(--cream-100)", overflow: "hidden" }}>
              <div style={{
                width: `${compatibility.percentage}%`, height: "100%",
                background: compatibility.percentage >= 60 ? "var(--success)" : "var(--gold-500)",
              }} />
            </div>
            <strong style={{ color: "var(--maroon-900)" }}>{compatibility.score} / {compatibility.max_score}</strong>
          </div>
          <Row label="Varna (1)" value={compatibility.factors.varna} />
          <Row label="Vashya (2)" value={compatibility.factors.vashya} />
          <Row label="Tara (3)" value={compatibility.factors.tara} />
          <Row label="Yoni (4)" value={compatibility.factors.yoni} />
          <Row label="Graha Maitri (5)" value={compatibility.factors.graha_maitri} />
          <Row label="Gana match" value={`${compatibility.gana_a} · ${compatibility.gana_b} (${compatibility.gana_points}/6)`} />
          <Row label="Bhakoot (7)" value={compatibility.factors.bhakoot} />
          <Row label="Nadi" value={compatibility.nadi_dosha ? `Same Nadi - dosha (${compatibility.nadi_points}/8)` : `Different Nadi (${compatibility.nadi_points}/8)`} />
          {compatibility.manglik_mismatch && <Row label="Manglik" value="Mismatch - one profile is Manglik, the other isn't" />}
          <div className="field-hint" style={{ marginTop: "var(--space-4)" }}>{compatibility.note}</div>
        </Section>
      )}
    </div>
  );
}
