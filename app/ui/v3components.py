"""V3 reusable presentation components.

All dynamic strings are escaped. Inert QR payloads and extracted OCR text are
rendered as text, never as clickable links.
"""

from __future__ import annotations

from typing import Sequence

from scamdetector import advisories as advisories_module
from scamdetector.academy import Lesson, ProgressSummary, QuizResult
from scamdetector.assistant import AssistantReply
from scamdetector.engine import Evidence, UniversalAnalysis, Uncertainty
from scamdetector.indicators import Indicator
from scamdetector.incident import IncidentPlan
from scamdetector.ocr import OcrResult
from scamdetector.qr import QrResult
from scamdetector.reputation import ReputationResult
from scamdetector.urls import UrlReport

from . import art
from .components import callout, esc, section_header

__all__ = [
    "analysis_overview",
    "indicator_grid",
    "url_reports",
    "qr_panel",
    "ocr_panel",
    "reputation_panel",
    "uncertainty_panel",
    "safety_actions",
    "evidence_table",
    "advisory_grid",
    "assistant_panel",
    "lesson_card",
    "quiz_result_panel",
    "progress_panel",
    "incident_panel",
    "channel_matrix",
]


def _badge(text: str, tone: str = "info") -> str:
    return f'<span class="cs-v3-badge cs-v3-{esc(tone)}">{esc(text)}</span>'


def analysis_overview(result: UniversalAnalysis) -> str:
    tone = {
        "complete": "good",
        "partial": "warn",
        "manual_required": "warn",
        "invalid": "danger",
    }.get(result.status, "info")
    status_text = {
        "complete": "Analysis complete",
        "partial": "Partial analysis",
        "manual_required": "Manual step needed",
        "invalid": "Input needs correction",
    }.get(result.status, result.status)
    return f"""
<div class="cs-v3-overview cs-v3-{tone}">
  <div class="cs-v3-overview-head">
    {_badge(result.source_label, "kind")}
    {_badge(status_text, tone)}
    {_badge("No single fraud probability", "neutral")}
  </div>
  <p>{esc(result.note or "Layers are shown separately; none of them is a verdict.")}</p>
</div>
"""


def indicator_grid(indicators: Sequence[Indicator]) -> str:
    if not indicators:
        return callout(
            "No deterministic scam pattern matched",
            "Fixed checks found no OTP request, payment push, prize, job, investment, "
            "impersonation or link pattern. This is not proof that the message is safe.",
            "good",
        )
    rows = "".join(
        f"""
  <article class="cs-v3-indicator cs-v3-sev-{esc(item.severity)}">
    <div class="cs-v3-indicator-top">
      <span class="cs-v3-indicator-label">{esc(item.label)}</span>
      {_badge("keyword hint · unvalidated" if item.coverage == "multilingual_unvalidated" else f"{esc(item.severity)} · rule", "warn" if item.coverage == "multilingual_unvalidated" else item.severity)}
    </div>
    <p>{esc(item.detail)}</p>
    {f'<div class="cs-v3-evidence">Matched: {esc(" · ".join(item.evidence[:5]))}</div>' if item.evidence else ''}
  </article>"""
        for item in indicators
    )
    return f'<div class="cs-v3-indicator-grid">{rows}</div>'


def _finding_row(finding) -> str:
    return f"""
  <li class="cs-v3-finding cs-v3-sev-{esc(finding.severity)}">
    <div><b>{esc(finding.label)}</b> {_badge(finding.severity, finding.severity)}</div>
    <p>{esc(finding.detail)}</p>
  </li>"""


def url_reports(reports: Sequence[UrlReport]) -> str:
    if not reports:
        return ""
    cards = []
    for report in reports:
        findings = "".join(_finding_row(item) for item in report.findings)
        cards.append(
            f"""
  <article class="cs-v3-url">
    <div class="cs-v3-url-head">
      <span class="cs-v3-url-host">{esc(report.host or "No valid host")}</span>
      {_badge(report.status.replace("_", " "), "warn" if report.status != "structural_only" else "info")}
    </div>
    <div class="cs-v3-url-facts">
      <span><b>Registered domain</b> {esc(report.registered_domain or "unknown")}</span>
      <span><b>Scheme</b> {esc(report.scheme or "none")}</span>
      <span><b>Port</b> {esc(report.port if report.port is not None else "default")}</span>
    </div>
    <ul class="cs-v3-findings">{findings}</ul>
    <div class="cs-v3-url-note">{esc(report.note)}</div>
  </article>"""
        )
    return f'<div class="cs-v3-url-list">{"".join(cards)}</div>'


