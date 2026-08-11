import React from "react";
import { Link } from "react-router-dom";
import { LANDING_PAGES } from "../data/seoLandingPages.js";

export default function CommunitiesIndexPage() {
  return (
    <div className="page-content" style={{ maxWidth: 760 }}>
      <h1 style={{ fontSize: "var(--text-xl)", marginBottom: "var(--space-7)" }}>Browse by Community & City</h1>
      <div className="stack-sm">
        {LANDING_PAGES.map((p) => (
          <Link key={p.slug} to={`/communities/${p.slug}`} className="panel panel-body-sm" style={{ textDecoration: "none", color: "inherit", display: "block" }}>
            <strong style={{ color: "var(--maroon-900)" }}>{p.title}</strong>
          </Link>
        ))}
      </div>
    </div>
  );
}
