import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "./en.json";
import te from "./te.json";

const stored = localStorage.getItem("matrimony_lang");

i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, te: { translation: te } },
  lng: stored || "en",
  fallbackLng: "en",
  interpolation: { escapeValue: false },
});

export function setLanguage(lang) {
  localStorage.setItem("matrimony_lang", lang);
  i18n.changeLanguage(lang);
}

export default i18n;
