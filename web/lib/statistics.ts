import raw from "@/data/statistics.json";

export interface StatisticSource {
  organisation: string;
  title: string;
  url: string;
}

export interface StatisticPrevious {
  value: number;
  display: string;
  exact_display: string;
  period: string;
}

export interface StatisticTrend {
  direction: "up" | "down";
  percent: number;
  adverse: boolean;
  label: string;
}

export interface StatisticMetric {
  id: string;
  label: string;
  short_label: string;
  value: number;
  display: string;
  exact_display: string;
  unit: string;
  period: string;
  geography: string;
  published: string;
  source: StatisticSource;
  previous: StatisticPrevious | null;
  trend: StatisticTrend | null;
  note: string;
}

export interface StatisticDataset {
  last_verified: string;
  scope: string;
  source_allowlist: string[];
  note: string;
  metrics: StatisticMetric[];
}

export interface Change {
  direction: "up" | "down" | "flat";
  percent: number;
  adverse: boolean;
}

export const STATISTICS = raw as StatisticDataset;

/**
 * Compute a year-over-year change only from two comparable values.
 * The caller is responsible for using the same metric, geography and period
 * length. This helper deliberately does not guess comparability.
 */
export function computeChange(current: number, previous: number): Change {
  if (!Number.isFinite(current) || !Number.isFinite(previous) || previous <= 0) {
    throw new Error("computeChange needs a positive, finite previous value");
  }
  if (current === previous) {
    return { direction: "flat", percent: 0, adverse: false };
  }
  const raw = ((current - previous) / previous) * 100;
  return {
    direction: raw > 0 ? "up" : "down",
    percent: Math.round(Math.abs(raw) * 10) / 10,
    // An increase in reported fraud is adverse. A decrease is not proof of
    // safety, so it is never treated as a positive security outcome.
    adverse: raw > 0,
  };
}

export function formatIndianNumber(value: number): string {
  return new Intl.NumberFormat("en-IN").format(value);
}

export function formatTrend(trend: StatisticTrend | null): string {
  if (!trend) return "No comparable earlier period";
  return `${trend.direction === "up" ? "▲" : "▼"} ${trend.percent.toFixed(1)}% ${trend.label}`;
}

export function latestVerifiedLabel(): string {
  const date = new Date(`${STATISTICS.last_verified}T00:00:00Z`);
  return date.toLocaleDateString("en-IN", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}
