"use client";

import { useEffect, useState } from "react";

export const SITE_LANGUAGES = ["English", "Kannada", "Hindi"] as const;
export type SiteLanguage = (typeof SITE_LANGUAGES)[number];
const STORAGE_KEY = "cg-language";
const EVENT = "cg-language-change";

export function readSiteLanguage(): SiteLanguage {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored === "Kannada" || stored === "Hindi" || stored === "English") {
      return stored;
    }
  } catch {
    // Storage can be unavailable in private modes.
  }
  return "English";
}

export function LanguageSelect({ compact = false }: { compact?: boolean }) {
  const [language, setLanguage] = useState<SiteLanguage>("English");

  useEffect(() => {
    setLanguage(readSiteLanguage());
    const onChange = (event: Event) => {
      const detail = (event as CustomEvent<string>).detail;
      if (detail === "Kannada" || detail === "Hindi" || detail === "English") {
        setLanguage(detail);
      }
    };
    window.addEventListener(EVENT, onChange);
    return () => window.removeEventListener(EVENT, onChange);
  }, []);

  return (
    <label className={compact ? "language-select compact" : "language-select"}>
      <span className="sr-only">Language for awareness videos and assistant voice</span>
      <select
        value={language}
        onChange={(event) => {
          const next = event.target.value as SiteLanguage;
          setLanguage(next);
          try {
            localStorage.setItem(STORAGE_KEY, next);
          } catch {
            // The in-page selection still applies for this visit.
          }
          window.dispatchEvent(new CustomEvent(EVENT, { detail: next }));
        }}
      >
        <option value="English">EN · English</option>
        <option value="Kannada">ಕನ್ನಡ · Kannada</option>
        <option value="Hindi">हिन्दी · Hindi</option>
      </select>
    </label>
  );
}
