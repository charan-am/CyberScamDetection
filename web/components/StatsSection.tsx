import { latestVerifiedLabel, STATISTICS } from "@/lib/statistics";

function TrendChip({ metric }: { metric: (typeof STATISTICS.metrics)[number] }) {
  const trend = metric.trend;
  if (!metric.previous || !trend) {
    return <span className="trend-chip neutral">No comparable earlier period</span>;
  }
  return (
    <span
      className={`trend-chip ${trend.adverse ? "adverse" : "improving"}`}
      title={`${metric.display} compared with ${metric.previous.display} in ${metric.previous.period}`}
    >
      <span aria-hidden="true">{trend.direction === "up" ? "▲" : "▼"}</span>{" "}
      {trend.percent.toFixed(1)}% {trend.label}
    </span>
  );
}

export function StatsSection({ compact = false }: { compact?: boolean }) {
  const metrics = compact ? STATISTICS.metrics.slice(0, 4) : STATISTICS.metrics;
  return (
    <section className="section stats-section" aria-labelledby="stats-title">
      <div className="section-head split-head">
        <div>
          <p className="eyebrow">Cybercrime in Numbers</p>
          <h2 id="stats-title">Latest verified official statistics</h2>
          <p>
            India-wide figures reported by the Ministry of Home Affairs. Trend arrows
            compare the same metric across calendar years, never unrelated numbers.
          </p>
        </div>
        <p className="verified-stamp">
          <span className="verified-dot" aria-hidden="true" />
          Last verified {latestVerifiedLabel()}
        </p>
      </div>

      <div className="stats-grid">
        {metrics.map((metric) => (
          <article key={metric.id} className="stat-card">
            <p className="stat-label">{metric.label}</p>
            <p className="stat-value">{metric.display}</p>
            <div className="stat-meta">
              <TrendChip metric={metric} />
              <span className="stat-period">{metric.period}</span>
            </div>
            {metric.previous ? (
              <p className="stat-previous">
                {metric.previous.period}: {metric.previous.display}
              </p>
            ) : (
              <p className="stat-previous">Cumulative figure; no year-on-year arrow.</p>
            )}
            <details className="stat-details">
              <summary>Exact value and source</summary>
              <dl>
                <div>
                  <dt>Exact value</dt>
                  <dd>{metric.exact_display}</dd>
                </div>
                <div>
                  <dt>Scope</dt>
                  <dd>{metric.geography}</dd>
                </div>
                <div>
                  <dt>Published</dt>
                  <dd>{metric.published}</dd>
                </div>
                <div>
                  <dt>Source</dt>
                  <dd>
                    <a
                      href={metric.source.url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      {metric.source.organisation}
                    </a>
                  </dd>
                </div>
              </dl>
              <p>{metric.note}</p>
            </details>
          </article>
        ))}
      </div>

      <p className="stats-note">
        {STATISTICS.note} Each card links to the exact PIB release used. Figures are
        manually checked against the source; this is not a live counter.
      </p>
    </section>
  );
}
