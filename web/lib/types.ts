export type Severity = "high" | "medium" | "low" | "info";

export interface Indicator {
  code: string;
  label: string;
  detail: string;
  evidence: string[];
  severity: Severity;
  source: string;
}

export interface ModelTerm {
  term: string;
  weight: number;
}

export interface ModelDetail {
  label: string;
  flagged: boolean;
  raw_score: number;
  threshold: number;
  message_length: number;
  top_positive: ModelTerm[];
  top_negative: ModelTerm[];
}

export interface UrlFinding {
  code: string;
  label: string;
  detail: string;
  severity: Severity;
}

export interface UrlReport {
  valid: boolean;
  scheme: string;
  host: string;
  registered_domain: string;
  port: number | null;
  path: string;
  status: string;
  is_shortened: boolean;
  is_ip: boolean;
  has_credentials: boolean;
  note: string;
  findings: UrlFinding[];
}

export interface UpiPayload {
  payee_address: string;
  payee_name: string;
  amount: string;
  currency: string;
  transaction_note: string;
  transaction_ref: string;
  merchant_code: string;
  mode: string;
  warnings: string[];
}

export interface QrPayload {
  status: string;
  payload_kind: string;
  payload: string;
  decoder: string;
  note: string;
  upi: UpiPayload | null;
}

export interface Reputation {
  status: string;
  provider: string;
  verdict: string;
  detail: string;
  checked_at: string;
}

export interface EvidenceRow {
  source: string;
  label: string;
  detail: string;
  severity: Severity;
}

export interface ScanResult {
  kind: string;
  source_label: string;
  status: string;
  model_applicability: string;
  model_note: string;
  model: ModelDetail | null;
  indicators: Indicator[];
  signals: { code: string; label: string; detail: string }[];
  categories: { id: string; title: string; summary: string }[];
  urls: UrlReport[];
  qr: QrPayload | null;
  ocr: {
    status: string;
    engine: string;
    languages: string[];
    confidence: number;
    note: string;
    width: number;
    height: number;
    text: string | null;
  } | null;
  reputation: Reputation[];
  evidence: EvidenceRow[];
  uncertainty: { level: string; summary: string; reasons: string[] };
  safety_actions: string[];
  awareness_links: { label: string; href: string }[];
  limitations: string[];
  note: string;
  official_resources: { name: string; url: string; phone: string; note: string }[];
}

export type MessageKind = "sms" | "whatsapp" | "email";
