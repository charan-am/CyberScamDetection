export function EmergencyCard() {
  return (
    <div className="callout danger" style={{ marginTop: 18 }}>
      <strong>Money already transferred?</strong>
      <p>
        Call <a href="tel:1930">1930</a> immediately, inform your bank, and file a
        complaint at{" "}
        <a href="https://cybercrime.gov.in/" target="_blank" rel="noopener noreferrer">
          cybercrime.gov.in
        </a>
        . Keep screenshots and transaction references. Recovery is never guaranteed,
        and paid “recovery agents” are usually a second fraud.
      </p>
    </div>
  );
}
