import React from "react";
import { Link, useParams, Navigate } from "react-router-dom";
import CoupleIllustration from "../components/CoupleIllustration.jsx";
import { findLandingPage, LANDING_PAGES } from "../data/seoLandingPages.js";

export default function CommunityLandingPage() {
  const { slug } = useParams();
  const page = findLandingPage(slug);
  if (!page) return <Navigate to="/communities" replace />;

  const searchParams = new URLSearchParams();
  if (page.city) searchParams.set("city", page.city);
  if (page.caste) searchParams.set("caste", page.caste);

  return (
    <div>
      <div className="auth-hero" style={{ minHeight: "auto", padding: "var(--space-10) var(--space-9)" }}>
        <div className="auth-hero-content" style={{ maxWidth: 520 }}>
          <div className="eyebrow" style={{ color: "var(--gold-300)" }}>Telugu Matrimony</div>
          <CoupleIllustration className="auth-hero-illustration" />
          <h1 className="auth-hero-title">{page.title}</h1>
          <p className="auth-hero-subtitle">
            {page.isNri
              ? "Connecting Telugu families across the world with matches who share your roots, values, and language."
              : `Find verified, approved ${page.caste ? page.caste + " " : ""}profiles${page.city ? " in " + page.city : ""} - free to join, real families.`}
          </p>
          <div className="row-sm" style={{ justifyContent: "center", marginTop: "var(--space-7)", flexWrap: "wrap" }}>
            <Link to="/register" className="btn btn-gold">Create your free profile</Link>
            <Link to={`/login`} className="btn" style={{ background: "transparent", borderColor: "rgba(255,255,255,0.4)", color: "#fff" }}>Sign in to search</Link>
          </div>
        </div>
      </div>

      <div className="page-content" style={{ maxWidth: 760 }}>
        <div className="panel panel-body">
          <div className="section-label">Why Telugu Matrimony</div>
          <p style={{ fontSize: "var(--text-sm)", color: "var(--ink-700)", lineHeight: 1.7 }}>
            Every profile is manually reviewed before it appears in search, identity verification is available with
            a visible badge, and your contact details stay private until you choose to share them. Search filters
            by community, city, education, and horoscope compatibility to find a match that fits what your family
            is looking for.
          </p>
          <Link to="/register" className="btn btn-primary" style={{ marginTop: "var(--space-5)" }}>Get started free</Link>
        </div>

        <div style={{ marginTop: "var(--space-8)" }}>
          <div className="section-label">Other communities</div>
          <div className="row-sm" style={{ flexWrap: "wrap" }}>
            {LANDING_PAGES.filter((p) => p.slug !== slug).map((p) => (
              <Link key={p.slug} to={`/communities/${p.slug}`} className="pill pill-muted" style={{ textDecoration: "none" }}>{p.title}</Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
