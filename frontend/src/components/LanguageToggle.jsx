import React from "react";
import { useTranslation } from "react-i18next";
import { setLanguage } from "../i18n/index.js";

export default function LanguageToggle({ style }) {
  const { i18n } = useTranslation();
  const next = i18n.language === "te" ? "en" : "te";
  return (
    <button
      type="button" className="btn btn-sm" style={style}
      onClick={() => setLanguage(next)}
      title={next === "te" ? "Switch to Telugu" : "Switch to English"}
    >
      {next === "te" ? "తెలుగు" : "English"}
    </button>
  );
}
