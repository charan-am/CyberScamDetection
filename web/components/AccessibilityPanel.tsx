"use client";

import { useEffect, useState } from "react";

function readFlag(key: string): boolean {
  try {
    return localStorage.getItem(key) === "true";
  } catch {
    return false;
  }
}

function applyFlag(key: string, attribute: string, value: boolean) {
  const root = document.documentElement;
  if (value) root.setAttribute(attribute, "true");
  else root.removeAttribute(attribute);
  try {
    localStorage.setItem(key, value ? "true" : "false");
  } catch {
    // The toggle still works for this page view.
  }
}

export function AccessibilityPanel() {
  const [largeType, setLargeType] = useState(false);
  const [highContrast, setHighContrast] = useState(false);

  useEffect(() => {
    setLargeType(readFlag("cg-large-type"));
    setHighContrast(readFlag("cg-high-contrast"));
  }, []);

  return (
    <div className="grid-2">
      <div className="card">
        <h3>Larger text and controls</h3>
        <p className="small muted">
          Increases the base text size and button height for easier reading.
        </p>
        <button
          type="button"
          className="btn"
          aria-pressed={largeType}
          onClick={() => {
            const next = !largeType;
            setLargeType(next);
            applyFlag("cg-large-type", "data-large-type", next);
          }}
        >
          {largeType ? "Large type: on" : "Large type: off"}
        </button>
      </div>
      <div className="card">
        <h3>High contrast</h3>
        <p className="small muted">
          Strengthens borders and text contrast on the dark interface.
        </p>
        <button
          type="button"
          className="btn"
          aria-pressed={highContrast}
          onClick={() => {
            const next = !highContrast;
            setHighContrast(next);
            applyFlag("cg-high-contrast", "data-high-contrast", next);
          }}
        >
          {highContrast ? "High contrast: on" : "High contrast: off"}
        </button>
      </div>
    </div>
  );
}
