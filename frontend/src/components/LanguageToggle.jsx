import React from "react";
import { useTranslation } from "react-i18next";
import { setLanguage, LANGUAGES } from "../i18n/index.js";

export default function LanguageToggle({ style }) {
  const { i18n } = useTranslation();
  return (
    <select
      className="field-select" style={{ padding: "4px 8px", fontSize: "var(--text-xs)", width: "auto", ...style }}
      value={i18n.language} onChange={(e) => setLanguage(e.target.value)}
      aria-label="Choose language"
    >
      {LANGUAGES.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
    </select>
  );
}
