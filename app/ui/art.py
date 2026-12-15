"""Lightweight inline SVG art used by the redesign.

All graphics are hand-written SVG with no external requests. Gradients get
unique ids so multiple figures can coexist on one page.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Brand mark
# ---------------------------------------------------------------------------

def _svg(markup: str) -> str:
    """Collapse blank lines so Streamlit does not split the inline SVG block."""
    return "\n".join(line for line in markup.splitlines() if line.strip())


def monogram(size: int = 42, *, uid: str = "a") -> str:
    """Original CG monogram inside a dimensional navy/metallic-blue shield.

    The mark is drawn from primitives rather than copied from any existing
    brand. ``uid`` keeps gradient ids unique when several marks share a page.
    """
    grad = f"cgMonoGrad{uid}"
    edge = f"cgMonoEdge{uid}"
    shine = f"cgMonoShine{uid}"
    return _svg(f"""
<svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none"
     xmlns="http://www.w3.org/2000/svg" role="img" aria-label="CG Smart Shield monogram">
  <defs>
    <linearGradient id="{grad}" x1="9" y1="5" x2="55" y2="60" gradientUnits="userSpaceOnUse">
      <stop stop-color="#7DD3FC"/><stop offset="0.42" stop-color="#3B82F6"/>
      <stop offset="0.78" stop-color="#1D4ED8"/><stop offset="1" stop-color="#22D3EE"/>
    </linearGradient>
    <linearGradient id="{edge}" x1="32" y1="2" x2="32" y2="62" gradientUnits="userSpaceOnUse">
      <stop stop-color="#0B1B33"/><stop offset="1" stop-color="#030A14"/>
    </linearGradient>
    <linearGradient id="{shine}" x1="18" y1="8" x2="46" y2="34" gradientUnits="userSpaceOnUse">
      <stop stop-color="#E0F2FE" stop-opacity=".55"/><stop offset="1" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M32 3.2 58 13.6v19.9C58 49.4 47.2 61 32 64 16.8 61 6 49.4 6 33.5V13.6L32 3.2Z"
        fill="url(#{edge})" stroke="url(#{grad})" stroke-width="2.4"/>
  <path d="M32 8.4 52.8 16.6v16.6C52.8 44.8 44.6 54 32 56.8 19.4 54 11.2 44.8 11.2 33.2V16.6L32 8.4Z"
        fill="rgba(30,64,175,.16)" stroke="rgba(125,211,252,.34)" stroke-width="1"/>
  <path d="M15 15.5 32 9.2l17 6.3-5.4 2.6L32 13.6l-11.6 4.5L15 15.5Z"
        fill="url(#{shine})"/>
  <path d="M27 24a8.6 8.6 0 1 0 0 17.2" stroke="url(#{grad})" stroke-width="3.3"
        stroke-linecap="round"/>
  <path d="M48.2 24a8.6 8.6 0 1 0 0 17.2v-8.6h-7" stroke="url(#{grad})"
        stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="32" cy="32.6" r="24.5" stroke="rgba(34,211,238,.22)"
          stroke-width=".8" stroke-dasharray="1.5 5"/>
</svg>
""")


def logo(size: int = 42) -> str:
    """Backward-compatible name used by the brand bar and pages."""
    return monogram(size, uid=f"l{size}")


def loader(size: int = 64) -> str:
    """Central loading mark, used only while real analysis is running."""
    return _svg(f"""
<svg class="cg-loader-svg" width="{size}" height="{size}" viewBox="0 0 80 80"
     fill="none" xmlns="http://www.w3.org/2000/svg" role="img"
     aria-label="Analysing">
  <circle cx="40" cy="40" r="35" stroke="rgba(34,211,238,.16)" stroke-width="3"/>
  <circle class="cg-loader-ring" cx="40" cy="40" r="35" stroke="#22D3EE"
          stroke-width="3" stroke-linecap="round" stroke-dasharray="58 162"/>
  <path d="M40 18 56 24.4v12.2C56 46.3 49.3 54 40 56 30.7 54 24 46.3 24 36.6V24.4L40 18Z"
        fill="rgba(15,28,45,.9)" stroke="#38BDF8" stroke-width="1.6"/>
  <path d="M35.6 30.4a4.6 4.6 0 1 0 0 9.2" stroke="#7DD3FC" stroke-width="2.1"
        stroke-linecap="round"/>
  <path d="M47 30.4a4.6 4.6 0 1 0 0 9.2v-4.6h-3.8" stroke="#7DD3FC"
        stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
