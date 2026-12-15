/**
 * Own held-out measurements, copied from reports/metrics.json.
 *
 * A Python test compares these values with the report so this file cannot drift
 * silently. These are English SMS measurements from 2011, not live accuracy and
 * not a universal fraud probability.
 */
export const SMS_METRICS = {
  rows: 515,
  accuracy: 0.9844660194174757,
  precision: 0.8985507246376812,
  recall: 0.9841269841269841,
  f1: 0.9393939393939394,
} as const;

export function formatMetric(value: number): string {
  return value.toFixed(4);
}
