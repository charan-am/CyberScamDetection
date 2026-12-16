import Link from "next/link";
import {
  ADVISORIES,
  advisoryHost,
  formatAdvisoryDate,
  type Advisory,
} from "@/lib/advisories";

function AdvisoryCard({ item }: { item: Advisory }) {
  return (
    <article className="advisory-card">
      <div className="advisory-top">
        <span className="chip chip-warn">{item.category}</span>
        <time dateTime={item.published}>{formatAdvisoryDate(item.published)}</time>
      </div>
      <h3>{item.title}</h3>
      <p>{item.summary}</p>
      <p className="advisory-action">
        <strong>Do this:</strong> {item.action}
      </p>
      <div className="advisory-foot">
        <span>{item.source}</span>
        <a href={item.url} target="_blank" rel="noopener noreferrer">
          Official advisory · {advisoryHost(item.url)}
        </a>
      </div>
    </article>
  );
}

export function ThreatAdvisories({
  limit,
  showHeading = true,
}: {
  limit?: number;
  showHeading?: boolean;
}) {
  const items = limit ? ADVISORIES.items.slice(0, limit) : ADVISORIES.items;
  return (
    <section className="section" aria-labelledby="advisories-title">
      {showHeading ? (
        <div className="section-head split-head">
          <div>
            <p className="eyebrow">Current Threat Advisories</p>
            <h2 id="advisories-title">Recent official warnings</h2>
            <p>
              Periodically checked public advisories from I4C, MHA, CBI, DoT and PIB.
              This is not a live threat map or an incident feed.
            </p>
          </div>
          <p className="verified-stamp">
            Last checked {formatAdvisoryDate(ADVISORIES.last_checked)}
          </p>
        </div>
      ) : null}

      <div className="advisory-grid">
        {items.map((item) => (
          <AdvisoryCard key={item.id} item={item} />
        ))}
      </div>

      {limit ? (
        <p className="section-more">
          <Link className="btn" href="/resources#advisories">
            View all advisories
          </Link>
        </p>
      ) : (
        <p className="stats-note">{ADVISORIES.note}</p>
      )}
    </section>
  );
}
