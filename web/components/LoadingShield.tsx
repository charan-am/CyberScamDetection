import { CgLogo } from "@/components/CgLogo";

export function LoadingShield({
  label = "Checking…",
  inline = false,
}: {
  label?: string;
  inline?: boolean;
}) {
  return (
    <div
      className={inline ? "loading-shield inline" : "loading-shield"}
      role="status"
      aria-live="polite"
    >
      <span className="loading-orb" aria-hidden="true">
        <span className="loading-ring ring-one" />
        <span className="loading-ring ring-two" />
        <CgLogo size={inline ? 34 : 54} />
      </span>
      <span className="loading-label">{label}</span>
    </div>
  );
}
