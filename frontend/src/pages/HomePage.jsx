import React from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import CoupleIllustration from "../components/CoupleIllustration.jsx";
import LanguageToggle from "../components/LanguageToggle.jsx";

export default function HomePage() {
  const { t } = useTranslation();
  const STEPS = [
    { n: "1", title: t("home.step1Title"), body: t("home.step1Body") },
    { n: "2", title: t("home.step2Title"), body: t("home.step2Body") },
    { n: "3", title: t("home.step3Title"), body: t("home.step3Body") },
  ];

  return (
    <div>
      <div className="auth-hero" style={{ minHeight: "auto", padding: "var(--space-10) var(--space-9)" }}>
        <div className="auth-hero-content" style={{ maxWidth: 520 }}>
          <div className="row-sm" style={{ justifyContent: "center", marginBottom: "var(--space-3)" }}>
            <div className="eyebrow" style={{ color: "var(--gold-300)" }}>{t("brand.name")}</div>
            <LanguageToggle />
          </div>
          <CoupleIllustration className="auth-hero-illustration" />
          <h1 className="auth-hero-title">{t("home.headline")}</h1>
          <p className="auth-hero-subtitle">{t("home.subheadline")}</p>
          <div className="row-sm" style={{ justifyContent: "center", marginTop: "var(--space-7)", flexWrap: "wrap" }}>
            <Link to="/register" className="btn btn-gold">{t("home.createProfile")}</Link>
            <Link to="/login" className="btn" style={{ background: "transparent", borderColor: "rgba(255,255,255,0.4)", color: "#fff" }}>{t("home.signIn")}</Link>
          </div>
          <div className="auth-hero-badges">
            <div className="auth-hero-badge"><strong>10,000+</strong><span>{t("home.badgeVerified")}</span></div>
            <div className="auth-hero-badge"><strong>100%</strong><span>{t("home.badgeFree")}</span></div>
            <div className="auth-hero-badge"><strong>100%</strong><span>{t("home.badgePrivacy")}</span></div>
            <div className="auth-hero-badge"><strong>{t("home.badgeTrusted")}</strong><span>{t("home.badgeTrustedSub")}</span></div>
          </div>
        </div>
      </div>

      <div className="page-content" style={{ maxWidth: 960 }}>
        <h2 style={{ textAlign: "center", fontSize: "var(--text-lg)", marginBottom: "var(--space-8)" }}>{t("home.howItWorks")}</h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "var(--space-7)" }}>
          {STEPS.map((s) => (
            <div key={s.n} className="panel panel-body" style={{ textAlign: "center" }}>
              <div style={{
                width: 40, height: 40, borderRadius: "50%", background: "var(--maroon-700)", color: "#fff",
                display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700, margin: "0 auto var(--space-4)",
              }}>
                {s.n}
              </div>
              <div style={{ fontWeight: 700, color: "var(--maroon-900)", marginBottom: "var(--space-2)" }}>{s.title}</div>
              <div style={{ fontSize: "var(--text-sm)", color: "var(--ink-500)" }}>{s.body}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
