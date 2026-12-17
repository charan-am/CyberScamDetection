"""Reusable HTML builders for the redesigned interface.

Only presentation lives here. Every dynamic string is HTML-escaped, and the raw
message text is never placed in markup: it stays inside the Streamlit text area.
"""

from __future__ import annotations

import html
from typing import Iterable, Sequence

from scamdetector.explain import Contribution, Signal
from scamdetector.awareness import Category

from . import art


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def pct(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{float(value) * 100:.2f}%"


# ---------------------------------------------------------------------------
# Structure
# ---------------------------------------------------------------------------

def brandbar(version: str) -> str:
    return f"""
<div class="cs-brandbar">
  <div class="cs-brand-left">
    <div class="cs-brand-logo">{art.logo(30)}</div>
    <div>
      <div class="cs-brand-name">CG <span>Smart Shield</span></div>
      <div class="cs-brand-tag">CyberScamDetection · v{esc(version)}</div>
    </div>
  </div>
  <div class="cs-brand-status">
    <span class="cs-pulse" aria-hidden="true"></span>
    Local-first · educational
  </div>
</div>
"""


def section_header(eyebrow: str, title: str, subtitle: str = "") -> str:
    sub = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    return f"""
<div class="cs-section">
  <div class="cs-eyebrow">{esc(eyebrow)}</div>
  <h2>{esc(title)}</h2>
  {sub}
</div>
"""


def page_intro(eyebrow: str, title: str, lead: str) -> str:
    return f"""
<div class="cs-section" style="margin-top:.2rem">
  <div class="cs-eyebrow">{esc(eyebrow)}</div>
  <h2 style="font-size:clamp(1.7rem,3.2vw,2.5rem)">{esc(title)}</h2>
  <p>{esc(lead)}</p>
</div>
"""


def layer_header(number: int, title: str, subtitle: str) -> str:
    tone = {1: "1", 2: "2", 3: "3"}.get(number, "1")
    return f"""
<div class="cs-layer cs-layer-{tone}">
  <div class="cs-layer-num">{number}</div>
  <div><h3>{esc(title)}</h3><p>{esc(subtitle)}</p></div>
</div>
"""


def callout(title: str, body: str, tone: str = "") -> str:
    cls = f"cs-callout cs-{tone}" if tone else "cs-callout"
    return f"""
<div class="{cls}">
  <h4>{esc(title)}</h4>
  <p>{esc(body)}</p>
</div>
"""


def outcome_card(
    headline: str,
    why: str,
    action: str,
    tone: str = "warn",
    *,
    kicker: str = "What this looks like",
) -> str:
    """Plain-language outcome first, then why, then the next action.

    The wording never asserts that an input is safe. ``tone`` only changes the
    accent colour; the meaning is always carried by the text and an icon.
    """
    icon_name = {"danger": "alert", "warn": "alert", "good": "check"}.get(tone, "shield")
    return f"""
<section class="cg-outcome cg-outcome-{esc(tone)}" role="status" aria-live="polite">
  <div class="cg-outcome-icon">{art.icon(icon_name, 26)}</div>
  <div class="cg-outcome-main">
    <div class="cg-outcome-kicker">{esc(kicker)}</div>
    <h2>{esc(headline)}</h2>
    <p class="cg-outcome-why">{esc(why)}</p>
    <div class="cg-outcome-action"><span>Do this next</span>{esc(action)}</div>
  </div>
</section>
"""


def research_cards(items: Sequence[tuple[str, str, str, str, str]]) -> str:
    """Cards for verified external sources: (kind, title, detail, url, label)."""
    cards = "".join(
        f"""
  <article class="cg-source">
    <div class="cg-source-kind">{esc(kind)}</div>
    <h3>{esc(title)}</h3>
    <p>{esc(detail)}</p>
    <a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>
  </article>"""
        for kind, title, detail, url, label in items
    )
    return f'<div class="cg-source-grid">{cards}</div>'


# ---------------------------------------------------------------------------
# Cards
# ---------------------------------------------------------------------------

def stat_cards(items: Sequence[tuple[str, str, str]]) -> str:
    cards = "".join(
        f"""
  <div class="cs-stat">
    <div class="cs-value">{esc(value)}</div>
    <div class="cs-label">{esc(label)}</div>
    <div class="cs-note">{esc(note)}</div>
  </div>"""
        for value, label, note in items
    )
    return f'<div class="cs-stat-grid">{cards}</div>'


def feature_head(icon_name: str, title: str, body: str) -> str:
    return f"""
<div class="cs-feature">
  <div class="cs-feature-icon">{art.icon(icon_name, 22)}</div>
  <h3>{esc(title)}</h3>
  <p>{esc(body)}</p>
</div>
"""


def metric_cards(items: Sequence[tuple[str, str, str]]) -> str:
    cards = "".join(
        f"""
  <div class="cs-metric">
    <div class="cs-m-label">{esc(label)}</div>
    <div class="cs-m-value">{esc(value)}</div>
    <div class="cs-m-note">{esc(note)}</div>
  </div>"""
        for label, value, note in items
    )
    return f'<div class="cs-metric-grid">{cards}</div>'


def defs(rows: Sequence[tuple[str, str]]) -> str:
    body = "".join(
        f'<div class="cs-def"><span>{esc(key)}</span><b>{esc(value)}</b></div>'
        for key, value in rows
    )
    return f'<div class="cs-defs">{body}</div>'


def pipeline(steps: Sequence[tuple[str, str]]) -> str:
    body = "".join(
        f"""
  <div class="cs-step">
    <div class="cs-step-num">STEP {index:02d}</div>
    <div class="cs-step-title">{esc(title)}</div>
    <div class="cs-step-note">{esc(note)}</div>
  </div>"""
        for index, (title, note) in enumerate(steps, start=1)
    )
    return f'<div class="cs-pipeline">{body}</div>'


# ---------------------------------------------------------------------------
# Result rendering
# ---------------------------------------------------------------------------

def result_banner(label: str, flagged: bool, caveat: str) -> str:
    cls = "cs-spam" if flagged else "cs-ham"
    badge = "Model flagged" if flagged else "Model not flagged"
    return f"""
<div class="cs-result-banner {cls}" role="status">
  <div class="cs-result-kicker">Layer 1 · Machine learning prediction</div>
  <div class="cs-result-head">
    <h2>{esc(label)}</h2>
    <span class="cs-result-badge {cls}">{esc(badge)}</span>
  </div>
  <p class="cs-result-caveat">{esc(caveat)}</p>
</div>
"""


def gauge(score: float, threshold: float, heading: str, ends: tuple[str, str], caption: str) -> str:
    fill = min(max(score * 10.0, 0.0), 100.0)
    marker = min(max(threshold * 10.0, 0.0), 100.0)
    low, high = ends
    return f"""
<div class="cs-gauge">
  <div class="cs-gauge-head">
    <div>
      <div class="cs-gauge-kicker">{esc(heading)}</div>
      <div class="cs-gauge-value">{score:.1f}<span>/10</span></div>
    </div>
    <div class="cs-gauge-chip">Threshold {threshold:.1f}</div>
  </div>
  <div class="cs-gauge-track" role="img"
       aria-label="Model spam signal {score:.1f} out of 10. Decision threshold {threshold:.1f} out of 10.">
    <div class="cs-gauge-fill" style="--fill:{fill:.1f}%"></div>
    <div class="cs-gauge-marker" style="left:{marker:.1f}%"><span>threshold {threshold:.1f}</span></div>
  </div>
  <div class="cs-gauge-scale"><span>{esc(low)}</span><span>{esc(high)}</span></div>
</div>
<p class="cs-gauge-caption">{esc(caption)}</p>
"""


def contribution_bars(title: str, items: Iterable[Contribution], kind: str) -> str:
    rows = list(items)
    if not rows:
        return f'<div class="cs-bars-empty">No strong {esc("spam" if kind == "pos" else "ham")}-like words were found for this message.</div>'
    peak = max((abs(float(item.weight)) for item in rows), default=1.0) or 1.0
    body = "".join(
        f"""
  <div class="cs-bar-row">
    <div class="cs-bar-term" title="{esc(item.term)}">{esc(item.term)}</div>
    <div class="cs-bar-track"><div class="cs-bar-fill cs-{kind}" style="width:{max(abs(float(item.weight)) / peak * 100.0, 3.0):.1f}%"></div></div>
    <div class="cs-bar-val">{float(item.weight):+.3f}</div>
  </div>"""
        for item in rows
    )
    return f'<div class="cs-subhead">{esc(title)}</div><div class="cs-bars">{body}</div>'


def signal_cards(signals: Sequence[Signal]) -> str:
    if not signals:
        return callout(
            "No common scam pattern found",
            "Fixed rules did not detect a link, an OTP request, a prize claim, "
            "urgency wording or a payment request. This is not proof that the "
            "message is safe.",
            "good",
        )
    cards = "".join(
        f"""
  <div class="cs-signal">
    <div class="cs-signal-top">
      <span class="cs-signal-title">{esc(signal.label)}</span>
      <span class="cs-rule-badge">Rule</span>
    </div>
    <p>{esc(signal.detail)}</p>
  </div>"""
        for signal in signals
    )
    return f'<div class="cs-signal-grid">{cards}</div>'


def awareness_card(category: Category, open_card: bool = False) -> str:
    icon_name = art.CATEGORY_ICONS.get(category.id, "shield")
    warnings = "".join(f"<li>{esc(item)}</li>" for item in category.warning_signs)
    prevention = "".join(f"<li>{esc(item)}</li>" for item in category.prevention)
    checklist = "".join(f"<li>{esc(item)}</li>" for item in category.checklist)
    opened = " open" if open_card else ""
    return f"""
<details class="cs-aw-card cs-aw-category" id="cat-{esc(category.id)}"{opened}>
  <summary>
    <span class="cs-aw-icon">{art.icon(icon_name, 21)}</span>
    <span>
      <span class="cs-aw-title">{esc(category.title)}</span>
      <span class="cs-aw-sub">{esc(category.summary)}</span>
    </span>
    <span class="cs-aw-chev">{art.icon("arrow", 18)}</span>
  </summary>
  <div class="cs-aw-body">
    <div class="cs-aw-example"><strong>Example</strong><br>{esc(category.example)}</div>
    <div class="cs-aw-cols">
      <div>
        <div class="cs-aw-h cs-warn">Warning signs</div>
        <ul class="cs-aw-list">{warnings}</ul>
      </div>
      <div>
        <div class="cs-aw-h cs-do">How to protect yourself</div>
        <ul class="cs-aw-list">{prevention}</ul>
      </div>
    </div>
    <div class="cs-aw-h cs-do" style="margin-top:.8rem">If it already happened</div>
    <ul class="cs-aw-list">{checklist}</ul>
  </div>
</details>
"""


def awareness_emergency_card() -> str:
    return f"""
<article class="cs-aw-card cs-aw-emergency">
  <div class="cs-aw-body cs-aw-emergency-body">
    <span class="cs-aw-icon">{art.icon("alert", 21)}</span>
    <div>
      <div class="cs-aw-title">If you already lost money</div>
      <p>Call <a href="tel:1930">1930</a> now, report the transaction to your bank
      and file a complaint. Keep screenshots and transaction references.</p>
      <div class="cs-aw-actions">
        <a class="cs-report-link" href="https://cybercrime.gov.in" target="_blank"
           rel="noopener noreferrer">Cyber Crime Portal</a>
        <a class="cs-report-link" href="https://sachet.rbi.org.in" target="_blank"
           rel="noopener noreferrer">RBI Sachet</a>
      </div>
    </div>
  </div>
</article>
"""


def awareness_grid(
    categories: Sequence[Category],
    open_first: bool = False,
    emergency: bool = False,
    open_all: bool = False,
) -> str:
    cards = "".join(
        awareness_card(
            category, open_card=(open_all or (open_first and index == 0))
        )
        for index, category in enumerate(categories)
    )
    if emergency:
        cards += awareness_emergency_card()
    return f'<div class="cs-aw-grid">{cards}</div>'


# ---------------------------------------------------------------------------
# Performance
# ---------------------------------------------------------------------------

def confusion_matrix(matrix: dict, support: dict | None = None) -> str:
    tn, fp = int(matrix["tn"]), int(matrix["fp"])
    fn, tp = int(matrix["fn"]), int(matrix["tp"])
    peak = max(tn, fp, fn, tp, 1)

    def cell(count: int, name: str, good: bool) -> str:
        ratio = count / peak
        if good:
            bg = f"rgba(34,197,94,{0.05 + 0.20 * ratio:.3f})"
            cls = "cs-good"
        else:
            bg = f"rgba(239,68,68,{0.05 + 0.22 * ratio:.3f})"
            cls = "cs-bad"
        return (
            f'<div class="cs-cm-cell {cls}" style="background:{bg}">'
            f'<span class="cs-cm-count">{count}</span>'
            f'<span class="cs-cm-name">{esc(name)}</span></div>'
        )

    support_line = ""
    if support:
        support_line = (
            f'<div class="cs-small" style="margin-top:.4rem">Support: '
            f'{int(support["ham"])} ham and {int(support["spam"])} spam messages.</div>'
        )
    return f"""
<div class="cs-cm" role="table" aria-label="Confusion matrix on the held-out test split">
  <div></div>
  <div class="cs-cm-head">Predicted ham</div>
  <div class="cs-cm-head">Predicted spam</div>
  <div class="cs-cm-row">Actual ham</div>
  {cell(tn, "True negative", True)}
  {cell(fp, "False positive", False)}
  <div class="cs-cm-row">Actual spam</div>
  {cell(fn, "False negative", False)}
  {cell(tp, "True positive", True)}
</div>
{support_line}
"""


def split_bar(splits: dict) -> str:
    total = sum(int(part["rows"]) for part in splits.values()) or 1
    classes = {"train": "cs-split-train", "val": "cs-split-val", "test": "cs-split-test"}
    segments = "".join(
        f'<div class="cs-split-seg {classes.get(name, "")}" style="width:{int(part["rows"]) / total * 100:.2f}%">'
        f'{int(part["rows"]) / total * 100:.0f}%</div>'
        for name, part in splits.items()
    )
    legend = "".join(
        f'<span><i class="{classes.get(name, "")}" style="background:'
        f'{"#22D3EE" if name == "train" else "#a78bfa" if name == "val" else "#F59E0B"}"></i>'
        f'{esc(name.capitalize())} · {int(part["rows"])} messages</span>'
        for name, part in splits.items()
    )
    return f'<div class="cs-split"><div class="cs-split-bar">{segments}</div><div class="cs-legend">{legend}</div></div>'


def baseline_chart(model: dict, baselines: dict) -> str:
    labels = {
        "majority_class": "Majority class (always ham)",
        "keyword_rule": "Single-keyword rule",
    }
    entries = [("TF-IDF + Logistic Regression", model)]
    entries += [(labels.get(key, key), row) for key, row in baselines.items()]
    metric_names = [("accuracy", "Accuracy", "cs-p"), ("precision", "Precision", ""), ("recall", "Recall", "cs-r"), ("f1", "F1", "cs-p")]
    blocks = []
    for name, row in entries:
        lines = "".join(
            f"""
      <div class="cs-baseline-line">
        <span>{esc(label)}</span>
        <div class="cs-baseline-track"><div class="cs-baseline-fill {cls}" style="width:{max(float(row.get(key, 0.0)) * 100, 0):.2f}%"></div></div>
        <span class="cs-baseline-val">{pct(row.get(key))}</span>
      </div>"""
            for key, label, cls in metric_names
        )
        blocks.append(f'<div class="cs-baseline-row"><div class="cs-baseline-name">{esc(name)}</div>{lines}</div>')
    return f'<div class="cs-baseline">{"".join(blocks)}</div>'


# ---------------------------------------------------------------------------
# Figures and footer
# ---------------------------------------------------------------------------

def phone_figure(caption: str, badge: str = "Illustration", badge_kind: str = "illus") -> str:
    cls = "cs-real-badge" if badge_kind == "real" else "cs-illus-badge"
    return f"""
<div class="cs-phone-wrap">
  {art.phone_illustration()}
  <span class="{cls}">{esc(badge)}</span>
  <div class="cs-figure-note">{esc(caption)}</div>
</div>
"""


def footer(version: str) -> str:
    links = [
        ("Scan", "?page=scan"),
        ("Protection", "?page=protection"),
        ("Resources", "?page=resources"),
    ]
    link_html = "".join(
        f'<a href="{esc(href)}" target="_self">{esc(label)}</a>' for label, href in links
    )
    return f"""
<div class="cs-emergency">
  <div>
    <strong>Money already transferred?</strong>
    Call <a href="tel:1930">1930</a> immediately and file a complaint at
    <a href="https://cybercrime.gov.in" target="_blank" rel="noopener noreferrer">cybercrime.gov.in</a>.
  </div>
</div>
<div class="cs-footer">
  <div>
    <div class="cs-f-brand">CG <span>Smart Shield</span></div>
    <div class="cs-f-note">CyberScamDetection v{esc(version)} · Charan A M · educational prototype, not a security product</div>
  </div>
  <div class="cs-f-links">
    {link_html}
    <a href="https://github.com/charan-am/CyberScamDetection" target="_blank" rel="noopener noreferrer">GitHub</a>
  </div>
</div>
"""
