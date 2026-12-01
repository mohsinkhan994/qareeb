import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import { ar } from "./ar";
import { en } from "./en";

const storageKey = "qareeb.language";

function initialLanguage(): string {
  try {
    const saved = localStorage.getItem(storageKey);
    if (saved === "en" || saved === "ar") return saved;
  } catch {
    // The browser may disable local storage.
  }
  return navigator.language.toLowerCase().split("-")[0] === "ar" ? "ar" : "en";
}

i18n.on("languageChanged", (language) => {
  document.documentElement.lang = language;
  document.documentElement.dir = i18n.dir(language);
});

export function setShopperLanguage(language: "en" | "ar") {
  void i18n.changeLanguage(language);
  try {
    localStorage.setItem(storageKey, language);
  } catch {
    // Switching languages remains available for the current page.
  }
}

void i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, ar: { translation: ar } },
  lng: initialLanguage(),
  fallbackLng: "en",
  supportedLngs: ["en", "ar"],
  initAsync: false,
  interpolation: { escapeValue: false },
});