def qr_panel(qr: QrResult) -> str:
    if qr.status != "ok" or not qr.payload:
        return callout("QR not decoded", qr.note or "No payload is available.", "warn")
    kind = qr.payload_kind.upper()
    upi_html = ""
    if qr.upi is not None:
        warnings = "".join(f"<li>{esc(item)}</li>" for item in qr.upi.warnings)
        upi_html = f"""
    <div class="cs-v3-upi">
      <div class="cs-subhead">Parsed UPI fields · not verified</div>
      <div class="cs-v3-upi-grid">
        <div><span>Payee address</span><b>{esc(qr.upi.payee_address or "not supplied")}</b></div>
        <div><span>Payee name</span><b>{esc(qr.upi.payee_name or "not supplied")}</b></div>
        <div><span>Amount</span><b>{esc(qr.upi.amount or "not supplied")}</b></div>
        <div><span>Currency</span><b>{esc(qr.upi.currency or "not supplied")}</b></div>
        <div><span>Transaction note</span><b>{esc(qr.upi.transaction_note or "not supplied")}</b></div>
        <div><span>Reference</span><b>{esc(qr.upi.transaction_ref or "not supplied")}</b></div>
      </div>
      <ul class="cs-v3-warnings">{warnings}</ul>
    </div>"""
    return f"""
<div class="cs-v3-qr">
  <div class="cs-v3-qr-head">
    {_badge(f"Decoded locally · {qr.decoder}", "good")}
    {_badge(kind, "kind")}
  </div>
  <div class="cs-v3-payload" role="textbox" aria-readonly="true" tabindex="0">{esc(qr.payload)}</div>
  <div class="cs-v3-url-note">{esc(qr.note)}</div>
  {upi_html}
</div>
"""


def ocr_panel(ocr: OcrResult) -> str:
    tone = "good" if ocr.status == "ok" else "warn"
    confidence = (
        f"{ocr.confidence * 100:.0f}% mean word confidence"
        if ocr.confidence is not None
        else "confidence unavailable"
    )
    text = (
        f'<pre class="cs-v3-ocr-text" aria-label="Extracted text">{esc(ocr.text)}</pre>'
        if ocr.text
        else ""
    )
    return f"""
<div class="cs-v3-ocr cs-v3-{tone}">
  <div class="cs-v3-overview-head">
    {_badge(f"OCR {ocr.status.replace('_', ' ')}", tone)}
    {_badge(ocr.engine, "neutral")}
    {_badge(confidence, "neutral")}
  </div>
  <p>{esc(ocr.note)}</p>
  {text}
</div>
"""


def reputation_panel(results: Sequence[ReputationResult]) -> str:
    if not results:
        return callout(
            "Structural analysis only — reputation not checked",
            "No external reputation request was made. The project never fetches the "
            "submitted URL itself.",
            "warn",
        )
    cards = []
    for item in results:
        tone = {"checked": "good", "error": "danger"}.get(item.status, "warn")
        verdict = item.verdict if item.status == "checked" else "no verdict"
        cards.append(
            f"""
  <div class="cs-v3-rep cs-v3-{tone}">
    <div>{_badge(item.status.replace("_", " "), tone)} {_badge(verdict, "neutral")}</div>
    <p>{esc(item.detail)}</p>
    <div class="cs-v3-small">{esc(item.provider)} · {esc(item.checked_at or "not checked")}</div>
  </div>"""
        )
    return f'<div class="cs-v3-rep-grid">{"".join(cards)}</div>'


def uncertainty_panel(uncertainty: Uncertainty) -> str:
    reasons = "".join(f"<li>{esc(item)}</li>" for item in uncertainty.reasons)
    return f"""
<div class="cs-v3-uncertainty cs-v3-u-{esc(uncertainty.level)}">
  <div class="cs-v3-uncertainty-head">
    {_badge(f"Uncertainty: {uncertainty.level.replace('_', ' ')}", "warn")}
    <span>{esc(uncertainty.summary)}</span>
  </div>
  <ul>{reasons}</ul>
</div>
"""


def safety_actions(actions: Sequence[str]) -> str:
    if not actions:
        return ""
    rows = "".join(f"<li>{esc(item)}</li>" for item in actions)
    return f"""
<div class="cs-v3-actions">
  <div class="cs-subhead">Do this next</div>
  <ul>{rows}</ul>
</div>
"""