""")


# ---------------------------------------------------------------------------
# Hero graphic
# ---------------------------------------------------------------------------

def hero_art() -> str:
    return _svg("""
<svg viewBox="0 0 440 400" fill="none" xmlns="http://www.w3.org/2000/svg"
     role="img" aria-label="Shield with a scanning lens and orbiting network nodes">
  <defs>
    <radialGradient id="csHeroGlow" cx="0.5" cy="0.5" r="0.5">
      <stop stop-color="#22D3EE" stop-opacity="0.30"/>
      <stop offset="1" stop-color="#22D3EE" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="csHeroShield" x1="120" y1="70" x2="300" y2="310" gradientUnits="userSpaceOnUse">
      <stop stop-color="#22D3EE"/><stop offset="0.55" stop-color="#3B82F6"/><stop offset="1" stop-color="#7c3aed"/>
    </linearGradient>
    <linearGradient id="csHeroLens" x1="180" y1="150" x2="260" y2="230" gradientUnits="userSpaceOnUse">
      <stop stop-color="#F1F5F9"/><stop offset="1" stop-color="#93c5fd"/>
    </linearGradient>
  </defs>

  <circle cx="220" cy="200" r="168" fill="url(#csHeroGlow)"/>

  <g class="cs-orbit" opacity="0.9">
    <circle cx="220" cy="200" r="152" stroke="rgba(34,211,238,0.35)"
            stroke-width="1.2" stroke-dasharray="3 9"/>
    <circle cx="220" cy="48" r="5" fill="#22D3EE"/>
    <circle cx="372" cy="200" r="4" fill="#3B82F6"/>
  </g>
  <g class="cs-orbit-rev" opacity="0.8">
    <circle cx="220" cy="200" r="120" stroke="rgba(59,130,246,0.30)"
            stroke-width="1" stroke-dasharray="2 7"/>
    <circle cx="100" cy="200" r="3.5" fill="#a78bfa"/>
    <circle cx="220" cy="320" r="3.5" fill="#22D3EE"/>
  </g>

  <!-- connectors -->
  <g stroke="rgba(59,130,246,0.35)" stroke-width="1.2">
    <path d="M220 48 220 96M372 200 302 200M100 200 138 200M220 320 220 300"/>
  </g>

  <!-- shield -->
  <path d="M220 74 306 108v78c0 58-38 96-86 116-48-20-86-58-86-116v-78L220 74Z"
        fill="rgba(15,28,45,0.72)" stroke="url(#csHeroShield)" stroke-width="3"/>
  <path d="M220 92 290 120v64c0 47-30 78-70 96-40-18-70-49-70-96v-64L220 92Z"
        fill="rgba(34,211,238,0.05)" stroke="rgba(34,211,238,0.25)" stroke-width="1"/>

  <!-- lens -->
  <circle cx="205" cy="185" r="40" stroke="url(#csHeroLens)" stroke-width="4"/>
  <circle cx="205" cy="185" r="28" stroke="rgba(34,211,238,0.5)" stroke-width="1.2" stroke-dasharray="3 5"/>
  <path d="m235 215 30 30" stroke="url(#csHeroLens)" stroke-width="7" stroke-linecap="round"/>
  <path d="m190 186 11 11 21-24" stroke="#22C55E" stroke-width="4.2"
        stroke-linecap="round" stroke-linejoin="round"/>

  <!-- floating nodes -->
  <g fill="#0F1C2D" stroke="rgba(34,211,238,0.5)" stroke-width="1.2">
    <rect x="56" y="88" width="30" height="30" rx="8"/>
    <rect x="350" y="120" width="30" height="30" rx="8"/>
    <rect x="316" y="286" width="30" height="30" rx="8"/>
  </g>
  <g stroke="#22D3EE" stroke-width="1.6" stroke-linecap="round">
    <path d="M66 103h10M66 108h7"/>
    <path d="M360 135h10M360 140h7"/>
    <path d="M326 301h10M326 306h7"/>
  </g>
