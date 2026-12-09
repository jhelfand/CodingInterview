export type RiskBand = "high" | "medium" | "low";

export interface QueueRow {
  payment_id: string;
  decision: "approve" | "review" | "decline";
  risk: number;
  rules_triggered: string[];
  fee: string;
  amount: number;
  counterparty: string;
  cross_border: boolean;
}

export function riskBand(risk: number): RiskBand {
  if (risk >= 0.7) return "high";
  if (risk >= 0.4) return "medium";
  return "low";
}

export function formatRisk(risk: number): string {
  return `${Math.round(risk * 100)}%`;
}

export function formatMoney(amount: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(amount);
}

export function summarize(rows: QueueRow[]) {
  const count = rows.length;
  const avgRisk = count ? rows.reduce((s, r) => s + r.risk, 0) / count : 0;
  const declines = rows.filter((r) => r.decision === "decline").length;
  return { count, avgRisk, declines };
}
