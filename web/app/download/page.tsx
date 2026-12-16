import type { Metadata } from "next";
import { DownloadCentre } from "@/components/DownloadCentre";

export const metadata: Metadata = {
  title: "Download Centre",
  description:
    "Download CG Shield for Chrome, Edge, Firefox, Brave and Opera, and CG Smart Shield for Android. Developer preview packages with real sizes, SHA-256 checksums, installation steps and permission details.",
};

export default function DownloadPage() {
  return (
    <div className="shell page">
      <DownloadCentre />
    </div>
  );
}