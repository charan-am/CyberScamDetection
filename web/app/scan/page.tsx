import type { Metadata } from "next";
import { ScanConsole } from "@/components/ScanConsole";

export const metadata: Metadata = {
  title: "Scan",
  description:
    "Check SMS, WhatsApp, email, a web address, a screenshot or a QR code. Separate evidence per channel, no universal fraud score.",
};

export default function ScanPage() {
  return (
    <div className="shell page">
      <div className="section-head">
        <p className="eyebrow">Scan centre</p>
        <h1 style={{ margin: 0, fontSize: "clamp(1.7rem, 3.4vw, 2.4rem)" }}>
          Check it before you act
        </h1>
        <p>
          Pick what you have. Each scanner uses different evidence, and the result
          tells you what matched, why it matters and what to do next.
        </p>
      </div>
      <ScanConsole />
    </div>
  );
}