def evidence_table(evidence: Sequence[Evidence]) -> str:
    if not evidence:
        return ""
    rows = "".join(
        f"""
  <tr>
    <td>{_badge(item.source, "kind")}</td>
    <td><b>{esc(item.label)}</b><br><span>{esc(item.detail)}</span></td>
    <td>{_badge(item.severity, item.severity)}</td>
  </tr>"""
        for item in evidence
    )
    return f"""
<div class="cs-v3-table-wrap">
  <table class="cs-v3-table">
    <caption>Evidence ledger — every row is labelled by its source.</caption>
    <thead><tr><th>Source</th><th>Finding</th><th>Severity</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</div>
"""


def advisory_grid(items: Sequence[advisories_module.Advisory]) -> str:
    cards = []
    for item in items:
        status = advisories_module.advisory_status(item)
        tone = {"current": "good", "aging": "warn", "stale": "danger", "unavailable": "danger"}.get(status, "warn")
        actions = "".join(f"<li>{esc(action)}</li>" for action in item.actions)
        cards.append(
            f"""
  <article class="cs-v3-advisory cs-v3-{tone}">
    <div class="cs-v3-advisory-top">
      {_badge(item.topic, "kind")}
      {_badge(status, tone)}
    </div>
    <h3>{esc(item.title)}</h3>
    <p>{esc(item.summary)}</p>
    <ul>{actions}</ul>
    <div class="cs-v3-advisory-source">
      Source: <a href="{esc(item.source_url)}" target="_blank" rel="noopener noreferrer">{esc(item.source_name)}</a>
      · checked {esc(item.last_checked)} · {esc(item.check_status)}
    </div>
    <div class="cs-v3-small">{esc(item.note)}</div>
  </article>"""
        )
    return f'<div class="cs-v3-advisory-grid">{"".join(cards)}</div>'


def assistant_panel(reply: AssistantReply) -> str:
    steps_html = "".join(f"<li>{esc(item)}</li>" for item in reply.steps)
    steps_section = (
        f'<div class="cs-subhead">Practical steps</div>'
        f'<ol class="cs-v3-assistant-steps">{steps_html}</ol>'
        if steps_html
        else ""
    )
    sources_html = "".join(
        f'<li><a href="{esc(source.url)}" target="_blank" rel="noopener noreferrer">{esc(source.name)}</a>'
        f'{f" — {esc(source.note)}" if source.note else ""}</li>'
        for source in reply.sources
    )
    sources_section = (
        f'<div class="cs-subhead">Sources</div>'
        f'<ul class="cs-v3-assistant-sources">{sources_html}</ul>'
        if sources_html
        else ""
    )
    injection = (
        '<div class="cs-v3-injection">Instruction-like text was detected and ignored. '
        "The assistant only retrieves fixed guidance.</div>"
        if reply.injection_detected
        else ""
    )
    mode_badge = "external AI" if reply.external_ai_used else "local knowledge base"
    return f"""
<div class="cs-v3-assistant-reply">
  <div class="cs-v3-assistant-meta">
    {_badge(reply.matched_topic or "general guidance", "kind")}
    {_badge(reply.match_quality, "good" if reply.match_quality == "strong" else "warn")}
    {_badge(mode_badge, "neutral")}
  </div>
  <p class="cs-v3-assistant-answer">{esc(reply.answer)}</p>
  {steps_section}
  {sources_section}
  {injection}
  <div class="cs-v3-small">{esc(reply.note)}</div>
</div>
"""


def lesson_card(lesson: Lesson) -> str:
    sections = "".join(
        f"""
  <section class="cs-v3-lesson-section">
    <h4>{esc(item.heading)}</h4>
    <p>{esc(item.body)}</p>
  </section>"""
        for item in lesson.sections
    )
    return f"""
<article class="cs-v3-lesson">
  <div class="cs-v3-lesson-top">
    {_badge(lesson.eyebrow, "kind")}
    {_badge(f"{lesson.mode} · {lesson.minutes} min", "neutral")}
  </div>
  <h3>{esc(lesson.title)}</h3>
  <p class="cs-v3-lesson-summary">{esc(lesson.summary)}</p>
  {sections}
</article>
"""


