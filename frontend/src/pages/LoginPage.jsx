import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../context/AuthContext.jsx";
import { errorMessage } from "../api/client.js";
import CoupleIllustration from "../components/CoupleIllustration.jsx";

export default function LoginPage() {
  const { t } = useTranslation();
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/search");
    } catch (err) {
      setError(errorMessage(err, "Could not sign in. Check your email and password."));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-hero">
        <div className="auth-hero-content">
          <div className="eyebrow" style={{ color: "var(--gold-300)" }}>{t("brand.name")}</div>
          <CoupleIllustration className="auth-hero-illustration" />
          <h1 className="auth-hero-title">{t("home.headline")}</h1>
          <p className="auth-hero-subtitle">{t("home.subheadline")}</p>
          <Link to="/register" className="btn btn-gold auth-hero-cta">{t("home.createProfile")}</Link>
          <p className="auth-hero-stat">Join our growing community of Telugu families</p>
          <div className="auth-hero-badges">
            <div className="auth-hero-badge"><strong>10,000+</strong><span>{t("home.badgeVerified")}</span></div>
            <div className="auth-hero-badge"><strong>100%</strong><span>{t("home.badgeFree")}</span></div>
            <div className="auth-hero-badge"><strong>100%</strong><span>{t("home.badgePrivacy")}</span></div>
            <div className="auth-hero-badge"><strong>{t("home.badgeTrusted")}</strong><span>{t("home.badgeTrustedSub")}</span></div>
          </div>
        </div>
      </div>

      <div className="auth-form-side">
        <form onSubmit={handleSubmit} className="panel panel-body auth-form-panel">
          <div style={{ textAlign: "center", marginBottom: "var(--space-8)" }}>
            <div className="eyebrow">{t("brand.name")}</div>
            <h1 style={{ fontSize: "var(--text-xl)", marginTop: "var(--space-2)" }}>{t("auth.welcomeBack")}</h1>
          </div>

          <div className="field-group">
            <label className="field-label">{t("auth.email")}</label>
            <input className="field-input" type="email" autoFocus value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>
          <div className="field-group">
            <label className="field-label">{t("auth.password")}</label>
            <input className="field-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            <span className="field-hint"><Link to="/forgot-password">{t("auth.forgotPassword")}</Link></span>
          </div>

          {error && <div className="diagnostic-callout" style={{ marginBottom: "var(--space-6)" }}>{error}</div>}

          <button className="btn btn-primary btn-block" type="submit" disabled={submitting || !email || !password}>
            {submitting ? t("auth.signingIn") : t("auth.signIn")}
          </button>

          <div style={{ textAlign: "center", marginTop: "var(--space-6)", fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>
            {t("auth.newHere")} <Link to="/register">{t("auth.createFreeProfile")}</Link>
          </div>
          <div style={{ textAlign: "center", marginTop: "var(--space-4)", fontSize: 11, color: "var(--ink-300)" }}>
            demo admin: admin@telugumatrimony.com / administrator
          </div>
        </form>
      </div>
    </div>
  );
}
