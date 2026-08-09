import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "./en.json";
import te from "./te.json";
import hi from "./hi.json";
import ta from "./ta.json";
import kn from "./kn.json";

export const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "te", label: "తెలుగు" },
  { code: "hi", label: "हिन्दी" },
  { code: "ta", label: "தமிழ்" },
  { code: "kn", label: "ಕನ್ನಡ" },
];

const stored = localStorage.getItem("matrimony_lang");

i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en }, te: { translation: te }, hi: { translation: hi },
    ta: { translation: ta }, kn: { translation: kn },
  },
  lng: stored || "en",
  fallbackLng: "en",
  interpolation: { escapeValue: false },
});

export function setLanguage(lang) {
  localStorage.setItem("matrimony_lang", lang);
  i18n.changeLanguage(lang);
}

export default i18n;