def quiz_result_panel(result: QuizResult) -> str:
    rows = []
    for item in result.results:
        tone = "good" if item.correct else "danger"
        chosen = "No answer" if item.chosen is None else f"Option {item.chosen + 1}"
        rows.append(
            f"""
  <li class="cs-v3-{tone}">
    <b>{esc(item.question_id)}</b> — {esc("Correct" if item.correct else "Not quite")}
    <span>({esc(chosen)}; correct option {item.correct_index + 1})</span>
    <p>{esc(item.explanation)}</p>
  </li>"""
        )
    tone = "good" if result.passed else "warn"
    return f"""
<div class="cs-v3-quiz-result cs-v3-{tone}">
  <div class="cs-v3-quiz-score">{result.score}/{result.total} · {result.percent:.0f}%</div>
  <div>{_badge("Passed" if result.passed else "Review and retry", tone)}</div>
  <ul class="cs-v3-quiz-review">{"".join(rows)}</ul>
  <div class="cs-v3-small">{esc(result.note)}</div>
</div>
"""


def progress_panel(summary: ProgressSummary, completed: Sequence[str]) -> str:
    percent = summary.completed / summary.total * 100 if summary.total else 0
    chips = "".join(f"<span>{esc(item)}</span>" for item in completed) or "<span>No lesson completed yet</span>"
    return f"""
<div class="cs-v3-progress">
  <div class="cs-v3-progress-head">
    <b>{summary.completed} / {summary.total} lessons completed</b>
    <span>{esc(f"Average quiz: {summary.average_percent:.0f}%" if summary.average_percent is not None else "No quiz score yet")}</span>
  </div>
  <div class="cs-v3-progress-track"><div style="width:{percent:.1f}%"></div></div>
  <div class="cs-v3-progress-chips">{chips}</div>
  <div class="cs-v3-small">{esc(summary.note)}</div>
</div>
"""


def incident_panel(plan: IncidentPlan, checklist: str) -> str:
    steps = "".join(f"<li>{esc(item)}</li>" for item in plan.steps)
    resources = "".join(
        f'<li><a href="{esc(item.url)}" target="_blank" rel="noopener noreferrer">{esc(item.name)}</a>'
        f'{f" · <b>{esc(item.phone)}</b>" if item.phone else ""}<br><span>{esc(item.note)}</span></li>'
        for item in plan.resources
    )
    tone = "danger" if plan.immediate else "warn"
    return f"""
<div class="cs-v3-incident cs-v3-{tone}">
  <div class="cs-v3-overview-head">
    {_badge(plan.urgency.upper(), tone)}
    {_badge("money lost" if plan.money_lost else "no money reported", "neutral")}
  </div>
  <h3>{esc(plan.title)}</h3>
  <ol class="cs-v3-incident-steps">{steps}</ol>
  <div class="cs-subhead">Official resources</div>
  <ul class="cs-v3-incident-resources">{resources}</ul>
  <div class="cs-v3-small">{esc(plan.disclaimer)}</div>
  <details class="cs-v3-checklist">
    <summary>View the sanitised checklist</summary>
    <pre>{esc(checklist)}</pre>
  </details>
</div>
"""


def channel_matrix() -> str:
    rows = (
        ("SMS", "Rules + English SMS model", "Model score is uncalibrated; not a probability.", "good"),
        ("WhatsApp text", "Rules + URL structure", "No WhatsApp-validated model is claimed.", "warn"),
        ("Other chat text", "Rules + URL structure", "Shares WhatsApp rules; no model score.", "warn"),
        ("Email text", "Rules + URL structure", "No email-validated model is claimed.", "warn"),
        ("URL", "Structural analysis only", "Never fetched; reputation only with consent.", "warn"),
        ("Screenshot", "Local OCR + rules", "OCR is optional; manual fallback always available.", "warn"),
        ("QR", "Local decode + UPI field parsing", "Payload is inert; payee is not verified.", "warn"),
    )
    body = "".join(
        f'<tr><td data-label="Channel"><b>{esc(name)}</b></td>'
        f'<td data-label="Capability">{esc(capability)}</td>'
        f'<td data-label="Honest limit">{esc(caveat)}</td>'
        f'<td data-label="Status">{_badge(tone, tone)}</td></tr>'
        for name, capability, caveat, tone in rows
    )
    return f"""
<div class="cs-v3-table-wrap">
  <table class="cs-v3-table">
    <caption>What each scanner actually receives in V3.2</caption>
    <thead><tr><th>Channel</th><th>Capability</th><th>Honest limit</th><th>Status</th></tr></thead>
    <tbody>{body}</tbody>
  </table>
</div>
"""