</svg>
""")


# ---------------------------------------------------------------------------
# Icon set
# ---------------------------------------------------------------------------

_PATHS = {
    "shield": '<path d="M12 3 20 6v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "cpu": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z"/><path d="M4 19a2 2 0 0 1 2-2h13"/>',
    "phone": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "upi": '<path d="M4 8h13l-3-3M20 16H7l3 3"/>',
    "key": '<circle cx="8" cy="8" r="4"/><path d="m11 11 9 9M17 17l2-2M14 14l2-2"/>',
    "hook": '<path d="M12 4v9a4 4 0 0 0 8 0v-1"/><path d="M12 4 9 7M12 4l3 3"/><circle cx="20" cy="12" r="1"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18"/>',
    "ticket": '<path d="M3 8a2 2 0 0 0 0 4v4h18v-4a2 2 0 0 1 0-4V4H3v4Z"/><path d="M12 6v2M12 11v2M12 16v2"/>',
    "trend": '<path d="M3 17 9 11l4 4 8-8"/><path d="M15 7h6v6"/>',
    "bank": '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9 10v8M15 10v8M19 10v8M3 21h18"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7 0l2-2a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-2 2a5 5 0 0 0 7 7l1-1"/>',
    "alert": '<path d="M12 3 2 21h20L12 3Z"/><path d="M12 9v5M12 17h.01"/>',
    "check": '<path d="m4 12 5 5L20 6"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18a15 15 0 0 1 0-18Z"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5M3 17l9 5 9-5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "download": '<path d="M12 3v12M7 10l5 5 5-5M4 21h16"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13 5l-2 14"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
}

_FILLED = {
    "github": (
        '<path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6'
        '-3.37-1.34-3.37-1.34-.45-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 '
        '1 .07 1.53 1.03 1.53 1.03.89 1.53 2.34 1.09 2.91.83.09-.65.35-1.09.63-1.34'
        '-2.22-.25-4.55-1.11-4.55-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1'
        '-2.65 0 0 .84-.27 2.75 1.02a9.56 9.56 0 0 1 5 0c1.91-1.29 2.75-1.02 '
        '2.75-1.02.55 1.38.2 2.4.1 2.65.64.7 1.03 1.59 1.03 2.68 0 3.84-2.34 '
        '4.69-4.57 4.94.36.31.68.92.68 1.85v2.74c0 .27.18.58.69.48A10 10 0 0 0 12 2Z"/>'
    ),
}


def icon(name: str, size: int = 22) -> str:
    """Return an inline line icon. Unknown names fall back to a shield."""
    if name in _FILLED:
        inner = _FILLED[name]
        fill, stroke = "currentColor", "none"
    else:
        inner = _PATHS.get(name, _PATHS["shield"])
        fill, stroke = "none", "currentColor"
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
    )


CATEGORY_ICONS = {
    "upi": "upi",
    "otp": "key",
    "phishing": "hook",
    "fake_jobs": "briefcase",
    "lottery": "ticket",
    "investment": "trend",
    "banking": "bank",
}

FEATURE_ICONS = {
    "detection": "search",
    "awareness": "book",
    "mobile": "phone",
    "performance": "chart",
}


# ---------------------------------------------------------------------------
# Phone illustration (clearly an illustration)
# ---------------------------------------------------------------------------

def phone_illustration() -> str:
    # Blank lines would make Streamlit's markdown renderer split the drawing.
    return _svg("""
