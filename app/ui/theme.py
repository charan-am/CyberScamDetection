"""Design tokens and the global stylesheet.

Everything visual is defined here so the eight sections share one premium,
cyber-security-inspired system. The CSS is intentionally framework-agnostic and
only targets stable Streamlit test ids plus our own class names.
"""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "bg": "#050B14",
    "bg2": "#081525",
    "card": "#0F1C2D",
    "accent": "#22D3EE",
    "accent2": "#3B82F6",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "border": "#233449",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "danger": "#EF4444",
}

GLOBAL_CSS = """
<style>
:root {
  --cs-bg: #050B14;
  --cs-bg2: #081525;
  --cs-card: #0F1C2D;
  --cs-card-2: #0B1626;
  --cs-accent: #22D3EE;
  --cs-accent-2: #3B82F6;
  --cs-text: #F1F5F9;
  --cs-muted: #94A3B8;
  --cs-border: #233449;
  --cs-success: #22C55E;
  --cs-warning: #F59E0B;
  --cs-danger: #EF4444;
  --cs-radius: 18px;
  --cs-shadow: 0 22px 60px rgba(0, 0, 0, .35);
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
  font-family: "Segoe UI", "Nirmala UI", "Noto Sans Kannada", -apple-system,
    BlinkMacSystemFont, Inter, Roboto, "Helvetica Neue", Arial, sans-serif;
}

/* ---------- background: gradient + fading cyber grid ---------- */
.stApp {
  color: var(--cs-text);
  background:
    radial-gradient(1100px 620px at 12% -8%, rgba(34, 211, 238, .15), transparent 60%),
    radial-gradient(900px 560px at 92% 2%, rgba(59, 130, 246, .15), transparent 58%),
    radial-gradient(900px 700px at 50% 112%, rgba(34, 211, 238, .07), transparent 60%),
    linear-gradient(180deg, #050B14 0%, #081525 52%, #050B14 100%);
  background-attachment: fixed;
}
.stApp::before {
  content: "";
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(35, 52, 73, .30) 1px, transparent 1px),
    linear-gradient(90deg, rgba(35, 52, 73, .30) 1px, transparent 1px);
  background-size: 52px 52px;
  -webkit-mask-image: radial-gradient(ellipse 85% 65% at 50% 0%, #000 18%, transparent 80%);
  mask-image: radial-gradient(ellipse 85% 65% at 50% 0%, #000 18%, transparent 80%);
  opacity: .55;
}
[data-testid="stAppViewContainer"] { position: relative; z-index: 1; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"],
[data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"],
[data-testid="stDecoration"],
[data-testid="stHeaderActionElements"],
#MainMenu,
footer { display: none !important; }
[data-testid="stHeader"] { height: 2.6rem; }

.block-container {
  max-width: 1240px;
  padding: 4.4rem 1.5rem 3rem;
}
@media (max-width: 640px) {
  .block-container { padding: 3.6rem .85rem 2rem; }
}

h1, h2, h3, h4, h5 { color: var(--cs-text); letter-spacing: -.02em; font-weight: 700; }
p, li, label, span, div { color: inherit; }
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li { color: #c7d2e0; }
a { color: var(--cs-accent); }

/* ---------- brand bar ---------- */
.cs-brandbar {
  display: flex; align-items: center; justify-content: space-between;
  gap: 1rem; flex-wrap: wrap; margin-bottom: .6rem;
}
.cs-brand-left { display: flex; align-items: center; gap: .65rem; }
.cs-brand-logo {
  width: 38px; height: 38px; display: grid; place-items: center;
  border-radius: 11px; background: rgba(15, 28, 45, .8);
  border: 1px solid var(--cs-border);
  box-shadow: 0 0 22px rgba(34, 211, 238, .16) inset;
}
.cs-brand-name { font-size: 1rem; font-weight: 800; letter-spacing: -.01em; }
.cs-brand-name span { color: var(--cs-accent); }
.cs-brand-tag {
  font-size: .68rem; letter-spacing: .06em; text-transform: uppercase;
  color: var(--cs-muted);
}
.cs-brand-status {
  display: inline-flex; align-items: center; gap: .5rem;
  font-size: .74rem; color: #a9c6d8; padding: .45rem .8rem;
  border: 1px solid var(--cs-border); border-radius: 999px;
  background: rgba(15, 28, 45, .7);
}
.cs-pulse {
  width: 8px; height: 8px; border-radius: 999px; background: var(--cs-success);
  box-shadow: 0 0 0 0 rgba(34, 197, 94, .6); animation: cs-pulse 2.4s infinite;
}
@keyframes cs-pulse {
  0% { box-shadow: 0 0 0 0 rgba(34, 197, 94, .55); }
  70% { box-shadow: 0 0 0 9px rgba(34, 197, 94, 0); }
  100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
}

/* ---------- navigation ---------- */
.st-key-topnav {
  background: rgba(8, 21, 37, .72);
  border: 1px solid var(--cs-border);
  border-radius: 16px;
  padding: 8px 10px;
  margin-bottom: 1.4rem;
  -webkit-backdrop-filter: blur(10px);
  backdrop-filter: blur(10px);
}
.st-key-topnav .stButton > button {
  background: transparent;
  border: 1px solid transparent;
  color: var(--cs-muted);
  border-radius: 10px;
  min-height: 38px;
  padding: .35rem .8rem;
  font-weight: 600;
  font-size: .9rem;
}
.st-key-topnav .stButton > button:hover {
  color: var(--cs-text);
  background: rgba(34, 211, 238, .08);
  border-color: rgba(34, 211, 238, .25);
  transform: none;
  box-shadow: none;
}
.st-key-topnav .stButton > button[kind="primary"],
.st-key-topnav [data-testid="stBaseButton-primary"] {
  color: #03121b;
  background: linear-gradient(135deg, #22D3EE, #3B82F6);
  border-color: transparent;
  box-shadow: 0 6px 20px rgba(34, 211, 238, .25);
}

/* ---------- generic buttons ---------- */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
  border-radius: 12px;
  border: 1px solid var(--cs-border);
  background: rgba(15, 28, 45, .8);
  color: var(--cs-text);
  font-weight: 600;
  min-height: 42px;
  transition: transform .16s ease, box-shadow .16s ease,
    border-color .16s ease, background .16s ease;
}
.stButton > button p, .stLinkButton > a p { color: inherit !important; }
.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
.stLinkButton > a:focus-visible,
.st-key-topnav button:focus-visible,
summary:focus-visible,
a:focus-visible {
  outline: 2px solid var(--cs-accent) !important;
  outline-offset: 2px !important;
  box-shadow: 0 0 0 4px rgba(34, 211, 238, .22) !important;
}
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {
  border-color: var(--cs-accent);
  box-shadow: 0 0 0 3px rgba(34, 211, 238, .12);
  transform: translateY(-1px);
}
.stDownloadButton > button,
.stDownloadButton > button p {
  color: var(--cs-text) !important;
  font-weight: 700;
}
.stDownloadButton > button {
  background: rgba(34, 211, 238, .12);
  border-color: rgba(34, 211, 238, .45);
}
.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #22D3EE, #3B82F6);
  color: #03121b;
  border-color: transparent;
  box-shadow: 0 8px 26px rgba(34, 211, 238, .28);
}
[data-testid="stBaseButton-primary"] p,
.stButton > button[kind="primary"] p {
  color: #03121b !important;
  font-weight: 700;
}
.stButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover {
  box-shadow: 0 10px 32px rgba(59, 130, 246, .38);
}
.st-key-hero-cta .stButton > button { min-height: 48px; font-size: .98rem; }
.st-key-hero-cta { margin: .2rem 0 1.6rem; }

/* ---------- hero ---------- */
.cs-hero {
  position: relative; overflow: hidden;
  border: 1px solid var(--cs-border);
  border-radius: 24px;
  padding: 2.2rem 2.2rem;
  background:
    radial-gradient(700px 300px at 0% 0%, rgba(34, 211, 238, .10), transparent 60%),
    linear-gradient(135deg, rgba(15, 28, 45, .96), rgba(8, 21, 37, .92));
  box-shadow: var(--cs-shadow), inset 0 1px 0 rgba(255, 255, 255, .04);
}
.cs-hero-grid {
  display: grid; grid-template-columns: 1.15fr .85fr; gap: 1.4rem;
  align-items: center;
}
.cs-eyebrow {
  display: inline-flex; align-items: center; gap: .5rem;
  font-size: .74rem; letter-spacing: .12em; text-transform: uppercase;
  color: var(--cs-accent); font-weight: 700;
}
.cs-eyebrow::before {
  content: ""; width: 22px; height: 1px; background: var(--cs-accent);
  display: inline-block;
}
.cs-hero h1 {
  font-size: clamp(2rem, 4.4vw, 3.4rem);
  line-height: 1.04; margin: .55rem 0 .8rem; font-weight: 800;
}
.cs-hero h1 .cs-grad {
  background: linear-gradient(100deg, #22D3EE 0%, #3B82F6 55%, #a78bfa 100%);
  -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent; color: transparent;
}
.cs-hero p.cs-lead {
  color: #b9c9d9; font-size: 1.02rem; line-height: 1.6; max-width: 34rem;
  margin: 0 0 1.1rem;
}
.cs-chips { display: flex; flex-wrap: wrap; gap: .5rem; }
.cs-chip {
  font-size: .72rem; letter-spacing: .04em; color: #a7e8f4;
  background: rgba(34, 211, 238, .08);
  border: 1px solid rgba(34, 211, 238, .28);
  border-radius: 999px; padding: .3rem .7rem;
}
.cs-hero-art { display: flex; justify-content: center; align-items: center; }
.cs-hero-art svg { width: 100%; max-width: 400px; height: auto; }
.cs-orbit { transform-box: view-box; transform-origin: 220px 200px; animation: cs-spin 30s linear infinite; }
.cs-orbit-rev { transform-box: view-box; transform-origin: 220px 200px; animation: cs-spin 44s linear infinite reverse; }
@keyframes cs-spin { to { transform: rotate(360deg); } }
@media (max-width: 820px) {
  .cs-hero-grid { grid-template-columns: 1fr; }
  .cs-hero { padding: 1.6rem 1.3rem; }
  /* Headline first on phones; the orbit art becomes a compact decorative footer. */
  .cs-hero-art { order: 2; max-height: 150px; overflow: hidden; }
  .cs-hero-art svg { max-width: 150px; }
}

/* ---------- compact home hero (V3.1) ---------- */
.cs-home-hero {
  border: 1px solid var(--cs-border);
  border-radius: 20px;
  padding: 1.5rem 1.7rem;
  background:
    radial-gradient(620px 260px at 0% 0%, rgba(34, 211, 238, .10), transparent 62%),
    linear-gradient(135deg, rgba(15, 28, 45, .96), rgba(8, 21, 37, .92));
  box-shadow: var(--cs-shadow), inset 0 1px 0 rgba(255, 255, 255, .04);
}
.cs-home-shield {
  width: 46px; height: 46px; display: grid; place-items: center;
  border-radius: 13px; margin-bottom: .65rem;
  background: rgba(34, 211, 238, .09);
  border: 1px solid rgba(34, 211, 238, .28);
  box-shadow: 0 0 30px rgba(34, 211, 238, .14) inset;
}
.cs-home-hero h1 {
  font-size: clamp(2rem, 4.6vw, 3rem);
  line-height: 1.05; margin: .35rem 0 .5rem; font-weight: 800;
}
.cs-home-lead {
  color: #b9c9d9; font-size: 1rem; line-height: 1.55;
  max-width: 44rem; margin: 0;
}
.st-key-home-cta { margin: .9rem 0 .2rem; }
.st-key-home-cta .stButton > button { min-height: 52px; font-size: 1rem; }
.cs-quick-label {
  font-size: .72rem; letter-spacing: .12em; text-transform: uppercase;
  color: var(--cs-muted); font-weight: 700; margin: 1.1rem 0 .45rem;
}
.st-key-quick-scans .stButton > button {
  min-height: 44px; justify-content: flex-start; text-align: left;
  font-size: .86rem; padding: .45rem .8rem;
}
.cs-protect-card {
  border: 1px solid var(--cs-border); border-radius: 16px;
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
  padding: 1rem 1.1rem; height: 100%;
}
.cs-protect-card h3 { margin: .1rem 0 .35rem; font-size: 1rem; }
.cs-protect-card p { margin: 0; font-size: .82rem; color: #c2cfdd; line-height: 1.5; }

/* ---------- section headers ---------- */
.cs-section { margin: 2.2rem 0 1rem; }
.cs-section .cs-eyebrow { margin-bottom: .4rem; }
.cs-section h2 { font-size: clamp(1.4rem, 2.4vw, 1.9rem); margin: 0 0 .35rem; }
.cs-section p { color: var(--cs-muted); margin: 0; max-width: 60rem; line-height: 1.55; }

/* ---------- stat cards ---------- */
.cs-stat-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: .4rem 0 .6rem;
}
@media (max-width: 900px) { .cs-stat-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 480px) { .cs-stat-grid { grid-template-columns: 1fr; } }
.cs-stat {
  border: 1px solid var(--cs-border); border-radius: 16px;
  padding: 1.1rem 1.15rem;
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .03);
  transition: border-color .18s ease, transform .18s ease;
}
.cs-stat:hover { border-color: rgba(34, 211, 238, .45); transform: translateY(-2px); }
.cs-stat .cs-value {
  font-size: 1.9rem; font-weight: 800; line-height: 1.1;
  background: linear-gradient(100deg, #22D3EE, #3B82F6);
  -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent;
}
.cs-stat .cs-label { font-size: .86rem; font-weight: 600; color: var(--cs-text); margin-top: .3rem; }
.cs-stat .cs-note { font-size: .74rem; color: var(--cs-muted); margin-top: .2rem; line-height: 1.4; }

/* ---------- keyed feature cards ---------- */
[class*="st-key-feature-"] {
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
  border: 1px solid var(--cs-border);
  border-radius: 18px;
  padding: 1.15rem 1.15rem 1rem;
  height: 100%;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .03);
  transition: border-color .18s ease, transform .18s ease, box-shadow .18s ease;
}
[class*="st-key-feature-"]:hover {
  border-color: rgba(34, 211, 238, .45);
  transform: translateY(-2px);
  box-shadow: 0 16px 40px rgba(0, 0, 0, .28);
}
.cs-feature-icon {
  width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center;
  background: rgba(34, 211, 238, .10); border: 1px solid rgba(34, 211, 238, .25);
  color: var(--cs-accent); margin-bottom: .7rem;
}
.cs-feature h3 { font-size: 1.02rem; margin: 0 0 .35rem; }
.cs-feature p { font-size: .82rem; color: var(--cs-muted); line-height: 1.5; margin: 0 0 .4rem; }
[class*="st-key-feature-"] .stButton > button {
  background: transparent; border: none; color: var(--cs-accent);
  padding: 0; min-height: 30px; font-size: .82rem; justify-content: flex-start;
}
[class*="st-key-feature-"] .stButton > button:hover {
  color: #7fe9fa; transform: none; box-shadow: none;
}

/* ---------- aligned cards / input ---------- */
.cs-card {
  border: 1px solid var(--cs-border); border-radius: var(--cs-radius);
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
  padding: 1.25rem 1.3rem; box-shadow: var(--cs-shadow);
}
.st-key-message-card {
  border: 1px solid var(--cs-border); border-radius: var(--cs-radius);
  background: linear-gradient(160deg, rgba(15, 28, 45, .96), rgba(8, 21, 37, .92));
  padding: 1.25rem 1.3rem; box-shadow: var(--cs-shadow);
}
.st-key-side-card {
  border: 1px solid var(--cs-border); border-radius: var(--cs-radius);
  background: rgba(8, 21, 37, .72); padding: 1.1rem 1.2rem;
}
.cs-card h3, .st-key-side-card h3 { font-size: 1rem; margin: 0 0 .5rem; }
.cs-card p, .st-key-side-card p { font-size: .85rem; color: var(--cs-muted); line-height: 1.55; margin: 0 0 .5rem; }
.cs-card ul, .st-key-side-card ul { margin: .2rem 0 .4rem 1.1rem; padding: 0; }
.cs-card li, .st-key-side-card li { font-size: .84rem; color: #c2cfdd; line-height: 1.5; margin-bottom: .3rem; }

/* ---------- text inputs ---------- */
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
  background: rgba(5, 11, 20, .72) !important;
  color: var(--cs-text) !important;
  border: 1px solid var(--cs-border) !important;
  border-radius: 14px !important;
  font-size: .95rem !important;
  line-height: 1.55 !important;
}
[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextInput"] input:focus {
  border-color: var(--cs-accent) !important;
  box-shadow: 0 0 0 3px rgba(34, 211, 238, .14) !important;
}
[data-testid="stTextArea"] label p,
[data-testid="stTextInput"] label p { color: var(--cs-muted) !important; font-weight: 600; }
[data-testid="stTextArea"] textarea::placeholder { color: #5b7189 !important; }

.cs-charcount { display: flex; justify-content: flex-end; font-size: .74rem; color: var(--cs-muted); margin: -.2rem 0 .5rem; }
.cs-charcount b { color: var(--cs-accent); font-weight: 700; }

/* ---------- alerts ---------- */
[data-testid="stAlert"] {
  border-radius: 14px; border: 1px solid var(--cs-border);
  background: rgba(15, 28, 45, .9);
}
[data-testid="stAlert"] p { color: #dbe6f3; }

/* ---------- radio pills ---------- */
[data-testid="stRadio"] > div { gap: .4rem; flex-wrap: wrap; }
[data-testid="stRadio"] label {
  background: rgba(15, 28, 45, .7); border: 1px solid var(--cs-border);
  border-radius: 999px; padding: .3rem .9rem; margin: 0;
}
[data-testid="stRadio"] label:has(input:checked) {
  border-color: var(--cs-accent); background: rgba(34, 211, 238, .12);
}
[data-testid="stRadio"] label p { color: var(--cs-text) !important; font-weight: 600; }

/* ---------- result banner ---------- */
.cs-result-banner {
  position: relative; overflow: hidden;
  border-radius: 20px; padding: 1.5rem 1.6rem; margin: .2rem 0 1rem;
  border: 1px solid var(--cs-border);
  background: linear-gradient(135deg, rgba(15, 28, 45, .97), rgba(8, 21, 37, .94));
  box-shadow: var(--cs-shadow);
}
.cs-result-banner::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(500px 200px at 100% 0%, rgba(239, 68, 68, .10), transparent 65%);
}
.cs-result-banner.cs-ham::after {
  background: radial-gradient(500px 200px at 100% 0%, rgba(34, 197, 94, .10), transparent 65%);
}
.cs-result-banner.cs-spam { border-left: 5px solid var(--cs-danger); }
.cs-result-banner.cs-ham { border-left: 5px solid var(--cs-success); }
.cs-result-kicker { font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; color: var(--cs-muted); }
.cs-result-head { display: flex; align-items: center; gap: .8rem; flex-wrap: wrap; margin: .35rem 0 .45rem; }
.cs-result-head h2 { margin: 0; font-size: clamp(1.5rem, 3vw, 2.1rem); }
.cs-result-badge {
  font-size: .72rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
  padding: .3rem .7rem; border-radius: 999px; border: 1px solid transparent;
}
.cs-result-badge.cs-spam { color: #ffd7d7; background: rgba(239, 68, 68, .14); border-color: rgba(239, 68, 68, .55); }
.cs-result-badge.cs-ham { color: #c8ffe0; background: rgba(34, 197, 94, .13); border-color: rgba(34, 197, 94, .5); }
.cs-result-caveat { font-size: .85rem; color: var(--cs-muted); max-width: 58rem; line-height: 1.5; }

/* ---------- layer headers ---------- */
.cs-layer { display: flex; align-items: flex-start; gap: .8rem; margin: 1.6rem 0 .7rem; }
.cs-layer-num {
  flex: 0 0 auto; width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center;
  font-weight: 800; font-size: .95rem; color: #03121b;
  background: linear-gradient(135deg, #22D3EE, #3B82F6);
  box-shadow: 0 8px 22px rgba(34, 211, 238, .25);
}
.cs-layer.cs-layer-2 .cs-layer-num { background: linear-gradient(135deg, #F59E0B, #f97316); box-shadow: 0 8px 22px rgba(245, 158, 11, .22); }
.cs-layer.cs-layer-3 .cs-layer-num { background: linear-gradient(135deg, #22C55E, #10b981); box-shadow: 0 8px 22px rgba(34, 197, 94, .22); }
.cs-layer h3 { margin: 0; font-size: 1.05rem; }
.cs-layer p { margin: .15rem 0 0; font-size: .8rem; color: var(--cs-muted); line-height: 1.45; }

/* ---------- gauge ---------- */
.cs-gauge {
  border: 1px solid var(--cs-border); border-radius: 16px;
  padding: 1.1rem 1.25rem 1rem; margin: .2rem 0 .5rem;
  background: linear-gradient(135deg, rgba(14, 33, 50, .95), rgba(9, 20, 32, .95));
}
.cs-gauge-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; flex-wrap: wrap; }
.cs-gauge-kicker { font-size: .72rem; letter-spacing: .1em; text-transform: uppercase; color: #7fd4ea; font-weight: 700; }
.cs-gauge-value { font-size: 2.2rem; font-weight: 800; color: var(--cs-text); line-height: 1; font-variant-numeric: tabular-nums; }
.cs-gauge-value span { font-size: .95rem; color: var(--cs-muted); font-weight: 500; }
.cs-gauge-chip {
  font-size: .74rem; color: #cfe6f5; border: 1px solid var(--cs-border);
  background: rgba(5, 11, 20, .55); border-radius: 999px; padding: .3rem .7rem;
}
.cs-gauge-track {
  position: relative; height: 16px; margin: 1.6rem 0 2.2rem; border-radius: 999px;
  background: linear-gradient(90deg, #123049, #1d5a78);
  border: 1px solid var(--cs-border); overflow: visible;
}
.cs-gauge-fill {
  height: 100%; border-radius: 999px;
  background: linear-gradient(90deg, #22C55E, #F59E0B 58%, #EF4444);
  width: var(--fill); animation: cs-fill .9s cubic-bezier(.22, .61, .36, 1) both;
  box-shadow: 0 0 18px rgba(239, 68, 68, .25);
}
@keyframes cs-fill { from { width: 0; } to { width: var(--fill); } }
.cs-gauge-marker {
  position: absolute; top: -6px; bottom: -6px; width: 2px;
  background: #eaf6ff; box-shadow: 0 0 0 2px rgba(5, 11, 20, .7);
}
.cs-gauge-marker span {
  position: absolute; top: 22px; left: 50%; transform: translateX(-50%);
  font-size: .72rem; color: #cfe6f5; white-space: nowrap;
  background: rgba(5, 11, 20, .92); padding: 0 .3rem; border-radius: 4px;
}
.cs-gauge-scale { display: flex; justify-content: space-between; font-size: .76rem; color: var(--cs-muted); }
.cs-gauge-caption { font-size: .78rem; color: var(--cs-muted); line-height: 1.5; margin: .1rem 0 1rem; }

/* ---------- contribution bars ---------- */
.cs-bars { margin: .2rem 0 .4rem; }
.cs-bar-row { display: grid; grid-template-columns: minmax(90px, 1fr) 2.1fr auto; gap: .6rem; align-items: center; margin: .35rem 0; }
.cs-bar-term { font-size: .8rem; color: #c2cfdd; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cs-bar-track { height: 9px; border-radius: 999px; background: rgba(35, 52, 73, .55); overflow: hidden; }
.cs-bar-fill { height: 100%; border-radius: 999px; }
.cs-bar-fill.cs-pos { background: linear-gradient(90deg, #f97316, #EF4444); }
.cs-bar-fill.cs-neg { background: linear-gradient(90deg, #22D3EE, #22C55E); }
.cs-bar-val { font-size: .74rem; font-variant-numeric: tabular-nums; color: var(--cs-muted); }
.cs-bars-empty { font-size: .8rem; color: var(--cs-muted); }
.cs-subhead { font-size: .8rem; letter-spacing: .05em; text-transform: uppercase; color: var(--cs-muted); font-weight: 700; margin: .8rem 0 .3rem; }

/* ---------- rule signal cards ---------- */
.cs-signal-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: .8rem; margin: .4rem 0 .6rem; }
@media (max-width: 900px) { .cs-signal-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 560px) { .cs-signal-grid { grid-template-columns: 1fr; } }
.cs-signal {
  border: 1px solid rgba(245, 158, 11, .28); border-radius: 14px;
  background: linear-gradient(160deg, rgba(245, 158, 11, .07), rgba(15, 28, 45, .9));
  padding: .9rem 1rem;
}
.cs-signal .cs-signal-top { display: flex; align-items: center; justify-content: space-between; gap: .5rem; margin-bottom: .3rem; }
.cs-signal .cs-signal-title { font-size: .88rem; font-weight: 700; color: #fde7c7; }
.cs-signal .cs-rule-badge {
  font-size: .62rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
  color: #f7c66b; background: rgba(245, 158, 11, .12);
  border: 1px solid rgba(245, 158, 11, .35); border-radius: 999px; padding: .16rem .45rem;
}
.cs-signal p { font-size: .78rem; color: #c2cfdd; margin: 0; line-height: 1.45; }

/* ---------- awareness cards ---------- */
.cs-aw-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem;
  align-items: start; margin: .5rem 0 .6rem;
}
@media (max-width: 860px) { .cs-aw-grid { grid-template-columns: 1fr; } }
.cs-aw-card {
  border: 1px solid var(--cs-border); border-radius: 18px; overflow: hidden;
  background: linear-gradient(160deg, rgba(15, 28, 45, .95), rgba(8, 21, 37, .92));
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .03);
}
.cs-aw-card[open] {
  border-color: rgba(34, 211, 238, .45); box-shadow: 0 18px 44px rgba(0, 0, 0, .30);
}
.cs-aw-emergency {
  border-color: rgba(239, 68, 68, .32);
  background: linear-gradient(160deg, rgba(43, 16, 22, .55), rgba(8, 21, 37, .92));
}
.cs-aw-emergency-body { display: flex; gap: .8rem; align-items: flex-start; padding-top: 1rem; }
.cs-aw-emergency .cs-aw-icon {
  color: #fca5a5; background: rgba(239, 68, 68, .10); border-color: rgba(239, 68, 68, .30);
}
.cs-aw-emergency p { margin: .25rem 0 .55rem; }
.cs-aw-actions { display: flex; flex-wrap: wrap; gap: .45rem; }
.cs-aw-card summary {
  list-style: none; cursor: pointer; padding: 1rem 1.1rem;
  display: flex; align-items: center; gap: .8rem;
}
.cs-aw-card summary::-webkit-details-marker { display: none; }
.cs-aw-icon {
  width: 42px; height: 42px; flex: 0 0 auto; border-radius: 12px;
  display: grid; place-items: center; color: var(--cs-accent);
  background: rgba(34, 211, 238, .09); border: 1px solid rgba(34, 211, 238, .22);
}
.cs-aw-title { display: block; font-size: .98rem; font-weight: 700; color: var(--cs-text); }
.cs-aw-sub { display: block; font-size: .76rem; color: var(--cs-muted); margin-top: .2rem; line-height: 1.45; }
.cs-aw-chev { margin-left: auto; color: var(--cs-muted); transition: transform .2s ease; }
.cs-aw-card[open] .cs-aw-chev { transform: rotate(180deg); }
.cs-aw-body { padding: 0 1.1rem 1.15rem; }
.cs-aw-body p { font-size: .84rem; color: #c2cfdd; line-height: 1.55; margin: .2rem 0 .7rem; }
.cs-aw-example {
  border-left: 3px solid var(--cs-accent); border-radius: 0 10px 10px 0;
  background: rgba(5, 11, 20, .5); padding: .65rem .8rem; margin: .2rem 0 .8rem;
  font-size: .8rem; color: #b9c9d9; line-height: 1.5;
}
.cs-aw-cols { display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; }
@media (max-width: 560px) { .cs-aw-cols { grid-template-columns: 1fr; } }
.cs-aw-h { font-size: .7rem; letter-spacing: .08em; text-transform: uppercase; font-weight: 800; margin: .2rem 0 .35rem; }
.cs-aw-h.cs-warn { color: var(--cs-warning); }
.cs-aw-h.cs-do { color: var(--cs-success); }
.cs-aw-list { margin: 0; padding-left: 1.05rem; }
.cs-aw-list li { font-size: .8rem; color: #c2cfdd; line-height: 1.45; margin-bottom: .28rem; }

/* ---------- pipeline ---------- */
.cs-pipeline { display: flex; flex-wrap: wrap; gap: .5rem; align-items: stretch; margin: .6rem 0 1rem; }
.cs-step {
  flex: 1 1 130px; min-width: 120px;
  border: 1px solid var(--cs-border); border-radius: 14px; padding: .75rem .8rem;
  background: rgba(15, 28, 45, .8);
}
.cs-step .cs-step-num { font-size: .68rem; font-weight: 800; color: var(--cs-accent); letter-spacing: .1em; }
.cs-step .cs-step-title { font-size: .84rem; font-weight: 700; color: var(--cs-text); margin-top: .2rem; }
.cs-step .cs-step-note { font-size: .72rem; color: var(--cs-muted); margin-top: .15rem; line-height: 1.35; }

/* ---------- phone / screenshots ---------- */
.cs-phone-wrap { display: flex; flex-direction: column; align-items: center; gap: .5rem; }
.cs-phone-wrap svg { width: 100%; max-width: 300px; height: auto; }
.cs-figure-note { font-size: .72rem; color: var(--cs-muted); text-align: center; line-height: 1.4; }
.cs-real-badge {
  display: inline-block; font-size: .64rem; font-weight: 800; letter-spacing: .08em;
  text-transform: uppercase; color: #c8ffe0; background: rgba(34, 197, 94, .12);
  border: 1px solid rgba(34, 197, 94, .4); border-radius: 999px; padding: .18rem .5rem;
}
.cs-illus-badge {
  display: inline-block; font-size: .64rem; font-weight: 800; letter-spacing: .08em;
  text-transform: uppercase; color: #f7c66b; background: rgba(245, 158, 11, .1);
  border: 1px solid rgba(245, 158, 11, .35); border-radius: 999px; padding: .18rem .5rem;
}

/* ---------- metric / performance ---------- */
.cs-metric-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: .9rem; margin: .5rem 0 .6rem; }
@media (max-width: 760px) { .cs-metric-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 460px) { .cs-metric-grid { grid-template-columns: 1fr; } }
.cs-metric {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.1rem;
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
}
.cs-metric .cs-m-label { font-size: .74rem; letter-spacing: .06em; text-transform: uppercase; color: var(--cs-muted); }
.cs-metric .cs-m-value { font-size: 1.7rem; font-weight: 800; color: var(--cs-text); margin-top: .2rem; font-variant-numeric: tabular-nums; }
.cs-metric .cs-m-note { font-size: .72rem; color: var(--cs-muted); margin-top: .2rem; }

.cs-cm { display: grid; grid-template-columns: auto 1fr 1fr; gap: .5rem; margin: .4rem 0 .6rem; }
.cs-cm .cs-cm-corner { }
.cs-cm .cs-cm-head, .cs-cm .cs-cm-row {
  font-size: .74rem; text-transform: uppercase; letter-spacing: .06em; color: var(--cs-muted);
  display: grid; place-items: center; font-weight: 700;
}
.cs-cm .cs-cm-cell {
  border-radius: 12px; padding: .8rem; border: 1px solid var(--cs-border);
  display: flex; flex-direction: column; gap: .15rem;
}
.cs-cm .cs-cm-count { font-size: 1.5rem; font-weight: 800; }
.cs-cm .cs-cm-name { font-size: .72rem; color: var(--cs-muted); }
.cs-cm .cs-cm-cell.cs-good { border-color: rgba(34, 197, 94, .35); }
.cs-cm .cs-cm-cell.cs-bad { border-color: rgba(239, 68, 68, .35); }
.cs-cm .cs-good .cs-cm-count { color: #86efac; }
.cs-cm .cs-bad .cs-cm-count { color: #fca5a5; }

.cs-split { margin: .4rem 0 .8rem; }
.cs-split-bar { display: flex; height: 26px; border-radius: 999px; overflow: hidden; border: 1px solid var(--cs-border); }
.cs-split-seg { display: grid; place-items: center; font-size: .7rem; font-weight: 700; color: #04121b; }
.cs-split-train { background: linear-gradient(90deg, #22D3EE, #3B82F6); }
.cs-split-val { background: #a78bfa; }
.cs-split-test { background: #F59E0B; }
.cs-legend { display: flex; gap: 1rem; flex-wrap: wrap; margin-top: .45rem; font-size: .76rem; color: var(--cs-muted); }
.cs-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: .35rem; }

.cs-baseline { display: flex; flex-direction: column; gap: .8rem; margin: .4rem 0 .6rem; }
.cs-baseline-row { border: 1px solid var(--cs-border); border-radius: 14px; padding: .8rem .95rem; background: rgba(15, 28, 45, .7); }
.cs-baseline-name { font-size: .84rem; font-weight: 700; margin-bottom: .45rem; }
.cs-baseline-line { display: grid; grid-template-columns: 74px 1fr 62px; gap: .5rem; align-items: center; margin: .22rem 0; }
.cs-baseline-line span { font-size: .72rem; color: var(--cs-muted); }
.cs-baseline-track { height: 8px; border-radius: 999px; background: rgba(35, 52, 73, .55); overflow: hidden; }
.cs-baseline-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #22D3EE, #3B82F6); }
.cs-baseline-fill.cs-p { background: linear-gradient(90deg, #22C55E, #16a34a); }
.cs-baseline-fill.cs-r { background: linear-gradient(90deg, #F59E0B, #f97316); }
.cs-baseline-val { font-size: .72rem; text-align: right; color: #c2cfdd; font-variant-numeric: tabular-nums; }

/* ---------- definition grid ---------- */
.cs-defs { display: grid; grid-template-columns: 1fr 1fr; gap: .5rem .9rem; margin: .4rem 0 .6rem; }
@media (max-width: 620px) { .cs-defs { grid-template-columns: 1fr; } }
.cs-def { display: flex; justify-content: space-between; gap: .8rem; border-bottom: 1px dashed rgba(35, 52, 73, .8); padding: .45rem 0; }
.cs-def span { font-size: .8rem; color: var(--cs-muted); }
.cs-def b { font-size: .8rem; color: var(--cs-text); font-weight: 700; text-align: right; }

/* ---------- callouts / footer ---------- */
.cs-callout {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.1rem;
  background: rgba(8, 21, 37, .7);
}
.cs-callout.cs-warn { border-color: rgba(245, 158, 11, .4); background: rgba(245, 158, 11, .06); }
.cs-callout.cs-danger { border-color: rgba(239, 68, 68, .4); background: rgba(239, 68, 68, .06); }
.cs-callout.cs-good { border-color: rgba(34, 197, 94, .4); background: rgba(34, 197, 94, .06); }
.cs-callout h4 { margin: 0 0 .3rem; font-size: .9rem; }
.cs-callout p { margin: 0; font-size: .82rem; color: #c2cfdd; line-height: 1.5; }

.cs-footer {
  margin-top: 3rem; padding: 1.4rem 0 .4rem; border-top: 1px solid var(--cs-border);
  display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
  align-items: center;
}
.cs-footer .cs-f-brand { font-size: .9rem; font-weight: 800; }
.cs-footer .cs-f-brand span { color: var(--cs-accent); }
.cs-footer .cs-f-note { font-size: .74rem; color: var(--cs-muted); }
.cs-footer .cs-f-links { display: flex; gap: .9rem; font-size: .76rem; flex-wrap: wrap; }
.cs-footer a { color: var(--cs-muted); text-decoration: none; }
.cs-footer a:hover { color: var(--cs-accent); }

/* ---------- light inactive / helper text ---------- */
.cs-muted { color: var(--cs-muted); font-size: .82rem; line-height: 1.5; }
.cs-small { font-size: .78rem; color: var(--cs-muted); }
.cs-mt { margin-top: .8rem; }

/* ---------- navigation pills ---------- */
.st-key-topnav [data-testid="stButtonGroup"] { width: 100%; }
.st-key-topnav [data-testid="stButtonGroup"] > div[role="radiogroup"],
.st-key-topnav [data-testid="stPills"] > div {
  display: flex; flex-wrap: wrap; gap: .3rem; width: 100%;
}
.st-key-topnav [data-testid="stButtonGroup"] button[data-variant="pills"],
.st-key-topnav [data-testid="stPills"] button {
  background: transparent;
  border: 1px solid transparent;
  color: var(--cs-muted);
  border-radius: 10px;
  min-height: 38px;
  height: auto;
  padding: .35rem .85rem;
  font-weight: 600;
  font-size: .9rem;
  transition: color .15s ease, background .15s ease, border-color .15s ease;
}
.st-key-topnav [data-testid="stButtonGroup"] button[data-variant="pills"]:hover,
.st-key-topnav [data-testid="stPills"] button:hover {
  color: var(--cs-text);
  background: rgba(34, 211, 238, .08);
  border-color: rgba(34, 211, 238, .25);
}
.st-key-topnav [data-testid="stButtonGroup"] button[aria-checked="true"],
.st-key-topnav [data-testid="stButtonGroup"] button[aria-pressed="true"],
.st-key-topnav [data-testid="stButtonGroup"] button[aria-selected="true"],
.st-key-topnav [data-testid="stButtonGroup"] button[data-selected="true"],
.st-key-topnav [data-testid="stPills"] button[aria-checked="true"],
.st-key-topnav [data-testid="stPills"] button[aria-pressed="true"],
.st-key-topnav [data-testid="stPills"] button[aria-selected="true"] {
  color: #03121b;
  background: linear-gradient(135deg, #22D3EE, #3B82F6);
  border-color: transparent;
  box-shadow: 0 6px 20px rgba(34, 211, 238, .22);
}
.st-key-topnav [data-testid="stButtonGroup"] button[aria-checked="true"] p,
.st-key-topnav [data-testid="stButtonGroup"] button[aria-pressed="true"] p,
.st-key-topnav [data-testid="stButtonGroup"] button[aria-selected="true"] p,
.st-key-topnav [data-testid="stButtonGroup"] button[data-selected="true"] p,
.st-key-topnav [data-testid="stPills"] button[aria-checked="true"] p,
.st-key-topnav [data-testid="stPills"] button[aria-pressed="true"] p,
.st-key-topnav [data-testid="stPills"] button[aria-selected="true"] p { color: #03121b; font-weight: 700; }

/* ---------- message card internals ---------- */
.cs-card-title { font-size: 1rem; font-weight: 800; color: var(--cs-text); letter-spacing: -.01em; }
.cs-card-sub { font-size: .8rem; color: var(--cs-muted); line-height: 1.5; margin: .15rem 0 .8rem; }
.cs-side-list { margin: .3rem 0 .4rem 1.05rem; padding: 0; }
.cs-side-list li { font-size: .82rem; color: #c2cfdd; line-height: 1.5; margin-bottom: .3rem; }
.cs-side-list li b { color: var(--cs-text); }
.cs-divider { height: 1px; background: var(--cs-border); margin: .9rem 0; }
.st-key-side-card, [class*="st-key-side-card-"] { margin-bottom: 1rem; }

/* ---------- awareness helpers ---------- */
.cs-aw-meta {
  font-size: .78rem; color: var(--cs-muted); margin: .3rem 0 .7rem;
  border-left: 3px solid var(--cs-accent); padding-left: .7rem;
}
.cs-aw-meta b { color: var(--cs-text); }

.cs-report-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: .8rem; margin: .5rem 0 .6rem; }
@media (max-width: 760px) { .cs-report-grid { grid-template-columns: 1fr; } }
.cs-report-card {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.1rem;
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
}
.cs-report-name { font-size: .94rem; font-weight: 800; color: var(--cs-text); }
.cs-report-operator { font-size: .72rem; color: var(--cs-muted); margin: .15rem 0 .5rem; }
.cs-report-card p { font-size: .82rem; color: #c2cfdd; line-height: 1.5; margin: 0 0 .6rem; }
.cs-report-link {
  display: inline-block; font-size: .78rem; font-weight: 700; color: var(--cs-accent);
  border: 1px solid rgba(34, 211, 238, .35); border-radius: 9px;
  padding: .25rem .6rem; text-decoration: none;
}
.cs-report-link:hover { background: rgba(34, 211, 238, .12); }
.cs-report-phone { font-size: .78rem; color: #c2cfdd; margin-top: .5rem; }
.cs-report-phone b { color: var(--cs-accent); }
.cs-report-note { font-size: .72rem; color: var(--cs-muted); margin-top: .45rem; line-height: 1.45; }

/* ---------- facts / architecture ---------- */
.cs-facts { display: flex; flex-direction: column; gap: .45rem; margin: .6rem 0 .9rem; }
.cs-facts div { display: flex; justify-content: space-between; gap: .8rem; border-bottom: 1px dashed rgba(35, 52, 73, .8); padding-bottom: .4rem; }
.cs-facts span { font-size: .76rem; color: var(--cs-muted); }
.cs-facts b { font-size: .78rem; color: var(--cs-text); text-align: right; }
.cs-arch {
  border: 1px solid var(--cs-border); border-radius: 18px; padding: 1rem;
  background: rgba(8, 21, 37, .55); margin: .4rem 0 .5rem; overflow-x: auto;
}
.cs-arch svg { display: block; width: 100%; min-width: 640px; height: auto; }

/* ---------- emergency strip ---------- */
.cs-emergency {
  margin-top: 2.2rem; padding: .95rem 1.15rem; border-radius: 14px;
  border: 1px solid rgba(239, 68, 68, .4);
  background: linear-gradient(135deg, rgba(239, 68, 68, .10), rgba(15, 28, 45, .85));
  display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
  align-items: center; font-size: .84rem; color: #e7eef7;
}
.cs-emergency strong { color: #fecaca; }
.cs-emergency a { color: #fca5a5; font-weight: 700; }
.cs-emergency a:hover { color: #fecaca; }
.cs-emergency-note { font-size: .72rem; color: var(--cs-muted); }

/* ---------- responsive columns ---------- */
@media (max-width: 640px) {
  [data-testid="stHorizontalBlock"] {
    flex-direction: column !important;
    flex-wrap: wrap !important;
    gap: .7rem !important;
  }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    width: 100% !important;
    flex: 1 1 100% !important;
    min-width: 100% !important;
  }
  .cs-brandbar { align-items: flex-start; }
  .cs-brand-status { font-size: .7rem; }
}

/* ---------- V3 components ---------- */
.cs-v3-overview {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: .95rem 1.1rem;
  background: linear-gradient(135deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
  margin: .3rem 0 .9rem;
}
.cs-v3-overview.cs-v3-good { border-left: 4px solid var(--cs-success); }
.cs-v3-overview.cs-v3-warn { border-left: 4px solid var(--cs-warning); }
.cs-v3-overview.cs-v3-danger { border-left: 4px solid var(--cs-danger); }
.cs-v3-overview p { margin: .45rem 0 0; font-size: .84rem; color: #c2cfdd; line-height: 1.55; }
.cs-v3-overview-head { display: flex; gap: .4rem; flex-wrap: wrap; align-items: center; }
.cs-v3-badge {
  display: inline-block; font-size: .64rem; font-weight: 800; letter-spacing: .07em;
  text-transform: uppercase; border-radius: 999px; padding: .17rem .52rem;
  border: 1px solid var(--cs-border); color: #cfe6f5; background: rgba(5, 11, 20, .55);
  white-space: nowrap;
}
.cs-v3-badge.cs-v3-good { color: #c8ffe0; background: rgba(34, 197, 94, .12); border-color: rgba(34, 197, 94, .45); }
.cs-v3-badge.cs-v3-warn { color: #fde7c7; background: rgba(245, 158, 11, .12); border-color: rgba(245, 158, 11, .45); }
.cs-v3-badge.cs-v3-danger { color: #ffd7d7; background: rgba(239, 68, 68, .12); border-color: rgba(239, 68, 68, .45); }
.cs-v3-badge.cs-v3-high { color: #ffd7d7; background: rgba(239, 68, 68, .12); border-color: rgba(239, 68, 68, .45); }
.cs-v3-badge.cs-v3-kind { color: #a7e8f4; background: rgba(34, 211, 238, .09); border-color: rgba(34, 211, 238, .3); }
.cs-v3-badge.cs-v3-neutral, .cs-v3-badge.cs-v3-info { color: var(--cs-muted); }

.cs-v3-indicator-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: .75rem; margin: .4rem 0 .8rem; }
@media (max-width: 760px) { .cs-v3-indicator-grid { grid-template-columns: 1fr; } }
.cs-v3-indicator {
  border: 1px solid var(--cs-border); border-radius: 14px; padding: .85rem .95rem;
  background: linear-gradient(160deg, rgba(15, 28, 45, .92), rgba(8, 21, 37, .88));
}
.cs-v3-indicator.cs-v3-sev-high { border-color: rgba(239, 68, 68, .35); }
.cs-v3-indicator.cs-v3-sev-warn { border-color: rgba(245, 158, 11, .3); }
.cs-v3-indicator-top { display: flex; justify-content: space-between; gap: .5rem; align-items: flex-start; }
.cs-v3-indicator-label { font-size: .9rem; font-weight: 700; color: var(--cs-text); }
.cs-v3-indicator p { font-size: .8rem; color: #c2cfdd; line-height: 1.5; margin: .35rem 0 0; }
.cs-v3-evidence { font-size: .74rem; color: var(--cs-muted); margin-top: .35rem; border-top: 1px dashed var(--cs-border); padding-top: .35rem; }

.cs-v3-url-list { display: flex; flex-direction: column; gap: .8rem; }
.cs-v3-url {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.1rem;
  background: rgba(8, 21, 37, .72);
}
.cs-v3-url-head { display: flex; justify-content: space-between; gap: .6rem; align-items: center; flex-wrap: wrap; }
.cs-v3-url-host { font-size: .94rem; font-weight: 800; color: var(--cs-accent); word-break: break-all; }
.cs-v3-url-facts { display: flex; gap: 1rem; flex-wrap: wrap; margin: .55rem 0; font-size: .76rem; color: var(--cs-muted); }
.cs-v3-url-facts b { color: #c2cfdd; }
.cs-v3-findings { list-style: none; margin: .3rem 0; padding: 0; }
.cs-v3-finding { border-left: 3px solid var(--cs-border); padding: .35rem 0 .35rem .65rem; margin: .35rem 0; }
.cs-v3-finding.cs-v3-sev-high { border-left-color: var(--cs-danger); }
.cs-v3-finding.cs-v3-sev-warn { border-left-color: var(--cs-warning); }
.cs-v3-finding div { font-size: .82rem; }
.cs-v3-finding p { margin: .15rem 0 0; font-size: .78rem; color: #c2cfdd; line-height: 1.45; }
.cs-v3-url-note { font-size: .74rem; color: var(--cs-muted); margin-top: .55rem; line-height: 1.45; }

.cs-v3-qr, .cs-v3-ocr, .cs-v3-language {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.1rem;
  background: rgba(8, 21, 37, .72); margin: .4rem 0 .8rem;
}
.cs-v3-qr-head { display: flex; gap: .4rem; flex-wrap: wrap; margin-bottom: .55rem; }
.cs-v3-payload {
  font-family: "Cascadia Code", Consolas, monospace; font-size: .8rem; color: #d7f4fb;
  background: rgba(5, 11, 20, .8); border: 1px dashed rgba(34, 211, 238, .35);
  border-radius: 10px; padding: .7rem .8rem; word-break: break-all; white-space: pre-wrap;
  user-select: text;
}
.cs-v3-upi { margin-top: .8rem; }
.cs-v3-upi-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .45rem .9rem; margin: .4rem 0; }
@media (max-width: 620px) { .cs-v3-upi-grid { grid-template-columns: 1fr; } }
.cs-v3-upi-grid div { border-bottom: 1px dashed rgba(35, 52, 73, .8); padding: .3rem 0; }
.cs-v3-upi-grid span { display: block; font-size: .68rem; text-transform: uppercase; letter-spacing: .06em; color: var(--cs-muted); }
.cs-v3-upi-grid b { font-size: .8rem; color: var(--cs-text); word-break: break-all; }
.cs-v3-warnings { margin: .5rem 0 0 1.05rem; padding: 0; }
.cs-v3-warnings li { font-size: .78rem; color: #fde7c7; line-height: 1.45; margin-bottom: .25rem; }
.cs-v3-ocr-text {
  font-family: "Cascadia Code", Consolas, monospace; font-size: .78rem; color: #d7f4fb;
  background: rgba(5, 11, 20, .8); border: 1px solid var(--cs-border); border-radius: 10px;
  padding: .7rem .8rem; white-space: pre-wrap; word-break: break-word; max-height: 260px; overflow: auto;
}

.cs-v3-rep-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: .7rem; margin: .3rem 0 .7rem; }
@media (max-width: 760px) { .cs-v3-rep-grid { grid-template-columns: 1fr; } }
.cs-v3-rep { border: 1px solid var(--cs-border); border-radius: 14px; padding: .8rem .9rem; background: rgba(8, 21, 37, .7); }
.cs-v3-rep.cs-v3-good { border-color: rgba(34, 197, 94, .35); }
.cs-v3-rep.cs-v3-danger { border-color: rgba(239, 68, 68, .4); }
.cs-v3-rep.cs-v3-warn { border-color: rgba(245, 158, 11, .35); }
.cs-v3-rep p { font-size: .8rem; color: #c2cfdd; line-height: 1.5; margin: .4rem 0; }
.cs-v3-small { font-size: .72rem; color: var(--cs-muted); line-height: 1.45; }

.cs-v3-uncertainty { border: 1px solid rgba(245, 158, 11, .35); border-radius: 14px; padding: .85rem 1rem; background: rgba(245, 158, 11, .05); margin: .3rem 0 .7rem; }
.cs-v3-uncertainty.cs-v3-u-very_high, .cs-v3-uncertainty.cs-v3-u-high { border-color: rgba(239, 68, 68, .35); background: rgba(239, 68, 68, .05); }
.cs-v3-uncertainty-head { display: flex; gap: .6rem; align-items: center; flex-wrap: wrap; }
.cs-v3-uncertainty-head span { font-size: .8rem; color: #c2cfdd; }
.cs-v3-uncertainty ul { margin: .55rem 0 0 1.05rem; padding: 0; }
.cs-v3-uncertainty li { font-size: .79rem; color: #c2cfdd; line-height: 1.5; margin-bottom: .25rem; }

.cs-v3-actions { border: 1px solid rgba(34, 197, 94, .3); border-radius: 14px; padding: .85rem 1rem; background: rgba(34, 197, 94, .05); margin: .3rem 0 .8rem; }
.cs-v3-actions ul { margin: .3rem 0 0 1.05rem; padding: 0; }
.cs-v3-actions li { font-size: .82rem; color: #d6f3e4; line-height: 1.5; margin-bottom: .3rem; }
.cs-v3-links { display: flex; gap: .7rem; flex-wrap: wrap; font-size: .8rem; margin: .3rem 0 .8rem; }

.cs-v3-table-wrap { overflow-x: auto; border: 1px solid var(--cs-border); border-radius: 14px; margin: .4rem 0 .9rem; background: rgba(8, 21, 37, .65); }
.cs-v3-table { width: 100%; border-collapse: collapse; min-width: 620px; }
.cs-v3-table caption { text-align: left; font-size: .75rem; color: var(--cs-muted); padding: .7rem .9rem .2rem; }
.cs-v3-table th, .cs-v3-table td { text-align: left; padding: .6rem .8rem; border-bottom: 1px solid rgba(35, 52, 73, .7); font-size: .78rem; color: #c2cfdd; vertical-align: top; }
.cs-v3-table th { font-size: .68rem; text-transform: uppercase; letter-spacing: .07em; color: var(--cs-muted); }
.cs-v3-table td b { color: var(--cs-text); }
.cs-v3-table td span { color: var(--cs-muted); font-size: .74rem; }
@media (max-width: 660px) {
  /* Stack the channel matrix as cards so no capability text is clipped off-screen. */
  .cs-v3-table-wrap { overflow-x: visible; border: 0; background: transparent; }
  .cs-v3-table { display: block; min-width: 0; }
  .cs-v3-table caption { padding: .1rem 0 .55rem; }
  .cs-v3-table thead { display: none; }
  .cs-v3-table tbody { display: block; }
  .cs-v3-table tr {
    display: block; margin-bottom: .55rem; padding: .6rem .75rem;
    border: 1px solid var(--cs-border); border-radius: 12px;
    background: rgba(8, 21, 37, .65);
  }
  .cs-v3-table td { display: block; border: 0; padding: .16rem 0; }
  .cs-v3-table td::before {
    content: attr(data-label); display: block;
    font-size: .62rem; text-transform: uppercase; letter-spacing: .07em;
    color: var(--cs-muted); margin-bottom: .05rem;
  }
  .cs-v3-table td:first-child { padding-bottom: .2rem; }
  .cs-v3-table td:first-child::before { display: none; }
  .cs-v3-table td:last-child { padding-top: .3rem; }
}

.cs-v3-advisory-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: .85rem; margin: .4rem 0 .9rem; align-items: start; }
@media (max-width: 860px) { .cs-v3-advisory-grid { grid-template-columns: 1fr; } }
.cs-v3-advisory { border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.05rem; background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9)); }
.cs-v3-advisory.cs-v3-danger { border-color: rgba(239, 68, 68, .35); }
.cs-v3-advisory.cs-v3-warn { border-color: rgba(245, 158, 11, .32); }
.cs-v3-advisory-top { display: flex; gap: .4rem; flex-wrap: wrap; margin-bottom: .4rem; }
.cs-v3-advisory h3 { margin: .1rem 0 .35rem; font-size: .98rem; }
.cs-v3-advisory p { font-size: .81rem; color: #c2cfdd; line-height: 1.5; margin: 0 0 .45rem; }
.cs-v3-advisory ul { margin: .2rem 0 .6rem 1.05rem; padding: 0; }
.cs-v3-advisory li { font-size: .78rem; color: #c2cfdd; line-height: 1.45; margin-bottom: .25rem; }
.cs-v3-advisory-source { font-size: .72rem; color: var(--cs-muted); border-top: 1px dashed var(--cs-border); padding-top: .45rem; }
.cs-v3-advisory-source a { color: var(--cs-accent); }

.cs-v3-assistant-question {
  border: 1px solid var(--cs-border); border-radius: 14px; padding: .7rem .9rem;
  background: rgba(5, 11, 20, .55); font-size: .86rem; color: var(--cs-text); margin: .7rem 0 .35rem;
}
.cs-v3-assistant-question span { display: block; font-size: .66rem; letter-spacing: .08em; text-transform: uppercase; color: var(--cs-muted); margin-bottom: .2rem; }
.cs-v3-assistant-reply { border: 1px solid rgba(34, 211, 238, .3); border-radius: 16px; padding: 1rem 1.1rem; background: rgba(34, 211, 238, .04); margin-bottom: .9rem; }
.cs-v3-assistant-meta { display: flex; gap: .4rem; flex-wrap: wrap; margin-bottom: .5rem; }
.cs-v3-assistant-answer { font-size: .88rem; color: #dbe6f3; line-height: 1.6; margin: 0 0 .5rem; }
.cs-v3-assistant-steps, .cs-v3-assistant-sources { margin: .2rem 0 .6rem 1.1rem; padding: 0; }
.cs-v3-assistant-steps li, .cs-v3-assistant-sources li { font-size: .8rem; color: #c2cfdd; line-height: 1.5; margin-bottom: .3rem; }
.cs-v3-injection { border: 1px dashed rgba(245, 158, 11, .5); border-radius: 10px; padding: .5rem .7rem; font-size: .76rem; color: #fde7c7; margin: .5rem 0; }

.cs-v3-lesson { border: 1px solid var(--cs-border); border-radius: 18px; padding: 1.1rem 1.2rem; background: linear-gradient(160deg, rgba(15, 28, 45, .95), rgba(8, 21, 37, .92)); margin: .4rem 0 .8rem; }
.cs-v3-lesson-top { display: flex; gap: .4rem; flex-wrap: wrap; margin-bottom: .4rem; }
.cs-v3-lesson h3 { margin: .2rem 0 .35rem; }
.cs-v3-lesson-summary { font-size: .85rem; color: var(--cs-muted); line-height: 1.55; }
.cs-v3-lesson-section { border-top: 1px dashed rgba(35, 52, 73, .8); padding-top: .55rem; margin-top: .55rem; }
.cs-v3-lesson-section h4 { margin: 0 0 .2rem; font-size: .88rem; color: #a7e8f4; }
.cs-v3-lesson-section p { margin: 0; font-size: .82rem; color: #c2cfdd; line-height: 1.55; }

.cs-v3-quiz-result, .cs-v3-exercise { border: 1px solid var(--cs-border); border-radius: 14px; padding: .85rem 1rem; margin: .5rem 0 .9rem; }
.cs-v3-quiz-result.cs-v3-good, .cs-v3-exercise.cs-v3-good { border-color: rgba(34, 197, 94, .4); background: rgba(34, 197, 94, .05); }
.cs-v3-quiz-result.cs-v3-warn { border-color: rgba(245, 158, 11, .4); background: rgba(245, 158, 11, .05); }
.cs-v3-exercise.cs-v3-danger { border-color: rgba(239, 68, 68, .4); background: rgba(239, 68, 68, .05); }
.cs-v3-exercise p { font-size: .82rem; color: #c2cfdd; line-height: 1.5; margin: .45rem 0; }
.cs-v3-quiz-score { font-size: 1.4rem; font-weight: 800; color: var(--cs-text); }
.cs-v3-quiz-review { margin: .5rem 0; padding-left: 1.1rem; }
.cs-v3-quiz-review li { font-size: .79rem; color: #c2cfdd; line-height: 1.5; margin-bottom: .4rem; }
.cs-v3-quiz-review li.cs-v3-good b { color: #86efac; }
.cs-v3-quiz-review li.cs-v3-danger b { color: #fca5a5; }
.cs-v3-quiz-review p { margin: .2rem 0 0; color: var(--cs-muted); }

.cs-v3-progress { border: 1px solid var(--cs-border); border-radius: 14px; padding: .85rem 1rem; background: rgba(8, 21, 37, .72); margin: .3rem 0 .8rem; }
.cs-v3-progress-head { display: flex; justify-content: space-between; gap: .7rem; flex-wrap: wrap; font-size: .78rem; color: var(--cs-muted); }
.cs-v3-progress-head b { color: var(--cs-text); }
.cs-v3-progress-track { height: 9px; border-radius: 999px; background: rgba(35, 52, 73, .6); overflow: hidden; margin: .55rem 0; }
.cs-v3-progress-track div { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #22D3EE, #3B82F6); }
.cs-v3-progress-chips { display: flex; gap: .35rem; flex-wrap: wrap; margin: .4rem 0; }
.cs-v3-progress-chips span { font-size: .68rem; color: #a7e8f4; border: 1px solid rgba(34, 211, 238, .28); background: rgba(34, 211, 238, .07); border-radius: 999px; padding: .15rem .5rem; }

.cs-v3-incident { border: 1px solid var(--cs-border); border-radius: 18px; padding: 1.1rem 1.2rem; background: rgba(8, 21, 37, .8); margin: .4rem 0 1rem; }
.cs-v3-incident.cs-v3-danger { border-color: rgba(239, 68, 68, .4); }
.cs-v3-incident.cs-v3-warn { border-color: rgba(245, 158, 11, .38); }
.cs-v3-incident h3 { margin: .5rem 0 .6rem; }
.cs-v3-incident-steps { margin: .2rem 0 .8rem 1.15rem; padding: 0; }
.cs-v3-incident-steps li { font-size: .83rem; color: #c2cfdd; line-height: 1.55; margin-bottom: .4rem; }
.cs-v3-incident-resources { margin: .2rem 0 .8rem 1.05rem; padding: 0; }
.cs-v3-incident-resources li { font-size: .8rem; color: #c2cfdd; line-height: 1.5; margin-bottom: .45rem; }
.cs-v3-incident-resources span { color: var(--cs-muted); font-size: .74rem; }
.cs-v3-checklist { border-top: 1px dashed var(--cs-border); margin-top: .7rem; padding-top: .5rem; }
.cs-v3-checklist summary { cursor: pointer; font-size: .8rem; color: var(--cs-accent); }
.cs-v3-checklist pre { white-space: pre-wrap; font-size: .74rem; color: #c2cfdd; background: rgba(5, 11, 20, .7); border: 1px solid var(--cs-border); border-radius: 10px; padding: .7rem; max-height: 320px; overflow: auto; }
.cs-v3-scenario { border-left: 3px solid var(--cs-accent); border-radius: 0 12px 12px 0; background: rgba(5, 11, 20, .55); padding: .7rem .9rem; margin: .4rem 0 .7rem; }
.cs-v3-scenario p { margin: 0; font-size: .84rem; color: #c2cfdd; line-height: 1.55; }
.cs-v3-language ul { margin: .55rem 0 0 1.05rem; padding: 0; }
.cs-v3-language li { font-size: .84rem; color: #c2cfdd; line-height: 1.55; margin-bottom: .3rem; }

/* ---------- accessibility toggles ---------- */
.stApp.cs-large-type { font-size: 18px; }
.stApp.cs-large-type p, .stApp.cs-large-type li, .stApp.cs-large-type .cs-aw-sub,
.stApp.cs-large-type .cs-v3-small, .stApp.cs-large-type .cs-card-sub { font-size: 1.02rem !important; line-height: 1.65 !important; }
.stApp.cs-large-type .stButton > button, .stApp.cs-large-type .stLinkButton > a { min-height: 50px; font-size: 1rem; }
.stApp.cs-high-contrast {
  --cs-muted: #d5e3f1;
  --cs-border: #6b8aa8;
  --cs-card: #0b1a2b;
}
.stApp.cs-high-contrast [data-testid="stMarkdownContainer"] p,
.stApp.cs-high-contrast [data-testid="stMarkdownContainer"] li { color: #f4f8fc; }
.stApp.cs-high-contrast .cs-callout, .stApp.cs-high-contrast .cs-v3-indicator,
.stApp.cs-high-contrast .cs-aw-card, .stApp.cs-high-contrast .cs-stat { border-color: #6b8aa8; }

/* ---------- V3.2 CG Smart Shield ---------- */
.cs-brand-logo { width: 46px; height: 46px; border-radius: 14px; }
.cg-outcome {
  display: flex; gap: 1rem; align-items: flex-start;
  border: 1px solid var(--cs-border); border-radius: 20px;
  padding: 1.15rem 1.3rem; margin: .35rem 0 1rem;
  background: linear-gradient(135deg, rgba(15, 28, 45, .97), rgba(8, 21, 37, .94));
  box-shadow: var(--cs-shadow);
}
.cg-outcome-danger { border-color: rgba(239, 68, 68, .55); }
.cg-outcome-warn { border-color: rgba(245, 158, 11, .5); }
.cg-outcome-good { border-color: rgba(34, 197, 94, .45); }
.cg-outcome-icon {
  flex: 0 0 auto; width: 52px; height: 52px; border-radius: 15px;
  display: grid; place-items: center; color: #fde7c7;
  background: rgba(245, 158, 11, .1); border: 1px solid rgba(245, 158, 11, .35);
}
.cg-outcome-danger .cg-outcome-icon { color: #fecaca; background: rgba(239, 68, 68, .12); border-color: rgba(239, 68, 68, .4); }
.cg-outcome-good .cg-outcome-icon { color: #bbf7d0; background: rgba(34, 197, 94, .1); border-color: rgba(34, 197, 94, .38); }
.cg-outcome-main { min-width: 0; }
.cg-outcome-kicker {
  font-size: .7rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase;
  color: var(--cs-muted);
}
.cg-outcome h2 { margin: .18rem 0 .3rem; font-size: clamp(1.35rem, 3vw, 1.95rem); line-height: 1.15; }
.cg-outcome-why { margin: 0 0 .65rem; color: #dbe6f3; font-size: .95rem; line-height: 1.55; }
.cg-outcome-action {
  border-top: 1px dashed rgba(35, 52, 73, .9); padding-top: .55rem;
  font-size: .9rem; color: #d6f3e4; line-height: 1.5;
}
.cg-outcome-action span {
  display: block; font-size: .66rem; font-weight: 800; letter-spacing: .1em;
  text-transform: uppercase; color: var(--cs-success); margin-bottom: .12rem;
}
.cg-outcome-danger .cg-outcome-action span { color: #fca5a5; }
.cg-outcome-warn .cg-outcome-action span { color: #f7c66b; }

.cg-loader { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .45rem; padding: .9rem 0; }
.cg-loader-svg { display: block; }
.cg-loader-ring { transform-box: view-box; transform-origin: 40px 40px; animation: cg-spin 1.35s linear infinite; }
@keyframes cg-spin { to { transform: rotate(360deg); } }
.cg-loader-text { font-size: .8rem; color: var(--cs-muted); }

.cg-source-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: .9rem; margin: .5rem 0 1rem; }
@media (max-width: 820px) { .cg-source-grid { grid-template-columns: 1fr; } }
.cg-source {
  border: 1px solid var(--cs-border); border-radius: 16px; padding: 1rem 1.1rem;
  background: linear-gradient(160deg, rgba(15, 28, 45, .94), rgba(8, 21, 37, .9));
}
.cg-source-kind {
  display: inline-block; font-size: .62rem; font-weight: 800; letter-spacing: .08em;
  text-transform: uppercase; color: #a7e8f4; background: rgba(34, 211, 238, .08);
  border: 1px solid rgba(34, 211, 238, .28); border-radius: 999px; padding: .16rem .5rem;
}
.cg-source h3 { margin: .45rem 0 .3rem; font-size: .98rem; }
.cg-source p { margin: 0 0 .55rem; font-size: .82rem; color: #c2cfdd; line-height: 1.5; }
.cg-source a { font-size: .78rem; font-weight: 700; color: var(--cs-accent); }
.cg-scope-note {
  border-left: 3px solid var(--cs-warning); background: rgba(245, 158, 11, .06);
  border-radius: 0 12px 12px 0; padding: .65rem .85rem; margin: .6rem 0 1rem;
  font-size: .82rem; color: #fde7c7; line-height: 1.5;
}
.cg-scan-group-label {
  font-size: .72rem; letter-spacing: .12em; text-transform: uppercase;
  color: var(--cs-muted); font-weight: 700; margin: .9rem 0 .35rem;
}
.cg-why-list { margin: .2rem 0 .9rem 1.05rem; padding: 0; }
.cg-why-list li { font-size: .9rem; color: #dbe6f3; line-height: 1.55; margin-bottom: .3rem; }

/* ---------- reduced motion ---------- */
@media (prefers-reduced-motion: reduce) {
  .cs-orbit, .cs-orbit-rev, .cs-pulse, .cs-gauge-fill, .cs-stat:hover,
  .cg-loader-ring,
  [class*="st-key-feature-"]:hover, .stButton > button:hover,
  .cg-outcome { animation: none !important; transition: none !important; transform: none !important; }
  .cg-loader-ring { stroke-dasharray: 220 0; opacity: .65; }
}
</style>
"""


