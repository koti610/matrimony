import React from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../context/AuthContext.jsx";
import LanguageToggle from "./LanguageToggle.jsx";

export default function Footer() {
  const { t } = useTranslation();
  const { user } = useAuth();
  return (
    <footer style={{
      borderTop: "1px solid var(--border)", padding: "var(--space-7) var(--space-9)",
      display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "var(--space-4)",
      fontSize: "var(--text-xs)", color: "var(--ink-300)",
    }}>
      <span>© {new Date().getFullYear()} {t("brand.name")}. {t("footer.rights")}</span>
      <div className="row-sm">
        <Link to="/success-stories" style={{ color: "var(--ink-500)" }}>Success Stories</Link>
        <Link to="/communities" style={{ color: "var(--ink-500)" }}>Communities</Link>
        <Link to="/contact" style={{ color: "var(--ink-500)" }}>Contact</Link>
        <Link to="/terms" style={{ color: "var(--ink-500)" }}>{t("footer.terms")}</Link>
        <Link to="/privacy" style={{ color: "var(--ink-500)" }}>{t("footer.privacy")}</Link>
        {!user && <LanguageToggle />}
      </div>
    </footer>
  );
}
