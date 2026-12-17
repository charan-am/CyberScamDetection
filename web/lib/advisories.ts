import raw from "@/data/advisories.json";

export interface Advisory {
  id: string;
  category: string;
  title: string;
  summary: string;
  action: string;
  published: string;
  source: string;
  url: string;
}

export interface AdvisoryDataset {
  last_checked: string;
  note: string;
  source_allowlist: string[];
  items: Advisory[];
}

export const ADVISORIES = raw as AdvisoryDataset;

export function formatAdvisoryDate(value: string): string {
  return new Date(`${value}T00:00:00Z`).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

export function advisoryHost(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}