<svg viewBox="0 0 300 600" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Illustration of the Android app showing a flagged message">
  <defs>
    <linearGradient id="csPhoneBody" x1="20" y1="10" x2="280" y2="590" gradientUnits="userSpaceOnUse">
      <stop stop-color="#10243a"/><stop offset="1" stop-color="#081525"/>
    </linearGradient>
    <linearGradient id="csPhoneFill" x1="48" y1="0" x2="250" y2="0" gradientUnits="userSpaceOnUse">
      <stop stop-color="#22C55E"/><stop offset="0.55" stop-color="#F59E0B"/><stop offset="1" stop-color="#EF4444"/>
    </linearGradient>
  </defs>
  <rect x="20" y="10" width="260" height="580" rx="38" fill="url(#csPhoneBody)" stroke="#233449" stroke-width="2"/>
  <rect x="32" y="22" width="236" height="556" rx="30" fill="#050B14"/>
  <rect x="118" y="30" width="64" height="8" rx="4" fill="#233449"/>
  <text x="56" y="74" fill="#F1F5F9" font-size="14" font-weight="700" font-family="Segoe UI, Arial, sans-serif">Cyber Scam Detection</text>
  <text x="56" y="92" fill="#94A3B8" font-size="9" font-family="Segoe UI, Arial, sans-serif">Share &amp; Analyze</text>
  <rect x="48" y="108" width="204" height="92" rx="14" fill="#0F1C2D" stroke="#EF4444" stroke-width="1.4"/>
  <text x="64" y="136" fill="#fca5a5" font-size="9" font-weight="700" letter-spacing="1" font-family="Segoe UI, Arial, sans-serif">MODEL PREDICTION</text>
  <text x="64" y="160" fill="#F1F5F9" font-size="19" font-weight="800" font-family="Segoe UI, Arial, sans-serif">Likely spam</text>
  <rect x="64" y="172" width="86" height="18" rx="9" fill="rgba(239,68,68,0.15)" stroke="rgba(239,68,68,0.55)"/>
  <text x="74" y="185" fill="#ffd7d7" font-size="8.5" font-weight="700" font-family="Segoe UI, Arial, sans-serif">MODEL FLAGGED</text>
  <text x="48" y="228" fill="#7fd4ea" font-size="9" font-weight="700" letter-spacing="1" font-family="Segoe UI, Arial, sans-serif">MODEL SPAM SIGNAL</text>
  <text x="48" y="256" fill="#F1F5F9" font-size="26" font-weight="800" font-family="Segoe UI, Arial, sans-serif">9.3<tspan fill="#94A3B8" font-size="12" font-weight="500">/10</tspan></text>
  <rect x="48" y="270" width="204" height="10" rx="5" fill="#123049" stroke="#233449"/>
  <rect x="48" y="270" width="190" height="10" rx="5" fill="url(#csPhoneFill)"/>
  <rect x="103" y="266" width="2" height="18" fill="#F1F5F9"/>
  <text x="48" y="298" fill="#94A3B8" font-size="8" font-family="Segoe UI, Arial, sans-serif">threshold 2.7</text>
  <text x="214" y="298" fill="#94A3B8" font-size="8" text-anchor="end" font-family="Segoe UI, Arial, sans-serif">raw output</text>
  <text x="48" y="330" fill="#94A3B8" font-size="9" font-weight="700" letter-spacing="1" font-family="Segoe UI, Arial, sans-serif">RULE-BASED INDICATORS</text>
  <rect x="48" y="340" width="204" height="34" rx="9" fill="rgba(245,158,11,0.08)" stroke="rgba(245,158,11,0.35)"/>
  <text x="60" y="361" fill="#fde7c7" font-size="9" font-family="Segoe UI, Arial, sans-serif">Prize or lottery claim detected</text>
  <rect x="48" y="380" width="204" height="34" rx="9" fill="rgba(245,158,11,0.08)" stroke="rgba(245,158,11,0.35)"/>
  <text x="60" y="401" fill="#fde7c7" font-size="9" font-family="Segoe UI, Arial, sans-serif">Asks you to share an OTP</text>
  <text x="48" y="440" fill="#94A3B8" font-size="9" font-weight="700" letter-spacing="1" font-family="Segoe UI, Arial, sans-serif">SAFETY RECOMMENDATIONS</text>
  <circle cx="55" cy="458" r="3" fill="#22C55E"/>
  <text x="64" y="461" fill="#c2cfdd" font-size="8.5" font-family="Segoe UI, Arial, sans-serif">Never share an OTP, PIN or CVV</text>
  <circle cx="55" cy="476" r="3" fill="#22C55E"/>
  <text x="64" y="479" fill="#c2cfdd" font-size="8.5" font-family="Segoe UI, Arial, sans-serif">Verify the sender independently</text>
  <circle cx="55" y="494" r="3" fill="#22C55E"/>
  <text x="64" y="497" fill="#c2cfdd" font-size="8.5" font-family="Segoe UI, Arial, sans-serif">Report at cybercrime.gov.in or 1930</text>
  <rect x="48" y="516" width="204" height="38" rx="11" fill="rgba(34,211,238,0.12)" stroke="#22D3EE"/>
  <text x="150" y="540" fill="#22D3EE" font-size="11" font-weight="700" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif">Analyze another message</text>
