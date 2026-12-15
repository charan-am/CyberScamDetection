import Link from "next/link";

export default function NotFound() {
  return (
    <div className="shell page">
      <div className="card">
        <p className="eyebrow">404</p>
        <h1 style={{ marginTop: 0 }}>That page does not exist</h1>
        <p className="muted">
          The address may be mistyped, or an older link may have changed. Nothing
          was scanned.
        </p>
        <div className="btn-row mt">
          <Link className="btn btn-primary" href="/">
            Go home
          </Link>
          <Link className="btn" href="/scan">
            Start a scan
          </Link>
        </div>
      </div>
    </div>
  );
}