def inject() -> None:
    """Inject the global stylesheet once per script run."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def inject_accessibility(large_type: bool = False, high_contrast: bool = False) -> None:
    """Apply session-only accessibility overrides.

    They are simple CSS overrides rather than a persisted profile: nothing is
    written to disk or shared.
    """
    rules: list[str] = []
    if large_type:
        rules.append(
            """
html, body, .stApp { font-size: 18px; }
.stApp p, .stApp li, .cs-aw-sub, .cs-v3-small, .cs-card-sub, .cs-v3-advisory p,
.stApp [data-testid="stMarkdownContainer"] p, .stApp [data-testid="stMarkdownContainer"] li {
  font-size: 1.02rem !important; line-height: 1.65 !important;
}
.stApp .stButton > button, .stApp .stLinkButton > a { min-height: 50px; font-size: 1rem; }
"""
        )
    if high_contrast:
        rules.append(
            """
:root { --cs-muted: #d5e3f1; --cs-border: #6b8aa8; --cs-card: #0b1a2b; }
.stApp { --cs-muted: #d5e3f1; --cs-border: #6b8aa8; }
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li { color: #f4f8fc; }
.stApp .cs-callout, .stApp .cs-v3-indicator, .stApp .cs-aw-card,
.stApp .cs-stat, .stApp .cs-v3-overview { border-color: #6b8aa8 !important; }
"""
        )
    if rules:
        st.markdown("<style>" + "\n".join(rules) + "</style>", unsafe_allow_html=True)