</svg>
""")


# ---------------------------------------------------------------------------
# Architecture diagram
# ---------------------------------------------------------------------------

def architecture_diagram() -> str:
    box = "fill='rgba(15,28,45,0.92)' stroke='#233449' stroke-width='1.2'"
    label = "fill='#F1F5F9' font-family='Segoe UI, Arial, sans-serif' font-weight='700'"
    small = "fill='#94A3B8' font-family='Segoe UI, Arial, sans-serif' font-size='11'"
    return _svg(f"""
<svg viewBox="0 0 900 340" fill="none" xmlns="http://www.w3.org/2000/svg"
     role="img" aria-label="Architecture diagram: Streamlit, FastAPI and Android call one shared analysis service, which uses the verified model artifact">
  <defs>
    <marker id="csArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 10 5 0 10Z" fill="#22D3EE"/>
    </marker>
  </defs>

  <!-- top interfaces -->
  <rect x="24" y="20" width="250" height="76" rx="14" {box}/>
  <text x="44" y="50" {label} font-size="15">Streamlit website</text>
  <text x="44" y="72" {small}>Eight sections · session state</text>

  <rect x="324" y="20" width="250" height="76" rx="14" {box}/>
  <text x="344" y="50" {label} font-size="15">FastAPI backend</text>
  <text x="344" y="72" {small}>/health · /ready · /v1/analyze</text>

  <rect x="624" y="20" width="250" height="76" rx="14" {box}/>
  <text x="644" y="50" {label} font-size="15">Android app</text>
  <text x="644" y="72" {small}>Share &amp; Analyze · HTTPS</text>

  <!-- connectors -->
  <path d="M149 96v44" stroke="#22D3EE" stroke-width="1.4" marker-end="url(#csArrow)"/>
  <path d="M449 96v44" stroke="#22D3EE" stroke-width="1.4" marker-end="url(#csArrow)"/>
  <path d="M749 96v44" stroke="#22D3EE" stroke-width="1.4" marker-end="url(#csArrow)"/>

  <!-- shared service -->
  <rect x="24" y="142" width="850" height="70" rx="14"
        fill="rgba(34,211,238,0.06)" stroke="#22D3EE" stroke-width="1.5"/>
  <text x="44" y="172" {label} font-size="15">Shared analysis service · scamdetector.service.analyze_message</text>
  <text x="44" y="194" {small}>validate → route by script → predict → explain → curated guidance</text>

  <!-- connectors down -->
  <path d="M449 212v40" stroke="#22D3EE" stroke-width="1.4" marker-end="url(#csArrow)"/>

  <!-- classifier -->
  <rect x="150" y="258" width="280" height="64" rx="14" {box}/>
  <text x="170" y="286" {label} font-size="13">TF-IDF + Logistic Regression</text>
  <text x="170" y="306" {small}>threshold 0.27 · English SMS</text>

  <rect x="470" y="258" width="280" height="64" rx="14" {box}/>
  <text x="490" y="286" {label} font-size="13">Checksummed artifact</text>
  <text x="490" y="306" {small}>models/scam_clf.joblib</text>

  <path d="M430 290h40" stroke="#22D3EE" stroke-width="1.4" marker-end="url(#csArrow)"/>
</svg>
""")
